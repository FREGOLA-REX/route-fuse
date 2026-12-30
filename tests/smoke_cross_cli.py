"""Real read-only discovery probe for the installed Antigravity CLI."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import shutil
import os

BASE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(BASE / "plugin/scripts"), str(BASE / "plugin/scripts/vendor")]
from routefuse.cross_cli import ReadOnlyCliAdapter, discover_installed, version_at_least


def main() -> None:
    executable = (shutil.which("agy") or
                  str(Path(os.path.expanduser("~/.gemini/bin/agy"))))
    identity = ReadOnlyCliAdapter("antigravity", executable).discover()
    checks = {
        "client": identity.client_id == "antigravity",
        "version_at_least_1_6_5": version_at_least(identity.version, (1, 6, 5)),
        "discovery_enabled": identity.capabilities.can_discover,
        "write_route_disabled": not identity.capabilities.can_write_route,
        "restore_disabled": not identity.capabilities.can_restore,
    }
    discovered = {item.client_id: item.to_dict() for item in discover_installed()}
    if "antigravity-cli" in discovered:
        checks["real_stream_capability"] = discovered["antigravity-cli"]["capabilities"]["canStream"]
        checks["real_write_route_refused"] = not discovered["antigravity-cli"]["capabilities"]["canWriteRoute"]
    print(json.dumps({"identity": identity.to_dict(), "discovered": discovered,
                      "checks": checks}, ensure_ascii=False))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
