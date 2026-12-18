# Section spec - the 19 sections

Fixed order, fixed titles, fixed field names. Render each field as a bold label followed by its content
(bullets or a table), e.g. `**Overview** ...`. Sections §3-§7, §13 and §17-§19 are *structured views* - their exact
layout is in `band-views.md`; this file lists their intent and the free-text fallback fields.

Source markers: none = contract/PRD/user/existing work · `[AI]` = inferred · `[DEFAULT]` = skill default ·
`[S]` = suggested, client to confirm (customer documents - see `contract-mode.md`). End the document with
**Gaps & Assumptions**.

Status labels (the only three): `Not applicable - <reason>` · `Deferred - <reason and when>` ·
`Not required - <reason>`. A section with a status label is kept, never deleted.

## §1 Document Control
Fields: **Title** (`<Product> - High-Level Design (HLD)`) · **Version** (1.0) · **Status** (Draft) · **Date** ·
**Audience** (who reads this: PO, Eng, QA, DevOps, Security, stakeholders) · **Source PRD** (file + version) ·
**Summary** (2-3 sentences: what this HLD covers).
Add **Inputs & defaults applied** table: `Slot | Value used | Source (User / Contract / PRD / Existing work / Default)`
for stack, cloud, second hosting option, CI/CD, structure, style, AI, tenancy, workflow, depth. Discovery mode: an
**Inputs used** table (FRD, workflows, IA, wireframes, team work) and the note that the HLD is the basis for the estimate.
Also: **Version history** table · **References** table (document, version, where it is) · **How to read this
document** (the label / colour convention and the three status labels) · in contract mode a **Contract coverage**
table (item the contract asks the HLD to contain -> section) and the sign-off / baseline note.

## §2 Executive Summary
Fields: **Overview** (2-3 sentences: product, users, outcome) · **Architecture recommendation** (the chosen style +
why, in 3-4 sentences) · **Key decisions** (5-8 bullets: style, compute, data, auth, integration, UX/library, security) ·
**Design basis at a glance** (counts: modules, features, screens, users, integrations) ·
**Architectural positions** (3-6 one-line positions the rest of the design follows).

## §3 50,000-ft System View  *(band view)*
Business-readable. Six bands: Access -> Core infrastructure -> Core functional modules -> Integration ->
External systems -> AI layer, then the "six layers" table. Layout: `band-views.md` §3.
Legacy free-text fallback fields (use only if you skip the band layout): **Description**, **Layers**,
**External systems**, **Phasing**.

## §4 Layered Technical View  *(band view)*
Nine fixed layers, top-down in request flow, with a "what lives here / key technology" table.
Layout: `band-views.md` §4.

## §5 Detailed Component View  *(band view)*
Same nine layers as §4 but every component has a short subtext (tech · pattern · integration semantics), every
layer a pattern banner, plus 5.1 *Reading the view* and 5.2 *How modules show up* (service table with
cross-references to other sections), **5.3 Services list**, 5.4 Module-to-service matrix, 5.5 API groups and
conventions, 5.6 Main request flows. Layout: `band-views.md` §5.

## §6 Architecture Style & Patterns View  *(band view)*
System re-framed "by architectural choice": actors -> tiers with pattern captions, then 6.1 choices table,
6.2 patterns-by-tier table, 6.3 the 3-Tier Module Pattern (or "not applicable" for a plain monolith).
Layout: `band-views.md` §6.

## §7 Deployment View  *(band view)*
How it runs on the chosen cloud: layered service catalogue + 7.1 service mapping, 7.2 serverless choices,
7.3 not in this view, 7.4 how it evolves, 7.5 flow diagrams (depth=full), 7.6 hosting options, 7.7 environments,
7.8 connectivity, 7.9 CI/CD and release flow, 7.10 backup, restore and monitoring, 7.11 indicative sizing.
Layout: `band-views.md` §7.
Cloud-agnostic by design - the application is not bound to the cloud; this is *one* instantiation.

## §8 Architecture Style Decision
Fields:
- **Options evaluated** - table `Option | Pros | Cons | Verdict` with **exactly these rows**: Monolith, 3-Tier,
  Microservices, Serverless, Event-Driven, Hybrid. Verdicts: Chosen / Rejected / Partial use / Considered / Used for <x>.
- **Chosen style** - one sentence.
- **Rationale** - 3-5 bullets tied to PRD facts (scale, compliance, team, integration, delivery cadence).
- **Not chosen** - what was rejected and the specific reason; what is deliberately *not* split.

