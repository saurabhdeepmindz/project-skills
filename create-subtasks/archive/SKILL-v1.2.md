---
name: create-subtasks
description: Create the sub-task document of ONE user story (HTML first, Markdown source) from the story, its LLD slice and the pseudo-code. One card per reserved sub-task ID, test-first work order, acceptance-criteria-to-test table, foundation prerequisites and a trace table. Generic for any <CLIENT> project that went through create-user-stories and create-epic-lld. Version 1.0 (pilot, 25 Nov 2026).
---

# create-subtasks (v1.2)

Pipeline: `... USER STORIES -> LLD (+ pseudo-code) -> SUB-TASKS -> sprint plan -> /prd -> /dev`.
A sub-task is the smallest piece a developer picks up: it names the **file, class and method**, what to do, what it needs, the test written first, and when it is done. The LLD has already **reserved the IDs**; this step adds the detail and never changes an ID.

## Inputs (read only)
1. `stories.json` (story, acceptance criteria, contracts) and the latest LLD (the section for the story, and section 6.0 foundation list).
2. The pseudo-code files of the story (`docs/modules/<MODULE>/lld/<EPIC>/pseudo-code/`).
3. The Coding and Documentation Standard (limits, tags, status values).

## Output
`docs/modules/<MODULE>/subtasks/<EPIC>/SUBTASKS-<STORY>-vX.Y.md` and `.html` (render with `create-epic-lld/scripts/render_md.py`). Earlier versions move to `archive/`. One document per story; the Word file only when asked.

## Document layout (fixed)
1. Purpose and status table (story, epic, built from, sub-task count, version).
2. Acceptance criteria and tests: criterion, meaning, Jest or Vitest case, pytest or Playwright case, and the sub-task that makes it pass.
3. What must exist first: foundation sub-tasks (`ST-<EPIC short>-000-BE-nn`) the tests depend on.
4. Work order (test first): order, sub-task, tests to write first, then the code to write.
5. The sub-tasks: one `### ST-...` card each, with rows **Relative size, Files, Classes and methods, What to do, Depends on, Test first, Pseudo-code, Done when**.
6. Trace of the story's sub-tasks (criteria, test cases, files, LLD section).
7. Rules for the developer (start from the copied pseudo-code; test first; update the LLD with the code; status values; no secrets in logs).
8. Open points with a suggested answer and a "Decision made" column.
9. Version history.

## Rules
- Sizes are relative (Small, Medium, Large). Hours are shared out at sprint planning, from the estimate allowance, never here.
- Every acceptance criterion is made to pass by at least one sub-task, and every criterion has its test cases named.
- One sub-task closes the story's tests (the test-pack sub-task). It is not done last: every other sub-task starts by writing its own tests from it.
- Supporting tests without their own test-case ID are allowed; they carry the story and the criterion.
- Foundation work that no story owns takes story number 000 and is listed in the LLD first.
- Plain language, short sentences, tables. Blue text is "Suggested - to confirm".

## Check before sharing
`python scripts/check_subtasks.py --subtasks <md> --lld <lld md> --stories stories.json --story <ID>` must print RESULT: PASS (every reserved ID has a card, no stray ID, every criterion and test case named, every card complete).

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## High-fidelity row on front-end cards (added 26 Nov 2026, v1.1)
Every front-end card has an extra row **HF reference**: the HF file and state(s) the card draws, and the `UX-*` test case ids that prove it. The test card of a front-end story (the Playwright card) owns the UX spec. "Done when" of a screen card says: the UX test of its states passes (or an accepted difference is recorded). Run `check_subtasks.py --require-hf` for a front-end story: it fails a card that has no HF reference row.

## Coming soon cards (added 26 Nov 2026, v1.2)
A front-end story whose HF screen links to something built later gets one small card "Coming soon placeholder for <part>" (it only links to the shared placeholder) and the later story's card says "replaces the Coming soon page of <part>". Keep the UX decision ids with the screen name in the open-points table.
