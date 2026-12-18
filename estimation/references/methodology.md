# Estimation methodology (Deepmindz fixed-bid, template v2)

Carried from the Deepmindz Estimation Prompt Kit and the v9 methodology. Non-negotiable unless the user approves a change.

1. **Formula-driven, top-down.** Every effort cell is a formula from `00_Assumptions` and `02_Module_Inputs`. No hardcoded totals.
   Detail sheets (03A / 03B / 03C) pull from 03 / 04 and show zero variance.
2. **Per-screen rates** (hrs / screen) in 00_Assumptions: FE Web Low 12 / Med 30 / High 60 plus a 15 % responsive uplift;
   BE Low 14 / Med 30 / High 42; Requirement elaboration 3 / 4 / 6; UX 3 / 6 / 12; intra-module integration 5 / 10 / 15;
   platform hook-up 2 / 3 / 4. Kept as worked examples — change only with the user's approval.
3. **Complexity per module, per layer** (one row per module / service the project has) (None / Low / Medium / High). AI = None in Phase 1 unless the user says otherwise;
   AI agents are carried as additional BE units plus OWASP LLM / Agentic rows in 06 Table 2 and LLMOps in 06 Table 1.
4. **UX / wireframe complexity** (02 col L) is separate from FE. Platform admin / config screens are templated → Low.
5. **Additional BE units** (02 col K) price headless back-end work (engines, schedulers, sync jobs, signing) at the module's BE rate.
6. **Testing / UAT / Go-live = 25 % / 10 % / 5 % of FE + BE**; testing = 15 % functional + 10 % integration. Security,
   performance and scalability testing are bottom-up rows in 06 Table 2 (set to 0 if the SOW excludes them).
7. **Add-ons (% of engineering subtotal):** PM 10 %, QA Lead 2 % (test management only), Architect 2 % (build-phase governance;
   HLD costed separately). **Fixed-bid buffer 10 %, under its own heading** — never hidden in another line, never staffed.
8. **DevOps 2–5 % of the grand total** (06 Table 1 is infrastructure only).
9. **Reconciliation (09):** bottom-up, layer-share benchmark and team plan — each within ±15 %.
10. **Named-activity check (11A):** Architect and QA Lead task lists within ±10 % of their lines in 08.
11. **Requirements baseline (01A, template v4)** replaces the old wireframes-done discount: each requirements-phase deliverable
    (default list of 13 artefacts — FRD, system overview, landscape, statechart, concepts, IA, workflows, wireframes,
    high-fidelity mock-ups, epics, user stories, HLD, ERD — then build preparation) gets a status (effort %: signed off 0, awaiting sign-off 20 % input, partly 50 % input, not done 100 %) and a commercial
    basis (in this estimate / separate agreement = 0 h / investment = not charged). Build preparation that remains — backlog,
    sprint & release plan, low-level design (12 h per module / service), test cases (30 % of functional testing, moved from 7.1)
    — is estimated. When requirements were delivered before kick-off, a short Sprint 0 (default 2 weeks) replaces the
    requirements phase and LLD / test cases run one sprint ahead; M1 = Sprint 0 sign-off with a smaller share.
12. **Team (11 / 11B):** capacity = headcount × FTE × weeks per segment (RA, sprints, test week, final UAT, go-live + hypercare),
    net of any holiday break. Compare with planned effort **excluding** the buffer; keep within ±15 % (aim for +3 to +8 %).
    Load the team where the work is (plan line in 11B).
13. **Person-day = 8 h; person-month = 21 person-days = 168 h.** Planned effort + buffer = grand total (11B summary).
14. **Phases:** if the sources define none, everything is Phase 1.
15. **Options:** each optional line is an option twin workbook with its own extra people; option price = difference of grand totals.

## Workbook structure
Contents · README · 00_Assumptions · 01_Estimation_Basis · 01A_Requirements_Baseline · 02_Module_Inputs · (Module map) · 03 / 03A / 03B / 03C · 04_Platform_Services ·
05_Integration_Requirements · 06_DevOps_MLOps_LLMOps · 07_Line_Item_Estimate · 08_Consolidated_Dashboard · 09_Reconciliation ·
10_Executive_Summary · 11_Team_Plan · 11A_Roles_Responsibilities · 11B_Team_Rampup (internal) · 12_Timeline_Gantt ·
13_Screen_List_Sprint_Map · 14_Sprint_Plan · 15_Milestones_Payment · 16_Assumptions_Register · 17_Customer_Queries ·
18_Out_of_Scope · 19_Phase2_AI_Opportunities · Formula_Basis

Customer line items (07): Requirement analysis & build preparation (backlog, PRD/FRD, NFR, sprint plan, test preparation) · Design (HLD + LLD) · Screens list · Wireframes & UI/UX · Branding ·
Development · Testing (functional / integration / performance / security / scalability) · UAT · Go-live · PM · QA Lead ·
Architecture · Fixed-bid buffer — hours, person-days, person-months.

## Sizes follow the project
The template's counts (7 business modules, 6 platform services, 6 endpoints, 43 screens, 8 sprints, 10 milestones,
12 roles, 32 weeks …) are a worked example, not limits. Group modules, services, endpoints, screens, sprints, milestones,
roles, tasks and register rows the way the project's FRD / HLD / screen list does; `size_layout.py` sizes the workbook
to them (sheet-guide.md lists every part). The method above (rates, percentages, checks) does not change with size.

## Reference style
`SRC1 p3-4` = source 1 pages 3–4 · `A##` assumption (16) · `Q##` query (17). Every sheet that uses them carries the key.
