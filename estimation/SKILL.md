---
name: estimation
description: Build a Deepmindz fixed-bid effort estimate (Excel, formula-driven, sized to the project - any number of modules, services, endpoints, screens, sprints, milestones and roles) for any bespoke software project from its FRD, high-level design, screen list, mock-ups and queries document — plus the team ramp-up, module map, customer queries, a separate customer-facing budgetary workbook and HTML pages. Use for "estimate", "effort", "budgetary quote", "team loading" or "ramp-up" requests on a new or existing presales opportunity.
---

# Estimation (Deepmindz fixed-bid toolkit)

Produces and maintains two Excel files per opportunity:

1. **Internal estimate** — `Deepmindz_Estimation_<CUST>_<PROJECT>_<Phase>_v<n>.xlsx`, built from
   `template/Deepmindz_Estimation_Toolkit_Template_v5.xlsx`. Formula-driven: Claude classifies, the workbook computes.
   **Sized to the project:** the template's counts (7 business modules, 6 platform services, 6 endpoints, 43 screens,
   8 sprints, 10 milestones, 12 roles, 32 weeks …) are only a worked example. The project has as many modules, services,
   endpoints, screens, sprints, milestones, roles, tasks and register rows as its FRD / HLD / screen list say;
   `scripts/size_layout.py` sizes every sheet to them and keeps every formula and total working.
2. **Customer-facing budgetary estimate** — `<CUST>_<PROJECT>_Budgetary_Estimate_v0.<n>.xlsx`, an independent file whose
   values are copied from the internal estimate(s). No links, no hours, no grades, no rates.

Optional outputs: option twins (`..._v<n>-<option>-option.xlsx`), HTML pages of a sheet (team loading) and of the open
queries, and a programme Gantt image.

## Ground rules (from the user's working agreements — follow strictly)

- **Views first.** For new input or questions give the analysis and open questions only. Create or change files only after
  the user says "go ahead". If the user says "don't update, just give views", touch nothing.
- **New version for every change set**; never overwrite an earlier version (`_v2`, `_v3` …; budgetary `v0.2` …).
  A rendering-only fix of an unapproved file may be made in place — say so.
- **LLM for classification, engine for math.** Never type hours into totals. Only blue input cells and labels are written.
- **Rates and percentages** in `00_Assumptions`, `01_Estimation_Basis` and `Formula_Basis` stay as in the template
  unless the user approves a change.
- **No phases in the sources → Phase 1.**
- **Customer queries** are copied **as written** from the project's queries document (never reworded), in the format the
  project uses (the 13-column format in references/queries-format.md is an example).
- **Every query carries a priority that says what the answer can change** — `High – Impacts estimate`,
  `Medium – Behaviour change`, `Low – Label change` (references/queries-format.md "Priority"); never blank, and the
  priority never goes into the assumption column. The budgetary workbook shows it and counts the queries per priority.
- **Structure follows the project, the method does not change:** group modules, services and screens the way the
  project's documents do — never force them into the template's counts; rates, percentages and checks stay the same.
  A few parts keep a fixed structure (06 Table 2, the cutover row, 07 / 08 / 09 lines, 11 segments); if the project
  needs them different, change the rows and the formulas that read them, recalculate, check and note it in README.
- **Requirements baseline (01A, template v4):** every requirements-phase deliverable has a status (Signed off / Done,
  awaiting sign-off / Partly done / Not done / Not needed) and a commercial basis (In this estimate / Separate agreement /
  Investment, not charged). Status sets the effort % (awaiting sign-off 20 % by default — an input); a separate agreement
  is 0 hours; an investment stays in plan and timeline but out of the price. Zero hours need evidence. Signed-off items
  still appear (transparency); changes to them are change requests. Build preparation that remains — backlog, sprint
  plan, low-level design, test cases — is estimated; with a Sprint 0, LLD and test cases run one sprint ahead.
- **Default requirements-phase artefacts (01A, template v5):** FRD, System Overview, Functional Landscape, Statechart, Core
  Business Concepts / Terms, Information Architecture, Workflows, Wireframes, High-Fidelity Mock-ups, Epics, User Stories,
  High-Level Design, Database Design – ERD — each with its own standard hours (counts × hours for statecharts, roles,
  workflows; shares for epics / stories, wireframes / mock-ups, HLD / ERD) — then build preparation (NFR, screens list,
  design system, sprint plan, LLD, test strategy, test cases) and two spare rows. Mark what was signed off or partly done.
- **Contents and legends:** the workbook opens on "Contents" (link, purpose, inputs → outputs, audience per sheet); every
  sheet has a legend on the right (colour key, every column: meaning and how it is derived) and hover notes on its
  headers (`scripts/sheet_guides.py`, applied last by every script that changes the workbook).
