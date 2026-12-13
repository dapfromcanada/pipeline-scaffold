"""Is every agent copy running the current rules?

    python tools/check_copies.py

Run by the overseer from the main folder, before waking any agent and at every phase gate.

Each agent works in its own copy of the repo (`.agent-copies/<name>/`). The guard, the commit
checks and the lock tool are files in that copy. A copy that sat idle while `main` moved on
still has the old ones, so its agent works under old rules and nobody notices: the guard has a
hole that was closed weeks ago, or a commit check that doesn't exist there yet.

For each copy this compares, byte for byte, with the main folder:
  - `.claude/` against the main folder's master copy, `templates/dot-claude/`
  - `.githooks/` and every `tools/*.py`
and checks that the copy has a marker naming a real module or area, and says how many commits
it is behind `main`.

It changes nothing. To fix a stale copy: in that copy, `git merge main` (the overseer does this
after every merge into `main`; see oversight/LEAD.md).
Exit codes: 0 every copy is current, 2 at least one is not, 3 could not run.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = ".agent-module"
NAME = re.compile(r"^[a-z0-9_]+$")


def git(folder: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True)


def copies(root: Path) -> list[Path]:
    """Every other working copy of this repository (git worktrees), main folder left out."""
    out = git(root, "worktree", "list", "--porcelain")
    if out.returncode != 0:
        raise OSError(out.stderr.strip() or "git worktree list failed")
    found = [Path(line[len("worktree "):]) for line in out.stdout.splitlines()
             if line.startswith("worktree ")]
    return sorted(p for p in found if p.resolve() != root.resolve())


def same(a: Path, b: Path) -> bool:
    """Same bytes, apart from Windows and Unix line endings."""
    try:
        return a.read_bytes().replace(b"\r\n", b"\n") == b.read_bytes().replace(b"\r\n", b"\n")
    except OSError:
        return False


def rule_files(root: Path) -> list[tuple[Path, str]]:
    """(the main folder's file, where it must be in a copy) for every file that enforces a rule."""
    pairs: list[tuple[Path, str]] = []
    master = root / "templates" / "dot-claude"
    for src in sorted(p for p in master.rglob("*") if p.is_file()):
        pairs.append((src, ".claude/" + src.relative_to(master).as_posix()))
    for folder, pattern in ((".githooks", "*"), ("tools", "*.py")):
        for src in sorted(p for p in (root / folder).glob(pattern) if p.is_file()):
            pairs.append((src, f"{folder}/{src.name}"))
    return pairs


def marker_problem(root: Path, copy: Path) -> str | None:
    path = copy / MARKER
    if not path.is_file():
        return f"no {MARKER}: the guard blocks every edit there until it has one"
    try:
        name = path.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError):
        return f"{MARKER} can't be read"
    if not NAME.match(name):
        return f"{MARKER} holds {name!r}, not one module name"
    if (copy / "modules" / name / "MODULE.md").is_file():
        return None
    areas = copy / ".claude" / "agent-areas.json"
    if areas.is_file() and f'"{name}"' in areas.read_text(encoding="utf-8-sig", errors="replace"):
        return None
    return f"{MARKER} says '{name}', which is not a module or an area in that copy"


def check(root: Path, copy: Path) -> list[str]:
    """What is wrong with this copy; empty means it is current."""
    if not copy.is_dir():
        return ["the folder is gone (run `git worktree prune` if it was removed on purpose)"]
    found = []
    problem = marker_problem(root, copy)
    if problem:
        found.append(problem)
    for src, rel in rule_files(root):
        if not (copy / rel).is_file():
            found.append(f"{rel} is missing")
        elif not same(src, copy / rel):
            found.append(f"{rel} is not the current one")
    behind = git(copy, "rev-list", "--count", "HEAD..main")
    if behind.returncode == 0 and behind.stdout.strip() not in ("", "0"):
        found.append(f"{behind.stdout.strip()} commit(s) behind main")
    return found


def main(argv: list[str], root: Path = ROOT) -> int:
    if not (root / "templates" / "dot-claude").is_dir() or not (root / ".git").is_dir():
        print("check_copies: could not run: run it from the main folder (the one holding the "
              "real .git folder and templates/dot-claude/)", file=sys.stderr)
        return 3
    try:
        all_copies = copies(root)
    except OSError as err:
        print(f"check_copies: could not run: {err}", file=sys.stderr)
        return 3
    if not all_copies:
        print("check_copies: there are no agent copies yet")
        return 0
    stale = 0
    for copy in all_copies:
        found = check(root, copy)
        try:
            shown = copy.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            shown = str(copy)
        if not found:
            print(f"current: {shown}")
            continue
        stale += 1
        print(f"NOT CURRENT: {shown}")
        for line in found:
            print(f"  - {line}")
    print(f"\ncheck_copies: {len(all_copies) - stale} current, {stale} not current "
          f"(of {len(all_copies)} agent copies)")
    if stale:
        print("Bring each one up to date before its agent does any work: in that copy, "
              "`git merge main`.")
    return 2 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))