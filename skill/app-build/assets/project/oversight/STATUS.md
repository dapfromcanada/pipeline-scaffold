# STATUS.md: where everything stands

Kept by the overseer (see `LEAD.md`). Marks: **not started**, **in progress**, **done**,
**blocked**. Every change gets the date and one line of why.

**Last updated:** {{DATE}}

## Phases (from `docs/PLAN.md`)

| Phase | What | Status | Note |
| --- | --- | --- | --- |
| Plan review | Plan, contracts and every spec read cold before any code (`AUDIT.md` part 0) | not started | |
| 0. Foundation | Shared pieces, test data, end-to-end test on stubs | not started | |

## Modules

| Module | Phase | Status | SPEC.md | Note |
| --- | --- | --- | --- | --- |
{{STATUS_ROWS}}

## Shared pieces

| Piece | Status | Note |
| --- | --- | --- |
| Repo structure and rules | done | {{DATE}} |
| Commit checks (Why/Tested, MODULE.md, changed tests) | done | Turned on by `python tools/setup.py` |
| Encoding check, shared lock, agent-copy check | done | {{DATE}}; tool tests pass |
| Module guard | done | {{DATE}}; guard tests pass |
| Shared mailbox (`mail/`) | done | {{DATE}} |
| End-to-end known-answer test | not started | |

## Proved on this computer

Each computer this project is worked on gets its own lines. `START.md` adds them.

| Date | Computer | What | Result |
| --- | --- | --- | --- |
