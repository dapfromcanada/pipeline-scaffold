# Model Routing — Single Source of Truth

> **This file is authoritative for model names and tier assignments.**
> Every other file in this skill points here instead of restating the table.
> When Anthropic ships a new model, update THIS FILE ONLY.
>
> **Models are named by family, never by version number.** "Latest Opus" means the newest
> Claude Opus that the tool in use offers on the day the work is done. That is deliberate:
> version numbers go stale, "latest" does not. Never write a version
> number or a model string into a spec or a plan.

---

## The tiers

The user's default standard is **the latest Claude Opus** — the strongest available model.
Work is routed by *capability tier* so cost can be saved on trivial tasks, but
latest Opus is the default and the supervisor.

| Tier | Default model | Model string | Use for |
|------|---------------|--------------|---------|
| **Strongest** | **the latest Claude Opus** | the newest Opus your tool offers | Architecture, security review, spec review, complex/cross-file debugging, phase-gate decisions, anything risky or irreversible |
| **Mid** | **the latest Claude Sonnet** | the newest Sonnet your tool offers | Feature implementation, boilerplate, refactors, test writing |
| **Cheapest** | **the latest Claude Haiku** | the newest Haiku your tool offers | Renames, formatting, trivial one-line edits, mechanical lookups |

---

## The rules (carry these into every generated spec)

- **Latest Opus is the default and the supervisor.** When in doubt, use it. A lesser
  tier only takes work that is genuinely trivial and easy to verify.
- **Escalate on doubt.** If a lesser tier produces anything questionable, or a
  task turns out harder than it looked, stop and hand it to latest Opus.
- **Latest Opus owns the gates.** The between-phase test review and the "proceed?"
  decision are always made at the strongest tier, never delegated.
- **Security-sensitive work is strongest-tier only.** Any change to auth, input
  parsing, data storage, secrets, or external calls goes to latest Opus and gets a
  human review step.
- **Always pair the tier with the model name** so a spec still works if a name
  goes stale: write "strongest tier (the latest Claude Opus)", never bare
  "latest Opus".

---

## Default routing by phase

Use as a starting point; override when a phase is unusually risky or trivial.

| Phase | Recommended tier (current default) |
|-------|-----------------------------------|
| Environment Setup | mid (latest Sonnet) |
| Core Logic | mid (latest Sonnet); strongest (latest Opus) for complex design calls |
| Data Layer | mid (latest Sonnet) |
| UI / GUI / API layer | mid (latest Sonnet) + human review step |
| Integrations | mid (latest Sonnet); strongest (latest Opus) for auth or external-call design |
| Security Hardening | strongest (latest Opus) + human review |
| Testing | mid (latest Sonnet) |
| Polish & Packaging | cheapest (latest Haiku) for mechanical work; mid (latest Sonnet) otherwise |
| **Phase-gate decisions (every phase)** | **strongest (latest Opus) — never delegated** |

---

## Helper agents (multi-agent projects)

A multi-agent project ships four helper agents. A helper runs on the same model as the session
that starts it unless its file says otherwise, and the template's files don't set one. So the
tier comes from who starts it:

| Helper | What it does | Tier it should run at |
|--------|--------------|-----------------------|
| `auditor` | Fresh-eyes audit before every "proceed" | strongest (latest Opus): it is a review step |
| `module-checker` | Checks one module against its spec and docs | mid (latest Sonnet) or above |
| `researcher` | Looks something up and reports back | mid (latest Sonnet) or above |
| `test-writer` | Writes tests for one rule | mid (latest Sonnet) or above |

Three checks are separate sessions, not helpers, so their model is picked when the session is
started. The plan review (once, before any code: it is the "spec review" in the table above)
and the outside audit (at every phase gate) run at the strongest tier there is, on a different
model from the one that wrote the plan or did the building where one is available. The
click-through test needs a session that can drive the app, at mid tier or above.

The auditor finds; it does not decide. The "proceed?" decision stays with the overseer at the
strongest tier and the owner, as the rules above say.

---

## Note on other models

Other Claude model families (for example Claude Fable) are not given a tier here. Do not route
work to them by default. If there is a reason to use one, say so plainly; don't treat it as a
drop-in for a tier above.

---

## Maintenance

When model names change, edit **this file only**. The files below reference it
and must not restate the table:

- `SKILL.md`
- `assets/instructions-template.md`
- `assets/phase-template.md`
- `references/question-bank.md`
- `references/security-standards.md`
- `references/refactor-template.md`

**Important:** generated output files (`[Project]_Instructions.md`,
`[Project]_Phase.md`) are consumed by a coding agent that will NOT have this
skill installed. When generating them, **inline the current table** from this
file into the output — the "point at this file" rule applies to the skill's own
files, not to the deliverables it produces.
