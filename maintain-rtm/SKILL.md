---
name: maintain-rtm
description: Build and keep the Requirements Traceability Matrix (RTM) up to date for a module - FRD requirement, epic, workflow, screen, story, acceptance criteria, LLD file and version, sub-task, test case, sprint, release and test result - and report every empty cell. Run after every change to an epic, story, LLD, sub-task, sprint or test run. Generic for any <CLIENT> project that followed FRD -> EPICS -> STORIES -> LLD -> SUB-TASKS. Includes scripts/build_rtm.py. Version 1.1 (27 Nov 2026: OWASP, security test, performance test, open defects and CR-baseline columns; status "Blocked by defect"; `--require-security`; v1.0 in archive/). Version 1.0 (26 Nov 2026).
---

# maintain-rtm (v1.1)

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
| Security criteria added to stories, or an LLD control table written | OWASP, Security test |
| Defect logged, planned, merged, verified, closed or reopened (`docs/defects/DEFECT-REGISTER.csv`) | Open defects, Status |
| Performance test written or run | Performance test |
| FRD change or Change Request | Everything for the changed requirement; mark the old row "superseded", never delete it |
| Module completion testing release | Full check: no empty cell is allowed |

Rule of thumb: whoever closes a task runs `build_rtm.py` before the commit.

## Where it lives
`docs/modules/<MODULE>/rtm/RTM-<EPIC>.md`, `.csv` and `.html` (one set per epic) and, later, a master RTM across all epics (the script in v1.0 builds one epic at a time; master is item A7 of the master to-do). Earlier versions are kept in `docs/modules/<MODULE>/rtm/archive/`. The csv opens in Excel for the customer.

## Columns
`FRD ID | Requirement (short) | Black / Blue | Epic | IA workflow | Screen | Story | Type | Acceptance criteria | OWASP | LLD file | LLD version | Sub-task | Test case | Security test | Workflow test | Performance test | Release | Sprint | Test result | Open defects | CR-baseline | Status`

(23 columns in v1.1; the 18 columns of v1.0 are unchanged in content, only moved to make room for the five new ones. A reader that takes columns by name is not affected; one that takes them by position must be updated.)

| New column (v1.1) | Filled from |
|---|---|
| **OWASP** | The story's `owasp` field (stories v1.3): the codes A01-A10 of its security criteria. `-` when the story gives a `sec_none` reason. Empty = nothing stated (a gap with `--require-security`). An internal tag: the customer sees "secure coding baseline". |
| **Security test** | `TC-<epic>-<no>-S<nn>`, one per security criterion (`AC-SEC-...`), named in the sub-task document, and `(no test file)` when `--src` is given and the file does not carry it. A security test counts as a test case for the "no test case" gap |
| **Performance test** | `PF-...` IDs found in test files that also carry the story's `@story` tag. Informative only; never a gap (performance tests belong to scenarios, not stories) |
| **Open defects** | The story's defects in the register that are not `Verified`, `Closed` or `Rejected`: `DEF-... (S2, Merged, reopened 1x)`. A `Merged` defect is still open until `Verified` |
| **CR-baseline** | `CR-baseline: <criteria>` when the story builds criteria marked CR-baseline: the story field `cr_baseline` is a **list of epic criterion IDs** (best: the invoice list is then exact), or `true` (all its security criteria), or the words appear in a criterion text. Work built ahead of a change request |

Status per row: `Done` (all cells filled, a result exists and a workflow test exists), `Done - no workflow test` (story-level work finished, no `WF-`/`IT-` journey tagged yet), `In progress`, `Not started`, **`Blocked by defect`** (v1.1: it would be Done but the story has an open S1 or S2 defect; rule of `reference/DEFECT-SEVERITY-v0.2.md`), `Gap` (a cell is empty that should not be). Open S3 and S4 defects are shown in the column and do not change the status.

## Steps
1. Run the script (see below). It reads the sources and writes the RTM. It never edits an epic, story, LLD or test.
2. Open the "Gaps" part of the output. Every empty cell is listed with the artifact that must supply it.
3. Fix the sources (not the RTM) and run again. The RTM is a product of the sources, never hand-edited.
4. Add the RTM file to the same commit as the change that caused the update.
5. At the release gate, attach the RTM version to `RELEASE.md`.

## Script
```
python -I build_rtm.py --module <repo>/docs/modules/<MODULE> --epic EPIC-ADM-01 [--out <module>/rtm] [--frd <FRD master json>] [--src <source folder>] [--render-md <path of render_md.py>] [--check] [--require-security]
```
- `--require-security` (v1.1): a story with no OWASP codes and no `sec_none` reason, or whose security tests are not named in the sub-task document (or have no test file with `--src`), is a gap. Use it for every epic written from v1.3 of the stories on; without it the security columns are shown but are not gaps, so older epics still pass unchanged.
- Also reads `docs/defects/DEFECT-REGISTER.csv` (the project-wide register, found from the module folder) when it exists; no register means no defects, no change.
- The `.md` ends with a **CR-baseline items** section (story, security criteria, OWASP, sub-tasks): the list of work built ahead of a change request, to support the invoice once the change request is approved.
- Reads: `docs/modules/<MODULE>/stories/<EPIC>*/stories.json`, `docs/modules/<MODULE>/lld/<EPIC>/LLD-*.md` (latest version), `docs/modules/<MODULE>/subtasks/<EPIC>/SUBTASKS-*` (latest version of each story), `docs/modules/<MODULE>/test-results-index/INDEX.md` (release, sprint, result links), optionally the FRD master JSON (requirement text and black / blue).
- Writes: `RTM-<EPIC>.md`, `.csv`, `.html` (and archives the previous one).
- `--check` writes nothing; it prints the gaps and exits with code 1 when there is any.
- Needs Python 3 and `pip install markdown` (only for the html).

## Rules
- The RTM is generated, not typed. Fix the source.
- Never delete a row. A removed requirement is marked "superseded" with the reason and the date.
- One row per FRD requirement and story pair. A requirement with two stories has two rows.
- A requirement with no story is a Gap, listed first.
- A story with an open S1 or S2 defect is never `Done`; the gap list names the defect. Do not change the status by hand: close or verify the defect in the register, then run the script.
- (v1.1) Keep the secure-coding wording: the RTM and its CR-baseline section are internal; in a customer document, say "secure coding baseline", not "OWASP compliance".
- Keep the skill client-agnostic.
- Plain language, explicit counts at the top: "40 rows: 33 Done, 5 In progress, 2 Gap".

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.
