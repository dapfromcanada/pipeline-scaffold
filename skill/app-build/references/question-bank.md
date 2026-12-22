# AppBuild question bank

Three steps. Each step ends with a summary the user approves before the next step starts:

1. **What the software will do**
2. **Tech stack**
3. **The plan**

## How to ask

- **Every question is a real question** the user can answer in a few words. No remarks that
  sound like questions. Never comment on how big or small the project is.
- **Say why, and give an example.** After each question add one short "Why" and one "Example",
  as written below. A question the user doesn't understand is the question's fault.
- **Propose, don't quiz.** Wherever you can work the answer out from what you already know,
  say what you think and ask "Right?" That costs the user one word, not a paragraph.
- **Two or three related questions at a time.** One at a time only when the answer decides the
  next question.
- **Skip what you already know.** If the conversation or the folder already answers it, confirm
  it in the summary. Don't ask again.
- **"I'm not sure" is a fine answer.** Help reason it out, or record it as open. Never guess.
- **Save as you go.** After each group, add the answers to `docs/ANSWERS.md` in the project
  folder, in the user's own words. A long session forgets; the file doesn't.
- If an answer is vague, ask one short follow-up. If two answers disagree, sort it out before
  moving on.

Questions marked **(needed)** must be answered before the step's summary. The rest can be
skipped with "skip".

---

# Step 1 — What the software will do

## 1A. What it is

1. **(needed) In one sentence, what does it do?**
   Why: everything else hangs off this. Example: "It opens any common file and shows it in a tab."
2. **(needed) Who is it for, and what problem does it fix for them?**
   Why: so features can be judged against a real person. Example: "Field techs who get sent
   files they can't open on the truck laptop."

Do not ask the project's name when the user opened or named a folder: the folder's name is the
project's name. Do not ask who the owner is: read `git config user.name` and confirm it in the
summary. Only if none is set, ask "What name should the agents use for you?"

## 1B. The first version

3. **(needed) What are the must-haves for the first version? Three to seven things.**
   Why: this is what "done" means for version one. Example: "Browse for a file; show PDFs; show
   spreadsheets; never change the file."
4. **(needed) How will you know it works?**
   Why: this becomes the first test. Example: "I open ten sample files and each shows correctly."
5. **(needed) What must it never do, or not do yet?**
   Why: stops extras creeping in, and names the dangerous things. Example: "It never edits or
   saves over the original file. No printing in version one."

## 1C. The people using it

6. **(needed) Who uses it: people who aren't technical, technical people, or a mix?**
   Why: decides how plain the screens and messages must be. Example: "Not technical. Shop floor."
7. **Name three to five things a person does with it, start to finish.**
   Why: these become the user stories and the screens. Example: "Picks a file, sees it, copies a
   value out, closes it."

## 1D. What kind of app

8. **(needed) What kind of app is it?** Offer the list: a desktop window app, a web app, a
   command-line tool, a service that runs in the background, a phone app, something on a device,
   a library for other programs, a data or image pipeline.
   Why: each kind has its own standards and its own questions. Example: "Desktop window app."

   Then read the matching standards file and ask the questions it calls for:
   - desktop window app → `gui-coding-standards.md`: how the layout is built, and every part of
     a screen that is made on the fly (cards, rows, list items)
   - web app → `web-app-standards.md`: how pages are made, whether people sign in, which pages
     exist, anything that updates live
   - command-line tool, API or service → `cli-api-standards.md`: the commands, the endpoints,
     what starts it and how long it runs
   - anything else → ask what limits the platform sets (devices, versions, working offline)
9. **What are the main screens, pages or commands?**
   Why: the plan is built around these. Example: "One main window with a tab per file type."

## 1E. Data, devices and manuals

10. **What does it keep or store, and are there rules about it?**
    Why: storage decides a lot of the stack. Example: "Nothing. It only reads files."
11. **Do different people get different rights?** If no, record "no roles".
    Why: roles are expensive to add later. Example: "No. One user."
12. **(needed) Does it talk to anything else: hardware, a device, a camera, another program, a
    file format from a vendor, an online service?**
    Why: this is where manuals and limits come from. Example: "Reads the log files from our GPS units."

    If the answer names hardware, a vendor's kit or a vendor's file format, **stop the questions
    and read `manuals-library.md` now**. Work out which manuals are needed yourself and say so:
    "For the GPS log files I think this needs the unit's log format manual, for the field layouts.
    Right?" Ask which model or firmware version it targets. If a needed manual is missing,
    say exactly which one and why, and wait until the user has added it. Never go on with a
    gap nobody wrote down.
