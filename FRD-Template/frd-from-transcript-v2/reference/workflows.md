# Functional view: modules, features, workflows (v1.5)

The requirement sections are the evidence view (what was said, when). After the `restructure`
step the document is organised by module (meta.layout = 'modules'):

    3. Functional Landscape        bands, modules, scope
    4. Actors
    5. M001 - <module>             5.1 Overview  5.2 Features (summary)  5.3.. one section per feature
                                   (FR family: X.Y.1 Overview, X.Y.2 Layman, X.Y.3 Functional Requirements, X.Y.4.. tables)
                                   then Workflows, Screens, Integrations of the module
    6. M002 - ...
    N.   System Overview            concept infographics, ecosystem view, state machines (v1.7, reference/visuals.md)
    N+1. Information Architecture   one diagram per role that signs in (v1.7)
    N+2. Overall Workflows          N.1 Module / Use-case, N.2 Integration, N.3 Actor-wise, N.4 Business Workflows (+ coverage)
    N+3. Open Issues, Appendices A-C, Appendix D Differences from Source Documents

Draw the swimlanes after the Information Architecture: every human step names the IA screen it happens on
(`refs`), so the workflows and the later wireframes use the same screen names.

Fixed template (v1.6): Workflows, Screens and Integrations are printed for every module even when empty, and
every feature section ends with a Screen Field Reference - each empty part carrying one statement (None identified /
Not applicable - reason / To be confirmed - OI). See SKILL.md "Fixed template".

Ids: module = M001, M002...; feature = the FR family FR-0NN (the requirement section); sub-feature
/ requirement = FR-0NN.n. There are no separate feature ids. A SOW's own feature ids (e.g. "M3.1.1")
are kept as `features` items mapped to the family (`map_feature`) and shown in the "Source ref"
column; SOW features not yet discussed are listed in grey under the module. Requirement ids never
change once shared; only section and figure numbers move (renumber.py --relabel).

## When to build it

- Not on ordinary append runs while sessions are still arriving - features and workflows summarise
  all requirements and would be reshuffled every run.
- At a `consolidate` run with the `restructure` step, once the main sessions are in; or at `first`
  run when a SOW is imported (the structure then starts as Indicative and sessions confirm it).
- After restructure, every append plan also says which feature each new requirement joins and
  which workflows change.

## Sources of structure

1. **A SOW (or PRD) with modules / features / workflows sections** - `scripts/import_sow.py extract`
   with a section map; review file shown in the plan; `apply` after approval. Items start as
   `indicative` with `source_ref` "SOW §11.3".
