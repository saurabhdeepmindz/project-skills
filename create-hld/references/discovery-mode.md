# Discovery mode - requirements and design captured before a fixed-bid estimate

Read this when there is **no contract or SOW yet** and the requirements and design are being captured first
(for example under time-and-material), so that the effort can be estimated and a fixed-bid price offered.
Set with `engagement=discovery` (front matter `engagement: discovery`). It is the usual case when the HLD is
built from the output of a requirements tool: an FRD and the material that comes with it.

## 1. Inputs

The baseline is the **requirement set**, not a contract:
- the FRD (or PRD) with its modules, features, requirement numbers, open issues and customer queries;
- the material produced with it: workflows / swimlanes, information architecture per role, life-cycle or
  state diagrams, wireframes or clickable screens, the customer-inputs register;
- existing team work (an earlier HLD, POC code, structure notes) - used as given, see `contract-mode.md` §3.

When an FRD master file (JSON) is available, read modules, actors, screens, workflows and requirement
numbers from it instead of retyping them; the HLD must use the same numbers (FR-nnn, WF-nn, W-n, CQ-nn, OI-nnn).

**Precedence:** user-stated > FRD (and its companion material) > answers from the team > existing team work
> skill default. Where the FRD and the team's earlier work disagree, list the point (see §3) and follow the
answer the user gives; until it is answered, follow the FRD.

## 2. What changes in the document

| Area | Discovery mode |
|---|---|
| §1 | **Inputs used** table (FRD version, workflows, IAs, wireframes, team work) in place of *Contract coverage*. A note that this HLD, with the FRD, is the basis for the effort estimate and the fixed-bid commercials, and becomes the baseline once the client signs it off. |
| Labels | `labels=customer`: suggestions carry `[S]` and show in the suggestion colour; colour note on the cover. |
| Defaults | Applied (there is no contract to protect), but every default that affects the client's cost, hosting, responsibilities or service levels is marked `[S]` **and** listed in *Confirmations needed from the client*. |
| Hosting | When the client has not decided: AWS (region near the users) is Option A and on-premise is Option B (§7.6). |
| §9.2 | `Not applicable - no contract stack; differences from the team's earlier work are in Gaps & Assumptions G.4.` |
| Gaps | Five lists: G.1 Open design decisions · G.2 Assumptions · G.3 Client queries · G.4 **Differences from existing team work** · G.5 **Confirmations needed from the client** |
| Appendices | A Data dictionary (`datamodel=tables`) · B **Estimation drivers** · C **Client questionnaire** (status of each standard question) · D Linked material |

## 3. Differences from existing team work (G.4)

| ID | Topic | Team work says | FRD says | Decision (who, when) | What the HLD does |
|---|---|---|---|---|---|

Typical rows: who signs in, who performs a step, formulas, names of screens or states, stack inconsistencies,
items the team dropped or added. Offer the list to the user as a spreadsheet with a column for the team's input
before writing the HLD; record the answers here. Items that change the FRD are also listed as "FRD to be updated".

## 4. Confirmations needed from the client (G.5)

Everything the HLD **assumed on the client's behalf** and that the estimate depends on: hosting option, region,
service levels (availability, RPO / RTO, response times), volumes and concurrency, retention, security testing,
licences, who operates what. One row per item:

| ID | Section | Item to confirm | Value used in this HLD | Source of the value | Effect if different |
|---|---|---|---|---|---|

G.3 (client queries) is for things the HLD **cannot** decide without the client; G.5 is for things it has
decided and needs confirmed.

## 5. Estimation drivers (Appendix B)

A sizing table per module that the estimator can use directly. Counts only - no hours or prices unless asked.

| Module | Screens (drawn / proposed) | Requirements | Workflows | Rules / formulas | Integrations | Tables | Complexity notes |
|---|---|---|---|---|---|---|---|

Then platform items that are not modules (sign-in, rights, audit, notifications, deployment, CI/CD, data
migration, performance testing) with a one-line scope each, and the open decisions that would change the size.

## 6. Client questionnaire (Appendix C)

Use `client-questionnaire.md`. For each standard question show: answered (with the answer and its source),
assumed (value used, listed in G.5) or open (raised in G.3). The site also gets the questionnaire as a page.
