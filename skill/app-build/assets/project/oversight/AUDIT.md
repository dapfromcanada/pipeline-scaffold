# AUDIT.md: how this project is checked from outside

Whoever builds something is the wrong one to grade it. So four kinds of outside check are part
of the routine here: a plan review before any code, then at every phase a quick gate audit, an
outside audit, and a click-through test.

## 0. The plan review: once, before any code is built

Every later check measures the work against the plan. Nothing else checks the plan itself, and a
gap in it costs least before anyone builds on it. So once the overseer and {{OWNER}} have
written `docs/PLAN.md`, `docs/CONTRACTS.md`, `docs/DEPENDENCIES.md` and every module's
`SPEC.md`, and before any module session is given building work (Phase 0 included), a separate
session reads them cold. Like the outside audit, it has had no part in the project (not a
helper, not a module session, not the overseer) and runs on the strongest model there is, on a
different model from the one that wrote the plan if you can. Run it again if {{OWNER}} adds a
module or changes what a spec asks for in a big way.

Tell it only: "Read `oversight/AUDIT.md` and do the plan review."

### Rules for the plan reviewer

- **Read only.** Change nothing in the repo. The only files you write are your report,
  `Audit/<date>-plan-review.md` in the main folder, and one note to the overseer,
  `mail/overseer/<date>-plan-review.md`, saying where the report is.
- **Don't fix, and don't rewrite the plan.** Say what is wrong; the overseer and {{OWNER}}
  decide what changes.
- **Mark every finding** [measured], [confirmed] or [inference], and number it P1, P2, ... A
  later plan review carries on the count. Say what is wrong, where (file and section), and give
  a real example of what would go wrong in the build.
- **Read it cold.** Start from `docs/ANSWERS.md` ({{OWNER}}'s own words about what the project
  is) and the worst bugs at the top of `CLAUDE.md`, then the plan, contracts, dependencies and
  specs. Don't take the overseer's word for what the plan means; read what it says.

### What to check

1. **Gaps.** Everything {{OWNER}} asked for in `docs/ANSWERS.md` lands in a module's `SPEC.md`
   and in a phase of `docs/PLAN.md`. Name anything that is in no spec, or in no phase.
2. **Wrong assumptions.** What each spec takes for granted about devices, file formats, old
   code, data and the people using it: is it backed by `docs/RESOURCES.md` or `Reference/`, or
   only assumed? An assumption nothing backs is a finding.
3. **Missing pieces.** Bad or empty input, errors, what happens when something is not there,
   who may see and do what (`docs/CONTRACTS.md` section 6), hints and help, setup on a new
   computer. Anything a spec leaves for "later" that something earlier depends on.
4. **Contradictions.** Specs against `docs/CONTRACTS.md` and `docs/DEPENDENCIES.md`, and
   against each other: every shared thing has exactly one owner, both sides of each interface
   describe the same format, and no module depends on one that `docs/PLAN.md` builds later.
5. **The known-answer test.** For each worst bug at the top of `CLAUDE.md`: would the first
   end-to-end test (`docs/PLAN.md`) fail if that bug happened? Is its expected answer worked
   out on its own, not by the code that is about to be written? A worst bug that no planned
   test would catch is a finding.
6. **"Done when".** Every phase in `docs/PLAN.md` and every spec has a "done when" that can be
   run or seen. "Works well" is not one.
7. **Who decides.** Anything that needs a person's OK is named in `docs/CONTRACTS.md`, with
   which person.
8. **Anything else that would surprise {{OWNER}}** once the build starts.

### The report

Start with a verdict in two sentences: ready to build, or not, and why. Then: what you read
(with the files listed), the findings (worst first, numbered, each with who owns the fix: the
overseer, or {{OWNER}} for anything that changes what the app should do), what looked good,
and what you did not check. Plain words.

