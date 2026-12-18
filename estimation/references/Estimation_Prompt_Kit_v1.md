> Note (skill v2): every count in this kit (modules, sprints, screens, milestones …) is an example; the workbook is sized to the project.

# Deepmindz Fixed-Bid Estimation — Prompt Kit

Use this kit with **Deepmindz_Estimation_Toolkit_Template_v1.xlsx** for any new bespoke-build estimate.

**Set-up for a new opportunity (5 minutes)**

1. Create the folder, e.g. `<Customer>\opportunity-01\`, with sub-folders `ClientRequirements`, `estimation`, `Queries`, `ReferenceDocument`.
2. Copy the template workbook into `estimation\` and rename it `Deepmindz_Estimation_<CUST>_<PROJECT>_Phase1_v1.xlsx`.
3. Copy **Part A** below into `CLAUDE.md` and **Part B** into `MEMORY.md` in the opportunity folder, and fill in the `<placeholders>`.
4. Connect the folder in Claude and paste the **Kick-off prompt** (Part C). Then run the step prompts in Part D one at a time.

---

## Part A — `CLAUDE.md` (project instructions)

```markdown
# CLAUDE.md — <Customer> · <Project name> · Presales Estimation

## What this project is
Deepmindz Innovations is bidding a **fixed-bid, bespoke build** of <one-line description> for **<Customer legal name>**. <IP ownership: customer owns IP on full payment / other>. Phase 1 <has / has no> AI; AI ideas go to sheet 19 as a Phase 2 value-add.

My role (<Name>, presales): I own every complexity call, percentage and commercial decision. Claude's role: read the source material, extract structure with page references, propose complexity with a one-line reason per layer, flag gaps, and build and maintain the estimation workbook. **LLM for classification, engine for math** — Claude never types hours into a total. Every number comes from the workbook's formulas.

## Source documents
Folder: `<full path of the opportunity folder>`

| File | What it is | Cited as |
|---|---|---|
| `<RFP / requirement doc>.pdf` (<n> pp) | <description, date> | **SRC1** |
| `<user manual / existing system doc>.pdf` | <description> | **SRC2** |
| `Deepmindz_Estimation_<CUST>_<PROJECT>_Phase1_v1.xlsx` | Current estimate (built from Toolkit Template v1) | — |

**Reference style:** `SRC1 p3-4, p6` = source 1 pages 3–4 and 6. `A##` = assumption ID (sheet 16). `Q##` = customer query ID (sheet 17). Every sheet that uses these carries the key under its title.

## Estimation methodology (non-negotiable)
1. **Formula-driven, top-down.** Every effort cell is a formula from `00_Assumptions` and `02_Module_Inputs`. No hardcoded totals. Detail sheets (03A/03B/03C) pull from 03/04 and must show zero variance.
2. **Per-screen rates** (hrs/screen) as set in 00_Assumptions: FE Web Low 12 / Med 30 / High 60 plus a 15% responsive uplift; BE Low 14 / Med 30 / High 42; Req Elab 3/4/6; UX 3/6/12; intra-integration 5/10/15; platform hook-up 2/3/4. Do not change a rate without my approval.
3. **Complexity is per module, per layer** (None/Low/Medium/High). AI = None in Phase 1 unless I say otherwise.
4. **UX / Wireframe complexity is its own column (02 col L)**, decoupled from FE. Platform admin and config screens are templated, so they are Low.
5. **Addl BE Units (02 col K)** price back-end work with no screen of its own (workflow engine, signing, ERP sync, schedulers) at the module's BE rate.
6. **Testing / UAT / Go-Live = 25% / 10% / 5% of FE+BE.** Testing is split 15% functional + 10% integration. Security, performance and scalability testing are bottom-up rows in sheet 06 Table 2 — set a row to 0 if the SOW excludes it.
7. **Add-ons (% of engineering subtotal):** PM 10%, QA Lead 2% (test management only), Architect 2% (build-phase governance only; HLD costed separately). **Fixed-bid buffer 10%, under its own heading** — never hidden inside another line.
8. **DevOps stays within 2–5% of the grand total.** Sheet 06 Table 1 is infrastructure only.
9. **Reconciliation (sheet 09):** bottom-up, layer-share benchmark and team plan — each within ±15%.
10. **Named-activity check (sheet 11A):** Architect and QA Lead task lists within ±10% of their % lines in 08.
11. Wireframes-done discount exists but is applied only if wireframes already exist.

