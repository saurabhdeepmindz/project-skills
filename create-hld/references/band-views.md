# Structured views - exact layouts for §3 §4 §5 §6 §7 §13 §17 §18 §19

These sections are rendered from a fixed shape so every HLD looks the same. Fill the shape with the
project's **real** components - short names (they become diagram boxes), specific subtext, no generic
textbook text. A band/layer that does not apply is **kept and marked** with one of the three status labels
(`Not applicable - `, `Deferred - `, `Not required - ` + a one-line reason) rather than deleted.
Diagrams sit inside the section they illustrate (`<!-- diagram: ID | Title -->` + a diagram block).

**Draw each structured view as a band view.** §3, §4, §5, §6, §7 (service catalogue), each §7.6 hosting option and
§17 get a ```` ```bands ```` block that mirrors the headings and bullets below: one band per layer, one tile per
component, the sub-text as the tile's sub-line. The §7.5 flows are ```` ```tierflow ```` blocks. Keep the arrow
(mermaid) diagram of the same view under it. Block syntax: `rendering.md`. Anything inferred goes under that view's **Gaps & assumptions**.

---
## §3 - 50,000-ft System View

Six bands, top-down. Output as `###` headings with bullets:

```
### 1. Access layer
- <channel: Web portal / Mobile app / Admin portal / Public API>
- **Actors:** <human roles from PRD only - never services>
### 2. Core infrastructure
- <cross-cutting SERVICE modules only: Notification, Workflow/Approvals, Audit, Scheduler, Search>
  (NOT databases/CDN/gateway/observability, NOT business modules)
### 3. Core functional modules
- <Module> - <subtitle> [3rd-party] [Phase 2]      <- tags only when true
- **Role & permission model** - RBAC · scopes · access policy
### 4. Integration layer - 3rd party module integrations
- <Module> - <which external it talks to>
### 5. External / 3rd party systems (accessed via secure API gateway)
- **<Category>:** item · item · item
### 6. AI layer - conversational, RAG, multi-LLM
- **Capabilities:** ... · **RAG:** ... · **LLM providers:** ...      (or: _No AI layer in scope._)
```
Then the reference table (one paragraph per cell, 2-4 sentences, project-specific):

| Layer | What it represents | Where it gets unpacked in this HLD |
|---|---|---|
| Access layer | ... | §4 Layered Technical View · §6 Architecture Style & Patterns View |
| Core infrastructure | ... | §9 Technology Stack · §13 Integration Architecture |
| Core functional modules | ... | §5 Detailed Component View · §10 Design Patterns Catalogue |
| Integration layer | ... | §13 Integration Architecture |
| External / 3rd party systems | ... | §11 Auth & Security Design · §13 Integration Architecture |
| AI layer | ... | §12 AI Layer Architecture |

Phase rule: 1 = MVP, 2 = later, 3 = future - from PRD scope/out-of-scope/timeline; default 1.
Single-tenant -> do not add a "Multi-tenant" channel.

---
## §4 - Layered Technical View

Exactly these nine layers, in this order (no extras, none missing):
1 Users & Roles · 2 Presentation / Client Layer · 3 Edge · API Gateway · Security · 4 Authentication & Authorization ·
5 Application Services · 6 AI / ML Layer · 7 Event Bus & Async Messaging · 8 Data Layer · 9 Platform · DevOps · Observability

For each applicable layer: `### <Layer name>` + 3-7 short node bullets. Then:

| Layer | What lives here (2-4 specific sentences) | Key technology / pattern |
|---|---|---|

Not-applicable layer -> row reads `Not applicable - <reason>` with `-` in the tech column (typical: AI/ML for a
non-AI product; Event Bus for synchronous CRUD). Most web apps *do* have layers 1-5, 8, 9.

---
## §5 - Detailed Component View

Intro line (1-2 sentences: engineering-grade view; use for sprint scoping, integration, security/scale review).
Same nine layers as §4. For each applicable layer:

```
### <Layer name> - _<layer-wide pattern banner>_
- <Component> - <3-10 word subtext: tech · pattern · integration semantics>
```
Pattern banner examples: Auth = "Token-based stateless · refresh rotation · step-up MFA"; App services = "DDD bounded
contexts · Saga · CQRS · Outbox". Subtext must add information - never repeat the component name.

**5.1 - Reading the detailed view**: 3-5 project-specific bullets (italic subtext names tech/pattern; each layer has a
pattern banner; the 5.2 table links services to where they are unpacked).

