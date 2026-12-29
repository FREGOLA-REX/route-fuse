"""Shared binary/fixture resolution for smoke and opt-in live checks."""
from __future__ import annotations

import atexit
import hashlib
import os
from pathlib import Path
import shutil
import tempfile


BASE = Path(__file__).resolve().parents[1]
_temporary_work: list[Path] = []


def _valid_binary(path: Path) -> bool:
    digest = path.with_suffix(".sha256")
    return path.is_file() and digest.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest.read_text().strip()


def router_binary() -> Path:
    """Resolve a verified engine without relying on a stale ignored temp path."""
    candidates: list[Path] = []
    configured = os.environ.get("CODEX_ROUTER_GATEWAY_BIN")
    if configured:
        candidates.append(Path(configured).expanduser())
    pointer = BASE / "dist/smoke-path"
    if pointer.is_file():
        try:
            candidates.append(Path(pointer.read_text().strip()) / "router/bin/8.0.76/cli-proxy-api")
        except OSError:
            pass
    candidates.append(Path.home() / ".local/share/codex-plan-router/bin/8.0.76/cli-proxy-api")
    for candidate in candidates:
        if _valid_binary(candidate):
            return candidate
    searched = ", ".join(str(item) for item in candidates)
    raise RuntimeError(
        "No verified CLIProxyAPI 8.0.76 binary found. Set CODEX_ROUTER_GATEWAY_BIN "
        f"to a verified binary. Searched: {searched}"
    )


def smoke_work() -> Path:
    """Return a reusable isolated work directory, rebuilding it if the pointer expired."""
    configured = os.environ.get("CODEX_ROUTER_SMOKE_WORK")
    if configured:
        work = Path(configured).expanduser()
        if (work / "router/bin/8.0.76/cli-proxy-api").is_file():
            return work
        raise RuntimeError(f"CODEX_ROUTER_SMOKE_WORK has no engine: {work}")
    pointer = BASE / "dist/smoke-path"
    if pointer.is_file():
        try:
            work = Path(pointer.read_text().strip())
            if (work / "router/bin/8.0.76/cli-proxy-api").is_file():
                return work
        except OSError:
            pass
    work = Path(tempfile.mkdtemp(prefix="codex-router-smoke-"))
    _temporary_work.append(work)
    source = router_binary()
    target = work / "router/bin/8.0.76/cli-proxy-api"
    target.parent.mkdir(parents=True)
    shutil.copy2(source, target)
    shutil.copy2(source.with_suffix(".sha256"), target.with_suffix(".sha256"))
    return work


@atexit.register
def _cleanup() -> None:
    for path in _temporary_work:
        shutil.rmtree(path, ignore_errors=True)
