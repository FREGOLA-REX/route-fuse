"""Real read-only discovery probe for the installed Antigravity CLI."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import shutil

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]
from cpr.cross_cli import ReadOnlyCliAdapter


def main() -> None:
    executable = shutil.which("agy") or "agy"
    identity = ReadOnlyCliAdapter("antigravity", executable).discover()
    checks = {
        "client": identity.client_id == "antigravity",
        "version_contains_1_6_5": "1.6.5" in identity.version,
        "discovery_enabled": identity.capabilities.can_discover,
        "write_route_disabled": not identity.capabilities.can_write_route,
        "restore_disabled": not identity.capabilities.can_restore,
    }
    print(json.dumps({"identity": identity.to_dict(), "checks": checks}, ensure_ascii=False))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
