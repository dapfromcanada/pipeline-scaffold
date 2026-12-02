---
# Instructions for [Project Name]

> This spec is self-contained. The coding agent may have no prior context — every
> rule here is explicit. Default to the strongest model tier (the latest
> Claude Opus) unless a task is explicitly routed lower.

## ⭐ Project name:
[answer]

## ⭐ Purpose:
[answer]

## ⭐ Problem it solves:
[answer]

## ⭐ MVP definition:
[answer]

## ⭐ Success criteria:
[answer]

## ⭐ Explicit non-goals / out of scope:
[answer]

## ⭐ Primary user / persona:
[answer]

## ⭐ Top user stories:
[answer]

## ⭐ App type:
[web / mobile / CLI / API or service / GUI desktop / embedded / library / ML pipeline / other]

## ⭐ Platform standards to follow:
[Name the bundled standards file(s) the agent must read before coding — e.g.
gui-coding-standards.md, web-app-standards.md, cli-api-standards.md,
security-standards.md. Include the GUI layout approach + dynamic-widget list here
if it's a desktop GUI; otherwise "N/A".]

## ⭐ Key screens / endpoints / commands:
[answer]

## ⭐ Roles / permissions:
[answer]

## ⭐ Data to store + key rules:
[answer]

## ⭐ Security & data handling:
[Sensitive data? Auth/authz model and where credentials/tokens live. Network
exposure (local / LAN / public). Compliance constraints. Secrets in .env or a
secrets manager. Input validation expectations. "N/A — offline script, no
sensitive data" is acceptable only when genuinely true.]

## ⭐ Integrations:
[answer]

## ⭐ Target OS and hardware:
[answer]

## ⭐ Version control and environment:
[answer]

## ⭐ Preferred tech stack:
[full verified list with current stable versions — confirmed via web search at spec time]

## ⭐ Testing approach:
[answer]

## ⭐ Preferences and tradeoffs:
[answer]

## ⭐ Reference material:
[answer]

---

## Rules for the coding agent

- **Read the bundled platform standards file(s) named above before writing any
  code**, and follow them exactly.
  - GUI desktop: follow the computer's light or dark setting, with a Match my computer /
    Light / Dark choice, colours only from named tokens; every QWidget subclass uses the 5-method
    `__init__` pattern (`_create_widgets`, `_create_layouts`, `_connect_signals`,
    `_apply_styles`, `_load_initial_state`); every widget has a named instance
    variable; no business logic in `_create_*` methods; dynamic widgets use
    factory + populate + clear.
  - Web / CLI / API: follow the structure, error-handling, and accessibility/UX
    rules in the matching standards file.
  - Security: follow `security-standards.md` for any data, network, or user input.
- **For anything with a screen:** every button, field and menu item has a tooltip or hint;
  the app has Help (F1 on desktop) written for the person using it; every error message can
  be copied and says what happened, when and where. A phase that adds or changes a screen is
  not done until its hints and help are done. Details are in the bundled standards file.
- Ask if anything is unclear BEFORE starting — never assume silently.
- Never delete or overwrite existing files without explicit confirmation.
- Write a phased implementation plan before any code (see the Phase file).
- List required software and versions per phase.
- Between phases: run the full test suite, report results, and wait for "proceed".
  Do not advance if any test fails. Each phase must leave the codebase runnable.
  The proceed decision is made at the strongest tier (latest Opus), not delegated.
- Commit your work without asking once the tests pass. Never push without the owner's OK:
  after each phase gate's "proceed", ask once "Push to GitHub now?"
- Never work on two interdependent files simultaneously.
- If a dependency cannot be installed or versions conflict, STOP and report the
  exact error before continuing.
- If unsure whether a library is current or deprecated, web-search to verify
  before using it — version knowledge goes stale.
- No AI-generated placeholder data in production logic.
- Keep secrets and API keys in a `.env` file (or a secrets manager) — never
  hard-code them. Validate and sanitize all external input.

## Agent routing hints (capability-based, with named defaults)

Route by capability tier so cost is saved on trivial work. The strongest tier is
the default and the supervisor. Model names change — pair the tier with the
current default model so this still works if a name goes stale.

*Models are named by family, not version: "latest Opus" means the newest Claude Opus the
tool in use offers on the day the work is done.*

| Tier | Default model | Model string | Use for |
|------|---------------|--------------|---------|
| Strongest | the latest Claude Opus | the newest Opus your tool offers | Architecture, spec review, security review, complex/cross-file debugging, phase-gate decisions |
| Mid | the latest Claude Sonnet | the newest Sonnet your tool offers | Feature implementation, boilerplate, refactoring, test writing |
| Cheapest | the latest Claude Haiku | the newest Haiku your tool offers | Renames, formatting, trivial one-line edits |

- **When in doubt, use the strongest tier.** Lesser tiers take only genuinely
  trivial, easily-verified work.
- **Escalate on doubt.** If a lesser tier produces anything questionable, or a
  task is harder than it looked, hand it to the strongest tier.
- GUI layout generation and any security-sensitive change get a human review step
  before proceeding.

## First tasks when coding begins

1. Read `CONTEXT.md` at the project root to orient — what each folder holds, which
   reference material is authoritative, what to ignore, and what's sample input vs.
   deliverable. Keep `CONTEXT.md` current as reference files are added or versions change.
2. Read the bundled platform standards file(s) named in this spec.
3. Read and list all required software, libraries, and extensions.
4. Web-search to verify current stable versions and mutual compatibility.
5. Confirm the output/project folder exists; create it if not.
6. Create the environment and install all dependencies.
7. Set up the secrets/`.env` scaffold (no real secrets committed).
8. Report setup complete with a version summary, then wait for "proceed"
   before writing any application code.
