# Sheet guide — what each worksheet is for and what it should contain

Read this before filling an estimate. Every number of rows below (modules, services, endpoints, screens, sprints,
milestones, roles, tasks, register rows, weeks) is **only an example from the template**. A project has as many as it
needs: `scripts/size_layout.py` sizes every repeating part of the workbook to the project (it is called by
`build_estimate.py`, `make_team.py` and `import_queries.py`), keeps every formula and total working, and moves the
defined names (`blk.<group>.<n>`, `anc.<name>`) that the scripts use to find the rows.

Conventions in every sheet: **blue text on yellow** = input (written by the scripts or by hand); **black** = formula
(never type over it); **green** = link to another sheet; light-blue fill = subtotal; navy = grand total / banner.
Totals are always formulas — Claude classifies, the workbook computes.

How to see the current size of each part of a workbook: `python3 scripts/size_layout.py <file.xlsx> --show`.

---

## Fixed parts and linked rows — guidelines for a project

- **Fixed structure** (kept as in the template because other formulas read them by position): 06 Table 2 (four rows —
  OWASP implementation, security testing, performance testing, scalability testing), the last row of 06 Table 1
  (production cutover), the line items of 07, the layers of 08 and 09, the five phase segments of 11. When a project
  needs a different structure here (e.g. no scalability testing, two cutover lines, an extra line item), change the
  rows **and the formulas that read them** (07, 08, 09, 11B plan line), then recalculate and run check_estimate.py.
  Record the change in the README notes of that version.
- **Linked milestones:** each payment milestone in 15 takes its week and date from a row of 12 (its link: Kick-off, RA,
  Sprint n, UAT n, Security, Performance, Final UAT, Go-Live, Hypercare). When a milestone is added, give it a link to
  the 12 row whose end it marks (`MILESTONES` in project.py); when sprints or UAT windows change, check every
  milestone still points at the right row. 10_Executive_Summary lists the milestones from 15 by formula.

## README
- **Purpose:** title, reference key, how to use the workbook, colour legend, sheet index, notes per version.
- **Contains:** the title line (customer — project · phase · version), the key (`SRC1 = <document>` · `A##` · `Q##`),
  the notes of this estimate (newest first, one line per change set).
- **Inputs:** `PROJECT`, `KEY`, `README_NOTES` in project.py; make_team.py / add_module_map.py add a note per version.

## 00_Assumptions
- **Purpose:** every rate, percentage and timeline parameter the formulas use — the single place to change the method.
- **Contains:** hours per screen by complexity (FE, BE, requirement elaboration, UX, integration, platform hook-up),
  responsive uplift, testing / UAT / go-live percentages, PM / QA lead / architect add-ons, fixed-bid buffer,
  design-phase hours (PRD, NFR, screens list, HLD, branding, user guides), Sec 19 timeline (kick-off date, RA weeks,
  sprint length, sprints used, UAT weeks, test weeks, final UAT, go-live, hypercare, overlaps), holiday break.
- **Rules:** rates and percentages stay as in the template unless the user approves a change (`RATES`).
  `B138` (sprints used) is an input; the sprint rows of 12 / 14 are sized to it.
- **Inputs:** `RATES`, `KICKOFF`, `TIMELINE`, `TIMELINE_NOTES`, `HOLIDAY`, `DESIGN_NOTES`.

## 01_Estimation_Basis
- **Purpose:** industry reference ranges that justify the rates. Reference only; no project data.

## Contents (template v5)
- **Purpose:** first sheet; one row per worksheet with a link, purpose, inputs → outputs and audience (internal sheets in
  red — never share them). Every sheet has a "← Contents" link at the top of its legend.
- **Legends:** on every sheet, to the right of the table — colour key, purpose, and one line per column (meaning and how
  the value is derived), plus a hover note on each header. Texts live in `scripts/sheet_guides.py` (edit there, not in the
  workbook); the scripts remove and re-apply them, so row inserts never split a legend.

