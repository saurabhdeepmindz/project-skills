---
name: frd-from-transcript-v2
description: Build and maintain a Functional Requirements Document (FRD) from meeting transcripts (PDF/DOCX, with or without screenshots) or from source documents such as a SOW, PRD or addenda, session by session, in the house format - navy/blue/teal colour convention, numbered FR-0NN.n requirements, Layman Descriptions with worked examples, open issues, a per-requirement revision trail, workflows, System Overview diagrams, role-wise Information Architecture and wireframes. Use when asked to generate, append to, consolidate or finalise an FRD from a transcript, meeting notes, recording export or a SOW / PRD.
---

# FRD from transcript

The JSON master (`<Project>_FRD.master.json`) is the single source of truth. The `.docx` and
`.html` are regenerated from it on every run. Nothing is ever deleted from the master:
requirements, definitions and open issues are superseded and the change is logged.

Scripts live in this skill's `scripts/` folder. If they are not present (the skill was saved
from its instructions only), ask the user for the skill folder (zip or repository) before
doing anything else - the formatting lives in those scripts, not in this file.

## Intake questions (v1.15) - ask these first, before anything else

On a first run, ask these in one message (use the question tool when the client offers one), each with the default
shown, and do not start until they are answered. On later runs ask only what changed.

1. **Source of the FRD** - (a) meeting transcripts, with or without screenshots; (b) a document only - SOW, PRD,
   addenda or another document, no meetings; or (c) both. For (a) ask for the transcript files and the meeting dates;
   for (b) ask for the document(s), their dates and which sections hold the scope, actors, modules, screens,
   integrations and features (the section map).
2. **Meeting notes or screenshots** - are there any (minutes, whiteboard photos, shared-screen captures)? None is a
   normal answer.
3. **Layman explanation** - yes / no (default yes). With no, the feature sections carry no Layman Description.
4. **Languages** - english, or e.g. hindi+english (default english).
5. **Cover details** - project, module, module subtitle, system, client (and a short name for headings), vendor,
   author (a team name such as "<Provider> presales" is fine). Call the party that builds the product the **solution provider**, never "vendor", in every sentence the reader sees; the master key `vendor` only holds its name.
6. **Reference documents** - the client's manuals, an earlier FRD or requirement sheet: cite them by name, and/or load
   one as a hidden checklist (see "Reference FRD").
7. **Points already agreed** - decisions recorded in the source documents (client responses inside the SOW, addenda,
   minutes): carried in as agreed (black) requirements.
8. **Existing diagrams, workflows, wireframes and screens** - link the existing pages (default when they exist) or
   draw new ones with this skill. Ask separately for the functional landscape and the System Overview diagrams
   (concept, ecosystem, state machines) - draw only what does not already exist.
9. **Queries for the customer** - keep a dedicated "Queries for <client>" section (default yes): every question to
   take to the customer, with the suggestion the FRD is written on.
