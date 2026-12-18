# Functional landscape, System Overview and Information Architecture (v1.7, landscape v1.12)

Two FRD sections, printed after the last module and before Overall Workflows (module layout), or after the last
requirement section (legacy layout), before Open Issues:

    N.   System Overview              N.1 Concept Infographics  N.2 Ecosystem View  N.3 State Machines
    N+1. Information Architecture     one row per role that signs in (one IA may cover several roles: `roles`)
    N+2. Overall Workflows

The order follows the analysis: functional landscape, actors and modules (features) first; then the System
Overview and the Information Architecture; then the workflows, written with the screens of the IA in hand (every
human step names its screen); then the wireframes, one per IA screen marked "Screen - not shown". Each stage
draws on everything captured before it, so the workflows and the screens come out complete.

Each row gives the diagram's reference, title, what it shows, its status and the link to its companion
HTML page. The FRD never embeds the pictures - it links to them. Until the pages are hosted
(`structure.visual_pages.base_url` empty) the Page column reads "To be published (<page file>)" and the
section note says the link is added when the pages are released.

Fixed template: all four parts are always printed. A part with no diagram carries one statement -
`m.set_empty('document', 'so_concept' | 'so_ecosystem' | 'so_statechart', 'na', reason=...)`;
for a role that signs in but gets no IA, `m.set_empty('<actor id>', 'ia', 'na' | 'tbc', ...)`; when no actor
signs in at all, `m.set_empty('document', 'ia', 'na', reason=...)`. Propose every Not applicable in the plan.
`finalise()` refuses while a part is still "None identified".

## When to build them

Like workflows, these summarise the whole document, so build them at a `consolidate` or `final` run, not on
every append. Afterwards each append plan says which diagrams a session changes (a new state, a new
interaction, a new screen) and the run re-renders them.

| Kind | Draw it when | Usually not applicable when |
|---|---|---|
| `landscape` | always, once the modules are settled (one per FRD) | a legacy-layout FRD with no modules |
| `concept` | the solution computes or derives something from several inputs (formulas, quantities, scores, rules feeding a result) | a pure record-keeping or content system with no derived values |
| `ecosystem` | more than two kinds of party take part (customers, staff, partners, suppliers, other systems) | one internal team and one system |
| `statechart` | a business object has a life cycle with states, approvals or exceptions (order, claim, proposal, ticket) | nothing in the solution changes state beyond created / edited |
| `ia` | one per actor that signs in (`actor['login']`, or any actor whose type is not system / external / channel) | a role that only receives messages and never signs in (set `login: False`) |

## Storing a diagram

```python
m.add_item('visuals', {'id': 'V01', 'kind': 'concept', 'title': '...', 'purpose': 'one sentence: what it shows',
                       'fr_ids': ['FR-004.1', ...], 'spec': {...}}, status='analyst')
m.add_item('visuals', {'id': 'V05', 'kind': 'ia', 'role': 'A1', 'title': 'Information architecture - <role>', ...})
m.add_item('visuals', {'id': 'V06', 'kind': 'ia', 'role': 'A3', 'roles': ['A3', 'A4'], ...})     # one IA, two roles
m.structure()['visual_pages'] = {'base_url': 'https://<host>/visuals', 'frd_url': 'https://<host>/<frd>.html'}
# or base_url 'visuals' (relative) when the pages sit next to the FRD html - the HTML then links them directly
```

Ids `V01..`; the page file name is derived from id and title (`page`). Status uses the usual scale (stated /
analyst / indicative / depends / differs); a diagram the analyst assembled is `analyst` until a session
confirms it (`confirm_item('visuals', 'V01', ...)`). Change it with `update_item` (logged in Appendix A).
Every FR, OI and "Section N" cited inside a spec is checked by `verify.py`; `renumber.py --relabel` rewrites
"Section N" inside specs like any other text.

