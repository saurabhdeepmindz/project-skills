---
name: analyse-defect-trends
description: Defect prevention practice for any <CLIENT> project: categorise the root cause of every defect, write a prevention recommendation with the artifacts to update and the sprint and tasks that carry it out, and after every release write the defect trend report and the security defect report (OWASP or Other, OWASP class, why it was missed). Includes two scripts that read the defect register. Version 1.0 (30 Nov 2026).
---

# analyse-defect-trends (v1.0)

Position in the loop: `defect found -> RCA and prevention recommendation (this skill) -> fix (merge-accepted-fixes) -> prevention action built -> /test and release gate -> trend and security report (this skill)`.

## The register columns this skill needs
Added to the defect register (53 columns in the pilot; appended after the existing ones):

| Column | Values or content |
|---|---|
| RCA category (root cause) | Requirement, Design, Code, Test, Build or configuration, Data or environment, Process |
| Escape point | The check that should have caught it: Unit test, API test, Journey, Security test, Release gate, Code review, Not covered by any check (with a short reason) |
| **Prevention recommendation** | Plain words: what must change so that this kind of defect cannot come back (a check, a rule, a template line) |
| **Artifacts to update** | Every document or file the recommendation changes: LLD (file and section), sub-task card, story template, pseudo-code, coding standard, test plan, checklist, skill. "None" when none |
| **Prevention sprint and tasks** | Release, sprint and task numbers in `TASKS.md` (and the `PRD.md` line) that carry it out |
| Prevention action ID | `PA-nn` (one action may cover several defects) |
| Prevention status | Proposed, Planned, Built, Working (no recurrence for two releases), Not working |
| Security class | **OWASP**, **Other** or **Not security** |
| OWASP class | When OWASP: the code and name (2021 codes are the spine; give the newer edition name in brackets) |
| Weakness | Short name of the vulnerability |

The existing column "Escaped from" holds the reason it was missed (RCA of the escape); the security report shows it as "Why it was missed".

## Rules
1. **RCA before the plan.** A defect is not `Planned` until the RCA category, the escape point, the prevention recommendation, the artifacts to update and the prevention sprint and tasks are filled (the owner may accept "None" for artifacts, never for the recommendation).
2. **Prevention is built, not promised.** A prevention action is a test, a lint rule, a check in a script or a line in a template that the next release runs. A written promise alone does not move the status past Planned.
3. **A defect is `Verified` only when** the failing test passes, the regression is green **and** its prevention action is at least Planned in a named sprint.
4. **Environment and process faults count.** A test run lost to the environment (a worker that was not running, a clash of test data, a locked account) is logged as a defect of category Data or environment or Process with severity S4 (or higher if it hid a real failure). The aim is a gate preflight that checks the environment before every run.
5. **The trend and the security report are written after every release**, as the last task of the release, from the register; their first lines go into the release gate table of `RELEASE.md`.
6. **Never hide a repeat.** The run record shows the first run and the repeat side by side; a test that changes result is counted as flaky.

## Scripts
```
python scripts/defect_trend.py     --register <DEFECT-REGISTER.csv> --upto R<n> --out docs/reports/defects --title "<project>"
python scripts/security_report.py  --register <DEFECT-REGISTER.csv> --upto R<n> --out docs/reports/security --title "<project>"
```
`defect_trend.py` writes found per release by severity, by root cause and by escape point, the prevention table (a prevention action works when no defect of its category was found in a later release than the one it was built in) and a one-line verdict. `security_report.py` lists every security-related defect with the OWASP or Other column, the OWASP class, why it was missed, the recommendation and the artifacts; it counts by class and by release. Render the Markdown with the project's `render_md.py` and add the files to the master index.

## Prevention actions that most projects need (examples from the pilot)
A gate preflight (environment checked before any run); reserved ranges for test data; one shared helper for dates and a lint check for it; a hostile-input test over every route; a by-company access test for every route that takes an identifier; the rollback test for every service that writes more than one row; a branch table for every shared client; no fixed waits in tests; a markup test for forms (`method="post"`).
