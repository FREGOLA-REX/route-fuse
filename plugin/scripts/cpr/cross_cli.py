"""Cross-CLI ownership contracts.

This module deliberately implements discovery only for non-Codex clients. It
does not write private CLI configuration or select a route. A client becomes a
write adapter only after its native configuration, recovery and permission
evidence are accepted separately.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Protocol
import re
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

    def __init__(self, client_id: str, executable: str, version_args: tuple[str, ...] = ("--version",)):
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
