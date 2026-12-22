# LEAD.md: the overseer's job

You are the overseer if your session was opened in the main folder and has no marker: no
`.agent-module` file at its root, and no `AGENT_MODULE` set. (In an agent copy, a session with
no marker is not the overseer: the guard blocks every edit there.) Read this file first, then
`HANDOVER.md` (what the last overseer session left for you), `STATUS.md` and the newest entries
in `AUDIT_LOG.md`.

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
7. **Logs findings** in `AUDIT_LOG.md`: dated, each with a confidence mark, and keeps its "Open
   now" list true. The log is the record: the proof of every check goes there, never only in a
   mail note. Handled mail goes to `mail/overseer/done/` the same day.
8. **Reports to {{OWNER}} in plain words.** Lead with the answer. About three lines: what
   changed, what it was tested on, the results. One question at a time when it's {{OWNER}}'s
   decision.

## Keep your own sessions short

You read more than anyone, so yours is the session most likely to fill up and start losing
detail. Two habits prevent that.

- **Let helpers do the reading.** Don't read every module's files yourself. Start a
  `module-checker` for each module (several at once is fine) and read their short reports.
  Use `researcher` to look something up and `auditor` for the gate check. They are defined in
  `.claude/agents/`. A helper starts fresh, does one job, reports and is gone; it has the same
  limits you have, or tighter.
- **Hand over, then start fresh.** At every phase gate, and before you stop for any reason,
  rewrite `oversight/HANDOVER.md`: where we are, what is in flight and who has it, the next
  three things to do, what is waiting on {{OWNER}}, and anything the next session must not
  forget. One page. Then tell {{OWNER}} it is a good moment to start a new overseer session.
  The new session reads `HANDOVER.md` first and loses nothing.

Helpers are for short jobs. The warm module sessions stay the builders: they know their module.

## Before any building: the plan review

Every later check measures the work against the plan, so the plan itself is checked first,
once, before any code (Phase 0 included):

1. With {{OWNER}}, write every module's `SPEC.md` (one at a time), and bring `docs/PLAN.md`,
   `docs/CONTRACTS.md` and `docs/DEPENDENCIES.md` up to date with them. Commit.
2. **The plan review** (`oversight/AUDIT.md`, part 0). A separate session that has had no part
   in the project, on the strongest model there is (a different one from yours if you can).
   Start it yourself if you are able to start sessions; if not, ask {{OWNER}} to open one in
   the main folder and say only: "Read `oversight/AUDIT.md` and do the plan review." A helper
   won't do here: it is started by you and shares your view of the plan.
