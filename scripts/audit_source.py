#!/usr/bin/env python3
"""Scan indexed public source (or --worktree for pre-stage verification)."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "OpenAI project credential": rb"sk-(?:proj-|svcacct-)[A-Za-z0-9_-]{20,}",
    "GitHub credential": rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})",
    "private key": rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----",
    "personal macOS path": rb"/Users/(?!<|example(?:/|\b)|test(?:/|\b)|user(?:/|\b)|runner(?:/|\b))[A-Za-z0-9_.-]+/",
    "internal experimental model codename": rb"gpt-6\.2-" + rb"sol|gpt-6\.3-" + rb"astra",
    "stale repository handle": rb"yyfmi" + rb"-dot",
    "unrelated project reference": rb"Agent" + rb" Habitat",
}
FORBIDDEN = {"auth.json", "access.json", "settings.json", "engine.json", "codex_oauth_auth.json", ".DS_Store"}
use_worktree = "--worktree" in sys.argv[1:]
cmd = ["git", "ls-files", "-z"] + (["--cached", "--others", "--exclude-standard"] if use_worktree else [])
paths = sorted(set(subprocess.check_output(cmd, cwd=ROOT).decode().split("\0")))
failures = []
count = 0
for name in filter(None, paths):
    path = Path(name)
    if path.parts[:1] == ("output",):
        continue
    if (path.name in FORBIDDEN
            or any(p in path.parts for p in (".build", "dist", "__pycache__", "node_modules", "target"))
            or name.startswith("companion/cc-switch/")):
        failures.append((name, "private or generated file"))
        continue
    if use_worktree:
        target = ROOT / name
        if not target.is_file():
            continue
        data = target.read_bytes()
    else:
        data = subprocess.check_output(["git", "show", ":" + name], cwd=ROOT)
    count += 1
    for label, pattern in PATTERNS.items():
        if re.search(pattern, data):
            failures.append((name, label))
if not count:
    raise SystemExit("No indexed source to audit; stage the intended release first.")
if failures:
    for name, label in failures:
        print(name + ": " + label, file=sys.stderr)
    raise SystemExit(1)
scope = "worktree" if use_worktree else "indexed"
print("Audited %s %s source files; no credential, private-path, codename, or stale-handle matches." % (count, scope))
