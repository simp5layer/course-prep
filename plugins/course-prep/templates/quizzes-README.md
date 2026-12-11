# Coursera Quiz Policy & 30-Minute Sprint Workflow

Verified on `{{COURSE_URL}}`:

- **Total assessments:** {{ASSESSMENT_SUMMARY}}
- **Passing score:** {{PASS_THRESHOLD}}
- **Attempts & timer:** {{ATTEMPT_POLICY}}
- **Feedback:** {{FEEDBACK_POLICY}}
- **Integrity boundary:** Never select any answer option, click Submit, or start a new attempt on a submitted quiz. Unsubmitted quizzes: questions only, never answers.

## Files

- `raw/mod-XX-questions.md` — every question as harvested (submitted quizzes also show your answer and whether it was right). Local only.
- `mod-XX-blueprint.md` — what each question tests, where the source covers it, the skip list, and the 5–7 node sprint plan.
- `mod-XX-diagnostic.md` — conceptual gaps from missed questions, with the patch node for each.

## Quiz-First 30-Minute Module Sprint (~20 min Prep + ~10 min Quiz)

1. **Blueprint:** `/course-prep:module-init` builds `mod-XX-blueprint.md` from `raw/`.
2. **Focused 5–7 node `/teach` sprint (~15–20 min)** anchored to the blueprint, skipping what the quiz does not need.
3. **Quiz questions (~10 min):** answer them yourself first; for a submitted quiz, then review the full explanation.
4. **Patch & update:** missed items go to `mod-XX-diagnostic.md` (`/course-prep:quiz-diagnose`, Mode C); mark the module **Done** in `COURSE-SYLLABUS.md` once it is solid.
