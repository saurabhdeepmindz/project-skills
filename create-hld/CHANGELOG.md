# create-hld - change log

## v2.6 (Dec 2026)
- Default stack (`references/defaults.md`): the back end is NestJS 12 or later, not an unversioned NestJS, because the HTTP adapters of NestJS 10 and 11 carry high or critical advisories. Earlier file in `archive/v2.5`.

## v2.5 (Dec 2026)
- Section spec (security): the token and session text states atomic refresh-token use and one session-end function; the secure-coding controls text names the start-up check of required settings and central configuration of security values.
- Section 18.8 (band views): a transaction holds only database and audit writes; cache clears, session revokes and mail follow the commit.
- Quality checklist: one line to check the three statements. Earlier files in `archive/v2.4`.

## v2.4 (Dec 2026)
- `verify.py`: **library count check.** Every "N libraries" or "N Python libraries" in the text must equal the number of libraries in the `libs/` part of the section 17.1 folder tree. A mismatch is an error (found when an HLD said 17 while its own tree listed 21). No tree, no check.
- Quality checklist: the same rule, to check by hand when the tree is drawn another way.

## v2.3 (Dec 2026)
- New section 20 **Dashboards and Analytics** (after section 19, before Gaps & Assumptions): 20.1 dashboards in scope, 20.2 panels mapped to requirements, screens, calls and data, 20.3 where each figure is captured (live or measured), optional 20.4 to 20.6. Sections 1-19 keep their numbers, so earlier documents are not renumbered.
- `verify.py`: section 20 is checked (title, 20.1 to 20.3); a document without it gets a warning, not an error; section references up to 20 are accepted.
- Template, section spec and quality checklist updated; a product with no dashboard writes `Not applicable - <reason>`.

## v2.2 (Nov 2026)
- Discovery mode (`engagement=discovery`, `references/discovery-mode.md`): no contract yet - the FRD with its workflows,
  IA, state diagrams and wireframes is the baseline, and the HLD feeds the fixed-bid estimate. §1 shows *Inputs used*;
  Gaps gain G.4 *Differences from existing team work* and G.5 *Confirmations needed from the client*; appendices
  B *Estimation drivers* and C *Client questionnaire*. Team-work differences are first given to the user as a sheet.
- Standard client questionnaire (`references/client-questionnaire.md`), about 40 questions in 10 groups with fixed IDs.
- Defaults: when the client has not decided hosting, AWS is Option A and on-premise Option B; CI/CD Jenkins with
  GitHub Actions as the alternative.
- `verify.py`: in discovery mode the G.4 and G.5 lists must exist.
- Hard rule: no internal references (POC file names, local paths, other clients) in a customer document.

## v2.1 (Nov 2026)
- Band views: new ` ```bands ` block and `scripts/render_bands.py` - stacked pastel bands of tiles with sub-lines,
  numbered badges, chips, groups and a legend. One HTML page per diagram, and a picture for Word.
- Flows in tier columns: new ` ```tierflow ` block (client / interface / compute / async / data columns).
- Icons: `--icons <folder>` uses a vendor's official architecture icon pack unchanged; only the icons a document
  uses are embedded in its pages. Plain built-in icons (`gen:db`, `gen:user` ...) for everything else. The skill
  ships no vendor icons.
- Band and arrow diagrams sit side by side: existing diagrams are never deleted or renumbered.
- Word: band pictures are placed at page width, cut at a white row when taller than a page, with a link to the
  HTML version under each (`site_url` in the front matter). No browser -> link only.
- HTML: band views are drawn inline (sharp at any zoom); each also has its own page in the site.
- `render_diagrams.py` handles only mermaid blocks; `verify.py` reads all three kinds.

## v2.0 (Nov 2026)
- 19 sections (was 17): new §18 Workflow & Process Engine Design and §19 Data Architecture.
- §5 gains 5.3 Services list, 5.4 Module-to-service matrix, 5.5 API groups and conventions, 5.6 Main request flows.
- §7 gains 7.6 Hosting options (primary + second option), 7.7 Environments, 7.8 Connectivity, 7.9 CI/CD and
  release flow, 7.10 Backup, restore and monitoring, 7.11 Indicative sizing.
- §9 gains 9.1 Supporting libraries and 9.2 Differences from the contract stack.
- §13 follows an integration-architecture layout: principles, catalogue, per-interface design, error handling,
  monitoring and reconciliation, security, responsibilities.
- §15 gains a design approach per target (15.1) and an architectural risks table (15.2).
- §16 renamed "Requirements -> HLD Coverage Checklist" (PRD, FRD or contract features).
- Three fixed status labels: Not applicable / Deferred / Not required. Sections are never deleted.
- Contract mode: contract values win over defaults; "Differences from the contract" register feeds an addendum.
- New inputs: contract, existing (team work), hosting2, cicd, workflow, datamodel, labels.
- Customer labels: `[S]` marker rendered in the suggestion colour; colour note on the cover.
- Diagrams sit inside their sections with `<!-- diagram: ID | Title -->`; a list of figures is generated.
- Gaps & Assumptions split into: open design decisions, assumptions, client queries, differences from the contract.
- New `scripts/`: render_diagrams.py (Mermaid subset -> Graphviz SVG/PNG), render_docx.py (Word, house style),
  render_html.py (HTML page + menu site), verify.py (RESULT: PASS/FAIL), build.sh.
- Optional appendix: data dictionary (tables, columns, data types) when `datamodel=tables`.

## v1.0
- 17 sections, Markdown only, five Mermaid diagrams. Kept as `create-hld-v1`.
