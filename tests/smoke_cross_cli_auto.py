"""Real cross-CLI automatic failover E2E.

The first case uses the local Codex JSONL protocol. The second deliberately
starts at Gemini CLI so its native authentication boundary is exercised before
the same request is retried through a real Antigravity CLI process.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]


def public_attempts(value: object) -> list[dict[str, object]]:
    """Keep real-client receipts useful without publishing local paths."""
    if not isinstance(value, list):
        return []
    result: list[dict[str, object]] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        safe = dict(item)
        executable = safe.pop("executable", None)
        if isinstance(executable, str) and executable:
            safe["executableName"] = Path(executable).name
        result.append(safe)
    return result


def run_case(prompt: str, clients: str, timeout: int) -> tuple[int, list[dict[str, object]], str]:
    with tempfile.TemporaryDirectory(prefix="routefuse-cross-auto-") as root:
        process = subprocess.run(
            [sys.executable, str(BASE / "plugin/scripts/router.py"), "--root", root,
             "cross-auto-run", prompt, "--clients", clients, "--timeout", str(timeout)],
            cwd=BASE, capture_output=True, text=True, timeout=timeout + 30,
            env={**__import__("os").environ,
                 "PATH": ":".join(filter(None, [str(Path.home() / ".gemini/bin"),
                                                  str(Path.home() / ".local/bin"),
                                                  __import__("os").environ.get("PATH", "")]))},
        )
    events: list[dict[str, object]] = []
    for line in process.stdout.splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict):
            events.append(item)
    return process.returncode, events, process.stderr


def main() -> None:
    if not shutil.which("codex"):
        raise SystemExit("codex is not installed")
    if not (Path.home() / ".gemini/bin/agy").is_file():
        raise SystemExit("agy is not installed")

    codex_code, codex_events, codex_stderr = run_case(
        "Reply exactly CROSS_AUTO_CODEX_OK. Do not use tools.", "codex", 90)
    codex_completed = next((item for item in codex_events if item.get("type") == "auto_completed"), None)
    codex_payload = (codex_completed or {}).get("payload") if isinstance(codex_completed, dict) else {}
    codex_checks = {
        "process_success": codex_code == 0,
        "selected_codex": isinstance(codex_payload, dict) and codex_payload.get("selectedClient") == "codex",
        "codex_events_normalized": any(item.get("client") == "codex" and item.get("type") == "completed"
                                        for item in codex_events),
    }

    fallback_code, fallback_events, fallback_stderr = run_case(
        "Reply exactly CROSS_AUTO_FALLBACK_OK. Do not use tools.",
        "gemini-cli,antigravity-cli", 60)
    fallback_completed = next((item for item in fallback_events if item.get("type") == "auto_completed"), None)
    fallback_failed = next((item for item in fallback_events if item.get("type") == "attempt_failed"), None)
    fallback_payload = (fallback_completed or {}).get("payload") if isinstance(fallback_completed, dict) else {}
    fallback_checks = {
        "process_success": fallback_code == 0,
        "gemini_attempt_recorded": isinstance(fallback_failed, dict)
        and fallback_failed.get("client") == "gemini-cli",
        "selected_antigravity": isinstance(fallback_payload, dict)
        and fallback_payload.get("selectedClient") == "antigravity-cli",
        "antigravity_completed": any(item.get("client") == "antigravity-cli"
                                      and item.get("type") == "completed" for item in fallback_events),
    }
    summary = {
        "codex": {"checks": codex_checks,
                  "eventTypes": [item.get("type") for item in codex_events],
                  "attempts": public_attempts(codex_payload.get("attempts"))
                  if isinstance(codex_payload, dict) else []},
        "fallback": {"checks": fallback_checks,
                      "eventTypes": [item.get("type") for item in fallback_events],
                      "attempts": public_attempts(fallback_payload.get("attempts"))
                      if isinstance(fallback_payload, dict) else []},
        "stderrObserved": bool(codex_stderr.strip() or fallback_stderr.strip()),
    }
    print(json.dumps(summary, ensure_ascii=False))
    if not all(codex_checks.values()) or not all(fallback_checks.values()):
        if codex_stderr.strip() or fallback_stderr.strip():
            print((codex_stderr + fallback_stderr)[-4000:], file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