## Workbook structure
README · 00_Assumptions · 01_Estimation_Basis · 01A_Requirements_Baseline · 02_Module_Inputs · 03 / 03A / 03B / 03C · 04_Platform_Services · 05_Integration_Requirements · 06_DevOps_MLOps_LLMOps · 07_Line_Item_Estimate · 08_Consolidated_Dashboard · 09_Reconciliation · 10_Executive_Summary · 11_Team_Plan · 11A_Roles_Responsibilities · 11B_Team_Rampup (internal, with resource-loading chart) · 12_Timeline_Gantt · 13_Screen_List_Sprint_Map · 14_Sprint_Plan · 15_Milestones_Payment · 16_Assumptions_Register · 17_Customer_Queries · 18_Out_of_Scope · 19_Phase2_AI_Opportunities · Formula_Basis

Customer line items (sheet 07): Requirement Analysis & build preparation (backlog, PRD/FRD, NFR, sprint plan, test preparation) · Design (HLD + LLD) · Screens List · Wireframes & UI/UX · Branding Design · Development · Testing (Functional / Integration / Performance / Security / Scalability) · UAT · Go Live · PM · QA Lead · Architecture · Fixed-bid buffer — in hours, person-days (8 h) and person-months (168 h).

## Tech stack & delivery assumptions
- Stack: <e.g. Next.js · NestJS · PostgreSQL · Objection.js · Knex.js · AWS (region)>
- Team pyramid: PM (10 yrs), Architect (10), Team Lead (6), Senior Software Engineer (4), Software Engineer (2)
- Timeline (00 Sec 19): kick-off <date, a Monday> → Requirement Analysis <4> weeks (or a <2>-week Sprint 0 when the requirements were delivered before kick-off — sheet 01A) → <6> sprints × 2 weeks → 1-week customer UAT after every 2 sprints (parallel with next sprint) → security testing → performance testing → final UAT <3> weeks → go-live 1 week + hypercare 2 weeks
- Hard date constraints: <e.g. last invoice before 31 March (Indian financial year end)>
- Payment milestones: <e.g. M0 15 · M1 10 · M2 15 · M3 15 · M4 10 · M5 10 · M6 15 · M7 10>
- Security scope: <RBAC testing only / OWASP Top 10>; OWASP, VAPT, CERT-In, GIGW, STQC and other Government of India standards are out of scope unless stated.

## Working agreements
- **When I say "don't update, just give views", do not touch any file.** Give the analysis and wait for approval. Don't create anything until I give the go-ahead.
- Keep a new version file for every change set (`_v2.xlsx`, …). Never overwrite an earlier version. For a what-if, produce a **pair**: standard and `-low-complexity`.
- After any edit: recalculate (LibreOffice headless), confirm **0 formula errors**, 07 ties to 08 (variance 0), 13 screens = 02 screens, payments = 100%, team capacity within ±15%, 11A within ±10%, and report any reconciliation band outside.
- Assumptions register: keep IDs sequential; if you renumber, update every A## reference (queries, screen list, integration notes, summary).
- Customer-facing tone: <e.g. Indian customer — say "Fixed-bid buffer", never "contingency">. Never name another customer or their system in customer documents. Use foundation-first framing in emails.
- Customer documents state that features and screens are **based on high-level discussions and reference documents**, may change during Requirement Analysis, and that any impact is a **Change Request with commercials**. PRD/FRD, HLD and wireframes are produced after signing; development starts only after their sign-off — unless they were delivered and signed off before kick-off (01A requirements baseline), in which case a short Sprint 0 starts development and changes to the signed-off documents are change requests.
- Team structure / resourcing is internal — never in customer documents; timelines and milestones are.
- Save deliverables into the opportunity folder and tell me the file name. Update MEMORY.md after each change set.
```

---

## Part B — `MEMORY.md` (state file, starter)

```markdown
# MEMORY.md — <Project> Estimation · state, decisions and open items
_Last updated: <date> · current version: v1_

## Current numbers
| | Standard | Low complexity (what-if) |
|---|---|---|
| Screens | | |
| Engineering effort (hrs) | | |
| Add-ons (PM/QA/Arch) | | |
| Fixed-bid buffer | | |
| **Grand total (hrs)** | | |
| Timeline | | |

## Module structure (from the sources)
- Business modules: B1 … B7
- Platform services: P1 … P6
- External integrations:
- Personas:

## Customer answers received
1.

## Decision log
- v1:

