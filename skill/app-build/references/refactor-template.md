# [ProjectName] — Refactor Analysis

**Project intent:** [One sentence describing what the project does and its current state]

**Codebase size:** [~X Python/JS files, ~X LOC. Brief structure description: e.g. `core/` (logic), `gui/` (UI), `models/` (schemas)]

---

## ✅ DESIGN DECISIONS (Resolve all open questions before agents begin work)

1. **[Decision topic]**
   - [Decision made and rationale]
   - [Implication for refactor]

2. **[Decision topic]**
   - [Decision made and rationale]

> Add one entry per ambiguous design question. Agents cannot make safe
> assumptions without these being explicitly resolved. Leave none blank.

---

## 🔑 Key Domain Insights

> Capture any non-obvious domain knowledge that would cause an agent to
> make wrong decisions if it didn't know. Examples: why a magic number
> exists, what a naming convention means, expected vs unexpected behavior.

- **[Insight]** — [Explanation and implication for refactor]
- **[Insight]** — [Explanation and implication for refactor]

---

## 1. Critical Issues

| # | Issue | File | Priority |
|---|-------|------|----------|
| 1.1 | [Description] | [file path] | **High** |
| 1.2 | [Description] | [file path] | Medium |
| 1.3 | [Description] | [file path] | Low |

---

## 2. Code Quality

| # | Issue | File | Priority |
|---|-------|------|----------|
| 2.1 | [Description] | [file path] | Medium |
| 2.2 | [Description] | [file path] | Low |

---

## 3. Architecture

| # | Issue | File | Priority |
|---|-------|------|----------|
| 3.1 | [Description] | [file path] | Medium |
| 3.2 | [Description] | [file path] | Low |

---

## 4. Testing Gaps

| # | Issue | File | Priority |
|---|-------|------|----------|
| 4.1 | [Description — what is untested] | [test file needed] | **High** |
| 4.2 | [Description] | [test file needed] | Medium |

---

## 5. Performance

| # | Issue | File | Priority |
|---|-------|------|----------|
| 5.1 | [Description] | [file path] | Medium |
| 5.2 | [Description — note if deferred] | [file path] | Low |

---

## 6. GUI-Specific
> Delete this section if project has no GUI.

| # | Issue | File | Priority |
|---|-------|------|----------|
| 6.1 | [Description] | [file path] | Medium |
| 6.2 | [Description] | [file path] | Low |

---

## 7. [Feature or Integration — e.g. Export, API, CLI]
> Add or remove sections as needed for major feature work.

| # | Item | Priority |
|---|------|----------|
| 7.1 | [Description] | **High** |
| 7.2 | [Description] | Medium |

---

## 8. Documentation / Config

| # | Issue | File | Priority |
|---|-------|------|----------|
| 8.1 | [Description] | [file path] | Medium |
| 8.2 | [Description] | [file path] | Low |

---

## Priority Summary

| Category | Items | High | Medium | Low |
|----------|-------|------|--------|-----|
| Critical | 0 | 0 | 0 | 0 |
| Code Quality | 0 | 0 | 0 | 0 |
| Architecture | 0 | 0 | 0 | 0 |
| Testing | 0 | 0 | 0 | 0 |
| Performance | 0 | 0 | 0 | 0 |
| GUI | 0 | 0 | 0 | 0 |
| Feature Work | 0 | 0 | 0 | 0 |
| Documentation | 0 | 0 | 0 | 0 |
| **TOTAL** | **0** | **0** | **0** | **0** |

---

## Recommended Roadmap

### Phase 1 — Critical Stability *(quick wins, low risk)*
- [ ] [item #] — [description]
- [ ] [item #] — [description]

### Phase 2 — Code Quality / Architecture
- [ ] [item #] — [description]
- [ ] [item #] — [description]

### Phase 3 — Performance / UX
- [ ] [item #] — [description]
- [ ] [item #] — [description]

### Phase 4 — [Major Feature]
- [ ] [item #] — [description]
- [ ] [item #] — [description]

---

## Agent Routing Per Phase (capability-based, with named defaults)

Route by capability tier; the strongest tier is the default and supervisor. Pair
the tier with the current default model so this survives model renames. The user's
default standard is the latest Claude Opus.

*Models are named by family, not version: "latest Opus" means the newest Claude Opus the
tool in use offers on the day the work is done.*

| Phase | Recommended tier (current default) |
|-------|-----------------------------------|
| 1 — Critical Stability | mid (latest Sonnet); strongest (latest Opus) for risky fixes |
| 2 — Code Quality / Architecture | strongest (latest Opus) for design decisions, mid (latest Sonnet) for implementation |
| 3 — Performance / UX | mid (latest Sonnet) + human review for GUI/UX changes |
| 4 — Feature Work | strongest (latest Opus) for planning, mid (latest Sonnet) for implementation |
| Trivial mechanical edits (any phase) | cheapest (latest Haiku) |
| Security-sensitive items (any phase) | strongest (latest Opus) + human review |
| Phase-gate decisions (every phase) | strongest (latest Opus) — never delegated |

When in doubt, use the strongest tier. Escalate anything a lesser tier does that
looks questionable.

---

## Inter-Phase Rules for Agents

- Run the full test suite after every phase and report results
- Do not advance to the next phase if any tests fail
- Mark completed items with ✅ and update this file after each phase
- Each phase must leave the codebase in a runnable, working state
- Never work on two interdependent files simultaneously
- GUI changes: apply gui-coding-standards.md — run tests after every widget change

---

## Codebase Strengths *(do not break these in refactor)*

- [Strength — e.g. clean folder separation]
- [Strength — e.g. type hints throughout]
- [Strength — e.g. existing test coverage for X]
- [Strength — e.g. functional CLI and GUI modes]
