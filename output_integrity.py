"""Provider-independent integrity checks for text and OpenAI-style SSE streams."""
import argparse
import codecs
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.error import HTTPError


CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufffd]")
PROFILES = {"generic": (), "ernie": ("<ernie:think>", "</ernie:think>",
                                     "<ernie:tool_call>", "</ernie:tool_call>")}


def strict_json(value):
    def pairs(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError("duplicate key")
        return result

    def invalid(_value):
        raise ValueError("nonfinite number")

    return json.loads(value, object_pairs_hook=pairs, parse_constant=invalid)


def schema_validator(schema):
    """Compile a trusted JSON Schema using an optional installed jsonschema."""
    from jsonschema import Draft202012Validator
    from referencing import Registry
    validator = Draft202012Validator(schema, registry=Registry())
    validator.check_schema(schema)
    return validator.is_valid


@dataclass(frozen=True)
class Report:
    errors: tuple
    text_chars: int
    tool_calls: int
    events: int

    @property
    def ok(self):
        return not self.errors


class IntegrityMonitor:
    """One generation. Do not dispatch tools until finish() returns an OK report."""

    def __init__(self, *, profile="generic", max_chars=1_000_000, repeat_limit=12,
                 structured_validator=None, tool_validators=None):
        if max_chars < 1 or repeat_limit < 2:
            raise ValueError("invalid thresholds")
        self.markers = PROFILES[profile]
        self.max_chars = max_chars
        self.repeat_limit = repeat_limit
        self.structured_validator = structured_validator
        self.tool_validators = tool_validators or {}
        self.errors = {}
        self.text = ""
        self.tools = {}
        self.closed = False
        self.events = 0

    def flag(self, code):
        self.errors[code] = None

    def append(self, text):
        if self.closed:
            raise RuntimeError("generation finished")
        if not isinstance(text, str):
            self.flag("INVALID_TEXT")
            return
        if len(self.text) + len(text) > self.max_chars:
            self.flag("OUTPUT_LIMIT")
            return
        self.text += text
        if CONTROL.search(text):
            self.flag("CONTROL_CHARACTER")
        start = max(0, len(self.text) - len(text) - max(map(len, self.markers), default=0))
        if any(marker in self.text[start:] for marker in self.markers):
            self.flag("LEAKED_INTERNAL_MARKER")

    def tool_delta(self, call):
        if self.closed:
            raise RuntimeError("generation finished")
        try:
            index = call["index"]
            function = call.get("function", {})
            if type(index) is not int or not 0 <= index < 256 or call.get("type", "function") != "function":
                raise ValueError()
            old = self.tools.setdefault(index, {"id": "", "name": "", "arguments": ""})
            for field, part in (("id", call.get("id", "")), ("name", function.get("name", "")),
                                ("arguments", function.get("arguments", ""))):
                if not isinstance(part, str) or CONTROL.search(part.replace("\t", "").replace("\n", "").replace("\r", "")):
                    raise ValueError()
                if len(old[field]) + len(part) > self.max_chars:
                    self.flag("OUTPUT_LIMIT")
                    return
                old[field] += part
        except (TypeError, KeyError, AttributeError, ValueError):
            self.flag("INVALID_TOOL_DELTA")

    def finish(self):
        self.closed = True
        words = re.findall(r"[^\W_]+", self.text.casefold())
        run = 0
        previous = None
        for word in words:
            run = run + 1 if word == previous else 1
            if run >= self.repeat_limit:
                self.flag("EXCESSIVE_REPETITION")
                break
            previous = word
        if re.search(r"(\S)\1{" + str(self.repeat_limit * 3) + r",}", self.text):
            self.flag("EXCESSIVE_REPETITION")
        lines = [line.strip() for line in self.text.splitlines() if line.strip()]
        for size in (1, 2, 3, 4):
            consecutive = 0
            for index in range(size, len(lines)):
                consecutive = consecutive + 1 if lines[index] == lines[index-size] else 0
                if consecutive >= (self.repeat_limit - 1) * size:
                    self.flag("EXCESSIVE_REPETITION")
                    break
        if self.structured_validator is not None:
            self.validate(self.text, self.structured_validator, "STRUCTURED_JSON", "STRUCTURED_SCHEMA")
        ids = set()
        for call in self.tools.values():
            if not call["id"] or call["id"] in ids or not call["name"]:
                self.flag("INVALID_TOOL_CALL")
            ids.add(call["id"])
            validator = self.tool_validators.get(call["name"])
            self.validate(call["arguments"],
                          lambda value: isinstance(value, dict) and validator is not None and validator(value),
                          "INVALID_TOOL_ARGUMENTS", "TOOL_SCHEMA")
            if validator is None:
                self.flag("TOOL_SCHEMA_UNAVAILABLE")
        return Report(tuple(self.errors), len(self.text), len(self.tools), self.events)

    def validated_tools(self):
        """Structured data only, no execution or authorization."""
        if not self.closed or self.errors:
            return []
        return [{**call, "arguments": strict_json(call["arguments"])}
                for _, call in sorted(self.tools.items())]

    def validate(self, value, validator, syntax_code, schema_code):
        try:
            document = strict_json(value)
        except (ValueError, RecursionError):
            self.flag(syntax_code)
            return
        try:
            if validator is None or validator(document) is not True:
                self.flag(schema_code)
        except Exception:
            self.flag(schema_code)


class OpenAISSE:
    """Adapt single-choice Chat Completions SSE, preserving split UTF-8 and deltas."""

    def __init__(self, monitor, *, max_bytes=8 * 1024 * 1024):
        self.monitor = monitor
        self.decoder = codecs.getincrementaldecoder("utf-8")("strict")
        self.buffer = ""
        self.data = []
        self.max_bytes = max_bytes
        self.received = 0
        self.done = False
        self.finished_choice = False

    def feed(self, chunk):
        if self.monitor.closed or self.monitor.errors:
            return False
        self.received += len(chunk)
        if self.received > self.max_bytes:
            self.monitor.flag("STREAM_LIMIT")
            return False
        try:
            self.buffer += self.decoder.decode(chunk)
        except UnicodeDecodeError:
            self.monitor.flag("INVALID_UTF8")
            return False
        while "\n" in self.buffer and not self.monitor.errors:
            line, self.buffer = self.buffer.split("\n", 1)
            line = line.rstrip("\r")
            if line.startswith("data:"):
                self.data.append(line[5:].removeprefix(" "))
            elif not line and self.data:
                self.event("\n".join(self.data))
                self.data.clear()
        return not self.monitor.errors

    def event(self, data):
        if self.done:
            self.monitor.flag("EVENT_AFTER_DONE")
            return
        self.monitor.events += 1
        if data == "[DONE]":
            self.done = True
            return
        try:
            event = strict_json(data)
            choices = event["choices"]
            if not isinstance(choices, list) or len(choices) > 1:
                raise ValueError()
            if not choices:  # Provider usage event
                return
            choice = choices[0]
            if self.finished_choice or choice.get("index", 0) != 0:
                raise ValueError()
            delta = choice["delta"]
            if not isinstance(delta, dict):
                raise ValueError()
            if delta.get("content") is not None:
                self.monitor.append(delta["content"])
            for call in delta.get("tool_calls", []):
                self.monitor.tool_delta(call)
            reason = choice.get("finish_reason")
            if reason is not None:
                self.finished_choice = True
                if reason not in ("stop", "tool_calls"):
                    self.monitor.flag("INCOMPLETE_GENERATION")
                elif (reason == "tool_calls") != bool(self.monitor.tools):
                    self.monitor.flag("INVALID_TOOL_CALL")
        except (KeyError, AttributeError, ValueError, TypeError, RecursionError):
            self.monitor.flag("INVALID_STREAM_EVENT")

    def finish(self):
        try:
            self.decoder.decode(b"", final=True)
        except UnicodeDecodeError:
            self.monitor.flag("INVALID_UTF8")
        if self.buffer or self.data or not self.done or not self.finished_choice:
            self.monitor.flag("INCOMPLETE_STREAM")
        return self.monitor.finish()


@dataclass(frozen=True)
class FreeEvidence:
    """Supplied by a trusted caller for the exact route, never by model output."""
    route: tuple
    status: str
    valid_until: datetime
    remaining_requests: int
    provider_hard_cap: bool


def check_completion(raw, monitor):
    """Validate a single non-streaming OpenAI Chat Completions response."""
    try:
        choices = strict_json(raw.decode("utf-8"))["choices"]
        if not isinstance(choices, list) or len(choices) != 1:
            raise ValueError()
        choice = choices[0]
        reason = choice["finish_reason"]
        message = choice["message"]
        if reason not in ("stop", "tool_calls"):
            monitor.flag("INCOMPLETE_GENERATION")
        if message.get("content") is not None:
            monitor.append(message["content"])
        calls = message.get("tool_calls", [])
        if not isinstance(calls, list) or (reason == "tool_calls") != bool(calls):
            raise ValueError()
        for index, call in enumerate(calls):
            monitor.tool_delta({**call, "index": index})
    except UnicodeDecodeError:
        monitor.flag("INVALID_UTF8")
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        monitor.flag("INVALID_COMPLETION")
    return monitor.finish()


def save_report(directory, provider, model, protocol, report):
    """Write an atomic local diagnostic without messages or tool arguments."""
    directory.mkdir(parents=True, exist_ok=True)
    record = {
        "schema_version": 1, "provider": provider, "model": model, "protocol": protocol,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "ok": report.ok, **vars(report),
    }
    with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=directory, suffix=".tmp", delete=False) as stream:
        json.dump(record, stream)
        path = Path(stream.name)
    destination = path.with_suffix(".json")
    path.replace(destination)
    return destination


