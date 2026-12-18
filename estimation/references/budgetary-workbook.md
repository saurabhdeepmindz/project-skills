# Budgetary workbook — rules

An **independent** Excel for the customer, built by `scripts/build_budgetary.py` from `budget_config.py`.
Values are copied from the recalculated internal estimate(s); there are **no links** to the internal files.

## Sheets
Summary (key figures, main conditions, contents) · Scope (included / optional / not included per component) · Requirements
baseline (when 01A has anything other than "Not done / In this estimate") · Sizing
(screens, roles, features, workflows, APIs, engine / reporting layers, data, AI, integrations, requirements traced, scale) ·
Effort (person-days and person-months per phase: requirements & design, development, testing, UAT, go-live & hypercare) ·
Commercials (amount placeholders per currency, totals, optional lines, payment milestones with dates and amounts) · Timeline
(per component, phases, holiday table, Gantt) · one team-loading sheet per component and per option · Not included (running
costs and third-party items) · <Customer> provides · Assumptions · Terms (accuracy range input, validity) · Delivery approach ·
Open queries · Open queries list.

## Rules
- Sizes follow the estimates: any number of components, roles, weeks and milestones (read from the sized estimates).
- Customer-safe: no hours, no grades, no rates, no team cost; PM / QA lead / architecture add-ons and the fixed-bid buffer are
  spread pro rata over the phases (not shown as lines). Team sheets show FTE per role, person-days, person-months only.
- The user may delete "Effort" or the team sheets: Commercials and Summary hold effort as values, so nothing breaks.
- Amounts: yellow input cells per currency (default INR, AED, USD); totals and milestone amounts show "[ to be filled ]" until
  filled. Never invent figures.
- A mandatory platform carried inside the first module's estimate can be shown as its own component with `split_rows`
  (03 / 04 row codes) and `split_integ` (05 endpoint keywords); the split part also takes DevOps and security / performance.
- Options: `OPTIONS` = option twin vs base; person-days = difference of grand totals; option team sheet shows the base team
  and the option's extra people separately; summary = base + option + buffer.
- Timeline and milestones can be read from the estimates (`{'auto': workbook}`), so dates always match 12 / 15.
- Weeks only (no calendar dates): set `weeks_only=True` in `META`. Timeline, milestones and team loading then show weeks from
  kick-off (T0 = week 1); the team sheet's "Week starting" row becomes "Month from T0". Use it when the kick-off date is not agreed.
- Requirements baseline: copied from 01A of the first component's estimate (or `REQUIREMENTS_BASELINE = dict(workbook=…,
  notes=[…])`): deliverable, status, commercial basis ("Included at no cost" for investments), evidence, signed off by, effort
  in person-days; unused spare rows and "Not needed" rows are left out. Rename the first phase with `RD_PHASE_NAME` (e.g.
  "Sprint 0 and build preparation") and its description with `EFFORT_RD_TEXT`.
- Holidays: the development team's calendar; single days absorbed; show the holiday table only if useful.
- Each change set = new version (v0.1, v0.2 …); never overwrite.
- HTML version only after the user approves the Excel (`sheet_to_html.py`, `queries_to_html.py`).
