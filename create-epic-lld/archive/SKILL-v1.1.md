---
name: create-epic-lld
description: Create the Low-Level Design (LLD) of one EPIC as one HTML-first document (Markdown source) with slices per story, class and method inventory, sub-task ID reservation, contract ownership, an Integration and Dependencies section, build order and test plan, and later the pseudo-code files. Works for any <CLIENT> project that went through create-epics and create-user-stories. Version 1.0 (pilot, 24 Nov 2026).
---

# create-epic-lld (v1.1)

Pipeline: `FRD -> EPICS -> USER STORIES -> LLD (+ pseudo-code) -> SUB-TASKS -> sprint plan`.
This skill does **not** replace `/create-lld` or `FINAL-SKILL-06`; it borrows their slice idea and diagrams and adds the epic-level rules below. Do not edit those files.

## Inputs (read only)
1. Epic JSON, stories JSON (`stories.json`: stories, contracts, entities, integrations, algorithm steps, class hints).
2. Project Foundation (conventions, data model, security, reuse register, environment list).
3. Coding and Documentation Standard (limits, trace tags, class RTM block, living-LLD rules).
4. HLD (project structure, security, data dictionary) and the existing source (starter back end, front end).

## Output (one folder per epic: `docs/modules/<MODULE>/lld/<EPIC>/`)
| File | When |
|---|---|
| `LLD-<EPIC>-<title>-vX.Y.md` and `.html` | Pass 1. HTML is made with `scripts/render_md.py` (Mermaid diagrams, blue text) |
| `pseudo-code/` (same tree as the repository) | Pass 2, after the LLD is accepted |
| `archive/` | Earlier versions; never overwritten |

The Word file is made only when the user says the set is stable.

## Sections of the LLD (fixed order)
1. Purpose, scope, status (stories, contracts, screens, sources, version).
2. Approach in plain words (reuse first, thin controllers, small classes, one contract owner, assume never block).
3. Reuse and change register for the epic: platform vs domain, with the action for each item.
4. Architecture: back-end diagram, status diagram where there is a lifecycle, front-end folders.
5. Data: link to the foundation data model; a read/write table per story. Do not repeat the schema.
6. Slices, one per screen group and layer. Each has: a file table (file, class and methods, story, contract, **reserved sub-task ID**), a steps table for non-trivial methods (steps and `Class.method` dependencies), and a sequence diagram for key flows.
7. Contract ownership (owner story, user stories). Do not repeat the contract tables.
8. **Integration and Dependencies**: what the epic needs from others (status, where used, how reached, stand-in until it exists), what other epics need from it, risks.
9. Build order (by dependency, not by story number; sprint allocation comes at sprint planning).
10. Test plan summary (tool, count, result folder).
11. Open points with a suggested answer (blue until confirmed).
12. Version history.

## Rules
- **Sub-task IDs** are reserved here: `ST-<EPIC short>-<story no>-<BE|FE|IN>-<nn>`. The sub-task step adds detail and never changes an ID.
- **Class limits** of the Standard hold at design time: split a service when it would pass 250 lines or 30 lines per method.
- **Ports for other epics.** Work owned by a later or parallel epic is reached through a named interface with a stand-in; mark it TBD-Future and never block on it.
- **Trace.** Every class and method named in the LLD carries the story and contract IDs it serves; the same IDs go into the tags of the code (R1), with "In plain words" and `@dependencies` (R2) and a class RTM block (R3).
- **Reuse first.** Read the existing source and say, per item, keep, extend, replace or remove. Do not design what exists.
- **Colours.** Black is stated or agreed; blue is "Suggested - to confirm". Never call a suggestion a "proposal" if Proposal is a business object in the project.
- **Plain language**: short sentences and tables; explicit counts.

## Living LLD (rules passed to /prd and /dev)
1. The pseudo-code files carry the full header, class RTM block and method blocks, `@status pseudo` and `@lld <file> <version>`; bodies are `// TODO:` steps.
2. `/prd` copies the pseudo-code into the real source folder, then elaborates it; `@status` goes `pseudo -> elaborated -> built`.
3. When the code changes on the ground, update the LLD and its pseudo-code in the same piece of work and raise the version. The old version moves to `archive/`.
4. No class is added to the code without a line in the LLD; if needed, update the LLD first.

## Pseudo-code header (Standard v0.3)
Every pseudo-code file header carries `@lld`, `@lld-file`, `@pseudo-source`, `@lld-synced` and `@status pseudo`. Run `scripts/check_pseudo.py --root <project> --lld-dir docs/modules/<MODULE>/lld/<EPIC> --files <folder>`; it must print RESULT: PASS. Only `/prd` copies pseudo-code into the source folder, one story at a time.

## Checks before sharing
- Every story of the epic appears in at least one slice; every contract has an owner.
- Every sub-task ID is unique and follows the pattern.
- No class in a slice breaks the limits.
- Every TBD-Future dependency has a port and a stand-in.
- HTML opens; Mermaid diagrams draw (needs internet for the CDN); links are checked.

## Pilot lessons (24 Nov 2026)
- Starter code may name its API app differently from the design; the register records the rename.
- A key that can be edited by a business rule (for example an employee code editable until first sign-in) must not be the primary key.

Note (25 Nov 2026): `scripts/render_md.py` now adds a sticky left-hand menu built from the `##` and `###` headings (with 4 or more headings), highlights the section being read and shows a Menu button on a phone. Use it for every LLD, sub-task, story and PRD page.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## High-fidelity design (added 26 Nov 2026, v1.1)
Each front-end slice lists its HF screens and states, the ported stylesheet it uses (`check-hf-fidelity`, step 2), and the component that draws each HF block (frame, header, card, alert, contact box). The foundation list (section 6.0) holds the stylesheet port and the shared frame component once per IA. The pseudo-code header of a front-end file carries `@hf <screen id>`. The test plan section lists the `UX-*` test cases (one per screen and state) next to the unit and journey cases.
