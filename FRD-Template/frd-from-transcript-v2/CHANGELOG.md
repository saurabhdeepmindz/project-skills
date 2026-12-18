# Changelog

## 2.6 - 2026-12-15

- Intake question 10 (new): product type (application / product / platform), multi-tenant yes/no, first tenant, public APIs. The answer adds a Tenancy and platform section and an API and integration section to the table of contents, a tenant dimension to roles and data, and isolation / per-tenant-limit requirements. Master meta keys `product_type`, `multi_tenant`, `first_tenant`, `public_api`, `hierarchy`. Also asks for the tenant hierarchy (owner > tenant > sub-units > end user), what is configurable per tenant (including the AI model / avatar tier, platform default with per-tenant override), and says channels, deployment and non-functional topics are features inside the platform module, not modules. Output folder is now question 11.
## 2.5 - 2026-12-09

- **Default system guide:** wireframes use `reference/default-system-guide` (visual style guide, brand tokens, Storybook, from the reference project) unless the client has its own; the intake asks only whether the client has its own.
- **Wording:** the party that builds the product is the "solution provider", never "vendor", in everything the reader sees (the master key `vendor` is unchanged).

## 2.4 - 2026-12-05

- Hand-over to high-fidelity screens (new SKILL.md section, `reference/wireframes.md` §4a, rule 12 IA-first chain):
  - **States per screen**: `m.set_states(wf, [...])` (`spec.states`: id slug, label, drawn, view, modal, note); `useWF().state` in screens; State list, `?state=` and a "States of this screen" table on every wireframe page (`WfKit.jsx`).
  - **IA <-> role map**: `ia_kind` signin | capability, `reached_from`, `variant_of`; several `roles` per IA. Capability menu groups are added to the menus of the IAs they are reached from (`render_wireframes.role_menus`); the IA screen index prints the map.
  - **Stable ids**: `hf_code` per IA, `hf: {id, page}` per wireframe, linked from the annotated page.
  - **Queries into the review**: `review: {ia, id}` on a customer query.
  - `render_wireframes.py` writes `hf-handover.json` (input of create-high-fidelity-mockups).
  - `verify.py` WIREFRAMES: state ids, duplicate states, `view` targets, IA kind / reach / variant references, review links; warning for a drawn screen without states.
- Backup of the 2.3 files changed here: `_bak_v23/`.

## 2.3 - 2026-12-05

- New fixed section **Dashboards** after the Information Architecture: `structure.dashboards` items (D01.., roles, screens, fr_ids, panels with source and target), `m.set_empty('document', 'dashboards', 'na', reason=...)` when none; tables *Dashboards at a Glance* and *Panels* (`structure_view.visual_blocks`, `frd_model.visual_parts`, `dashboards()`); `verify.py` DASHBOARDS check. Later sections move by one number.

## 2.2 - 2026-12-04

- Workflows and wireframes follow the Information Architecture: per-IA workflow pages (`render_workflows.py`, `structure.ia_workflows` groups with `visual`), per-IA wireframe screen index (`render_wireframes.ia_index_page`), site menu entries, `verify.py` check that every IA screen is used by an IA workflow step and that wireframe ids in refs name login/landing screens. Sample `samples/fdapi-build/stage4.py`.

## 2.1 - 2026-12-04

- Added samples for the wireframe batch (`wf_content.py`, `stage3.py`), parameter-table guidance, wireframe local-viewing note.

- `scripts/make_queries_xlsx.py` (generic Excel of client queries), `assets/vercel-site/` (Vercel site template, publish.py, deploy.bat, style guide), `samples/fdapi-build/` (working build driver), SKILL.md section "v2.0 additions", name `frd-from-transcript-v2`; definitions guidance for accuracy and speed abbreviations.

## 2.0 - 2026-12-04 (copy of 1.15.3 made for product FRDs; the original skill folder is unchanged)

