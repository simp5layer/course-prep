# course-prep

Quiz-first Coursera study for Claude Code. Give it a Coursera course and it:

- maps the syllabus and finds the course's textbook, or downloads the lecture transcripts when
  there is no single matching textbook;
- reads every graded quiz and writes its questions to your course folder;
- teaches each module in a focused **~30-minute sprint** with the
  [`learn`](https://github.com/simp5layer/learn) tutor (5–7 key ideas, skipping what the quiz
  doesn't need), kept live in an Obsidian note that opens by itself;
- switches models by itself: **Opus 5.5** for planning and checking, **Sonnet 5.5** for the
  teaching itself, both at high effort.

## Requirements

- macOS on an Apple Silicon Mac
- Claude Code **2.1.309 or later**, on a plan that includes Opus 5.5
- A Coursera account enrolled in the course

Everything else (Playwright, Obsidian, ffmpeg, poppler, a private Python for PDF splitting) is
checked and installed by the first command. If Homebrew is missing, Claude shows you one
command to paste into the **Terminal app** (it asks for your Mac password), then you run the
first command again.

## Install

In Claude Code:

```text
/plugin marketplace add simp5layer/course-prep
/plugin install course-prep@course-prep
```

This also installs `learn`. Then quit Claude Code and start it again.

## First run (once per course)

```bash
mkdir -p ~/Courses/chemistry && cd ~/Courses/chemistry
claude
```

```text
/course-prep:course-init https://www.coursera.org/learn/general-chemistry
```

1. If Playwright had to be installed, Claude asks you to restart Claude Code once. Start it
   again in the same folder and run the same command: it continues where it stopped.
2. A browser window opens on Coursera. Log in there once; it remembers you.
3. Claude builds the course folder, collects the quiz questions, and opens Obsidian on the
   course's home note. Then it offers to start the first module.

Use one folder per course.

## Every day

- `/course-prep:module-init` — start the next module (or `/course-prep:module-init 5` for a
  specific one). The module's note opens in Obsidian and fills in as you go.
- `/course-prep:quiz-diagnose` — check a quiz's rules, rebuild a blueprint, or turn missed
  questions into a short patch lesson.

## Model switching

A small mod reads the lesson note's `phase:`. While it is `teach`, requests go to Sonnet 5.5;
in every other phase (objective, probe, plan, exit) and during setup they go to Opus 5.5. It
only acts inside a course-prep folder, and helper agents choose their own model (Sonnet). The
switch happens only when the phase changes, so the prompt cache is rarely thrown away.

To turn it off for a course, set `"router": false` in `.course-prep/state.json`, or start
Claude Code with `COURSE_PREP_ROUTER=off`.

## Quiz rules

course-prep never selects an answer, never types into an answer box, never clicks Submit, and
never starts a new attempt on a quiz you have already submitted. For a quiz you have not
submitted yet it records the questions only and teaches the ideas, never the answers. For a
submitted quiz, a lesson can end with its real questions: you answer first, then get the full
explanation.

Quiz text and course material stay in your course folder. Nothing is uploaded anywhere.

## What a course folder looks like

```text
CLAUDE.md                 course rules, loaded every session
COURSE-SYLLABUS.md        module tracker
.claude/settings.json     Opus 5.5, high effort
.course-prep/state.json   setup progress, active lesson, model switch on/off
sources/chapters/         textbook chapters (when a textbook is used)
sources/lectures/mod-XX/  transcripts, slides, frames
quizzes/raw/              harvested questions
quizzes/mod-XX-*.md       blueprints and diagnostics
Vault/                    the Obsidian vault: Course Home.md, Module N.md
```

## License

MIT
