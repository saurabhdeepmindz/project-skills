---
name: prd-from-lld
description: Story-driven replacement of the generic /prd command for projects that follow FRD -> EPICS -> STORIES -> LLD -> SUB-TASKS. Takes one story ID, copies that story's pseudo-code from the LLD folder into the source repository (only /prd copies), and writes the sprint PRD and TASKS from the sub-task document. Client-agnostic. Version 1.0 (pilot, 25 Nov 2026).
---

# prd-from-lld (v1.0)

Use as `/prd <STORY-ID>` (for example `/prd US-ADM01-017`). The generic `/prd` asks questions and invents tasks. Here the answers already exist in the story, the LLD and the sub-task document, so **ask only for what is missing**.

## Step 1 - Gather (read only)
1. `stories.json` for the story: goal, acceptance criteria, contracts, test cases.
2. The latest LLD file for the epic: the slice for the story, the section 6.0 foundation list, the dependencies section and the build order.
3. `docs/subtasks/<EPIC>/SUBTASKS-<STORY>-vX.Y.md`: the cards and the work order.
4. The source repository: which foundation sub-tasks are already done (their tasks, or `@status built`).

## Step 2 - Stop if a prerequisite is missing
If a foundation sub-task that the story's tests need is not done, say which, and offer to put it first in the sprint. Never invent a stand-in that the LLD does not name.

## Step 3 - Copy the pseudo-code (only /prd does this)
```
python create-epic-lld/scripts/copy_pseudo.py --docs-root <project docs root> --lld-dir docs/lld/<EPIC> --story <STORY-ID> --target <source repository root, for example source-code/backend or source-code/frontend> [--dry-run]
```
- Run `--dry-run` first and show the file list.
- Existing files are never overwritten. A difference is shown and the result is REVIEW: stop and ask.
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
- Add the story to `RELEASE.md` (story, sub-tasks, sprint). Dates are filled at sprint planning, not guessed.

`.../sprints/S<nn>/PRD.md`: overview (the story goal), goals (the acceptance criteria), the user story, architecture (the LLD slice and its diagram, linked not redrawn), out of scope (other stories), dependencies (foundation sub-tasks, TBD-Future ports and their stand-ins).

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

## Step 5 - Hand over
Print: files copied, tasks written, the first task for `/dev`. Do not start coding.

## Rules
- `check_pseudo.py` must print PASS before the sprint files are written.
- Never copy the pseudo-code of a story that is not in the sprint.
- One story per `/prd` run unless the user lists several.