class RouteGuard:
    """Sequential gateway policy for initial attempts, retries and fallbacks."""

    def __init__(self, *, failures=2, cooldown=300, max_attempts=2, clock=time.monotonic):
        if min(failures, max_attempts) < 1 or cooldown <= 0:
            raise ValueError("invalid limits")
        self.threshold, self.cooldown, self.max_attempts = failures, cooldown, max_attempts
        self.states, self.clock = {}, clock

    def denial(self, route, attempt, *, free_only=True, evidence=None, paid_authorized=False,
               now=None):
        if type(attempt) is not int or not 1 <= attempt <= self.max_attempts:
            return "RETRY_LIMIT"
        if self.clock() < self.states.get(route, (0, 0))[1]:
            return "QUARANTINED"
        if not free_only:
            return None if paid_authorized is True else "COST_AUTH_REQUIRED"
        now = now or datetime.now(timezone.utc)
        if (evidence is None or evidence.route != route or evidence.status not in
                ("free_api", "recurring_quota", "trial", "timed_free", "free_preview", "openrouter_free")
                or evidence.provider_hard_cap is not True or evidence.valid_until.tzinfo is None
                or evidence.valid_until <= now or type(evidence.remaining_requests) is not int
                or evidence.remaining_requests < 1):
            return "FREE_ROUTE_UNVERIFIED"
        return None

    def record(self, route, report):
        if report.ok:
            self.states.pop(route, None)
            return
        failures, until = self.states.get(route, (0, 0))
        now = self.clock()
        count = (0 if until and now >= until else failures) + 1
        self.states[route] = (count, now + self.cooldown if count >= self.threshold else 0)


