"""Real Gemini CLI protocol and native-auth boundary probe."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]
from cpr.cross_cli import discover_installed, normalize_stream  # noqa: E402


def main() -> None:
    executable = shutil.which("gemini") or str(Path.home() / ".local/bin/gemini")
    version = subprocess.run((executable, "--version"), capture_output=True,
                             text=True, timeout=20, check=False)
    help_result = subprocess.run((executable, "--help"), capture_output=True,
                                 text=True, timeout=20, check=False)
    version_text = (version.stdout or version.stderr).strip().splitlines()[0]
    help_text = help_result.stdout + help_result.stderr
    with tempfile.TemporaryDirectory(prefix="cpr-gemini-probe-") as cwd:
        live = subprocess.run(
            (executable, "--prompt", "Reply exactly OK. Do not use tools.",
             "--output-format", "stream-json", "--skip-trust"),
            cwd=cwd, capture_output=True, text=True, timeout=45, check=False)
    lines = [line for line in live.stdout.splitlines() if line.strip()]
    events = list(normalize_stream("gemini-cli", lines))
    native_error = (live.stdout + live.stderr).lower()
    auth_boundary = live.returncode != 0 and any(
        marker in native_error for marker in ("authentication", "no longer supported", "code assist"))
    discovered = {item.client_id: item.to_dict() for item in discover_installed()}
    checks = {
        "version": version.returncode == 0 and version_text == "0.74.1",
        "stream_json_help": "stream-json" in help_text,
        "discovered": "gemini-cli" in discovered,
        "native_request_reached_cli": live.returncode == 0 or auth_boundary,
        "native_auth_boundary_recorded": auth_boundary or any(
            event.get("type") in ("completed", "error") for event in events),
    }
    print(json.dumps({"version": version_text, "discovered": discovered,
                      "nativeExit": live.returncode,
                      "eventTypes": [event.get("type") for event in events],
                      "checks": checks,
                      "nativeBoundary": "auth" if auth_boundary else "response_or_protocol"},
                     ensure_ascii=False))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
