# AUDIT_LOG.md: findings

Dated findings from the overseer. Newest at the bottom. Every finding has a confidence mark:
**[measured]** ran it, the number is here; **[confirmed]** the code or owner's doc says so and it
was checked; **[inference]** reasoning only, treat it as a question.

Each finding ends with what happened to it: **fixed** (commit), **request** (mail note),
**open** or **{{OWNER}} to decide**. When that changes, change it here in the same commit as
the fix or the merge: a finding still marked "open" after it was fixed is itself a finding.

This file is the record. Mail can be deleted at any time, so the proof of a check (what was
run, the counts, what was allowed and why) is written here, never only in a mail note.

## Open now

Every finding that is not closed, from any date or audit, in one place. Add a line when a
finding is logged; remove it when the finding is fixed, or move it to "Accepted findings" below
when {{OWNER}} has accepted it in writing. If this list and the entries below disagree, the list
is wrong: fix it.

| Finding | Logged | What | Owner | Waiting on |
| --- | --- | --- | --- | --- |
| Setup 2 | {{DATE}} | Nothing re-runs the tests off this computer | overseer | The repo being hosted |

## Accepted findings

Every finding {{OWNER}} decided to live with instead of fixing, from any audit, in one place.
A finding moves here from "Open now" only with {{OWNER}}'s written OK. At every phase gate the
overseer and the outside auditor read this list again (`AUDIT.md`): an item that has become a
real problem, or that the new phase makes worse, goes back to "Open now", and stays there until
it is fixed or {{OWNER}} accepts it again in writing (a new date on its line).

| Finding | What | Why accepted | Date | Accepted by | Last re-checked |
| --- | --- | --- | --- | --- | --- |
| _none yet_ | | | | | |

---

## {{DATE}}: known limits of the setup

1. **[confirmed]** The module guard covers Claude's edit tools only (Edit, Write, MultiEdit,
   NotebookEdit). A shell command
   can still write outside a module's folder. `tools/check_branch_scope.py`, run by the overseer
   before every merge, catches that. **Covered at merge**; an agent can still make the change in
   its own copy, it just can't get it into `main` unseen.
2. **[confirmed]** The commit checks run on each computer and `git commit --no-verify` skips
   them. Nothing re-runs the tests on the server. **Open:** add a CI run when the repo is hosted.
