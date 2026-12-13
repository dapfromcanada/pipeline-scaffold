"""A lock for things the agents share: one database, one test area, one device.

Every agent works in its own copy of the repo, but some things exist only once on this computer.
Two sessions using one of them at the same time give test results nobody can trust. The lock is
a file in the shared mailbox, `mail/lock-<what>` in the main folder, so every copy sees the
same one. It is made "create-new only": if the file is already there, you don't have the lock.

    python tools/shared_lock.py take database "jobs: resetting the test database"
    python tools/shared_lock.py release database
    python tools/shared_lock.py show

`tools/run_all_tests.py` takes and releases locks itself for any `lock: <what>` line in
`tools/test_commands.txt`. Use this command for work outside the test run.

Rules: take it right before, release it right after, and release only your own. If a lock is
held by a session that is gone, tell the overseer; the overseer checks and removes the file.
Exit codes: 0 done, 2 someone else holds it, 3 could not run.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


def main_folder(root: Path = ROOT) -> Path:
    """The main folder (the one every agent copy belongs to); `root` itself if Git can't say."""
    try:
        out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                             cwd=root, capture_output=True, text=True)
    except OSError:
        return root
    common = Path(out.stdout.strip()) if out.returncode == 0 and out.stdout.strip() else None
    if common is None or common.name != ".git" or not common.is_dir():
        return root
    # A plain folder inside someone else's repository is not an agent copy of it.
    if not (root / ".git").exists():
        return root
    return common.parent


def lock_path(what: str, root: Path = ROOT) -> Path:
    if not NAME.match(what):
        raise ValueError(f"a lock name is lower-case letters, digits, - and _; got {what!r}")
    return main_folder(root) / "mail" / f"lock-{what}"


def holder(what: str, root: Path = ROOT) -> str | None:
    """What the lock file says, or None if nobody holds the lock."""
    try:
        return lock_path(what, root).read_text(encoding="utf-8").strip() or "(no note)"
    except FileNotFoundError:
        return None


def take(what: str, note: str, root: Path = ROOT) -> str | None:
    """Take the lock. Returns the text written (keep it for release), or None if it is held."""
    path = lock_path(what, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = f"{note} | taken {datetime.now().isoformat(timespec='seconds')} | pid {os.getpid()}"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)  # fails if the file exists
    except FileExistsError:
        return None
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    return text


def wait_and_take(what: str, note: str, root: Path = ROOT, minutes: float = 60,
                  every: float = 15) -> str | None:
    """Take the lock, waiting while someone else holds it. None if the wait ran out."""
    deadline = time.monotonic() + minutes * 60
    said = 0.0
    while True:
        text = take(what, note, root)
        if text is not None:
            return text
        if time.monotonic() >= deadline:
            return None
        if time.monotonic() - said >= 60 or not said:
            print(f"waiting for lock '{what}': {holder(what, root)}", flush=True)
            said = time.monotonic()
        time.sleep(every)


def release(what: str, root: Path = ROOT, text: str | None = None) -> bool:
    """Remove the lock. With `text`, only if the file still holds exactly that (your own lock)."""
    path = lock_path(what, root)
    if text is not None and holder(what, root) != text:
        return False
    try:
        path.unlink()
    except FileNotFoundError:
        return False
    return True


def main(argv: list[str], root: Path = ROOT) -> int:
    args = argv[1:]
    try:
        if args[:1] == ["show"] and len(args) == 1:
            box = main_folder(root) / "mail"
            locks = sorted(box.glob("lock-*")) if box.is_dir() else []
            for path in locks:
                print(f"{path.name[5:]}: {path.read_text(encoding='utf-8').strip()}")
            if not locks:
                print("no locks are held")
            return 0
        if args[:1] == ["take"] and len(args) == 3 and args[2].strip():
            if take(args[1], args[2].strip(), root) is None:
                print(f"'{args[1]}' is held: {holder(args[1], root)}", file=sys.stderr)
                return 2
            print(f"you hold '{args[1]}'. Release it as soon as you're done.")
            return 0
        if args[:1] == ["release"] and len(args) == 2:
            print(f"released '{args[1]}'" if release(args[1], root)
                  else f"'{args[1]}' was not held")
            return 0
    except (OSError, ValueError) as err:
        print(f"shared_lock: could not run: {err}", file=sys.stderr)
        return 3
    print('usage: shared_lock.py take <what> "<who and why>" | release <what> | show',
          file=sys.stderr)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
