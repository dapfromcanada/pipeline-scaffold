# PLAN.md: the build order

This file holds only the order things get built in, and how we know each step is done.

## Phases

| Phase | What | Done when |
| --- | --- | --- |
| 0. Foundation | The shared pieces every module needs, the test data, the end-to-end test on stub modules | The end-to-end test runs on stubs and passes |
{{PHASES}}

**The gate between phases.** At the end of every phase: run all the tests
(`python tools/run_all_tests.py`), have the `auditor` helper check the phase with fresh eyes,
have a separate session do the outside audit (both in `oversight/AUDIT.md`), run the
click-through test if the phase changed anything a person sees (`oversight/CLICK_TEST.md`),
report "N passed, N failed" and every finding to {{OWNER}}, and wait for "proceed". Never start the next phase while a test is failing. Every phase leaves the project
in a state that runs. A phase that adds or changes a screen is not done until its hints and
help are done. After "proceed", the overseer asks once: "Push to GitHub now?"

## The end-to-end known-answer test

Runs from Phase 0 on a small fixed set of test data, with stub modules at first. Each phase
replaces stubs with real modules inside a test that already passes.

{{KNOWN_ANSWER}}
