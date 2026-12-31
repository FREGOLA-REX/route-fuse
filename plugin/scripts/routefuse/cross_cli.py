"""Cross-CLI discovery and headless stream normalization.

Codex owns the subscription/API route. Gemini CLI and Antigravity CLI keep
native authentication and configuration. This module discovers those clients
and provides a common event reader for their public headless output. Native
config writes and route failover remain explicit capabilities and are refused
until client-specific write and restore receipts are accepted.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Protocol
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile


@dataclass(frozen=True)
class ClientCapabilities:
    can_discover: bool
    can_read_state: bool
    can_write_route: bool
    can_restore: bool
    can_stream: bool

    def to_dict(self) -> dict[str, bool]:
        return {"canDiscover": self.can_discover, "canReadState": self.can_read_state,
                "canWriteRoute": self.can_write_route, "canRestore": self.can_restore,
                "canStream": self.can_stream}


@dataclass(frozen=True)
class ClientIdentity:
    client_id: str
    version: str
    executable: str
    capabilities: ClientCapabilities

    def to_dict(self) -> dict[str, Any]:
        return {"client": self.client_id, "version": self.version,
                "executable": self.executable, "capabilities": self.capabilities.to_dict()}


class ClientAdapter(Protocol):
    client_id: str

    def discover(self) -> ClientIdentity:
        ...

    def write_route(self, projection: Mapping[str, Any]) -> None:
        ...


class ReadOnlyCliAdapter:
    """Version discovery adapter with an explicit write refusal."""

    def __init__(self, client_id: str, executable: str,
                 version_args: tuple[str, ...] = ("--version",)):
        if not re.fullmatch(r"[a-z][a-z0-9_-]{1,31}", client_id):
            raise ValueError("invalid_client_id")
        self.client_id = client_id
        self.executable = executable
        self.version_args = version_args

    def discover(self) -> ClientIdentity:
        try:
            result = subprocess.run((self.executable, *self.version_args), capture_output=True,
                                    text=True, timeout=15, check=False)
        except (OSError, subprocess.SubprocessError) as error:
            raise RuntimeError(f"{self.client_id}_discovery_failed") from error
        output = (result.stdout or result.stderr).strip()
        if result.returncode != 0 or not output:
            raise RuntimeError(f"{self.client_id}_discovery_failed")
        version = output.splitlines()[0][:160]
        return ClientIdentity(self.client_id, version, str(Path(self.executable)),
                              ClientCapabilities(True, False, False, False, False))

    def write_route(self, projection: Mapping[str, Any]) -> None:
        raise RuntimeError(f"{self.client_id}_write_adapter_not_accepted")


class AdapterRegistry:
    def __init__(self):
        self._adapters: dict[str, ClientAdapter] = {}

    def register(self, adapter: ClientAdapter) -> None:
        if adapter.client_id in self._adapters:
            raise ValueError("adapter_already_registered")
        self._adapters[adapter.client_id] = adapter

    def discover(self) -> list[ClientIdentity]:
        return [self._adapters[key].discover() for key in sorted(self._adapters)]


@dataclass(frozen=True)
class CliDescriptor:
    client_id: str
    executable: str
    version: str
    protocol: str
    capabilities: ClientCapabilities
    auth_owner: str
    config_dir: str | None
    auth: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"client": self.client_id, "executable": self.executable,
                "version": self.version, "protocol": self.protocol,
                "capabilities": self.capabilities.to_dict(),
                "authOwner": self.auth_owner, "configDir": self.config_dir,
                "auth": dict(self.auth)}


def _candidate_paths(name: str) -> list[Path]:
    found = shutil.which(name)
    paths = [Path(found)] if found else []
    home = Path.home()
    if name == "agy":
        paths += [home / ".gemini/bin/agy", home / ".antigravity/antigravity/bin/agy"]
    elif name == "gemini":
        paths += [home / ".local/bin/gemini", home / ".npm-global/bin/gemini"]
    return list(dict.fromkeys(paths))


def _probe(executable: Path) -> str:
    try:
        result = subprocess.run((str(executable), "--version"), capture_output=True,
                                text=True, timeout=15, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError("cli_discovery_failed") from error
    output = (result.stdout or result.stderr).strip()
    if result.returncode or not output:
        raise RuntimeError("cli_discovery_failed")
    return output.splitlines()[0][:160]


def _native_auth_snapshot(client_id: str, config_dir: Path | None = None,
                          home: Path | None = None) -> dict[str, Any]:
    """Return a non-secret native-auth readiness hint.

    The router must not read OAuth tokens, API keys, keychain values, or native
    request state.  File existence can still make the setup handoff useful to
    an Agent, while the ``unverified`` suffix makes clear that only a live CLI
    request can prove that the credential is usable.
    """
    base = (home or Path.home())
    root = config_dir or (base / ".gemini")
    if client_id == "gemini-cli":
        account_file = root / "google_accounts.json"
        credential_file = root / "oauth_creds.json"
        if account_file.is_file() and credential_file.is_file():
            return {"status": "credential_present_unverified", "owner": "Gemini CLI",
                    "next": "run a short native stream-json request"}
        return {"status": "native_login_required", "owner": "Gemini CLI",
                "next": "run gemini interactively and complete native login"}
    if client_id == "antigravity-cli":
        # Antigravity keeps credentials in the OS keychain.  The on-disk
        # directory is only a hint that the client has been initialized and is
        # deliberately not treated as proof of a valid login.
        state_dir = root / "antigravity-cli"
        if state_dir.is_dir():
            return {"status": "native_state_present_unverified", "owner": "Antigravity CLI",
                    "next": "run a short native stream-json request"}
        return {"status": "native_login_required", "owner": "Antigravity CLI",
                "next": "run agy interactively and complete native login"}
    return {"status": "unknown", "owner": client_id,
            "next": "use the client's native login flow"}


def version_at_least(value: str, minimum: tuple[int, int, int]) -> bool:
    """Check a CLI semantic version without pinning discovery to a patch release."""
    match = re.search(r"(?<!\d)(\d+)\.(\d+)\.(\d+)(?!\d)", value)
    if not match:
        return False
    return tuple(int(part) for part in match.groups()) >= minimum


def _redact_local_paths(value: Any) -> Any:
    """Remove machine-specific path prefixes before events leave the adapter."""
    prefixes = [
        (str(Path.home()), "<home>"),
        (str(Path.cwd()), "<workspace>"),
        (str(Path(tempfile.gettempdir())), "<tmp>"),
        (os.path.realpath(tempfile.gettempdir()), "<tmp>"),
    ]
    prefixes = sorted({item for item in prefixes if item[0]}, key=lambda item: len(item[0]), reverse=True)

    def redact_text(text: str) -> str:
        for prefix, replacement in prefixes:
            text = text.replace(prefix, replacement)
        return text

    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, Mapping):
        return {key: _redact_local_paths(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_redact_local_paths(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_redact_local_paths(item) for item in value)
    return value


def discover_installed() -> list[CliDescriptor]:
    """Discover installed clients without opening or copying credential files."""
    descriptors: list[CliDescriptor] = []
    definitions = (
        ("agy", "antigravity-cli", "antigravity-stream-json", "Antigravity CLI",
         Path.home() / ".gemini"),
        ("gemini", "gemini-cli", "gemini-stream-json", "Gemini CLI", Path.home() / ".gemini"),
    )
    for executable_name, client_id, protocol, owner, config_dir in definitions:
        for executable in _candidate_paths(executable_name):
            if not executable.is_file():
                continue
            try:
                version = _probe(executable)
            except RuntimeError:
                continue
            descriptors.append(CliDescriptor(
                client_id=client_id, executable=str(executable), version=version,
                protocol=protocol,
                capabilities=ClientCapabilities(True, False, False, False, True),
                auth_owner=owner, config_dir=str(config_dir),
                auth=_native_auth_snapshot(client_id, config_dir)))
            break
    return descriptors


def _descriptor(client_id: str) -> CliDescriptor:
    for item in discover_installed():
        if item.client_id == client_id:
            return item
    raise RuntimeError("未发现请求的 CLI。")


def normalize_event(client_id: str, event: Mapping[str, Any]) -> dict[str, Any]:
    """Map native JSONL events into a small, loss-aware router event schema."""
    event = _redact_local_paths(event)
    # Gemini/Codex use `type`, while Antigravity stream-json uses `event`.
    # Resolve both at the boundary so downstream routing sees one lifecycle.
    raw_type = str(event.get("type") or event.get("event") or "unknown")
    if client_id == "gemini-cli":
        mapping = {"init": "session_started", "message": "text_delta",
                   "tool_use": "tool_call", "tool_result": "tool_result",
                   "result": "completed", "error": "error"}
        normalized_type = mapping.get(raw_type, "client_event")
        result = {"schema": "router.cli.event.v1", "client": client_id,
                  "type": normalized_type, "rawType": raw_type}
        if raw_type == "message":
            result.update({"role": event.get("role"), "text": event.get("content", ""),
                           "delta": bool(event.get("delta", True))})
        elif raw_type == "tool_use":
            result.update({"toolName": event.get("tool_name"), "toolId": event.get("tool_id"),
                           "arguments": event.get("parameters")})
        elif raw_type == "tool_result":
            result.update({"toolId": event.get("tool_id"), "status": event.get("status"),
                           "output": event.get("output"), "error": event.get("error")})
        elif raw_type == "error":
            result.update({"message": event.get("message"), "metadata": event.get("_meta")})
        elif raw_type == "init":
            result.update({"sessionId": event.get("session_id"), "model": event.get("model")})
        elif raw_type == "result":
            result.update({"status": event.get("status"), "stats": event.get("stats")})
        else:
            result["payload"] = dict(event)
        return result
    if client_id == "antigravity-cli":
        mapping = {"init": "session_started", "step_update": "progress",
                   "result": "completed", "error": "error"}
        normalized_type = mapping.get(raw_type, "client_event")
        return {"schema": "router.cli.event.v1", "client": client_id,
                "type": normalized_type, "rawType": raw_type, "payload": dict(event)}
    if client_id == "codex":
        mapping = {"thread.started": "session_started", "turn.started": "progress",
                   "turn.completed": "completed", "error": "error"}
        normalized_type = mapping.get(raw_type, "client_event")
        if raw_type == "item.completed":
            item = event.get("item") if isinstance(event.get("item"), Mapping) else {}
            normalized_type = "text_delta" if item.get("type") == "agent_message" else (
                ("warning" if str(item.get("severity", "")).lower() == "warning" else "error")
                if item.get("type") == "error" else "client_event")
            if item.get("type") == "error":
                return {"schema": "router.cli.event.v1", "client": client_id,
                        "type": normalized_type, "rawType": raw_type,
                        "payload": dict(event), "severity": item.get("severity", "error")}
        return {"schema": "router.cli.event.v1", "client": client_id,
                "type": normalized_type, "rawType": raw_type, "payload": dict(event)}
    return {"schema": "router.cli.event.v1", "client": client_id,
            "type": "client_event", "rawType": raw_type, "payload": dict(event)}


def normalize_stream(client_id: str, lines: Iterable[str]) -> Iterable[dict[str, Any]]:
    """Yield normalized events and preserve malformed lines as diagnostics."""
    for line in lines:
        text = line.strip()
        if not text:
            continue
        try:
            event = json.loads(text)
        except json.JSONDecodeError:
            yield {"schema": "router.cli.event.v1", "client": client_id,
                   "type": "malformed_event", "raw": text[:4096]}
            continue
        if isinstance(event, dict):
            yield normalize_event(client_id, event)
        else:
            yield {"schema": "router.cli.event.v1", "client": client_id,
                   "type": "malformed_event", "raw": repr(event)[:4096]}


def run(store, client_id: str, arguments: list[str]) -> int:
    """Run a native CLI and emit normalized JSONL events to stdout."""
    del store
    descriptor = _descriptor(client_id)
    if not arguments:
        raise ValueError("请提供 CLI 参数。")
    process = subprocess.Popen([descriptor.executable, *arguments], stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, bufsize=1)
    assert process.stdout is not None
    for event in normalize_stream(client_id, process.stdout):
        print(json.dumps(event, ensure_ascii=False), flush=True)
    stderr = process.stderr.read() if process.stderr else ""
    code = process.wait()
    if stderr.strip():
        print(json.dumps({"schema": "router.cli.event.v1", "client": client_id,
                          "type": "stderr", "text": stderr[-4096:]}, ensure_ascii=False),
              flush=True)
    return code




def _codex_executable() -> Path | None:
    found = shutil.which("codex")
    if found:
        return Path(found)
    candidates = sorted(Path.home().glob(".vscode/extensions/openai.chatgpt-*/bin/*/codex"))
    return candidates[-1] if candidates else None


def _auto_candidates(requested: Iterable[str] | None = None) -> list[tuple[str, Path]]:
    names = list(requested or ("codex", "antigravity-cli", "gemini-cli"))
    result: list[tuple[str, Path]] = []
    for name in names:
        if name == "codex":
            executable = _codex_executable()
        else:
            try:
                executable = Path(_descriptor(name).executable)
            except RuntimeError:
                executable = None
        if executable and executable.is_file():
            result.append((name, executable))
    return result


def _auto_command(client_id: str, executable: Path, prompt: str, timeout: int) -> list[str]:
    if client_id == "codex":
        return [str(executable), "exec", "--json", "--ephemeral", "--skip-git-repo-check",
                "--sandbox", "read-only", prompt]
    if client_id == "antigravity-cli":
        return [str(executable), "--print", prompt, "--output-format", "stream-json",
                "--print-timeout", f"{timeout}s", "--disable-slash-commands", "--sandbox"]
    if client_id == "gemini-cli":
        return [str(executable), "--prompt", prompt, "--output-format", "stream-json", "--skip-trust"]
    raise ValueError("unsupported_auto_client")


def _attempt_succeeded(client_id: str, events: list[dict[str, Any]], returncode: int) -> bool:
    if returncode != 0:
        return False
    for event in events:
        if event.get("type") != "completed":
            continue
        payload = event.get("payload") or {}
        if client_id == "antigravity-cli":
            result = payload.get("result") if isinstance(payload, Mapping) else {}
            return str((result or {}).get("status", "")).upper() == "SUCCESS"
        if client_id == "gemini-cli":
            status = str(payload.get("status", "")) if isinstance(payload, Mapping) else ""
            return status.lower() in ("success", "completed", "complete", "ok") or bool(
                isinstance(payload, Mapping) and payload.get("response"))
        return True
    return False


def _failure_reason(client_id: str, events: list[dict[str, Any]], returncode: int,
                    stderr: str) -> str:
    text = stderr.lower()
    if any(marker in text for marker in ("authentication", "no longer supported", "code assist", "unauthorized", "login")):
        return "auth"
    if any(marker in text for marker in ("quota", "usage limit", "rate limit", "429")):
        return "quota"
    if returncode == 124:
        return "timeout"
    if any(event.get("type") == "error" for event in events):
        return "client_error"
    return "process_exit"


def _failure_next_action(client_id: str, reason: str) -> str | None:
    if reason == "auth" and client_id == "gemini-cli":
        return ("Personal Code Assist OAuth is no longer supported in standalone Gemini CLI. "
                "Set GEMINI_API_KEY, configure a supported Google Cloud or Enterprise project "
                "using GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_PROJECT_ID, or use Antigravity CLI (agy) "
                "for personal Google accounts.")
    if reason == "auth" and client_id == "antigravity-cli":
        return "Complete native Antigravity CLI login, then rerun a short stream-json request."
    if reason == "quota":
        return "Wait for provider recovery or configure another authorized source; no output was replayed."
    if reason == "timeout":
        return "Inspect the native CLI process and retry only if no output or tool event was produced."
    return None


def _text_output(value: str | bytes | None) -> str:
    """Normalize subprocess output, including TimeoutExpired's byte fields."""
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def _attempt_produced_output(client_id: str, events: list[dict[str, Any]]) -> bool:
    """Return whether a failed attempt crossed the no-replay boundary.

    A failed process may be retried only before it emits a model message or
    tool event. Once output or a tool result is observed, replay could duplicate
    user-visible text or an external side effect, so the router stops and
    leaves recovery to the caller.
    """
    for event in events:
        kind = event.get("type")
        if kind in {"text_delta", "tool_call", "tool_result"}:
            return True
        payload = event.get("payload")
        if not isinstance(payload, Mapping):
            continue
        if client_id == "antigravity-cli":
            step = payload.get("step_update")
            if isinstance(step, Mapping) and step.get("text_delta"):
                return True
        if kind == "completed" and isinstance(payload.get("result"), Mapping):
            if payload["result"].get("response"):
                return True
    return False