**5.2 - How modules show up in this view**

| Service | Dominant concern (1-2 lines) | Where it lives |
|---|---|---|
| <real application service> | <core concern> | §9 Technology Stack · §10 Design Patterns Catalogue |

"Where it lives" uses only these section refs: §1-§19 by number + title (1-3 per row).

**5.3 - Services list** (a contract often names this as an HLD item - keep the heading exactly)
Four tables, real names only:

| # | Application service (deployable unit) | What it does | Serves modules | Talks to | Runs as / scaling |
|---|---|---|---|---|---|

| # | Background job / scheduler | Trigger (schedule or event) | What it does | Queue | On failure |
|---|---|---|---|---|---|

| # | Platform (hosting) service | Used for | Environment(s) | Who pays / provides |
|---|---|---|---|---|

| # | External system | Owner | Used for | Interface (see §13) |
|---|---|---|---|---|

**5.4 - Module-to-service matrix** - one row per requirement module, one column per application service and
shared library; mark `P` (primary owner) or `U` (uses). Every module has exactly one `P`.

**5.5 - API groups and conventions** - conventions (style, versioning, envelope, errors, pagination, idempotency,
auth header/cookie) as bullets, then

| API group | Base path | Typical operations | Main consumers (screens / jobs) |
|---|---|---|---|

High level only - no full endpoint list.

**5.6 - Main request flows** - 2-4 numbered step lists (and a `flowchart LR` each at depth=full): sign-in,
the core write transaction, one background job, one integration call. Reuse the service names from 5.3.

---
## §6 - Architecture Style & Patterns View

Intro (1-2 sentences: for architecture review, security review, justifying tech choices).
`**Actors:** role · role · role`  (RBAC-scoped user types)
Tiers, in order (mark N/A ones): Presentation Tier · Edge · API Gateway · Security · Authentication & Authorization ·
Application Services Tier · AI / ML Polyglot Tier · Event Bus & Async Messaging · Data Tier · Platform · DevOps · Observability.
Each: `### <Tier> - _<tier pattern caption>_` + `- <component> - <3-8 word note>` bullets.

**6.1 - What this view tells you that the others do not** (3-6 rows, only choices this project really makes):

| Architectural choice | What the diagram makes explicit |
|---|---|
(typical rows: single-app vs multi-app UI · microservices vs modular monolith · polyglot vs single language ·
event-driven vs synchronous · cloud-agnostic vs cloud-specific)

**6.2 - Design patterns visible in this view**

| Tier | Patterns applied |
|---|---|
(only patterns actually used; must be a subset of §10)

**6.3 - The 3-Tier Module Pattern** - if the system is module/service-structured:
note (1-2 sentences) + table

| Tier | Service archetype | Stack | Responsibility |
|---|---|---|---|
| M1 * | Domain Service | ... | ... |
| M2 * | Policy Engine | ... | ... |
| M3 * | AI Agent | ... | ... |
| O1 | Background Worker | ... | ... |
| O2 | Analyzer / Helper | ... | ... |

`*` = must-have. Then **When to break the optional tiers out of M1**: table `Service to extract | Forcing function`
(1-3 rows, e.g. "Background worker - when job volume starves request latency"). If M3 has no AI, mark it N/A.
For a plain monolith: write `Not applicable - <reason>` and omit the tables.

---
## §7 - Deployment View (default AWS; swap names per `defaults.md` cloud map)

Header line: `**<Cloud> · Region: <region> · Account: <label>**` - pick a sensible single region (e.g. India product ->
`ap-south-1 (Mumbai)`; else `us-east-1`); if guessed, add to gaps.
Intro (2-3 sentences: cloud-agnostic by design; this is one instantiation; why this cloud suits *this* project).
Scope note (1-2 sentences: networking/VPC, autoscaling, multi-AZ, multi-region, DR are deliberately not in this view).

**Deployment diagram - service catalogue**, five layers (mark N/A ones):
1 Users · Edge · API  2 Compute (sub-groups: container cluster / serverless paths)  3 Async messaging · Events · Scheduling
4 Data layer (encryption at rest via KMS)  5 Observability · Security · Platform (cross-cutting)
Each layer: `**<Layer>**` then `- <Service> (<2-6 word note>) · <Service> (...)`.
Always include the cross-cutting layer: monitoring, secrets, KMS/encryption, IaC.

**7.1 - Service mapping (HLD layer -> cloud service)** 12-24 rows (fewer for small projects):