- **Milestones are linked:** each payment milestone takes its week from a row of 12 (Kick-off, RA, Sprint n, UAT n,
  Security, Performance, Final UAT, Go-Live, Hypercare). A new milestone needs its link; re-check links when sprints change.
- **Holidays: the development team's calendar** (India by default). Single public holidays are absorbed; only a
  multi-day break (e.g. Christmas / New Year week, if the user wants one) goes into 00_Assumptions rows 147–148.
  Do not move dates for the customer's country holidays unless the user asks.
- Customer documents never show team structure, grades, rates or hours; never mention another customer or the
  customer's internal challenges. Fixed-bid amounts stay placeholders unless the user gives figures.
- After every workbook change: recalculate, run `scripts/check_estimate.py`, report the checks (references/checks.md).
- Deliver into the opportunity folder and give folder + file name in one line.

## Inputs to ask for (intake)

Ask in one message (AskUserQuestion when available) only for what the sources do not answer:
1. Source documents: FRD / PRD, HLD, screen list or mock-ups / wireframes, SOW or RFP, workflows — paths, with page refs.
2. The **queries document** (its own format; references/queries-format.md is an example) and which sheet holds the questions.
3. Kick-off date, phases (default Phase 1), modules to estimate separately, optional lines (each becomes an option twin).
4. Tech stack and hosting; team location (holiday calendar; default India); any planned multi-day break.
5. **Requirements done before kick-off?** Was any requirements / design work (FRD, landscape, IA, workflows, wireframes,
   mock-ups, design system, ERD, HLD, NFR) delivered before kick-off — under which agreement (e.g. separate T&M), and what
   is signed off (document, version, date, by whom)? Can development start after a short Sprint 0 (default 2 weeks)?
   Should any work be an investment (not charged)? The answers fill 01A_Requirements_Baseline (BASELINE in project.py).
