"""Opt-in local wire check for Codex persistent mode through the router."""
from __future__ import annotations

import http.server
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor"), str(BASE / "tests")]
from routefuse.catalog import normalize_routing
from routefuse.host import native_cli
from routefuse.storage import save
from smoke_support import router_binary

if os.environ.get("CODEX_ROUTER_PERSISTENT_PROBE") != "1":
    raise SystemExit("Opt in with CODEX_ROUTER_PERSISTENT_PROBE=1; uses only local mock inference.")

catalog_path = Path(os.environ.get("CODEX_ROUTER_PERSISTENT_CATALOG", "~/.codex/route-fuse-models.json")).expanduser()
client_catalog = json.loads(catalog_path.read_text())
target_slug = os.environ.get("CODEX_ROUTER_TEST_MODEL", "")
client_model = next(
    (item for item in client_catalog["models"]
     if (item.get("slug") == target_slug if target_slug else bool(item.get("model_messages", {}).get("persistent_instructions")))),
    None,
)
if not client_model or not client_model.get("model_messages", {}).get("persistent_instructions"):
    raise SystemExit("The local Codex catalog does not contain a model with persistent instructions.")
slug = client_model["slug"]
routing = {tier: [{"id": slug, "name": slug, "alias": slug,
                   "object": "model", "owned_by": "openai", "type": "openai",
                   "display_name": client_model.get("display_name", slug), "thinking": {"levels": ["low", "max"], "modes": ["persistent"]}}]
           for tier in ("codex-free", "codex-plus", "codex-team", "codex-pro")}
engine_model = next(x for x in normalize_routing(routing, client_catalog)["codex-pro"] if x["id"] == slug)


class Upstream(http.server.BaseHTTPRequestHandler):
    captured = []

    def log_message(self, *_):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
        self.captured.append(body)
        response = {"id": "persistent-fixture", "object": "response", "created_at": int(time.time()),
                    "model": slug, "status": "completed",
                    "output": [{"id": "message-fixture", "type": "message", "status": "completed",
                                "role": "assistant", "content": [{"type": "output_text", "text": "OK", "annotations": []}]}],
                    "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}}
        events = [{"type": "response.created", "response": {**response, "status": "in_progress", "output": []}},
                  {"type": "response.output_text.delta", "output_index": 0, "content_index": 0, "delta": "OK"},
                  {"type": "response.completed", "response": response}]
        payload = "".join("data: " + json.dumps(event) + "\n\n" for event in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def free_port():
    import socket
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


upstream = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
threading.Thread(target=upstream.serve_forever, daemon=True).start()
with tempfile.TemporaryDirectory(prefix="persistent-router-probe-") as temporary:
    root = Path(temporary)
    router = root / "router"
    home = root / "codex"
    auths = router / "auths"
    auths.mkdir(parents=True)
    gateway_port = free_port()
    config = {"config-version": 8, "server": {"host": "127.0.0.1", "port": gateway_port},
              "access": {"api-keys": ["fixture"]},
              "management": {"secret-key": "fixture-management", "disable-control-panel": True},
              "oauth": {"auth-dir": str(auths)},
              "routing": {"strategy": "fill-first", "session-affinity": False,
                           "retry": {"request-retry": 1, "max-retry-credentials": 8, "max-retry-interval": 0}},
              "api-keys": {"codex": [{"name": "fixture", "priority": 100,
                                       "base-url": f"http://127.0.0.1:{upstream.server_port}/v1",
                                       "keys": [{"api-key": "fixture", "websockets": False, "disable-codex-cloaking": True}],
                                       "models": [engine_model]}]}}
    config_path = router / "config.json"
    save(config_path, config)
    process = subprocess.Popen([str(router_binary()), "-local-model", "-config", str(config_path)],
                               cwd=router, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{gateway_port}/v1/models",
                                                               headers={"Authorization": "Bearer fixture"}), timeout=1)
                break
            except Exception:
                time.sleep(.1)
        home.mkdir()
        (home / "config.toml").write_text(
            f'model="{slug}"\nmodel_reasoning_effort="persistent"\nmodel_provider="custom"\n'
            f'[model_providers.custom]\nname="fixture"\nbase_url="http://127.0.0.1:{gateway_port}/v1"\n'
            'wire_api="responses"\nrequires_openai_auth=false\nexperimental_bearer_token="fixture"\n'
            'supports_websockets=false\n')
        shutil.copy2(catalog_path, home / "route-fuse-models.json")
        cli = native_cli(os.environ.get("CODEX_ROUTER_TEST_CLI"))
        result = subprocess.run([str(cli), "exec", "--json", "--skip-git-repo-check",
                                 "Reply OK. Do not use tools."], cwd=root,
                                env=dict(os.environ, CODEX_HOME=str(home)), capture_output=True,
                                text=True, timeout=60)
        if result.returncode != 0 or not Upstream.captured:
            raise AssertionError(result.stdout[-1000:] + result.stderr[-1000:])
        body = Upstream.captured[0]
        raw = json.dumps(body, ensure_ascii=False)
        checks = {"codex_request_reached_router_and_upstream": True,
                  "disabled_effort_accepted_at_engine_boundary": body.get("reasoning", {}).get("effort") == "disabled",
                  "persistent_developer_instructions_preserved": "You are now in persistent mode" in raw,
                  "no_fixture_credentials_in_request": "sk-test-" not in raw}
        if not all(checks.values()):
            raise AssertionError(checks)
        (BASE / "dist/persistent-verification.json").write_text(json.dumps(checks, indent=2) + "\n")
        print(json.dumps(checks))
    finally:
        process.terminate()
        process.wait(timeout=10)
        upstream.shutdown()
