---
name: create-subtasks
description: Create the sub-task document of ONE user story (HTML first, Markdown source) from the story, its LLD slice and the pseudo-code. One card per reserved sub-task ID, test-first work order, acceptance-criteria-to-test table, foundation prerequisites and a trace table. Generic for any <CLIENT> project that went through create-user-stories and create-epic-lld. Version 1.3 (27 Nov 2026: OWASP row on control cards, security test card rule, `--require-owasp`, and `--require-hf` now also works in story mode; v1.2 in archive/). Earlier: 1.0 pilot 25 Nov 2026; 1.1 high-fidelity row; 1.2 Coming soon cards.
---

# create-subtasks (v1.3)

Pipeline: `... USER STORIES -> LLD (+ pseudo-code) -> SUB-TASKS -> sprint plan -> /prd -> /dev`.
A sub-task is the smallest piece a developer picks up: it names the **file, class and method**, what to do, what it needs, the test written first, and when it is done. The LLD has already **reserved the IDs**; this step adds the detail and never changes an ID.

## Inputs (read only)
1. `stories.json` (story, acceptance criteria, contracts) and the latest LLD (the section for the story, and section 6.0 foundation list).
2. The pseudo-code files of the story (`docs/modules/<MODULE>/lld/<EPIC>/pseudo-code/`).
2a. (v1.3) The LLD's **OWASP control table** (section 7a): which reserved sub-task builds which control, and the story's `owasp` field and `AC-SEC-...` criteria.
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

## Security cards (added v1.3)
Security is built inside the same cards, not in a separate list.

1. **OWASP row.** A card that builds a control named in the LLD's OWASP control table (section 7a) has one extra row **OWASP**, written `A03 · AC-SEC-<SCREEN>-nn · what the card makes true` (more than one code is allowed: `A01, A09`). The row is the same text the LLD and the story use, so a search for the criterion finds the criterion, the control, the card, the code and the test. Cards that carry no control have no OWASP row.
2. **Reuse, not rebuild.** If the LLD says `Reuse <platform class>`, the card does not rebuild it: its "What to do" says to call the platform class and the "Depends on" row names it. The card tests only the behaviour.
3. **Security criteria in section 2.** The acceptance-criteria table lists a security criterion with its single security test (`S01`, `S02`, ...) in the test column instead of the J/P/E pair, and names the card(s) that make it pass.
4. **Security test card.** The test-pack card (the card that closes the story's tests) lists the `S` cases with the other cases. Each `S` test is written first, from the criterion's Given / When / Then, as a placeholder that becomes real as the control cards are built. It runs in the security suite and saves under `.../test-results/security/`.
5. **Done when** on a control card says: "the security test `S<nn>` of `AC-SEC-...` passes, and `@owasp <code> <criterion>` is in the class block of the pseudo-code." `/dev` does not mark the class `built` before that.
6. **Every security criterion of the story** is named in at least one card that has an OWASP row. A criterion no card makes true is a defect of the sub-task document.
7. **Foundation cards** (story number 000), for example the platform controls of the Security Baseline epic, follow the same rules.
8. Wording: "secure coding baseline"; `{blue}CR-baseline` is kept from the criterion when the control is built ahead of a change request.

## Check before sharing
`python scripts/check_subtasks.py --subtasks <md> --lld <lld md> --stories stories.json --story <ID>` must print RESULT: PASS (every reserved ID has a card, no stray ID, every criterion and test case named, every card complete).

Add `--require-owasp` for every story written from v1.3 on: a card that the LLD control table gives a control has an OWASP row with the code; every OWASP row holds valid codes; every security criterion is named in a card with an OWASP row; the security tests `S01...` are named. Documents written before v1.3 pass without the flag and are not changed. For a front-end story add `--require-hf` (it works in story mode from v1.3; in v1.2 the flag was only honoured in foundation mode). Test numbering: security criteria are counted separately (`S01`, `S02`, ...); the J/P/E numbers count only the other criteria, the same as the story page.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## High-fidelity row on front-end cards (added 26 Nov 2026, v1.1)
Every front-end card has an extra row **HF reference**: the HF file and state(s) the card draws, and the `UX-*` test case ids that prove it. The test card of a front-end story (the Playwright card) owns the UX spec. "Done when" of a screen card says: the UX test of its states passes (or an accepted difference is recorded). Run `check_subtasks.py --require-hf` for a front-end story: it fails a card that has no HF reference row.

## Coming soon cards (added 26 Nov 2026, v1.2)
A front-end story whose HF screen links to something built later gets one small card "Coming soon placeholder for <part>" (it only links to the shared placeholder) and the later story's card says "replaces the Coming soon page of <part>". Keep the UX decision ids with the screen name in the open-points table.

## Prevention checklist per card (added 30 Nov 2026)
Each sub-task card carries the rows that come from the defects of earlier projects (skill `analyse-defect-trends`); a row that does not apply says "not applicable" and why:
- **Branch table** (for a shared client, guard or interceptor): every answer class (401, 403, 500, network, late call) and its test ID.
- **Rollback test** (for a service that writes more than one row): the test that makes the second write fail and shows the first is undone.
- **Date rule** (for any date comparison): uses the shared day helper; a test with the clock at 23:00 local time.
- **Identifiers in the path** (for a route): the format of each identifier and the shared pipe that refuses a bad one; the route is added to the hostile-input sweep and to the company-scope manifest.
- **Credential question** (for a screen with a form): does the form carry a code, a password or an e-mail address? If yes: `method="post"` and the markup test.
- **Late call** (for a sign-out or an end of session): what happens to a call that is still on its way.

## Notes added in v1.5 (from the 23-epic run)

- Read the HF references of a story in every line form the LLD uses (see create-epic-lld v1.5); take UX ids from the real state keys of the HF page.
- Cross-story controls: a security criterion built by another story's card is listed as "Also proved here, built in another card" with that card id.
- Test pack owner: by default the first controller or page card of the story owns the test pack when the LLD reserves no test-pack id (recorded as a decision for the team).
- Prevention rows are written by rule (one per OWASP code the story claims), never by hand per card.
