"""Opt-in real Codex quality cases through the RouteFuse cross-CLI boundary."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
OUTPUT = BASE / "output/routefuse-codex-quality-live-20261231.json"

if os.environ.get("CODEX_ROUTER_LIVE_PROBE") != "1":
    raise SystemExit("Set CODEX_ROUTER_LIVE_PROBE=1; runs four authorized real Codex requests.")

CASES = [
    ("RF-CODEX-PLAIN-001", "Reply exactly ROUTEFUSE_CASE_PLAIN_OK. Do not use tools.", "ROUTEFUSE_CASE_PLAIN_OK"),
    ("RF-CODEX-BILINGUAL-002", "用一句中文和一句 English 回复，并包含 ROUTEFUSE_CASE_BILINGUAL_OK。不要使用工具。", "ROUTEFUSE_CASE_BILINGUAL_OK"),
    ("RF-CODEX-TOOL-003", "Use a read-only shell command to print ROUTEFUSE_CASE_TOOL_OK, then reply with that marker. Do not modify files.", "ROUTEFUSE_CASE_TOOL_OK"),
    ("RF-CODEX-LONG-004", "Read the following context and reply exactly ROUTEFUSE_CASE_LONG_OK. Do not use tools.\n" + ("context-token-" * 1400), "ROUTEFUSE_CASE_LONG_OK"),
]


def run_case(case_id: str, prompt: str, marker: str) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="routefuse-codex-quality-") as root:
        result = subprocess.run(
            [sys.executable, str(BASE / "plugin/scripts/router.py"), "--root", root,
             "cross-auto-run", prompt, "--clients", "codex", "--timeout", "120"],
            cwd=BASE, capture_output=True, text=True, timeout=150,
            env={**os.environ, "PATH": ":".join(filter(None, [
                str(Path.home() / ".gemini/bin"), str(Path.home() / ".local/bin"), os.environ.get("PATH", "")
            ]))},
        )
    events: list[dict[str, object]] = []
    for line in result.stdout.splitlines():
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            events.append(value)
    text_parts: list[str] = []
    item_types: list[str] = []
    for event in events:
        payload = event.get("payload")
        if not isinstance(payload, dict):
            continue
        item = payload.get("item")
        if not isinstance(item, dict):
            continue
        item_type = item.get("type")
        if isinstance(item_type, str):
            item_types.append(item_type)
        if item_type == "agent_message" and isinstance(item.get("text"), str):
            text_parts.append(item["text"])
    response = "\n".join(text_parts)
    completed = any(event.get("type") == "completed" and event.get("client") == "codex" for event in events)
    warnings = sum(event.get("type") == "warning" for event in events)
    return {
        "caseId": case_id,
        "processSuccess": result.returncode == 0,
        "completed": completed,
        "markerObserved": marker in response,
        "responseSha256": hashlib.sha256(response.encode()).hexdigest(),
        "responseLength": len(response),
        "eventTypes": [event.get("type") for event in events],
        "itemTypes": item_types,
        "warningCount": warnings,
        "stderrObserved": bool(result.stderr.strip()),
    }


reports = [run_case(*case) for case in CASES]
summary = {
    "schema": 1,
    "case": "RF-CODEX-QUALITY-MATRIX-20261231",
    "evidenceLevel": "R3",
    "client": "Codex through RouteFuse cross-auto-run",
    "realProvider": True,
    "cases": reports,
    "passedCases": sum(bool(item["processSuccess"] and item["completed"] and item["markerObserved"]) for item in reports),
    "totalCases": len(reports),
    "receiptScope": "hashes, lengths and event summaries only; no raw prompt, response, credential or private path",
}
OUTPUT.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(summary, ensure_ascii=False))
if summary["passedCases"] != summary["totalCases"]:
    raise SystemExit(1)
