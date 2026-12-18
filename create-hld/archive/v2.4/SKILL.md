---
name: create-hld
description: Create a complete 20-section High-Level Design (HLD) with architecture diagrams from a PRD/FRD and its workflows, IA and wireframes (discovery, before a fixed-bid estimate), a contract or SOW, existing team work, or a short interview. Covers System View, Layered Technical View, Component View with a services list, Architecture Style, Deployment View with hosting options, Tech Stack, Auth & Security, Integration, NFR, requirement coverage, Project Structure, Workflow / Process Engine Design and Data Architecture. Writes a Markdown master and renders Word and an HTML site in the house style. Optional inputs (tech stack, cloud, hosting options, CI/CD, project structure, architecture style, AI layer, tenancy, contract baseline, existing work, depth, labels, output) - anything not supplied falls back to documented defaults. Use when asked to create/draft/generate/regenerate an HLD, architecture document, solution architecture or high-level design for any project.
---

# create-hld - High-Level Design generator (v2.4)

Produces one self-contained **Markdown master** (20 sections + diagrams + Gaps & Assumptions) for **any**
project, then renders it to **Word** and an **HTML site** with the scripts in `scripts/`.
It does not depend on any particular repo, client or stack. Every input is optional: **ask for what the
user may want to control, and fall back to defaults for everything else.**

## Reference files (read on demand - do not load all up front)

| File | Read it when |
|------|--------------|
| `references/intake.md` | Step 1 - the questions to ask, the input slots, and the arg syntax |
| `references/contract-mode.md` | Step 2 - a contract / SOW is the baseline, existing team work is supplied, or the document goes to a customer |
| `references/discovery-mode.md` | Step 2 - no contract yet: the FRD and its workflows, IA and wireframes are the baseline and the HLD feeds a fixed-bid estimate |
| `references/client-questionnaire.md` | Step 1 and Appendix C - the standard questions asked of every new client |
| `references/section-spec.md` | Step 4 - fields, content rules and status wording for all 20 sections |
| `references/band-views.md` | Step 4 - exact layout of the structured views (§3 §4 §5 §6 §7 §13 §17 §18 §19) |
| `references/defaults.md` | Step 2 - default stack, cloud mapping, style decision matrix, default project structure, naming, NFR |
| `references/rendering.md` | Step 6 - Markdown conventions the renderers understand, and how to run them |
| `references/quality-checklist.md` | Step 7 - self-review before sharing |
| `templates/HLD-template.md` | Step 5 - the output skeleton |
| `examples/tax-compass-excerpt.md` | When you want to see the target depth and tone |

## Workflow

### Step 0 - Parse what the user already gave you
Read the invocation text and any `key=value` args (see `references/intake.md` §Args). Anything already
stated is **settled - never ask for it again**. If the user said "defaults", "no questions" or "just
generate", skip Step 1 completely. If the user said "do not create until I say go ahead", share your
understanding and the table of contents only, and write no file.

### Step 1 - Intake (one short round, everything skippable)
1. **Find the source material.** Look for a PRD/FRD, a contract or SOW, addenda, and existing team work
   (an earlier HLD, repository structure notes, architecture pages). Tell the user which files you will use.
   If nothing is found, ask for a path or a pasted summary; if they have none, run the mini-interview.
2. **Ask the optional controls** with `AskUserQuestion` - max 4 questions in a single call, each with
   **"Use default" as the first option**: technology stack · cloud / hosting (primary and optional second
   option) · project structure · anything else (style, AI layer, tenancy, CI/CD, depth, labels, output).
3. If `AskUserQuestion` is unavailable (non-interactive run), apply defaults and say so in the output.

**Engagement.** Decide which of three applies and say so: **contract mode** (a contract or SOW is the baseline -
`contract-mode.md`), **discovery mode** (no contract yet; requirements and design are captured first and the HLD
feeds an effort estimate - `discovery-mode.md`), or **plain** (internal design). In discovery mode, compare the FRD
with any existing team work first, give the user the differences as a sheet with a column for the team's input,
and use the answers. Check the standard client questionnaire: answered, assumed or open.

**Precedence for every decision:** user-stated > contract / SOW > PRD/FRD > existing team work > skill default.
In **contract mode** (a contract or SOW was supplied) skill defaults are **never** applied where they would
promise more than the contract; see `references/contract-mode.md`.