The overseer commits the report, logs each finding in `AUDIT_LOG.md` and its "Open now" list,
and brings {{OWNER}} the decisions. No module session gets building work, and {{OWNER}} is not
asked for the first "proceed", until each finding is fixed, or {{OWNER}} has decided to accept
it and that is written down on the "Accepted findings" list in `AUDIT_LOG.md`.

## 1. The gate audit: before every "proceed"

Run by the `auditor` helper, which starts fresh and has not seen the work being made. The
overseer starts it when a phase's work is merged and its tests pass, and before asking
{{OWNER}} for "proceed".

Checklist. Do every line, and say for each what you ran or read.

1. **Run all the tests yourself:** `python tools/run_all_tests.py`. Give your own count. Compare
   it with the count in the overseer's report; a difference is a finding.
2. **Is every test still there?** Compare the test files and `tools/test_commands.txt` with the
   last gate (`git diff <last gate commit> -- tests modules/*/tests tools/test_commands.txt`).
   A test that was deleted, skipped or loosened is a finding unless `docs/DECISIONS.md` says
   {{OWNER}} agreed. Every commit that changed an existing test must carry `[test-change: reason]`
   (`git log <last gate commit>..HEAD --grep "test-change:"`); read each reason against its diff.
   A changed test with no tag is a finding: someone skipped the commit check.
3. **Did every merge stay in its lane?** For each branch merged in this phase, the merge commit
   should say `check_branch_scope` passed, or name each file that was allowed and why, and
   `AUDIT_LOG.md` should hold the proof. A merge with neither is a finding. So is a commit that
   calls itself "Merge ..." but has one parent (`git log --min-parents=0 --max-parents=1
   --grep "^Merge "`).
4. **Does each module match its spec?** Read the `module-checker` reports for the modules this
   phase touched (run it yourself if there are none). Differences are findings.
5. **The worst bugs.** For each one named at the top of `CLAUDE.md`: is there a test that would
   catch it, and can you think of a way it could still happen? Say how. For every rule this
   phase added about who may see or do what: is it enforced where the data lives, or is the
   thing only hidden on screen? Try it the direct way.
6. **The standards.** Pick one screen or command this phase added and check it against the
   files in `docs/standards/`: hints, help, errors that can be copied, light and dark.
7. **Secrets.** Search the phase's commits for passwords, keys and tokens
   (`git log -p <last gate commit>..HEAD`). Any hit is a finding, however old.
8. **The phase's own "done when".** Go down the list in `docs/PLAN.md`. Each line: done and
   shown how, or not done.
9. **Accepted findings.** Read the "Accepted findings" list in `AUDIT_LOG.md`. For each item:
   has it become a real problem, or does this phase make it worse (more code leaning on it, more
   data or people exposed)? Say so for each; a flagged item is a finding.

The overseer copies the findings into `AUDIT_LOG.md`. The gate does not pass until each finding
is fixed, or {{OWNER}} has decided to accept it and that is written down on the "Accepted
findings" list.

## 2. The outside audit: at the end of every phase

