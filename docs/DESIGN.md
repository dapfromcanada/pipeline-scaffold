# Why AppBuild works the way it does

The choices behind the skill, and the reason for each. New choices go at the bottom.

## The interview

| Choice | Why |
| --- | --- |
| Three summaries, each approved before the next: what the software will do, the tech stack, the plan | A long list of questions is hard to follow. A summary shows you what your answers turned into, so a misunderstanding is caught while it is still cheap |
| Every question carries a "why" and an example answer | A question the person doesn't understand is the question's fault |
| Claude proposes an answer wherever it can work one out, and asks "Right?" | Every question the person must answer costs them something. One word is cheaper than a paragraph |
| Never ask what can be read: the project's name is the folder's name, the owner's name comes from Git | Same reason |
| Always ask what there is to work from: manuals, existing code, test data | These files are the difference between an agent that knows and one that guesses |
| Manuals are fetched in step 1, before the tech stack | A device's manual can rule a tool in or out |
| The stack is researched, checked for the tools working together, and approved | Version numbers from memory go stale, and tools that each work alone can still clash |
| "Single agent or multi agent?" is asked late, with a suggestion | By then both sides know what the app is. Multi agent costs more, so the suggestion must be straight about that |
| Answers are written to a file as they are given | A long session forgets. A file doesn't |

## The multi-agent structure

| Choice | Why |
| --- | --- |
| One repo, one folder per module, one agent per module | An agent that stays on one module gets to know it, and a boundary you can see is one you can check |
| A session with no module marker is the overseer: it hands out work, tests, checks and merges, and never builds features | A session that also builds would be checking its own work |
| Each module has a spec (what to build) beside a status file (what is built now) | Mixing plans and current state in one file makes it unclear what really works. Two files let the overseer compare them |
| A module's agent can't edit its own spec | The spec changes only when the owner decides |
| A guard hook blocks edits outside the agent's module | Rules that rely on memory get broken under pressure. A tool doesn't forget |
| A merge check lists any file a branch changed outside its module; the overseer can allow a named file with a written reason | The guard only stops Claude's edit tools. Sometimes a change outside the module is right, but it must be seen and approved, never silent |
| Anything that gets an agent is a module, including the piece that ties the others together | A special case with no spec folder and no commit check is where things go wrong |
| Agents pass notes through a shared mailbox folder | Without it, agents fall back on the owner to carry text between chat windows |
| Each agent works in its own copy of the repo (a Git worktree) inside the main folder | Agents can't trip over each other's half-finished work, and nothing lives outside the project folder |
| The whole project runs end to end from day one, with stand-in modules | Each module then grows inside a test that already passes |
| Helper agents do the short reading jobs (check a module, audit a phase, look something up, write tests for one rule); the warm module sessions stay the builders | A helper starts fresh and forgets when it's done, which suits checking and suits building badly. Handing the reading to helpers also keeps the overseer's own session small |
| The overseer rewrites a one-page handover at every phase gate, and the next overseer session starts from it | The overseer reads more than anyone, so its session is the one most likely to fill up and lose detail. Short sessions by routine beat one long one |
| A fresh-eyes audit runs before every "proceed", from a fixed checklist, by a helper that hasn't seen the work; an outside audit by a separate session on the strongest model at the end of every phase; then a click-through test of anything a person sees | Whoever builds something is the wrong one to grade it, and that includes the overseer |
| On each computer, the first session proves the guard is live: it sets a module marker, tries a real edit outside that module, and records that it was refused | The guard's own tests run it by hand. They can't tell whether the session really loaded it. Hooks load when a session starts, so the first session after setup is asked to reopen the folder first |
| After the interview the skill hands over and stops; the overseer always begins in a new session with "read START.md" | The interview fills the session, and the guard isn't loaded until a session starts |
| The guard's files are kept as templates and copied into place by the project's own setup | A chat session isn't allowed to write there; setup runs on the owner's computer and is |
| Before any code, a separate session on the strongest model reviews the plan, contracts and specs cold; its findings are closed before the first "proceed" | Every later check measures the work against the plan, so a gap in the plan itself would pass every gate. It is cheapest to fix before anyone builds on it |

## Rules every project gets

| Choice | Why |
| --- | --- |
| A commit needs "Why:" and "Tested:" lines, and code can't change without its status file | The commit is the detailed memory of each change; the status file is the current picture |
| Agents commit without asking and never push without the owner's OK; the push question comes at each phase gate | A commit is local and can be undone. A push leaves the computer. Work that is never pushed has no backup |
| Any change is new software: all the tests run, every time | "I didn't touch that part" is what people say right before it breaks |
| A phase ends with a "done when" list, a full test run, and a wait for "proceed" | The gate is the single most useful safeguard. It is never weakened |
| Every error a person sees can be copied, and says what happened, when and where | So a problem can be reported without retyping it |
| Every control has a hint, every app has Help, and help is part of "done" | Help left to the end doesn't get written |
| Hint and help wording lives in one place, not in the screen code | So it can be fixed, reworded or translated without touching layout |
| Light and dark both work and the app follows the computer | Colours come from named tokens, so the look can change without rewriting screens |
| Models are named by family ("latest Opus"), never by version | Version numbers go stale. "Latest" doesn't |
| Reports mark each claim as measured, confirmed or inference | So the reader knows what was run, what was read, and what is a guess |

## How the skill is stored

| Choice | Why |
| --- | --- |
| The skill is only its instructions; its files live in a private artifact in the owner's account | A template fix means republishing the artifact. The skill isn't saved again, and it works on every computer the owner signs in to |
| The files travel as ONE self-unpacking file that checks each file's SHA-256 | An artifact can't hold `.py` files or files with no ending, reads are limited per call, and downloads come back with random names. One text file avoids all three, and proves nothing changed on the way |
| A manuals library address, if there is one, lives only in the owner's saved skill | It works like a password. It is never in the pack, the repo or any project file |
| The build script never overwrites, and stops if the folder is already a project | A failed or repeated run must not damage anything |