## 1F. What you already have to work from

Ask all three, every time, for single agent and multi agent alike. These files are the
difference between an agent that knows and an agent that guesses. Don't make the user type
long lists: if they name a folder, look in it yourself and say what you found.

13. **(needed) Do you have manuals, datasheets, drawings or standards for anything this
    touches? Where are they?**
    Why: an agent without the manual guesses at how the device or file format works. Example:
    "The camera manual is a PDF in D:\Docs\Camera. The log format spec is in the manuals library."
    A manual that is only a PDF goes into the manuals library first (see `manuals-library.md`),
    because agents read the converted version, not the PDF. Say which ones need that.
14a. **Is there existing code, an older version, or a script that already does part of this?**
    Why: it shows what "right" looked like, and what not to repeat. Example: "Old script in
    D:\Tools\reader. It works but freezes on big files."
14b. **(needed) Do you have sample or test files to try it on? Where are they, roughly how big,
    and for which of them do you know the right answer? Is any of it data that must never be
    changed?**
    Why: the first test is built from these, and agents must work on copies. Example: "Ten
    files in D:\Samples, about 2 GB. I know the right totals for three of them. The raw
    recordings on the shared drive must never be touched."
    If there is none yet, say what small set would be needed and ask who will make it.

## Summary 1 — "What the software will do"

Show, in plain words and short lines: what it is and who it's for; the must-haves; what it must
never do; who uses it; the kind of app and its main screens; what it stores; what it talks to;
the manuals found or still missing; **what there is to work from** (manuals and documents,
existing code, test and sample data: where each one is, which is the one to trust, what must
never be touched, what is missing); the owner's name; anything still open.

Ask: **"Is this the app you want? Change anything before I look at the tools?"** Wait for yes.

---

# Step 2 — Tech stack

14. **(needed) Which computers will it run on?** Offer the list: Windows 11 PC, Ubuntu desktop,
    Ubuntu server, Raspberry Pi, a microcontroller, an Android phone, a browser, a PC with an
    NVIDIA graphics card. If a graphics card: ask which CUDA version, because it limits the
    rest.
    Why: tools that don't run there are out. Example: "Windows 11 and Ubuntu desktop."
15. **Does it handle anything sensitive (personal details, passwords, payments), does anyone
    sign in, and where can it be reached from: this computer only, the local network, or the
    internet?** Read `security-standards.md` unless it is an offline tool with nothing sensitive.
    Why: these three answers set the security work. Example: "Nothing sensitive, no sign-in,
    this computer only."
16. **Are there tools you already want to use, or should I recommend them? Anything you care
    about most: simple, fast, few add-ons?**
    Why: your habits beat my defaults. Example: "Python with uv, like my other apps. Keep it
    simple."
17. **Automated tests: yes, unless you say no. Any test tool you prefer?**
    Why: tests planned now cost little; added later they cost a lot. Example: "Yes. pytest."

## Research before the summary

Do this yourself; don't ask the user to.

1. Look up the current stable version of every tool. Don't trust memory for version numbers.
   Check two sources where you can.
2. Check each tool runs on the computers from question 14, and that the tools work **with each
   other**, not only one by one.
3. Note anything out of date or with a better modern replacement, and any known trouble with AI
   coding tools.
4. Check the manuals from step 1: a device's kit or firmware may rule a tool in or out.
5. Note how well kept each main add-on is (known security holes, last release).

## Summary 2 — "Tech stack"

A short table: each tool, its version, what it is for, and why it fits. Below it: anything to
watch out for, and what you checked ("installs and imports on Windows 11 with Python 3.13").
Mark each claim [measured], [confirmed] or [inference].

Ask: **"Are these the tools? Swap anything?"** Wait for yes.

---

# Step 3 — The plan

