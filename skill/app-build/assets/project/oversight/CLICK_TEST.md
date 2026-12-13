# CLICK_TEST.md: using it like a real person

Run at the end of every phase that added or changed anything a person sees or uses (a screen, a
command, a report), **after** the outside audit. The scripted tests check what someone thought
to write down. This pass uses the app like a real person and tries to break it.

It is done by a fresh session or helper that can drive the app (a browser for a web app, the
real window for a desktop app, a terminal for a command-line tool). It has not built the thing
it is testing.

## Rules

- **Test data only**, on this computer. Never live or irreplaceable data.
- **Take the lock** for anything shared (`python tools/shared_lock.py`) and hold it for the
  whole pass. Start from fresh test data, so what you see is not left over from someone else.
- **Change no code, test or doc.** You report; the owning module fixes.
- **Never print a password or key**, in a note, a screenshot or your reply.
- Save a screenshot (or the copied text) of anything wrong in `mail/overseer/click-<date>/`.

## Who and where

Do each task as the kind of person it fits, and at each size or place the app is used. The
overseer fills this in at Phase 0 and adds to it as kinds of user appear. Always include
someone who should be refused, and someone from "the other side" of any wall the worst bugs
name (another customer, another team).

| Person (in the test data) | Kind of user | Where they use it |
| --- | --- | --- |
| _name_ | _e.g. the one who runs it_ | _e.g. desktop_ |
| _name_ | _e.g. an ordinary user_ | _e.g. phone_ |
| _name_ | _e.g. someone who must not see the others' data_ | _e.g. desktop_ |

## Tasks

One row per phase, written by the overseer when the phase's work is merged: the real jobs a
person would do with what this phase added, start to finish. Keep the old rows; every pass does
all of them, because any change is new software.

| Phase | Task |
| --- | --- |
| _1_ | _e.g. sign in and out; a wrong password; add one record and find it again_ |

For every task also try:

- going back, and refreshing in the middle of a form
- pressing Save twice, fast
- nothing in a field, and far too much in it
- the person who should not be allowed
- the person from the other side, looking for data that is not theirs
- pulling the plug: no network, the window closed halfway
- every error you can cause: can it be copied, and does it say what happened and what to do?
- every new button, field and menu item: does it have a hint, and does Help cover it?
- light and dark

## What to report

One note in `mail/overseer/`, named `<date>-click-phase<N>.md`. One line per finding:

- **What happened**, step by step, who was signed in, and where (which size or device)
- **Kind:** bug (wrong result, an error, data shown that shouldn't be) / blocked wrongly /
  allowed wrongly / confusing words / layout / slow
- **Screenshot** file name, if any

End with what you could not try, and why.

The overseer logs each real bug in `AUDIT_LOG.md`, has it turned into a failing test first,
mails the fix to the owning module, and brings wording and layout ideas to {{OWNER}}.