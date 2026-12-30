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
from routefuse.cross_cli import discover_installed, normalize_stream  # noqa: E402


def main() -> None:
    executable = shutil.which("gemini") or str(Path.home() / ".local/bin/gemini")
    version = subprocess.run((executable, "--version"), capture_output=True,
                             text=True, timeout=20, check=False)
    help_result = subprocess.run((executable, "--help"), capture_output=True,
                                 text=True, timeout=20, check=False)
    version_text = (version.stdout or version.stderr).strip().splitlines()[0]
    help_text = help_result.stdout + help_result.stderr
    with tempfile.TemporaryDirectory(prefix="routefuse-gemini-probe-") as cwd:
        try:
            live = subprocess.run(
                (executable, "--prompt", "Reply exactly OK. Do not use tools.",
                 "--output-format", "stream-json", "--skip-trust"),
                cwd=cwd, capture_output=True, text=True, timeout=45, check=False)
            live_stdout, live_stderr, live_returncode = live.stdout, live.stderr, live.returncode
        except subprocess.TimeoutExpired as error:
            # A native login can open a browser and wait for its local OAuth
            # callback.  Preserve that real boundary as evidence instead of
            # crashing the probe or claiming a model response.
            live_stdout = error.stdout.decode(errors="replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
            live_stderr = error.stderr.decode(errors="replace") if isinstance(error.stderr, bytes) else (error.stderr or "")
            live_returncode = 124
    lines = [line for line in live_stdout.splitlines() if line.strip()]
    events = list(normalize_stream("gemini-cli", lines))
    native_error = (live_stdout + live_stderr).lower()
    auth_boundary = live_returncode != 0 and any(
        marker in native_error for marker in ("authentication", "no longer supported", "code assist",
                                               "opening authentication page", "oauth", "login"))
    discovered = {item.client_id: item.to_dict() for item in discover_installed()}
    checks = {
        "version": version.returncode == 0 and version_text == "0.74.1",
        "stream_json_help": "stream-json" in help_text,
        "discovered": "gemini-cli" in discovered,
        "native_request_reached_cli": live_returncode == 0 or auth_boundary,
        "native_auth_boundary_recorded": auth_boundary or any(
            event.get("type") in ("completed", "error") for event in events),
    }
    print(json.dumps({"version": version_text, "discovered": discovered,
                      "nativeExit": live_returncode,
                      "eventTypes": [event.get("type") for event in events],
                      "checks": checks,
                      "nativeBoundary": "auth" if auth_boundary else "response_or_protocol"},
                     ensure_ascii=False))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