def auto_run(store, prompt: str, clients: Iterable[str] | None = None,
             timeout: int = 90) -> int:
    """Run one prompt across native CLIs in memory, preserving attempt receipts.

    This is an orchestration boundary only. It never edits native CLI config,
    copies credentials, or creates a second scheduler state store.
    """
    del store
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 100_000:
        raise ValueError("invalid_prompt")
    if timeout < 1 or timeout > 600:
        raise ValueError("invalid_timeout")
    requested = list(clients) if clients is not None else None
    candidates = _auto_candidates(requested)
    run_id = secrets.token_hex(8)
    attempts: list[dict[str, Any]] = []
    for index, (client_id, executable) in enumerate(candidates, start=1):
        command = _auto_command(client_id, executable, prompt, timeout)
        try:
            process = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                                     text=True, timeout=timeout + 15, check=False)
            stdout = _text_output(process.stdout)
            stderr = _text_output(process.stderr)
            returncode = process.returncode
        except subprocess.TimeoutExpired as error:
            stdout = _text_output(error.stdout)
            stderr = _text_output(error.stderr)
            returncode = 124
        events = list(normalize_stream(client_id, stdout.splitlines()))
        for event in events:
            event["autoRunId"] = run_id
            event["attempt"] = index
            print(json.dumps(event, ensure_ascii=False), flush=True)
        succeeded = _attempt_succeeded(client_id, events, returncode)
        receipt: dict[str, Any] = {
            "client": client_id, "attempt": index, "executable": str(executable),
            "returnCode": returncode, "eventTypes": [event.get("type") for event in events],
            "stdoutBytes": len(stdout.encode()),
        }
        if stderr:
            receipt["stderrSha256"] = hashlib.sha256(stderr.encode()).hexdigest()
        if succeeded:
            receipt["status"] = "success"
            attempts.append(receipt)
            print(json.dumps({"schema": "router.cli.event.v1", "client": "router",
                              "type": "auto_completed", "autoRunId": run_id,
                              "payload": {"selectedClient": client_id, "attempts": attempts}},
                             ensure_ascii=False), flush=True)
            return 0
        receipt["status"] = "failed"
        receipt["reason"] = (_failure_reason(client_id, events, returncode, stderr)
                             if not _attempt_produced_output(client_id, events)
                             else "partial_output_no_retry")
        next_action = _failure_next_action(client_id, receipt["reason"])
        if next_action:
            receipt["nextAction"] = next_action
        attempts.append(receipt)
        print(json.dumps({"schema": "router.cli.event.v1", "client": client_id,
                          "type": "attempt_failed", "autoRunId": run_id,
                          "attempt": index, "payload": receipt}, ensure_ascii=False), flush=True)
        if receipt["reason"] == "partial_output_no_retry":
            break
    print(json.dumps({"schema": "router.cli.event.v1", "client": "router",
                      "type": "auto_failed", "autoRunId": run_id,
                      "payload": {"attempts": attempts}}, ensure_ascii=False), flush=True)
    return 1


def status(store) -> dict[str, Any]:
    del store
    return {"clients": [item.to_dict() for item in discover_installed()],
            "routeWrites": "refused_until_client_receipts_accepted"}


def activate(store, client_id: str, **kwargs: Any) -> dict[str, Any]:
    del store, kwargs
    descriptor = _descriptor(client_id)
    raise RuntimeError(f"{descriptor.client_id}_write_adapter_not_accepted")


def restore(store, client_id: str) -> dict[str, Any]:
    del store
    descriptor = _descriptor(client_id)
    raise RuntimeError(f"{descriptor.client_id}_restore_adapter_not_accepted")
