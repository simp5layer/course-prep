---
name: quiz-diagnose
description: Read a Coursera quiz safely for a course-prep folder — check its rules before an attempt, build a quiz concept blueprint, or turn graded feedback into a gap diagnostic that drives a short patch lesson. Use when preparing for a module quiz, reviewing missed questions, or when the user runs /course-prep:quiz-diagnose [module number].
argument-hint: "[module number] [A|B|C]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cp_state.py" *), mcp__playwright
---

# Quiz Diagnose

Bridge Coursera assessments and `learn` (`/teach`) so each module finishes in **about 30
minutes** without wasting time on untested material or breaking academic integrity. The course
folder is `$PWD`. All Coursera reading goes through the `course-prep:quiz-harvester` agent; give
it the folder's absolute path.

## Strict Safety Rules

- **Never select answers, click Submit, or dump an answer key.**
- **Never click Start, Retry or Resume** on a quiz that already has a submission.
- **Unsubmitted quiz:** read question prompts only, then leave without selecting anything. Teach
  the principles so the learner solves every question independently. Never solve it live.
- **One module at a time. Never open a timed quiz** without warning the learner first.
- **Never get past a login wall or CAPTCHA** yourself: ask the learner to log in.

Pick the mode from `$ARGUMENTS`, or from what the learner asked.

## Mode A — Pre-attempt policy check

1. `course-prep:quiz-harvester` on the quiz's overview URL (from `COURSE-SYLLABUS.md`).
2. Record passing threshold, attempt limit (e.g. `3 attempts / 8h`), highest vs. latest grade
   kept, countdown timer, and feedback visibility.
3. Update `quizzes/README.md` if anything differs from the course default.

## Mode B — Quiz concept blueprint

1. Read every `quizzes/raw/mod-XX*-questions.md` for the module. Only if none exists, harvest
   (Job C).
2. Map each question to the module's sources and write `quizzes/mod-XX-blueprint.md` from
   `${CLAUDE_PLUGIN_ROOT}/templates/blueprint.md`: per-question concept inventory (**zero answers,
   zero solved numbers**), source and gap mapping (flag lecture-only or cross-chapter items),
   Skip List, Lecture Frames Needed, and a 5–7 node 30-minute sprint plan.
3. Hand off to `/course-prep:module-init <M>`.

## Mode C — Post-attempt gap extraction

1. Use the harvested results in `quizzes/raw/mod-XX*-questions.md` (your answer and
   correct/incorrect per question). Re-harvest (Job C) only if the learner made a newer attempt,
   or ingest feedback the learner pastes.
2. For each missed or guessed question, write a **conceptual** entry (not an answer dump) into
   `quizzes/mod-XX-diagnostic.md`, or ask `course-prep:source-indexer` to format them:
   - **Topic and matching source file** (e.g. `sources/chapters/...md` or
     `sources/lectures/mod-XX/NN-....txt`)
   - **Concept or skill tested**
   - **Observed error or gap pattern** (misconception, sign or unit slip, missing derivation)
   - **Surgical patch node** to teach and verify
3. Update the module's Score column in `COURSE-SYLLABUS.md`.
4. Add the diagnostic to the `sources:` of `Vault/Module <M>.md`, then run
   `/course-prep:module-init <M>`: it re-links the note for the live Obsidian mirror and the
   model switch, and resumes `/teach` there. Patch only the diagnosed gaps, verify transfer on
   fresh questions, then let the learner retake cleanly if they want a higher grade.
