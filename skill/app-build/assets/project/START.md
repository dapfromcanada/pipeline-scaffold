# START.md: the first session in this folder

{{OWNER}} opened this folder in Claude Code and said "read START.md". Do these steps in order.
Say what you ran and what happened after each one. Stop at the first step that fails and tell
{{OWNER}} in plain words what went wrong; don't work around it.

1. **Set up this computer.** Run `python tools/setup.py`.
   It copies the module guard into `.claude/`, makes the mailbox folders, starts the Git
   repository if there is none, and turns on the commit checks. It never deletes or overwrites.
   If it ends with "thing(s) need attention", fix what it names (or tell {{OWNER}} what to
   install) and run it again.

2. **Prove the rules work here.** Run `python tools/run_all_tests.py`.
   Every command must pass. These tests check that the guard blocks an agent outside its own
   module and that the commit checks refuse a bad commit, on this computer.
   Never change a test to make it pass.

3. **Learn your job.** You have no `.agent-module` marker, so you are the **overseer**. Read
   `oversight/LEAD.md`, then `oversight/STATUS.md`, `docs/PLAN.md`, `docs/STACK.md`,
   `docs/RESOURCES.md` and `docs/ANSWERS.md` ({{OWNER}}'s own answers about what this project is).

4. **Report to {{OWNER}}**, about three lines: what setup did, the test result as "N passed,
   N failed", and where the project stands.

5. **Make the first commit** if the repository has none yet: everything setup and the
   scaffold made, with "Why:" and "Tested:" lines as the commit check asks. Agent copies are
   made from commits, so no module agent can start before this one exists.

6. **Ask one question:** which module's `SPEC.md` to write first. Nothing gets built until a
   module has an approved spec.

Commit without asking from here on, once the tests and the commit check pass. Never push
without {{OWNER}}'s OK.

This file is for the first session on a computer. After that, every session starts with the
root `CLAUDE.md` and its mail.
