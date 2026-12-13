# CONTRACTS.md: rules shared by every module

These rules hold everywhere. A change to this file needs {{OWNER}}'s OK and a dated line in
"Changes" at the bottom. If code disagrees with this file, the code is wrong until {{OWNER}} says
otherwise.

## 1. Ownership

- Everything modules share (a table, a file format, a folder of outputs, an interface) has
  exactly one owning module, listed in `docs/DEPENDENCIES.md`.
- Other modules use it only the way the owner offers it. They never change it.
- Need a change to something another module owns? Send its owner a request by mail (the shared
  mailbox, `mail/<module>/`; see the root `CLAUDE.md`). Never ask {{OWNER}} to carry it.

## 2. What modules pass to each other

{{SHARED_RULES}}

## 3. Scripts and command-line tools

- Exit codes: **0** pass, **1** warn, **2** fail, **3** could not run. An unhandled error is 3,
  never 0 or 1.
- A run with nobody watching must never wait for input.

## 4. What the person using it sees

Applies to every module that shows anything on a screen.

- **Every error message can be copied.** Each error the person sees has a Copy button (or is
  plain text they can select), so they can paste it into an email or a bug report without
  retyping it.
- **The copied text says:** what happened and what to do next, a short error code we can search
  for, the date and time, and which screen it was on.
- **Never in an error:** passwords, keys, tokens, or another person's data.
- Each module's tests check this for at least one of its errors.
- **Every control has a hint.** Each button, field and menu item has a tooltip or hint that
  says what it does in plain words. One that only repeats the label counts as missing.
- **The app has Help**, written for the person using it, reachable from every screen (F1 on a
  desktop app). Each module writes the help for its own screens; the module that owns the main
  window owns the help window that shows them all.
- **The words live in one place per module** (a help-text file), never typed into the screen
  code, so they can be fixed, reworded or translated without touching layout code.
- **Help is part of "done".** A piece of work that adds or changes a screen is not finished
  until its hints and its help page are.

## 5. Findings and reports

Every claim in a finding, request or report carries a confidence mark:
**[measured]**, **[confirmed]** or **[inference]** (see the root `CLAUDE.md`).

## 6. Who may see and do what

- **Enforced where the data lives.** A rule about who may see or change something is enforced
  by the part that holds the data (the database, the service, the file's own access), never
  only by hiding a button or a screen. Each such rule has a test that tries it the direct way.
- **A person approves what the plan says a person approves.** Where an agent or an automatic
  job may act inside the app, it proposes and a person approves anything on the "a person must
  approve" list in `docs/DECISIONS.md`. The check for "is this a person" lives in one shared
  place, is used by every action on that list, and each one has a test where an agent tries it
  and is refused.
- **One shared check per question.** "Is this user allowed to manage X" is answered by one
  function its owner offers, listed in `docs/DEPENDENCIES.md`. No module keeps a private copy.

## Changes

- {{DATE}}: first draft.