18. **(needed) Single agent or multi agent?** Always give your suggestion and the reason:
    "This is five pieces that can each be built and tested alone. I'd suggest multi agent.
    Single or multi?" or "This is one piece. I'd suggest single agent." Skip the question if the
    user already said which.
    Be straight about it: multi agent costs more, in tokens and in the user's time approving
    things. Suggest it only when the pieces really can be built and tested apart and there is
    enough work to be worth it. Never lean toward multi because it is there. The user decides;
    after the first two summaries they usually have a good idea themselves.
    Why: it decides what gets built: one spec for one agent, or a project with an overseer and
    one agent per module.

## If multi agent

19. **(needed) The modules.** Propose the split from step 1 and ask for changes: "I'd split it
    into these modules: shell (the main window), pdf, tables, images. Change anything?" A piece
    that ties the others together (a main window, a controller) is a module like any other.
    Names are lowercase with underscores.
    Why: one agent per module only works when each can be built and tested without the others.
    If the list ends up with one module, ask: "This has one module. A single agent could build
    it. Do you still want the multi-agent setup? Yes or no."
20. **(needed) What do the modules share, and which one owns each shared thing?** Propose it:
    "The shell owns the list of file types and the way a viewer plugs in. Right?"
    Why: most bugs between modules come from something shared that nobody clearly owns.
21. **(needed) What are the two or three worst things this project could do wrong?**
    Why: these go at the top of every agent's rules, and the first test is built to catch them.
    Example: "Change the user's file. Freeze. Open a file in the wrong viewer."
22. **Is the test data from question 14b too big for Git?** Work it out from the size you were
    given and propose: "2 GB is too big for Git. I'd keep it in a test area outside the project
    and copy from there. Where should that be?" It stays outside the project; only its place
    is written down.
    Why: agents test on copies, never on the real thing. Example: "D:\TestArea."
23. **(needed) The build order.** Propose it: "Shell first with stand-in viewers, then the
    viewers in any order. Right?"
    Why: a module can't be tested before the ones it leans on exist, even as stand-ins.
24. **(needed) The first end-to-end test.** Propose the smallest run that proves the pieces
    connect, with every module still a stand-in, and say what the known right answer is and
    where it comes from. Ask "Right?"
    Why: the whole project runs from day one, and each module grows inside a test that already
    passes.

## If single agent

19s. **(needed) What are the two or three worst things it could do wrong?** (as 21)
20s. **(needed) The build order.** Propose the phases and ask "Right?"
21s. **Is the test data from question 14b too big for Git?** (as 22)

## Either way

25. **Any rules of yours that every agent must follow?**
    Why: they go into the rules in your words. Example: "Any change is new software and gets the
    full retest."
25b. **Who may see or change what, and what must a person approve?** Ask only what applies.
    If step 1 named more than one kind of user: "Can a <kind> see <the thing the other kind
    owns>? Yes or no." for each pair that matters. If AI agents or automatic jobs will act
    inside the finished app: "Which of these must a person approve before it happens: <the
    actions that touch money, customers, schedules or anything that can't be undone>?"
    Propose the list; the user corrects it.
    Why: on a real project these two were left vague, and an outside audit later found a role
    reading what it shouldn't and an agent able to do what only a person should. Each answer
    becomes a dated row in the decisions (`{{DECISION_ROWS}}`, worded "A <kind> may not see
    ..." or "A person must approve ..."), and `docs/CONTRACTS.md` section 6 says each one is
    enforced where the data lives and has a test.
    Example: "A technician sees only their own hours. A person must approve every invoice."
26. **Will it go on GitHub, and under which account?** Record it only. Never create a repo or
    push.

## Summary 3 — "The plan"

Show: single or multi; for multi, the modules with one line each and who owns what is shared;
the worst bugs; the phases in order, each with what gets built and a "done when" that can be
checked; the gate between phases (all tests run, results reported, wait for "proceed"; for
multi, a fresh-eyes audit by a helper agent runs first, then an outside audit by a separate
session, then a click-through test of anything a person sees, and every finding is fixed or
accepted by the owner); for multi, the plan review before any code (once the specs are
written, a separate session on the strongest model reads the plan, contracts and specs cold,
and its findings are fixed or accepted before the first "proceed"); the first end-to-end test
and its known right answer; anything still open.

Before showing it, check silently: does a shared thing have no owner? Are two modules really
one? Does a module depend on one built later? Does every "done when" name something that can be
run or seen?

Ask: **"Is this the plan? Any changes before I make the files?"** Wait for yes. Nothing but
`docs/ANSWERS.md` is written to the project folder before this yes.
