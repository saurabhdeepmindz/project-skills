---
name: create-user-stories
description: Create the User Stories of one EPIC (HTML first, Word later) from the epic, FRD, screens, IA workflows and HLD. Lean template, Frontend / Backend / Integration split, one interface contract per API call with one owner, story size, test slots (Jest, pytest, Playwright) and an RTM trace block. Generic - works for any <CLIENT> project that went through the create-epics skill. Version 1.0 (pilot, 24 Nov 2026).
---

# create-user-stories (v1.0)

Replaces `FINAL-SKILL-04-create-user-stories-v2.md` for projects that follow the pipeline
`FRD -> EPICS -> USER STORIES -> LLD (+pseudo-code) -> SUB-TASKS -> sprint plan`.
The old file stays as it is. Stories are written **before** the LLD, so they stop at business and interface level; classes, files and methods are decided in the LLD, sub-tasks come after.

## Inputs (read only)
1. The epic source `epic-vX.Y.json` (section 9c class inventory, section 11 integrations, section 12 acceptance criteria, Appendix A trace rows, Appendix B decisions).
2. FRD requirement IDs. 3. Screens (pictures come from the epic's `images/`). 4. IA workflows. 5. HLD (API groups, security, project structure). 6. The estimation workbook (screen rates). 7. Coding guidelines (for the later LLD only).

## What to produce
One `stories.json` per epic (the source), rendered to **HTML only** with `scripts/render_stories.py`. The Word file is made later, when the set is stable (not built in v1.0 - ask for it). Check with `scripts/check_stories.py` (must print RESULT: PASS). Archive: when a story set changes, the old files move to `archive\`; the new set is a new version file.

## Slicing rule
- One story per user goal on a screen (or per capability of the server). Never mix Frontend and Backend in one story.
- Types: **Frontend** (screen), **Backend** (server rules and API), **Integration** (hand-off to another epic or system, or an end-to-end verification such as an RBAC test pack).
- Every epic acceptance criterion is covered by at least one story (usually a Frontend and a Backend story). Every FRD requirement likewise.
- A Backend story either owns at least one contract or is marked `platform: true`. A Frontend story uses at least one contract or is marked `ui_only: true`.
- Actor is always a human role (Administrator, QA engineer ...), never "the system".

## Frontend-backend join (decided 24 Nov 2026)
Every call between a screen and the server has **one contract** in the register: method, path, each parameter (type, required, rule), response, error codes. The **backend story owns** it, the **frontend story uses** it by ID and never copies it.
- Frontend sends exactly what the contract says and shows every error in it; it checks input for comfort only.
- Backend re-checks every parameter; the screen never decides.
- A change to a contract is made by its owner first and announced to every consumer story.
- Each contract has a **contract test**: pytest on the API (owner) and a Playwright check through the screen (consumer). Both stories are done only when their contract tests pass.

## Lean story template (19 sections, fixed headings)
Header tags (type, status, basis, size, sprint) · 1 Goal · 2 References (epic, module, FRD, workflow, screens, epic criteria; screen picture for Frontend) · 3 Actor and trigger · 4 Primary flow · 5 Alternate and exception flows · 6 State chart · 7 Fields · 8 Frontend-backend join · 9 Database entities · 10 Business rules (BR ids) · 11 Validations · 12 Integrations · 13 Algorithm outline (plain English, Backend / Integration) · 14 Error handling · 15 Acceptance criteria (Given/When/Then, each mapped to an epic criterion) · 16 Test plan · 17 Trace block (RTM) · 18 Indicative class (from epic 9c; LLD fixes the name) · 19 Revision history.
Left to later steps on purpose: source file, class and method names, sub-task list.

## Status and colour
- `CONFIRMED` or `CONFIRMED-PARTIAL` (needs a TBD reference to another epic). A TBD-Future integration never blocks a story; the assumed interface is written down.
- **Basis**: Stated, Mixed or Suggested. Text starting with `{blue}` is Suggested by <CLIENT>-facing team - client to confirm; everything else is stated or agreed.

## Size
Low / Medium / High per story = 1 / 2 / 3 points. The epic's hour allowance comes from the estimation workbook (screens × (front-end hours + back-end hours per screen at the chosen complexity)) and is shared out by points. Show the Low / Medium / High scenarios and an **Observation** if the allowance looks too small or too large against the detail. Hours are indicative until the sprint plan is agreed. A pure test-pack story carries no build hours (its effort sits in the Testing line).

## Test plan (TDD, test first)
Each story criterion gets one test per layer: Backend = Jest unit + pytest API; Frontend = Vitest unit + Playwright end-to-end; Integration = pytest + Playwright. IDs `TC-<epic-short>-<story no>-<layer letter><nn>` (J Jest, P pytest, E Playwright, C contract). Results go to `docs/TestResults/<EPIC-ID>/<layer folder>/<YYYY-MM-DD>_<run>/` with Playwright screenshots named `<test-case-id>_<step>.png`.

## RTM trace block (per story)
FRD requirement · epic · story · workflow · screen · acceptance criteria · LLD file (filled in the LLD step) · sub-task (filled later) · test result (filled after a run). Later skills fill their own columns; none is redone.

## stories.json fields
`meta`, `sizing`, `contract_note`, `screens` (picture map), `contracts[]` (id, method, path, purpose, owner, request rows, response, errors, optional `internal`), `stories[]` (id, name, type FE|BE|INT, status, tbd[], basis, size, frd[], workflow, screens[], pictures[], owns[], uses[], goal, actor, trigger, flow[], alt[], states, fields[], entities[], rules[], vals[], integ[], algo[], errors[], ac[[id, epic criterion, text]], cls, optional `join_note`, `platform`, `ui_only`, `test_pack`).

## Rules that always hold
- No story before the epic is reviewed. No story without an epic criterion behind it.
- Never write a bare "TBD"; write the assumed interface with its TBD reference.
- Never mark a sub-task, class or file here - that is the LLD and sub-task step.
- Story IDs are permanent (`US-<EPIC short>-nnn`); a withdrawn story keeps its ID.
- Keep the skill client-agnostic; client names and URLs come from the project files.

## Lessons from the pilot (EPIC-ADM-01)
- 3 screens and 34 epic criteria gave 18 stories (8 Frontend, 8 Backend, 2 Integration) and 18 contracts; the checker found the set complete on the first run, and failed correctly when a story was removed.
- Slicing Frontend and Backend separately makes contract ownership visible; most "whose job is it" questions disappear.
- The workbook allowance and the epic detail can disagree widely; show it, do not hide it.
- Update this section after each epic.
