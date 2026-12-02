# DECISIONS.md

Dated list of choices and why. Add new ones at the bottom. Don't edit old ones; supersede them
with a new line that says what changed.

| Date | Decision | Why |
| --- | --- | --- |
| {{DATE}} | One repo, one folder per module, module sessions limited to their own files | Rules that rely on memory get broken; a guard and commit checks make the boundary a tool |
| {{DATE}} | The session with no marker is the overseer: it hands out work, tests, checks and merges, and never builds features | A session that also builds would be checking its own work |
| {{DATE}} | Each module has a `SPEC.md` (what to build) beside its `MODULE.md` (what is built now) | Mixing plans and current state in one file makes it unclear what really works |
| {{DATE}} | Sessions pass notes through the shared mailbox, `mail/<who>/`; {{OWNER}} never carries messages | Agents were falling back on the owner to relay text between chat windows |
| {{DATE}} | Commit messages need Why: and Tested:; `MODULE.md` moves with the code | The commit is the detailed memory; the doc is the current picture |
{{DECISION_ROWS}}
