import unittest
from unittest.mock import patch
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "plugin/scripts"), str(ROOT / "plugin/scripts/vendor")]

from routefuse import cli


class AutoSetupTests(unittest.TestCase):
    def test_auto_setup_waits_for_credentials(self):
        with patch.object(cli.Controller, "status", return_value={
            "running": True, "accounts": [], "api_keys": [], "model": "gpt-test",
        }):
            result = cli.auto_activate(object())
        self.assertEqual(result, {"auto": "pending_credentials", "activated": False})

    def test_auto_setup_requires_explicit_model_when_current_model_is_unverified(self):
        with patch.object(cli.Controller, "status", return_value={
            "running": True, "accounts": [{"name": "plan"}], "api_keys": [],
            "model": "gpt-unverified",
        }), patch.object(cli.catalog, "model_ids", return_value={"gpt-verified"}):
            result = cli.auto_activate(object())
        self.assertEqual(result["auto"], "model_selection_required")
        self.assertEqual(result["current_model"], "gpt-unverified")


if __name__ == "__main__":
    unittest.main()
