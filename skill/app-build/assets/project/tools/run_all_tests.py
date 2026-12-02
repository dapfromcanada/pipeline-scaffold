"""Run every test in the project with one command, and report "N passed, N failed".

    python tools/run_all_tests.py

It runs each command listed in tools/test_commands.txt (one per line; blank lines and lines
starting with # are skipped), from the project folder, one after another. A command passes when
it exits 0. It always runs all of them: a failure never stops the rest.

Why: "any change is new software". Every change gets the whole suite, never only the part that
changed, and one command means nobody has to remember the list.
Add a line to tools/test_commands.txt whenever a module adds a new kind of test.
Exit codes: 0 all passed, 2 at least one failed, 3 could not run (no command list).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "tools" / "test_commands.txt"


def commands(path: Path = LIST) -> list[str]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.strip().startswith("#")]


def main(root: Path = ROOT, path: Path = LIST) -> int:
    try:
        todo = commands(path)
    except OSError as err:
        print(f"run_all_tests: could not run: {err}", file=sys.stderr)
        return 3
    if not todo:
        print("run_all_tests: could not run: tools/test_commands.txt lists no commands",
              file=sys.stderr)
        return 3
    failed: list[str] = []
    for command in todo:
        print(f"\n== {command}", flush=True)
        # "python ..." runs with the same Python as this script, so it works where only
        # `python3` (or only `python`) is installed.
        run = f'"{sys.executable}" {command[7:]}' if command.startswith("python ") else command
        if subprocess.run(run, cwd=root, shell=True).returncode != 0:
            failed.append(command)
    print(f"\nrun_all_tests: {len(todo) - len(failed)} passed, {len(failed)} failed "
          f"(of {len(todo)} test commands)")
    for command in failed:
        print(f"  FAILED: {command}")
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