6. Payment milestones (as many as agreed; the template's 8 are an example) and hard date constraints. When the
   requirements were paid separately, M1 becomes "Sprint 0 sign-off" with a smaller share; front-load where possible.
7. Whether a budgetary workbook is needed now, and its currencies (default INR, AED, USD placeholders).

## Workflow

1. **Extract (views only).** From the sources list personas, business modules, platform services, screens and external
   integrations with page references. Group them into business modules (B1, B2 …) and platform services (P1, P2 …) —
   as many as the project needs (the template's 7 + 6 are an example). Flag implied screens / masters and every gap
   that needs a customer query. Wait for approval. Read references/sheet-guide.md for what each sheet must contain.
2. **Complexity proposal (views only).** None/Low/Medium/High per module for FE, BE, integration and UX, endpoint complexity,
   additional BE units for headless engines — one-line reason each. Wait for approval.
3. **Build v1** (after "go ahead"):
   - copy `examples/sample_project/project.py` → `<opportunity>/estimation/project.py`; fill every value from the sources
     as lists of any length (BUSINESS, PLATFORM, SCREENS with sprint mapping — count per module must equal 02 —
     ENDPOINTS, TIMELINE, UAT_EVERY, BASELINE / BASELINE_PARAMS (01A codes RB-01..RB-22; counts of statecharts,
     roles, workflows; sprint0=True with TIMELINE {136: 2} for a Sprint 0), MILESTONES linked by name, ASSUMPTIONS, OUT_OF_SCOPE, AI_IDEAS, DEVOPS rows (last =
     production cutover), GRADES, ARCH_TASKS / QA_TASKS, REPLACE for stack wording);
   - `python3 scripts/build_estimate.py project.py template/Deepmindz_Estimation_Toolkit_Template_v5.xlsx est_a.xlsx`
     (sizes every part to the lists, then fills; prints the size of each part);
   - team: write `team.json` (`"team"`: one entry per role the project needs × 5 segment FTEs; see make_team.py docstring)
     and run `python3 scripts/make_team.py est_a.xlsx est_b.xlsx team.json` — sizes the role rows, rebuilds the holiday row
     and 11B (one column per week, holiday week 0, People on board, person-day / person-month rows, plan line, summary
     block, 2 charts);
   - queries: `python3 scripts/import_queries.py est_b.xlsx est_c.xlsx <queries.xlsx> --sheet "<sheet>" --customer "<name>"`
     with `--format source` to keep the project's own columns, or `--map` / the default 13-column example (open questions
     only by default; report any source column that did not map);
   - module map (when the SOW / FRD has feature IDs): `python3 scripts/add_module_map.py est_c.xlsx <final>.xlsx module_map.json v1`;
   - recalculate: `python3 /mnt/skills/public/xlsx/scripts/recalc.py <final>.xlsx 150` (or LibreOffice headless);
   - `python3 scripts/check_estimate.py <final>.xlsx` — fix any FAIL (team FTEs for capacity ±15 %, 11A tasks ±10 %,
     06 DevOps rows for 2–5 %), then rebuild. NOTE lines (09 layer-share bands) are advisory: report them.
   - `python3 scripts/fix_tables.py <final>.xlsx` (Excel table check / repair) before delivering.
4. **Team rebalance.** Capacity must sit a few per cent above planned effort (within ±15 %), loaded where the work is:
   most FTE in the sprints, a small fix team in final UAT, core team in hypercare. Compare the 11B plan line with the
   capacity line. Re-run make_team.py after any change to the team or the timeline.
5. **Options.** For each optional line make an option twin: a project file that imports the base and changes only the
   affected module rows (example: `project_option_offline.py`) and a team json that **adds the option's own people**
   (never let the option silently use the base team's spare capacity). Option price = option grand total − base.
6. **Budgetary workbook** (when asked): copy `examples/sample_project/budget_config.py`, fill texts from the SOW / FRD,
   point it at the recalculated estimates, then
   `python3 scripts/build_budgetary.py budget_config.py <out>.xlsx`, recalculate, `fix_tables.py`, render-check.
   Rules: references/budgetary-workbook.md. If the kick-off date is not agreed, set `weeks_only=True` in `META` (weeks from T0, no dates).
7. **Timeline chart / HTML** (when asked):
   - Gantt: `python3 scripts/make_gantt.py gantt.png --est "Name|estimate.xlsx|0" [--est ...] --holidays holidays.json`
   - a sheet as a web page: `python3 scripts/sheet_to_html.py <xlsx> "<sheet>" <out.html> [--drop-cols B]`
     (drop column B = Grade for customer-facing 11B pages; budgetary team sheets are already customer-safe)
   - open queries page: `python3 scripts/queries_to_html.py <queries.xlsx> <out.html> --xlsx-link <file>`
   Check every HTML at 1280 px and 390 px (no horizontal page scroll, no JS errors).
8. **Close the change set:** version + README note, checks reported, files delivered, MEMORY.md of the opportunity updated.

## Files in this skill

| Path | Purpose |
|---|---|
| `template/Deepmindz_Estimation_Toolkit_Template_v5.xlsx` | Generic workbook (Contents + 28 sheets incl. 01A requirements baseline, a legend on every sheet; v3 / v4 kept for older files) with sample values that pass every check; blocks and fixed cells carry names so it can be sized |
| `template/Deepmindz_Estimation_Toolkit_Template_v2.xlsx` | Previous template (same sheets, no names) — still accepted by the scripts |
| `scripts/size_layout.py` | Sizes every repeating part (groups `bus`, `plat`, `integ`, `devops`, `grade`, `role`, `arch`, `qa`, `sprint`, `milestone`, `screens`, `assump`, `queries`, `oos`, `ai`, columns `week`); `--show` prints the sizes |
| `scripts/xlgrow.py` | Excel-like row / column insert, delete and copy for openpyxl (formulas, totals, merges, formats, validations, names) |
| `scripts/selftest_sizes.py` | Grows and shrinks every group of a template and checks it still computes |
| `scripts/build_estimate.py` | Sizes the template to `project.py`, then fills it (inputs and labels only) |
| `scripts/make_team.py` | Team plan (any number of roles), holiday row, 11B rebuild (any number of weeks) with summary, plan line and charts |
| `scripts/import_queries.py` | Copies queries into 17_Customer_Queries — the project's own format, a column map or the 13-column example (with Priority) |
| `scripts/add_module_map.py` | "Module map" sheet: estimate rows → features, screens, workflows |
| `scripts/check_estimate.py` | Standard checks after recalculation |
| `scripts/phase_effort.py` | Effort per phase (and optional split of a mandatory platform) for the budgetary workbook |
| `scripts/build_budgetary.py` | Customer-facing budgetary workbook from `budget_config.py` |
| `scripts/make_gantt.py`, `sheet_to_html.py`, `queries_to_html.py` | Programme chart, sheet → HTML, queries → HTML |
| `scripts/fix_tables.py` | Excel table check / repair (avoids the "We found a problem" prompt) |
| `scripts/make_template_v2.py` … `make_template_v5.py` | How templates v2–v5 were made (provenance; v4 adds 01A, v5 the default artefact list, Contents and legends) |
| `scripts/sheet_guides.py` | Contents sheet and the legend / header notes of every sheet (texts per sheet in one place) |
| `scripts/build_budgetary_rows.py` | Row look-ups (12 by code, 15 milestones) shared by the budgetary and Gantt scripts |
| `examples/sample_project/` | Complete worked example: project.py, team.json, option twin, module_map.json, queries, budget_config.py, `run_sample.sh` |
| `references/` | sheet-guide.md (purpose and contents of every sheet), methodology.md, checks.md, queries-format.md, budgetary-workbook.md, pitfalls.md |

Read `references/sheet-guide.md` and `references/methodology.md` before the first estimate in a session and
`references/pitfalls.md` before editing any workbook. Every count mentioned in the references is an example.
