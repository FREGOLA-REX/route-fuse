"""Opt-in real Plan persistent-mode canary through the CC Switch bridge."""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor"), str(BASE / "tests")]
from routefuse import catalog, cc_switch, engine
from routefuse.cli import setup, stop
from routefuse.host import native_cli
from routefuse.storage import Store, save, read
from smoke_support import router_binary

if os.environ.get("CODEX_ROUTER_LIVE_PROBE") != "1":
    raise SystemExit("Opt in with CODEX_ROUTER_LIVE_PROBE=1; uses one authorized real Plan request.")

model = os.environ.get("CODEX_ROUTER_TEST_MODEL", "")
with tempfile.TemporaryDirectory(prefix="cc-persistent-live-") as temporary:
    root = Path(temporary)
    store = Store(root / "router")
    discovery = cc_switch.request(store, "catalog")
    native_home = Path(discovery["codex_home"])
    before = hashlib.sha256((native_home / "config.toml").read_bytes()).hexdigest()
    cli = native_cli(os.environ.get("CODEX_ROUTER_TEST_CLI"))
    target = engine.binary(store)
    target.parent.mkdir(parents=True)
    source = router_binary()
    shutil.copy2(source, target)
    shutil.copy2(source.with_suffix(".sha256"), target.with_suffix(".sha256"))
    process_pid = None
    try:
        setup(store, str(native_home), no_service=True, no_browser=True, source="cc-switch")
        process_pid = read(store.data / "development-process.json")["pid"]
        for _ in range(200):
            status = cc_switch.source_status(store)
            ids = catalog.model_ids(store)
            if not model and ids:
                persistent_ids = [
                    item.get("slug") for item in catalog.client_payload(store).get("models", [])
                    if item.get("slug") in ids
                    and (item.get("model_messages") or {}).get("persistent_instructions")
                ]
                if persistent_ids:
                    model = persistent_ids[0]
            if (any(x.get("leased") for x in status.get("accounts", []))
                    and model and model in ids):
                break
            time.sleep(.2)
        else:
            raise RuntimeError("No valid linked Plan lease or selected model for persistent canary.")
        config = read(store.config_path)
        config["api-keys"]["codex"] = []
        save(store.config_path, config)
        time.sleep(1)
        client_home = root / "isolated-client"
        client_home.mkdir()
        available = set(catalog.model_ids(store))
        save(client_home / "models.json", {"models": [m for m in catalog.client_payload(store)["models"] if m["slug"] in available]})
        (client_home / "config.toml").write_text(
            "model=" + json.dumps(model) + "\nmodel_catalog_json=" + json.dumps(str(client_home / "models.json")) + "\n"
            'model_provider="custom"\nmodel_reasoning_effort="persistent"\nservice_tier="default"\n'
            '[features]\nmemories=false\n'
            '[model_providers.custom]\nname="Persistent linked canary"\n'
            + 'base_url="http://127.0.0.1:' + str(store.settings()["gateway_port"]) + '/v1"\n'
            + 'wire_api="responses"\nrequires_openai_auth=true\nsupports_websockets=false\n'
            + 'experimental_bearer_token="' + store.access()["client"] + '"\n')
        lease = max((read(path) for path in store.auths.glob("cc-*.json")), key=lambda value: value.get("priority", 0))
        save(client_home / "auth.json", {"auth_mode": "chatgpt", "OPENAI_API_KEY": None,
             "tokens": {"access_token": lease["access_token"], "id_token": lease["id_token"],
                        "account_id": lease["account_id"], "refresh_token": ""},
             "last_refresh": lease["last_refresh"]})
        result = subprocess.run([str(cli), "exec", "--json", "--skip-git-repo-check",
                                 "Reply exactly PERSISTENT_OK. Do not use tools."],
                                env=dict(os.environ, CODEX_HOME=str(client_home)), cwd=root,
                                capture_output=True, text=True, timeout=120)
        rows = []
        for line in result.stdout.splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
        complete = result.returncode == 0 and any(row.get("type") == "turn.completed" for row in rows)
        report = {"persistent_plan_inference_completed": complete,
                  "selected_model": model,
                  "plan_only_isolation_enforced": read(store.config_path)["api-keys"]["codex"] == [],
                  "user_model_config_unchanged": hashlib.sha256((native_home / "config.toml").read_bytes()).hexdigest() == before,
                  "method": "real Codex CLI persistent mode through CC Switch Plan lease; no API fallback"}
        (BASE / "dist/live-persistent-verification.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report))
        if not complete:
            raise AssertionError("Persistent Plan inference did not complete")
    finally:
        stop(store)
        if process_pid:
            for _ in range(200):
                result = subprocess.run(["ps", "-p", str(process_pid), "-o", "command="], capture_output=True, text=True)
                if str(store.runtime / "router.py") not in result.stdout:
                    break
                time.sleep(.2)
