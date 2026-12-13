"""Claude Code hook: an agent session can only edit its own files.

Runs before every Edit, Write, MultiEdit or NotebookEdit (see .claude/settings.json).

Which agent is this session? In order:
  1. A marker file called `.agent-module` at the root of the folder the session was opened in,
     holding one word: the module name (e.g. `jobs`). It is gitignored, so each folder keeps its
     own: each agent works in its own copy of the repo (a git worktree) inside the main folder,
     in `.agent-copies/<name>/`.
  2. Otherwise the AGENT_MODULE environment variable (set by tools/session.sh or session.ps1).
  3. Neither: in the main folder (the one holding the real .git folder) the session is the
     overseer (oversight/LEAD.md) and has no limit. In an agent copy every edit is blocked: a
     copy that lost its marker must not get the overseer's freedom.

What a module session may edit: everything in `modules/<name>/` EXCEPT its `SPEC.md` (the spec
changes only when the owner decides; the overseer edits it), plus `docs/DEPENDENCIES.md`.

Agents that are not modules (for example one that builds the shared app shell) are listed in
`.claude/agent-areas.json`: {"shell": ["apps/"]} lets a session marked `shell` edit `apps/` only.

Every session may also write in the shared mailbox, `mail/` in the main folder (the folder that
holds the real .git), wherever the session itself was opened. That is how sessions pass notes.

When in doubt it blocks: a marker it can't read, a name that is neither a module nor a listed
area, an areas file it can't read, a marker and AGENT_MODULE that disagree, or an agent copy
with no marker all block every edit, with a message saying why.

Limit: this covers Claude's edit tools. A shell command can still write files, so the
commit checks and the overseer's review remain the backstop.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

MARKER = ".agent-module"
AREAS_FILE = ".claude/agent-areas.json"
MODULE_NAME = re.compile(r"^[a-z0-9_]+$")


class GuardError(Exception):
    """Something is wrong with the session's module setting; every edit is blocked."""


def is_module(root: Path, name: str) -> bool:
    return (root / "modules" / name / "MODULE.md").is_file()


def read_areas(root: Path) -> dict[str, list[str]]:
    """Agents that are not modules, and the paths each may edit. Empty if there is no file."""
    path = root / AREAS_FILE
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as err:
        raise GuardError(f"could not read {AREAS_FILE}: {err}") from err
    if not isinstance(data, dict):
        raise GuardError(f"{AREAS_FILE} must be a list of names, each with its paths")
    areas: dict[str, list[str]] = {}
    for name, paths in data.items():
        ok = (isinstance(name, str) and MODULE_NAME.match(name) and isinstance(paths, list) and paths
              and all(isinstance(p, str) and p.strip("/") and not p.startswith("/")
                      and ".." not in p.split("/") and "\\" not in p for p in paths))
        if not ok:
            raise GuardError(f"{AREAS_FILE}: the entry for {name!r} is not a list of paths inside the repo")
        areas[name] = [p.strip("/") for p in paths]
    return areas


def is_own_spec(rel: str, root: Path, module: str) -> bool:
    return is_module(root, module) and rel == f"modules/{module}/SPEC.md"


def allowed(rel: str, root: Path, module: str) -> bool:
    """May a session for this module (or area) edit this path, relative to the repo root?"""
    if is_module(root, module):
        if rel == f"modules/{module}/SPEC.md":
            return False  # the spec changes only when the owner decides
        if rel.startswith(f"modules/{module}/") or rel == "docs/DEPENDENCIES.md":
            return True
    for prefix in read_areas(root).get(module, []):
        if rel == prefix or rel.startswith(prefix + "/"):
            return True
    return False


def find_root(start: str) -> Path:
    """The folder the session was opened in: the nearest folder at or above `start` holding
    .git (a folder in the main checkout, a file in a git worktree). `start` if none is found."""
    here = Path(start).resolve()
    for folder in (here, *here.parents):
        if (folder / ".git").exists():
            return folder
    return here