def guarded_stream(routes, open_stream, monitor_factory, guard, *, free_evidence,
                   free_only=True, paid_authorized=lambda _route: False):
    """Run bounded attempts against already-resolved routes using an injected transport.

    The transport must disable retries and routing fallbacks, set timeouts and
    return a context manager whose iterator yields response bytes.
    """
    results = []
    attempts = 0
    spent = {}
    for route in routes:
        if attempts >= guard.max_attempts:
            break
        evidence = free_evidence(route) if free_only else None
        if evidence is not None and type(evidence.remaining_requests) is int:
            evidence = replace(evidence, remaining_requests=evidence.remaining_requests - spent.get(route, 0))
        denied = guard.denial(route, attempts + 1, free_only=free_only,
                              evidence=evidence,
                              paid_authorized=paid_authorized(route) if not free_only else False)
        if denied:
            results.append((route, Report((denied,), 0, 0, 0)))
            continue
        attempts += 1
        spent[route] = spent.get(route, 0) + 1
        monitor = monitor_factory(route)
        stream = OpenAISSE(monitor)
        try:
            with open_stream(route) as chunks:
                for chunk in chunks:
                    if not stream.feed(chunk):
                        break
        except HTTPError as exc:
            monitor.flag({401: "UPSTREAM_AUTH", 402: "UPSTREAM_BILLING", 403: "UPSTREAM_FORBIDDEN",
                          429: "UPSTREAM_RATE_LIMIT"}.get(exc.code, "UPSTREAM_HTTP"))
            exc.close()
        except TimeoutError:
            monitor.flag("UPSTREAM_TIMEOUT")
        except OSError:
            monitor.flag("UPSTREAM_TRANSPORT")
        report = stream.finish()
        guard.record(route, report)
        results.append((route, report))
        if report.ok:
            return monitor.text, monitor.validated_tools(), results
        if "UPSTREAM_BILLING" in report.errors:
            break
    return None, [], results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--format", choices=("text", "json", "sse", "completion"), default="text")
    parser.add_argument("--profile", choices=PROFILES, default="generic")
    parser.add_argument("--repeat-limit", type=int, default=12)
    parser.add_argument("--report-dir", type=Path)
    parser.add_argument("--provider")
    parser.add_argument("--model")
    args = parser.parse_args()
    if args.report_dir and not (args.provider and args.model):
        parser.error("--report-dir requires --provider and --model")
    monitor = IntegrityMonitor(profile=args.profile, repeat_limit=args.repeat_limit,
                               structured_validator=(lambda _obj: True) if args.format == "json" else None)
    if args.format == "sse":
        stream = OpenAISSE(monitor)
        with args.file.open("rb") as source:
            while chunk := source.read(8192):
                if not stream.feed(chunk):
                    break
        report = stream.finish()
    elif args.format == "completion":
        with args.file.open("rb") as source:
            raw = source.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            monitor.flag("OUTPUT_LIMIT")
            report = monitor.finish()
        else:
            report = check_completion(raw, monitor)
    else:
        with args.file.open("rb") as source:
            raw = source.read(4 * monitor.max_chars + 1)
        if len(raw) > 4 * monitor.max_chars:
            monitor.flag("OUTPUT_LIMIT")
        else:
            try:
                monitor.append(raw.decode("utf-8"))
            except UnicodeDecodeError:
                monitor.flag("INVALID_UTF8")
        report = monitor.finish()
    result = {"ok": report.ok, **vars(report)}
    if args.report_dir:
        result["report_path"] = str(save_report(args.report_dir, args.provider, args.model,
                                                args.format, report))
    print(json.dumps(result))
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())