## §9 Technology Stack
Field: **Layer map** - bullet per layer: Presentation · Edge · Auth · App services · AI (if any) · Event/Messaging ·
Data · DevOps/Platform · Integrations · Testing. Name versions (Node 20, PostgreSQL 15, Next.js 14 App Router).
Mark each line `[DEFAULT]` / `[AI]` where it did not come from the PRD or the user. This is the single source of
truth for names - §4, §5, §7 and §17 must spell technologies identically.
**9.1 Supporting libraries** - table `Purpose | Library / tool | Used in | Notes` (documents, spreadsheets, PDF, queue,
cache, identity, integration clients, validation, testing).
**9.2 Differences from the contract stack** - table from the differences register (`contract-mode.md` §2); if there is
no contract or no difference: `Not applicable - <reason>`.

## §10 Design Patterns Catalogue
Field: **Catalogue** - `Pattern: where applied - why`. Only patterns the architecture actually uses
(API Gateway, BFF, Adapter, Repository, CQRS, Outbox, Saga, Strategy, Circuit Breaker, Facade, Scheduler,
Event Sourcing, RLS...). 8-14 entries.

## §11 Auth & Security Design
Fields: **Identity sources** · **Token spec** (type, expiry, refresh, lockout) · **MFA** · **RBAC** (roles;
permissions as Action x Resource x Scope) · **Sensitive data** (encryption at rest/in transit, hashing, PII,
consent, retention, audit logging) · **Session and password policy** (state that a refresh value is used once in one atomic step and that every session end goes through one shared function that revokes the session, removes it from the user's active list and audits it) · **Secure-coding controls** (a table of the
controls built in, by risk area, with where each lives in the code; include the start-up check of required settings and the rule that security durations and cookie flags come only from central configuration) · **Security items outside the scope** (contract
mode: list exclusions as `Not required - ...`). Add compliance notes only for standards the sources name; never claim
conformance or certification that is not in scope.

## §12 AI Layer Architecture
Fields: **Applicable** · **Components** · **Safety controls**.
If applicable: orchestrator, LLM providers/routing, RAG + vector store, tool calling, prompt management,
human-in-the-loop, evaluation, cost/latency controls; safety = PII redaction, prompt-injection defence, output
validation, audit, fallbacks.
If not: `**Applicable** Not applicable - this product has no AI/conversational layer.`, Components `N/A`,
Safety controls `N/A`. Keep the section.

## §13 Integration Architecture  *(structured view)*
Sub-sections 13.1 principles, 13.2 catalogue, 13.3 interface designs, 13.4 error handling, 13.5 monitoring and
reconciliation, 13.6 security and responsibilities. Layout: `band-views.md` §13.
Legacy fields (lite depth only): **Patterns** (outbound push, inbound webhook, polling, file/SFTP, event stream; idempotency, retry,
circuit breaker) · **Categories** (group each external system from the PRD, e.g. Government APIs, Payments,
Notification channels) · optional **Per-integration table** `System | Direction | Protocol | Auth | Failure handling`.

## §14 Multi-Tenancy & Data Isolation
Fields: **Applicable** · **Model** · **Isolation layers**.
Multi-tenant: model (pooled/bridge/silo) and isolation at DB (RLS / schema / DB), storage, cache, app, and
identity layers. Multi-company (one organisation, several legal entities in one database): say how the company key is
carried, checked and filtered. Single-tenant: say so, note any future-phase plan, keep to 3 lines.

## §15 Non-Functional Requirements
Field: **Targets** - measurable bullets: Availability, Performance (p95 latency, page load), Scalability
(concurrent users, scaling method), Security, Privacy, Audit/retention, RPO/RTO, Accessibility, Observability,
Maintainability/test coverage. Contract and PRD values first; `[DEFAULT]` values from `defaults.md` where silent -
**except in contract mode**, where a silent item becomes a client query instead.
**15.1 Design approach per target** - table `Quality attribute | Target (source) | How the design meets it | How it is
checked`. **15.2 Architectural risks** - table `# | Risk | Exposure (High/Med/Low) | Mitigation | Owner`.

## §16 Requirements -> HLD Coverage Checklist
Field: **Checklist** - one row per requirement group/module/feature family (PRD, FRD or contract):
`Ref | Requirement | Covered in HLD §x, §y | Service(s)`.
Every PRD module/capability must appear; anything not covered is listed under Gaps. If there is no PRD
(interview mode), cover the interview's capabilities list instead.

## §17 Project Structure  *(band view)*
Backend, per-module, frontend, AI agent, naming conventions - prescriptive folder trees adapted to the real
stack and module names. Layout: `band-views.md` §17. Drives downstream scaffolding.

