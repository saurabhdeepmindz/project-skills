---
name: check-workflow-coverage
description: Check that every step of every workflow (IA workflow, business workflow, integration workflow) of a module is covered by an epic, a user story, an LLD method, a sub-task and a test, and that every hand-over between modules has a named integration test. Produces a Workflow Coverage Matrix, an Integration Matrix and a gap list with a to-do list. Read-only on all sources. Generic for any <CLIENT> project that followed FRD -> EPICS -> STORIES -> LLD -> SUB-TASKS. Version 1.0 (26 Nov 2026).
---

# check-workflow-coverage (v1.0)

Why it exists: the epic, story, LLD and test skills each check their own artifact. None of them asks "is every step of the workflow the customer signed off covered somewhere, and does a test walk that workflow from start to end?". This skill asks that question, module by module, and writes the answer down.

Pipeline position: runs at four moments. Skip none.

| When | Purpose | Output |
|---|---|---|
| 1. Before the epics of a module are written | Make the assignment map from the workflow steps, not only from the FRD IDs | Workflow list and first matrix (all "not yet covered") |
| 2. After the stories of an epic | Every workflow step has a story; every cross-module hand-over is listed | Matrix with story column filled |
| 3. At every release gate | Every workflow whose stories are built has a workflow test that passed | Matrix with test column filled, gaps = release blockers |
| 4. In the **module completion testing release** (the last release of a module) | Whole module: every step, every workflow, every integration, RTM up to date | Final matrix, signed gap list |

## Inputs (read only - never change them)
1. IA workflows of the module (one page per workflow; steps, lanes, decisions, screens, "what changed" notes).
2. Contract workflows (for example SOW workflows W1-W19) and any business-process document.
3. FRD master (requirement IDs and their workflow reference).
4. Epics, stories (`stories.json`), LLD, sub-task files, test files and results (`docs/modules/<MODULE>/test-results-index/INDEX.md`).
5. HLD integration list and the Integration Matrix of earlier modules.

## Three kinds of workflow - list all three
| Kind | Example (from the IPL pilot, for illustration only) | Where to find it |
|---|---|---|
| IA workflow | AD-02 Add, change and deactivate users | IA workflow pages of the module |
| Business workflow | A proposal from creation to approval and closure, across roles | Contract workflows, FRD sections, business process notes |
| Integration workflow | Admin deactivates a user who holds proposals, so the reassign workflow in another module starts; or the app reads vendors from the ERP | HLD integration list, "see AD-06" style references inside the IA workflows, epic section 11 and 15 |

A workflow step that mentions another workflow ("reassign first (AD-06)", "user can sign in (UF-01)") is an **integration point**. Each one goes into the Integration Matrix.

## Steps
1. **List the workflows.** One row per workflow and kind. Count the steps (every numbered row of the step table, decisions included).
2. **Workflow Coverage Matrix.** One row per workflow step. Columns:

   `Workflow | Step | What happens | Type | Screen | FRD ID | Epic | Story | LLD method | Sub-task | Test case | Workflow test | Status`

   Status is one of: `covered` (story, LLD, sub-task and test all named and the test passed), `partly` (some columns empty), `missing` (nothing), `not applicable` (start/end markers - say why), `other module` (owned by an epic not yet written - name it).
3. **Integration Matrix.** One row per hand-over between modules or to an outside system. Columns:

   `ID | From module / workflow step | To module / workflow | Interface (API, event, screen link) | Status (INTERNAL-CONFIRMED, INTERNAL-TBD-Future, EXTERNAL-CONFIRMED) | Story that owns it | Integration test | Result`

   A TBD-Future integration needs the other epic, an assumed interface and a resolution trigger. It does not block, but it is listed.
4. **Workflow tests.** For every workflow whose stories are built there must be one named journey (Playwright, with screenshots) that walks the workflow from its start to its end, as the user would, across the screens and roles of the workflow. Name: `WF-<workflow id>` (for example `WF-AD-02`). Cross-module journeys are named `IT-<from>-<to>`. Where the journey is missing, it is a gap.
5. **Gap list.** Every `partly`, `missing`, `other module` row and every integration without a test becomes a gap: ID, what is missing, which artifact, suggested owner, suggested decision (written as "Suggested", never decided here). Group gaps: (a) missing story, (b) missing LLD method, (c) missing sub-task, (d) missing test, (e) missing workflow journey, (f) missing integration test, (g) another module's epic.
6. **To-do list.** One checkbox per gap in `ToDo/MASTER-TODO.md` (module section), in the order: story, LLD, sub-task, tests, workflow journey. Share it with the owner. **Do not fix anything before the owner says go ahead.**
7. **Save** to `docs/modules/<MODULE>/coverage/` as `WORKFLOW-COVERAGE-<MODULE>-v<N>.md` (+ `.html`) and `INTEGRATION-MATRIX-v<N>.md` (+ `.html`). A new run is a new version; earlier versions go to `archive/`. Update the RTM afterwards with the `maintain-rtm` skill.

## Rules
- Read-only on sources. The only files written are the coverage documents and the to-do section of `ToDo/MASTER-TODO.md`.
- Never mark a step `covered` because a story "sounds like" it. A step is covered when an acceptance criterion or a numbered flow step of a story names it, an LLD method serves that story, and a test case with an ID checks it.
- A decision (diamond) is covered when both outcomes (yes and no) have a story flow or an acceptance criterion.
- A step that belongs to another module's epic that does not exist yet is `other module`, not `missing`. It is still listed.
- Never call a suggestion a "proposal" if the project uses Proposal as a business object; use "Suggested".
- Keep this skill client-agnostic: names, IDs and examples come from the project.
- Plain language, tables, explicit counts (for example "62 steps: 41 covered, 9 partly, 4 missing, 8 other module").

## Where the workflow is recorded in the other artifacts (so the check has something to read)
| Artifact | Where the workflow appears |
|---|---|
| Epic | Header "Other sources"; section 6 High-Level Flow; Appendix A column "IA workflow" |
| Story | Section 2 References (workflow); a line "Workflow steps covered: <id> steps n, m" |
| LLD | Slice header per story; Integration and Dependencies section |
| Sub-task | Trace table |
| Test | Header tag `@workflow`; workflow journeys `WF-<id>` and `IT-<from>-<to>` |
| RTM | Column "Workflow" and "Workflow step" |

## Checks before sharing
- Count of steps in the matrix = count of steps in the workflow pages (per workflow).
- Every `covered` row has a test ID that exists in `INDEX.md` or a test file.
- Every integration point named inside a workflow page appears once in the Integration Matrix.
- The to-do list has one item per gap, nothing more.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.