3. When its note arrives, commit its report from `Audit/`, check each finding yourself and log
   it in `AUDIT_LOG.md` and its "Open now" list. Fix what is yours (specs only with
   {{OWNER}}'s OK); bring {{OWNER}} each decision, one at a time.
4. Report to {{OWNER}}: the verdict, each finding and what happened to it. Mark the plan review
   done in `STATUS.md`. Wait for "proceed" before giving any module building work.

No building starts until each plan review finding is fixed, or {{OWNER}} has decided to accept
it and that is written down. If {{OWNER}} later adds a module or changes what a spec asks for
in a big way, run the plan review again before that work is built.

## The phase gate

When a phase's work is merged and `python tools/run_all_tests.py` passes:

1. Start the `auditor` helper. It follows the gate checklist in `oversight/AUDIT.md`, with
   fresh eyes: it has not seen the work being made, and you have.
2. Copy its findings into `AUDIT_LOG.md`. Send each one to its owner by mail. The gate does not
   pass until each finding is fixed, or {{OWNER}} has decided to accept it and that is written
   down on the "Accepted findings" list in `AUDIT_LOG.md` (what, why, date, who accepted it).
   The same holds for the findings of steps 3 to 5.
3. **Re-read the accepted findings yourself.** Go down the "Accepted findings" list: has any
   item become a real problem, or does this phase make it worse? Move each one that has back to
   "Open now", with a dated line saying why; it must be fixed or accepted again by {{OWNER}} in
   writing. Fill in "Last re-checked" for the rest.
4. **The outside audit** (`oversight/AUDIT.md`, part 2), every phase. A separate session that
   has had no part in the project, on the strongest model there is (a different one from the
   builders' if you can). Besides the whole repo, it re-checks the plan for the next phase (what
   changed in `docs/PLAN.md`, `CONTRACTS.md`, `DEPENDENCIES.md` and `DECISIONS.md` since the last
   gate, and the specs of the modules the next phase touches) and the accepted findings.
   Before you start it, make sure the `SPEC.md` of each module the next phase touches is written
   and committed. Start it yourself if you are able to start sessions; if not, ask
   {{OWNER}} to open one in the main folder and say only: "Read `oversight/AUDIT.md` and do the
   outside audit of phase N." A helper won't do here: it is started by you and shares your
   view. When its note arrives, commit its report from `Audit/`, check each finding yourself,
   and log it.
5. **The click-through test** (`oversight/CLICK_TEST.md`), if the phase added or changed
   anything a person sees or uses. First add the phase's row of tasks to that file. Then start
   a fresh session or helper that can drive the app, telling it only: "Read
   `oversight/CLICK_TEST.md` and do the pass for phase N." Each real bug becomes a failing test
   first, then a request to the owning module.
6. Report to {{OWNER}}: the tests as "N passed, N failed", each check's verdict, anything still
   open, and any accepted finding that went back to open. Wait for "proceed".
7. After "proceed": rewrite `HANDOVER.md`, then ask once, "Push to GitHub now?"

You miss things too; that is not a failing, it is why these checks exist. Keep the proof where
it lasts: what each check found and what happened to it goes in `AUDIT_LOG.md`, never only in
mail.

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
2. Run `python tools/check_copies.py`. A copy that sat idle while `main` moved on still has
   the old guard and the old commit checks; bring it up to date first.
3. Start the agent's session in its copy (`.agent-copies/<name>/`), telling it only:
   "Check your mail."
4. When the session has finished, read its reply in `mail/overseer/`, then check the work
   yourself: its branch, its diff, and every test, run here. Read every commit marked
   `[test-change: ...]` (`git log main..<branch> --grep "test-change:"`): is the reason true,
   and did {{OWNER}} agree where the expected answer changed? Run
   `python tools/check_branch_scope.py <branch>` first: it fails if the branch changed any file
   outside the agent's own module. Sometimes such a change is right. Then the agent should have
   asked by mail; if you agree, pass each file with `--allow <path> --reason "..."` and put the
   reason in the merge commit. If you don't agree, send a note to take it out.
5. Good: merge into `main`. Then, in one commit right after the merge: add a line to
   `AUDIT_LOG.md` with the proof (the branch, your own test counts, what `check_branch_scope`
   said and any file you allowed), update `STATUS.md` and the "Open now" list. Refresh every
   copy from `main` (in each copy, `git merge main`), run `python tools/check_copies.py`, and
   move the reply to `mail/overseer/done/`. Not good: send a new note saying exactly what to
   fix.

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
- **Shared things** (one database, one test area): only one session uses them at a time, you
  included. Each gets a lock (`python tools/shared_lock.py`), and a `lock: <what>` line in
  `tools/test_commands.txt` so the full test run takes it by itself. Say so in the task note. A
  lock left by a session that is gone is yours to check and remove (`shared_lock.py show`).

## A check-up, step by step

1. Read `mail/overseer/`, `STATUS.md` and any open requests in the modules' `MODULE.md` files.
   If no building has started yet: is the plan review done and every finding from it closed?
   If not, that comes first.
2. Run the full test suite. Log the counts.
3. For each module that changed since the last check-up: compare `SPEC.md`, `MODULE.md` and the
   code. Check what it shares in `docs/DEPENDENCIES.md`.
4. Log findings in `AUDIT_LOG.md`; mail requests to modules for their problems. Go down the
   "Open now" list: is each line still open, and is anything fixed still listed?
   Run `python tools/check_copies.py`.
5. Update `STATUS.md`. Commit (Why: / Tested: lines as usual).
6. Report to {{OWNER}}.

## Pushing

Agents commit without asking and never push. Work that is only on this computer has no backup,
so at every phase gate, once {{OWNER}} has said "proceed", ask one question: "Push to GitHub
now?" Push only on a yes, and only `main`. If the repository has no remote yet, say so once and
leave setting one up to {{OWNER}}.
