"""Opt-in real Antigravity CLI quality cases through RouteFuse cross-run."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
OUTPUT = BASE / 'output/routefuse-antigravity-quality-live-20261231.json'
if os.environ.get('ROUTEFUSE_LIVE_CLI_MATRIX') != '1':
    raise SystemExit('Set ROUTEFUSE_LIVE_CLI_MATRIX=1; runs two authorized real Antigravity requests.')
agy = shutil.which('agy') or str(Path.home() / '.gemini/bin/agy')
if not Path(agy).is_file():
    raise SystemExit('agy is not installed')
CASES = [
    ('RF-AGY-PLAIN-001', 'Reply exactly ROUTEFUSE_AGY_PLAIN_OK. Do not use tools.', 'ROUTEFUSE_AGY_PLAIN_OK'),
    ('RF-AGY-TOOL-002', 'Use a read-only shell command to print ROUTEFUSE_AGY_TOOL_OK, then reply with that marker. Do not modify files.', 'ROUTEFUSE_AGY_TOOL_OK'),
]

def run(case_id: str, prompt: str, marker: str) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix='routefuse-agy-quality-') as root:
        result = subprocess.run([
            sys.executable, str(BASE / 'plugin/scripts/router.py'), '--root', root,
            'cross-run', 'antigravity-cli', '--print', prompt, '--output-format', 'stream-json',
            '--print-timeout', '60s', '--disable-slash-commands', '--sandbox'],
            cwd=BASE, capture_output=True, text=True, timeout=90,
            env={**os.environ, 'PATH': str(Path(agy).parent) + ':' + os.environ.get('PATH', '')},
        )
    events=[]
    for line in result.stdout.splitlines():
        try: value=json.loads(line)
        except json.JSONDecodeError: continue
        if isinstance(value, dict): events.append(value)
    completed=next((e for e in events if e.get('type')=='completed'), {})
    payload=completed.get('payload') if isinstance(completed, dict) else {}
    result_payload=payload.get('result') if isinstance(payload, dict) else {}
    response=result_payload.get('response','') if isinstance(result_payload, dict) else ''
    return {
        'caseId':case_id, 'processSuccess':result.returncode==0, 'completed':bool(completed),
        'markerObserved':marker in response, 'responseSha256':hashlib.sha256(str(response).encode()).hexdigest(),
        'responseLength':len(str(response)), 'eventTypes':[e.get('type') for e in events],
        'toolEventCount':sum(e.get('type') in ('tool_call','tool_result','client_event') for e in events),
        'stderrObserved':bool(result.stderr.strip()),
    }
reports=[run(*case) for case in CASES]
summary={'schema':1,'case':'RF-AGY-QUALITY-MATRIX-20261231','evidenceLevel':'R3','client':'Antigravity CLI 1.6.6 through RouteFuse cross-run','realProvider':True,'cases':reports,'passedCases':sum(bool(x['processSuccess'] and x['completed'] and x['markerObserved']) for x in reports),'totalCases':len(reports),'receiptScope':'hashes, lengths and event summaries only'}
OUTPUT.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(summary,ensure_ascii=False))
if summary['passedCases'] != summary['totalCases']: raise SystemExit(1)
