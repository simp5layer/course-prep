---
name: course-init
description: Set up a Coursera course folder for quiz-first study with the learn plugin. Checks and installs what is needed (Playwright MCP, Obsidian, tools), maps the syllabus, finds the textbook or downloads lecture transcripts, collects every graded quiz's questions, and opens Obsidian on the course. Use when starting a Coursera course, or when the user runs /course-prep:course-init <coursera course URL>.
argument-hint: "<coursera course URL>"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cp_state.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_env.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/find_learn.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obsidian_open.py" *), Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/parse_coursera_public.py" *), mcp__playwright
---

# Course Init

Set up a clean, self-contained course folder so the learner skips re-watching settled material
and goes straight to quiz-first, probe-first lessons with `learn` (`/teach`), kept live in
Obsidian. Target: about **30 minutes per module** afterwards.

The course folder is the current working directory (`$PWD`, called WS below). The plugin's
files are under `${CLAUDE_PLUGIN_ROOT}`. Speak to the learner in plain, short sentences and keep
the plumbing quiet: they should see progress, not commands.

**Resume rule.** Every step below records itself in `.course-prep/state.json` under `setup.*`.
Read the state first (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cp_state.py" get --workspace "$PWD" setup`)
and skip every step already marked done. Running this skill again always continues where it
stopped.

**Files.** Never delete, move or overwrite a file in the course folder that this plugin did not create. If something looks out of place, leave it and mention it.

**Quiz rules (always).** Never select an answer, type into an answer field, or click Submit.
Never click Start, Retry or Resume on a quiz that already has a submission. Quizzes without a
submission: questions only, never answers; skip timed ones.

## Step 1 — State file

1. The course URL is `$ARGUMENTS`. If it is empty, use `course_url` from the state; if neither
   exists, ask the learner for the Coursera course URL and stop until they give it.
2. If WS already holds unrelated files and no `.course-prep/`, ask before continuing.
3. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cp_state.py" init --workspace "$PWD" --course-url "<url>"`

## Step 2 — Environment (`setup.env_ok`)

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_env.py" --fix` with the Bash tool's
   timeout set to 600000 (installs can take minutes), and read its JSON. If the command is cut
   off, run it again: it skips whatever is already installed.
2. **Exit 4 (manual step):** show each `manual_steps` item in plain words, with its command
   ready to paste. The Homebrew installer must be run in the **Terminal app**, not inside
   Claude Code, because it asks for the Mac password. For `/plugin install learn@course-prep`,
   tell them to run it here. Then stop: they run `/course-prep:course-init` again afterwards.
3. **Exit 3 (restart):** Playwright MCP was installed or updated, or Homebrew was added to the
   PATH. Set `setup.restart_pending=true`. If the JSON has `"new_terminal": true`, tell the
   learner: "Quit Claude Code, close this Terminal window, open a new one, go back to this
   folder, start `claude` and run `/course-prep:course-init` again." Otherwise: "Quit Claude
   Code, start it again in this folder, and run `/course-prep:course-init` again." Add that
   everything done so far is kept. Stop.
4. **Exit 0:** check that this session actually has the Playwright tools
   (`mcp__playwright__browser_navigate`). If not, treat it as exit 3. Otherwise set
   `setup.env_ok=true` and `setup.restart_pending=false`.

## Step 3 — Coursera login (`setup.login_ok`)

Use the `course-prep:quiz-harvester` agent, Job A, on `<url>/home/assignments`. Give it WS's
absolute path.
- `NEEDS_LOGIN`: tell the learner a browser window is open on Coursera's login page, ask them
  to log in there and say when done, then repeat. The browser remembers the login afterwards.
- The page offers "Enroll" instead of grades: tell the learner this Coursera account is not
  enrolled in the course (they may be logged in with another account) and stop.
- Otherwise save the Grades table it returns to `.course-prep/grades.md` and set
  `setup.login_ok=true`. Later steps read this file; if it is ever missing, run Job A again.

## Step 4 — Syllabus (`setup.syllabus`)

1. Public outline: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/parse_coursera_public.py" "<url>"`,
   saved to `.course-prep/public-syllabus.md`. (If the fetch fails, save the page with curl and
   pass `--html <file>`.)
2. `course-prep:quiz-harvester`, Job B: Course Info and readings — every textbook named
   (primary vs. supplementary, exact edition), grading, passing threshold, attempt policy.
   Save its findings to `.course-prep/course-info.md`. Later steps read this file; if it is
   ever missing, run Job B again.
3. If the program or exam the learner is studying for is unknown, ask once in one line and store
   it as `program` in the state.
4. Set `setup.syllabus=true`.

## Step 5 — Sources (`setup.sources`: `textbook`, `lectures` or `both`)

Decide from `.course-prep/course-info.md` and `.course-prep/public-syllabus.md`, checking the
textbook **count** and **exact edition** before downloading:

- **Exactly one verified open-access textbook whose edition matches the modules** (OpenStax,
  Internet Archive, LibreTexts, MIT OCW, university repositories):
  1. Download the PDF into `sources/`.
  2. Split it: `~/.course-prep/venv/bin/python "${CLAUDE_PLUGIN_ROOT}/scripts/split_pdf_chapters.py" --pdf "sources/<book>.pdf" --out-dir "sources/chapters" --prefix "<short>"`.
  3. Spot-check one chapter file for clean text (not garbled OCR).
  4. `course-prep:source-indexer`: map chapters to modules.
- **Otherwise** (no textbook, a paid one, several, or a mismatched edition): for each module in
  order, `course-prep:lecture-ingester` Job A (transcripts and slides only) into
  `sources/lectures/mod-XX/`, then `course-prep:source-indexer` to map lectures to modules.
  Tell the learner why lectures are the source.
- **Both** when a textbook covers some modules and not others: lectures for the uncovered ones.

Give every agent WS's absolute path and the plugin scripts folder `${CLAUDE_PLUGIN_ROOT}/scripts`.
Run Playwright agents one at a time (they share one browser profile).

## Step 6 — Harvest every graded quiz (`setup.quizzes`)

`course-prep:quiz-harvester`, Job C, with every graded quiz URL from `.course-prep/grades.md`
and its module number, about four quizzes per agent call. Each writes `quizzes/raw/mod-XX-questions.md`.
Check every expected file exists; re-run any that are missing.

## Step 7 — Scaffold the folder (`setup.scaffolded`)

From `${CLAUDE_PLUGIN_ROOT}/templates/`, filling every `{{...}}` from `.course-prep/grades.md`,
`.course-prep/course-info.md`, `.course-prep/public-syllabus.md` and Steps 5–6:

1. `COURSE-SYLLABUS.md` — program context, verified grading and attempt policy, textbook or
   lecture sources, and the full table: Mod · Module Title · Local Source Files · Graded
   Assessment (due) · Triage (`[ ]`) · Score (from the Grades page) · Obsidian Lesson.
2. `CLAUDE.md` from `WORKSPACE-CLAUDE.md`.
3. `quizzes/README.md` from `quizzes-README.md`.
4. `.claude/settings.json` from `workspace-settings.json` (merge into an existing file, keeping
   its other keys).
5. `Vault/Course Home.md` from `Course-Home.md`, with one `[[Module N]]` line per graded module.
6. Point `learn` at this vault: find it with
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/find_learn.py"`, then
   `python3 "<learn root>/scripts/md_log.py" config --vault "$PWD/Vault" --notes-dir .`
7. Set `setup.scaffolded=true`.

## Step 8 — Open Obsidian (`setup.obsidian`)

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obsidian_open.py" --vault "$PWD/Vault" --note "$PWD/Vault/Course Home.md"`
Obsidian opens the course in its own window. Set `setup.obsidian=true`.

## Step 9 — Hand off

Summarise in a few lines: sources used, quizzes harvested, where things are. Then say that
`/course-prep:module-init` starts the first unfinished module (about 30 minutes), and start it
now unless the learner wants to stop here.
