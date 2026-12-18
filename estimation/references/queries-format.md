# Customer queries — format

The queries document is prepared separately for each project, in the format that suits the project, and copied into
the estimate **as written**. Three ways to bring it into 17_Customer_Queries (`scripts/import_queries.py`):

- `--format source` — keep the project's own columns exactly (header and order); `--status-col` names the status column
  used to keep open questions only.
- `--map columns.json` — map the project's columns onto the example columns below by header name
  (`{"Question": "Query text", "Status": "State"}`).
- default — match the example columns below by name / alias; unmatched source columns are kept at the right and
  listed so they can be confirmed with the user.

The register in 17 is sized to the number of questions. Example format (the "Open questions" sheet of an RTM
workbook, one tracker for all modules) — an example, not a rule:

| # | Column | Content |
|---|---|---|
| 1 | `#` | ID — e.g. Q1–Q8 (customer's own), DQ-n (raised by Deepmindz), LT-n (customer technical team), SOW-Qn |
| 2 | `Module` | Module / component it belongs to (e.g. "Module 1", "Platform (all modules)") — used for filters and counts |
| 3 | `Question` | Plain words with an example or the options, then a new line starting `Technical:` for IT / architects |
| 4 | `Priority` | `High – Impacts estimate` · `Medium – Behaviour change` · `Low – Label change` (see "Priority" below) |
| 5 | `Why it matters` | Impact on scope, effort or design |
| 6 | `Affects (data sets)` | Data sets / entities affected |
| 7 | `Related RTM rows` | Requirement IDs |
| 8 | `Related workflows / features` | Workflow / feature IDs |
| 9 | `Raised in` | Where it came from (document, call, review) |
| 10 | `Prototype evidence` | What the prototype / mock-up shows |
| 11 | `Status` | `Open — <who>` · `Answered — <answer, source, date>` · `On hold` · `Merged into Qn` |
| 12 | `To be answered by` | e.g. "<Customer> business", "<Customer> technical team" |
| 13 | `Assumed until answered · needed by` | The assumption the estimate uses until it is answered, and the date / phase it is needed by |

## Priority — say what the answer can change

Every query gets a priority, and the label carries its meaning so the customer and the team see at once why it matters.
A bare High / Medium / Low is not enough. Never leave it blank.

| Priority | Use when the answer … | Examples |
|---|---|---|
| `High – Impacts estimate` | can change scope, effort, cost or timeline noticeably | a feature, screen, module or integration added or dropped; hosting; SSO; data volumes, performance or recovery targets; a rule engine's scope |
| `Medium – Behaviour change` | changes how a feature works but not the size of the work | a rule or formula detail, who may approve, a flow step, a validation |
| `Low – Label change` | changes only a label, wording, layout or a default value | a field name, a tile on a landing page, a default threshold or retention value |

- Rate by the effect on the estimate, not by how urgent the customer feels it is. A query whose source already carries a
  priority (e.g. an HLD query table) is re-rated on this scale so the register is consistent; note the original where it differs.
- The words may be adapted per project; keep three levels in this order. `import_queries.py` maps plain High / Medium / Low
  onto the labels (`PRIORITY_SCALE`), colours them (light red / amber / green) and the budgetary "Open queries" sheet counts
  the queries per priority and explains the scale.
- The assumption column must hold an assumption (what the estimate uses until the answer comes), never the priority.

Header row: the first row containing `#` and `Question` (title / notes rows above it are allowed).

**Into the estimate:** `scripts/import_queries.py` writes these columns into `17_Customer_Queries` (open questions only by
default; `--status all` for all). Other layouts: columns are matched by name; unmatched source columns are kept at the right
and must be confirmed with the user.

**Into the budgetary workbook:** "Open queries" (counts per component, per answering team and per priority, with the priority scale) and "Open queries list"
(same columns + "Component"), from `QUERIES` in budget_config.py. Only questions addressed to the customer; check the wording
does not expose the customer's internal challenges.

**Web page:** `scripts/queries_to_html.py` — search, multi-select filters (Module, Priority, Status, To be answered by), counts,
"Technical:" line in grey, link to the Excel, filter state kept in the page address (layout of the online RTM questions tab).
