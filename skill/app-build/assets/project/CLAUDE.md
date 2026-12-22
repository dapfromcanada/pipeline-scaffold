# CLAUDE.md: rules for the whole repo

This repo holds the whole {{PROJECT}} project: {{WHAT}}
{{OWNER}} decides; Claude researches, builds, tests and reports.

**The worst bugs this project can have:**

{{WORST_BUGS}}

When in doubt, block and say why. A wrong "OK" is worse than an error.

---

## Start of every session: check your mail

**First, read your mail** in the shared mailbox (see "Mail between sessions" below):
`mail/<you>/` in the main folder, where `<you>` is your module name or `overseer`. Your task is
usually there. Do what it asks, reply by mail, and move each handled note to `mail/<you>/done/`.

**Never ask {{OWNER}} to carry a message** to another session. Write it in the mailbox instead.

## Before you change anything

1. Find which **module** the change belongs to (see the layout below).
2. Read that module's `modules/<name>/CLAUDE.md` and do what its "read first" list says
   (its `SPEC.md` first, then its `MODULE.md`).
3. If the change touches more than one module, read each one's `MODULE.md` first.
4. If you can't tell which module owns something, ask. Don't guess.
5. Check `docs/RESOURCES.md` before guessing how a device, a file format or old code behaves.
   Test data is an input: work on copies, never the originals.
6. Use the tools in `docs/STACK.md` and follow the standards in `docs/standards/`. If one of
   them seems wrong for the job, say so; don't quietly use something else.

## Repo layout

| Path | What lives there |
| --- | --- |
| `START.md` | The first session on a new computer: setup, tests, then the overseer's job |
| `modules/<name>/` | **Everything one module owns, in one folder** (see below) |
| `docs/` | `PLAN.md` (build order), `STACK.md` (the tools and versions), `CONTRACTS.md` (shared rules), `DEPENDENCIES.md` (who owns what), `DECISIONS.md`, `ANSWERS.md` ({{OWNER}}'s answers from the setup interview) |
| `docs/RESOURCES.md` | What there is to work from: manuals, documents, existing code, test data, and where each one is |
| `Reference/` | Manuals converted for reading (`.rag.md` with a `.toc.md` index). Read-only |
| `docs/standards/` | The coding standards for this kind of app. Read the ones that apply before writing code |
| `oversight/` | The overseer's files: `LEAD.md` (its job), `HANDOVER.md` (what one overseer session leaves for the next), `STATUS.md` (where everything stands), `AUDIT.md` (the plan review, once before any code; the gate audit and the outside audit, both run every phase), `CLICK_TEST.md` (using the finished phase like a real person), `AUDIT_LOG.md` (findings) |
| `.claude/agents/` | Helper agents for short jobs: `module-checker`, `auditor`, `researcher`, `test-writer` |
| `mail/` | The shared mailbox: one folder per session (gitignored). See "Mail between sessions" |
| `tools/` | Commit checks (message, `MODULE.md`, changed tests), `shared_lock.py` (one session at a time on shared things), `check_encoding.py`, `check_copies.py` (is every agent copy running the current rules?), `check_branch_scope.py` (run before every merge), `guard_live_check.py` (proves the guard is on in this session), `new_module.py`, `setup.py`, `run_all_tests.py`, session launchers |
| `templates/` | Templates for a new module and for mail notes, and `dot-claude/`: the master copy of `.claude/` (`tools/setup.py` copies it; a test fails if the two differ) |
| `tests/` | Tests that belong to no single module (the tool tests, the end-to-end test) |

**Inside every module folder:**

```
modules/<name>/
  SPEC.md      what to build and how it's tested (changes only when {{OWNER}} decides)
  MODULE.md    what is actually built now: what it does, owns, offers; open requests
  CLAUDE.md    read-first list and module rules
  ...          its code and its tests, laid out the way its SPEC.md says
```

**SPEC.md and MODULE.md are different on purpose:**

- **`SPEC.md` = what to build and how it's tested.** It's the plan. It changes only when
  {{OWNER}} decides, with a dated line saying why. A module session can't edit its own spec (the
  guard blocks it); it mails the overseer instead.
