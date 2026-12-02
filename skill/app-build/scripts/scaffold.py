"""Build the base structure of a multi-module project from this skill's templates.

    python scaffold.py --plan plan.json --target <folder> [--dry-run]
    python scaffold.py --check --target <folder>

plan.json (written from the interview):
    {
      "project": "ShopSuite",
      "owner": "Sam",
      "modules": [{"name": "jobs", "covers": "Work orders and job types"}, ...],
      "areas": {"shell": ["apps/shell"]}          (optional: agents that are not modules)
    }

What it does: copies assets/project/ into the target folder, fills in the project name, owner,
date and module lists, makes each module folder from the module templates, and makes the mailbox
folders. It does NOT touch Git and does NOT make `.claude/`: the guard files go to
`templates/dot-claude/`, and the project's own `python tools/setup.py` copies them into place.

Safe by design: it never deletes and never overwrites. If the target already holds a CLAUDE.md
it stops, because that folder is already a project. Any other file that already exists is
skipped and reported.

--check lists every {{PLACEHOLDER}} still left in the target's docs. Those are the parts only
the interview can fill in (what the project is, its worst bugs, its phases, its shared rules).
Exit codes: 0 pass, 2 fail (bad plan, folder already a project, placeholders left), 3 could not run.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "project"
NAME = re.compile(r"^[a-z][a-z0-9_]*$")
DOT = {"dot-githooks": ".githooks", "dot-gitignore": ".gitignore",
       "dot-gitattributes": ".gitattributes"}
# The .claude files are delivered as templates/dot-claude/, and the project's own tools/setup.py
# copies them to .claude/ on the user's computer. Why: a chat session is not allowed to write
# into a .claude folder on the user's disk, so a project copied there would arrive without its
# guard. Setup runs on their computer and can.
CLAUDE_MASTER = ("templates", "dot-claude")
TEXT = {".md", ".py", ".txt", ".json", ".sh", ".ps1", ""}
PLACEHOLDER = re.compile(r"\{\{[A-Z_]+\}\}")
SKIP_CHECK = {".git", ".agent-copies", "mail", "node_modules", ".venv", "__pycache__"}


class BadPlan(Exception):
    pass


def read_plan(path: Path) -> dict:
    try:
        plan = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as err:
        raise BadPlan(f"can't read the plan: {err}") from err
    for key in ("project", "owner"):
        if not isinstance(plan.get(key), str) or not plan[key].strip():
            raise BadPlan(f'the plan needs "{key}"')
    modules = plan.get("modules")
    if not isinstance(modules, list) or not modules:
        raise BadPlan('the plan needs "modules": at least one')
    seen: set[str] = set()
    for m in modules:
        name = m.get("name") if isinstance(m, dict) else None
        if not isinstance(name, str) or not NAME.match(name):
            raise BadPlan(f"module name {name!r}: use lowercase letters, digits and _ only, "
                          "starting with a letter (e.g. jobs, work_orders)")
        if name in seen or name == "overseer":
            raise BadPlan(f"module name {name!r} is used twice or is reserved")
        seen.add(name)
    areas = plan.get("areas", {})
    if not isinstance(areas, dict):
        raise BadPlan('"areas" must look like {"shell": ["apps/shell"]}')
    for name, paths in areas.items():
        ok = (NAME.match(str(name)) and name != "overseer" and isinstance(paths, list) and paths
              and all(isinstance(p, str) and p.strip("/") and not p.startswith("/")
                      and ".." not in p.split("/") and "\\" not in p for p in paths))
        if not ok:
            raise BadPlan(f"area {name!r}: give a lowercase name and a list of paths inside the "
                          "project, with forward slashes")
    return plan


def fill(text: str, plan: dict, today: str) -> str:
    rows = "\n".join(f"| {m['name']} | {m.get('covers') or '_to be written_'} |"
                     for m in plan["modules"])
    status = "\n".join(f"| {m['name']} | | not started | none | |" for m in plan["modules"])
    for key, value in (("{{PROJECT}}", plan["project"].strip()), ("{{OWNER}}", plan["owner"].strip()),
                       ("{{DATE}}", today), ("{{MODULE_ROWS}}", rows), ("{{STATUS_ROWS}}", status)):
        text = text.replace(key, value)
    return text


def target_path(target: Path, rel: Path) -> Path:
    parts = list(rel.parts)
    if parts[0] == "dot-claude":
        return target.joinpath(*CLAUDE_MASTER, *parts[1:])
    parts[0] = DOT.get(parts[0], parts[0])
    return target.joinpath(*parts)


def build(plan: dict, target: Path, dry: bool) -> list[str]:
    today = datetime.date.today().isoformat()
    log: list[str] = []

    def write(to: Path, data: bytes | str) -> None:
        rel = to.relative_to(target).as_posix()
        if to.exists():
            log.append(f"skip (already there): {rel}")
            return
        log.append(f"{'would make' if dry else 'made'}: {rel}")
        if dry:
            return
        to.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, str):
            to.write_text(data, encoding="utf-8", newline="\n")
        else:
            to.write_bytes(data)
        if to.suffix == ".sh" or to.parent.name == ".githooks":
            to.chmod(to.stat().st_mode | 0o111)  # Git on Linux ignores a hook that isn't runnable

    for src in sorted(p for p in ASSETS.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        to = target_path(target, src.relative_to(ASSETS))
        if src.suffix in TEXT:
            write(to, fill(src.read_text(encoding="utf-8"), plan, today))
        else:
            write(to, src.read_bytes())

    if plan.get("areas"):
        write(target.joinpath(*CLAUDE_MASTER) / "agent-areas.json",
              json.dumps({k: [p.strip("/") for p in v] for k, v in plan["areas"].items()}, indent=2) + "\n")

    template = ASSETS / "templates" / "module"
    for m in plan["modules"]:
        for src in sorted(p for p in template.rglob("*") if p.is_file()):
            text = fill(src.read_text(encoding="utf-8"), plan, today).replace("<name>", m["name"])
            write(target / "modules" / m["name"] / src.relative_to(template), text)

    for box in ["overseer", *[m["name"] for m in plan["modules"]], *plan.get("areas", {})]:
        folder = target / "mail" / box / "done"
        if folder.is_dir():
            continue
        log.append(f"{'would make' if dry else 'made'}: mail/{box}/done/")
        if not dry:
            folder.mkdir(parents=True, exist_ok=True)
    return log


def left_over(target: Path) -> list[str]:
    found: list[str] = []
    for path in sorted(target.rglob("*.md")):
        rel = path.relative_to(target)
        if SKIP_CHECK & set(rel.parts) or rel.parts[0] == "templates":
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for hit in PLACEHOLDER.findall(line):
                found.append(f"{rel.as_posix()}:{n}: {hit}")
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the base structure of a multi-module project.")
    ap.add_argument("--target", required=True)
    ap.add_argument("--plan")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    target = Path(args.target).expanduser().resolve()

    if args.check:
        if not target.is_dir():
            print(f"scaffold: {target} is not a folder", file=sys.stderr)
            return 3
        found = left_over(target)
        for line in found:
            print(line)
        print(f"scaffold check: {len(found)} placeholder(s) still to fill in" if found
              else "scaffold check: every placeholder is filled in")
        return 2 if found else 0

    if not args.plan:
        print("scaffold: give --plan plan.json (or --check)", file=sys.stderr)
        return 3
    try:
        plan = read_plan(Path(args.plan))
    except BadPlan as err:
        print(f"scaffold: {err}", file=sys.stderr)
        return 2
    if (target / "CLAUDE.md").exists():
        print(f"scaffold: {target} already has a CLAUDE.md, so it is already a project. Nothing "
              "was changed. Pick another folder, or add modules there with tools/new_module.py.",
              file=sys.stderr)
        return 2
    if target.exists() and not target.is_dir():
        print(f"scaffold: {target} is a file, not a folder", file=sys.stderr)
        return 2
    try:
        log = build(plan, target, args.dry_run)
    except OSError as err:
        print(f"scaffold: could not run: {err}", file=sys.stderr)
        return 3
    for line in log:
        print(line)
    made = sum(not line.startswith("skip") for line in log)
    print(f"\nscaffold: {'would make' if args.dry_run else 'made'} {made} item(s), "
          f"skipped {len(log) - made} that were already there, in {target}")
    if not args.dry_run:
        print("Next: fill in the placeholders (--check lists them), then run "
              "`python tools/setup.py` in the project folder.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
