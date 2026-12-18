---
name: dev-from-lld
description: Story-driven replacement of the generic /dev command. Picks the next task from sprints/vN/TASKS.md, writes the named test cases first (TDD), elaborates the copied pseudo-code, saves test results and screenshots under docs/TestResults, runs the security scan, and keeps the LLD in step with the code (living LLD). Client-agnostic. Version 1.1 (25 Nov 2026; v1.0 in archive/).
---

# dev-from-lld (v1.1)

Use as `/dev`. One task per run. Do not call the generic `dev` skill; follow this file.

**Console checkpoints (mandatory).** Print a visible banner at each point so the user can see the run has crossed it: `/dev checkpoint: TASK PICKED`, `TESTS WRITTEN AND FAILING`, `TESTS PASSING (counts)`, `RESULTS SAVED (folder)`, `SECURITY SCAN PASSED`, `LLD IN STEP (version)`, `TASK CLOSED (commit)`. Use the form: a line of `=`, the text, the counts, a line of `=`.

**Decisions first.** Before coding, read the "Decisions already taken" part of the foundation document (`docs/foundation/PROJECT-FOUNDATION-v*.md`) and the Standard. Where the code or the pseudo-code disagrees with a decision (for example Prisma is the only ORM; repositories are abstract classes with only `database.ts` files importing Prisma; the failure body is `{error:{code,message,fields[]}}`), stop and ask.

**Where things live.** Sprint papers (`TASKS.md`) are in the documents project and are not committed; the code is in `source-code/backend` and `source-code/frontend`, each its own git repository. Commit in the repository that holds the code. Commands are in each repository's `README.md` (back end: `npm test`, `npm run lint`, `npm run build:all`; Postgres and Redis through `docker compose up -d`). The task names its sub-task, test cases, files and the pseudo-code it started from.

## Step 1 - Pick and read
Take the first unchecked task of the latest `<docs root>/docs/releases/R<n>/sprints/S<nn>/TASKS.md` (P0 first). When a sprint is finished, write its `WALKTHROUGH.md` in the same folder. Read the task, the pseudo-code file(s) it names, the sub-task card and the story's acceptance criteria. Announce: `Working on Task N [ST-...]`.

## Step 2 - Write the tests first
- Use the **test-case IDs** of the task. Each test has the header `@tc @story @ac @contract @subtask` and an "In plain words" line (Standard section 10).
- Tools: Jest (back end), Vitest (front end), pytest (API and contract), Playwright (end to end). Run every tool the task names (Jest and pytest for the back end; Vitest and Playwright for the front end), and the whole existing suite at the end, so nothing earlier breaks. Browser mode keeps screenshots, video and trace; API mode keeps traces only and adds no fake screenshots (no browser, no screenshot). Playwright artifacts are proof for the team: never delete or git-ignore them.
- Run them and watch them fail for the right reason.

## Step 3 - Elaborate the code
- Start from the copied pseudo-code. Replace each `// TODO:` step with code; keep the header, the class RTM block, the method tags and the dependencies.
- Set `@status elaborated` on a method when it is written and `built` when its tests pass.
- Respect the limits: one class per file, 250 lines (200 for a component), 30 per method, 4 parameters, nesting 3.
- No secret, token or password in code or in logs.

## Step 4 - Run the tests and save the results
- All tests of the task pass. Results go to `docs/TestResults/<EPIC>/<layer>/<YYYY-MM-DD>_<run>/`: report, counts, screenshots named `<TC-ID>_<step>.png`, traces, and a one-line `summary.md`. Never overwrite an earlier run and never delete saved artifacts.

## Step 5 - Security scan
Run the project's scan (static analysis and dependency audit). Fix the findings and run the tests again.

## Step 6 - Keep the LLD in step (living LLD)
If the code differs from the pseudo-code (a better design, a fix, a changed rule):
1. Update the pseudo-code file in `docs/lld/<EPIC>/pseudo-code/` and the LLD text.
2. Raise the LLD version and move the old version to `archive/`.
3. Set `@lld-synced` in every file of the story to the new version.
4. Run `create-epic-lld\scripts\check_pseudo.py` and `create-subtasks\scripts\check_subtasks.py` (both under `D:\Saurabh Verma\NewPresales\Skills\Project-Skills\`; use the full path); both must print RESULT: PASS.

A class is never added without a line in the LLD: change the LLD first.

## Step 7 - Close the task
Mark the task `[x]` with the date, a one-line note, the test counts and the result folder. Commit as `feat(<scope>): <what> [US-...][ST-...]` with the test counts and the scan result.

## Rules
- Never skip the tests-first step or the security scan.
- One task per run. A bug found elsewhere becomes a new task, not a fix.
- UI work follows Standard section 9 (UX4G first, tokens, `tw:` layout) and uses `data-testid`.
