---
name: create-test-cases-core
description: Core of the test-case skills. Builds the test-case document of ONE epic (Markdown, HTML) and the acceptance-criteria-to-test-case trace (CSV) from stories.json and the @tc / @ac tags in the test files; checks that every criterion has a case. Generic for any <CLIENT> project that went through create-user-stories and has tagged tests. Version 1.1 (11 Dec 2026: ID letters aligned with the user-story test plan; v1.0 in archive/v1.0/). Earlier: 1.0 (30 Nov 2026).
---

# create-test-cases-core (v1.1)

Pipeline: `... STORIES -> LLD -> SUB-TASKS -> code and tests -> TEST CASES (this skill and its four kind skills) -> TEST DATA -> /test -> defects`.
The kind skills (`create-test-cases-functional`, `-workflow`, `-security`, `-owasp-web`) add their rules on top of this core; they do not have their own scripts.

## Inputs (read only)
1. `docs/modules/<MODULE>/stories/<EPIC>/stories.json` (acceptance criteria `ac`, alternative flows `alt`, validations `vals`, errors, workflow steps).
2. The test files of the source repository (Jest, pytest, Vitest, Playwright). A test is found by its tag line: `@tc TC-<MODULE><EPIC NO>-<STORY NO>-<LETTER><NN>` and `@ac <AC ID>` within 700 characters after it.
3. The Coding and Documentation Standard (tags) and `DEFECT-SEVERITY` (how a failed case becomes a defect).

## Test-case ID
`TC-<MODULE><EPIC NO>-<STORY NO>-<LETTER><NN>`, for example `TC-LGN01-001-P01`.
Letters (v1.1), one meaning each across the story test plan and this document:
- **Per criterion** (same IDs as the `create-user-stories` test plan, one case per criterion and layer, numbered in the order of the story's criteria): **J** Jest or Vitest unit, **P** pytest API, **E** Playwright end-to-end; **S** one security case per security criterion (`AC-SEC-...`); **C** contract case per contract (`C<last two digits of the contract ID>`).
- **Extra cases** this skill proposes from the story text: **V** validation, **N** negative or error (from alternative flows), **W** workflow journey, **K** keyboard or accessibility.
In v1.0, P, E and J meant positive, error and journey, which clashed with the story plan; v1.0 IDs were never issued (no tests existed). Existing IDs are never renamed or reused for another meaning.

## Output
`docs/modules/<MODULE>/testcases/<EPIC>/TESTCASES-<EPIC>-vX.Y.md` + `.html`, and `TRACE-<EPIC>-vX.Y.csv`. Earlier versions move to `archive/`.
Each story section holds: the table **AC -> test cases -> state** (Automated or Proposed; the planned IDs are listed even before a test exists), the automated cases that name no AC, the contract cases, and proposed negative, validation and workflow cases taken from the story text.

## How to run
```
python scripts/build_cases.py --stories <stories.json> --tests <repo>/backend/tests --tests <repo>/frontend/tests --out <folder> --version 0.1
python scripts/check_testcases.py --stories <stories.json> --trace <folder>/TRACE-<EPIC>-v0.1.csv [--require-automated]
python <create-epic-lld>/scripts/render_md.py <md> --out <html> --title "..."
```
The document is generated, not hand-written: change the story or the test, then run again.

## Rules
1. Every acceptance criterion has at least one case (check 1). With `--require-automated` none may stay "Proposed" (used for the release gate of a module).
2. A proposed case is a plan, not a result. The tester removes a proposed case that an automated case already covers and records why in the review table.
3. The tags are the contract: a test without `@tc` and `@ac` is invisible to the trace and is a finding.
4. A failed case is logged in the defect register (not in this document); this document never holds results.
5. Keep the skill client-agnostic: titles come from `stories.json` meta.
6. Add every new document to `docs/MASTER-INDEX.md`.

## Kind letter K (added 30 Nov 2026)
Test-case IDs may use the kind letter **K** for a keyboard or accessibility case (for example `TC-<MODULE>-008-K02`), next to P, E, V, J, S and C. `check_testcases.py` accepts it. A K case that is not in the stories file is still listed in the trace from its `@tc` tag.
