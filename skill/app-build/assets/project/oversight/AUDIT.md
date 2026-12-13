# AUDIT.md: how this project is checked from outside

Whoever builds something is the wrong one to grade it. So two kinds of outside check are part of
the routine here.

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
   should say `check_branch_scope` passed, or name each file that was allowed and why. A merge
   with neither is a finding.
4. **Does each module match its spec?** Read the `module-checker` reports for the modules this
   phase touched (run it yourself if there are none). Differences are findings.
5. **The worst bugs.** For each one named at the top of `CLAUDE.md`: is there a test that would
   catch it, and can you think of a way it could still happen? Say how.
6. **The standards.** Pick one screen or command this phase added and check it against the
   files in `docs/standards/`: hints, help, errors that can be copied, light and dark.
7. **Secrets.** Search the phase's commits for passwords, keys and tokens
   (`git log -p <last gate commit>..HEAD`). Any hit is a finding, however old.
8. **The phase's own "done when".** Go down the list in `docs/PLAN.md`. Each line: done and
   shown how, or not done.

The overseer copies the findings into `AUDIT_LOG.md`. The gate does not pass until each finding
is fixed, or {{OWNER}} has decided to accept it and that is written down.

## 2. The full audit: every few phases

Done from a separate chat or session that has had no part in the project, at {{OWNER}}'s call. A
good time is after any phase that touched how data is kept safe, and before anything is shown
to people outside.

Tell it: "Audit this project. Read `oversight/AUDIT.md` first." Then it should:

1. Read `CLAUDE.md`, `docs/`, `oversight/STATUS.md` and `oversight/AUDIT_LOG.md`.
2. Run every test it can, and say plainly which it could not run and why.
3. Read the riskiest code line by line, not a sample of it.
4. Check the tools that enforce the rules (the guard, the commit checks, the merge check) by
   trying to get around them.
5. Look for what nobody asked about: rules that exist only on paper, checks that can be
   skipped, things that work on one computer and not another.
6. Write its findings to a file in an `Audit/` folder at the repo root, each one marked
   [measured], [confirmed] or [inference], with who owns the fix. It changes nothing else.

The overseer then answers each finding in `AUDIT_LOG.md`.
