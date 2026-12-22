# AppBuild

A skill for Claude that plans a new app with you, then sets the project up to be built: for
**one coding agent**, or for **several agents with an overseer**, one agent per module.

It does the thinking before any code is written, and it turns the rules into tools, so an agent
can't quietly break them.

> **Status: not hardened.** This is early. It has passed its own tests, but it has not yet
> carried a real project from start to finish. Expect rough edges, and please say what broke.

## How it works

You open an empty folder in Claude Code and say **AppBuild**. It asks a short set of questions
and shows you three summaries. Each one waits for your "yes" before the next begins.

| Step | You approve |
| --- | --- |
| 1. What the software will do | A plain summary of the app: who it's for, the must-haves, what it must never do, what there is to work from (manuals, old code, test data) |
| 2. Tech stack | The tools and versions, researched and checked against each other |
| 3. The plan | Single agent or multi agent, the build order, a "done when" for every phase, and the first end-to-end test |

Every question says why it's being asked and gives an example answer. Wherever Claude can work
something out, it proposes the answer and asks "Right?".

Then it builds one of two things.

**Single agent:** an instructions file, a phased plan and a context file. You hand the
instructions to a coding agent and it builds phase by phase, stopping at every gate.

**Multi agent:** a project folder where an overseer hands out work and each module has its own
agent.

| Piece | What it's for |
| --- | --- |
| `CLAUDE.md` | One set of rules every agent reads first |
| `modules/<name>/` | Everything one module owns: its spec (the plan), its status file (what is really built) and its own rules |
| A guard | An agent can edit only its own module, and not its own spec |
| A merge check | Before every merge, lists any file a branch changed outside its module. Nothing gets in unseen |
| Commit checks | Every commit says why and how it was tested; code can't change without its status file; a changed or deleted test must say why |
| A lock | One session at a time on anything the agents share, such as the one test database |
| A copy check | Tells the overseer when an agent's copy is still running old rules |
| An encoding check | Finds byte-order marks and garbled text anywhere in the repo |
| A mailbox | Agents pass notes through files. You never carry messages between chat windows |
| The overseer's files | Its job, where everything stands, dated findings, and a handover page so each overseer session can start fresh |
| Helper agents | Short-job helpers any session can start: check a module against its spec, audit a phase with fresh eyes, look something up, write tests for one rule |
| A live guard check | Proves, in the real session on your computer, that the guard blocks an edit |
| `docs/` | The plan, the tools, the shared rules, who owns what, the resources, and why each choice was made |

## Standing rules it builds in

- Every error message a person sees can be copied, and says what happened, when and where.
- Every button, field and menu item has a hint. Every app has Help, and help is part of "done".
- Light and dark both work, and the app follows the computer's setting.
- Agents commit without asking and never push without your OK.
- Any change is new software: the whole test suite runs, never only "the part that changed".
- Before any code is built, a separate session on the strongest model reviews the plan,
  contracts and specs cold; its findings are fixed or accepted by you before the first
  "proceed".
- A phase isn't finished until its tests pass, a fresh-eyes audit and an outside audit by a
  separate session have run, someone has clicked through any screen it changed, and you say
  "proceed".

## What you need

- The Claude desktop app, with Claude Code
- Git, and Python 3 with the `python` command working
- Windows or Linux

## Install

Download or clone this repo, connect the folder to Claude, and say:

> **Read INSTALL.md and install AppBuild for me.**

Claude packs the skill's files, stores them in a private artifact in your own account, and
shows you a card to save the skill. Read `INSTALL.md` first if you want to see exactly what it
will do. Nothing is shared with anyone.

## What's in this repo

| Path | What it is |
| --- | --- |
| `skill/app-build/SKILL.md` | The skill's instructions, with blanks that the install fills in |
| `skill/app-build/references/` | The question bank, the coding standards, the manuals guide, model routing |
| `skill/app-build/assets/` | The single-agent templates and the multi-agent project template |
| `skill/app-build/scripts/scaffold.py` | Builds the multi-agent project folder. Never overwrites |
| `artifact/` | The script that packs everything into one self-checking file, and the artifact's front page |
| `docs/DESIGN.md` | Why it works the way it does |
| `INSTALL.md` | The install steps, written for Claude to follow |

## Limits worth knowing

- The guard covers Claude's edit tools. A shell command can still write anywhere in an agent's
  own copy; the merge check is what stops that reaching the main line.
- The commit checks run on each computer, and `git commit --no-verify` skips them.
- Multi agent costs more than single agent, in tokens and in your time approving things. For a
  small app, single agent is the better choice, and AppBuild will say so.
- Its tests have been run on Linux. An earlier version of the multi-agent setup has been
  used on Windows, but AppBuild's own tests have not been run there yet. Not tested on macOS.
