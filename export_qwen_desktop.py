#!/usr/bin/env python3
"""Export a separate Qwen Code settings fragment for verified free OpenRouter routes."""

import argparse
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import BadZipFile, ZipFile


OPENROUTER_BASE = "https://openrouter.ai/api/v1"
CATALOG_LIMIT = 64 * 1024 * 1024
RESPONSE_LIMIT = 8 * 1024 * 1024
FREE_ID = re.compile(r"[a-z0-9._-]+/[a-z0-9._-]+:free")
GENERATION_PATH = "/api/v1/chat/completions"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_json(stream, limit):
    body = stream.read(limit + 1)
    if len(body) > limit:
        raise ValueError("JSON überschreitet das Größenlimit.")
    document = json.loads(body)
    if not isinstance(document, dict):
        raise ValueError("JSON-Objekt erwartet.")
    return document


def archived_ids(catalog):
    if str(catalog.get("schema_version")) not in {"0.2", "3", "3.0", "4", "4.0"}:
        raise ValueError("Unbekannte Katalogversion im Modellarchiv.")
    rows = catalog.get("models")
    if not isinstance(rows, list):
        raise ValueError("Modellliste fehlt im Modellarchiv.")
    return {row["id"] for row in rows
            if isinstance(row, dict) and row.get("provider") == "openrouter"
            and isinstance(row.get("id"), str)}


def catalog_ids(root, archive):
    ids = set()
    if archive is not None:
        with ZipFile(archive) as source:
            with source.open("unified_model_catalog.json") as stream:
                ids.update(archived_ids(read_json(stream, CATALOG_LIMIT)))
    imported = root / "legacy-v4.json"
    if imported.is_file():
        with imported.open("rb") as stream:
            ids.update(archived_ids(read_json(stream, CATALOG_LIMIT)))

    # V2.2 stores one snapshot per provider. Its prices and endpoint are not trusted here.
    snapshot = root / "openrouter.catalog.json"
    if snapshot.is_file():
        with snapshot.open("rb") as stream:
            catalog = read_json(stream, CATALOG_LIMIT)
        provider = catalog.get("provider")
        rows = catalog.get("data")
        if not isinstance(provider, dict) or provider.get("id") != "openrouter" or not isinstance(rows, list):
            raise ValueError("Ungültiger OpenRouter-Snapshot.")
        ids.update(row.get("id") for row in rows
                   if isinstance(row, dict) and isinstance(row.get("id"), str))
    return {model for model in ids if FREE_ID.fullmatch(model)}


def openrouter_models():
    request = Request(OPENROUTER_BASE + "/models", headers={"Accept": "application/json"}, method="GET")
    with build_opener(NoRedirect()).open(request, timeout=30) as response:
        payload = read_json(response, RESPONSE_LIMIT)
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise ValueError("OpenRouter-Antwort enthält keine Modellliste.")
    return rows


def zero_price(value):
    try:
        return type(value) in (str, int, float) and Decimal(str(value)).is_zero()
    except InvalidOperation:
        return False


def has_value(value, expected):
    return isinstance(value, list) and expected in value


def qwen_settings(ids, rows):
    eligible = {}
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] not in ids:
            continue
        model = row["id"]
        if model in seen:
            raise ValueError("Doppelte Modell-ID in der offiziellen Modellliste.")
        seen.add(model)
        pricing = row.get("pricing")
        architecture = row.get("architecture")
        if (
            not FREE_ID.fullmatch(model)
            or not isinstance(pricing, dict)
            or not {"prompt", "completion"} <= pricing.keys()
            or not all(zero_price(value) for value in pricing.values())
            or not isinstance(architecture, dict)
            or not has_value(architecture.get("input_modalities"), "text")
            or not has_value(architecture.get("output_modalities"), "text")
            or not has_value(row.get("supported_parameters"), "tools")
            or not has_value(row.get("endpoints"), GENERATION_PATH)
        ):
            continue
        generation = {
            "extra_body": {
                "provider": {
                    "allow_fallbacks": False,
                    "max_price": {"prompt": 0, "completion": 0, "request": 0, "image": 0},
                },
            },
        }
        context = row.get("context_length")
        if type(context) is int and context > 0:
            generation["contextWindowSize"] = context
        eligible[model] = {
            "id": model,
            "name": "[Free] OpenRouter | " + model.removesuffix(":free"),
            "envKey": "OPENROUTER_API_KEY",
            "baseUrl": OPENROUTER_BASE,
            "wireApi": "chat-completions",
            "generationConfig": generation,
        }
    return {"modelProviders": {"openai": [eligible[model] for model in sorted(eligible)]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default_root = Path(os.environ.get("MODEL_CATALOG_DIR", Path.home() / "ai-model-catalog" / "discovery"))
    parser.add_argument("--root", type=Path, default=default_root, help="V2.2-Discovery-Verzeichnis")
    parser.add_argument("--catalog-zip", type=Path, help="Zusätzlicher Modellkatalog als V2-, V3- oder V4-ZIP")
    parser.add_argument("--output-dir", type=Path, help="Ausgabeordner, Standard: ROOT/configuration-preview")
    args = parser.parse_args()
    try:
        ids = catalog_ids(args.root, args.catalog_zip)
        if not ids:
            raise ValueError("Keine konkreten OpenRouter-:free-IDs im lokalen Katalog gefunden. "
                             "Gib --catalog-zip oder das passende --root an.")
        settings = qwen_settings(ids, openrouter_models())
        count = len(settings["modelProviders"]["openai"])
        if not count:
            raise ValueError(f"Keine der {len(ids)} lokalen :free-IDs erfüllt die aktuellen Exportkriterien.")
        output_dir = args.output_dir or args.root / "configuration-preview"
        output_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=output_dir,
            prefix="qwen-desktop-free.", suffix=".settings.fragment.json", delete=False,
        ) as stream:
            json.dump(settings, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        print(f"{count} von {len(ids)} OpenRouter-:free-IDs exportiert.")
        print(Path(stream.name).resolve())
        return 0
    except (OSError, ValueError, KeyError, BadZipFile) as exc:
        print(f"Qwen-Desktop-Export fehlgeschlagen: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

