"""Verify bounded pre-output credential retry (HTTP + SSE bootstrap) and no replay after partial output."""
from __future__ import annotations
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from smoke_support import ENGINE_VERSION, router_binary

MODEL = {"name": "gpt-6.1-sol", "alias": "gpt-6.1-sol", "thinking": {"levels": ["low"]}}


def run_case(partial: bool, auth: bool = False, sse_quota_chain: bool = False) -> dict[str, object]:
    calls: list[str] = []

    class Upstream(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            label = self.headers.get("Authorization", "").removeprefix("Bearer ")
            calls.append(label)
            if sse_quota_chain and label == "key1":
                body = b'{"error":{"type":"invalid_request_error","code":"expired_secret_key","message":"expired"}}'
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
            elif sse_quota_chain and label in ("key2", "key3"):
                events = [
                    ("response.created", {"type": "response.created", "response": {"id": "rq", "model": "gpt-6.1-sol", "status": "in_progress", "output": []}}),
                    ("response.in_progress", {"type": "response.in_progress", "response": {"id": "rq", "model": "gpt-6.1-sol", "status": "in_progress", "output": []}}),
                    ("error", {"type": "error", "error": {"type": "insufficient_quota", "code": "credit_balance_exhausted", "message": "no credits"}}),
                    ("response.failed", {"type": "response.failed", "response": {"id": "rq", "model": "gpt-6.1-sol", "status": "failed", "error": {"type": "insufficient_quota", "code": "credit_balance_exhausted", "message": "no credits"}}}),
                ]
                body = "".join(f"event: {ev}\ndata: {json.dumps(d)}\n\n" for ev, d in events).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
            elif label == "first" and not partial:
                body = b'{"error":{"type":"usage_limit_reached","message":"quota"}}'
                self.send_response(401 if auth else 429)
                self.send_header("Content-Type", "application/json")
            elif label == "first" and partial:
                body = (b'data: {"type":"response.created","response":{"id":"r1","status":"in_progress","output":[]}}\n\n'
                        b'data: {"type":"response.output_text.delta","delta":"PARTIAL"}\n\n')
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
            else:
                events = [
                    {"type": "response.created", "response": {"id": "r2", "status": "in_progress", "output": []}},
                    {"type": "response.output_text.delta", "delta": "RETRY_OK"},
                    {"type": "response.completed", "response": {"id": "r2", "status": "completed", "output": []}},
                ]
                body = "".join("data: " + json.dumps(item) + "\n\n" for item in events).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
    threading.Thread(target=upstream.serve_forever, daemon=True).start()
    binary = router_binary()
    with tempfile.TemporaryDirectory(prefix="routefuse-retry-boundary-") as temp:
        root = Path(temp)
        auth_dir = root / "auth"
        auth_dir.mkdir()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            gateway_port = sock.getsockname()[1]
        entries = [("key1", -10), ("key2", -11), ("key3", -12), ("key4", -13)] if sse_quota_chain else [("first", 100), ("second", 90)]
        groups = [
            {"name": label, "priority": priority,
             "base-url": f"http://127.0.0.1:{upstream.server_port}/v1",
             "keys": [{"api-key": label, "websockets": False, "disable-codex-cloaking": True}],
             "models": [MODEL]}
            for label, priority in entries
        ]
        config = {
            "config-version": 8,
            "server": {"host": "127.0.0.1", "port": gateway_port},
            "access": {"api-keys": ["test-token"]},
            "management": {"secret-key": "management-token", "disable-control-panel": True},
            "oauth": {
                "auth-dir": str(auth_dir),
                "providers": {"codex": {"stream-bootstrap-buffering": True}},
            },
            "routing": {"strategy": "fill-first", "session-affinity": False,
                        "retry": {"request-retry": 1, "max-retry-credentials": 8, "max-retry-interval": 0},
                        "cooldown": {"disable-cooling": False, "save-cooldown-status": True}},
            "requests": {"streaming": {"bootstrap-retries": 9}},
            "api-keys": {"codex": groups},
        }
        config_path = root / "config.json"
        config_path.write_text(json.dumps(config))
        process = subprocess.Popen([str(binary), "-local-model", "-config", str(config_path)],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            base = f"http://127.0.0.1:{gateway_port}/v1"
            for _ in range(100):
                try:
                    urllib.request.urlopen(urllib.request.Request(base + "/models", headers={"Authorization": "Bearer test-token"}), timeout=1)
                    break
                except Exception:
                    time.sleep(0.1)
            request = urllib.request.Request(base + "/responses", data=json.dumps({
                "model": "gpt-6.1-sol", "input": "Reply OK", "stream": True,
            }).encode(), headers={"Authorization": "Bearer test-token", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    output = response.read().decode()
                status = "ok"
            except urllib.error.HTTPError as error:
                output = error.read().decode(errors="replace")
                status = f"http_{error.code}"
            except Exception as error:
                output = str(error)
                status = type(error).__name__
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            upstream.shutdown()
    return {"partial": partial, "calls": calls, "status": status, "outputHasRetryMarker": "RETRY_OK" in output,
            "outputHasPartialMarker": "PARTIAL" in output, "outputHasStreamError": "stream disconnected" in output}


pre_output = run_case(False)
pre_auth = run_case(False, auth=True)
sse_chain = run_case(False, sse_quota_chain=True)
partial = run_case(True)
report = {
    "schema": 1,
    "engineVersion": ENGINE_VERSION,
    "preOutputQuota": pre_output,
    "preOutputAuth": pre_auth,
    "sseQuotaFourKeyRotation": sse_chain,
    "partialOutputDisconnect": partial,
    "checks": {
        "pre_output_rotates_once": pre_output["calls"] == ["first", "second"] and pre_output["outputHasRetryMarker"],
        "pre_output_auth_rotates_once": pre_auth["calls"] == ["first", "second"] and pre_auth["outputHasRetryMarker"],
        "sse_quota_rotates_all_four_keys": sse_chain["calls"] == ["key1", "key2", "key3", "key4"] and sse_chain["outputHasRetryMarker"],
        "partial_output_does_not_replay": partial["calls"] == ["first"] and partial["outputHasPartialMarker"],
    },
    "receiptScope": "local upstream fixture, no credentials, prompts or private paths",
}
(ROOT / "output/retry-boundary-verification.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report))
if not all(report["checks"].values()):
    raise SystemExit(1)