- Dates carry the weekday: `frd_model._today()` gives 'Fri, 4 Dec 2026'; `now_stamp()` gives 'Fri, 4 Dec 2026, 14:30 IST'.
  Pass these strings as `meeting_date` / `date`; the session label printed on sections, open issues and action items now
  shows date, weekday and time (open-issue headings now print the session label, docx and html).
- Feature tags: `section['tags'] = {'offering': 'Core | Full-stack only | SDK only', 'phase': 'P1..', 'status': 'Available (POC) |
  Planned | Depends on client hardware'}` printed under each feature heading; with `meta['offering_matrix'] = True` the
  Functional Landscape gets an **Offering Matrix** sub-section (`structure_view.offering_matrix_blocks`) and `verify.py`
  fails when a feature lacks a tag.
- `meta['client_queries_file']` (e.g. 'downloads/<Project>_Queries.xlsx') adds a line to the Queries section pointing to the spreadsheet
  version, linked in the html; `downloads/` files are listed in the site menu.
- `render_visuals.py --png` falls back to the installed Microsoft Edge or Chrome when Playwright has no downloaded browser.
- `render_visuals.py --png`: the page that is photographed declares UTF-8 (middle dots and UML guillemets no longer show as "Â·").
- Layman length limits relaxed for business readers: explanation 250-900 characters, example 150-550.

## 1.15.3 - 2026-11-17

- `render_site.py`: diagrams made elsewhere (`url` / `page_url`) open at their own address from the menu and the home
  page (thumbnail when the url is an image); an "Information Architectures at a glance" entry links the FRD register;
  when the workflow pages were made elsewhere (workflows with `page`, `structure.ia_workflows`), the Workflows menu
  lists the module workflows, the IA groups with their workflows (shared rows marked) and the business workflows
  section of the FRD; `--base-url` sets the workflow base only when the site has its own `workflows/` folder; the
  home page mentions layman descriptions only when layman = yes
- `render_visuals.py`: the diagram index links url items to their own page instead of a page that is never drawn

## 1.15.2 - 2026-11-17

- Information Architecture section in two parts: **Information Architectures at a Glance** (IA, roles, overview,
  landing page, screens, source, page link - from `ia_label`, `roles_text`, `overview`, `landing`, `screens_text`,
  `page_url` on IA visuals, with defaults from the IA spec) and **Information Architecture Diagrams** (the earlier table)
- Overall Workflows: new **Information Architecture-based Workflows** sub-section before Business Workflows, one group
  per IA (`structure.ia_workflows.groups`, workflows tagged `ia_group`, shared rows `see` another workflow); such
  workflows leave the Module / Use-case table; `overall_ia` empty statement; `verify.py` checks groups and shared rows
- SKILL.md: standard TOC updated; links to published pages are written as full URLs so the Word file works anywhere

## 1.15.1 - 2026-11-17

- `renumber.py --relabel` leaves references to other documents alone when the document is named next to the number
  ("SOW §4.2", "PRD Section 3", "Add. 07 §2", "Section 4 of the SOW")
- Cover "Note on Colour Convention": document-based wording when every session is a document; the dark-teal Layman
  sentence only when layman = yes (docx and html)
- `verify.py`: visuals linked by `url` (existing IA / overview pages) are not checked for drawing details
- Information Architecture table: an IA linked by `url` shows its `menus` (or purpose) in the Menus column

## 1.15.0 - 2026-11-17

- Intake questions before anything else: source (transcripts / document only / both), meeting notes or screenshots,
  layman yes / no, languages, cover details, reference documents, points already agreed, existing diagrams /
  workflows / wireframes (link or draw), queries section, output folder; then the table of contents is proposed and agreed
- Document-based FRD (no meetings): each source document is a session; `ts` holds the document reference
  ("SOW §5.2"); vendor suggestions in blue as "Suggested by <vendor> - <client> to confirm"
