# Changelog — estimation skill

## 2.3.2 - 2026-11-20

- Excel "We found a problem with some content" on v2.3.1 files: changing a frozen pane left selections for panes that no
  longer existed. sheet_guides now rebuilds each sheet view cleanly (one selection per pane, one selected tab), and
  check_estimate.py has a hard check "Sheet views clean".

## 2.3.1 - 2026-11-20

- 01A: rows 1-38 were frozen (pane at C39), so on a normal screen the deliverables list below row 38 could not be
  scrolled into view. No frozen pane now, and a "↓ Go to the deliverables list" link in A3.
- Same fix for the older frozen panes that blocked scrolling: 07 (was C26) -> C5, 11 (B35) -> none, 11A (A46) -> A6,
  12 (I58) -> I7; sheet_guides.apply_guides() caps any frozen pane above row 12.

## 2.3.0 - 2026-11-20

Contents, legends and the default requirements-phase artefact list.
- Template v5 (`make_template_v5.py`): "Contents" sheet first (link, purpose, inputs → outputs, audience per sheet);
  a legend on every sheet (colour key, each column's meaning and derivation, "← Contents") and hover notes on the
  headers — `scripts/sheet_guides.py`, stripped before sizing and re-applied last by build_estimate, make_team,
  import_queries and add_module_map.
- 01A default list: FRD, System Overview, Functional Landscape, Statechart, Core Business Concepts / Terms, Information
  Architecture, Workflows, Wireframes, High-Fidelity Mock-ups, Epics, User Stories, High-Level Design, Database Design –
  ERD, each with its own standard hours (new parameters: hours for overview / landscape / concepts, counts × hours for
  statecharts, roles, workflows, wireframe share 40 %, ERD share 20 % of HLD); build preparation rows RB-14..RB-20.
- build_estimate.py: new BASELINE_PARAMS keys; phase_effort.py reads the moved test cases from the 01A summary.
- Sample project on v5; selftest grow / shrink PASS.

## 2.2.0 - 2026-11-20

Requirements done before kick-off — requirements baseline and Sprint 0.
- Template v4 (`make_template_v4.py`; v3 kept for older files): new sheet 01A_Requirements_Baseline — every
  requirements-phase deliverable (RB-01..RB-17) with status, commercial basis (In this estimate / Separate agreement /
  Investment, not charged), effort % (awaiting sign-off 20 % input), evidence and sign-off; summary with the chargeable
  grand total. 03 / 04 get standard requirement and UX hours (cols T, U); the wireframes-done discounts are retired.
- 07: new lines 1.4 sprint & release plan, 1.5 test strategy & test cases (moved from 7.1), 1.6 other, 2.2 low-level
  design; 08 row 10 takes the net from 01A; 09 bands count test cases as testing.
- Intake asks what was done before kick-off, under which agreement, and whether a Sprint 0 can start development early.
- build_estimate.py: `BASELINE`, `BASELINE_PARAMS` (sprint0=True relabels the requirement rows of 12 as Sprint 0).
- make_team.py: finds 07 lines by number (v3 and v4); team.json `rd_upfront` spreads the build preparation that runs
  one sprint ahead into the sprints. phase_effort.py, check_estimate.py (01A checks), selftest_sizes.py updated.
- build_budgetary.py: "Requirements baseline" sheet; `RD_PHASE_NAME`, `EFFORT_RD_TEXT`; investment shown as included
  at no cost. Sample project uses v4 with a small BASELINE.

## 2.1.0 - 2026-11-19

Query priority that says what the answer can change.
- Every query carries a Priority: `High – Impacts estimate`, `Medium – Behaviour change`, `Low – Label change`
  (queries-format.md "Priority", SKILL.md rule). Never blank; never written into the assumption column.
- import_queries.py: `Priority` is a default column (after Question; 13 columns), `PRIORITY_SCALE` / `norm_priority`
  map plain High / Medium / Low onto the labels, cells coloured light red / amber / green.
- build_budgetary.py: "Open queries" counts per priority and explains the scale; "Open queries list" shows Priority
  (coloured) and leaves out example columns that are empty for every question.
- queries_to_html.py: Priority filter by default. Template v3 sheet 17 and the sample queries file carry Priority.
- Tested: sample project unchanged in effort (3,910 h), selftest_sizes grow / shrink PASS.

## 2.0.2 - 2026-11-19

- build_budgetary.py: `META['weeks_only']` — timeline, payment milestones and team loading in weeks from kick-off (T0),
  with no calendar dates (budgetary-workbook.md). Default unchanged; sample project rebuilt and matches.

## 2.0.1 - 2026-11-19

- Guidelines added (SKILL.md, sheet-guide.md "Fixed parts and linked rows", pitfalls.md): the parts with a fixed
  structure may be changed for a project together with the formulas that read them; payment milestones are linked to
  rows of 12, so a new milestone needs its link and links are re-checked when the sprints change.

## 2.0.0 - 2026-11-19

Generic sizes: the workbook follows the project, not the template's counts.
- Template v3: the template v2 sheets with defined names for every repeating block (`blk.<group>.<n>`), the week grid
  (`col.week.1`) and the fixed cells the scripts read (`anc.<name>`); labels no longer name fixed counts or rows.
- New `scripts/size_layout.py`: sizes business modules, platform services, endpoints, DevOps rows, grades, roles,
  architect / QA tasks, sprints with incremental UAT windows (`UAT_EVERY`), milestones, screens, the four registers and
  the Gantt weeks; keeps every formula, total, merged cell, conditional format, validation and name working.
- New `scripts/xlgrow.py`: Excel-like insert / delete / copy of rows and columns for openpyxl.
- New `scripts/selftest_sizes.py`: grows and shrinks every group and checks the workbook still computes.
- `build_estimate.py`: sizes first, then fills; list inputs of any length (`BUSINESS`, `PLATFORM`, `DEVOPS`, `GRADES`,
  `TEAM_ROLES`, `MILESTONES` linked by name, `TEST_PLAN` by key, `SIZES`); no fixed limits. Older row-keyed project
  files still work (same results).
- `make_team.py`: any number of roles (`"team"` list) and weeks; checks' cells published as names.
- `check_estimate.py`, `add_module_map.py`, `phase_effort.py`, `build_budgetary.py`, `make_gantt.py`: read positions
  from the names / row codes instead of template row numbers.
- `import_queries.py`: `--format source` (the project's own columns), `--map columns.json`, `--header-row`,
  `--status-col`; the 12-column format is now only the default example.
- New `references/sheet-guide.md`: purpose and contents of every sheet, with the template counts marked as examples;
  SKILL.md, methodology, queries-format, pitfalls, checks, budgetary-workbook and the prompt kit updated.
- Sample project converted to the list form (6 business modules, symbolic milestone links); same grand total as v1.

## 1.0.0

First version: template v2 (fixed blocks), build / team / queries / module map / checks / budgetary / Gantt / HTML scripts.
