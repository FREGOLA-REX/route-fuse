from pathlib import Path
from tempfile import TemporaryDirectory
import stat
import sys
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]

from cpr.cross_cli import (AdapterRegistry, ReadOnlyCliAdapter, discover_installed,
                           normalize_event, normalize_stream)


class CrossCliTests(unittest.TestCase):
    def fake_cli(self, root: Path) -> str:
        path = root / "fake-cli"
        path.write_text("#!/bin/sh\nprintf 'antigravity 1.6.5\\n'\n")
        path.chmod(path.stat().st_mode | stat.S_IXUSR)
        return str(path)

    def test_read_only_discovery_returns_capabilities_without_write_authority(self):
        with TemporaryDirectory() as temp:
            adapter = ReadOnlyCliAdapter("antigravity", self.fake_cli(Path(temp)))
            identity = adapter.discover()
            self.assertEqual(identity.version, "antigravity 1.6.5")
            self.assertFalse(identity.capabilities.can_write_route)
            with self.assertRaisesRegex(RuntimeError, "write_adapter_not_accepted"):
                adapter.write_route({"model": "fixture"})

    def test_registry_owns_discovery_order_and_rejects_duplicate_owner(self):
        with TemporaryDirectory() as temp:
            registry = AdapterRegistry()
            registry.register(ReadOnlyCliAdapter("antigravity", self.fake_cli(Path(temp))))
            self.assertEqual(registry.discover()[0].client_id, "antigravity")
            with self.assertRaisesRegex(ValueError, "adapter_already_registered"):
                registry.register(ReadOnlyCliAdapter("antigravity", self.fake_cli(Path(temp))))

    def test_failed_discovery_is_explicit(self):
        with self.assertRaisesRegex(RuntimeError, "gemini_discovery_failed"):
            ReadOnlyCliAdapter("gemini", "/definitely/missing/gemini").discover()

    def test_gemini_stream_events_keep_client_and_tool_fields(self):
        event = normalize_event("gemini-cli", {
            "type": "tool_use", "tool_name": "read_file", "tool_id": "t1",
            "parameters": {"path": "README.md"},
        })
        self.assertEqual(event["schema"], "router.cli.event.v1")
        self.assertEqual(event["type"], "tool_call")
        self.assertEqual(event["toolName"], "read_file")
        self.assertEqual(event["arguments"]["path"], "README.md")

    def test_malformed_stream_line_is_a_diagnostic_event(self):
        events = list(normalize_stream("gemini-cli", ["{bad-json\n", '{"type":"result"}\n']))
        self.assertEqual(events[0]["type"], "malformed_event")
        self.assertEqual(events[1]["type"], "completed")

    def test_antigravity_event_field_maps_to_common_lifecycle(self):
        events = list(normalize_stream("antigravity-cli", [
            '{"event":"init","conversation_id":"c1"}\n',
            '{"event":"step_update","step_update":{"state":"DONE"}}\n',
            '{"event":"result","result":{"status":"SUCCESS"}}\n',
        ]))
        self.assertEqual([event["type"] for event in events],
                         ["session_started", "progress", "completed"])
        self.assertEqual(events[-1]["rawType"], "result")

    def test_real_antigravity_discovery_has_stream_only_write_boundary(self):
        clients = {item.client_id: item for item in discover_installed()}
        if "antigravity-cli" not in clients:
            self.skipTest("agy is not installed on this machine")
        item = clients["antigravity-cli"]
        self.assertEqual(item.version, "1.6.5")
        self.assertTrue(item.capabilities.can_stream)
        self.assertFalse(item.capabilities.can_write_route)
        self.assertFalse(item.capabilities.can_restore)


if __name__ == "__main__":
    unittest.main()
