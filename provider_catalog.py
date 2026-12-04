"""Documented providers, safe discovery credentials and catalog projection."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit


REGISTRY = Path(__file__).with_name("provider_sources.json")
URI = re.compile(r"((?:gpt|emb|art)://)[^/\s]+/(.+)")
REGISTRATION_FIELDS = """countries germany eu regional_restrictions account_required
phone_required country_calling_codes chinese_phone_required russian_phone_required
identity_verification business_registration credit_card_required debit_card_accepted
prepaid bank_transfer billing_account_required initial_grant paid_transition
legal_restrictions privacy_restrictions service_account_required""".split()
MODEL_FIELDS = """display_name version release_date status total_parameters active_parameters
context_window max_output_tokens input_modalities output_modalities reasoning function_calling
tool_calling structured_output json_mode streaming coding languages license weights github
huggingface quantizations engines hardware open_source open_weights local""".split()
PRICE_FIELDS = """currency unit input output cache_read cache_write reasoning request rpm tpm
daily_limit expires_at remaining""".split()


def read_sources():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def api_entries():
    return [{"path": "/models", **p} for p in read_sources()["providers"] if p["kind"] == "api"]


def official_entry(entry):
    """Match immutable origin, method path and adapter before looking up credentials."""
    expected = next((p for p in api_entries() if p["id"] == entry["id"]), None)
    if expected is not None and any(entry.get(k) != expected[k] for k in ("base_url", "path", "adapter", "auth")):
        raise ValueError("Offizieller Discovery-Endpunkt wurde verÃ¤ndert.")
    return expected


def credential_headers(entry, key, folder=""):
    if not key:
        raise ValueError("Discovery-SchlÃ¼ssel fehlt.")
    if entry["auth"] != "yandex":
        return {"Authorization": "Bearer " + key}
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", folder):
        raise ValueError("YANDEX_FOLDER_ID fehlt oder ist ungÃ¼ltig.")
    scheme = "Api-Key" if entry.get("credential_type") != "iam" else "Bearer"
    return {"Authorization": f"{scheme} {key}", "OpenAI-Project": folder}


def tokenplan_rows(payload):
    items = payload["result"]["items"]
    if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
        raise ValueError("TokenPlan-Modellliste ungültig.")
    return [{"id": item} for item in items]


def hf_baidu_page(payload, link):
    if not isinstance(payload, list):
        raise ValueError("Hub-Modellliste ungültig.")
    rows = []
    for model in payload:
        model_id = model.get("id")
        if model.get("private") or not isinstance(model_id, str) or not re.fullmatch(r"baidu/[\w.-]+", model_id, re.ASCII):
            continue
        tags = model.get("tags", [])
        license_name = next((tag.partition(":")[2] for tag in tags
                             if isinstance(tag, str) and tag.startswith("license:")), None)
        rows.append({"id": model_id, "license": license_name, "status": "listed",
                     "pipeline_tag": model.get("pipeline_tag")})
    next_page = re.search(r'<([^>]+)>\s*;\s*rel="?next"?(?:\s*[,;]|\s*$)', link, re.I)
    if not next_page:
        return rows, None
    target = urljoin("https://huggingface.co/api/models", next_page[1])
    parsed = urlsplit(target)
    if (parsed.scheme, parsed.netloc, parsed.path, parsed.fragment) != (
            "https", "huggingface.co", "/api/models", ""):
        raise ValueError("Hub-Pagination zeigt auf ein unerwartetes Ziel.")
    return rows, target


def yandex_public_rows(rows, folder):
    """Only keep documented public identifiers. Drop private deployment suffixes and raw data."""
    known = {row["id"]: row for row in read_sources()["models"] if row["provider"] == "yandex-ai-studio"}
    result = {}
    for row in rows:
        model = URI.fullmatch(row["id"])
        if model is None or row["id"].partition("://")[2].split("/", 1)[0] != folder:
            continue
        model_id = model[1] + "{folder}/" + model[2].split("@", 1)[0]
        if model_id in known:
            result[model_id] = {"id": model_id, "metadata": {}}
    return list(result.values())


def qianfan_public_rows(rows):
    # Include documented model-list fields only, excluding account limits and any extra data.
    fields = ("model_name", "status", "features", "endpoints")
    return [{"id": row["id"], "metadata": {key: row["metadata"][key] for key in fields
                                         if key in row["metadata"]}} for row in rows]


def normalize(row, checked, known=None):
    known = known or {}
    fields = {field: row.get(field, known.get(field)) for field in MODEL_FIELDS}
    return {
        **fields,
        "provider": row["provider"], "id": row["id"],
        "manufacturer": row.get("manufacturer") or known.get("manufacturer") or "unknown",
        "family": row.get("family") or known.get("family") or "unknown",
        "canonical_model": row.get("canonical_model") or known.get("canonical_model"),
        "kind": row.get("kind") or known.get("kind") or "unknown",
        "prices": {**dict.fromkeys(PRICE_FIELDS), "status": "unknown",
                   **(row.get("prices") or known.get("prices") or {})},
        "integrity_status": "unknown", "compatibility_status": "unknown",
        "source": row.get("source") or known.get("source"), "checked_on": checked,
        "catalog_status": row.get("catalog_status", "documented"),
    }


def integrity_results(root):
    results = {}
    for path in (root / "integrity-reports").glob("*.json"):
        try:
            with path.open("rb") as stream:
                report = json.loads(stream.read(65536))
            if report["schema_version"] != 1 or type(report["ok"]) is not bool:
                continue
            checked = datetime.fromisoformat(report["checked_at"])
            if checked.utcoffset() is None:
                continue
            provider, model, protocol = (report[key] for key in ("provider", "model", "protocol"))
            if not all(isinstance(value, str) and value for value in (provider, model, protocol)):
                continue
            by_protocol = results.setdefault((provider, model), {})
            if protocol not in by_protocol or checked > datetime.fromisoformat(by_protocol[protocol]["checked_at"]):
                by_protocol[protocol] = {"checked_at": checked.isoformat(),
                                         "status": "passed" if report["ok"] else "failed"}
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return results


def catalog(root):
    source = read_sources()
    providers = {p["id"]: p for p in source["providers"]}
    registry = root / "providers.json"
    if registry.is_file():
        for entry in json.loads(registry.read_text(encoding="utf-8-sig")):
            pid = entry["id"]
            providers.setdefault(pid, {"id": pid, "kind": "local_registry"})
    known = {(r["provider"], r["id"]): r for r in source["models"]}
    offers = {key: normalize(row, source["checked_on"]) for key, row in known.items()}
    for path in sorted(root.glob("*.catalog.json")):
        snapshot = json.loads(path.read_text(encoding="utf-8-sig"))
        provider = snapshot["provider"]
        pid = provider["id"]
        providers.setdefault(pid, {"id": pid, "kind": "local_registry"})
        for item in snapshot["data"]:
            model = item["id"]
            metadata = item.get("metadata") or {}
            key = (pid, model)
            if pid == "yandex-ai-studio" and key not in known:
                continue
            row = {
                "provider": pid, "id": model, "catalog_status": "discovered",
                "source": provider.get("source_url"),
                **{field: metadata[field] for field in MODEL_FIELDS if metadata.get(field) is not None},
            }
            if metadata.get("model_name") or metadata.get("name"):
                row["display_name"] = metadata.get("model_name") or metadata["name"]
            if type(metadata.get("context_length")) is int:
                row["context_window"] = metadata["context_length"]
            architecture = metadata.get("architecture")
            if isinstance(architecture, dict):
                row.update({field: architecture[field] for field in ("input_modalities", "output_modalities")
                            if isinstance(architecture.get(field), list)})
            parameters = metadata.get("supported_parameters")
            if isinstance(parameters, list):
                for field, capability in (("tools", "tool_calling"), ("reasoning", "reasoning"),
                                          ("structured_outputs", "structured_output")):
                    if field in parameters:
                        row[capability] = True
            if pid == "baidu-huggingface":
                row.update(manufacturer="Baidu", huggingface="https://huggingface.co/" + model)
                if metadata.get("license"):
                    row["license"] = metadata["license"]
            features = metadata.get("features")
            if pid == "baidu-qianfan-cn" and isinstance(features, (str, list)):
                tags = set(re.split(r"[\s,|]+", features) if isinstance(features, str) else
                           (part for part in features if isinstance(part, str)))
                row.update(tool_calling=True if "function_call" in tags else None,
                           structured_output=True if "structured_output" in tags else None)
            offers[key] = normalize(row, snapshot.get("fetched_at"), known.get(key))
            if pid == "openrouter" and model.startswith("baidu/"):
                offers[key]["manufacturer"] = "Baidu"
    legacy = root / "legacy-v4.json"
    if legacy.is_file():
        imported = json.loads(legacy.read_text(encoding="utf-8-sig"))
        for item in imported["models"]:
            pid = item["provider"].replace("alibaba-dashscope-", "alibaba-")
            key = (pid, item["id"])
            if pid == "yandex-ai-studio" or key in offers:
                continue
            row = {**item, "provider": pid, "catalog_status": "imported"}
            offers[key] = normalize(row, None)
            providers.setdefault(pid, {"id": pid, "kind": "local_registry"})
    registration = {
        pid: {**dict.fromkeys(REGISTRATION_FIELDS, "unknown"), **facts, "checked_on": source["checked_on"]}
        for pid, facts in source["registration"].items()
    }
    diagnostics = integrity_results(root)
    for key, offer in offers.items():
        evidence = diagnostics.get(key, {})
        offer["integrity_reports"] = evidence
        if evidence:
            offer["integrity_status"] = ("failed" if any(item["status"] == "failed"
                                                         for item in evidence.values()) else "passed")
    return {"schema_version": 1, "providers": list(providers.values()), "registration": registration,
            "offers": list(offers.values()), "services": source["services"]}


def main():
    parser = argparse.ArgumentParser(description="Provider- und Modellkatalog als JSON")
    parser.add_argument("--root", type=Path, default=Path(os.environ.get(
        "MODEL_CATALOG_DIR", Path.home() / "ai-model-catalog" / "discovery")))
    parser.add_argument("--filter", action="append", default=[], metavar="FELD=WERT")
    parser.add_argument("--sort", choices=("provider", "manufacturer", "family", "id", "kind",
                                          "integrity_status", "compatibility_status"), default="provider")
    args = parser.parse_args()
    result = catalog(args.root)
    fields = set(result["offers"][0]) | {"prices.status", "registration.germany", "registration.eu"}
    for expression in args.filter:
        field, sep, expected = expression.partition("=")
        if not sep or field not in fields:
            parser.error("--filter erwartet ein Katalogfeld und einen Wert")
        if field.startswith("registration."):
            name = field.split(".")[1]
            def value(offer):
                return result["registration"].get(offer["provider"], {}).get(name, "unknown")
        elif field == "prices.status":
            def value(offer):
                return offer["prices"]["status"]
        else:
            def value(offer):
                return offer[field]
        result["offers"] = [offer for offer in result["offers"]
                            if str(value(offer) if value(offer) is not None else "unknown").casefold()
                            == expected.casefold()]
    result["offers"].sort(key=lambda row: (str(row[args.sort]).casefold(), row["provider"], row["id"]))
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()

