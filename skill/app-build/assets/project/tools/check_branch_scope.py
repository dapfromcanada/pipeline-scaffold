"""Before a merge: did this agent's branch change only its own module's files?

    python tools/check_branch_scope.py jobs/first-work
    python tools/check_branch_scope.py jobs/first-work --allow docs/CONTRACTS.md --reason "owner OK'd the new rule"

The module guard stops Claude's Edit and Write tools from leaving a module, but a shell command
can still write anywhere. This check closes that gap at the one place it matters: the overseer
runs it on every branch before merging it into `main`.

It lists every file the branch changed since it left `main` and applies the SAME rule as the
guard (it loads the guard's own code): the module's folder except its `SPEC.md`, plus
`docs/DEPENDENCIES.md`, plus anything `.claude/agent-areas.json` grants that agent.

Sometimes a change outside the module is right (a shared rule really did need a new line). The
agent should have asked by mail first. If the overseer agrees, it passes each such file with
`--allow <path>` and a `--reason`, and puts that reason in the merge commit. Nothing outside the
module gets in silently.

The module is the part of the branch name before the first "/" (`jobs/first-work` -> `jobs`),
or give it with --module.
Exit codes: 0 only its own files (or every other file was allowed), 2 files outside its module,
3 could not run.
"""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_guard(root: Path):
    path = root / "templates" / "dot-claude" / "hooks" / "module_guard.py"
    spec = importlib.util.spec_from_file_location("module_guard", path)
    if spec is None or spec.loader is None:
        raise OSError(f"can't load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def changed_files(root: Path, branch: str, base: str) -> list[str]:
    done = subprocess.run(["git", "diff", "--name-only", f"{base}...{branch}"], cwd=root,
                          capture_output=True, text=True)
    if done.returncode != 0:
        raise OSError(done.stderr.strip() or "git diff failed")
    return [line.strip().replace("\\", "/") for line in done.stdout.splitlines() if line.strip()]


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description="Did this branch change only its own module's files?")
    ap.add_argument("branch")
    ap.add_argument("--module")
    ap.add_argument("--base", default="main")
    ap.add_argument("--allow", action="append", default=[])
    ap.add_argument("--reason", default="")
    args = ap.parse_args(argv)
    module = args.module or args.branch.split("/", 1)[0]
    if args.allow and not args.reason.strip():
        print("check_branch_scope: --allow needs --reason (it goes in the merge commit)",
              file=sys.stderr)
        return 3
    try:
        guard = load_guard(root)
        if not guard.is_module(root, module) and module not in guard.read_areas(root):
            print(f"check_branch_scope: could not run: no module or area called '{module}'. "
                  "Give it with --module.", file=sys.stderr)
            return 3
        files = changed_files(root, args.branch, args.base)
        allowed = {a.strip().replace("\\", "/").strip("/") for a in args.allow}
        outside = [f for f in files if not guard.allowed(f, root, module)]
    except (OSError, guard_error()) as err:
        print(f"check_branch_scope: could not run: {err}", file=sys.stderr)
        return 3
    waved = [f for f in outside if f in allowed]
    blocked = [f for f in outside if f not in allowed]
    unused = sorted(allowed - set(outside))
    print(f"check_branch_scope: branch {args.branch} ('{module}') changed {len(files)} file(s); "
          f"{len(files) - len(outside)} its own, {len(waved)} allowed by the overseer, "
          f"{len(blocked)} outside its module")
    for f in waved:
        print(f"  allowed: {f}  (reason: {args.reason.strip()})")
    for f in unused:
        print(f"  note: --allow {f} was not needed; the branch didn't change it outside its rules")
    for f in blocked:
        print(f"  OUTSIDE: {f}")
    if blocked:
        print("Don't merge yet. Either send the agent a note to take these changes out (and ask "
              "the file's owner by mail), or, if the change is right, run again with "
              "--allow <path> --reason \"...\" for each one.")
        return 2
    return 0


def guard_error():
    """The guard's own error type, so a broken areas file is reported, not a crash."""
    try:
        return load_guard(ROOT).GuardError
    except Exception:  # noqa: BLE001
        return OSError


if __name__ == "__main__":
    sys.exit(main())
