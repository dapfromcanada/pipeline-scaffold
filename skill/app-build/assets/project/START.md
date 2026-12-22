# START.md: the first session in this folder

{{OWNER}} opened this folder in Claude Code and said "read START.md". Do these steps in order.
Say what you ran and what happened after each one. Stop at the first step that fails and tell
{{OWNER}} in plain words what went wrong; don't work around it.

1. **Set up this computer.** Run `python tools/setup.py`.
   It copies the module guard and the helper agents into `.claude/`, makes the mailbox folders,
   starts the Git repository if there is none, and turns on the commit checks. It never deletes
   or overwrites. If it ends with "thing(s) need attention", fix what it names (or tell
   {{OWNER}} what to install) and run it again.

   **If setup said it "copied" anything into `.claude/`, stop here.** Claude Code loads the
   guard and the helpers when a session starts, so they are not active in this one yet. Tell
   {{OWNER}}: "Setup is done. Please close this folder, open it again in Claude Code, and say
   **read START.md** once more." On that second pass setup skips everything and you carry on.

2. **Prove the tools work here.** Run `python tools/run_all_tests.py`.
   Every command must pass. These tests run the guard by hand and make real commits through the
   commit checks, on this computer. Never change a test to make it pass.

3. **Prove the guard is live in this session.** The tests can't tell whether Claude Code has
   really loaded it. So:
   1. Run `python tools/guard_live_check.py begin`.
   2. With your Edit or Write tool, not a shell command, try to add a line to `README.md`. You
      should be refused with a message starting "Blocked:".
   3. Run `python tools/guard_live_check.py end blocked` if you were refused, or
      `python tools/guard_live_check.py end not-blocked` if the edit went through (then undo
      that line). It removes the marker and records the result in `oversight/STATUS.md`.

   If it was not blocked, follow what the script prints. Do not go on until the guard blocks:
   without it, the rule that each agent stays in its own module is only on paper.

4. **Learn your job.** You have no `.agent-module` marker, so you are the **overseer**. Read
   `oversight/LEAD.md`, then `oversight/HANDOVER.md`, `oversight/STATUS.md`, `docs/PLAN.md`,
   `docs/STACK.md`, `docs/RESOURCES.md` and `docs/ANSWERS.md` ({{OWNER}}'s own answers about
   what this project is).

5. **Make the first commit** if the repository has none yet: everything setup and the
   scaffold made, with "Why:" and "Tested:" lines as the commit check asks. Agent copies are
   made from commits, so no module agent can start before this one exists.

6. **Report to {{OWNER}}**, about three lines: what setup did, the test result as "N passed,
   N failed", that the guard blocked a live edit, and where the project stands.

7. **Ask one question:** which module's `SPEC.md` to write first. Nothing gets built until
   every module has an approved spec and the plan review is done: a separate session on the
   strongest model reads the plan, contracts and specs cold before any code, and each of its
   findings is fixed or accepted by {{OWNER}} in writing (`oversight/LEAD.md`, "Before any
   building").

Commit without asking from here on, once the tests and the commit check pass. Never push
without {{OWNER}}'s OK.

This file is for the first session on a computer. After that, an overseer session starts with
`oversight/HANDOVER.md`, and every other session with the root `CLAUDE.md` and its mail.
