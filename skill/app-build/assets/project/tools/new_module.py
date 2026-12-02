"""Add a module: its folder from templates/module/, and its mailbox.

    python tools/new_module.py jobs            make modules/jobs/ and mail/jobs/done/
    python tools/new_module.py jobs --dry-run  only show what it would do

Never overwrites or deletes: a file that is already there is skipped and said so.
Exit codes: 0 pass, 2 fail (a bad name), 3 could not run.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def add_module(root: Path, name: str, dry_run: bool = False) -> list[str]:
    """Make the module's files. Returns one line per thing done or skipped."""
    done: list[str] = []
    src = root / "templates" / "module"
    if not src.is_dir():
        raise OSError(f"{src} is missing")
    target = root / "modules" / name
    for template in sorted(src.rglob("*")):
        if not template.is_file():
            continue
        to = target / template.relative_to(src)
        if to.exists():
            done.append(f"skip (already there): {to.relative_to(root).as_posix()}")
            continue
        done.append(f"{'would make' if dry_run else 'made'}: {to.relative_to(root).as_posix()}")
        if not dry_run:
            to.parent.mkdir(parents=True, exist_ok=True)
            text = template.read_text(encoding="utf-8").replace("<name>", name)
            to.write_text(text, encoding="utf-8", newline="\n")
    box = root / "mail" / name / "done"
    if not box.is_dir():
        done.append(f"{'would make' if dry_run else 'made'}: mail/{name}/done/")
        if not dry_run:
            box.mkdir(parents=True, exist_ok=True)
    return done


def main(argv: list[str], root: Path = ROOT) -> int:
    names = [a for a in argv[1:] if not a.startswith("--")]
    dry_run = "--dry-run" in argv
    if len(names) != 1:
        print("usage: python tools/new_module.py <name> [--dry-run]", file=sys.stderr)
        return 3
    name = names[0]
    if not NAME.match(name):
        print(f"new_module: {name!r} is not a module name. Use lowercase letters, digits and _ "
              "only, starting with a letter (e.g. jobs, work_orders).", file=sys.stderr)
        return 2
    try:
        for line in add_module(root, name, dry_run):
            print(line)
    except OSError as err:
        print(f"new_module: could not run: {err}", file=sys.stderr)
        return 3
    if not dry_run:
        print(f"Next: list '{name}' in docs/DEPENDENCIES.md and oversight/STATUS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
