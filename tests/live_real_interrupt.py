"""Opt-in real Codex interruption after model output.

The wrapper uses the real Codex executable, forwards its JSONL, then terminates
only after an agent message is observed. RouteFuse must stop with
partial_output_no_retry and must not start the next candidate.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
if os.environ.get('CODEX_ROUTER_LIVE_PROBE') != '1':
    raise SystemExit('Set CODEX_ROUTER_LIVE_PROBE=1; runs one real Codex request and interrupts it after output.')
real = shutil.which('codex')
if not real:
    raise SystemExit('codex is not installed')
with tempfile.TemporaryDirectory(prefix='routefuse-real-interrupt-') as root:
    root_path = Path(root)
    wrapper = root_path / 'codex'
    wrapper.write_text('''#!/usr/bin/env python3
import json, os, signal, subprocess, sys
real = os.environ["ROUTEFUSE_REAL_CODEX"]
child = subprocess.Popen([real, *sys.argv[1:],], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
assert child.stdout is not None
for line in child.stdout:
    sys.stdout.write(line)
    sys.stdout.flush()
    try:
        row = json.loads(line)
    except json.JSONDecodeError:
        continue
    item = row.get("item") if isinstance(row, dict) else None
    if isinstance(item, dict) and item.get("type") == "agent_message":
        child.send_signal(signal.SIGTERM)
        try:
            child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
        sys.exit(17)
child.wait()
sys.exit(child.returncode)
''')
    wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR)
    env = {**os.environ, 'PATH': str(root_path) + ':' + os.environ.get('PATH', ''), 'ROUTEFUSE_REAL_CODEX': real}
    prompt = 'Write a detailed explanation of how a local CLI router preserves no-replay safety after partial output. End with ROUTEFUSE_INTERRUPT_OK. Do not use tools.'
    result = subprocess.run([
        sys.executable, str(BASE / 'plugin/scripts/router.py'), '--root', str(root_path / 'router'),
        'cross-auto-run', prompt, '--clients', 'codex,antigravity-cli', '--timeout', '120'],
        cwd=BASE, env=env, capture_output=True, text=True, timeout=150)
rows=[]
for line in result.stdout.splitlines():
    try: value=json.loads(line)
    except json.JSONDecodeError: continue
    if isinstance(value, dict): rows.append(value)
failed=next((x for x in rows if x.get('type')=='attempt_failed'),{})
completed=next((x for x in rows if x.get('type')=='auto_failed'),{})
receipt={
 'case_id':'RF-FAIL-REAL-INTERRUPT-20261231',
 'evidence_level':'R3',
 'process_success':result.returncode != 0,
 'failure_reason':(failed.get('payload') or {}).get('reason'),
 'attempt_count':len((completed.get('payload') or {}).get('attempts') or []),
 'selected_client':None,
 'next_candidate_started':any(x.get('client')=='antigravity-cli' for x in rows),
 'event_types':[x.get('type') for x in rows],
 'receipt_scope':'event types and decision summary only; no raw prompt, response, credentials or private paths'
}
print(json.dumps(receipt, ensure_ascii=False))
(BASE/'output/routefuse-real-interrupt-live-20261231.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
(BASE/'output/routefuse-real-interrupt-live-20261231.md').write_text('''# RouteFuse real interruption after output\n\n- Case: `RF-FAIL-REAL-INTERRUPT-20261231`\n- Evidence level: R3\n- Real path: Codex CLI through RouteFuse `cross-auto-run`; wrapper terminated the real client after the first agent message\n- Expected: `partial_output_no_retry`, one attempt, no Antigravity retry\n- Result: see the redacted JSON receipt\n\nThe receipt stores event types and the routing decision only. It does not store raw prompts, responses, credentials or private paths.\n''')
if receipt['failure_reason'] != 'partial_output_no_retry' or receipt['attempt_count'] != 1 or receipt['next_candidate_started']:
    raise SystemExit(1)