Render: `python3 $S/render_visuals.py <master.json> <project>/visuals --png` -> `index.html`, one page per
diagram (zoom, download SVG, link back to the FRD), `.svg` and `.png`. Look at every PNG after a change -
the layout is a fixed grid, and the few overrides below exist for when an arrow lands badly.

## Clickable references (v1.10)

When `structure.visual_pages.frd_url` is set, every reference written in a diagram becomes a link on its page:
"Section 11.3" opens that section of the FRD html, "FR-027.1" (and the short form "027.7" after it) opens the
requirement, an FR family opens its section, "OI-0NN" opens Open Issues, and "W6" / "IBW2" opens the workflow on its
swimlane page. Each IA screen also lists the workflows whose swimlane steps name it ("Workflows" in the green box).
Write references in these forms in the specs so they link. The diagram is inlined in its page so the links work; in
the website (render_site.py) they open on the right and the menu follows.

## Links from the FRD back to the views (v1.11)

The FRD html links every Section, FR, OI, AI, Figure, W / IBW and V number to its target (in-page anchors for
requirements `#FR-027.1`, open issues / action items `#OI-057`, figures `#fig-9.4.1a`; workflow and diagram pages
through their base URLs). Under each feature section's Source line a "Shown in" line names the diagrams, the IA
screens (matched on the section number or FR family in the screen's FRD reference) and the workflows (matched on
their requirements) that show the feature - in both docx and html, and only when something matches, so it appears
by itself once the views are built. `verify.py` fails when a cross-link points nowhere. Very wide diagrams open at a
readable 75% zoom, centred, instead of fit-to-width.

## Spec shapes

Text everywhere is plain words for the client. Numbers in badges are explained in the notes panel the
renderer draws under the diagram, so a badge never needs a long label.

### landscape - the functional landscape as a picture (v1.12)
One item, built at the consolidate / final run once bands and modules are settled. Bands and modules come from
`structure.bands` / `structure.modules` (band name, scope, note; module id, name, band, scope, status), so the spec
only adds presentation:
```json
{"taglines": {"M001": "brand files · columns · parameter mapping"},
 "tags": {"M009": "TO CONFIRM", "M010": "NEXT STAGE"},
 "caption": "one or two sentences: what each band does, with M / OI references",
 "per_row": 5, "width": 1800}
```
A module whose status is indicative / analyst / depends is drawn dashed. Without a tag the card shows its module id,
or its scope when the scope is not "In scope". The Functional Landscape section prints "Note: The landscape as a
diagram - V0N ...: <link>". Status `stated` once the landscape itself has been confirmed.

### Colours and full-page view (v1.12)
All diagrams use pastel fills with dark text (pastel peach for key quantities, pastel blue for formulas and results,
pastel band tones in the landscape). Each diagram page and each swimlane carries an ↗ button at the top right that
opens the whole diagram in a new tab.

### concept - how the entities connect
```json
{"columns": [{"title": "What comes in", "tone": "normal", "items": [
                {"id": "orders", "title": "Open orders", "lines": ["..."], "style": "normal|key|formula|result|dashed|example", "tag": ""}]}],
 "flows": [{"from": "orders", "to": "pending", "label": "", "kind": "info|goods|money|feedback|control", "dashed": false}],
 "loop":  {"from": "output", "to": "orders", "label": "feedback shapes the next run"},
 "notes": [{"n": 1, "on": "pending", "title": "short heading", "text": "the rule, with FR / OI references"}],
 "width": 1700}
```
Columns read left to right (inputs -> building blocks -> core formula -> adjustments -> outputs). Put the
worked example in a `formula` or `example` item. `dashed` = to be confirmed / reference only.