- **Queries for <client>** section after Open Issues (`add_client_query`, `answer_client_query`, Q-001..), grouped by
  module, in docx, html and the TOC; `verify.py` checks Q ids and cited FR / OI
- Existing pages: `url` on visuals - linked, never redrawn (`render_visuals.py` skips them)
- Standard table of contents written down in SKILL.md; `toc.py` prints every heading level of a rendered FRD and the
  TOC is shared again at the end of every run for reconfirmation

## 1.14.2 - 2026-11-05

- `wireframe_pages.style_guide`: the client's style guide (PDF or HTML) is published next to the wireframes and listed
  as "Style guide" under Wireframes in the website menu and on the home page

## 1.14.1 - 2026-11-05

- Customer inputs in one file: `render_wireframes.py` also writes `customer-inputs.csv` (id, screen, roles, area, question,
  assumption, related OI, status, answer); a download link on the register page and in the "Inputs needed from customer" menu
- Wireframe shell: menu items that wrap get breathing room

## 1.14.0 - 2026-11-05

- Wireframes: new item kind `wireframes` (WF-nn, mapped to the IA screens they cover, access per role, batch, spec) and
  customer queries (`customer_queries`, CQ-nn: question, assumption drawn, related OI, status; `add_query` / `answer_query`)
- `render_wireframes.py`: one page per wireframe - Wireframe / Annotated switch, Desktop 1440 / Tablet 1024 / Mobile 390
  (the screen runs in a frame of that width, so the layout really responds), role switch, Open in a new tab; annotated
  view with numbered callouts, dotted amber outlines + register of customer inputs, mapping (features -> FRD sections /
  FRs, workflows -> swimlane steps, roles -> access and IA path) and "what is deliberately missing"; placeholder pages
  for screens still to draw; role x screen matrix with gaps; customer-inputs register
- Generic responsive kit (`assets/wireframes/WfKit.jsx`, `wf.css`): AppShell from the role's IA menu, DataTable (cards
  on a phone), FilterBar, Panel, Stats, Tabs, Mark, Ask ...; restyled per project through `--wf-*` variables
  (theme.css) and the client's design system (copied, read-only; web fonts made local)
- Offline: React, ReactDOM, Babel standalone, Lucide (licences included) and Barlow Semi Condensed / IBM Plex Mono
  fonts bundled with the skill
- Website menu: **Wireframes** (matrix, then each IA role with its screens in menu order, drawn / to draw / new) and
  **Inputs needed from customer**; home page sections
- Links both ways: IA boxes show their wireframe, workflow pages list the screens their steps use, feature "Shown in"
  lines name the wireframes, FRD html links WF numbers; verify.py WIREFRAMES check
- `reference/wireframes.md`; schema entries

## 1.13.1 - 2026-11-05

- Website menu: clear chevron arrows (drawn, 28px round click target, rotate when a group or item opens) instead of
  the small text triangles; larger, darker group headings; FRD section entries at 14px
- FRD html in the warm theme: larger type (12pt body, 10.5pt tables, bigger headings and contents list), wider column

## 1.13.0 - 2026-11-05

- Web theme `warm` (new default) for the website, workflow pages, diagram pages and the FRD html: warm paper
  background, Inter for text, Source Serif 4 for headings, JetBrains Mono for file names, a terracotta accent, white
  rounded cards, spaced capital labels; the menu shows a monospace reference line under each item and a brand block
  (vendor initial, vendor, client). The FRD html keeps its navy / blue / teal convention - only fonts and top bar change
- `render_site.py --theme warm|classic` saves the choice in the master (`meta.web_theme`); `classic` is the v1.12 look
- Fonts bundled in `assets/fonts` (SIL Open Font License 1.1, licence files included) and copied into a `fonts/`
  folder beside the pages - no internet needed; PNGs are drawn with the same fonts
- New `scripts/web_theme.py` (tokens, @font-face rules, per-page CSS); IA boxes on warm paper in the warm theme;
  the full-page view of a swimlane keeps the page fonts

