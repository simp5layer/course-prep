---
name: module-init
description: Start the next module's 30-minute quiz-first study sprint in a course-prep folder. Picks the module from COURSE-SYLLABUS.md, builds the quiz blueprint from the harvested questions, creates and links the Obsidian note (and opens it), then starts /teach. Use when starting a module, when the user asks for the next module, or runs /course-prep:module-init [module number].
argument-hint: "[module number]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cp_state.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/find_learn.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obsidian_open.py" *), mcp__playwright
---

# Module Init

Start the next module in one command so the learner finishes it (focused concept prep plus the
quiz questions) in **about 30 minutes**. The course folder is `$PWD` (WS). If WS has no
`.course-prep/state.json` or no `COURSE-SYLLABUS.md`, tell the learner to run
`/course-prep:course-init <course URL>` first, and stop.

**Files.** Never delete, move or overwrite a file in the course folder that this plugin did not create. If something looks out of place, leave it and mention it.

Quiz rules apply throughout: never select answers, never submit, never start a new attempt on
a submitted quiz; unsubmitted quizzes get concepts only, never their answers.

## Step 1 — Pick the module

1. Read `COURSE-SYLLABUS.md`.
2. If `$ARGUMENTS` names a module number, use it. Otherwise pick the first graded module whose
   Triage is not `Done`.
3. The note is `Vault/Module <M>.md`, where M is the Coursera module number. If it already
   exists, this is a resume: run Step 4.1's `find_learn.py` to get the `learn` root, then do
   Steps 4.2 to 4.5 (link, record, syllabus, open) and go to Step 5. `/teach` resumes from the
   note's phase.

## Step 2 — Quiz blueprint (`quizzes/mod-XX-blueprint.md`, XX = two-digit M)

1. If the blueprint exists, read it and go to Step 3.
2. Read every `quizzes/raw/mod-XX*-questions.md` file (a module with two graded quizzes has
   `mod-XX-questions.md` and `mod-XX-b-questions.md`). If none exists, use
   `course-prep:quiz-harvester` (Job C) for this module's quizzes first. Give it WS's absolute
   path. The blueprint covers every quiz of the module.
3. Read the module's sources from the syllabus table. For long sources, ask
   `course-prep:source-indexer` for a module brief instead of reading everything yourself.
4. Write the blueprint from `${CLAUDE_PLUGIN_ROOT}/templates/blueprint.md`:
   - one row per question: concept or skill tested, formulas or observations involved, and the
     exact source section that covers it, flagging **lecture-only** or **cross-chapter** items.
     **No answers, no solved numbers, no answer key.**
   - the **Skip List**: source sections the quiz does not need.
   - **Lecture Frames Needed**: only items the text sources cannot explain (an equation or
     figure on a slide), with lecture and approximate time; otherwise "None".
   - the **30-minute sprint plan**: 5–7 high-leverage nodes, each naming the questions it covers.

## Step 3 — Lecture frames (only if the blueprint lists any)

Use `course-prep:lecture-ingester` Job B for each listed lecture and time. Give it WS's absolute
path and the scripts folder `${CLAUDE_PLUGIN_ROOT}/scripts`. Read the returned frames as images
and add their paths to the blueprint's `sources`.

## Step 4 — Create, link and open the note

1. Find `learn`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/find_learn.py"` prints its root (exit 1
   or 2: tell the learner to run `/plugin install learn@course-prep`, then stop).
   Create `Vault/Module <M>.md` from `<learn root>/templates/lesson.md` with:
   - `topic: "Module <M>: <Module Title>"`
   - `phase: objective`
   - `sources:` the module's source files, `quizzes/mod-XX-blueprint.md`, and any
     `quizzes/mod-XX-diagnostic.md`
   - H1 `# Module <M>: <Module Title>`
2. Link the live Obsidian mirror:
   `python3 "<learn root>/scripts/md_log.py" link --note "$PWD/Vault/Module <M>.md"`, then check
   `python3 "<learn root>/scripts/md_log.py" status` reports `"linked": true` for that note.
3. Record it for the model switch:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cp_state.py" set --workspace "$PWD" "active_note=$PWD/Vault/Module <M>.md" active_module=<M>`
4. Set the module's Obsidian Lesson column in `COURSE-SYLLABUS.md` to `[[Module <M>]]`.
5. Open it: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obsidian_open.py" --vault "$PWD/Vault" --note "$PWD/Vault/Module <M>.md"`

## Step 5 — Start the 30-minute `/teach` sprint

1. Read `${CLAUDE_PLUGIN_ROOT}/templates/lesson-rules.md`. These rules apply on top of `learn`.
2. Invoke the `learn:teach` skill for this note.
3. Enter Phase 0 straight away with a pre-drafted `> [!abstract] Objective` block (3–5
   capabilities mapped one-to-one to the blueprint, a frozen exit assessment, the Skip List as
   Out of Scope) for quick confirmation. Then probe fast, lock 5–7 nodes, and teach concisely so
   the whole module fits in about 30 minutes.

The model switches by itself: Opus 5.5 for objective, probe, plan and exit; Sonnet 5.5 while the
note's phase is `teach`.