| HLD layer | Component | Cloud service | Rationale and trade-offs |
|---|---|---|---|
If the HLD picks a self-hosted tool, name BOTH the managed equivalent and a one-line trade-off.

**7.2 - Serverless choices** - long-running services stay on containers; serverless only for bursty / scheduled /
event paths. Intro + `- **<Pattern>** - <detail>` bullets + closing line. If none apply, say so honestly.

**7.3 - Deliberately NOT in this view** - `- **<Item>** - <reason>` (DR topology, autoscaling rules, security-group
rules, multi-region, cost model). Network zones, environments and backup now have their own sub-sections (7.6-7.10).

**7.4 - How this view evolves**

| When | What is added to this view |
|---|---|
(tie to the PRD roadmap: POC -> next module -> GA)

**7.5 - Flow diagrams** (depth=full): 3-5 focused flows, each a Mermaid `flowchart LR` of 3-7 nodes - e.g. Static UI delivery,
Synchronous API request, Async/event flow, AI/RAG flow (only if AI), Document/file flow - plus ONE consolidated
end-to-end diagram of 6-14 nodes. Tiers left->right: Client · User Interface · Compute · Async/Events · Data Store.
Reuse the exact service names from the catalogue.

**7.6 - Hosting options** - always present. One option: state it and why. Two options (`hosting2=`):
`#### 7.6.1 Option A - <primary>` and `#### 7.6.2 Option B - <second>` each with a network-level diagram
(zones, subnets or VLANs, where each service runs, what crosses the boundary) and then a comparison:

| Topic | Option A | Option B | Contract status |
|---|---|---|---|
(rows: compute · database · document storage · load balancer / WAF · queue and cache · e-mail · monitoring · backup ·
connectivity to client systems · who provides and operates · effect on NFR targets · effect on cost and plan)

**7.7 - Environments**

| Environment | Purpose | Data | Integrations connected | Sizing | Access |
|---|---|---|---|---|---|

**7.8 - Connectivity to client and external systems** - one row per link: from, to, route (VPN, private link,
internet), protocol and port family, who sets it up, lead time risk.

**7.9 - CI/CD and release flow** - the standard tool (and the alternative when `alt=` is given, with the reason to
switch), branch model, pipeline stages as a numbered list, database migration step, promotion and approval gates,
rollback, where the code is hosted and handed over.

**7.10 - Backup, restore and monitoring** - what is backed up, how often, retention, restore test; logs, metrics,
alerts and who receives them. Use contract values; raise a query where the contract is silent.

**7.11 - Indicative sizing** - the sizing basis (users, concurrency, volumes, storage growth) and a starting size per
service per environment. Mark as indicative; final sizes come from performance testing. No prices unless asked.

---
## §17 - Project Structure

`**monorepo root - <Product>**` then group bullets (real names): frontend app(s)/areas · backend modules · DB tables
(main ones) · shared packages · root config files · AI agent (or "Not applicable - <reason>").
Intro: §17 instantiates the architecture as prescriptive folder layouts so every module looks the same.

| Principle | How it shows up in the structure |
|---|---|
(Consistency over cleverness · Convention over configuration · POC velocity / scale-ready · `*` must-have marker)

