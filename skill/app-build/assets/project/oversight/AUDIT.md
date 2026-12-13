# AUDIT.md: how this project is checked from outside

Whoever builds something is the wrong one to grade it. So three kinds of outside check are part
of the routine here: a quick gate audit, an outside audit, and a click-through test.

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

The overseer copies the findings into `AUDIT_LOG.md`. The gate does not pass until each finding
is fixed, or {{OWNER}} has decided to accept it and that is written down.

## 2. The outside audit: at the end of every phase

The gate audit is quick and is started by the overseer. This one is neither. It is a fresh read
of the whole repo by a separate session that has had no part in the project: not a helper, not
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

### The report

Start with a verdict in two sentences. Then: what you checked (with numbers), the findings
(worst first, each with who owns the fix), what looked good, and what you did not check. Plain
words.

The overseer commits the report (it is the record; mail is not), answers each finding in
`AUDIT_LOG.md`, and keeps the list of open findings at the top of that file current. The gate
does not pass until each finding is fixed, or {{OWNER}} has decided to accept it and that is
written down. Before the repo is made public, {{OWNER}} decides whether a report that lists
open weaknesses goes public with it.

## 3. The click-through test: after any phase that changed what a person sees

The scripted tests check what someone thought to write down. This pass uses the finished phase
the way a real person would and tries to break it. It runs after the outside audit, from
`oversight/CLICK_TEST.md`.