## Open items
-
```

---

## Part C — Kick-off prompt

> Kindly read CLAUDE.md and MEMORY.md in the connected folder and the source documents listed there, and let me know once you have gone through them. Don't create or change anything until I give you the go-ahead. Also list any files in the folder that the two documents don't mention.

---

## Part D — Step prompts (run one at a time)

**Step 1 — Extract and module map (views only)**
> Don't update, just give views. From the source documents, extract the personas, business modules, platform services, screens and external integrations, each with page references (SRC1 p#). Group them into business modules (B1, B2 …) and platform services (P1, P2 …) — as many as the project has; the template's 7 + 6 are only an example. Flag every screen or master that is implied but not documented, and every gap that needs a customer query.

**Step 2 — Complexity proposal (views only)**
> Propose None/Low/Medium/High for FE, BE, integration and UX per module, and complexity per external endpoint, with a one-line reason each. Propose Addl BE Units for headless engines. Show the proposal as a table; I will approve or change it.

**Step 3 — Build v1 of the workbook**
> Go ahead. Copy the template into `estimation\Deepmindz_Estimation_<CUST>_<PROJECT>_Phase1_v1.xlsx` and fill it with the approved inputs: 02 module rows and notes, 05 endpoints and integration section, 13 screen list with sources and sprint mapping (screen count must equal 02), 14 sprint themes and features, 15 milestone deliverables, 16 assumptions, 17 queries, 18 out-of-scope, 19 AI ideas, 00 Sec 19 timeline parameters and kick-off date, and the README/titles. Replace every <placeholder> and every SAMPLE value. Recalculate and report the checks from CLAUDE.md.

**Step 4 — What-if pair**
> Produce a low-complexity what-if pair (`_v<n>.xlsx` and `_v<n>-low-complexity.xlsx`) with all FE/BE/integration/UX = Low. Report both grand totals, team, timeline and any reconciliation band outside.

**Step 5 — Plan and milestones to a date constraint**
> Re-plan so that <go-live / last invoice> falls before <date>, keeping effort unchanged. Adjust 00 Sec 19 (RA weeks, sprints, final UAT, overlaps), re-map 13 col G, rebalance 11 FTEs to keep capacity within ±15%, update 11A named tasks to stay within ±10%, and show the phase table and milestone dates. Save as a new version.

**Step 6 — Contract / SOW (TOC first)**
> Prepare a Statement of Work for <Customer> using <reference SOW/proposal files>. Share only the TOC first; don't create the document yet. Include: indicative-scope disclaimer in several places; modules, feature list and tentative screen list from the estimate; engagement model with the Requirement Analysis sign-off gate; project plan and milestones; scope of Deepmindz and of the customer; deliverables; assumptions; out of scope (incl. security standards); open client action items from `<Queries file>`; change request process; commercials with a placeholder amount; acceptance with deemed acceptance; IP; hypercare; placeholder general terms if there is no MSA. No team/resource section.

**Step 7 — Customer email**
> Draft the cover email for the SOW with this structure: Headline / In Scope / Deferred to Phase 2 / Not Included / Design Basis / Why This Is the Right Starting Point / Next Steps. Foundation-first framing.

**Step 8 — Internal resourcing view**
> Update the estimate with the latest plan in a new version, refresh 11B_Team_Rampup (week-by-week FTE per role and the resource-loading chart) and report peak FTE, headcount by week and the capacity check.

---

## Checks Claude must report after every workbook change

- 0 formula errors after LibreOffice recalculation
- 07 grand total = 08 grand total (variance 0)
- 13 total screens = 02 total screens; every module check = OK
- 14 "All screens scheduled"; 15 payments = 100%
- 11 capacity vs estimate within ±15%; 11B person-weeks tie to 11
- 11A Architect and QA Lead named tasks within ±10%
- DevOps 2–5% of the grand total; 09 methods within ±15% (list any layer outside its band)

## Notes on the template

- All blue cells are inputs; black cells are formulas — don't overwrite formulas.
- SAMPLE values (33 screens, 13 modules, 6 sprints, 25 weeks from a placeholder kick-off of 4 Jan 2027) are there only so every check passes on open. Replace them.
- Sizes follow the project: size_layout.py sizes the screen list, sprints, weeks, modules, endpoints, roles and registers (references/sheet-guide.md).
- With the sample data, three layer-share bands in 09 show "Outside band" (requirements & design, external integrations, testing + UAT); all three overall methods are within ±15%. Review the bands per project.
- 06 Table 2 carries OWASP implementation and testing hours by default — set them to 0 when the SOW limits security testing to RBAC.
