from pathlib import Path
from unittest import mock
import copy
import json
import io
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]
from routefuse import catalog, codex, engine
from routefuse.controller import Controller
from routefuse.storage import Store, save, read
from catalog_fixture import seed


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.temp.name) / "router")
        self.home = Path(self.temp.name) / "codex"
        self.home.mkdir()
        self.store.save({"codex_home": str(self.home), "gateway_port": 45678,
                         "keys": [{"id": "fixture", "label": "fixture", "key": "sk-test-" + "a" * 60}]})
        save(self.store.access_path, {"client": "fixture", "management": "fixture"})
        (self.home / "config.toml").write_text('model="fixture-model-b"\nmodel_reasoning_effort="xhigh"\n')
        seed(self.store)

    def tearDown(self):
        self.temp.cleanup()

    def test_catalog_projection_keeps_model_ids_and_tier_boundaries(self):
        state = catalog.prepare(self.store)
        routing = read(Path(state["catalog"]))
        client = read(Path(state["codex-catalog"]))
        self.assertIn("fixture-model-b", {x["id"] for x in routing["codex-pro"]})
        self.assertIn("fixture-model-b", {x["slug"] for x in client["models"]})
        self.assertNotIn("fixture-model-b", {x["id"] for x in routing["codex-free"]})
        self.assertEqual(Path(state["catalog"]).stat().st_mode & 0o777, 0o600)
        engine.render(self.store)
        self.assertEqual(read(self.store.config_path)["models"], catalog.sources(self.store))
        retry = read(self.store.config_path)["routing"]["retry"]
        self.assertEqual(retry["request-retry"], 1)
        self.assertEqual(retry["max-retry-credentials"], 8)

    def test_activation_inherits_current_model_and_writes_multiple_client_choices(self):
        with mock.patch("routefuse.engine.models", return_value=["fixture-model-b", "gpt-6.1-sol"]), \
             mock.patch.object(Controller, "status", return_value={"running": True, "accounts": ["fixture"]}), \
             mock.patch("routefuse.codex.check_competing_writer"):
            Controller(self.store).dispatch("activate", {})
        import tomlkit
        config = tomlkit.parse((self.home / "config.toml").read_text())
        self.assertEqual(config["model"], "fixture-model-b")
        self.assertEqual(config["model_reasoning_effort"], "xhigh")
        self.assertEqual(config["model_catalog_json"], str(catalog.client_path(self.store)))
        self.assertEqual({x["slug"] for x in read(catalog.client_path(self.store))["models"]}, {"fixture-model-b", "gpt-6.1-sol"})
        codex.restore(self.store)
        self.assertNotIn("model_catalog_json", (self.home / "config.toml").read_text())

    def test_unknown_models_are_rejected_without_changing_user_choice(self):
        original = (self.home / "config.toml").read_bytes()
        with mock.patch("routefuse.engine.models", return_value=["gpt-6.1-sol"]), \
             mock.patch.object(Controller, "status", return_value={"running": True, "accounts": ["fixture"]}):
            with self.assertRaises(ValueError):
                Controller(self.store).dispatch("activate", {"model": "fixture-model-b"})
        self.assertEqual((self.home / "config.toml").read_bytes(), original)

    def test_failed_directory_download_keeps_last_valid_generation(self):
        before = catalog.prepare(self.store)
        with mock.patch("routefuse.catalog.urllib.request.urlopen", side_effect=OSError):
            result = catalog.refresh(self.store)
        self.assertFalse(result["ok"])
        self.assertEqual(catalog.prepare(self.store)["generation"], before["generation"])

    def test_malformed_native_catalog_rejected(self):
        source = catalog.prepare(self.store)
        routing = read(Path(source["catalog"]))
        native = read(Path(source["codex-catalog"]))
        native["models"][0]["slug"] = "bad model\n"
        with self.assertRaises(ValueError):
            catalog.validate(routing, native)

    def test_engine_rejection_rolls_back_the_catalog_generation(self):
        previous = catalog.prepare(self.store)
        routing = read(Path(previous["catalog"]))
        native = read(Path(previous["codex-catalog"]))
        native["models"][0]["description"] += " fixture generation"
        def response(request, **_):
            value = native if request.full_url.endswith("codex_client_models.json") else routing
            return io.BytesIO(json.dumps(value).encode())
        with mock.patch("routefuse.catalog.urllib.request.urlopen", side_effect=response), \
             mock.patch("routefuse.engine.management", side_effect=RuntimeError("fixture rejection")):
            result = catalog.refresh(self.store)
        self.assertFalse(result["ok"])
        self.assertEqual(catalog.prepare(self.store)["generation"], previous["generation"])
        self.assertEqual(read(self.store.config_path)["models"], catalog.sources(self.store))

    def test_persistent_mode_accepts_disabled_at_engine_boundary_and_keeps_client_instructions(self):
        routing = {tier: [{"id": "fixture-persistent-model", "thinking": {"levels": ["low", "max"], "modes": ["persistent"]}}]
                   for tier in ("codex-free", "codex-plus", "codex-team", "codex-pro")}
        instructions = "persistent developer instructions fixture"
        client = {"models": [{
            "slug": "fixture-persistent-model", "base_instructions": "fixture",
            "display_name": "Fixture Persistent Model", "description": "fixture",
            "minimal_client_version": "0.177.0", "visibility": "list",
            "default_reasoning_level": "medium", "context_window": 128000,
            "max_context_window": 128000,
            "supported_reasoning_levels": [{"effort": "medium"}, {"effort": "persistent"}],
            "model_messages": {"persistent_instructions": instructions},
        }]}
        normalized = catalog.normalize_routing(routing, client)
        for tier in routing:
            self.assertEqual(normalized[tier][0]["thinking"]["levels"], ["disabled", "low", "max"])
        self.assertEqual(client["models"][0]["model_messages"]["persistent_instructions"], instructions)


if __name__ == "__main__":
    unittest.main()
