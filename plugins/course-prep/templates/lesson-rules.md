# course-prep lesson rules (hand these to `/teach` with the module note)

These add to the `learn` plugin's teach skill. Where they are stricter, they win.

1. **Budget:** about 30 minutes for the whole module: ~15–20 minutes of teaching, ~10 minutes on
   quiz questions. Say so in the Objective block.
2. **Phase 0 (objective):** pre-draft a `> [!abstract] Objective` block: 3–5 capabilities mapped
   one-to-one to `quizzes/mod-XX-blueprint.md`, a frozen exit assessment, and the blueprint's
   **Skip List** as Out of Scope. Ask for a quick confirmation, not a rewrite.
3. **Probe fast**, then lock a dependency map of **5–7 high-leverage nodes, no more**.
4. **Sources:** the note's `sources:` frontmatter lists the module's `sources/chapters/*.md` or
   `sources/lectures/mod-XX/*.txt` files, `quizzes/mod-XX-blueprint.md`, and any
   `quizzes/mod-XX-diagnostic.md`. Teach from those first; check anything uncertain with the
   `researcher` agent.
5. **Figures and equations from lectures:** if the blueprint flags one, ask the
   `course-prep:lecture-ingester` agent for that lecture's frames and read the images.
6. **Ending:**
   - **Submitted quiz:** close with the real quiz questions from `quizzes/raw/mod-XX-questions.md`.
     The learner answers each one first; then give the full explanation, tied back to the nodes.
   - **Unsubmitted quiz:** teach the concepts only. Never work through its actual questions or
     give its answers.
7. When the exit assessment passes, set the module's Triage to `Done` in `COURSE-SYLLABUS.md`.
