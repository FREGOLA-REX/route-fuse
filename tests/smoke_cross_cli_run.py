"""Real Router-managed Antigravity stream-json E2E.

This intentionally runs through the public `router.py cross-run` boundary and
checks the normalized lifecycle, rather than invoking agy directly.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]


def main() -> None:
    executable = shutil.which("agy") or str(Path.home() / ".gemini/bin/agy")
    if not Path(executable).is_file():
        raise SystemExit("agy is not installed")
    prompt = "Reply exactly ROUTER_CROSS_RUN_OK. Do not use tools."
    with tempfile.TemporaryDirectory(prefix="routefuse-cross-run-") as root:
        process = subprocess.run(
            [sys.executable, str(BASE / "plugin/scripts/router.py"), "--root", root,
             "cross-run", "antigravity-cli", "--print", prompt,
             "--output-format", "stream-json", "--print-timeout", "45s",
             "--disable-slash-commands", "--sandbox"],
            cwd=BASE, capture_output=True, text=True, timeout=90,
            env={**__import__("os").environ, "PATH": str(Path(executable).parent) + ":" +
                 __import__("os").environ.get("PATH", "")}, check=False)
    events = []
    for line in process.stdout.splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict) and item.get("schema") == "router.cli.event.v1":
            events.append(item)
    types = [item.get("type") for item in events]
    completed = next((item for item in events if item.get("type") == "completed"), None)
    response = (((completed or {}).get("payload") or {}).get("result") or {}).get("response", "")
    checks = {
        "process_success": process.returncode == 0,
        "normalized_schema": bool(events) and all(item.get("client") == "antigravity-cli" for item in events),
        "session_started": "session_started" in types,
        "progress": "progress" in types,
        "completed": completed is not None,
        "expected_response": response.strip() == "ROUTER_CROSS_RUN_OK",
    }
    response_hash = hashlib.sha256(response.encode()).hexdigest()
    print(json.dumps({"checks": checks, "eventTypes": types,
                      "responseSha256": response_hash, "responseLength": len(response)},
                     ensure_ascii=False))
    if not all(checks.values()):
        if process.stderr.strip():
            print(process.stderr[-2000:], file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