## 1.12.0 - 2026-11-05

- New diagram kind `landscape` (Functional landscape): bands as rows with a label box (name, scope), pastel module
  cards (id · name, italic keywords, a tag at top right - the module id, or a scope note such as TO CONFIRM /
  NEXT STAGE), the band note under the cards, arrows between bands, a caption and a legend; drawn from
  `structure.bands` / `structure.modules`; spec adds `taglines`, `tags`, `caption`, `per_row`. Linked from the
  Functional Landscape section and listed first under System Overview on the website
- Pastel palette for every diagram: key quantities, formulas / results and column headers are pastel with dark text
  (no more dark-filled boxes)
- Full-page view: an ↗ button at the top right of every diagram page and of every swimlane opens the whole diagram
  in a new tab
- FRD html links: a clear blue underline (1.5px) so links are easy to see; module ids (M001..) link to their module
  section, in the FRD and in the diagrams

## 1.11.0 - 2026-11-05

- Two-way links: in the FRD html every Section, FR, OI, AI, Figure, W / IBW and V number becomes a link (requirement,
  open issue / action item rows and figures get anchors); the docx is unchanged in wording
- "Shown in" line under each feature section's Source line (docx and html): the diagrams, IA screens and workflows that
  show the feature - printed only once such views exist
- Verifier: CROSS-LINKS - fails when an in-page link points nowhere
- Diagram pages: very wide diagrams (fit below 40%) open at 75%, centred, so text and links are readable

## 1.10.0 - 2026-11-05

- Clickable references in the diagrams: "Section N", FR ids (and the short form after them), FR families, OI numbers
  and W / IBW numbers in concept, ecosystem, statechart and IA diagrams link to the FRD section, the requirement, Open
  Issues or the workflow swimlane; the diagram is inlined in its page so the links work (also inside the website)
- IA screens list the workflows whose swimlane steps name them ("Workflows" in the green box), each linked
- FRD html: every requirement has an anchor (`#FR-027.1`); web addresses in notes are links; "Requirements cited" on
  each diagram page links to the FRD

## 1.9.0 - 2026-11-05

- `render_site.py`: one website for the FRD and its companion pages - a fixed left menu (FRD with its sections,
  System Overview, Information Architecture, business and module workflows with every W / IBW number, downloads)
  and the selected page on the right; a landing page; one address per page (`index.html#/workflows/...#W6`),
  Back works, the menu folds into a button on a phone
- Embedded mode: the FRD html, workflow pages and diagram pages hide their own side menus when shown inside the site
- `--base-url` writes absolute page addresses into the master (workflow and diagram pages, FRD link) so the Word
  file carries clickable links after a re-render; the verifier ignores page scripts in the text-equality check

## 1.8.0 - 2026-11-05

- Swimlane authoring is part of the skill, the same method on every project: `Master.set_swimlane(workflow, lanes,
  rows)` turns compact rows `(lane, kind, text, refs, data, no_to, goto)` into steps on the fixed grid (columns,
  Yes / No branches, back-jumps, data steps) and logs the change in Appendix A
- `swimlanes.py scaffold` drafts swimlanes from the master - lanes from the workflow's actors, rows from the main
  path, and for each human step the best-matching IA screen and FR id; `swimlanes.py apply` writes an edited draft;
  `render_workflows.py --scaffold W6,W7|all` does the same draft
- `reference/workflows.md` "Drawing the swimlanes": codes, draft, edit checklist, apply, render; wireframes follow
- Verifier: warns when a human step names no IA screen, and (Final) when a module workflow has no swimlane
- `render_workflows.py`: step references wrap inside the box

## 1.7.1 - 2026-11-05

- Section order follows the analysis: modules -> System Overview -> Information Architecture -> Overall Workflows
  -> Open Issues (legacy layout: requirement sections -> System Overview -> Information Architecture -> Open Issues).
  Workflows are drawn after the IA, naming its screens; wireframes come after the workflows
