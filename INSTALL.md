# INSTALL.md: install AppBuild into this person's Claude

This file is written for Claude. The person asked you to read it and install AppBuild for them.
Do the steps in order. Say what you ran and what happened after each one. Stop at the first step
that fails and tell them plainly what went wrong. Don't work around a failure.

What this install does, and nothing else:

1. Packs the skill's files into one file.
2. Stores that file in a **private** artifact in the person's own Claude account.
3. Shows the person a card to save the skill.

It does not change who can see anything, does not push or commit anything, and does not touch
any folder except a work folder of your own.

## Before you start

You need three things. If one is missing, say which and stop.

- You can reach this repo's folder on the person's computer.
- You have a tool that publishes an artifact from files, and one that reads an artifact's files
  back as saved files.
- You have a way to propose a skill for the person to save.

## Step 1 — Pack the files

From the repo folder:

`python artifact/make_artifact_files.py --skill skill/app-build --out <an empty work folder>`

It makes two files there: `template.py.txt` and `index.html`. It should report how many files
it packed. Note the SHA-256 of `template.py.txt`.

## Step 2 — Check the pack before it goes anywhere

Unpack it into a second empty work folder and build a test project from it:

1. `python <work>/template.py.txt --to <work>/check` must end with "N of N files in place and
   checked, 0 problem(s)".
2. Write a small plan file:
   `{"project": "InstallCheck", "owner": "Test", "modules": [{"name": "shell"}, {"name": "jobs"}]}`
3. `python <work>/check/scripts/scaffold.py --plan <plan file> --target <work>/proj`
4. In `<work>/proj`: `python tools/setup.py`, then `python tools/run_all_tests.py`.

Every test command must pass. Report "N passed, N failed". If anything fails, stop: do not
publish a pack that fails its own tests.

## Step 3 — Publish the artifact

Publish `index.html` and `template.py.txt` as a **new** artifact titled **AppBuild template**.
A new artifact is private to the person. Do not change who can see it.

Then read `template.py.txt` back from the artifact as a saved file and check its SHA-256 is the
one from step 1. If it differs, stop and say so.

Keep the artifact's slug and its link for the next step.

## Step 4 — Ask one question

> "Do you keep a personal manuals library with a list address for me to fetch manuals from?
> Most people don't. Yes or no."

- **No** (the usual answer): the address is the word `none`.
- **Yes**: ask them for the address. It works like a password: use it only in the next step,
  and never write it into any file in this repo, a commit, or your reply.

## Step 5 — Make the skill and show the save card

Read `skill/app-build/SKILL.md`. In the text, replace:

| Blank | With |
| --- | --- |
| `__ARTIFACT_SLUG__` | the new artifact's slug |
| `__ARTIFACT_URL__` | the new artifact's link |
| `__MANUALS_ADDRESS__` | `none`, or the address from step 4 |

Do **not** save the filled-in text over the file in the repo. Propose it as a new skill named
`app-build`, with the description from the file's first lines, so the person gets a card to
save it. The skill is not installed until they save that card; say so.

## Step 6 — Tell them how to use it

> AppBuild is installed once you save the card.
> To use it: make an empty folder for a new app, open that folder in Claude Code, and say
> **AppBuild**.
> It will ask a few questions and show you three summaries to approve before it makes anything.

## Updating later

After a change to anything under `skill/app-build/` (other than `SKILL.md`): repeat steps 1 to
3, but publish to the **same** artifact, replacing `template.py.txt`. The skill itself is saved
again only when `SKILL.md` changes.
