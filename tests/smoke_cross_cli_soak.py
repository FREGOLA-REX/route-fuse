"""Repeat the real cross-CLI auto-run and record a bounded soak receipt."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time


BASE = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    if args.iterations < 1:
        raise SystemExit("iterations_must_be_positive")
    results: list[dict[str, object]] = []
    for iteration in range(1, args.iterations + 1):
        started = time.monotonic()
        process = subprocess.run(
            [sys.executable, str(BASE / "tests/smoke_cross_cli_auto.py")],
            cwd=BASE, capture_output=True, text=True, timeout=args.timeout,
        )
        result: dict[str, object] = {
            "iteration": iteration,
            "returncode": process.returncode,
            "durationSeconds": round(time.monotonic() - started, 3),
        }
        try:
            result["receipt"] = json.loads(process.stdout.strip().splitlines()[-1])
        except (IndexError, json.JSONDecodeError):
            result["stdoutTail"] = process.stdout[-1000:]
        if process.stderr.strip():
            result["stderrTail"] = process.stderr[-1000:]
        results.append(result)
        if process.returncode != 0:
            break
    passed = len(results) == args.iterations and all(
        item["returncode"] == 0 for item in results
    )
    evidence = {"iterations": results, "passed": passed}
    output = BASE / "output" / "cross-cli-soak.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"iterations": len(results), "passed": passed,
                      "durations": [item["durationSeconds"] for item in results]}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
