from tempfile import TemporaryDirectory
import io
import json
import tempfile
import stat
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]

from routefuse import cross_cli
from routefuse.cross_cli import (AdapterRegistry, ReadOnlyCliAdapter, discover_installed,
                           normalize_event, normalize_stream, version_at_least,
                           _native_auth_snapshot, _attempt_succeeded, _failure_next_action)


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

    def test_auth_snapshot_reports_presence_without_reading_credentials(self):
        with TemporaryDirectory() as temp:
            home = Path(temp)
            gemini = home / ".gemini"
            gemini.mkdir()
            (gemini / "google_accounts.json").write_text('{"active":"redacted@example.test"}')
            (gemini / "oauth_creds.json").write_text('{"access_token":"must-not-be-read"}')
            result = _native_auth_snapshot("gemini-cli", gemini, home)
            self.assertEqual(result["status"], "credential_present_unverified")
            self.assertNotIn("access_token", repr(result))

    def test_auth_snapshot_requires_native_login_when_state_is_missing(self):
        with TemporaryDirectory() as temp:
            result = _native_auth_snapshot("antigravity-cli", Path(temp) / ".gemini", Path(temp))
            self.assertEqual(result["status"], "native_login_required")

    def test_codex_events_map_to_common_lifecycle(self):
        events = list(normalize_stream("codex", [
            '{"type":"thread.started","thread_id":"t1"}\n',
            '{"type":"turn.started"}\n',
            '{"type":"item.completed","item":{"type":"agent_message","text":"OK"}}\n',
            '{"type":"turn.completed","usage":{"output_tokens":1}}\n',
        ]))
        self.assertEqual([event["type"] for event in events],
                         ["session_started", "progress", "text_delta", "completed"])

    def test_codex_warning_items_are_not_reported_as_failures(self):
        events = list(normalize_stream("codex", [
            '{"type":"item.completed","item":{"type":"error","severity":"warning","message":"deprecated setting"}}\n',
            '{"type":"item.completed","item":{"type":"error","severity":"error","message":"request failed"}}\n',
        ]))
        self.assertEqual([event["type"] for event in events], ["warning", "error"])
        self.assertEqual(events[0]["severity"], "warning")

    def test_normalized_events_redact_home_and_temporary_path_prefixes(self):
        home_path = str(Path.home() / "private" / "workspace")
        temp_path = str(Path(tempfile.gettempdir()) / "routefuse-secret")
        event = normalize_event("antigravity-cli", {
            "event": "init", "cwd": home_path, "temporary": temp_path,
            "nested": {"path": home_path},
        })
        encoded = json.dumps(event)
        self.assertNotIn(str(Path.home()), encoded)
        self.assertNotIn(str(Path(tempfile.gettempdir())), encoded)
        self.assertIn("<home>", encoded)
        self.assertIn("<tmp>", encoded)

    def test_gemini_missing_completion_status_does_not_succeed(self):
        self.assertFalse(_attempt_succeeded("gemini-cli", [
            {"type": "completed", "payload": {}}
        ], 0))
        self.assertTrue(_attempt_succeeded("gemini-cli", [
            {"type": "completed", "payload": {"status": "success"}}
        ], 0))

    def test_auth_failure_receipt_has_client_specific_next_action(self):
        action = _failure_next_action("gemini-cli", "auth")
        self.assertIn("GEMINI_API_KEY", action)
        self.assertIn("Google Cloud or Enterprise", action)
        self.assertIn("GOOGLE_CLOUD_PROJECT", action)
        self.assertIn("Antigravity CLI (agy)", action)

    def test_auto_run_preserves_failed_receipt_before_next_client(self):
        fake_candidates = [("codex", Path("/fake/codex")), ("antigravity-cli", Path("/fake/agy"))]
        codex_failure = subprocess.CompletedProcess([], 1, '{"type":"error"}\n', 'quota exceeded')
        agy_success = subprocess.CompletedProcess([], 0,
            '{"event":"init"}\n{"event":"result","result":{"status":"SUCCESS","response":"OK"}}\n', '')
        output = io.StringIO()
        with mock.patch("routefuse.cross_cli._auto_candidates", return_value=fake_candidates), \
             mock.patch("routefuse.cross_cli.subprocess.run", side_effect=[codex_failure, agy_success]), \
             redirect_stdout(output):
            code = cross_cli.auto_run(None, "Reply OK", ["codex", "antigravity-cli"], timeout=5)
        lines = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(code, 0)
        failed = next(item for item in lines if item["type"] == "attempt_failed")
        completed = next(item for item in lines if item["type"] == "auto_completed")
        self.assertEqual(failed["payload"]["reason"], "quota")
        self.assertEqual(completed["payload"]["selectedClient"], "antigravity-cli")
        self.assertEqual([item["status"] for item in completed["payload"]["attempts"]], ["failed", "success"])

    def test_auto_run_stops_after_partial_output_instead_of_replaying(self):
        fake_candidates = [("codex", Path("/fake/codex")), ("antigravity-cli", Path("/fake/agy"))]
        partial = subprocess.CompletedProcess(
            [], 1, '{"type":"item.completed","item":{"type":"agent_message","text":"partial"}}\n',
            "stream interrupted")
        agy_success = subprocess.CompletedProcess([], 0,
            '{"event":"result","result":{"status":"SUCCESS","response":"OK"}}\n', '')
        output = io.StringIO()
        with mock.patch("routefuse.cross_cli._auto_candidates", return_value=fake_candidates), \
             mock.patch("routefuse.cross_cli.subprocess.run", side_effect=[partial, agy_success]) as runner, \
             redirect_stdout(output):
            code = cross_cli.auto_run(None, "Reply OK", ["codex", "antigravity-cli"], timeout=5)
        lines = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(code, 1)
        self.assertEqual(runner.call_count, 1)
        failed = next(item for item in lines if item["type"] == "attempt_failed")
        completed = next(item for item in lines if item["type"] == "auto_failed")
        self.assertEqual(failed["payload"]["reason"], "partial_output_no_retry")
        self.assertEqual(len(completed["payload"]["attempts"]), 1)

    def test_auto_run_timeout_with_byte_output_keeps_failover_receipt_serializable(self):
        fake_candidates = [("gemini-cli", Path("/fake/gemini"))]
        output = io.StringIO()
        timeout = subprocess.TimeoutExpired(["gemini"], 1, output=b"not-json\n",
                                             stderr=b"login required")
        with mock.patch("routefuse.cross_cli._auto_candidates", return_value=fake_candidates), \
             mock.patch("routefuse.cross_cli.subprocess.run", side_effect=timeout), \
             redirect_stdout(output):
            code = cross_cli.auto_run(None, "Reply OK", ["gemini-cli"], timeout=1)
        lines = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(code, 1)
        failed = next(item for item in lines if item["type"] == "attempt_failed")
        self.assertEqual(failed["payload"]["returnCode"], 124)
        self.assertEqual(failed["payload"]["reason"], "auth")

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
