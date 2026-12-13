"""Commit check: changing or deleting an existing test needs a stated reason.

The rule in CLAUDE.md: never change or delete a test to make it pass unless the owner agrees the
expected answer was wrong. Without a check, nothing shows which commits touched existing tests,
so nobody can tell a fair change from a quiet loosening. With it, every such commit carries
"[test-change: <reason>]" in its message and can be found and read:

    git log --grep "test-change:"

What counts as a test: anything in a `tests/` folder (the project's or a module's, at any
depth), the list of test commands, and the expected results of the end-to-end test. If this
project keeps tests or expected answers anywhere else, add the path to TEST_PATH.

Adding a new test file needs nothing. A real merge (Git is in the middle of one) is skipped; a
commit that only calls itself "Merge ..." is not.
Runs as a Git commit-msg hook (see .githooks/commit-msg).
Exit codes follow CONTRACTS.md: 0 pass, 2 fail (commit blocked), 3 could not run.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# The reason must hold at least three letters or digits: "[test-change: .]" says nothing.
TAG = re.compile(r"\[test-change:\s*([^\]]*)\]", re.IGNORECASE)
TEST_PATH = re.compile(r"^(?:(?:.*/)?tests/|tools/test_commands\.txt$)")


def has_reason(message: str) -> bool:
    return any(len(re.findall(r"[^\W_]", reason)) >= 3 for reason in TAG.findall(message))


def merging() -> bool:
    """True while Git is making a merge commit (MERGE_HEAD exists)."""
    out = subprocess.run(["git", "rev-parse", "--git-path", "MERGE_HEAD"],
                         capture_output=True, text=True, check=True).stdout.strip()
    return bool(out) and Path(out).exists()


def staged_changes() -> list[tuple[str, str]]:
    """(status letter, path) for each staged change, renames reported by their old path."""
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-status", "-M"],
        capture_output=True, text=True, check=True,
    ).stdout
    changes = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            changes.append((parts[0][:1], parts[1].replace("\\", "/")))
    return changes


def changed_tests(changes: list[tuple[str, str]]) -> list[str]:
    """Existing test files this commit changes, deletes or renames."""
    return sorted(path for status, path in changes if status in "MDR" and TEST_PATH.match(path))


def problems(message: str, changes: list[tuple[str, str]]) -> list[str]:
    text = "\n".join(line for line in message.splitlines() if not line.startswith("#"))
    if has_reason(text):
        return []
    return changed_tests(changes)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("check_test_changes: no commit message file given", file=sys.stderr)
        return 3
    try:
        message = open(argv[1], encoding="utf-8").read()
        if merging():
            return 0
        changes = staged_changes()
    except (OSError, subprocess.CalledProcessError) as err:
        print(f"check_test_changes: could not run: {err}", file=sys.stderr)
        return 3
    found = problems(message, changes)
    if not found:
        return 0
    print("Commit blocked: it changes or deletes existing tests:", file=sys.stderr)
    for path in found[:20]:
        print(f"  - {path}", file=sys.stderr)
    if len(found) > 20:
        print(f"  ... and {len(found) - 20} more", file=sys.stderr)
    print('Say why in the message: "[test-change: reason]", for example "[test-change: the '
          'expected total was wrong, the owner agreed 2026-01-15]". See CLAUDE.md, Testing.',
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
