# {{COURSE_TITLE}} Workspace — Study Rules

This folder is dedicated to **{{COURSE_TITLE}}** (`{{COURSE_URL}}`) for **{{PROGRAM_NAME}}**.
- **Passing Requirement:** {{GRADING_SUMMARY}} + real-life exam readiness.

## Primary Sources in This Workspace

- **`COURSE-SYLLABUS.md`** — Master tracker mapping every module and graded assessment to exact local source files. Keep it updated as modules are triaged, taught, and passed.
- **`sources/chapters/`** — Extracted primary textbook/reference chapters, when the course has a verified open textbook.
- **`sources/lectures/mod-XX/`** — Lecture transcripts and slides (and, rarely, a video with still frames). The primary source when the course has no single matching textbook.
- **`quizzes/`** — `raw/` holds each quiz's harvested questions; `mod-XX-blueprint.md` maps what each quiz tests; `mod-XX-diagnostic.md` holds post-attempt gaps.
- **`Vault/`** — Obsidian vault for this course (`Course Home.md`, `Module 1.md`, `Module 2.md`, ...). course-prep opens it automatically.

## Learning & Tutoring Workflow (Quiz-First 30-Minute Module Sprint)

1. **One-Command Module Start (`/course-prep:module-init`):** Detects the next module, builds `quizzes/mod-XX-blueprint.md` from `quizzes/raw/`, creates and links `Vault/Module N.md`, opens it in Obsidian, and starts `/teach`.
2. **Target ~30 Minutes Per Module:** ~15–20 min focused concept prep + ~10 min on the quiz questions. Explicitly **skip** textbook/lecture material not needed for the quiz.
3. **Tight, Quiz-Aligned `/teach` Loop:** Keep dependency maps compact (**5–7 high-leverage nodes max**), citing both `sources/...` and `quizzes/mod-XX-blueprint.md` in the note's `sources:` frontmatter.
4. **Post-Attempt Patch & Sync:** For missed items, log conceptual gaps in `quizzes/mod-XX-diagnostic.md` (`/course-prep:quiz-diagnose`, Mode C), patch only those gaps, and keep `COURSE-SYLLABUS.md` synced.

## Rules

1. **Quiz-first backwards design.** Always start from the module's blueprint. Summarise tightly and skip anything the quiz does not need.
2. **Quiz integrity.** Never select an answer, type into an answer field, or click Submit. Never click Start, Retry or Resume on a quiz that already has a submission. For a quiz with no submission yet: record questions only, teach the concepts, never write its answers. For an already submitted quiz, the lesson may end with the real questions: the learner answers first, then gets the full explanation.
3. **Verify sources before downloading.** Check Course Info for primary vs. supplementary texts and exact edition/chapter alignment. When a quiz tests lecture-only material, use that module's lecture transcript; download a video only for a specific equation or figure.
4. **Automatic model switching.** Opus 5.5 handles objective, probe, plan and exit; Sonnet 5.5 handles teach; both at high effort. Routine reading goes to the `source-indexer`, `quiz-harvester` and `lecture-ingester` agents (Sonnet). To turn the switching off, set `"router": false` in `.course-prep/state.json`.
5. **Hand off cleanly to `learn`.** Every module note lives in `Vault/`, is linked with `md_log.py link --note`, and lists both its sources and its blueprint in `sources:`. Keep `COURSE-SYLLABUS.md` in sync as modules are triaged and passed.