10. **Product type (v2.6)** - is this a single-customer **application**, a **product** sold to several customers, or a **platform** used by many customers (tenants) and, perhaps, by third-party systems through APIs? If product or platform ask: is it **multi-tenant** (one deployment, many customers' data kept apart), who the first tenant is and who may follow, and whether other systems will call it through **public APIs** (API-first, versioned, keys per tenant). The answers are written into the FRD as: a Tenancy and platform section (tenant model, isolation, per-tenant branding/content/configuration, tenant onboarding, platform-administrator role), an API and integration section (public API surface, API keys, versioning, webhooks), a tenant dimension on every role and every data requirement, and non-functional requirements for isolation and per-tenant limits. The client name is then "first tenant", not "the owner" of the product. Also ask for the **hierarchy** (for example platform owner, then the customer organisation / tenant, then its sub-units such as dealers, branches or schools, then the end user), which levels hold their own data and configuration, and what is **configurable per tenant** (branding, content, rules, rewards, languages, and the quality / cost tier of any AI service or avatar, with a platform default and a per-tenant override). Cross-cutting topics - channels and devices, deployment and rollout, security, privacy, performance, availability - are **features (FR families) inside the platform module, not modules of their own**; the Non-functional parameters go in one parameter-table feature there. Record the answer in the master meta (`product_type`, `multi_tenant`, `first_tenant`, `public_api`, `hierarchy`).
11. **Output folder** - where the FRD folder goes, and whether the HTML / website is wanted now or at the final run.

Then propose the table of contents (see "Standard table of contents") with every heading level and every feature
(FR family) named, and wait for the user to confirm or edit it before the plan.

## Inputs

The full list (the intake questions above cover it in plain words):

| Input | First run | Later runs |
|---|---|---|
| Transcript (`.pdf` or `.docx`) - or, for a document-based FRD, the source document(s) | required | required except `consolidate`/`final` |
| Project folder with `<Project>_FRD.master.json` + `img/` | - | required (attach the JSON directly; project-folder copies may lose images) |
| Project, module, module subtitle, system, client, vendor, author | required | from the master |
| `layman: yes/no` | required (default yes) | from the master |
| `mode`: `first` / `append` / `consolidate` / `final` | `first` | required |
| `html` | asked after every run (see step 4) | asked after every run |
| `languages`: e.g. `english`, `hindi+english` | ask if not stated (default english) | from the master; can change per session |
| Reference FRD (optional) | another document listing requirements for the same system | loaded once; see "Reference FRD" |
| SOW / PRD with modules, features, workflows (optional) | the document plus a section map, e.g. `actors=4.2 features=5:M1 workflows=11.3:M3,12.1 integrated=12.2` | imported once; see "Functional view" |

## Procedure

### 0. Set up

```bash
pip install python-docx pymupdf pillow numpy --break-system-packages
export S=<skill>/scripts
```

Read `reference/reading-transcripts.md` and `reference/content-rules.md` once per session.
On later runs, run `python3 $S/frd_model.py <master.json>` and open the master: the printed
index (next FR family, next OI, next section, revised requirements) is authoritative; never
trust a status file over it.

### 1. Extract screenshots (every run with a transcript)

```bash
python3 $S/frd_images.py <transcript> img_work                 # live-call capture
python3 $S/frd_images.py <transcript> img_work --box L T R B   # playback / shared window inside a static frame - REQUIRED there
```

Sanity-check the collapse: if a 20-minute session yields fewer than ~10 boards, or the
report shows one board absorbing most frames, the hash is seeing the frame, not the shared
screen - re-run with `--box`. Then review **contact-sheet first**: look at `img_work/sheets/`
(every board at thumbnail size) and decide from there which boards become figures; open at
full size only those, plus any thumbnail you cannot judge. Do not open boards one by one.
Read `reference/screenshots.md` and follow it exactly: view every image you intend to embed
at full size, re-crop by hand until only the shared content remains, and record the crop
boxes that worked in the session entry of the master. Zero frames is a normal
outcome - the session was verbal; say so in the plan and continue (see `content-rules.md`
"Verbal-only sessions"). A board already embedded in an earlier session is cross-referenced,
not embedded again.

### 1a. Bilingual transcripts (`languages` includes more than English)

Read the whole transcript in its original languages - Hindi in Devanagari, romanised Hindi,
and Hinglish code-switching mid-sentence are all expected, as is phonetic garbling by the
transcription tool. Follow `reference/reading-transcripts.md` "Bilingual transcripts":
capture the *meaning* in English; write requirements in English only; keep the original
phrase (romanised) in `source_text` where a term, formula or number was stated in Hindi and
the rendering matters; log a `Medium` issue for any passage whose meaning you could not
settle instead of guessing. Record `languages` in the session entry. Say in the plan how much
of the session was in each language and list the translation-uncertain passages.

### 2. Plan, then STOP

Do not create or modify any file until the user confirms. Report:

- what the session covered, and (later runs) which existing sections it touches
- proposed **new sections** vs **overrides** of existing requirements, each override as
  "FR-00N.n: was -> now, because", with the default that the later session wins
- alternatives floated and dropped in the session, proposed as "considered and rejected" trail entries
- open issues the session answers (to be marked resolved, never deleted)
- action items: tasks a named person committed to ("I will send...", "please share...", "we will check and revert") with owner and any due date; and earlier items this session closes
- section, FR and OI numbers each item will receive (from the index)
- distinct screenshots after deduplication and what each shows; or "verbal-only session"
- every ambiguity as a question with your recommendation
- for bilingual sessions: the passages where the Hindi could not be settled (timestamp + romanised wording)
- when a reference FRD is loaded: the links to its requirements (confirms / partial / extends / contradicts)
- for `consolidate`/`final`: the full findings list from `reference/consolidation.md`

If the user asserts something is already in the document, open the master and check before
agreeing. A review session may legitimately produce no new sections.

### 3. Build the master (after approval)

Write a short Python script using `frd_model.Master` - never edit the JSON by hand:

```python
import sys; sys.path.insert(0, S)
from frd_model import Master
m = Master.new(meta, path)            # first run      |  m = Master.load(path)   # later runs
m.add_session({..., 'meeting_date': '1 Oct 2026', 'span': '17:30-31:00 of 55:46'})   # meeting_date = ORIGINAL meeting, not the capture
m.add_section({...})                  # X.1 overview blocks, figures, X.2 layman, X.3 requirements, X.4+ tables
m.add_requirement(no, {...}); m.add_issue({...}); m.add_definition(...)
m.override('FR-002.3', new_text, session='03', ts='14:20', reason='...')      # logs; detects reverts
m.reject_alternative('FR-002.3', alternative, session='03', ts='15:02', reason='...')
m.resolve_issue('OI-002', session='03', resolution='...')
m.add_action_item({'id': 'AI-004', 'task': '...', 'owner': 'Client - Name', 'session': '03', 'ts': '08:58', 'due': ''})
m.close_action_item('AI-001', session='03', outcome='...')
m.add_amendment(no, '03', 'FR-002.3 revised: ... See Appendix A.')
m.link_reference('FR-002.3', 'FR-OOQ-002', 'confirms', '03')   # only when a reference FRD is loaded
m.bump_version('03', 'Session 03 incorporated: ...')   # once per run, last; stamps the trail
m.finalise()                                           # mode=final only
m.save()
```

Field-by-field meaning of every object is in `schema/frd-model.schema.json`; the content
rules (what is black, blue, teal; how to write requirements, layman blocks, issues) are in
`reference/content-rules.md`. Figures: copy the cropped image to `<project>/img/` and
reference it as `img/<name>.png` with `width_emu` 5943600 (full), 5257800 (half) or 3200400 (phone).

### 4. Render

```bash
python3 $S/render_docx.py <master.json> <Project>_FRD-vN.docx
```

N is the minor version from the master (0.3 -> v3). Never hand-edit the rendered files.

**HTML - ask after every run**, once the Word file has passed verification (step 5), in
these words, because people do not remember a skill's options:

> "Generate the HTML page now, or only at the final run? It is rebuilt from the master, so
> nothing is lost by waiting."

On "now": `python3 $S/render_html.py <master.json> <Project>_FRD-vN.html --index`, run
`verify.py` with the HTML (text equality), and skip the browser screenshot unless this is a
`final` run or the user asks to see it. On "later": say in the hand-over that the HTML is
one command away and move on. On a `final` run generate it without asking.

### 5. Verify before delivering

```bash
python3 $S/verify.py <master.json> <out.docx> [<out.html>]
python3 /mnt/skills/public/docx/scripts/office/soffice.py --headless --convert-to pdf <out.docx>
python3 $S/find_pages.py <out.pdf> "7. FR-005" "Open Issues" "Appendix A" "Appendix B" "Appendix C"
pdftoppm -jpeg -r 50 -f <from> -l <to> <out.pdf> pg      # ONLY the pages find_pages names
```

`verify.py` must print `RESULT: PASS` (no jargon in layman text, numbering continuous incl.
AI ids, every action item has an owner, reference links resolve, layman blocks within length;
text equality when the HTML exists). Fix the master and re-render; do not suppress a check.

Then **look only at the pages that changed**: the cover, the first two pages of every new
section and of every section that received an override or amendment, the Open Issues
section, and the first page of each appendix. Pages that were unchanged since the previous
run were checked when they were new; do not re-render the whole document to images. On a
`first` run or a `consolidate`/`final` run, look at every page. On the pages you look at,
confirm: sections start on new pages, tables fit, figures show only shared content, captions
sit under figures, `[rev N]` markers match the trail.

### 6. Deliver and hand over

Deliver the `.docx` (and `.html` + `index.html` when generated), the updated master JSON, the `img/`
folder and, when built, the `workflows/` and `visuals/` folders. **Website (v1.9)**: put the FRD html, `workflows/`,
`visuals/` (and an optional `downloads/`) in one folder and run
`python3 $S/render_site.py <master.json> <site> --frd <Project>_FRD-vN.html [--base-url https://<host>]` - a left menu
(FRD sections, System Overview, Information Architecture, every workflow, downloads) with the page on the right, one
address per page; `--theme warm` (default: warm paper, Inter / Source Serif 4 / JetBrains Mono bundled in
`assets/fonts`, terracotta accent; the FRD body keeps its navy convention at a larger 12pt; menu groups and items open
with clear chevron arrows) or `--theme classic`, saved in the master; with `--base-url`, re-render the docx / html so the Word file links to the hosted pages; if the master lives in a user folder, save there (if the previous render is open in
Word, save under a new name and say so).

**Reconfirm the table of contents (v1.15)** - print the TOC of the rendered document with every level
(`python3 $S/toc.py <Project>_FRD-vN.docx --md`) and share it at the end of the hand-over: "This is the table of
contents used. Confirm it, or tell me what to rename, merge, move or add." Changes go into the next run.

Report what was added, what was overridden (was ->
now), issues resolved, and every judgement call, plainly. Write `project-status.md` from the
template in `reference/project-status-template.md` - it is a human summary; the index in the
master is the record.

## Reference FRD (optional checklist)

When another document already lists requirements for the same system (a requirement-sheet or HLD-based FRD
written by someone else), load it once as a hidden checklist - it is never printed and never treated as
something the client said:

```
python3 scripts/import_reference.py <master.json> <other.docx> --doc-id REF --title "<title, author, date>" [--id-prefix FR]
```

- Every run: while reading the transcript, check `reference_frs` for the same topic. When the meeting
  confirms, partly covers, extends or contradicts one of them, call
  `m.link_reference(fr_id, ref_id, 'confirms'|'partial'|'extends'|'contradicts', session)`. A contradiction
  also gets an open issue quoting both versions (spoken wins in the FR). List the links in the plan.
- Appendix B gains a "Related FR (reference)" column automatically once any link exists.
- `m.reference_coverage()` / the index give covered / partial / contradicted / uncovered counts; put them in project-status.md.
- Final run only: back-link any earlier requirements not yet linked; then for each still-uncovered reference
  requirement, propose (in the plan) the section it belongs in, then `m.adopt_reference(section_no, ref_id, new_fr_id)`. It is rendered blue and Appendix B shows
  "Not discussed - <reference title>", so the client sees what was assumed rather than said.
  Reference items with no matching section go into a new section grouped by the reference's module.

## Functional view: modules, features, workflows (optional, v1.5)

Read `reference/workflows.md` before using any of this. In short:

- **Import from a SOW** (when the user gives one and names its sections):
  `python3 $S/import_sow.py extract <sow.docx> --doc-id SOW --title "<title>" --out <dir>/sow --map "<kind=section[:module] ...>"`
  then show the review file in the plan (counts, every item, unparsed tables, missing sections); fix ids,
  modules, `uses` and actor names in the review JSON; after approval
  `python3 $S/import_sow.py apply <master.json> <dir>/sow.review.json`. Imported items are `indicative`.
- **Restructure** (inside a `consolidate` run, once): organise the document by module - modules `M001..`,
  each requirement section becomes a feature (its FR family) inside a module (`section['module']`),
  screens and integrations per module, Overall Workflows after the modules. Add items with `m.add_item(...)`,
  map SOW features to FR families (`m.map_feature`), set `m.meta['layout'] = 'modules'`, then
  `python3 $S/renumber.py <master.json> --relabel --dry-run` and show the number map and every rewritten
  reference in the plan (references to OTHER documents' sections must not move - fix by hand); run it
  for real after approval. Requirement ids never change; a module is never labelled FR.
- **Every later run**: confirm (`m.confirm_item`), change (`m.update_item`) or flag
  (`m.mark_differs(..., oi_id)` -> Appendix D, possible Change Request) the items a session touches;
  place each new requirement in a feature; list all of it in the plan.
- **Render**: the FRD renderers print the new parts automatically. Workflow pages:
  `python3 $S/render_workflows.py <master.json> <project>/workflows` (index with business workflows + one page
  per module with use-case and integration workflows, swimlanes). Adding a module or a feature section later
  changes numbers: run `renumber.py --relabel` (the verifier fails until you do).
  Look at every page that has a swimlane after a change to it.
- **Swimlanes (v1.8)** - after the Information Architecture, the same method on every project: data codes; draft
  with `python3 $S/swimlanes.py scaffold <master.json> all --out swimlanes.json`; edit (trigger to outcome, every
  human step names its IA screen, a decision with Yes / No, `goto` for correction loops, data reads / writes);
  `python3 $S/swimlanes.py apply <master.json> swimlanes.json --session NN`; render and look. Steps in
  `reference/workflows.md` "Drawing the swimlanes".

## Document-based FRD - no meetings (v1.15)

When the FRD is built from documents only (a SOW, PRD, addenda), each source document is a **session**:
`add_session({'id': '01', 'meeting_date': '<document date>', 'span': '<document name and version>', 'kind': 'document'})`.

- Skip step 1 (screenshots); there is no transcript to read. Say "document-based" in the plan.
- Instead of a timestamp, every requirement's `ts` holds the place in the document: "SOW §5.2", "Addendum 07 F-01".
  Appendix B then reads Session 01 (date, document) + that reference.
- Colours: what the document states and what the client has agreed is black; a solution provider suggestion the client has not
  confirmed is blue and is labelled "Suggested by <solution provider> - <client> to confirm" (never call it a "proposal" when
  the system itself has a business object called Proposal) and gets a query in the Queries section and, where it
  leaves the system undecided, an open issue.
- Changes against the baseline document (new screens, extended screens, changed rules) are `differs` items and land
  in Appendix D (possible Change Requests).
- Headings in some SOWs are numbered by Word, not in the text: `import_sow.py` needs the numbers in the text - make a
  numbered working copy of the document outside the user's folder and import from it.

## Queries for the customer (v1.15)

A dedicated section right after Open Issues, "<n>. Queries for <client> (Clarifications Needed)", grouped by module:
ID (Q-001..), Question, Suggestion / assumption (blue), Source, Related (FR / OI), Needed by, Status.

```python
m.meta['client_short'] = '<CLIENT>'                    # used in the heading; default meta['client']
m.meta['client_queries_section'] = True           # print the section even before the first query (fixed template)
m.add_client_query({'question': '...', 'suggestion': '...', 'source': 'SOW §15 / Addendum 04 D-01 / wireframe S32',
                    'module': 'M002', 'fr_ids': ['FR-009'], 'oi': 'OI-004', 'needed_by': 'FRD sign-off', 'session': '01'})
m.answer_client_query('Q-001', 'Yes, per routing rule', session='05')   # kept, never deleted
```

Collect queries from: the document's own open-queries / client-action-items section, the solution provider's suggestions above,
assumptions marked "confirm in Requirement Analysis", and the open points of every screen / wireframe. Remove
duplicates; one query per decision. An open issue (undecided about the system) and its query point at each other.
`verify.py` checks the Q ids are continuous and that every cited FR / OI exists. (Wireframe customer queries,
CQ-nn, stay on the wireframe pages; copy the ones the FRD depends on into this register.)

## Existing diagrams, workflows and screens (v1.15)

When the project already has diagrams, IA pages, workflow pages, wireframes or high-fidelity screens, link them -
do not redraw:

- Information Architecture and System Overview items: `m.add_item('visuals', {..., 'url': '<relative or full link>'})`.
  `visual_url` uses `url` first; `render_visuals.py` skips such items (never redraws them).
- Workflows: add them as items with their link in `notes` / `description` ("Page: <workflows folder>/<role>/<workflow>.html").
- Screens: put the wireframe and high-fidelity links in `purpose` ("Wireframe S13; HF ADM-01").
Draw with the skill only what does not exist (often the functional landscape and the System Overview diagrams).

**Links work outside the folder.** When the pages are published (a website, an intranet), write every link as the full
URL (`https://<host>/...`), not a path relative to the FRD: the Word file is emailed and opened anywhere. Check each
linked file exists before delivery and tell the user which links work only after the site is deployed.

## Dashboards section (v2.3)

Many products have dashboards, so the FRD has a fixed **Dashboards** section, printed right after the Information Architecture (in the fixed template, always; without it, only when dashboards exist). It is a register: the requirements stay in their feature sections and the register maps them to screens.

```python
m.add_item('dashboards', {'id': 'D02', 'title': 'Tenant Dashboard', 'roles': ['A2'], 'screens': ['WF-03'], 'fr_ids': ['FR-024', 'FR-010'],
    'purpose': 'what the dashboard shows, in one sentence',
    'panels': [{'name': 'Response time (p95)', 'fr': 'FR-024.1', 'screen_item': 'WF-03 item 3',
                'source': 'live | measured | ...', 'target': 'under 250 ms (FR-043)'}]}, status='analyst', session='06')
# no dashboard in the product:
m.set_empty('document', 'dashboards', 'na', reason='the product has no dashboard; results are read through the API only')
```

N+1.1 *Dashboards at a Glance* (Ref, Dashboard, Roles, Screens, Requirements, What it shows, Status) and N+1.2 *Panels* (one row per panel: dashboard, panel, requirement, screen item, source, target or status). Rules: every figure says whether it is **live** (from operational records) or **measured** (from a test run on data with known answers - accuracy rates such as false-accept cannot come from live traffic); every graph has a table view and an export; a shared parameter table (for example targets and how they are measured) stays in one feature section and the panels point to it. `verify.py` prints a DASHBOARDS line: roles must be actors, screens must be wireframes, requirements must exist; a project with neither dashboards nor a Not-applicable statement gets a warning. The section number follows the Information Architecture, so the sections after it move by one (run `renumber.py`).

## Information Architecture register and IA-based workflows (v1.15.2)

When the project has one information architecture (IA) per role, the FRD lists them twice:

**N+1.1 Information Architectures at a Glance** - one row per IA visual (printed whenever IA visuals exist):

```python
m.add_item('visuals', {'id': 'V06', 'kind': 'ia', 'role': 'A1', 'roles': ['A1'], 'title': 'Information architecture - Initiator',
    'ia_label': 'IA 03 - Initiator',            # first column
    'roles_text': '',                           # optional override, e.g. 'All roles (A1-A8)' for a shared login flow
    'overview': 'what the role does there, in one or two sentences',
    'landing': 'Initiator Dashboard (#51)',     # default: spec dashboard title
    'screens_text': '17 wireframes: #13-#19 ...; new #51, #52',   # default: count of spec screens
    'page_url': 'https://<host>/<IA page>',     # the IA's HTML page; default: the diagram link
    'url': 'https://<host>/<IA image or page>', # existing diagram, linked not drawn
    'menus': 'main menus (used in N+1.2 when there is no spec)'},
    '04', 'IA 03', status='stated', source_ref='Add. 03')
```

N+1.2 Information Architecture Diagrams is the earlier table (Ref, Role, Menus, Status, Page).

**N+2.x Information Architecture-based Workflows** - the workflows drawn per IA (role), grouped like the IA workflow
website. Give each such workflow `ia_group`, `relation` (Copy of W1 / New version of W3 / New), `screens` and `page`;
they leave the Module / Use-case table (they still appear under their module and in the business-workflow coverage).
Workflows another IA reuses are listed in its group as shared rows, not duplicated:

```python
m.structure()['ia_workflows'] = {'index_url': 'https://<host>/IA-Workflows/index.html', 'groups': [
    {'id': 'IA03', 'title': 'IA 03 - Initiator', 'url': 'https://<host>/IA-Workflows/03-Initiator/index.html', 'shared': []},
    {'id': 'IA04', 'title': 'IA 04 - First Processor', 'url': '...', 'shared': [
        {'id': 'FP-06', 'title': 'Proposal tracking', 'see': 'IN-07', 'screens': 'S23, S24', 'page': '...'}]}]}
m.add_item('workflows', {'id': 'IN-01', 'kind': 'module', 'module': 'M003', 'title': '...', 'ia_group': 'IA03',
                         'relation': 'New', 'screens': 'S51', 'page': '...', 'fr_ids': ['FR-018.1'], 'actors': ['A1']}, '04')
```

The website (`render_site.py`) picks these up: the Information Architecture menu opens each IA at its `page_url`, and
the Workflows menu lists the module workflows (by `page`), every IA group with its workflows and the business
workflows section - no `workflows/` folder is needed when the pages already exist elsewhere.

Fixed template: with no IA-based workflow the sub-section prints one statement
(`m.set_empty('document', 'overall_ia', 'na', reason=...)`). `verify.py` checks that every `ia_group` is a group and
every shared row points to an existing workflow. The Actor-wise table then summarises each actor and points to the IA
groups instead of repeating them.

## Standard table of contents (v1.15)

The module layout, every level - propose it at intake, with the real modules and features filled in:

    Cover · Document History · Table of Contents
    1. Introduction - 1.1 Purpose · 1.2 Scope · 1.3 Source Sessions (meetings and / or documents; reference documents)
    2. Definitions
    3. Functional Landscape (with a link to the landscape diagram)
    4. Actors
    5.. one section per module: M00n - <module>
        n.1 Overview · n.2 Features
        n.3.. one sub-section per feature: FR-0NN <feature>
              n.x.1 Overview · n.x.2 Layman Description (only when layman = yes) · n.x.3 Functional Requirements ·
              n.x.4 Screen Field Reference (always the last table)
        then Workflows · Screens · Integrations of the module
    N.   System Overview - N.1 Concept Infographics · N.2 Ecosystem View · N.3 State Machines
    N+1. Information Architecture - N+1.1 Information Architectures at a Glance · N+1.2 Information Architecture Diagrams
    N+2. Overall Workflows - Module / Use-case · Integration · Actor-wise · Information Architecture-based Workflows
         (one group per IA) · Business Workflows
    N+3. Open Issues
    N+4. Queries for <client> (Clarifications Needed)
    Appendix A. Revision Trail · Appendix B. Requirement Provenance · Appendix C. Action Items ·
    Appendix D. Differences from Source Documents

## Fixed template (v1.6)

Every part of the template is always printed; a part with no content carries one explicit statement instead
of disappearing. Applies to: a module's Features, Workflows, Screens and Integrations; a feature section's Screen
Field Reference (always its last table); Actors; the four Overall Workflows sub-sections; Open Issues;
Appendices A, C and D. Three statements, never anything vaguer:

- `none` (default) - "None identified in the sessions to date (Sessions 01-NN)."
- `na` - "Not applicable - <reason>." The topic does not apply; a reason is mandatory.
- `tbc` - "To be confirmed - <what>; see OI-0NN." Expected but unknown; an open issue is mandatory.

Record a decision with `m.set_empty(scope, key, kind, reason, oi)` (scope = module id, section number or
'document'). Propose every `na` / `tbc` in the plan - never decide "Not applicable" silently. `verify.py` lists the
parts still at `none` as warnings; `finalise()` refuses while any remain, so the final run decides each one.
`meta.fixed_template = false` turns the behaviour off for a project that does not want it.

## System Overview and Information Architecture (v1.7)

Read `reference/visuals.md` before using any of this. Two template sections, after the modules and before Overall
Workflows (legacy layout: after the last requirement section), always printed. The analysis runs in that order -
landscape, actors, modules and features; then System Overview and Information Architecture; then the workflows
(each human step names an IA screen); then the wireframes (one per IA screen, see "Wireframes"):

- **System Overview** - N.1 Concept Infographics (how the main entities, quantities and rules connect), N.2
  Ecosystem View (who takes part and how they interact), N.3 State Machines (UML life cycle of the main business
  object).
- **Information Architecture** - one diagram per role that signs in: Login > landing page > menu groups > screens,
  what the user can do on each, the FRD section and FR ids behind it, and the screen / figure that shows it.

The FRD lists each diagram with a link to its companion HTML page - no pictures in the document. Until the pages
are hosted the Page column reads "To be published (<file>)". A part with no diagram says Not applicable (with the
reason) or To be confirmed (with the OI) - `set_empty`, proposed in the plan like every other empty part.

- Build them at a `consolidate` / `final` run (they summarise the whole document) and BEFORE drawing the workflow
  swimlanes; propose the list of diagrams, each kind's Not applicable decisions and every IA role in the plan.
- Store each as `m.add_item('visuals', {...})` with a `spec` (shapes in `reference/visuals.md`); draft an IA with
  `python3 $S/render_visuals.py <master.json> --scaffold-ia <actor id> --out ia.json`, then edit it.
- Render: `python3 $S/render_visuals.py <master.json> <project>/visuals --png` (index, one page per diagram, SVG and
  PNG). Look at every PNG; fix a badly routed arrow with `sides` / `via`. Set `structure.visual_pages.base_url`
  (a hosting URL, or `visuals` when the pages sit next to the FRD html) so the FRD carries real links. With
  `visual_pages.frd_url` set, Section / FR / OI / W-numbers in the diagrams are clickable (v1.10). The links run both
  ways (v1.11): in the FRD html every Section, FR, OI, AI, Figure, W / IBW and V number is a link, and each feature
  section gets a "Shown in" line (docx and html) naming its diagrams, IA screens and workflows - printed only once
  they exist, so early versions simply have no line.
- **Functional landscape diagram (v1.12)** - at the same run, add one `kind: 'landscape'` item: bands as rows, the
  modules of each band as pastel cards (id · name, a few keywords, a scope tag such as TO CONFIRM / NEXT STAGE), the
  band note, arrows between bands and a caption. It is drawn from `structure.bands` / `structure.modules`, linked
  from the Functional Landscape section ("The landscape as a diagram"), and listed first under System Overview on
  the website.
- All diagrams use pastel fills with dark text. Every diagram page and every swimlane has an ↗ button (top right)
  that opens the whole diagram full page in a new tab. FRD html links carry a clear blue underline.
- Later runs: say in the plan which diagrams a session changes, update them (`update_item`), re-render.

## Wireframes (v1.14)

Read `reference/wireframes.md` before drawing any. After the workflows, one wireframe per screen of every role's IA,
built in batches with the user's go-ahead on each batch:

- **Default design system (v2.5):** use `../../reference/default-system-guide` (visual style guide and Storybook of the reference project) for the look unless the client or tenant has its own. Ask only whether they have their own; if not, do not ask again.
- Ask once whether the client has its own design system / style guide, the kind of application (responsive web, handheld ...) and the
  batch plan. The design system is copied into the project and only read; pages work offline (React, Babel, Lucide and
  fonts are bundled with the skill).
- Screen list first: `m.add_item('wireframes', {...})` from the IAs - merges (shared screens with role views, panels
  folded into their page), login and landing pages, gaps (workflow steps that name no screen), access per role
  (Full / Approve / Edit / View, assumed unless stated). Show it in the plan.
- Draw a screen as `wireframes-src/screens/WF-nn.jsx` with the generic parts (`AppShell`, `DataTable`, `FilterBar` ...)
  and the design system's components; never invent a field; mark callouts with `Mark` and anything the customer must
  decide with `Ask` + `m.add_query(...)` (CQ-nn, with the assumption drawn). Fill `spec` (headline, intro, items,
  missing).
- `python3 $S/render_wireframes.py <master.json> <site>/wireframes`, then `render_site.py`: the menu gets **Wireframes**
  (role x screen matrix, then each role's screens in menu order) and **Inputs needed from customer**. Check every
  drawn screen at Desktop / Tablet / Mobile and annotated; `verify.py` checks the WIREFRAMES.

## Hand-over to high-fidelity screens (v2.4)

The wireframes are the input of the next skill, **create-high-fidelity-mockups** (per-IA gap review, then the
high-fidelity screens). Four things make that hand-over clean; set them while drawing, not afterwards:

1. **States per screen.** `m.set_states('WF-27', [{'id': 'list', 'label': 'List'}, {'id': 'return-dialog', 'label':
   'Return', 'view': 'list', 'modal': True}, {'id': 'empty', 'label': 'Nothing pending', 'drawn': False}])`. Ids are
   lower-case slugs, unique per screen, the first is the default; `drawn: False` = named but not drawn yet. A screen reads
   `useWF().state` to draw each state; the page gets a State list and a "States of this screen" table, and
   `?state=<id>` opens one directly. The same ids become the high-fidelity states (`#<id>`), so `check-hf-fidelity`
   can compare state by state. `verify.py` warns when a drawn screen lists no states.
2. **IA <-> role map.** Not every IA is "one role that signs in": `roles: [...]` when several roles share one IA
   (Report Viewer + Auditor); `variant_of: '<V id>'` when an IA is a variant of another (Second Processor of First
   Processor); `ia_kind: 'capability'` + `reached_from: ['<V id>', ...]` for work any user may get without a login of
   its own (an instruction tracker, a discussion participant) - its menu group is added to the menus of the IAs it is
   reached from. The IA screen index prints the map; `verify.py` checks the references.
3. **Stable ids.** Give each IA a short `hf_code` (e.g. `INI`, `PRC`, `RPT`); the high-fidelity id is then
   `HF-<code>-<screen number>` and, once built, `m.item('wireframes', id)['hf'] = {'id': ..., 'page': ...}` links the
   wireframe to it. Wireframe -> high-fidelity -> application keep one numbering, so mapping pages, the RTM and the
   pixel tests line up without a lookup table.
4. **Queries into the review.** When a customer query is taken into a per-IA review, record it:
   `q['review'] = {'ia': '<V id>', 'id': '<decision id>'}` - the team answers once, under one id.

`render_wireframes.py` writes `wireframes/hf-handover.json` (IAs with roles, kind, reach and screens in menu order;
screens with states, access, queries and `hf`; the customer queries) - the file the high-fidelity skill starts from.

## v2.0 additions - product FRDs for customers (2026-12-04)

Use v2 when the FRD is a **feature list for a product** that business readers review. All items are additive; v1 behaviour is unchanged.

1. **Layman first, technical after.** Every feature has a Layman Description plus a worked example (explanation 250-900 chars, example 150-550); `verify.py` checks length and jargon (list the allowed terms in `meta['jargon_allow']`). Define every abbreviation in the Definitions section (e.g. accuracy and speed measures: FAR, FRR, APCER, BPCER, latency, p95, throughput) and use name plus abbreviation on first use in a requirement.
2. **Date, weekday, time everywhere.** `frd_model._today()` / `now_stamp()` return 'Fri, 4 Dec 2026' / 'Fri, 4 Dec 2026, 14:30 IST'; use them for sessions, versions, outputs.
3. **Tags and Offering Matrix.** `section['tags']={'offering','phase','status'}` and `meta['offering_matrix']=True` (Full-stack / SDK offerings, phases); `verify.py` fails on a missing tag.
4. **Queries as an Excel file.** `scripts/make_queries_xlsx.py <master.json> --out <folder>` writes `downloads/<Project>_Queries_for_<Client>.xlsx` (How-to sheet; Questions sheet with a reply dropdown and yellow input columns). Set `meta['client_queries_file']='downloads/<file>.xlsx'` so the FRD and the HTML link it. Write queries as full descriptive sentences in layman terms, assumptions as sentences, not keywords.
5. **IA and workflows for admin consoles** (offering with an SDK: only the admin part has screens). Workflows are started by API calls, so swimlane lanes are actor / engine / screen / data / external; human steps name an IA screen in `refs`. Pipeline order: build -> `renumber.py --relabel` -> xlsx -> `render_visuals.py --png` -> `render_workflows.py` -> `render_docx.py` (verification copy) -> `render_html.py` -> `render_site.py` -> `verify.py`. `samples/fdapi-build/run_all.py` is a working driver; keep `_build/` content files (content_*.py, queries.py, build.py, stage2.py) as the only place to edit, never the JSON master.
6. **Diagram PNGs** work with Playwright using Chrome or, failing that, Edge (`channel='msedge'`).
7. **Vercel publishing.** `assets/vercel-site/` holds a password-gated static site template (middleware.js reads `SITE_PASSWORD` from the Vercel project; no secrets in files), `publish.py` (copies the FRD site without `_build`, `_work`, master JSON), `deploy.bat`, and `system-design/` (visual style guide, palette to be swapped for the client's brand). Put the site folder `SOW-HTML` at the project root, next to the source documents, not inside the FRD folder.
8. **Parameter tables.** A feature may carry a non-screen table (`table={'title','note','headers','rows','widths','col_styles'}` plus `na=` to keep the screen-fields entry "not applicable"): used for a consolidated parameter table (name, abbreviation, meaning, target, how measured) in the NFR speed and accuracy feature; Definitions and other sections point to it.
9. **Wireframes from a content file.** `samples/fdapi-build/wf_content.py` (screen list, specs, JSX, customer queries in one place) and `stage3.py` (writes `wireframes-src/`, adds items and queries, maps the client's brand to `theme.css`); run `render_wireframes.py` after the workflows. Wireframe pages need `--allow-file-access-from-files` (or an http server) to be viewed locally; Vercel serves them directly. Merge screens that show the same figures (e.g. landing dashboard + KPI dashboard) and say so in the intro.
10. **Everything follows the IA (v2.2, generic rule).** Order: IA (one per role) -> workflows per IA -> wireframes per IA. Give each workflow of a role `ia_group` (+ `relation`, `page`, `screens`) and list the groups in `structure['ia_workflows']['groups']` (`id`, `title`, `visual` = the IA visual id, `url`, `shared` rows for a workflow owned by another IA). `render_workflows.py` then writes one page per IA (`ia-<id>.html`: traceability table, shared rows, swimlane per workflow, screens linked to wireframes) and module pages only for workflows outside any IA (API, integration). `render_wireframes.py` writes one screen index per IA (`ia-<visual id>.html`: screens in menu order, role access, workflows using each screen, status, inputs); the site menu opens these; the FRD sections N+1.1 and N+2.x list them. Every IA screen must be named by a step of an IA workflow (`verify.py` warns; a wireframe id such as WF-01 in `refs` names login and landing screens). Add small workflows where a screen has none. See `samples/fdapi-build/stage4.py`.
11. **Order of work agreed with customers:** features and layman text -> approval -> IA and workflows -> approval -> admin wireframes (`reference/wireframes.md`) -> Word file last, after all changes. Do not deliver the .docx before the user asks; keep a verification copy in `_work/`.
12. **IA-first chain (v2.4).** IA -> workflows per IA -> wireframes per IA (with states) -> per-IA gap review -> high-fidelity screens (`create-high-fidelity-mockups`) -> `check-hf-fidelity` in the build. Keep the IA <-> role map, the states and the ids as described in "Hand-over to high-fidelity screens".

## Run modes in one line each

- `first` - new master; sections from 3; FR-001, OI-001; version 0.1.
- `append` - add the session; new sections before Open Issues; overrides logged; version +0.1.
- `consolidate` - no new transcript; whole-document sweep per `reference/consolidation.md`; findings approved first; optional `restructure` step (functional view).
- `final` - consolidate, decide every empty part still at "None identified" (`set_empty` na / tbc) - including the System Overview and Information Architecture parts - then `finalise()`: status Final, residual-issues summary, last jargon pass.

## Hard rules

- Approval gate on every run, every mode. No file is created or changed before "yes".
- Never delete: override, revert, resolve - and log it. Previous wording is carried verbatim into the trail.
- Later session wins by default; every override is shown in the plan so the user can reverse it.
- Never reconstruct a truncated passage; log an open issue with timestamp and partial wording.
- Layman text contains no system vocabulary (`meta.jargon_terms` plus "master data", "SKU", "pack size").
- Formatting comes only from `scripts/`; do not re-style, do not hand-build cover/TOC/header.
- Keep the skill client-agnostic: nothing about a specific customer goes into the skill folder.
- Traceability: every requirement carries session + timestamp; every session carries `meeting_date`. The renderers add a
  "Source: Session NN (date, span)" line under each section heading and Appendix B (Requirement Provenance) - never hand-write these.
- Action items (Appendix C) are tasks for people, distinct from open issues (undecided points about the system); owner = the person who committed.
- Functional-view items carry a status (stated / analyst / indicative / depends / differs); never delete one, and every `differs` or `depends` item has an open issue.
- Fixed template: no template part is ever omitted; an empty part says None identified / Not applicable (with reason) / To be confirmed (with OI).
- Wireframes trace every field to the FRD; anything not stated is a marked proposal or a customer query (CQ) with the assumption drawn.
- Every drawn wireframe lists its states (v2.4); state ids, IA codes and screen numbers are never renumbered once a high-fidelity screen uses them.
- Diagrams (System Overview, Information Architecture) are drawn from the master by `render_visuals.py`, never by hand;
  every FR, OI and section they cite must exist; anything not said in a session is marked Assumed - confirm.
- Intake first (v1.15): the intake questions are asked and the table of contents is agreed before the plan; the TOC is
  shared again at the end of every run for reconfirmation.
- A reference FRD is a checklist, never evidence: its items enter the FRD only via a meeting link or, at the final run, as blue "Not discussed" requirements.