- One IA may cover several roles (`roles: ['A3', 'A4']`); the IA table lists them together
- `visual_pages.base_url` may be relative (`visuals`); the FRD HTML links relative `.html` cells

## 1.7.0 - 2026-11-05

- Two new template sections before Open Issues, always printed (fixed template): **System Overview** (N.1 Concept
  Infographics, N.2 Ecosystem View, N.3 State Machines) and **Information Architecture** (one row per role that signs
  in). Each lists its diagrams with reference, title, what it shows, status and a link to the companion HTML page;
  "To be published (<file>)" until `structure.visual_pages.base_url` is set. Empty parts: Not applicable (reason) or
  To be confirmed (OI) via `set_empty('document', 'so_concept'|'so_ecosystem'|'so_statechart'|'ia', ...)` or
  `set_empty('<actor id>', 'ia', ...)`
- `structure.visuals` (kind concept / ecosystem / statechart / ia, with a `spec`), handled like other structure items:
  status, `update_item` logging, Appendix A; `frd_model`: `visual_parts`, `visuals`, `login_actors`, `visual_url`,
  `unresolved_visual_empties`; printed labels `part:system_overview`, `part:information_architecture`
- `render_visuals.py`: generic, data-driven renderers on a fixed grid - concept infographic (columns, flows, feedback
  loop, numbered notes), ecosystem view (3 x 3 zones, numbered interactions, automatic gutter / channel routing,
  `sides` / `via` overrides), UML state machine (states, composites, initial / choice / final, self-transitions,
  «uses» dependency, notation legend, states in plain words), role-wise IA (Login > landing page > menu groups >
  screens with functions, green FRD / screen reference boxes); `index.html` + one zoomable page per diagram, SVG and
  PNG; `--scaffold-ia <actor>` drafts an IA from modules, screens and FR families
- Verifier: VISUALS block (ids, roles, FR / OI / section citations inside specs, unknown items, initial state,
  undecided parts, unhosted pages); HTML tables turn URL cells into links; `renumber.py` rewrites section numbers
  inside specs
- Sample: `samples/acme/build_sample_v5.py` (all four kinds, one role Not applicable)

## 1.6.0 - 2026-11-05

- Fixed template: every template part is always printed - module Features / Workflows / Screens / Integrations,
  a Screen Field Reference closing every feature section, Actors, all four Overall Workflows sub-sections, Open
  Issues, Appendices A, C and D. An empty part carries one explicit statement: "None identified in the sessions to
  date", "Not applicable - <reason>" or "To be confirmed - <what>; see OI-0NN"
- `frd_model`: `set_empty`, `empty_message`, `unresolved_empties`, `is_screen_table`, `fixed_template`;
  `finalise()` refuses while any part is still "None identified" (`force=True` to override)
- `fmt.empty` (grey italic) and `p.empty` in HTML; the screen field table is always the last table of a feature
- Verifier: warns on undecided empty parts; fails on a "To be confirmed" pointing to an unknown OI
- `meta.fixed_template = false` restores the v1.5 behaviour

## 1.5.0 - 2026-11-03

- Functional view: actors, modules (with bands), features, module workflows and integrated business
  workflows in `master.structure`, each with a status (stated / analyst / indicative / depends / differs);
  `add_item`, `update_item` (logs only the changed fields), `confirm_item`, `mark_differs`, `link_feature`,
  `differences`, `coverage` in `frd_model.py`; schema 1.1
- Module layout (after the restructure step): Functional Landscape, Actors, one section per module
  (M001..: Overview, Features summary, the feature sections = FR families nested as X.Y with X.Y.1..
  sub-sections, Workflows, Screens, Integrations), then Overall Workflows (Module / Use-case, Integration,
  Actor-wise, Business Workflows with coverage), Appendix D Differences from Source Documents (possible
  Change Requests); structure changes in Appendix A. Legacy layout unchanged until restructure.
  Both renderers share `structure_view.py`, so text equality still holds; `fmt.h3` added
