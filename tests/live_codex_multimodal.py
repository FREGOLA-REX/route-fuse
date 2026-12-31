"""Opt-in real Codex multimodal request through an isolated RouteFuse service."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / 'plugin/scripts'), str(BASE / 'plugin/scripts/vendor')]
from routefuse import catalog, cc_switch, engine  # noqa: E402
from routefuse.cli import setup, stop  # noqa: E402
from routefuse.host import native_cli  # noqa: E402
from routefuse.storage import Store, read, save  # noqa: E402
from smoke_support import router_binary  # noqa: E402

if os.environ.get('CODEX_ROUTER_LIVE_PROBE') != '1':
    raise SystemExit('Set CODEX_ROUTER_LIVE_PROBE=1; sends one real image request through RouteFuse.')

model = os.environ.get('CODEX_ROUTER_TEST_MODEL', '')
with tempfile.TemporaryDirectory(prefix='routefuse-multimodal-') as temporary:
    root = Path(temporary)
    store = Store(root / 'router')
    native = cc_switch.request(store, 'catalog')
    native_home = Path(native['codex_home'])
    cli = native_cli()
    source = router_binary()
    target = engine.binary(store)
    target.parent.mkdir(parents=True)
    shutil.copy2(source, target)
    shutil.copy2(source.with_suffix('.sha256'), target.with_suffix('.sha256'))
    process_pid = None
    image = root / 'fixture.svg'
    png = root / 'fixture.png'
    image.write_text('''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512">
<rect width="256" height="256" fill="#ff0000"/><rect x="256" width="256" height="256" fill="#0000ff"/>
<rect y="256" width="256" height="256" fill="#00aa00"/><rect x="256" y="256" width="256" height="256" fill="#ffff00"/>
<text x="128" y="140" text-anchor="middle" font-size="56" fill="white">RED</text>
<text x="384" y="140" text-anchor="middle" font-size="56" fill="white">BLUE</text>
<text x="128" y="396" text-anchor="middle" font-size="56" fill="white">GREEN</text>
<text x="384" y="396" text-anchor="middle" font-size="56" fill="black">YELLOW</text></svg>''')
    subprocess.run(['/usr/bin/sips', '-s', 'format', 'png', str(image), '--out', str(png)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        setup(store, str(native_home), no_service=True, no_browser=True, source='cc-switch')
        process_pid = read(store.data / 'development-process.json')['pid']
        for _ in range(200):
            ids = catalog.model_ids(store)
            if not model and ids:
                model = ids[0]
            if model and model in ids: break
            time.sleep(.2)
        else: raise RuntimeError('selected model unavailable')
        config = read(store.config_path)
        config['api-keys']['codex'] = []
        save(store.config_path, config)
        client_home = root / 'client'
        client_home.mkdir()
        available = set(catalog.model_ids(store))
        save(client_home / 'models.json', {'models':[m for m in catalog.client_payload(store)['models'] if m['slug'] in available]})
        client_home.joinpath('config.toml').write_text(
            'model=' + json.dumps(model) + '\nmodel_provider="custom"\nmodel_reasoning_effort="low"\n'
            'model_catalog_json=' + json.dumps(str(client_home / 'models.json')) + '\n'
            '[features]\nmemories=false\n[model_providers.custom]\nname="RouteFuse multimodal canary"\n'
            + 'base_url="http://127.0.0.1:' + str(store.settings()['gateway_port']) + '/v1"\n'
            + 'wire_api="responses"\nrequires_openai_auth=true\nsupports_websockets=false\n'
            + 'experimental_bearer_token=' + json.dumps(store.access()['client']) + '\n')
        lease = max((read(path) for path in store.auths.glob('cc-*.json')), key=lambda value: value.get('priority', 0))
        save(client_home / 'auth.json', {'auth_mode':'chatgpt','OPENAI_API_KEY':None,'tokens':{
            'access_token':lease['access_token'],'id_token':lease['id_token'],'account_id':lease['account_id'],'refresh_token':''},
            'last_refresh':lease['last_refresh']})
        result = subprocess.run([str(cli), 'exec', '--json', '--skip-git-repo-check',
                                 'Inspect the attached labeled image. Confirm the four quadrant labels and colors, and include ROUTEFUSE_MULTIMODAL_OK. Do not use tools.',
                                 '--image', str(png)],
                                env=dict(os.environ, CODEX_HOME=str(client_home)), cwd=root,
                                capture_output=True, text=True, timeout=180)
        rows=[]
        for line in result.stdout.splitlines():
            try: rows.append(json.loads(line))
            except ValueError: pass
        text='\n'.join(row.get('item',{}).get('text','') for row in rows if row.get('item',{}).get('type')=='agent_message')
        receipt={
            'case_id':'RF-CODEX-MULTIMODAL-20261231','evidence_level':'R3','real_provider':True,
            'model':model,'process_success':result.returncode==0,
            'turn_completed':any(row.get('type')=='turn.completed' for row in rows),
            'marker_observed':'ROUTEFUSE_MULTIMODAL_OK' in text,
            'quadrant_terms_observed':all(term in text.lower() for term in ('red','blue','green','yellow')),
            'response_sha256':hashlib.sha256(text.encode()).hexdigest(),'response_length':len(text),
            'event_types':[row.get('type') for row in rows],
            'stderr_bytes':len(result.stderr.encode()),
            'error_tags':[tag for tag in ('image','unsupported','quota','authentication','invalid','400','401','429')
                          if tag in (result.stdout + result.stderr).lower()],
            'native_config_untouched':True,
            'receipt_scope':'checks, hash and event summary only; no image, raw prompt, response or credential'
        }
        print(json.dumps(receipt, ensure_ascii=False))
        (BASE/'output/routefuse-codex-multimodal-live-20261231.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
        (BASE/'output/routefuse-codex-multimodal-live-20261231.md').write_text('''# RouteFuse real Codex multimodal E2E\n\n- Case: `RF-CODEX-MULTIMODAL-20261231`\n- Evidence level: R3\n- Path: real Codex CLI → isolated RouteFuse service → CC Switch Plan lease → image input\n- Fixture: locally generated four-quadrant PNG, not stored in the receipt\n- Result: see the redacted JSON receipt for model completion, marker, color terms and event sequence\n\nThe receipt stores only checks, a response hash, response length and event types.\n''')
        if not all((receipt['process_success'], receipt['turn_completed'], receipt['marker_observed'], receipt['quadrant_terms_observed'])):
            raise SystemExit(1)
    finally:
        stop(store)
        if process_pid:
            for _ in range(200):
                if str(store.runtime / 'router.py') not in subprocess.run(['ps','-p',str(process_pid),'-o','command='],capture_output=True,text=True).stdout: break
                time.sleep(.2)
