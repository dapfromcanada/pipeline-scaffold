# AUDIT_LOG.md: findings

Dated findings from the overseer. Newest at the bottom. Every finding has a confidence mark:
**[measured]** ran it, the number is here; **[confirmed]** the code or owner's doc says so and it
was checked; **[inference]** reasoning only, treat it as a question.

Each finding ends with what happened to it: **fixed** (commit), **request** (mail note),
**open** or **{{OWNER}} to decide**.

---

## {{DATE}}: known limits of the setup

1. **[confirmed]** The module guard covers Claude's edit tools only (Edit, Write, MultiEdit,
   NotebookEdit). A shell command
   can still write outside a module's folder. `tools/check_branch_scope.py`, run by the overseer
   before every merge, catches that. **Covered at merge**; an agent can still make the change in
   its own copy, it just can't get it into `main` unseen.
2. **[confirmed]** The commit checks run on each computer and `git commit --no-verify` skips
   them. Nothing re-runs the tests on the server. **Open:** add a CI run when the repo is hosted.