**17.1 - Backend project structure (<framework>)** - intro + tree (25-45 lines, `├── │ └──`, optional `# note`).
**17.2 - Per-module structure - apps/[module]-api/** - per-module tree + folder reference table:

| Folder | POC | Purpose |
|---|---|---|
(`*` = must-have for POC. Typical folders: interface/ controller/ service/ workflow/ policy/ repository/ entity/ dto/
mapper/ event/ exception/ guard/ test/ - adapt to the stack.)

**17.3 - Frontend project structure (<framework>)** - intro + tree (feature-first: `app/` thin routes ·
`features/<module>/` · `components/ui|shared|layout`) + 3-row component rule table

| Scope | Location | Rule |
|---|---|---|
| App-wide primitive | components/ui/ | no business logic |
| Cross-feature shared | components/shared/ | used by >= 2 features |
| Feature-specific | features/<module>/components/ | private to the feature |

+ one-paragraph **Promotion rule** (feature -> shared when a second feature needs it).
**17.4 - AI agent project structure** - if AI: stack, tree (tool/ graph/ prompt/ client/ schema/ guard/ exception/ test/),
folder table, and a one-line runtime flow (`Frontend -> Orchestrator -> agent -> tool -> Domain Service`).
If not: `Not applicable - <reason>`.
**17.5 - Naming conventions across all stacks**

| Concern | Convention | Examples |
|---|---|---|
(use real module names from the PRD in the examples; defaults in `defaults.md`)

Use the user's supplied structure verbatim when given (`structure=provided/repo` or `existing=`) - restructure only
to fit the sub-section layout, never to change their folder names. Show what exists today without a marker, and the
folders still to be added (remaining modules, security, integration adapters) as marked items in a second tree or table:

| Folder to add | Purpose | Module / requirement it serves |
|---|---|---|

---
## §13 - Integration Architecture

Intro (1-2 sentences) + the stat line: `<n> integration points · <n> inbound · <n> outbound · <n> awaiting client input`.

**13.1 - Integration principles** - 4-6 bullets (adapter / anti-corruption layer, idempotent writes, protect the
other system from load, fail visibly, the source of truth for each data set, no direct database links).

**13.2 - Integration point catalogue**

| ID | System | Direction | Purpose | Data | Trigger / frequency | Protocol | Requirement refs | Status / open query |
|---|---|---|---|---|---|---|---|---|

**13.3 - Interface designs** - one `####` block per integration point: purpose, flow as numbered steps, a
`flowchart LR` diagram for the two or three most important, data exchanged, limits of scope (contract clause),
client inputs needed.

**13.4 - Error handling and recovery**

| Failure | What the system does | What the user sees | Recovery |
|---|---|---|---|
Governing rule in one line (for example: degrade the experience, never the record).

**13.5 - Monitoring and reconciliation** - sync status view, job logs, counts compared, alert rules, who is told.

**13.6 - Integration security and responsibilities** - network before application; least-privilege accounts; secrets
storage; then

| Item | Client provides | Vendor provides |
|---|---|---|

---
## §18 - Workflow & Process Engine Design

Applies when the product has approvals, routing, case handling or any multi-step business process
(`workflow=auto` detects it). Otherwise: `Not applicable - <reason>` and stop.

**18.1 - Engine overview** - what the engine owns, what it does not, and a diagram of its parts
(definitions, instances, steps, actions, timers, events).
**18.2 - Life cycles** - one state table per business object:

| State | Meaning | Entered by | Allowed next states |
|---|---|---|---|
Link existing life-cycle diagrams; do not redraw them.
**18.3 - Routing model** - how the path is built, who the final approver is and how that is resolved,
what may change after submission and by whom.
**18.4 - Actions** - one row per action:

| Action | Who may do it | Pre-conditions | Effect on the path and state | Records written | Notifications |
|---|---|---|---|---|---|
**18.5 - Parallel and side flows** - consult / discuss, temporary route inserts, recall, return paths.
**18.6 - Delegation and reassignment** - rules, "on behalf of" recording, administrator overrides.
**18.7 - Timers, reminders and escalation** - working-day calendar, rule model, the jobs that enforce them.
**18.8 - Concurrency, consistency and audit** - locking, idempotent actions, one transaction per action,
events published after commit, audit record per action; a transaction holds only database and audit writes, and cache clears, session revokes and mail follow the commit (outbox where delivery must not be lost).
**18.9 - Rules that are configuration, not code** - a table of what an administrator can change without a release.
**18.10 - Open rules** - rules still to be confirmed and what each changes in the design.

---
## §19 - Data Architecture

**19.1 - Logical data model** - entity groups table + one diagram of the groups and main relationships:

| Group | Entities | Owner module | Notes |
|---|---|---|---|
**19.2 - Tenancy and partition keys in the data** - which columns sit on every table (tenant / company, period),
how queries are filtered.
**19.3 - Identifiers and numbering** - business numbers, series, uniqueness rules, when a number is issued.
**19.4 - Documents and storage** - where files live, naming, versions, renditions, size limits.
**19.5 - Audit trail design** - what is recorded, tamper evidence, how it is read and exported.
**19.6 - Reference data, imports and mirrored data** - masters, bulk import, data mirrored from other systems.
**19.7 - Reporting data** - how reports read (live queries, views, summary tables), export.
**19.8 - Retention, archive and backup** - per data class; contract values or a query.
**19.9 - Migrations and seed data** - the migration tool, naming, how environments are promoted.

**Appendix - Data dictionary** (only when `datamodel=tables`): one table per database table

| Column | Data type | Null | Key / default | Description |
|---|---|---|---|---|
grouped by entity group, with common columns listed once at the top. Mark the appendix as a design-level
dictionary: final columns are fixed in the migrations.
