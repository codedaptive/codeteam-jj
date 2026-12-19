#!/usr/bin/env bash
# check-public.sh: fail when the tree holds a private name, a private path or a secret.
# Checks the repository it lives in, whatever the current folder. Exit 0 = clean, 1 = something found.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2

# Names of private projects, machines and people, and private paths (case-insensitive, extended regex).
exec python3 - <<'PYTHON'
import os
from pathlib import Path
import re
import subprocess
import sys

private = re.compile(r"moot|tessera|aimodel|ai-model-lab|\bforge\b|fulcrum|alpha-?llm|alphamini|\bmortar\b|cliproxy|minillm|\bparall\b|dev_docs|simple[- ]machines|\bbob\b|/Users/|devlop|ddfactory|com\.bob|team-codegraph|codegraph-team|teams/codegraph|products/codegraph|/opt/homebrew/bin/python3|geniuslocus|ariamcp|queuekit|persistencekit|neuronkit|mbpm[.]local|/home/[^/]+/devlop", re.I)
secret = re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}|sk-[A-Za-z0-9]{32,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|AIza[0-9A-Za-z_-]{35}")
# These are protocol identifiers and the external savings provider's directory.
# Only remove exact tokens in consumers and their tests before checking the rest of the line.
rpc = re.compile(r"(?<![a-zA-Z0-9])(?:mcp__plugin_mootx01_memory__)?moot_(?:file_memory|update_memory|memory_get|estate_ping)\b")
rpc_files = {
    "share/claude-hooks/zone_guard/mode_stop.py", "v2/tests/integration/test_idle_mode.py",
    "zone/tests/zone-guard-stop-push.sh", "v2/codeteam2/memory_guard/constants.py",
    "v2/codeteam2/memory_guard/handoff_read_back.py", "v2/codeteam2/memory_guard/memory_answers.py",
}
savings_files = {
    "v2/codeteam2/deck/INTERFACE.md", "v2/codeteam2/deck/collect/__init__.py",
    "v2/codeteam2/deck/read_savings.py", "v2/tests/test_read_savings.py", "v2/tests/deck_support.py",
    "v2/tests/integration/test_deck_savings_collect.py", "v2/tests/integration/test_savings_huge_count.py",
}
local = re.compile(r"^(?:saved/|scratchpad/|reports/|validation/jin/|v2/teams/|teams/(?!example[.]toml$)|"
                   r"docs/(?:design|adr|handoff|reports)/|(?:zone/docs|bin/land_v55)/reports/|"
                   r"(?:mcp[.]json|windows[.]toml|docs/RULINGS[.]md|v2/(?:DECISIONS|MORNING|RESULTS)[.]md)$)")
if Path(".git").exists():
    files = subprocess.check_output(["git", "ls-files", "-zco", "--exclude-standard"]).split(b"\0")
    paths = sorted(set(os.fsdecode(f) for f in files if f))
else:
    paths = [p.as_posix() for p in Path(".").rglob("*") if p.is_file() or p.is_symlink()]
failed = False
for name in paths:
    p = Path(name)
    if name == "scripts/check-public.sh":
        continue
    if p.is_symlink() or not p.is_file() or local.search(name) or private.search(name):
        print(f"{name}: unexpected path or link")
        failed = True
        continue
    for number, line in enumerate(p.read_bytes().decode("utf-8", "replace").splitlines(), 1):
        if secret.search(line):
            print(f"{name}:{number}: possible secret")
            failed = True
        # The optional mr adapter must read these exact Git refs, trailers and worktree records.
        line = re.sub(r"refs/mortar/squash\b|Mortar-Change-Id\b|\bmortar-folder[.]json\b", "", line)
        if name == "zone/tests/integration/test_codeteam_mr_core_real.py":
            line = line.replace('".git" / "mortar" / "config.json"', "")
        if name in rpc_files:
            line = rpc.sub("", line)
        if name in savings_files:
            line = re.sub(r"\btessera\b", "", line)
        if ((name != "README.md" and private.search(line))
                or (name not in {"README.md", "LICENSE"} and "codedaptive" in line.lower())
                or ("cargo" not in line.lower() and re.search(r"\bbench\b", line, re.I))):
            print(f"{name}:{number}: private name or path")
            failed = True
if failed:
    sys.exit(1)
print(f"check-public: clean ({len(paths) - 1} files checked)")
PYTHON
