import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import export_qwen_desktop as export


MODEL = "vendor/coder:free"


def catalog_row(**overrides):
    return {
        "id": MODEL,
        "pricing": {"prompt": "0", "completion": "0"},
        "architecture": {"input_modalities": ["text"], "output_modalities": ["text"]},
        "supported_parameters": ["tools"],
        "endpoints": [export.GENERATION_PATH],
        "context_length": 32768,
        **overrides,
    }


class QwenDesktopExportTest(unittest.TestCase):
    def test_intersection_and_zero_price_policy(self):
        config = export.qwen_settings({MODEL}, [catalog_row(), catalog_row(id="other/model:free")])
        rows = config["modelProviders"]["openai"]
        self.assertEqual([row["id"] for row in rows], [MODEL])
        route = rows[0]
        self.assertEqual(route["baseUrl"], export.OPENROUTER_BASE)
        self.assertEqual(route["envKey"], "OPENROUTER_API_KEY")
        self.assertNotIn("env", config)
        provider = route["generationConfig"]["extra_body"]["provider"]
        self.assertIs(provider["allow_fallbacks"], False)
        self.assertEqual(set(provider["max_price"].values()), {0})

    def test_rejects_missing_or_paid_metadata(self):
        overrides = [
            {"pricing": {"prompt": "0"}},
            {"pricing": {"prompt": "0", "completion": "0", "request": "0.001"}},
            {"pricing": {"prompt": "0", "completion": False}},
            {"supported_parameters": "tools"},
            {"architecture": {"input_modalities": ["text"], "output_modalities": ["audio"]}},
            {"endpoints": []},
        ]
        for changes in overrides:
            with self.subTest(changes=changes):
                settings = export.qwen_settings({MODEL}, [catalog_row(**changes)])
                self.assertEqual(settings["modelProviders"]["openai"], [])
        with self.assertRaises(ValueError):
            export.qwen_settings({MODEL}, [catalog_row(), catalog_row()])

    def test_legacy_zip_and_snapshot_are_combined(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "catalog.zip"
            with ZipFile(archive, "w") as contract:
                contract.writestr("unified_model_catalog.json", json.dumps({
                    "schema_version": "3.0",
                    "models": [
                        {"id": MODEL, "provider": "openrouter"},
                        {"id": "requesty/wrong:free", "provider": "requesty"},
                        {"id": "openrouter/free", "provider": "openrouter"},
                    ],
                }))
            (root / "openrouter.catalog.json").write_text(json.dumps({
                "provider": {"id": "openrouter", "base_url": "https://wrong.example"},
                "data": [{"id": "vendor/second:free"}],
            }), encoding="utf-8")
            self.assertEqual(export.catalog_ids(root, archive), {MODEL, "vendor/second:free"})

    def test_metadata_request_has_fixed_host_and_no_credentials(self):
        payload = json.dumps({"data": [catalog_row()]}).encode()
        with patch.object(export, "build_opener") as build:
            opener = build.return_value
            opener.open.return_value = io.BytesIO(payload)
            self.assertEqual(export.openrouter_models(), [catalog_row()])
            request = opener.open.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.full_url, export.OPENROUTER_BASE + "/models")
        self.assertEqual(request.header_items(), [("Accept", "application/json")])


if __name__ == "__main__":
    unittest.main()
