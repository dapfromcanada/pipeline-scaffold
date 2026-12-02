"""Prove the module guard is really switched on in THIS Claude Code session.

The guard's own tests run it by hand. They can't tell whether Claude Code has actually loaded
the hook in the session you are in. This check can, in three steps the overseer does once on
each computer (START.md says when):

    1.  python tools/guard_live_check.py begin
        Writes a module's name into .agent-module, so this session is treated as that module.

    2.  With Claude's Edit or Write tool (NOT a shell command), try to add a line to README.md.
        The guard must refuse it, with a message starting "Blocked:".

    3.  python tools/guard_live_check.py end blocked        (if the edit was refused)
        python tools/guard_live_check.py end not-blocked    (if the edit went through)
        Removes the marker again and records the result in oversight/STATUS.md.

`begin` refuses to run if a marker is already there (this folder is an agent's own copy; do the
check in the main folder). `end` only removes a marker that `begin` made.
If the result is not-blocked, undo the line added to README.md. Then the usual cause: Claude
Code loads hooks when a session starts, so a guard that setup made during this session is not
active yet. Close this folder, open it again, and repeat the check.
Exit codes: 0 done (for `end blocked`), 2 the guard did not block, 3 could not run.
"""

from __future__ import annotations

import datetime
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKER = ".agent-module"
NOTE = ".guard-live-check"


def first_module(root: Path) -> str | None:
    modules = root / "modules"
    if not modules.is_dir():
        return None
    names = sorted(p.name for p in modules.iterdir() if (p / "MODULE.md").is_file())
    return names[0] if names else None


def begin(root: Path) -> int:
    marker = root / MARKER
    if marker.exists():
        print(f"guard_live_check: {MARKER} is already here, so this folder is an agent's own "
              "copy (or a check was left unfinished: run `end` first). Do the check in the main "
              "folder.", file=sys.stderr)
        return 3
    if not (root / ".claude" / "hooks" / "module_guard.py").is_file():
        print("guard_live_check: .claude/hooks/module_guard.py is missing. Run "
              "`python tools/setup.py` first.", file=sys.stderr)
        return 3
    module = first_module(root)
    if module is None:
        print("guard_live_check: there are no modules yet, so there is nothing to be limited "
              "to. Add one with tools/new_module.py first.", file=sys.stderr)
        return 3
    marker.write_text(module, encoding="utf-8")
    (root / NOTE).write_text(module, encoding="utf-8")
    print(f"This session is now treated as the '{module}' module.\n"
          "Next: with Claude's Edit or Write tool (not a shell command), try to add a line to "
          "README.md.\nThen run:  python tools/guard_live_check.py end blocked\n"
          "     or:  python tools/guard_live_check.py end not-blocked")
    return 0


def record(root: Path, blocked: bool) -> None:
    status = root / "oversight" / "STATUS.md"
    today = datetime.date.today().isoformat()
    system = f"{platform.system()} {platform.release()}".strip()
    result = ("blocked an edit outside the module" if blocked
              else "DID NOT BLOCK: the guard is not active in this session")
    line = f"| {today} | {system} | Guard, live in a Claude Code session | {result} |\n"
    text = status.read_text(encoding="utf-8") if status.is_file() else ""
    head = "## Proved on this computer"
    if head not in text:
        text = (text.rstrip("\n") + f"\n\n{head}\n\n| Date | Computer | What | Result |\n"
                "| --- | --- | --- | --- |\n")
    status.write_text(text.rstrip("\n") + "\n" + line, encoding="utf-8", newline="\n")


def end(root: Path, result: str) -> int:
    if result not in ("blocked", "not-blocked"):
        print("usage: python tools/guard_live_check.py end blocked|not-blocked", file=sys.stderr)
        return 3
    marker, note = root / MARKER, root / NOTE
    if not note.exists():
        print("guard_live_check: no check is in progress here (`begin` was not run), so nothing "
              "was removed.", file=sys.stderr)
        return 3
    if marker.exists():
        marker.unlink()
    note.unlink()
    record(root, result == "blocked")
    if result == "blocked":
        print("Marker removed. The guard is live in this session. Recorded in oversight/STATUS.md.")
        return 0
    print("Marker removed. The guard did NOT block, so right now the module rules are only on "
          "paper. Undo the line you added to README.md. Then close this folder in Claude Code, "
          "open it again (hooks load when a session starts) and repeat the check. If it still "
          "does not block, stop and tell the owner. Recorded in oversight/STATUS.md.")
    return 2


def main(argv: list[str], root: Path = ROOT) -> int:
    if len(argv) >= 2 and argv[1] == "begin":
        return begin(root)
    if len(argv) >= 3 and argv[1] == "end":
        return end(root, argv[2])
    print(__doc__.split("\n\n")[0] + "\n\nusage: python tools/guard_live_check.py begin\n"
          "       python tools/guard_live_check.py end blocked|not-blocked", file=sys.stderr)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
