---
name: setup-project-docs
description: Make the standard `docs/` folder tree for any new project (foundation, standards, modules, releases with sprints, defects, reports, rtm, test-data, change-requests, security, openapi, publish-site, archive), with a README per folder and the sprint rules (2 sprints a release, at most 10 tasks a sprint), and check an existing tree against it. The layout comes from the reference project IPL. Version 1.2 (9 Dec 2026).
---

# setup-project-docs (v1.2)

Why: every project had its folders grown by hand. This skill makes the same tree for every new project and checks it, so `/prd`, `/dev`, `/test`, the defect skills and the releases site always find their files in the same place.

## Run
```
python scripts/setup_docs.py --docs <project>/docs --project "<name>" --modules SEC,LGN,PLT   # adds what is missing, never overwrites
python scripts/check_docs.py --docs <project>/docs                                           # layout and sprint rules
```
Use `--dry-run` first on an existing project. Run `setup_docs.py` as the first step of a new project (before epics), and `check_docs.py` at the end of every `/prd` run and before the releases site is published.

## The tree (full list in `reference/layout.md`)
`FRD/ HLD/ Estimation/ HF-Mockups/ SystemDesign/ ProjectStructure/ runbook/ Pipeline/ foundation/ standards/ modules/<MOD>/ releases/ defects/ reports/ rtm/ test-data/ change-requests/ module-checklist/ openapi/ publish-site/ TestResults/ archive/`; `ToDo/` sits at the project root, plus `MASTER-INDEX.md`. Every folder has a README that says what it holds. A module folder has `epics stories lld subtasks testcases rtm coverage ux test-results-index` and `MODULE-HOME.md`.

## Sprint rules (checked by `check_docs.py`)
1. A release holds **2 sprints**, then one UAT week when it has a screen. A different number is the owner's decision and is written in `RELEASE.md` ("changed by the owner").
2. A sprint holds **at most 10 tasks**, counting the baseline task, the closing regression task and, in the second sprint of a release, the release gate task. A bigger bundle is split by dependency layer and story, never accepted as one sprint.
3. Sprint numbers run on across the project (S01, S02 ...) and match the release (R = ceil(S / 2)) unless a release was set to another size.
4. Each sprint has `PRD.md`, `TASKS.md` and (when built) `test-results/` or a Result line that says where its results are.
5. Papers replaced by a re-cut go to `releases/archive/<date>_<what>/` with a README; never delete.

## Related
`prd-from-lld` (makes the sprint papers; must obey rule 2), `publish-releases-site` (one page per release and per sprint), `create-pipeline` (this skill is the first step of a new pipeline), `maintain-rtm`.

## Version history
| Version | Date | Change |
|---|---|---|
| 1.2 | 9 Dec 2026 | Union of the IPL and FDAPI layouts: adds `FRD/ HLD/ Estimation/ HF-Mockups/ ProjectStructure/ runbook/ Pipeline/` (with `runs/`) and `reports/csp/`; at the project root `ToDo/archive/`, `TODO.md`, `DECISIONS-TAKEN.md`, `DECISIONS-PENDING.md`; `check_docs.py` checks the new folders; every `.md` made in `ToDo/` gets an `.html` twin (`scripts/md2html.py`, reusable for any small Markdown file) |
| 1.0.1 | 9 Dec 2026 | Fix: `setup_docs.py` wrote MASTER-TODO.md into `docs/ToDo/`, which `check_docs.py` (rule P3) rejects; it now writes to `ToDo/` at the project root, beside `docs/` |
| 1.0 | 6 Dec 2026 | First version, from the IPL reference project and the FDAPI re-cut (99-card sprint split into sprints of 10 tasks) |
