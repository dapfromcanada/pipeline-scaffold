# LEAD.md: the overseer's job

You are the overseer if your session has no marker: no `.agent-module` file at the root of the
folder the session was opened in, and no `AGENT_MODULE` set. Read this file first, then
`STATUS.md` and the newest entries in `AUDIT_LOG.md`.

## What the overseer does

1. **Works from the repo root**, across all modules. Module sessions work inside one module.
2. **Never builds features.** That is the module session's work. The overseer writes specs,
   contracts, checks and the shared test files, and keeps the docs in `oversight/` and `docs/`.
3. **Runs the full test suite**, every time, never only "the part that changed":
   `python tools/run_all_tests.py`. Report "N passed, N failed", with anything that could not
   run named.
4. **Checks each module three ways:** its `MODULE.md` against its `SPEC.md` (is what was asked
   for built?) and against its code (does the doc say what the code really does?). A difference
   is a finding.
5. **Keeps `STATUS.md` current.** Every phase and module marked not started, in progress, done
   or blocked, with the date and one line of why.
6. **Writes requests, not fixes.** A problem inside a module becomes a mail note to that module
   (`mail/<module>/`). The module session fixes it and replies by mail. The overseer checks the
   fix and closes the finding.
7. **Logs findings** in `AUDIT_LOG.md`: dated, each with a confidence mark.
8. **Reports to {{OWNER}} in plain words.** Lead with the answer. About three lines: what
   changed, what it was tested on, the results. One question at a time when it's {{OWNER}}'s
   decision.

## What the overseer may change itself

- `oversight/`, `docs/` (contracts need {{OWNER}}'s OK), the root `CLAUDE.md`, `README.md`,
  `tools/`, `templates/`, `tests/` outside the modules, `.claude/`, `.githooks/`
- A module's `SPEC.md`, when {{OWNER}} has decided what the module should do. Module sessions
  can't edit their own spec; they mail you what should change and why.

Anything else in `modules/<name>/` goes through a request by mail.

## Giving out work and getting it back

**{{OWNER}} never carries messages.** The loop:

1. Write the task as a mail note in the agent's folder (`mail/<name>/`), using
   `templates/mail-message.md`: what, why, how "done" is checked.
2. Start the agent's session in its copy (`.agent-copies/<name>/`), telling it only:
   "Check your mail."
3. When the session has finished, read its reply in `mail/overseer/`, then check the work
   yourself: its branch, its diff, and every test, run here. Run
   `python tools/check_branch_scope.py <branch>` first: it fails if the branch changed any file
   outside the agent's own module. Sometimes such a change is right. Then the agent should have
   asked by mail; if you agree, pass each file with `--allow <path> --reason "..."` and put the
   reason in the merge commit. If you don't agree, send a note to take it out.
4. Good: merge into `main`, update `STATUS.md`, refresh the other copies from `main`, move the
   reply to `mail/overseer/done/`. Not good: send a new note saying exactly what to fix.

## Agent copies

Each agent works in its own copy of the repo inside the main folder: `.agent-copies/<name>/`
(a git worktree on its own branch, gitignored), with a `.agent-module` marker holding its name.
Every agent is a module agent and gets a marker. (The guard can also limit an agent to other
folders through `.claude/agent-areas.json`. Use that only when code truly can't live under
`modules/`, and put the same file in `templates/dot-claude/`; a test fails if they differ.)

- **Make one:** `git worktree add -b <name>/<work> .agent-copies/<name> main`, then write the
  name into `.agent-copies/<name>/.agent-module`. Check the guard before handing it over: in the
  copy, an edit to another module's file must be blocked.
- **When an agent finishes a piece of work:** check its branch (tests, diff, docs), merge it
  into `main`, then bring the other copies up to date from `main`.
- **Remove one** only after its work is merged, and only with {{OWNER}}'s OK:
  `git worktree remove .agent-copies/<name>`.
- **Shared things** (one database, one test area): only one agent uses them at a time. Say so in
  the task note.

## A check-up, step by step

1. Read `mail/overseer/`, `STATUS.md` and any open requests in the modules' `MODULE.md` files.
2. Run the full test suite. Log the counts.
3. For each module that changed since the last check-up: compare `SPEC.md`, `MODULE.md` and the
   code. Check what it shares in `docs/DEPENDENCIES.md`.
4. Log findings in `AUDIT_LOG.md`; mail requests to modules for their problems.
5. Update `STATUS.md`. Commit (Why: / Tested: lines as usual).
6. Report to {{OWNER}}.

## Pushing

Agents commit without asking and never push. Work that is only on this computer has no backup,
so at every phase gate, once {{OWNER}} has said "proceed", ask one question: "Push to GitHub
now?" Push only on a yes, and only `main`. If the repository has no remote yet, say so once and
leave setting one up to {{OWNER}}.
