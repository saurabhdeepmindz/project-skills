---
name: maintain-rtm
description: Build and keep the Requirements Traceability Matrix (RTM) up to date for a module - FRD requirement, epic, workflow, screen, story, acceptance criteria, LLD file and version, sub-task, test case, sprint, release and test result - and report every empty cell. Run after every change to an epic, story, LLD, sub-task, sprint or test run. Generic for any <CLIENT> project that followed FRD -> EPICS -> STORIES -> LLD -> SUB-TASKS. Includes scripts/build_rtm.py. Version 1.0 (26 Nov 2026).
---

# maintain-rtm (v1.0)

The RTM is the thread that ties a customer requirement to the code and the test that proves it. The epic skill starts it (first columns), each later skill fills its own columns. Without a regular update it goes stale. This skill makes the update a routine.

## When to run (each time, no exception)
| Trigger | Columns that change |
|---|---|
| Epic written or changed | FRD ID, Epic, Workflow, Screen, HLD ref |
| Stories written or changed | Story, Acceptance criteria |
| New LLD version | LLD file and version |
| Sub-task file written or changed | Sub-task |
| `/prd` makes a sprint | Release, Sprint |
| `/dev` closes a sprint (tests run) | Test case, Test result |
| Release gate | Release result, workflow journey result |
| FRD change or Change Request | Everything for the changed requirement; mark the old row "superseded", never delete it |
| Module completion testing release | Full check: no empty cell is allowed |

Rule of thumb: whoever closes a task runs `build_rtm.py` before the commit.

## Where it lives
`docs/modules/<MODULE>/rtm/RTM-<EPIC>.md`, `.csv` and `.html` (one set per epic) and, later, a master RTM across all epics (the script in v1.0 builds one epic at a time; master is item A7 of the master to-do). Earlier versions are kept in `docs/modules/<MODULE>/rtm/archive/`. The csv opens in Excel for the customer.

## Columns
`FRD ID | Requirement (short) | Black / Blue | Epic | IA workflow | Workflow step | Screen | Story | Story type | Acceptance criteria | LLD file | LLD version | Sub-task | Test case | Workflow test | Release | Sprint | Test result | Status`

Status per row: `Done` (all cells filled, a result exists and a workflow test exists), `Done - no workflow test` (story-level work finished, no `WF-`/`IT-` journey tagged yet), `In progress`, `Not started`, `Gap` (a cell is empty that should not be).

## Steps
1. Run the script (see below). It reads the sources and writes the RTM. It never edits an epic, story, LLD or test.
2. Open the "Gaps" part of the output. Every empty cell is listed with the artifact that must supply it.
3. Fix the sources (not the RTM) and run again. The RTM is a product of the sources, never hand-edited.
4. Add the RTM file to the same commit as the change that caused the update.
5. At the release gate, attach the RTM version to `RELEASE.md`.

## Script
```
python -I build_rtm.py --module <repo>/docs/modules/<MODULE> --epic EPIC-ADM-01 [--out <module>/rtm] [--frd <FRD master json>] [--src <source folder>] [--render-md <path of render_md.py>] [--check]
```
- Reads: `docs/modules/<MODULE>/stories/<EPIC>*/stories.json`, `docs/modules/<MODULE>/lld/<EPIC>/LLD-*.md` (latest version), `docs/modules/<MODULE>/subtasks/<EPIC>/SUBTASKS-*` (latest version of each story), `docs/modules/<MODULE>/test-results-index/INDEX.md` (release, sprint, result links), optionally the FRD master JSON (requirement text and black / blue).
- Writes: `RTM-<EPIC>.md`, `.csv`, `.html` (and archives the previous one).
- `--check` writes nothing; it prints the gaps and exits with code 1 when there is any.
- Needs Python 3 and `pip install markdown` (only for the html).

## Rules
- The RTM is generated, not typed. Fix the source.
- Never delete a row. A removed requirement is marked "superseded" with the reason and the date.
- One row per FRD requirement and story pair. A requirement with two stories has two rows.
- A requirement with no story is a Gap, listed first.
- Keep the skill client-agnostic.
- Plain language, explicit counts at the top: "40 rows: 33 Done, 5 In progress, 2 Gap".

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.
