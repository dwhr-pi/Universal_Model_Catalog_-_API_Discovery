from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from urllib.error import HTTPError

from output_integrity import (FreeEvidence, IntegrityMonitor, OpenAISSE, RouteGuard,
                              check_completion, guarded_stream, save_report)
from provider_catalog import (
    api_entries, catalog, credential_headers, hf_baidu_page, official_entry,
    tokenplan_rows, yandex_public_rows,
)


def event(delta, finish=None):
    data = {"choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return ("data: " + json.dumps(data, ensure_ascii=False) + "\r\n\r\n").encode()


DONE = b"data: [DONE]\n\n"


class ProviderTests(unittest.TestCase):
    def test_pinned_origin_and_credentials(self):
        cn = next(p for p in api_entries() if p["id"] == "baidu-qianfan-cn")
        self.assertEqual(credential_headers(official_entry(cn), "fixture"),
                         {"Authorization": "Bearer fixture"})
        with self.assertRaises(ValueError):
            official_entry({**cn, "base_url": "https://not-baidu.example/v2"})
        yandex = next(p for p in api_entries() if p["id"] == "yandex-ai-studio")
        self.assertEqual(credential_headers(yandex, "fixture", "example_folder"),
                         {"Authorization": "Api-Key fixture", "OpenAI-Project": "example_folder"})
        self.assertEqual(credential_headers({**yandex, "credential_type": "iam"}, "fixture",
                                            "example_folder")["Authorization"], "Bearer fixture")
        with self.assertRaises(ValueError):
            credential_headers(yandex, "fixture", "invalid\r\nfolder")

    def test_tokenplan_and_private_model_redaction(self):
        self.assertEqual(tokenplan_rows({"result": {"items": ["glm-5.4"]}}), [{"id": "glm-5.4"}])
        with self.assertRaises(ValueError):
            tokenplan_rows({"result": {"items": "invalid"}})
        self.assertEqual(yandex_public_rows([
            {"id": "gpt://private/aliceai-llm@deployment", "metadata": {"secret": "fixture"}},
            {"id": "gpt://someone-else/aliceai-llm"},
            {"id": "gpt://private/internal"},
        ], "private"), [{"id": "gpt://{folder}/aliceai-llm", "metadata": {}}])

    def test_offer_and_registration(self):
        with tempfile.TemporaryDirectory() as root:
            data = catalog(Path(root))
        glm = [offer for offer in data["offers"] if offer["canonical_model"] == "z-ai/glm-5.4"]
        self.assertEqual({offer["manufacturer"] for offer in glm}, {"Z.ai"})
        self.assertEqual({offer["prices"]["status"] for offer in glm}, {"unknown", "paid"})
        self.assertEqual(data["registration"]["yandex-ai-studio"]["germany"], "unknown")

    def test_public_hub_scope_and_pagination(self):
        rows, next_page = hf_baidu_page([
            {"id": "baidu/public", "tags": ["license:apache-2.0"]},
            {"id": "baidu/private", "private": True},
            {"id": "somebody/other"},
        ], '</api/models?author=baidu&cursor=next>; rel="next"')
        self.assertEqual([(r["id"], r["license"]) for r in rows], [("baidu/public", "apache-2.0")])
        self.assertEqual(next_page, "https://huggingface.co/api/models?author=baidu&cursor=next")
        with self.assertRaises(ValueError):
            hf_baidu_page([], '<https://other.invalid/api/models>; rel="next"')


class IntegrityTests(unittest.TestCase):
    def test_completion_and_catalog_report(self):
        body = {"choices": [{"message": {"content": "Fixture Antwort"}, "finish_reason": "stop"}]}
        raw = json.dumps(body).encode()
        self.assertTrue(check_completion(raw, IntegrityMonitor()).ok)
        body["choices"][0]["finish_reason"] = "length"
        report = check_completion(json.dumps(body).encode(), IntegrityMonitor())
        self.assertFalse(report.ok)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = save_report(root / "integrity-reports", "yandex-local", "YaLM-100B",
                               "completion", report)
            self.assertNotIn("Fixture Antwort", path.read_text(encoding="utf-8"))
            offer = next(o for o in catalog(root)["offers"] if o["id"] == "YaLM-100B")
            self.assertEqual(offer["integrity_status"], "failed")
            self.assertIn("completion", offer["integrity_reports"])
            self.assertEqual(offer["compatibility_status"], "unknown")

    def test_multilingual_stream_and_chunked_utf8(self):
        stream = OpenAISSE(IntegrityMonitor(profile="ernie"))
        raw = event({"content": "Deutsch English \u65e5\u672c\u8a9e \u4e2d\u6587 \u0440\u0443\u0441\nprint(42)"})
        for byte in raw + event({}, "stop") + DONE:
            self.assertTrue(stream.feed(bytes([byte])))
        self.assertTrue(stream.finish().ok)

    def test_truncation_utf8_control_marker_and_repetition(self):
        stream = OpenAISSE(IntegrityMonitor())
        stream.feed(event({"content": "ok"}))
        self.assertIn("INCOMPLETE_STREAM", stream.finish().errors)
        stream = OpenAISSE(IntegrityMonitor())
        self.assertFalse(stream.feed(b"\xfe"))
        self.assertIn("INVALID_UTF8", stream.finish().errors)
        monitor = IntegrityMonitor(profile="ernie", repeat_limit=3)
        monitor.append("echo echo echo \x07 </ernie:")
        monitor.append("think>")
        self.assertEqual(set(monitor.finish().errors),
                         {"CONTROL_CHARACTER", "EXCESSIVE_REPETITION", "LEAKED_INTERNAL_MARKER"})

    def test_tool_schema_positive_and_fail_closed(self):
        for arguments, expected in [('{"x":2}', True), ('{"x":"2"}', False), ('{"x":', False)]:
            monitor = IntegrityMonitor(tool_validators={"lookup": lambda obj: type(obj.get("x")) is int})
            stream = OpenAISSE(monitor)
            stream.feed(event({"tool_calls": [{"index": 0, "id": "call_1", "function": {
                "name": "lookup", "arguments": arguments[:3]}}]}))
            stream.feed(event({"tool_calls": [{"index": 0, "function": {"arguments": arguments[3:]}}]},
                              "tool_calls") + DONE)
            self.assertEqual(stream.finish().ok, expected)
            self.assertEqual(bool(monitor.validated_tools()), expected)

    def test_structured_json_uses_supplied_schema(self):
        monitor = IntegrityMonitor(structured_validator=lambda obj: obj == {"ok": True})
        monitor.append('{"ok":false}')
        self.assertEqual(monitor.finish().errors, ("STRUCTURED_SCHEMA",))

    def test_free_only_blocks_expired_unknown_and_paid_and_closes_stream(self):
        now = datetime.now(timezone.utc)
        expired, allowed, paid, unknown = ("p", "expired"), ("p", "free"), ("p", "paid"), ("p", "unknown")
        sent, closed = [], []

        @contextmanager
        def transport(route):
            sent.append(route)
            try:
                yield iter([event({"content": "</ernie:think>"})])
            finally:
                closed.append(route)

        evidence = {
            expired: FreeEvidence(expired, "trial", now - timedelta(seconds=1), 2, True),
            allowed: FreeEvidence(allowed, "openrouter_free", now + timedelta(hours=1), 2, True),
            paid: FreeEvidence(paid, "paid", now + timedelta(hours=1), 2, True),
        }
        guard = RouteGuard(failures=1)
        text, calls, reports = guarded_stream(
            [expired, allowed, paid, unknown], transport,
            lambda _route: IntegrityMonitor(profile="ernie"), guard, free_evidence=evidence.get)
        self.assertIsNone(text)
        self.assertEqual(calls, [])
        self.assertEqual(sent, [allowed])
        self.assertEqual(closed, [allowed])
        self.assertEqual([report.errors[0] for _, report in reports], [
            "FREE_ROUTE_UNVERIFIED", "LEAKED_INTERNAL_MARKER", "FREE_ROUTE_UNVERIFIED", "FREE_ROUTE_UNVERIFIED"])
        self.assertEqual(guard.denial(allowed, 1, evidence=evidence[allowed]), "QUARANTINED")
        self.assertEqual(guard.denial(allowed, 3, evidence=evidence[allowed]), "RETRY_LIMIT")

    def test_timeout_cannot_reuse_last_free_request(self):
        route = ("p", "one-free")
        proof = FreeEvidence(route, "recurring_quota", datetime.now(timezone.utc) + timedelta(hours=1),
                             1, True)
        attempts = []

        @contextmanager
        def transport(key):
            attempts.append(key)
            raise TimeoutError()
            yield

        _, _, reports = guarded_stream(
            [route, route], transport, lambda _route: IntegrityMonitor(), RouteGuard(),
            free_evidence=lambda _route: proof)
        self.assertEqual(attempts, [route])
        self.assertEqual([report.errors[0] for _, report in reports],
                         ["UPSTREAM_TIMEOUT", "FREE_ROUTE_UNVERIFIED"])

    def test_billing_error_stops_fallback(self):
        route, fallback = ("p", "initial"), ("p", "fallback")
        sent = []

        @contextmanager
        def transport(key):
            sent.append(key)
            raise HTTPError("https://example.invalid", 402, "billing", None, None)
            yield

        _, _, reports = guarded_stream(
            [route, fallback], transport, lambda _route: IntegrityMonitor(), RouteGuard(),
            free_evidence=lambda key: FreeEvidence(key, "trial",
                datetime.now(timezone.utc) + timedelta(hours=1), 2, True))
        self.assertEqual(sent, [route])
        self.assertIn("UPSTREAM_BILLING", reports[0][1].errors)