## 01A_Requirements_Baseline (template v4; default artefact list v5)
- **Purpose:** what of the requirements phase was signed off or partly done before kick-off, and what this estimate still
  includes — full transparency for the customer and the team. Ask at intake: which artefacts exist, under which agreement,
  signed off by whom and when; can development start after a short Sprint 0?
- **Status → effort %:** Signed off 0 %, Done awaiting sign-off 20 % (input), Partly done 50 % (input), Not done 100 %, Not
  needed 0 %. **Commercial basis:** In this estimate · Separate agreement (0 hours, costed elsewhere, e.g. T&M) ·
  Investment (hours kept in plan / timeline, out of the price).
- **Default list:** A — FRD (RB-01), System Overview (02), Functional Landscape (03), Statechart (04), Core Business
  Concepts / Terms (05), Information Architecture (06), Workflows (07), Wireframes (08), High-Fidelity Mock-ups (09), Epics
  (10), User Stories (11), High-Level Design (12), Database Design – ERD (13); B — NFR (14), screens list (15), design
  system (16), sprint & release plan (17), low-level design (18), test strategy (19), test cases (20); C — 2 spare rows.
- **Standard hours (parameters, blue):** FRD, NFR, screens list, HLD, design system from 00 Sec 17 (ERD = 20 % of the HLD
  hours); system overview 8 h, functional landscape 8 h, concepts 8 h; statecharts count × 4 h; IA roles × 4 h; workflows
  count × 6 h; wireframes 40 % / mock-ups 60 % of the per-screen UX hours; epics / user stories = the per-screen
  requirement hours split by 00 Sec 13 (epic share); LLD 12 h per module / service; sprint plan 16 h; test strategy 0 when
  the QA lead add-on covers it; test cases 30 % of functional testing (moved from 7.1).
- **Flows:** epics / user stories and wireframes / mock-ups multiply the per-module hours of 03 / 04 (cols T, U → E, F);
  the others feed 07 lines 1.2 (FRD + artefacts RB-01..07), 1.3, 1.4, 1.5, 1.6, 2.1 (HLD + ERD), 2.2, 3.1, 5.1; 08 row 10
  takes the net. Summary: hours in estimate, saved against the standard, investment incl. add-ons, chargeable grand total.
- **Rules:** zero hours need evidence (check_estimate); signed-off items stay listed; changes to them are change requests.
  With a Sprint 0 set 00 row 136 (e.g. 2), `BASELINE_PARAMS sprint0=True` and team.json `rd_upfront`.
- **Inputs:** `BASELINE` (codes above), `BASELINE_PARAMS`.

## 02_Module_Inputs — the dial sheet
- **Purpose:** one row per business module and per platform service, with the drivers of the estimate.
- **Contains (per row):** name starting with its code (B1…, P1…), type, phase, web and mobile screens, complexity per
  layer (FE, BE, AI, integration — None / Low / Medium / High), wireframes already done (information only from
  template v4 — 01A sets the effort), additional back-end units
  (headless engines, schedulers, sync jobs), UX / wireframe complexity, notes with source references.
- **Size:** as many business modules (group `bus`) and platform services (group `plat`) as the project has — the
  template's 7 + 6 are an example. Group modules the way the FRD / HLD does; do not force them into a fixed count.
- **Check:** screens per module here must equal the screens listed for that module in 13.
- **Inputs:** `BUSINESS`, `PLATFORM` (older files: `MODULES`).

## 03_Phase1_Modulewise / 04_Platform_Services
- **Purpose:** effort roll-up per business module (03) and per platform service (04) by activity: requirement
  elaboration, wireframes and UI / UX, front end web / mobile, back end, AI, intra-module integration, platform
  hook-up, testing, UAT, go-live, total in hours, days, person-months; cols T, U = standard requirement and UX hours
  (template v4), E, F = standard × the 01A effort %.
- **Rules:** all formulas from 02 and 00; one row per row of 02 (sized with it).

## 03A / 03B / 03C — detail sheets
- **Purpose:** requirement elaboration, front-end and back-end hours of each module split into named activities
  (epics, stories, acceptance criteria … / scaffolding, state, API wiring … / APIs, data model, jobs …).