- **`MODULE.md` = what is actually built now.** It describes the code as it is, updated on every
  commit. Never copy the spec into it; write only what the code really does.

Where they differ, that's either work still to do or a bug. The overseer checks both against
the code and logs any difference.

## How we work: module sessions and the overseer

- **Warm module sessions do most of the work.** Each module gets its own Claude Code session.
  It keeps working on that module and gets to know it well.
- **Which module a session is for** comes from a **marker**: a file called `.agent-module` at
  the root of the folder the session was opened in, holding one word, the module name (e.g.
  `jobs`). It's gitignored, so each folder keeps its own. Each agent works in its own copy of
  the repo (a git worktree) **inside the main folder**, in `.agent-copies/<name>/` (gitignored),
  with its marker. The overseer merges each copy's finished work back into `main`. Without a
  marker, the `AGENT_MODULE` variable set by `tools/session.sh <module>` (Windows:
  `.\tools\session.ps1 <module>`) counts instead. Neither one: in the main folder the session is
  the overseer; in an agent copy every edit is blocked (a copy that lost its marker must not get
  the overseer's freedom).
- **A module session can only edit its own files.** A hook (`.claude/hooks/module_guard.py`)
  blocks edits elsewhere, and before every merge the overseer runs
  `tools/check_branch_scope.py`, which catches changes made any other way. Need another module
  or a shared file changed? Send a request by mail; the owner or the overseer makes the change,
  or the overseer allows yours with a written reason. A marker the
  guard can't read, a name it doesn't know, or a marker and `AGENT_MODULE` that disagree block
  every edit.
- **Everything that gets an agent is a module**, including a piece that ties the others
  together, such as a main window (`modules/shell/`). That way it has a spec, a `MODULE.md`, the
  guard and the commit check like every other module.
- **The overseer.** A session with no marker is the overseer. **Read `oversight/LEAD.md`
  first.** It works from the repo root, never builds features, runs the full test suite, checks
  each module against its docs, keeps `oversight/STATUS.md` current, and writes requests for
  module problems instead of fixing them. It handles work across modules.
- **Helpers for short jobs.** A session can start a helper agent (`.claude/agents/`) to check
  a module, look something up, write tests for one rule, or audit a phase. A helper starts
  fresh, does that one job and reports back. It has the same limits as the session that
  started it. Building a module stays with that module's own session.
- **Sessions forget; files don't.** Anything that matters goes into `MODULE.md`, the docs or a
  commit message before the session ends. Mail is for passing notes, not for keeping them.

## Known-answer test first

The whole project runs end to end on a small, fixed set of test data from day one, before real
features. At first each module is a stub that just passes data on. Each module then grows inside
a test that already passes. The expected results live in `tests/known_answer/`; changing them
needs a note saying why.

## Commit messages

The commit is the detailed memory of each change. The commit check blocks a message without
"Why:" and "Tested:" lines. Only a real merge is let through without them. A revert is a change
like any other: `git revert --no-commit <hash>`, then commit with a full message.

```
Short subject line

Why: what was wrong or needed, with a real example
What changed: the main changes
Tested: what was run and the result ("42 passed, 0 failed")
Still open: anything left to do (optional)
```

## The rules everyone follows

- **`docs/CONTRACTS.md` wins.** If a module's code or doc disagrees with it, stop and ask.
- **One owner per shared thing.** Every table, file format or interface that modules share has
  exactly one owning module, listed in `docs/DEPENDENCIES.md`. Only the owner changes it. Need a
  change to someone else's? Send its module a request by mail.
- **Docs move with code.** Every commit that changes a module's code also updates its
  `MODULE.md`. The commit check blocks it otherwise. A module's tests, `SPEC.md` and `CLAUDE.md`
  aren't its code, and files outside `modules/` never count, so those commits need nothing. If a
  code change really needs no doc change, put `[no-doc: reason]` in the commit message.
- **Shared things take a lock.** A database, test area or device that exists only once on this
  computer is used by one session at a time. Take its lock right before and release it right
  after: `python tools/shared_lock.py take <what> "<who and why>"`. The full test run does this
  itself for every `lock:` line in `tools/test_commands.txt`. Release only your own lock; if
  one is held by a session that is gone, tell the overseer.
- **Never edit generated files.** Regenerate them.
- **Text files are UTF-8 with no byte-order mark.** `python tools/check_encoding.py` checks the
  whole repo and is part of the full test run. On Windows, never write a file with PowerShell's
  `>`: it can write UTF-16 and add a byte-order mark.
- **Who may see and do what is enforced where the data lives**, never only by hiding it on
  screen (`docs/CONTRACTS.md` section 6).
- **For anything a person sees:** every error message can be copied and says what happened,
  when and where; every button, field and menu item has a hint; the app has Help, and help is
  part of "done" (`docs/CONTRACTS.md` §4).
- **Never delete or overwrite {{OWNER}}'s files without {{OWNER}}'s OK.**
- **Commit without asking; never push without asking.** A commit stays on this computer and can
  be undone, and it is the memory of each change, so commit your work as soon as the tests and
  the commit check pass. Don't stop to ask {{OWNER}} first. Pushing (to GitHub or anywhere else)
  leaves this computer: it needs {{OWNER}}'s OK every time.
- **Confidence marks** in findings and reports: **[measured]** you ran it and the number is in
  the text; **[confirmed]** the code or owner's doc says so and you checked it; **[inference]**
  your reasoning, not verified. Treat it as a question.

## Mail between sessions (requests, tasks, reports)

Sessions pass notes through a **shared mailbox**: the `mail/` folder in the main folder. From an
agent copy (`.agent-copies/<name>/`) that is `../../mail/`. It is gitignored: mail is for
coordinating, not the record.

- **Folders:** `mail/overseer/` and one per module or area (`mail/jobs/`, ...), each with a
  `done/` folder.
- **To send:** write a new file in the receiver's folder, named `<date>-<from>-<what>.md` (e.g.
  `2026-01-15-overseer-first-task.md`), using `templates/mail-message.md`: from, to, what, why,
  how "done" is checked. Never edit a note that's already there; write a new one.
