# {{PROJECT}}

{{WHAT}}

**Status ({{DATE}}):** folder structure and rules only. No code yet.

## Start here

| If you are | Read |
| --- | --- |
| {{OWNER}} | This file, then `docs/PLAN.md` and `oversight/STATUS.md` |
| Claude, first session on a computer | `START.md` |
| Claude, any session | `CLAUDE.md`, then the module's `modules/<name>/CLAUDE.md` |

## How work happens

- **Module sessions:** each module has its own Claude Code session, working in its own copy of
  the repo in `.agent-copies/<name>/`. A `.agent-module` file there names the module, and a
  guard lets that session edit only `modules/<name>/`.
- **Overseer:** a session opened in this folder, with no marker. It follows `oversight/LEAD.md`:
  hands out work, runs all the tests, checks the modules, merges finished work, keeps
  `oversight/STATUS.md` current and reports to {{OWNER}}. It doesn't build features.
- **Notes between sessions** go through the shared mailbox, `mail/<who>/`. {{OWNER}} never carries
  messages.
- **Every commit:** a "Why:" and "Tested:" line, and the module's `MODULE.md` updated. A hook
  checks both.

## One-time setup on a new computer

1. Install Git and Python 3 (the `python` command must work).

Then open this folder in Claude Code and say **read START.md**. It does steps 2 and 3 for you.

2. Run `python tools/setup.py` in this folder (`--dry-run` shows what it would do first). It
   copies the module guard into `.claude/`, makes the mailbox folders, starts the Git repository if there is none, turns on the commit
   checks and checks Python. It never deletes or overwrites anything, and is safe to run again.
3. Run `python tools/run_all_tests.py`. It should say every command passed.

## Adding a module later

`python tools/new_module.py <name>`, then list it in `docs/DEPENDENCIES.md` and
`oversight/STATUS.md`.
