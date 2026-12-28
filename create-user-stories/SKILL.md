---
name: create-user-stories
description: Create the User Stories of one EPIC (HTML first, Word later) from the epic, FRD, screens, IA workflows and HLD. Lean template, Frontend / Backend / Integration split, one interface contract per API call with one owner, story size, test slots (Jest, pytest, Playwright) and an RTM trace block. Generic - works for any <CLIENT> project that went through the create-epics skill. Version 1.4 (28 Dec 2026: two ways of sizing - with or without an estimation workbook; checker no longer reads the epic's RTM appendix as criteria; renderer prints the story set's revision line and the high-fidelity pages; v1.3 and earlier in archive/). Version 1.3 (27 Nov 2026: security criteria per story with OWASP codes, security test slot `S`, `--require-security` check; v1.2 and earlier in archive/). Version 1.1 added the optional story field `wf_steps`; v1.2 added the high-fidelity input.
---

# create-user-stories (v1.5)

Replaces `FINAL-SKILL-04-create-user-stories-v2.md` for projects that follow the pipeline
`FRD -> EPICS -> USER STORIES -> LLD (+pseudo-code) -> SUB-TASKS -> sprint plan`.
The old file stays as it is. Stories are written **before** the LLD, so they stop at business and interface level; classes, files and methods are decided in the LLD, sub-tasks come after.