- **To reply:** write a new note in the sender's folder. Move the note you handled to your own
  `done/` folder.
- **A request** to another module is a mail note to that module. The owner answers by mail, does
  the work, and names the commit. Open requests are listed in each `MODULE.md`.
- **Anything worth keeping** (a decision, a finding, what was built) also goes into the right
  file: the commit message, `MODULE.md`, `docs/DECISIONS.md` or `oversight/AUDIT_LOG.md`. Old
  mail can be deleted at any time without losing anything.
- **Waking sessions:** a session can't wake another. The overseer starts agent sessions and
  tells them to check their mail; {{OWNER}} never copies text between them.

## Testing (every change)

**Any change is new software.** A changed line, form, template, setting or rule value means the
whole project is retested: `python tools/run_all_tests.py`. Never skip a test because "that part
wasn't touched."

1. Never say "done" or "it works" without running it. Say what you ran and what happened.
2. Run all tests. Report "N passed, N failed".
3. A new kind of test gets a line in `tools/test_commands.txt`, so the one command runs it.
4. A bug report becomes a failing test first, then the fix.
5. **Never change or delete a test to make it pass** unless {{OWNER}} agrees the expected answer
   was wrong. A commit that changes, renames or deletes an existing test file (expected results
   and `tools/test_commands.txt` included) must say why with `[test-change: reason]` in its
   message; the commit check blocks it otherwise. Adding a new test needs nothing.
6. After three honest tries, stop and explain the problem in plain words.

## Safety

- Never work on live or irreplaceable data. Use copies and the test data.
- Never put passwords, keys or tokens in code or Git.

## How to talk to {{OWNER}}

- Lead with the answer. Short and plain.
- One question at a time when something is {{OWNER}}'s decision.
- Reports are about three lines: what changed, what you tested it on, test results.
