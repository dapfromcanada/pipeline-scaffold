# STACK.md: the tools this project is built with

Agreed with {{OWNER}} on {{DATE}}, after checking current versions and that the tools work
together. A change here needs {{OWNER}}'s OK and a dated line in `docs/DECISIONS.md`.

One stack for the whole project. A module uses something different only when its `SPEC.md` says
so and gives the reason.

{{STACK}}

## Rules

- If a tool can't be installed, or two versions conflict: stop and report the exact error.
  Don't swap in something else on your own.
- Not sure a library is current? Look it up before using it. Version knowledge goes stale.
