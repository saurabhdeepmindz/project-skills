# Standard `docs/` layout (from the IPL and FDAPI reference projects, v1.2)

| Folder | Holds |
|---|---|
| `MASTER-INDEX.md` | every document and skill output: path, step, status |
| `foundation/` | project foundation, decisions (DR-nn), security baseline; `archive/` |
| `standards/` | coding and documentation standard, back-end and front-end structure, defect severity, dependency schedule |
| `modules/<MOD>/` | `epics stories lld(pseudo-code) subtasks testcases rtm coverage ux test-results-index`, `MODULE-HOME.md` |
| `releases/R<n>/` | `RELEASE.md`, `sprints/S<nn>/{PRD,TASKS,WALKTHROUGH}.md`, `test-results/` |
| `releases/planned/` | plans for work not yet in a release |
| `releases/archive/` | papers replaced by a re-cut |
| `defects/` | register (csv, md, html), reopen log, `fixes/DEF-<MOD>-nnn/`, `archive/` |
| `reports/` | `defects/` (trend), `security/`, `status/`, `csp/` |
| `rtm/` | master traceability matrix |
| `test-data/` | test data index |
| `change-requests/` | internal change register, customer change requests |
| `module-checklist/` | one row per module with its pipeline state |
| `security/` | incident plan, threat notes, evidence |
| `openapi/` | exported OpenAPI and the static Swagger page |
| `publish-site/` | scripts that copy the papers to the review site |
| `TestResults/` | pointer to the per-sprint results |
| `archive/` | earlier versions of project-wide papers |
| `FRD/` | FRD master, HTML, Word, customer queries |
| `HLD/` | HLD versions, diagrams, HTML site |
| `Estimation/` | estimate and budgetary workbooks, queries |
| `HF-Mockups/` | wireframe re-render, high-fidelity mock-ups, reviews |
| `SystemDesign/` | system guide: visual style guide, brand tokens, Storybook |
| `ProjectStructure/` | project structure document and profile |
| `runbook/` | run locally, deploy, operate, recover |
| `Pipeline/` | skill tracker, `runs/` run files, PIPELINE-STATUS |
| `ToDo/` (project root, beside `docs/`) | MASTER-TODO, TODO (running list), DECISIONS-TAKEN, DECISIONS-PENDING, `archive/` |

On the review site (`SOW-HTML/`): `Releases/R<n>/S<nn>/` one page per sprint plus an index, built by `publish-releases-site`; `Standards/`, `Foundation/`, `Epics/`, `Stories/`, `Subtasks/`, `LLD/`, `openapi/`.