### Step 2 - Build the Decision Register (internal, before writing any section)
Resolve, in this order, and keep the results consistent everywhere they appear:
1. Product name, actors, modules/capabilities, integrations, scope / out-of-scope, phasing.
2. **Architecture style** - decision matrix in `references/defaults.md`; honour a user override.
3. **AI layer applicable?** / **Tenancy** (single / multi / multi-company) - auto-detect unless overridden.
4. **Technology stack** - user > contract > PRD > existing code > defaults.
5. **Hosting** - when the client has not decided: AWS (region near the users) as Option A and on-premise as Option B.
6. **CI/CD** - Jenkins as the standard tool and GitHub Actions as the alternative, unless the user or contract names one.
7. **Project structure** - user > existing repository (used as given) > default template.
8. NFR targets - contract first, then PRD; defaults only where allowed.
9. **Differences from the contract** - every place where the design differs from, or goes beyond, the
   contract (stack, hosting, extra services, security items). These feed an addendum or change note.

### Step 3 - Source labels (keep the reader honest)
- No marker = stated in the contract / PRD, agreed by the client, or a fact about existing work.
- `[AI]` = inferred by you (architect judgement). `[DEFAULT]` = taken from this skill's defaults.
- `[S]` = "suggested - client to confirm". Use it in **customer documents** in place of `[AI]`/`[DEFAULT]`
  (`labels=customer`). The renderers show marked items in the suggestion colour and hide the marker;
  the cover explains the colour convention. Put the marker at the **start** of the paragraph, bullet or
  table cell it applies to.
Add an **Inputs & defaults applied** table to §1, and put every unresolved question in **Gaps &
Assumptions**. Never invent requirements; never write "TBD". In discovery mode also list every value assumed on the client's
behalf in **G.5 Confirmations needed from the client**.

### Step 4 - Draft the 20 sections
Write decisions first (§8 Style Decision, §9 Technology Stack), then the views (§3-§7), then §18 and §19,
then the rest, then §20 Dashboards and Analytics (from the FRD Dashboards section and the wireframes; `Not applicable - ` when none), then assemble in 1-20 order. Follow `references/section-spec.md` and
`references/band-views.md` exactly - the layouts are what make the document uniform across projects.

**Section status.** A section or sub-section that does not carry content is **kept** and starts with one
of exactly three labels, each with a one-line reason:
- `Not applicable - <reason>` - the thing does not exist in this product (no AI, no workflow, single tenant).
- `Deferred - <reason and when>` - it belongs to a later phase or waits for a named decision.
- `Not required - <reason>` - it is outside the agreed scope (in contract mode: say it is a change request).
Never delete, renumber or leave a section blank.

