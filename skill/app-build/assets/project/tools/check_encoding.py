"""Check every text file in the repo for the three ways an encoding goes wrong.

    python tools/check_encoding.py

Why: one tool that saves a file its own way is enough. Windows PowerShell's `>` writes UTF-16;
some editors add a byte-order mark; text read as the wrong encoding and saved again turns a
section sign into two wrong letters for good. A type check, a hook or a parser then fails
somewhere else, with an error that says nothing about encoding. This finds it at the source.

It reports a file that:
  1. starts with a byte-order mark (UTF-8 or UTF-16),
  2. is not valid UTF-8,
  3. holds garbled text: the letter pairs that UTF-8 turns into when it is read as Windows-1252
     and saved again.

It looks at every file Git tracks or would track (ignored files are left out), and skips files
that are not text. A line that shows garbled text on purpose (a bug report quoting it) can end
with the words "encoding-check: ignore" and is skipped.
Exit codes: 0 clean, 2 at least one file has a problem, 3 could not run.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOMS = {b"\xef\xbb\xbf": "a UTF-8 byte-order mark", b"\xff\xfe": "a UTF-16 byte-order mark",
        b"\xfe\xff": "a UTF-16 byte-order mark"}
SKIP_DIRS = {".git", ".agent-copies", "node_modules", ".venv", "__pycache__", "mail"}
IGNORE = "encoding-check: ignore"
# UTF-8 read as Windows-1252 and saved again: e-acute becomes U+00C3 U+00A9, a section sign becomes U+00C2
# U+00A7, a curly quote or dash becomes U+00E2 U+20AC and one more. Written as escapes so this
# file does not trip its own check.
GARBLED = re.compile("\u00c3[\u0080-\u00bf]|\u00c2[\u00a0-\u00bf]|\u00e2\u20ac")


def files(root: Path) -> list[Path]:
    """Files Git tracks or would track; every file under root if this is not a Git repository."""
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=root, capture_output=True)
    except OSError:
        out = None
    if out is not None and out.returncode == 0:
        names = [n for n in out.stdout.decode("utf-8", errors="surrogateescape").split("\0") if n]
        return sorted(root / n for n in names if (root / n).is_file())
    return sorted(p for p in root.rglob("*")
                  if p.is_file() and not SKIP_DIRS.intersection(p.relative_to(root).parts))


def problems(data: bytes) -> list[str]:
    """What is wrong with this file's bytes; empty means nothing (or it is not a text file)."""
    for bom, name in BOMS.items():
        if data.startswith(bom):
            return [f"starts with {name}"]
    if b"\0" in data:
        return []  # not a text file
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as err:
        return [f"is not valid UTF-8 (byte {err.start})"]
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        if GARBLED.search(line) and IGNORE not in line:
            found.append(f"line {number} holds garbled text: {line.strip()[:60]!r}")
            if len(found) == 3:
                found.append("... and maybe more")
                break
    return found


def main(argv: list[str], root: Path = ROOT) -> int:
    try:
        todo = files(root)
    except OSError as err:
        print(f"check_encoding: could not run: {err}", file=sys.stderr)
        return 3
    bad = 0
    for path in todo:
        try:
            found = problems(path.read_bytes())
        except OSError as err:
            print(f"check_encoding: could not read {path}: {err}", file=sys.stderr)
            return 3
        if found:
            bad += 1
            for line in found:
                print(f"{path.relative_to(root).as_posix()}: {line}")
    print(f"check_encoding: {len(todo) - bad} clean, {bad} with a problem (of {len(todo)} files)")
    if bad:
        print("Save each file again as UTF-8 with no byte-order mark, and fix garbled text by "
              "hand. Never write files with Windows PowerShell's `>`.")
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))