- **Rules:** totals are pulled from 03 / 04 and must show zero variance; activity percentages live in 00.

## 05_Integration_Requirements
- **Purpose:** one row per **external** endpoint (ERP, identity provider, messaging gateway, third-party API …),
  and the integration section (landscape, approach, direction, IDs, version risk, customer dependencies, etc.).
- **Contains (per endpoint):** module, endpoint, protocol, complexity, effort (formula from 00), assumption ID.
- **Size:** as many endpoints as the project has (group `integ`); none → one row "(no external endpoint)" at None.
- **Inputs:** `ENDPOINTS`, `INTEG_SECTION` (labels of column A of the integration section).

## 06_DevOps_MLOps_LLMOps
- **Purpose:** Table 1 — DevOps workstreams (infrastructure only): design, implementation, validation, runbook hours.
  Table 2 — security and performance engineering (OWASP implementation, security testing, performance testing,
  scalability testing). Then the ratio check and the area-by-area basis (named artefacts that add up to each cell).
- **Size:** Table 1 has as many workstreams as the hosting needs (group `devops`); its **last row is production
  cutover** (07 line 9.2 reads it). Table 2 keeps its four named rows (07 lines 6.8, 7.3–7.5 read them). If a project
  needs a different Table 2, change its rows and the 07 formulas that read them (see "Fixed parts" above).
- **Check:** DevOps 2–5 % of the grand total.
- **Inputs:** `DEVOPS`, `SECPERF`.

## 07_Line_Item_Estimate
- **Purpose:** the customer's line items — Requirement analysis & build preparation (1.1 backlog, 1.2 PRD/FRD, 1.3 NFR,
  1.4 sprint & release plan, 1.5 test strategy & test cases, 1.6 other), design (2.1 HLD, 2.2 LLD), screens list, wireframes & UI / UX, branding,
  development (FE, BE, AI, integration, hook-up, external integrations, DevOps, OWASP), testing (functional,
  integration, performance, security, scalability), UAT, go-live, PM, QA lead, architecture, fixed-bid buffer —
  hours, person-days, person-months. All formulas; same structure for every project.

## 08_Consolidated_Dashboard
- **Purpose:** grand total — business modules, platform services, integrations, DevOps, security & performance,
  design-phase deliverables, add-ons and the fixed-bid buffer (under its own heading); DevOps share.
- **Check:** 07 grand total = 08 grand total.

## 09_Reconciliation
- **Purpose:** three methods — bottom-up (08), layer-share benchmark, team plan (headcount × duration) — each within
  ±15 %; layer-share bands are advisory.

## 10_Executive_Summary
- **Purpose:** one page for the customer: headline figures, module list (one row per module of 02, sized with it),
  team pyramid (one row per grade), milestones (one row per milestone of 15). All formulas.

## 11_Team_Plan
- **Purpose:** the grades of the pyramid, the five phase segments (from 12), the holiday break, one row per role with
  grade, skills, headcount and FTE per segment, capacity against planned effort (within ±15 %).
- **Size:** grades (group `grade`) and roles (group `role`) as the project needs.
- **Inputs:** `GRADES`, `TEAM_ROLES` in project.py, or `team.json` for make_team.py.

## 11A_Roles_Responsibilities
- **Purpose:** what each role does; the named-activity lists that justify the Solution Architect and QA Lead add-ons
  (each within ±10 % of its line in 08).
- **Size:** as many named activities as needed (groups `arch`, `qa`).
- **Inputs:** `ARCH_TASKS`, `QA_TASKS`.

## 11B_Team_Rampup (internal)
- **Purpose:** week-by-week FTE per role, people on board, hours, person-days / person-months, cumulative capacity
  against the plan line, summary (planned effort + buffer = grand total), two charts.
- **Size:** one row per role of 11; one column per week of the programme (as many weeks as the timeline gives).
- **Built by:** make_team.py — run it again after any change to the team or the timeline.