## Inputs (read only)
1. The epic source `epic-vX.Y.json` (section 9c class inventory, section 11 integrations, section 12 acceptance criteria, Appendix A trace rows, Appendix B decisions).
2. FRD requirement IDs. 3. Screens (pictures come from the epic's `images/`). 4. IA workflows. 5. HLD (API groups, security, project structure). 6. The estimation workbook (screen rates). 7. Coding guidelines (for the later LLD only).

## What to produce
One `stories.json` per epic (the source), rendered to **HTML only** with `scripts/render_stories.py`. The Word file is made later, when the set is stable (not built in v1.0 - ask for it). Check with `scripts/check_stories.py` (must print RESULT: PASS); for every story set written from v1.3 on, add `--require-security` (every story has a security criterion with OWASP codes, or a `sec_none` reason). Older sets pass without the flag and are unchanged. Archive: when a story set changes, the old files move to `archive\`; the new set is a new version file.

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
**Two ways, chosen by `sizing.mode` in stories.json** (added v1.4; more ways may follow as other kinds of project need them):
1. `"workbook"` (default; an estimation workbook exists): the epic's hours come from the workbook as described below; the page shows the workbook baseline.
2. `"no-estimate"` (no estimation done yet): points only are real. Hours use a clearly named placeholder rate per screen (`fe_hours_per_screen`, `be_hours_per_screen`; say where the rate comes from in `baseline`) so the stories can be compared; the page states that no estimation exists and that the hours are replaced when it does. When the estimate arrives, change `mode` to `workbook`, fill the workbook numbers and re-render; story points stay.
Set `meta.revision` (for example `v0.1 - 28 Dec 2026 - first draft`) - the page prints it as the revision history. Story field `hf` ([{file, states[]}]) is printed as "High-fidelity pages" in the references.
Low / Medium / High per story = 1 / 2 / 3 points. The epic's hour allowance comes from the estimation workbook (screens × (front-end hours + back-end hours per screen at the chosen complexity)) and is shared out by points. Show the Low / Medium / High scenarios and an **Observation** if the allowance looks too small or too large against the detail. Hours are indicative until the sprint plan is agreed. A pure test-pack story carries no build hours (its effort sits in the Testing line).

## Test plan (TDD, test first)
Each story criterion gets one test per layer: Backend = Jest unit + pytest API; Frontend = Vitest unit + Playwright end-to-end; Integration = pytest + Playwright. IDs `TC-<epic-short>-<story no>-<layer letter><nn>` (J Jest, P pytest, E Playwright, C contract, **S security**; the letters O, F and N are reserved for the OWASP, performance and negative-case test skills). A security criterion (epic criterion `AC-SEC-...`) gets **one `S` test** instead of the per-layer tests: pytest on the API for Backend and Integration stories, Playwright for Frontend stories. It runs in the security suite and saves to `docs/releases/R<n>/sprints/S<nn>/test-results/security/`. A developer may add unit tests under it; they carry the same criterion. Results go to `docs/releases/R<n>/sprints/S<nn>/test-results/<layer>/<YYYY-MM-DD>_<run>/` (map: `docs/modules/<MODULE>/test-results-index/INDEX.md`) with Playwright screenshots named `<test-case-id>_<step>.png`.

## Security criteria in stories (added v1.3)

The epic carries security criteria `AC-SEC-<SCREEN>-nn` (see `create-epics` v1.1). They are taken into stories exactly like functional criteria, so that they get an owner, a test and a sub-task.

1. **Where they go.** Put a security criterion in the story that can **make it true**: server-side rules (access, validation, audit, session) in the Backend story; behaviour the user sees (refusal message, locked state, masked data) in the Frontend story; both when both sides act. A criterion of the Security Baseline epic (`AC-SEC-PLT-nn`) goes in a Backend story marked `platform: true`.
2. **Row form.** Add it to the story's `ac` list like any criterion: `[story criterion id, "AC-SEC-<SCREEN>-nn", "Given / When / Then"]`. Use the words of the epic criterion; do not weaken it.
3. **OWASP codes.** Add the story field `owasp`: a dict from each security epic criterion of the story to its codes, for example `{"AC-SEC-LGN01-01": ["A07", "A09"]}`. Codes are `A01` to `A10`. The page shows them as a tag, in the references table, in the criterion table and in the test plan. The codes are an internal tag: customer documents say "secure coding baseline".
4. **No security criterion?** A story that has none must say why in the field `sec_none` (for example "display only, no input, no restricted action"). A bare omission is a defect of the story set. Test-pack stories are exempt.
5. **Contract errors.** A contract that guards a restricted action lists the refusal errors (for example `FORBIDDEN`, `LOCKED`) in its error table, so the Frontend story shows them and the contract test checks them.
6. **Reuse, do not rebuild.** If the shared platform control already exists (the access guard, the validator, the audit interceptor), the story says "uses `<platform class>`" in its integrations section and tests only the behaviour; it does not describe the control again.
7. **Wording.** Same as `create-epics`: "secure coding baseline"; criteria built ahead of a change request are marked `{blue}CR-baseline`.

## RTM trace block (per story)
FRD requirement · epic · story · workflow · screen · acceptance criteria · LLD file (filled in the LLD step) · sub-task (filled later) · test result (filled after a run). Later skills fill their own columns; none is redone.

## stories.json fields
`meta`, `sizing`, `contract_note`, `screens` (picture map), `contracts[]` (id, method, path, purpose, owner, request rows, response, errors, optional `internal`), `stories[]` (id, name, type FE|BE|INT, status, tbd[], basis, size, frd[], workflow, screens[], pictures[], owns[], uses[], goal, actor, trigger, flow[], alt[], states, fields[], entities[], rules[], vals[], integ[], algo[], errors[], ac[[id, epic criterion, text]], cls, optional `join_note`, `platform`, `ui_only`, `test_pack`, and (v1.3) `owasp` {epic security criterion: [A01..A10]} and `sec_none` (reason when the story has no security criterion)).

## Rules that always hold
- No story before the epic is reviewed. No story without an epic criterion behind it.
- Never write a bare "TBD"; write the assumed interface with its TBD reference.
- Never mark a sub-task, class or file here - that is the LLD and sub-task step.
- Story IDs are permanent (`US-<EPIC short>-nnn`); a withdrawn story keeps its ID.
- Keep the skill client-agnostic; client names and URLs come from the project files.

## Lessons from the second pilot (EPIC-CUS-01, v1.4)
- 77 epic criteria gave 11 stories (4 FE, 6 BE, 1 INT) and 7 contracts. A story set for one epic is about 85 KB of JSON: generate it with a small builder script, check after every 3-4 stories.
- All story fields must be non-empty; frontend stories need `entities`; write `TBD-Future`, never a bare TBD; use `sec_none` with a reason.
- A contract no screen calls yet is marked `internal`; gaps between the HF page, the epic and the contract are written into the story as a blue suggestion or a TBD reference, never decided silently.
- Epics that share a contract: the owner epic's stories are written first.

## Lessons from the pilot (EPIC-ADM-01)
- 3 screens and 34 epic criteria gave 18 stories (8 Frontend, 8 Backend, 2 Integration) and 18 contracts; the checker found the set complete on the first run, and failed correctly when a story was removed.
- Slicing Frontend and Backend separately makes contract ownership visible; most "whose job is it" questions disappear.
- The workbook allowance and the epic detail can disagree widely; show it, do not hide it.
- Update this section after each epic.

## Optional field `wf_steps` (v1.1)
A short text such as `AD-02 steps 3, 6, 8, 10` naming the steps of the story's workflow that this story covers. It is printed in section 2 (References) and is what the skill `check-workflow-coverage` reads. Add it to every story; use "none" for a foundation story.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## High-fidelity design is an input (added 26 Nov 2026, v1.2)
Every front-end story names the **HF screen(s) and states** it must match (file and state, for example `HF-LGN-01-sign-in.html#locked`) in the story's Screens section and in `stories.json` (`hf`: list of `{file, states[]}`). The acceptance criteria use the **words of the HF page** for titles, messages and button names. If the HF page shows something the story does not cover (a "Remember my code" box, a footer, a help link), the story lists it as covered, moved to another story (named), or out of scope with a reason: nothing the HF page shows may be left unmentioned. Run `check-hf-fidelity` step 1 (inventory) before writing the stories of a module.

## Prevention questions in every story (added 30 Nov 2026)
The story template asks, and the answer is written into the story's rules or the acceptance criteria: (1) Which identifiers does the route take in the path, and what is a valid one? (2) Does the screen have a form that carries a credential or personal data (then it is sent as POST and never shown in the address)? (3) Does the story write more than one row (then a rollback test is an acceptance criterion)? (4) Does it compare dates (then the shared day helper and a clock test)? (5) Can a call arrive after the user has chosen to end the session? These come from the root causes of earlier defects (skill `analyse-defect-trends`).

## Notes added in v1.5

- A story may list contracts owned by a story of ANOTHER epic in `uses_external` (the text starts with the contract id, a note on the owner may follow). The checker verifies the shape only; such a story counts as using a contract. The HTML shows them as "Contracts of other epics".
- The optional `phase` field of a story is printed in the HTML.
