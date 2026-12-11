---
course: "{{COURSE_TITLE}}"
provider: "{{PROVIDER}}"
program: "{{PROGRAM_NAME}}"
course_url: "{{COURSE_URL}}"
grading: "{{GRADING_SUMMARY}}"
primary_textbook: "{{PRIMARY_TEXTBOOK}}"
supplementary_textbook: "{{SUPPLEMENTARY_TEXTBOOK}}"
status: ready
---

# {{COURSE_TITLE}} — Course Syllabus & Study Tracker

> [!abstract] Program & Exam Context
> - **Program:** {{PROGRAM_NAME}}
> - **Goal:** Pass all graded assessments ({{PASS_THRESHOLD}}) AND build derivable mastery for the real-life exam.
> - **Grading & Attempt Policy:** {{GRADING_DETAILS}}

---

## Primary & Supplementary References

1. **Primary Textbook / Notes (Local):** `sources/` (split chapters in `sources/chapters/`, lecture transcripts in `sources/lectures/`)
2. **Optional Supplement:** {{SUPPLEMENTARY_TEXTBOOK}}

---

## Module, Source & Quiz Map

| Mod | Module Title | Local Source Files | Graded Assessment (Due) | Triage | Score | Obsidian Lesson |
| :-: | :--- | :--- | :--- | :---: | :---: | :--- |
| 1 | ... | ... | ... | `[ ]` | — | |

---

## Workspace Layout

```text
.
├── CLAUDE.md              # Course rules, loaded by every Claude Code session here
├── COURSE-SYLLABUS.md     # This tracker & module-to-source map
├── .claude/settings.json  # Opus 5.5 + high effort for this folder
├── .course-prep/          # Setup progress, active lesson, model-switch on/off
├── sources/
│   ├── chapters/          # Extracted per-chapter markdown files (when a textbook is used)
│   └── lectures/mod-XX/   # Lecture transcripts, slides, frames
├── quizzes/
│   ├── raw/               # Harvested quiz questions (local only)
│   ├── mod-XX-blueprint.md
│   └── mod-XX-diagnostic.md
└── Vault/                 # Obsidian vault (Course Home.md, Module 1.md, ...)
```