### ecosystem - who takes part and how they interact
```json
{"zones": [{"id": "zc", "slot": "left", "tone": "demand|client|operator|platform|channel|external", "title": "...",
            "layout": "stack|row", "parties": [{"id": "buyer", "title": "...", "lines": ["..."], "dashed": false, "tag": ""}]}],
 "interactions": [{"n": 1, "from": "cust", "to": "buyer", "label": "short", "text": "one or two sentences for the panel",
                   "kind": "info|goods|money", "both": false, "dashed": false, "sides": ["r", "l"], "via": [[x, y]]}],
 "labels_on_arrows": true, "col_widths": [440, 720, 420]}
```
Slots form a 3 x 3 grid (`top-left`, `top`, `top-right`, `left`, `center`, `right`, `bottom-left`, `bottom`,
`bottom-right`); the platform normally sits in `center`. Interactions are numbered in the order an order (or
case, claim...) lives. Routing is automatic (gutters between columns, channels between rows); use `sides`
or `via` (absolute points) only when a PNG shows an arrow landing badly.

### statechart - UML state machine of one business object
```json
{"object": "Order", "context": "one location, one run", "grid": {"col_w": 330, "row_h": 200},
 "pseudo": [{"id": "i0", "type": "initial|choice|final", "col": 0, "row": 0, "dx": 0, "dy": 0}],
 "states": [{"id": "due", "name": "Due", "col": 1, "row": 0, "tone": "normal|good|warn|bad|neutral|wait",
             "acts": ["entry / ...", "do / ..."], "w": 0}],
 "composites": [{"id": "gen", "name": "In generation", "states": ["generated", "validated", "flagged"]}],
 "transitions": [{"from": "due", "to": "c1", "label": "event [guard] / effect", "sides": ["r", "l"],
                  "via": [[col, row]], "self": "left|right|bottom", "kind": "dependency", "label_at": [dx, dy]}],
 "notes": [{"n": 1, "on": "due", "text": "rule with FR references"}],
 "plain": [{"state": "Due", "text": "the state in plain words"}]}
```
UML 2 notation: rounded states with entry / do activities, filled initial, bull's-eye final, diamond choice,
composite states with a name tab, `event [guard] / effect` labels, a self-transition for timed or repeated
events, a dashed «uses» dependency (`kind: dependency`) to the next cycle. Place states on the grid so most
transitions run straight.

### ia - information architecture of one role
```json
{"login": "<Role> Login",
 "dashboard": {"title": "...", "status": "Assumed - confirm: ...", "items": ["tile - FR-029.1", "..."]},
 "groups": [{"name": "menu group", "tag": "M007  ·  Section 11.3", "screens": [
     {"name": "User Management", "status": "Stated | Assumed - confirm | Reference FRD - confirm",
      "functions": ["what the user can do there", "..."],
      "frd": ["Section 11.3 - FR-027.1, 027.7"], "screen": ["S01 <screen name>", "Figure 5.4.1a"]}]}]}
```
Start from `python3 $S/render_visuals.py <master.json> --scaffold-ia A1 --out ia_A1.json` - menu groups from the
modules, screens from the master's screens and FR families, FRD references filled in, everything "Assumed -
confirm". Then keep only what the role can reach, rewrite functions in plain words, and mark as Stated only
what a session said. `screen`: the screen id and figure, "Requirement sheet only (Figure ...)" when only a
document extract exists, and "Screen - not shown (to be designed)" when nothing exists (printed in bold, as
"Wireframe - MISSING" is in the usual IA sheet). Status text starting with Assumed / Reference / Indicative /
Depends prints blue.

## Checks (`verify.py` - VISUALS)

Problems: unknown kind; page used twice; an IA role that is not an actor; an FR / OI cited (in `fr_ids` or
anywhere in the spec) that does not exist; a flow, interaction or transition naming an unknown item; a
statechart without an initial pseudostate; an IA with no menu group. Warnings: a "Section N" in a spec that is
not a printed number; a state never entered; an interaction without explanation text; a screen with no FRD
reference; parts still "None identified"; `base_url` empty (pages "To be published").