2. **A reference FRD** (another team's) - its module list is a starting point for modules.
3. **The sessions themselves** - the analyst groups requirements into features (`analyst`, blue)
   and asks the client to confirm.

Prose sections and companion HTML workflow pages are not parsed automatically: read them and write
the items into the review JSON in the same shape (`source_id`, `name`, `text`, `actor`, `scope`,
`uses`, `module`, `section`).

## Status (one scale for modules, features, workflows, actors)

| status | meaning | shown |
|---|---|---|
| stated | confirmed in a session (`confirm_item`) | black, "Stated (S04)" |
| analyst | analyst assembled it; to be confirmed | blue, "Assumed - confirm" |
| indicative | from a source document, not yet discussed | grey italic, "Indicative (SOW §5.2)" |
| depends | waits on client input - needs `oi` | blue, "Depends on client input (OI-031)" |
| differs | a session changed what the source said (`mark_differs`, needs `oi`) | amber, "Differs from SOW - possible CR"; listed in Appendix D |

Never delete an item: change it with `update_item` (logged was/now in Appendix A), confirm with
`confirm_item`, flag with `mark_differs`. Out-of-scope items keep their row with scope "Out of scope".

## Ids

- Actors `A1..` (or the source's ids), modules `M001..`, features = FR families, screens `S01..`,
  integrations `I01..`, workflows `W1..` (kind `module` = use case, `integration` = exchange with another
  system), business workflows `IBW1..` (kind `integrated`). Keep source ids when importing.
- Data codes for the diagrams: `M` master data, `T` transactions, `X` external systems
  (`structure.codes`). Data steps read like "reads M3 · writes T1".

## Writing a workflow

Restructure step (once, in a consolidate run): add bands and modules, set `section['module']` on every
requirement section (order inside a module = section `no`), map imported SOW features to FR families,
add screens (with the figure ids that show them) and integrations, set `meta['layout'] = 'modules'`,
run `renumber.py --relabel --dry-run`, put the printed number map and reference rewrites in the plan,
then run it for real. The verifier fails while printed numbers are stale.

Module workflow (`kind: module`): title (verb + object: "Create a General proposal and submit it"),
module, actors, features, fr_ids, description (2-3 sentences), trigger, preconditions, outcome,
`main_path` (numbered plain-words steps, also used in the FRD table), `alternatives` (what can go
wrong, each pointing to the workflow that handles it), optional `examples` (worked example rows with
illustrative names and numbers), `notes` (assumptions: "Assumed - confirmed in the FRD").

Integrated business workflow (`kind: integrated`): a real business scenario that crosses modules -
`scenario` (one sentence, with an illustrative example: "two forklifts, Rs 12.4 lakh"), trigger,
actors, preconditions, outcome, `uses` (the module workflows, in order), main path citing a W-number
per step, alternatives pointing to other IBWs. Aim for every module workflow being used by at least
one scenario - the coverage matrix shows gaps in amber.

Swimlane (`lanes`, `steps`): lanes top to bottom are the human actors, then the screen (optional),
then the system engine, then "Data and systems". Each step: `id`, `col` (step number, left to
right), `lane`, `kind` (start | human | auto | decision | end | data | optional), `text` (<= 120
characters, say what happens), `refs` (W-number, feature, FR or screen shown under the text),
`next` [{to, label: Yes/No}], `dashed` for steps that depend on client input. Data steps sit in the
data lane under the step that reads or writes. Two steps may share a column only in different lanes
(or are stacked). The grid is fixed so diagrams do not move between runs.

## Drawing the swimlanes - the same method on every project (v1.8)

Draw them after the System Overview and the Information Architecture, at a `consolidate` / `final` run:

1. **Data codes first** - `structure.codes`: `M1..` masters (settings, rules, people, locations), `T1..`
   transactions (uploads, the business object, feedback, logs), `X1..` external systems. Data steps use only these.
2. **Draft** - `python3 $S/swimlanes.py scaffold <master.json> all --out swimlanes.json` (or
   `render_workflows.py <master.json> --scaffold W6,W7`). Per workflow it proposes the lanes (actors that sign in,
   the system, "Data and systems"), one row per main-path step, and for each human step the IA screen and the FR id
   that match best.
3. **Edit the draft** - for each workflow:
   - start row = the trigger; end row = the outcome; 4-7 rows in between (split or merge main-path steps);
   - every human row names its IA screen in `refs` (exact IA screen name), then the FR ids; system rows name FR ids;
   - one decision where the outcome can differ (`no_to` = the row the No branch goes to); a correction loop uses
     `goto` back to the row it repeats; a decision never has only a Yes;
   - `data` on the rows that read or write ("reads M2 · writes T2");
   - texts start with a verb, at most 120 characters, plain words; anything not said in a session stays in the
     workflow's `notes` as Assumed - confirm;
   - business workflows (IBW): one row per module workflow used, `refs` = the W-number.
4. **Apply** - `python3 $S/swimlanes.py apply <master.json> swimlanes.json --session NN` (calls `m.set_swimlane`,
   logged in Appendix A). In a build script: `m.set_swimlane('W6', lanes, rows, session='09')`.
5. **Render and look** - `render_workflows.py`, then look at every swimlane. `verify.py` warns when a human step
   names no IA screen and, in a Final FRD, when a module workflow has no swimlane.

Rows: `(lane, kind, text, refs, data, no_to, goto)` - kind start | human | auto | decision | end | optional.
Lanes: `(id, label, kind)` - kind actor | engine | screen | data.

The wireframes come next: one per IA screen marked "Screen - not shown", using the steps that name it.

## Outputs

- FRD (docx/html): the module layout above. The functional view prints only after the restructure
  step (`meta.layout = 'modules'`, every section has `module`, then `renumber.py --relabel`); before that
  imported items wait in the master.
- `scripts/render_workflows.py <master> <out>/workflows` - index page (integrated workflows at a
  glance, module map, one card per IBW with swimlane, coverage, external systems, workflow index,
  glossary and codes) and one page per module. Set `structure.workflow_pages.base_url` to the hosting
  URL so the FRD links to the pages. Publish the folder next to the FRD html (same Vercel project).
