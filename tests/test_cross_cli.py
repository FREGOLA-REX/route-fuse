from tempfile import TemporaryDirectory
import io
import json
import stat
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]

from cpr import cross_cli
from cpr.cross_cli import (AdapterRegistry, ReadOnlyCliAdapter, discover_installed,
                           normalize_event, normalize_stream, version_at_least)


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

    def test_discovery_accepts_newer_antigravity_patch_versions(self):
        self.assertTrue(version_at_least("agy 1.6.5", (1, 6, 5)))
        self.assertTrue(version_at_least("agy 1.6.6", (1, 6, 5)))
        self.assertFalse(version_at_least("agy 1.6.4", (1, 6, 5)))

    def test_codex_events_map_to_common_lifecycle(self):
        events = list(normalize_stream("codex", [
            '{"type":"thread.started","thread_id":"t1"}\n',
            '{"type":"turn.started"}\n',
            '{"type":"item.completed","item":{"type":"agent_message","text":"OK"}}\n',
            '{"type":"turn.completed","usage":{"output_tokens":1}}\n',
        ]))
        self.assertEqual([event["type"] for event in events],
                         ["session_started", "progress", "text_delta", "completed"])

    def test_auto_run_preserves_failed_receipt_before_next_client(self):
        fake_candidates = [("codex", Path("/fake/codex")), ("antigravity-cli", Path("/fake/agy"))]
        codex_failure = subprocess.CompletedProcess([], 1, '{"type":"error"}\n', 'quota exceeded')
        agy_success = subprocess.CompletedProcess([], 0,
            '{"event":"init"}\n{"event":"result","result":{"status":"SUCCESS","response":"OK"}}\n', '')
        output = io.StringIO()
        with mock.patch("cpr.cross_cli._auto_candidates", return_value=fake_candidates), \
             mock.patch("cpr.cross_cli.subprocess.run", side_effect=[codex_failure, agy_success]), \
             redirect_stdout(output):
            code = cross_cli.auto_run(None, "Reply OK", ["codex", "antigravity-cli"], timeout=5)
        lines = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(code, 0)
        failed = next(item for item in lines if item["type"] == "attempt_failed")
        completed = next(item for item in lines if item["type"] == "auto_completed")
        self.assertEqual(failed["payload"]["reason"], "quota")
        self.assertEqual(completed["payload"]["selectedClient"], "antigravity-cli")
        self.assertEqual([item["status"] for item in completed["payload"]["attempts"]], ["failed", "success"])

    def test_real_antigravity_discovery_has_stream_only_write_boundary(self):
        clients = {item.client_id: item for item in discover_installed()}
        if "antigravity-cli" not in clients:
            self.skipTest("agy is not installed on this machine")
        item = clients["antigravity-cli"]
        self.assertTrue(version_at_least(item.version, (1, 6, 5)))
        self.assertTrue(item.capabilities.can_stream)
        self.assertFalse(item.capabilities.can_write_route)
        self.assertFalse(item.capabilities.can_restore)


if __name__ == "__main__":
    unittest.main()
