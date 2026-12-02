# SPEC: <name>

**Status:** draft | approved by {{OWNER}} <date> · **Phase:** <n> · **Depends on:** <modules>

SPEC.md says **what to build and how it's tested**. MODULE.md says **what is actually built
now**. The overseer compares the two. A spec changes only when {{OWNER}} decides; record the
change under "Changes" with the date and why. The module's own session can't edit this file.

## Goal, in one sentence

## Decisions this spec is built on

| Decision | Why | Where it's recorded |
| --- | --- | --- |

## In scope / not in scope

**In:**

**Not in (and where it goes instead):**

## What it takes in

| From (module or outside) | What | Format |
| --- | --- | --- |

## What it owns and offers to other modules

| What (table, file, interface) | Shape | Who will use it |
| --- | --- | --- |

## Rules to enforce

Each rule: what must be blocked, and the message the person sees.

| Rule | Blocked case | Message |
| --- | --- | --- |

## Layout of this module's folder

Where its code and tests go, and the tools it is built with.

## Tests: how "done" is checked

Every rule above has at least one test that tries to break it.

| Test | File | Passes when |
| --- | --- | --- |

## Done when

- [ ] 
- [ ] If this module shows anything on a screen: every control has a hint, its help page is
      written, and its errors can be copied (`docs/CONTRACTS.md` §4)

## Open questions for {{OWNER}}

1. 

## Changes

- <date>: first draft