- `import_sow.py` - extract actors / modules / features / workflows from a SOW by section map into a review
  file; apply after approval as Indicative items
- `renumber.py --relabel` - compares the numbers last printed with the current ones and rewrites every
  section, figure and example reference (dry-run lists them); image files copied to new names;
  `--shift` / `--map` kept for the legacy layout. Verifier fails while numbers are stale
- Screens and integrations per module; workflow kinds module / integration / integrated
- `render_workflows.py` - companion workflow pages: index (integrated workflows, module map, swimlanes,
  coverage, external systems, workflow index, glossary and codes) and one page per module; fixed-grid SVG
  swimlanes with a data lane
- Verifier: structure checks (ids, links, lanes, steps, coverage, OI for differs/depends, section start)
- `fmt.table` takes per-cell styles; new colours AMBER (differs) and LGREY (indicative)
- `render_html.py --index` no longer fails when the output is already index.html
- Sample: `samples/acme/build_sample_v4.py` (SOW import, restructure, workflows)

## 1.4.0 - 2026-11-01

- Reference FRD checklist: `scripts/import_reference.py` loads another document's requirement tables into
  `reference_frs` (hidden, never rendered); `link_reference`, `reference_coverage`, `adopt_reference` in
  `frd_model.py`; index reports coverage
- Appendix B adds a "Related FR (reference)" column once links exist; adopted requirements show
  "Not discussed - <reference title>" with origin `reference`
- Verifier flags links to unknown reference ids

## 1.3.0 - 2026-11-01

- HTML is now asked for after every run, in plain words, once the Word file has passed verification;
  browser screenshot of the HTML only on final runs
- Verification looks only at changed pages (`scripts/find_pages.py` locates them) on append runs
- Screenshot review is contact-sheet first; full-size views only for boards chosen as figures

## 1.2.0 - 2026-11-01

- Traceability: `sessions[].meeting_date` / `span`; per-section "Source: Session NN (date, span)" line;
  Appendix B Requirement Provenance (session, meeting date, timestamp, origin, revisions)
- Action items: `action_items[]` (AI-0NN, task, owner, due, status), `add_action_item` / `close_action_item`,
  Appendix C in both renderers, verifier checks ids and owners

## 1.1.1 - 2026-11-01

- `frd_images.py --box L T R B` / `--hamming N`: deduplicate on the shared-screen region, not the
  whole frame; required for playback captures (whole-frame hashing merged 8 distinct screens)
- SKILL.md step 1 and reference/screenshots.md updated with the collapse sanity check

## 1.1.0 - 2026-11-01

- `languages` input (e.g. `hindi+english`): bilingual reading rules, `sessions[].languages`,
  `requirement.source_text` for the original wording, translation-to-confirm open issues

## 1.0.0 - 2026-11-01

First release.

- JSON master model (`schema/frd-model.schema.json`, schema_version 1.0)
- Run modes: first, append, consolidate, final
- Per-requirement revision trail with `[rev N]` markers, revert detection, rejected alternatives
- Layman Descriptions (`X.2`) with worked examples and automatic jargon check
- Screenshot extraction/deduplication/cropping; verbal-only sessions handled
- Renderers: Word (house format) and single-file HTML with text-equality verification
- Fictional sample project (`samples/acme`)

## Known issue (logged during a document-based run, to fix in a later version)
- `renumber.py --relabel` treats a source citation such as "Features §5.8" in section text as an internal section reference and rewrites it (for example to "§ 5.7.8"). Workaround: write source citations without the section sign form the tool matches, or restore them after relabelling (check text for "§ 5.").
- Wireframe pages load their screens with Babel from separate .jsx files, which browsers refuse to read from a double-clicked file (blank page). View them through any local web server (`python -m http.server`) or the published site. A viewer batch file next to the FRD output is a simple fix to add to render_wireframes.py.
