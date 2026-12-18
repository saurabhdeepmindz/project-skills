---
name: prd-from-lld
description: Story-driven replacement of the generic /prd command for projects that follow FRD -> EPICS -> STORIES -> LLD -> SUB-TASKS. Takes one story ID, copies that story's pseudo-code from the LLD folder into the source repository (only /prd copies), and writes the sprint PRD and TASKS from the sub-task document. Client-agnostic. Version 1.2 (25 Nov 2026; v1.0 and v1.1 in archive/).
---

# prd-from-lld (v1.2)

Use as `/prd <STORY-ID>` (for example `/prd US-ADM01-017`). The generic `/prd` asks questions and invents tasks. Here the answers already exist in the story, the LLD and the sub-task document, so **ask only for what is missing**.

## Step 1 - Gather (read only)
1. `stories.json` for the story: goal, acceptance criteria, contracts, test cases.
2. The latest LLD file for the epic: the slice for the story, the section 6.0 foundation list, the dependencies section and the build order.
3. `docs/subtasks/<EPIC>/SUBTASKS-<STORY>-vX.Y.md`: the cards and the work order.
4. The earlier sprints and releases: `docs/TestResults/<EPIC>/INDEX.md` and every `RELEASE.md`. They give the list of test cases that must still pass (the "tests carried forward").
5. The source repository: which foundation sub-tasks are already done. A foundation built before any TASKS file existed is recorded in `RELEASE.md` as "Foundation: built, commit <hash>, results in docs/TestResults/<EPIC>/foundation-<date>" and counts as done. Otherwise look for their tasks or `@status built`.

## Step 2 - Stop if a prerequisite is missing
If a foundation sub-task that the story's tests need is not done, say which, and offer to put it first in the sprint. Never invent a stand-in that the LLD does not name.

## Step 3 - Copy the pseudo-code (only /prd does this)
Scripts are in `D:\Saurabh Verma\NewPresales\Skills\Project-Skills\create-epic-lld\scripts\` (use the full path).
The script copies EVERY file of the story to the one `--target` it is given; it does not know which repository a file belongs to. So run it only for the repository the story's files belong to (paths under `libs/`, `apps/`, `tests/api` go to `source-code/backend`; `src/`, `tests/unit`, `tests/e2e` go to `source-code/frontend`). For a story that has both, run it once per target and delete nothing by hand: ask the user to confirm the split first. Never run it on a repository the story does not touch.
```
python <full path>\copy_pseudo.py --docs-root <project docs root> --lld-dir docs/lld/<EPIC> --story <STORY-ID> --target <source repository root, for example source-code/backend or source-code/frontend> [--dry-run]
```
- Run `--dry-run` first and show the file list.
- Existing files are never overwritten. A difference is shown and the result is REVIEW: stop and ask.
- **Console checkpoint (mandatory).** After the real copy the script prints a banner `/prd checkpoint: PSEUDO-CODE COPIED INTO THE SOURCE REPOSITORY` with the counts. Show it to the user and state "Checkpoint passed: pseudo-code is now in <repo>" before going on. Say clearly if it was only a dry run. Print a second banner `/prd checkpoint: SPRINT FILES WRITTEN` after Step 4 and a third `/prd checkpoint: HAND OVER` after Step 5.
- If the story brings a type that the foundation holds as a local stand-in (for example a local session-user type), the first task in TASKS.md replaces the stand-in with the copied file and updates every import.
- The script sets `@lld-synced` to the latest LLD version and logs to `<repo>/docs/pseudo-copy-log.csv`.

## Step 4 - Find or make the release and the sprint, then write the sprint files
Releases and sprints live **in the documents project**, not in the source repositories:
```
<docs root>/docs/releases/
  R1/
    RELEASE.md                 scope (stories), its sprints, client UAT, go / no-go
    sprints/S01/PRD.md  TASKS.md  WALKTHROUGH.md
    sprints/S02/...
  R2/ ...
```
- Sprint numbers run on across the project (S01, S02, S03 ...) so they match the plan. A release holds **2 sprints** (default; change only if the user says so), followed by the client's UAT week.
- If there is no release folder, or the latest release already has 2 sprints, make the next release (`R<n>`) with a `RELEASE.md`. Otherwise add the next sprint to the latest release. State which one you chose and why; change it if the user says so.
- Add the story to `RELEASE.md` (story, sub-tasks, sprint) and a "Regression gate" row (blank until the release closes). Dates are filled at sprint planning, not guessed.
- Test results live with the sprint and the release (`docs/releases/R<n>/sprints/S<nn>/test-results/` and `docs/releases/R<n>/test-results/`); `docs/TestResults/<EPIC>/INDEX.md` is only the map. Add the new sprint to the index.

`.../sprints/S<nn>/PRD.md`: overview (the story goal), goals (the acceptance criteria), the user story, architecture (the LLD slice and its diagram, linked not redrawn), out of scope (other stories), dependencies (foundation sub-tasks, TBD-Future ports and their stand-ins), and **tests carried forward**: a table of the earlier sprints (sprint, story, test-case IDs, where they run) taken from `INDEX.md`, with the count that must stay green.

Make the folder `sprints/S<nn>/test-results/` (with `jest/`, `pytest/`, `e2e/` when the sprint has a front end, and `regression/`) so results are saved with the sprint. Results of journeys that span sprints go to `docs/releases/R<n>/test-results/e2e/`.

`.../sprints/S<nn>/TASKS.md`: one task per sub-task, in the work order of the sub-task document. If a sub-task is larger than about 10 minutes of agent work, split it into numbered steps under the same sub-task ID. Write each task as:
```
- [ ] Task N: <what> (P0)  [ST-<id>]
  - Story / criterion: <US-...> / <AC-...>
  - Tests first: <TC-IDs and test file>
  - Files: <paths in the source repository>
  - Pseudo-code: <path of the pseudo-code it started from>
  - Acceptance: <the sub-task's "Done when">
```
Test tasks come first within each sub-task. Saving results and the security scan are part of every task's acceptance.

**Regression tasks (mandatory in every sprint).**
- **Task 0 - Baseline (first task).** Before any new code, run every test of all earlier sprints and releases (the whole Jest, pytest and, when the front end exists, Vitest and Playwright suites) and save the run to `sprints/S<nn>/test-results/regression/<date>_baseline/`. It must be green. If it is not, the sprint stops and the failure is reported; never change an earlier test to make it pass without telling the user.
- **Last task - Regression and close.** Re-run the same set plus the new tests, save to `.../regression/<date>_closing/`, and compare with the baseline: the earlier test cases must all still pass and none may be newly skipped. Write `test-results/summary.md` for the sprint.
- **Release gate.** The sprint that closes a release adds one more task: run the regression of ALL earlier releases and of this release's sprints, save to `docs/releases/R<n>/test-results/regression/<date>_release/`, and write the result into `RELEASE.md` (go / no-go). A failure blocks the client UAT week until it is fixed or the user accepts it in writing.
- A skipped case must name the later story that owns it (for example the pytest cases of a story not yet built). Any other skip is a failure.

## Step 5 - Hand over
Print: files copied, tasks written, the first task for `/dev`. Do not start coding.

## Rules
- `check_pseudo.py` must print PASS before the sprint files are written.
- Never copy the pseudo-code of a story that is not in the sprint.
- One story per `/prd` run unless the user lists several.
- Every TASKS file starts with the baseline task and ends with the regression task; a sprint without them is incomplete.
