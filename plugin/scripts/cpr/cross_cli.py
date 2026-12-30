"""Cross-CLI discovery and headless stream normalization.

Codex owns the subscription/API route. Gemini CLI and Antigravity CLI keep
native authentication and configuration. This module discovers those clients
and provides a common event reader for their public headless output. Native
config writes and route failover remain explicit capabilities and are refused
until client-specific write and restore receipts are accepted.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Protocol
import json
import re
import shutil
import subprocess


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

    def to_dict(self) -> dict[str, Any]:
        return {"client": self.client_id, "executable": self.executable,
                "version": self.version, "protocol": self.protocol,
                "capabilities": self.capabilities.to_dict(),
                "authOwner": self.auth_owner, "configDir": self.config_dir}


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
                auth_owner=owner, config_dir=str(config_dir)))
            break
    return descriptors


def _descriptor(client_id: str) -> CliDescriptor:
    for item in discover_installed():
        if item.client_id == client_id:
            return item
    raise RuntimeError("未发现请求的 CLI。")


def normalize_event(client_id: str, event: Mapping[str, Any]) -> dict[str, Any]:
    """Map native JSONL events into a small, loss-aware router event schema."""
    # Gemini uses `type`, while Antigravity stream-json uses `event`.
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
