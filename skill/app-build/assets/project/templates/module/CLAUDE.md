# CLAUDE.md: module <name>

**Your files:** everything in `modules/<name>/` except `SPEC.md`. Nothing outside it, apart from
`docs/DEPENDENCIES.md` and notes in the shared mailbox. The guard blocks the rest.

## Before you change any code in this module, read:

1. `SPEC.md` (this folder): what to build and how it's tested
2. `MODULE.md` (this folder): what is actually built now, what it owns and offers
3. `/docs/CONTRACTS.md`: the rules every module shares
4. `/docs/DEPENDENCIES.md`: who uses what this module owns; check them before changing anything
5. `/docs/STACK.md`: the tools and versions to use, and `/docs/RESOURCES.md`: the manuals,
   existing code and test data there are to work from
6. The standards in `/docs/standards/` that apply to this module: _the overseer lists them here_
7. Your mail: `mail/<name>/` in the main folder (`../../mail/<name>/` from your agent copy).
   Your task is usually there. Reply by mail; move handled notes to `done/`. Never ask
   {{OWNER}} to carry a message.

## Helpers you can use

Short jobs only; you stay the builder of this module. They are defined in `.claude/agents/`.

- `researcher`: look up a tool's current version, or what a manual says about one thing
- `test-writer`: write tests that try to break one rule in your `SPEC.md`

## On every commit

- Update `MODULE.md`: what changed (one line under "Changes") and the "Last verified" line
- Run all tests: `python tools/run_all_tests.py`
- A new kind of test? Ask the overseer by mail to add its command to `tools/test_commands.txt`
- Changed or deleted an existing test? Say why in the commit: `[test-change: reason]`. If the
  expected answer changed, {{OWNER}} must have agreed first
- Using something shared outside the test run (the one database, a device)? Take its lock
  first and release it after: `python tools/shared_lock.py`
- Changing something another module uses? Send its users a note by mail first. Never just change it.
- New shared thing or new user of one? Update `/docs/DEPENDENCIES.md` in the same commit
- Think the spec is wrong? Mail the overseer what should change and why. Don't build around it.

## Module-specific rules

_Add rules that apply only to this module here._
