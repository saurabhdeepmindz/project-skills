# Quality checklist - run before writing the file

## Structure
- [ ] Exactly 20 numbered sections (19 plus §20 Dashboards and Analytics, v2.3), in order, with the fixed titles; Gaps & Assumptions (four lists) and any appendices follow §20. Section 20 is `Not applicable - <reason>` when the product has no dashboard.
- [ ] §20 maps every dashboard panel to its requirement id, screen or wireframe id, call and data source, and says whether each figure is live or measured; every graph has a table view.
- [ ] §3-§7, §13 and §17-§19 use the layouts in `band-views.md` (six bands / nine layers / 5.1-5.6 / 6.1-6.3 / 7.1-7.11 / 13.1-13.6 / 17.1-17.5 / 18.x / 19.x).
- [ ] Sections without content are present and start with one of the three status labels plus a reason (`Not applicable - `, `Deferred - `, `Not required - `).
- [ ] No "TBD", no empty headings, no placeholder text such as `{{...}}` left from the template.

## Consistency (the most common defects)
- [ ] Every component/service named in §5 also appears in §3 (functional modules), §6 (tiers) and §17 (folders).
- [ ] The services list (5.3) = the boxes in the component and deployment diagrams = the rows of 7.1 and 7.11.
- [ ] The HLD says: a refresh value is used once, atomically, and one function ends every session (section 11); effects such as cache clears, session revokes and mail follow the commit (18.8); every application checks its required settings at start and reads security durations and cookie flags from central configuration (security section).
- [ ] Every module has exactly one primary owner in the 5.4 matrix; every job in 5.3 is used in §13 or §18.
- [ ] Every integration point in 13.2 appears in the system view, the connectivity table (7.8) and the external systems table (5.3).
- [ ] States and actions in §18 match the requirement document's life cycles; entity groups in §19 cover every module.
- [ ] §4 and §5 use the same nine layer names in the same order.
- [ ] Technology names and versions are spelled identically in §4, §5, §7, §9, §17.
- [ ] §7 services map 1:1 to §4/§9 choices (PostgreSQL -> managed PostgreSQL; queue -> managed queue; etc.).
- [ ] §8 chosen style = §2 recommendation = §6.1 choices = how §17 is organised (monolith modules vs service apps).
- [ ] Patterns in §6.2 and §5 banners are a subset of §10.
- [ ] §12 / §14 / §17.4 agree with §3 band 6 and §4 layer 6 on whether AI exists and whether the system is multi-tenant.
- [ ] §16 lists **every** PRD module/capability and points to real sections; uncovered items are in Gaps.
- [ ] §15 targets are measurable (numbers, not "fast", "secure").

## Contract mode (when a contract / SOW is the baseline)
- [ ] No target, standard or promise in the HLD exceeds the contract unless it is a row in *Differences from the contract*.
- [ ] Every contract exclusion that touches the design appears as `Not required - ...` in the relevant section.
- [ ] §1 has the Contract coverage table; §9.2 lists stack differences; client responsibilities are named.
- [ ] Existing team work is described as it is (real folder and tool names); additions are marked.
- [ ] Customer labels: no `[AI]` / `[DEFAULT]` text visible; `[S]` used; colour note on the cover; `avoid_words` respected.

## Honesty
- [ ] Every inferred item is tagged `[AI]`; every skill default is tagged `[DEFAULT]` and listed in §1.
- [ ] Nothing in the document asserts a requirement the PRD does not contain, except tagged inferences.
- [ ] Small project -> small §7. No enterprise services the project will never use.
- [ ] §7.3 lists the deliberate omissions so omission is not mistaken for oversight.
- [ ] Gaps list holds only genuinely design-affecting unknowns (not trivia), each with an impact.

## Diagrams
- [ ] At least five diagrams (three for lite), each inside its section with a `<!-- diagram: ID | Title -->` line.
- [ ] The rendered PNGs have been looked at: text readable at page width, no box cut off.
- [ ] §3-§7 and §17 each have a band view; the band view lists the same components as the text and the arrow diagram.
- [ ] Tier flows: no arrow hides behind a box; numbered labels are explained in the caption.
- [ ] Badges are explained by a legend; vendor icons are from the supplied pack, unchanged, with a caption saying so.
- [ ] No existing diagram was deleted or renumbered when new ones were added.
- [ ] No parentheses, quotes, `&` or colons inside node labels; labels <= 4 words; ids alphanumeric.
- [ ] Every node exists in the matching section; no orphan boxes; arrows follow request/data flow.

## Safety / hygiene
- [ ] No secrets, tokens, real emails, or customer data. Hostnames/accounts are placeholders.
- [ ] Source PRD file name/version is cited in §1.
- [ ] Output path chosen correctly; existing file not overwritten (new version written instead).

## Rendered files
- [ ] `scripts/verify.py` prints `RESULT: PASS`.
- [ ] Word file opened (or converted to PDF): cover, contents, one table, one figure and one folder tree look right.
- [ ] HTML site opens from `index.html`; menu links, diagram pages and downloads work.
- Counts agree: every stated number of libraries, apps, screens or modules equals the number listed in the tree or table it refers to (verify.py checks the library count against the 17.1 tree).
