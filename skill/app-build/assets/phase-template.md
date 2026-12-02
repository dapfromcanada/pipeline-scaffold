---
# Implementation Plan for [Project Name]

> Gated phases. After each phase, run the full test suite, report results, and
> wait for "proceed". Do not advance if any test fails. Each phase must leave the
> codebase in a runnable state. A phase that adds or changes a screen is not done until
> its tooltips and help page are done. The proceed decision is made at the strongest
> model tier (the latest Claude Opus).

## Phase 1 — Environment Setup
**Complexity:** Simple / Moderate / Complex
**Goal:** [what this phase achieves]

### Dependencies
| Tool / Library | Version | Purpose |
|----------------|---------|---------|
| [name] | [version] | [why needed] |

### Tasks
1. [task]
2. [task]

### Done when:
- [ ] [measurable checkpoint]
- [ ] [measurable checkpoint]

---

## Phase 2 — [Name]
**Complexity:** Simple / Moderate / Complex
**Goal:** [what this phase achieves]

### Dependencies
| Tool / Library | Version | Purpose |
|----------------|---------|---------|
| [name] | [version] | [why needed] |

### Tasks
1. [task]
2. [task]

### Done when:
- [ ] [measurable checkpoint]

---

[Repeat for each phase. Typical phases: Environment Setup, Core Logic,
Data Layer, UI / API Layer, Integrations, Security Hardening, Testing,
Polish & Packaging. Build the parser/data model to extend cleanly even when
later features are deferred — note deferred features explicitly so they aren't
designed out.]

---

## Agent routing per phase (capability-based, with named defaults)

Route by tier; the strongest tier is the default and supervisor. Pair the tier
with the current default model so this survives model renames.

*Models are named by family, not version: "latest Opus" means the newest Claude Opus the
tool in use offers on the day the work is done.*

| Phase | Recommended tier (current default) |
|-------|-----------------------------------|
| 1 — Environment Setup | mid (latest Sonnet) |
| 2 — Core Logic | mid (latest Sonnet); strongest (latest Opus) for complex design calls |
| 3 — UI / GUI / API layer | mid (latest Sonnet) + human review step |
| 4 — Security Hardening | strongest (latest Opus) |
| 5 — Testing | mid (latest Sonnet) |
| Trivial mechanical edits (any phase) | cheapest (latest Haiku) |
| Phase-gate decisions (every phase) | strongest (latest Opus) — never delegated |

When in doubt, use the strongest tier. Escalate anything questionable.

---

## Total estimate
| Phase | Complexity |
|-------|------------|
| 1 — Environment Setup | Simple |
| 2 — [name] | Moderate |
| ... | ... |

---