def main_folder(root: Path) -> Path | None:
    """The main folder: the one holding the real .git folder. For an agent copy (a git worktree,
    whose .git is a file pointing into the main .git), follow that pointer. None if unsure."""
    dot_git = root / ".git"
    if dot_git.is_dir():
        return root
    try:
        line = dot_git.read_text(encoding="utf-8").strip()
        if not line.startswith("gitdir:"):
            return None
        gitdir = Path(line[len("gitdir:"):].strip())
        if not gitdir.is_absolute():
            gitdir = root / gitdir
        common = (gitdir / (gitdir / "commondir").read_text(encoding="utf-8").strip()).resolve()
    except (OSError, UnicodeDecodeError):
        return None
    if common.name != ".git" or not common.is_dir():
        return None
    return common.parent


def in_mailbox(file_path: str, root: Path) -> bool:
    """True if the file is inside the shared mailbox, <main folder>/mail/."""
    main = main_folder(root)
    if main is None:
        return False
    try:
        Path(file_path).resolve().relative_to((main / "mail").resolve())
    except ValueError:
        return False
    return True


def read_marker(root: Path) -> str | None:
    """The module named in the marker file, or None if there is no marker file."""
    marker = root / MARKER
    if not marker.exists():
        return None
    try:
        # utf-8-sig: PowerShell's Out-File adds a byte-order mark; it is not part of the name.
        text = marker.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeDecodeError) as err:
        raise GuardError(f"could not read {MARKER}: {err}") from err
    if not MODULE_NAME.match(text):
        raise GuardError(f"{MARKER} must hold one module name, like 'jobs'; it holds {text!r}")
    return text


def session_module(root: Path) -> str:
    """The module this session is limited to; empty for the overseer."""
    marked = read_marker(root)
    env = os.environ.get("AGENT_MODULE", "").strip()
    if marked and env and marked != env:
        raise GuardError(f"{MARKER} says '{marked}' but AGENT_MODULE says '{env}'; fix one of them")
    module = marked or env
    if not module and not (root / ".git").is_dir():
        # No marker, and this is not the main folder: an agent copy (its .git is a file), or a
        # folder with no .git at all. Only the main folder's session is the overseer.
        raise GuardError(f"this folder has no {MARKER} and is not the main folder; write the "
                         f"module name into {root / MARKER}, or ask the overseer")
    # Read the areas file for every limited session, so a broken one blocks everyone
    # instead of quietly dropping an agent's limits.
    areas = read_areas(root) if module else {}
    if module and not is_module(root, module) and module not in areas:
        raise GuardError(f"there is no module called '{module}' (modules/{module}/MODULE.md is missing) "
                         f"and no area called '{module}' in {AREAS_FILE}")
    return module


def relative_path(file_path: str, root: Path) -> str | None:
    """The file's path relative to the repo root, with forward slashes; None if outside it."""
    try:
        rel = Path(file_path).resolve().relative_to(root.resolve())
    except ValueError:
        return None
    return rel.as_posix()


def main() -> int:
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict):
            raise ValueError("not an object")
    except ValueError:
        event = None
    start = os.environ.get("CLAUDE_PROJECT_DIR") or (event or {}).get("cwd") or os.getcwd()
    root = find_root(start)

    try:
        module = session_module(root)
    except GuardError as err:
        print(f"Blocked: the module guard can't tell which module this session is for: {err}.",
              file=sys.stderr)
        return 2
    if not module:
        return 0  # the overseer: no limit
    if event is None:
        print("module_guard: could not read the hook input", file=sys.stderr)
        return 2  # fail closed: a guard that can't read its input blocks

    tool_input = event.get("tool_input") or {}
    # NotebookEdit names its file notebook_path; the others use file_path.
    file_path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    if file_path and in_mailbox(file_path, root):
        return 0  # the shared mailbox: every session may leave notes there
    rel = relative_path(file_path, root) if file_path else None
    try:
        if rel is not None and allowed(rel, root, module):
            return 0
    except GuardError as err:
        print(f"Blocked: {err}.", file=sys.stderr)
        return 2
    if rel is not None and is_own_spec(rel, root, module):
        print(f"Blocked: this is the '{module}' session and SPEC.md changes only when the owner "
              f"decides. Send the overseer a note in the shared mailbox saying what should change "
              f"and why.", file=sys.stderr)
        return 2
    shown = rel or file_path or "(no path)"
    print(
        f"Blocked: this is the '{module}' session and {shown} is not one of its files. "
        f"If another module needs a change, send it a note in the shared mailbox "
        f"(mail/<name>/ in the main folder; see CLAUDE.md). Never ask the owner to carry it.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
