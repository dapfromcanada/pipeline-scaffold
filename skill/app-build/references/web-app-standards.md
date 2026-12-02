# Web App Standards for AI Agents

> Scope: web frontends (SPA, server-rendered, or static) and their backends.
> Read this at the start of any web phase before writing code. Follow it exactly.
> Cross-cutting security rules live in `security-standards.md` — apply both.

---

## 1. Project structure

- Separate concerns by directory: `components/` (UI), `pages/` or `routes/`,
  `lib/` or `services/` (data access, API clients), `hooks/` (if React),
  `styles/`, and `tests/`. Keep business logic out of components.
- One component per file. Name the file after the component.
- Co-locate a component's test and styles with the component.
- Backend: separate `routes/` (HTTP layer), `services/` (business logic),
  `models/`/`schemas/` (data), and `db/` (persistence). HTTP handlers stay thin —
  they validate, call a service, and shape the response. No business logic in
  route handlers.

## 2. Components (frontend)

- Components are small and single-purpose. If a component exceeds ~150 lines or
  manages many unrelated concerns, split it.
- Props are typed (TypeScript interface / PropTypes). No untyped `any` on a
  public prop.
- Lift shared state to the nearest common parent or a store; do not duplicate
  source-of-truth state across siblings.
- Side effects (data fetching, subscriptions) live in effects/hooks, never inline
  in render.
- Lists rendered from data use stable keys (never the array index when the list
  can reorder).

## 3. State & data fetching

- Use a dedicated data layer (e.g. a typed API client). Components call the data
  layer, not `fetch` directly.
- Handle the full request lifecycle in the UI: loading, empty, error, and success
  states. Never leave error or loading unhandled.
- Cache/server-state and local UI state are different things — keep them separate
  (e.g. a query library for server state, local state for UI toggles).

## 4. Styling

- Pick one styling approach (CSS Modules, Tailwind, or a CSS-in-JS lib) and use it
  consistently. Do not mix approaches arbitrarily.
- Centralize design tokens (colors, spacing, font sizes, breakpoints) — no magic
  hex values or pixel literals scattered through components.
- Mobile-first responsive layout. Test at small, medium, and large breakpoints.

## 5. Accessibility (mandatory)

- Semantic HTML first (`<button>`, `<nav>`, `<main>`, `<label>`), ARIA only to
  fill gaps.
- Every interactive control is keyboard-reachable and has a visible focus state.
- Every form input has an associated `<label>`. Every image has meaningful `alt`.
- Color is never the only signal (also use text/icon). Meet WCAG AA contrast.

## 5a. Hints, help and error messages (mandatory)

These are for the person using the app. Plain words.

- **Hints:** every button, field and menu item has a short hint saying what it does (a
  `title`, or better a visible hint or `aria-describedby` text, which also works on touch
  screens and with screen readers). A hint that only repeats the label counts as missing.
- **One place for the words:** hint and help wording lives in one file or module, never typed
  into the components, so it can be fixed, reworded or translated without touching layout code.
- **Help:** a Help link is reachable from every page and opens a page written for the person
  using the app. Help is written as each page is built; a phase that adds or changes a page is
  not done until the help covers it.
- **Errors can be copied:** every error the person sees has a Copy button (or selectable
  text). The copied text says what happened and what to do next, a short error code, the date
  and time, and which page it was on. Never passwords, keys, tokens or another person's data.
  Where a help page covers the problem, the error says which one.

## 6. Backend / API

- Validate every request body and query param against a schema (e.g. Zod,
  Pydantic) before use. Reject invalid input with a clear 4xx.
- Return consistent error shapes `{ error: { code, message } }` and correct
  status codes.
- Paginate list endpoints. Never return unbounded result sets.
- Keep DB access in a repository/service layer; no raw queries in route handlers.

## 7. Performance

- Code-split by route; lazy-load heavy components.
- Optimize and correctly size images; serve modern formats.
- Avoid unnecessary re-renders (memoize expensive computations; stable callback
  identities where it matters). Don't pre-optimize trivial components.
- Set sensible cache headers on static assets and API responses.

## 8. Testing

- Unit-test pure logic and the data layer.
- Component-test key UI states (loading/error/empty/success) with Testing Library
  or equivalent — assert on user-visible behavior, not implementation details.
- At least one end-to-end happy-path test for each critical user flow
  (Playwright/Cypress).
- All tests pass before a phase gate.

## 9. Agent modification protocol

1. Locate the component or route by file name (one component per file).
2. Change only that file plus its co-located test/styles unless a shared type
   forces a wider edit.
3. Keep HTTP handlers thin — push logic into services.
4. Run unit + component tests after every change; run e2e before a phase gate.
5. If a change touches auth, data handling, or input parsing, also apply
   `security-standards.md` and add a human review step.

## 10. Pre-submit checklist

- [ ] One component per file; logic out of components and route handlers
- [ ] All props/inputs typed and schema-validated
- [ ] Loading / empty / error / success states all handled
- [ ] Accessible: semantic HTML, labels, keyboard, focus, AA contrast
- [ ] Every control has a hint; help covers every page this change touched; every error can be copied
- [ ] Design tokens centralized; no scattered magic values
- [ ] List endpoints paginated; consistent error shapes and status codes
- [ ] Tests cover critical flows and pass