## 12_Timeline_Gantt
- **Purpose:** weeks from kick-off for requirement analysis and design, every sprint and incremental UAT window,
  security / performance testing, final UAT, go-live, hypercare and the payment milestones, with the Gantt bars.
- **Size:** one row per sprint and per incremental UAT window (group `sprint`; a UAT window after every
  `UAT_EVERY` sprints, default 2); one row per milestone (group `milestone`); one column per week (`week`).
- **Codes in column A** (used by the scripts): `S1…` sprints, `U1…` UAT windows, `T1` security, `T2` performance,
  `F` final UAT, `G` go-live, `H` hypercare, `M0…` milestones.

## 13_Screen_List_Sprint_Map
- **Purpose:** every screen with its module, source (document and page), assumption and the sprint it is built in;
  then the check of screens per module against 02.
- **Size:** as many screens as the project has (group `screens`); one check row per module (sized with 02).
- **Inputs:** `SCREENS`.

## 14_Sprint_Plan
- **Purpose:** for each sprint — theme, dates (from 12), number of screens (from 13), screens delivered, back-end /
  platform features delivered; the UAT windows; the test, final UAT, go-live and hypercare plan.
- **Size:** follows the sprint rows of 12.  **Inputs:** `SPRINTS`, `TEST_PLAN`.

## 15_Milestones_Payment
- **Purpose:** payment milestones — deliverables / acceptance, week and date (from 12), payment %, cumulative %.
- **Size:** as many milestones as agreed (group `milestone`), total 100 %.
- **Inputs:** `MILESTONES` (each linked to a row of 12 by name: Kick-off, RA, Sprint n, UAT n, Security,
  Performance, Final UAT, Go-Live, Hypercare), `PAYMENT_NOTE`.
- **Linked:** a new milestone needs its link to a row of 12; re-check the links when the sprint plan changes.

## 16_Assumptions_Register / 18_Out_of_Scope / 19_Phase2_AI_Opportunities
- **Purpose:** numbered assumptions (ID, category, assumption, impact if different, linked queries); explicit
  exclusions (item, notes, route: CR / Phase 2 / AMC); AI ideas for a later phase (feature, what, where, value,
  complexity).
- **Size:** as many rows as needed (groups `assump`, `oos`, `ai`).
- **Inputs:** `ASSUMPTIONS`, `OUT_OF_SCOPE`, `AI_IDEAS`.

## 17_Customer_Queries
- **Purpose:** the customer queries, **copied as written** from the project's queries document.
- **Format:** the project's own — `import_queries.py --format source` keeps its columns; the default maps them onto
  the 13-column example format (with Priority) (references/queries-format.md) or a `--map` file. Open questions only by default.

## Formula_Basis
- **Purpose:** plain-English explanation of every formula, to defend the estimate.

## Module map (optional, after 02)
- **Purpose:** each estimate row → features, shared IDs, screens and workflows it covers, with a screen-count check
  against 02 and the items not costed (add_module_map.py).

---

## Groups and blocks (size_layout.py)

| Group | Repeats in | Template example |
|---|---|---|
| `bus` | 02, 03, 03A, 03B, 03C, 10, 13 (checks) | 7 |
| `plat` | 02, 04, 03A, 03B, 03C, 10, 13 (checks) | 6 |
| `integ` | 05 | 6 |
| `devops` | 06 Table 1 + ratio check | 8 |
| `grade` | 11 pyramid, 10 | 5 |
| `role` | 11, 11B | 12 |
| `arch`, `qa` | 11A | 9, 7 |
| `sprint` | 12, 14 (sprint and UAT rows) | 8 sprints + 4 UAT |
| `milestone` | 12, 15, 10 | 10 |
| `screens` | 13 | 43 |
| `assump`, `queries`, `oos`, `ai` | 16, 17, 18, 19 | 47, 6, 19, 9 |
| `week` (columns) | 12 | 32 |

Adding rows copies the row above (formulas move to the new row) and grows every total, range, merged cell,
conditional format, data validation and name that spans the block; removing rows does the reverse.
`scripts/selftest_sizes.py <template>` grows and shrinks every group and checks the workbook still computes.
