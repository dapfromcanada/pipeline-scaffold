"""Get the skill's files ready to publish as the template artifact: ONE self-unpacking file.

    python make_artifact_files.py --skill <skill folder> --out <empty folder>

Writes two files into --out:
    template.py.txt   every file of the skill folder except SKILL.md, packed inside one Python
                      script that unpacks itself and checks each file's SHA-256
    index.html        the artifact's front page (copied from this folder)

Why one file: an artifact can't hold .py, .sh, .ps1 or files with no ending, one call reads at
most 32 files, and downloads come back with random names. One text file avoids all three.
Publish both files to the artifact, replacing what is there.
It only writes into --out, and stops if --out already has files in it.
"""

from __future__ import annotations

import argparse
import base64
import datetime
import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

UNPACKER = '''"""The multi-module project template, packed into one file that unpacks itself.

    python template.py.txt --to <folder>      unpack every file under <folder> and check it
    python template.py.txt --list             only list what is inside

Made by make_artifact_files.py on {made}. {count} files.
It never overwrites a file that differs from what it holds, and it fails unless every file ends
up in place with the right SHA-256.
Exit codes: 0 every file in place and checked, 2 a problem, 3 could not run.
"""

import argparse
import base64
import hashlib
import sys
from pathlib import Path

# path -> (sha256 of the file, the file's bytes in base64)
FILES = {files}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--to")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list or not args.to:
        for path in FILES:
            print(path)
        print(f"{{len(FILES)}} files" + ("" if args.list else "; give --to <folder> to unpack"))
        return 0 if args.list else 3
    to = Path(args.to)
    problems = 0
    for path, (want, packed) in FILES.items():
        data = base64.b64decode(packed)
        target = to / path
        try:
            if hashlib.sha256(data).hexdigest() != want:
                print(f"DAMAGED inside this file: {{path}}")
                problems += 1
            elif target.exists():
                if hashlib.sha256(target.read_bytes()).hexdigest() != want:
                    print(f"DIFFERS (left alone): {{target}}")
                    problems += 1
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                if hashlib.sha256(target.read_bytes()).hexdigest() != want:
                    print(f"WROTE BADLY: {{target}}")
                    problems += 1
        except OSError as err:
            print(f"could not write {{target}}: {{err}}")
            problems += 1
    print(f"unpack: {{len(FILES) - problems}} of {{len(FILES)}} files in place and checked, "
          f"{{problems}} problem(s)")
    return 2 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    skill, out = Path(args.skill), Path(args.out)
    if not (skill / "SKILL.md").is_file():
        print(f"{skill} has no SKILL.md: not a skill folder", file=sys.stderr)
        return 3
    if out.exists() and any(out.iterdir()):
        print(f"{out} already has files in it. Give an empty folder.", file=sys.stderr)
        return 2
    lines = ["{"]
    count = 0
    for src in sorted(p for p in skill.rglob("*") if p.is_file()):
        rel = src.relative_to(skill).as_posix()
        if rel == "SKILL.md" or "__pycache__" in src.parts:
            continue
        data = src.read_bytes()
        lines.append(f"    {rel!r}: ({hashlib.sha256(data).hexdigest()!r},\n"
                     f"        {base64.b64encode(data).decode('ascii')!r}),")
        count += 1
    lines.append("}")
    out.mkdir(parents=True, exist_ok=True)
    text = UNPACKER.format(made=datetime.date.today().isoformat(), count=count, files="\n".join(lines))
    (out / "template.py.txt").write_text(text, encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "index.html", out / "index.html")
    print(f"{count} skill files packed into {out / 'template.py.txt'}; index.html copied beside it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
