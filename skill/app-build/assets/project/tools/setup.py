"""One-time setup for a new copy of this project. Works on Windows and Linux.

    python tools/setup.py            do it
    python tools/setup.py --dry-run  only show what it would do

What it does, and nothing else:
  0. Copies templates/dot-claude/ to .claude/ (the module guard and its settings), only files
     that aren't there yet. A file that is there but differs is reported and left alone.
  1. Makes the shared mailbox folders (mail/<who>/done/) for the overseer, every module and
     every area in .claude/agent-areas.json. The mailbox is gitignored, so a fresh copy has none.
  2. Starts a Git repository if there isn't one, on branch "main".
  3. Turns on the commit checks: git config core.hooksPath .githooks, and marks the hook file
     as runnable (Git on Linux silently ignores a hook that isn't).
  4. Checks that the `python` command works (the module guard hook calls `python`).

Safe by design: it never deletes, never overwrites a file, never commits or pushes. Run it again
any time; it skips whatever is already done.
Exit codes: 0 all set, 1 something needs attention, 3 could not run (wrong folder).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUST = ["CLAUDE.md", "oversight/LEAD.md", "templates/dot-claude/hooks/module_guard.py",
        ".githooks/commit-msg"]
MASTER = ("templates", "dot-claude")


def mailboxes(root: Path) -> list[str]:
    names = ["overseer"]
    modules = root / "modules"
    if modules.is_dir():
        names += sorted(p.name for p in modules.iterdir() if (p / "MODULE.md").is_file())
    areas = root.joinpath(*MASTER) / "agent-areas.json"
    if areas.is_file():
        try:
            data = json.loads(areas.read_text(encoding="utf-8-sig"))
            names += sorted(n for n in data if isinstance(n, str))
        except ValueError:
            print("  heads up: .claude/agent-areas.json can't be read; the guard will block "
                  "every agent until it is fixed.")
    return list(dict.fromkeys(names))


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def main(argv: list[str], root: Path = ROOT) -> int:
    dry = "--dry-run" in argv
    missing = [m for m in MUST if not (root / m).exists()]
    if missing:
        print(f"Stopped: {', '.join(missing)} not found in {root}. Is this the project folder?",
              file=sys.stderr)
        return 3
    problems = 0
    print(("DRY RUN: nothing will be changed.\n" if dry else "") + f"Project folder: {root}")

    print("\n== 0. Module guard and Claude Code settings (.claude/)")
    master = root.joinpath(*MASTER)
    for src in sorted(p for p in master.rglob("*") if p.is_file()):
        rel = src.relative_to(master).as_posix()
        to = root / ".claude" / rel
        if to.exists():
            if to.read_bytes() == src.read_bytes():
                print(f"  skip (already there): .claude/{rel}")
            else:
                print(f"  DIFFERS from templates/dot-claude/{rel}: .claude/{rel} was left alone. "
                      "Make the two the same.")
                problems += 1
        elif dry:
            print(f"  would copy: .claude/{rel}")
        else:
            try:
                to.parent.mkdir(parents=True, exist_ok=True)
                to.write_bytes(src.read_bytes())
                print(f"  copied: .claude/{rel}")
            except OSError as err:
                print(f"  could not write .claude/{rel}: {err}")
                problems += 1

    print("\n== 1. Shared mailbox (mail/<who>/done/)")
    for name in mailboxes(root):
        box = root / "mail" / name / "done"
        if box.is_dir():
            print(f"  skip (already there): mail/{name}/done")
        elif dry:
            print(f"  would make: mail/{name}/done")
        else:
            box.mkdir(parents=True, exist_ok=True)
            print(f"  made: mail/{name}/done")

    print("\n== 2. Git repository")
    if not shutil.which("git"):
        print("  Git is not installed. Install it, then run this again.")
        problems += 1
    else:
        if (root / ".git").exists():
            print("  skip (already a Git repository)")
        elif dry:
            print("  would run: git init -b main")
        elif git(root, "init", "-b", "main").returncode != 0:
            print("  git init failed.")
            problems += 1
        else:
            print("  started a Git repository on branch main")

        print("\n== 3. Commit checks (core.hooksPath = .githooks)")
        if not (root / ".git").exists():
            print("  would run: git config core.hooksPath .githooks" if dry
                  else "  skipped: there is no Git repository")
        elif git(root, "config", "--get", "core.hooksPath").stdout.strip() == ".githooks":
            print("  skip (already on)")
        elif dry:
            print("  would run: git config core.hooksPath .githooks")
        else:
            git(root, "config", "core.hooksPath", ".githooks")
            print("  commit checks turned on")

        print("\n== 3b. The commit check file can be run (Linux and macOS need this)")
        hook = root / ".githooks" / "commit-msg"
        if dry:
            print("  would mark .githooks/commit-msg as runnable")
        else:
            hook.chmod(hook.stat().st_mode | 0o111)
            staged = git(root, "ls-files", "-s", ".githooks/commit-msg").stdout
            if staged and not staged.startswith("100755"):
                git(root, "update-index", "--chmod=+x", ".githooks/commit-msg")
                print("  marked as runnable, and staged that for your next commit (Git on Linux "
                      "ignores a hook that isn't runnable)")
            else:
                print("  ok")

    print("\n== 4. The `python` command (the module guard hook calls it)")
    found = shutil.which("python")
    ok = False
    if found:
        try:
            out = subprocess.run([found, "--version"], capture_output=True, text=True, timeout=30)
            ok = out.returncode == 0 and "Python 3" in (out.stdout + out.stderr)
        except (OSError, subprocess.TimeoutExpired):
            ok = False
    if ok:
        print(f"  found: {found}")
    else:
        print("  `python` does not start Python 3 here (this script was started another way).\n"
              "  Until it does, the module guard can't run and Claude Code will block or skip it.\n"
              "  Linux: install the `python-is-python3` package. Windows: install Python from\n"
              "  python.org with 'Add to PATH' ticked (the Microsoft Store shortcut doesn't count).")
        problems += 1

    print("\n== Done")
    if problems:
        print(f"{problems} thing(s) need attention above. Fix them and run this again; finished "
              "steps are skipped.")
        return 1
    print("All set. Nothing was deleted or overwritten.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