## §18 Workflow & Process Engine Design  *(structured view)*
State models, routing, actions, side flows, delegation, timers, consistency, configurable rules, open rules.
Layout: `band-views.md` §18. No workflow in the product -> `Not applicable - <reason>`.

## §19 Data Architecture  *(structured view)*
Entity groups and logical model, tenancy keys, numbering, documents, audit trail, reference and mirrored data,
reporting, retention, migrations. Layout: `band-views.md` §19. `datamodel=tables` adds the data-dictionary appendix.

## §20 Dashboards and Analytics  *(added in v2.3)*
Every dashboard of the product, in one place. Fixed sub-sections: **20.1 Dashboards in scope** (table: dashboard, who uses it, screen / wireframe id, requirement ids, what it shows, source), **20.2 Panels mapped to requirements, screens, calls and data** (one row per panel: dashboard, panel and screen item, requirement id, API call, table or component), **20.3 Where each figure is captured** (parameters or KPIs the requirements name: source - live from operational records or measured in a test run -, how it is captured, graph, table view, target and status rule). Optional: 20.4 data flow (a `tierflow` figure), 20.5 dashboard rules (filters, graph / table / export, tenant isolation, accessibility), 20.6 what an earlier proof of concept has and what is added. Rules: map to the FRD's Dashboards section and wireframe ids when they exist; say for every figure whether it is live or measured (a rate such as false-accept cannot come from live traffic that has no known true answer); every graph has a table view. No dashboard in the product -> `Not applicable - <reason>`. Section 20 follows §19 and comes before Gaps & Assumptions; sections 1-19 keep their numbers.

## Diagrams (Mermaid, inside their sections)
Required, in order: system view (§3), technical layers (§4), component and services view (§5), architecture style
(§6), deployment (§7). Each is a mermaid block preceded by `<!-- diagram: ID | Title -->`.
Mermaid rules:
- `graph TD` or `flowchart TD` for layered views, `flowchart LR` for flows; subgraphs for layers.
- Only the subset in `rendering.md` (boxes, subgraphs, arrows with labels, `class`). No sequence or state diagrams.
- Band views (` ```bands `) and flows in tier columns (` ```tierflow `) are the first choice for §3-§7 and §17;
  their syntax is in `rendering.md`.
- Short node labels (<= 4 words); ids alphanumeric.
- **No parentheses, quotes, `&`, or colons inside node labels** - they break parsing. Use plain words.
- No code fences *inside* the diagram text; one fenced ```mermaid block per diagram.
- Every node that appears in a diagram must exist in the matching section.
Lite depth: only system view, component view, deployment.

## Gaps & Assumptions (end of document)
Four lists (five in discovery mode), each a table, IDs kept stable across versions:
1. **Open design decisions** - `ID | Section | Decision needed | Options | What it changes | Owner | Needed by`
2. **Assumptions** - `ID | Section | Assumption | Impact if wrong`
3. **Client queries** - `ID | Section | Question | Owner | Priority | Related requirement / issue`
4. **Differences from the contract** - layout in `contract-mode.md` §2 (or `Not applicable - no contract baseline`).
   In discovery mode this list is **Differences from existing team work** (`discovery-mode.md` §3).
5. *(discovery mode)* **Confirmations needed from the client** - values the HLD assumed and the estimate depends on
   (`discovery-mode.md` §4).

Discovery mode appendices: A Data dictionary (`datamodel=tables`) · B Estimation drivers · C Client questionnaire
(`client-questionnaire.md`) · D Linked material.
Only genuinely missing, design-affecting items. Cross-refer to requirement-document issue and query numbers
instead of repeating them.

## JSON export (format=md+json)
`HLD-vN.json` = `{ "sections": { documentControl:{...}, executiveSummary:{...}, systemView:{...}, technicalLayersView:{...},
componentView:{...}, architectureStyleView:{...}, deploymentView:{...}, architectureStyleDecision:{...},
technologyStack:{...}, designPatterns:{...}, authDesign:{...}, aiLayer:{...}, integrations:{...}, multiTenancy:{...},
nfr:{...}, prdCoverage:{...}, projectStructure:{...}, workflowEngine:{...}, dataArchitecture:{...} }, "mermaidDiagrams": { systemView, technicalLayers,
componentView, architectureStyle, deployment }, "gaps": { decisions:[...], assumptions:[...], queries:[...], differences:[...] } }`
Field keys inside each section are the camelCase form of the field labels above (e.g. `architectureRecommendation`,
`keyDecisions`, `optionsEvaluated`, `chosenStyle`, `layerMap`, `identitySources`, `tokenSpec`, `sensitiveData`).
Values are markdown strings.