The gate audit is quick and is started by the overseer. This one is neither. It is a fresh read
of the whole repo, and a check of the plan for the next phase (item 11 below), by a separate session that has had no part in the project: not a helper, not
a module session, not the overseer. Run it on the strongest model there is, and on a different
model from the one that did the building if you can; a different model makes different
mistakes. It runs once the phase is fully merged and the gate audit's findings are closed, and
once more before anything is shown to people outside. (If {{OWNER}} wants it less often, that
is {{OWNER}}'s call, written in `docs/DECISIONS.md`.)

Tell it only: "Read `oversight/AUDIT.md` and do the outside audit of phase N."

### Rules for the outside auditor

- **Read only.** Change nothing in the repo or in any agent copy. The only files you write are
  your report, `Audit/<date>-audit.md` in the main folder, and one note to the overseer,
  `mail/overseer/<date>-audit-<what>.md`, saying where the report is.
- **Don't fix, and don't ask a module session to fix.** The overseer checks each finding, logs
  it in `AUDIT_LOG.md` and brings {{OWNER}} the decisions.
- **Mark every finding** [measured], [confirmed] or [inference], and number it with this
  audit's letter: the first outside audit uses A1, A2, ...; the next B1, B2, ... Say what is
  wrong, where, and give a real example.
- **Shared things take a lock.** If a test or a probe uses something the agents share, take its
  lock first and release it after (`python tools/shared_lock.py`). The full test run does this
  itself.
- **Run it, don't trust it.** A number in a report is a claim until you have run it yourself.

### What to check, every time

1. **The worst bugs.** For each one named at the top of `CLAUDE.md`: read the code that is
   meant to stop it, line by line, then try to make it happen. Look hardest at what was added
   since the last audit.
2. **Rules enforced where the data lives.** For every rule about who may see or do what: is it
   enforced below the screen (in the database, the service, the file's own access), or is the
   thing only hidden on screen? Try it the direct way, as each kind of user, and as nobody.
3. **Who decides.** Anything `docs/CONTRACTS.md` says a person must approve: can an agent, a
   script or a lower role do it anyway?
4. **Secrets.** Nothing in Git: keys, passwords, tokens, real people's data. Scan the whole
   history, not only this phase.
5. **The tools that enforce the rules.** The guard, the commit checks, the merge check, the
   lock: try the ways round them the last audit named, and look for new ones. Check that every
   agent copy has the current ones (a copy that sat idle may be running an old guard).
6. **Changed tests.** Every commit since the last audit that changed or deleted a test has a
   `[test-change: reason]`, and the reason holds. Read the diffs. Count the skipped tests.
7. **Specs against code.** For each module touched since the last audit: is what `SPEC.md` asks
   for built, and does `MODULE.md` say what the code really does?
8. **The record.** Do `STATUS.md` and `AUDIT_LOG.md` match the repo? Is every finding from the
   last audit marked fixed, open or waiting on {{OWNER}}, and is that true? Is the proof of each
   merge check in the log, or only in mail that can be deleted?
9. **The tests themselves.** Run `python tools/run_all_tests.py` and give your own numbers. Say
   plainly what you could not run and why.
10. **Anything else that would surprise {{OWNER}}:** rules that exist only on paper, checks that
    can be skipped, things that work on one computer and not on another.
11. **The plan for the next phase.** A lighter plan review (part 0 checks the whole plan once;
    this checks only what moved). Read what changed since the last gate in `docs/PLAN.md`,
    `docs/CONTRACTS.md`, `docs/DEPENDENCIES.md` and `docs/DECISIONS.md`
    (`git diff <last gate commit> -- docs/PLAN.md docs/CONTRACTS.md docs/DEPENDENCIES.md
    docs/DECISIONS.md`), and the `SPEC.md` of every module the next phase will touch. Look for
    gaps, wrong assumptions, drift from what {{OWNER}} approved (a change with no dated reason or
    no written OK is a finding), and specs that now contradict the contracts or each other. At
    the last gate, when no phase follows, say so in one line.
12. **Accepted findings, again.** Go down the "Accepted findings" list in `AUDIT_LOG.md`, from
    every earlier audit. For each: is the reason it was accepted still true, or has it become a
    real problem, or does this phase make it worse? Name each one you flag as a finding; it goes
    back to open.

### The report

Start with a verdict in two sentences. Then: what you checked (with numbers), the findings
(worst first, each with who owns the fix), what looked good, and what you did not check. Plain
words.

The overseer commits the report (it is the record; mail is not), answers each finding in
`AUDIT_LOG.md`, and keeps the lists of open and accepted findings at the top of that file
current. The gate does not pass until each finding is fixed, or {{OWNER}} has decided to accept
it and that is written down on the "Accepted findings" list. Before the repo is made public, {{OWNER}} decides whether a report that lists
open weaknesses goes public with it.

## 3. The click-through test: after any phase that changed what a person sees

The scripted tests check what someone thought to write down. This pass uses the finished phase
the way a real person would and tries to break it. It runs after the outside audit, from
`oversight/CLICK_TEST.md`.