### Step 5 - Diagrams
There are three kinds of diagram block, each placed **inside the section it illustrates** and preceded by
`<!-- diagram: ID | Title -->`:
- ` ```bands ` - a **band view**: stacked pastel bands of tiles (the look of the structured views). Use it for
  §3, §4, §5, §6, §7, §7.6 options and §17. Tiles can carry a sub-line, a numbered badge and an icon.
- ` ```tierflow ` - a **flow in tier columns** (client, interface, compute, async, data). Use it for the §7.5 flows.
- ` ```mermaid ` - boxes and arrows. Use it for sequences, network layouts, engine and data models.
For the main views (§3-§7) give **both** a band view and an arrow diagram: the band view first. Never delete or
renumber an existing diagram when adding another; give the new one its own ID (B01, F01, H01 ...).
Badges are numbered and explained in a `legend:` line (for example 1 = suggested, 2 = awaiting client input,
3 = not in this phase). Vendor icons come from an icon pack the user supplies (`icons=`), used unchanged;
the skill ships none. Layout of the two new block types: `references/rendering.md`. Five are required: system view (§3), technical layers (§4), component and
services view (§5), architecture style (§6) and deployment (§7). Add the second hosting option (§7.6) when
there is one, the integration flows (§13), the engine model (§18) and the data model (§19); depth = full adds
the §7.5 flows. Mermaid rules are in `references/section-spec.md` §Diagrams.

### Step 6 - Render
```
python scripts/render_diagrams.py HLD-v1.md --out diagrams
python scripts/render_bands.py    HLD-v1.md --out diagrams [--icons <icon pack folder>]
python scripts/render_docx.py     HLD-v1.md --out HLD-v1.docx --diagrams diagrams
python scripts/render_html.py     HLD-v1.md --site <site folder> --diagrams diagrams --download HLD-v1.docx
python scripts/verify.py          HLD-v1.md --docx HLD-v1.docx --html <site folder>/HLD-v1.html
```
(`scripts/build.sh HLD-v1.md <site folder> [--icons <folder>]` runs all of them.) Band pictures need Chrome, Chromium or
Edge; without one the HTML pages are still written and the Word file shows a link to the HTML version instead. Details and the house style: `references/rendering.md`.
If Python is not available, deliver the Markdown and say that Word and HTML were not rendered.

### Step 7 - Self-review, then share
Run `references/quality-checklist.md` and `scripts/verify.py` until it prints `RESULT: PASS`. Open the Word
file (or its PDF) and look at the cover, one table, one diagram and one folder tree before sharing.

**Output path:** `out=` if given; else `ProjectArtifacts/05-HLD/HLD-v1.md` when a `ProjectArtifacts/` folder
exists; else `docs/HLD-v1.md`. If the file exists, write the next version (`-v2`) - never overwrite.
`format=md+json` also writes `HLD-vN.json` (section-keyed, see `references/section-spec.md` §JSON).

### Step 8 - Report back (short)
Tell the user: file paths; the style you chose and why (one line); the `[DEFAULT]` decisions; the count of
open decisions, client queries and differences from the contract; and the 2-3 questions whose answers
would change the design most. Share the table of contents for reconfirmation. Offer to revise any section.

## Variants at a glance

| Slot | Choices | Default |
|------|---------|---------|
| `prd` | file path / pasted / interview | auto-discover |
| `contract` | file path of a contract / SOW (+ addenda) | none (contract mode off) |
| `existing` | earlier HLD, repo structure notes, architecture pages | none |
| `stack` | default / provided text / derive from PRD or repo | contract, PRD, repo, else default stack |
| `engagement` | contract / discovery / plain | contract when a contract is given; discovery when an FRD is given without a contract |
| `cloud` | aws / azure / gcp / onprem / agnostic | aws |
| `hosting2` | none / aws / azure / gcp / onprem | onprem when the client has not decided hosting |
| `cicd` | tool name, optional `alt=` second tool | Jenkins, alt GitHub Actions |
| `structure` | default / provided tree / derive from repo | default monorepo (Template-v3) |
| `style` | auto / modular-monolith / microservices / serverless / event-driven | auto (decision matrix) |
| `ai` | auto / yes / no | auto-detect |
| `tenancy` | auto / single / multi / multi-company | auto-detect |
| `workflow` | auto / yes / no (is there an approval or process engine?) | auto-detect |
| `datamodel` | groups / tables (tables = column and data-type lists in an appendix) | groups |
| `depth` | lite / standard / full | standard |
| `labels` | internal (`[AI]` `[DEFAULT]`) / customer (`[S]`, colour) | internal; customer in contract mode |
| `icons` | folder of a vendor's official architecture icon pack | none (plain built-in icons) |
| `site_url` | web address where the HTML site will live (front matter) | none (no links under pictures) |
| `format` | md / md+docx / md+docx+html / +json | md+docx+html when Python is available |
| `out` | any path | see Step 7 |

`depth`: **lite** = every section, 2-4 bullets each, no §7.5, 3 diagrams · **standard** = full 19 sections,
5+ diagrams · **full** = standard + §7.5 flow diagrams + per-module trees + folder reference tables.

## Hard rules
- Exactly 20 numbered sections (19 plus §20 Dashboards and Analytics), in the fixed order, with the fixed titles, then Gaps & Assumptions and
  optional appendices. Do not renumber, merge or skip; use the three status labels instead.
- Derive from the source material; do not invent requirements. Inferred choices carry a marker.
- In contract mode the contract wins: never let a default raise a target or add a compliance promise.
- Existing team work is used as given: describe the real folders and tools; propose additions as marked items.
- Be specific: "Next.js 14 App Router", not "React"; "PostgreSQL 15", not "a database".
- Honest scope: small project -> small deployment view. Do not force-fit services the project will never use.
- No secrets, credentials or real customer data in the document. Skill files stay client-agnostic.
- No internal references in a customer document: POC file names, local paths, other clients' names.
