# Wireframes (v1.14)

The last stage of the analysis: landscape and features -> System Overview -> Information Architecture -> workflows ->
**wireframes**. Every screen of every role's IA gets one wireframe page, so a reader can walk a role's screens in menu
order and see at once which exist, which are still to draw and which are missing.

Read this before drawing a wireframe. Never start a batch without the user's go-ahead on the plan for that batch.

## 1. Inputs to ask for (once per project)

| Input | Why |
|---|---|
| The client's design system or style guide (folder with tokens / components, or a PDF guide) | the wireframes look like the client's product; **without one, the default system guide is used** (`Project-Skills/reference/default-system-guide`: visual style guide, brand tokens, Storybook). Ask only whether the client has its own. |
| Kind of application (responsive web, desktop only, handheld, mobile app) | decides the device switch and the shell |
| Where the pages go (the website folder of the FRD) | `structure.wireframe_pages.base_url` |
| Batch plan | which role / screens are drawn first; review the look on 3-4 screens before the rest |

A design system is only ever read: copy the files the pages need into the project (`design-system/`), never change the
source. Web fonts and CDN scripts are made local (`_wf/vendor`, `_wf/fonts`) so the pages work offline.

## 2. The screen list (before drawing anything)

Build it from the IAs (`V..` items of kind `ia`), one wireframe per distinct screen:

- **Merge** a screen that appears under several roles into one wireframe with role views (a dashboard every role
  sees, a master the admin edits and others view). Merge a panel or action that is part of another page
  (a "Generate" button, a context panel) into that page. List every merge in the plan with its reason.
- **Login** (`['*', '#login']`) and one **landing page** per IA (`[V.., '#dashboard']`) are wireframes too.
- A screen that is not part of the product (messages read in e-mail / WhatsApp) is `kind: 'outside'`, with a `note`.
- A screen a workflow needs but no IA has is `kind: 'gap'` (`after: [visual, menu group]` places it in the role list).
  The matrix page lists the candidates: human swimlane steps that name no IA screen.
- **Access** per actor: Full, Approve, Edit or View. `access_stated` lists the actors whose access a session stated;
  every other cell is shown with an asterisk (assumed - confirm).
- Number `WF-01..` in module order (login and landing pages first); `status` follows the IA screen
  (Stated -> stated, Assumed -> analyst, Reference FRD -> indicative).

```python
m.add_item('wireframes', {'id': 'WF-27', 'title': 'Scheduled Orders List', 'module': 'M005',
    'ia': [['V05', 'Scheduled Orders List'], ['V05', 'Generate Orders']],        # IA screens covered
    'access': {'A2': 'Full', 'A3': 'View'}, 'access_stated': ['A2'], 'existing': ['S05'], 'batch': 1}, status='stated')
```

Show the full list (id, title, roles x access, merges, gaps) in the plan and wait for approval.

## 3. Configuration

```python
m.structure()['wireframe_pages'] = {
    'base_url': 'https://<host>/wireframes',          # or 'wireframes' (relative)
    'src': 'wireframes-src',                          # project kit, next to the master
    'design_system': {'src': 'design-system', 'css': 'styles.css', 'bundle': '_ds_bundle.js', 'ns': '<global name>',
                      'copy': ['styles.css', 'tokens', '_ds_bundle.js', 'assets']},     # optional
    'product': {'name': '<product>', 'sub': '<module>', 'host': '<app host>', 'logo': 'ds/assets/<logo>.png'},
    'chips': ['Responsive web app'], 'footer': '...', 'group_icons': {'<IA menu group>': '<lucide icon>'},
    'style_guide': 'design-system/<Client>-Style-Guide.pdf'}       # published with the pages, linked in the menu
```

Project kit (`src`):

```
wireframes-src/
  theme.css          maps the generic --wf-* variables to the design system tokens (colours, fonts, radii, signal colours)
  <Shared>.jsx       sample data and small project parts (state tag, button) - loaded on every page
  screens/WF-27.jsx  one file per drawn screen: (function(){ function Screen({wf, role}){...} WFScreen('WF-27', Screen); })();
```

Wrap every file in a function (Babel runs each file as a classic script). Use the design system's components when the
bundle is configured (`window[ns].Button`, `Tag` ...) and the skill's generic parts for layout:

| Part | Use |
|---|---|
| `AppShell` | the application frame: the role's IA menu (desktop sidebar, tablet icon rail, phone top bar + drawer), title, actions |
| `DataTable` | table on desktop / tablet, cards on a phone; `hide: 'tablet'` / `'mobile'` per column; `select` + `selectable` |
| `FilterBar`, `Select`, `Tabs`, `Panel`, `Stats`, `KV`, `Note`, `Pill`, `Btn`, `Check`, `Ic` | the usual pieces, all on `--wf-*` variables |
| `Mark n={3} open` | numbered callout - shown in the annotated view only; `open` = amber (an open question) |
| `Ask id="CQ-04"` | dotted amber outline + tag around the part the customer must answer - annotated view only |
| `useWF()` | `{size: 'desktop' | 'tablet' | 'mobile', role, annotated}` for responsive and role-dependent layout |

## 4. Content rules for a screen

- **Never invent a field.** Every field, column, action and option traces to a requirement (FR id), an FRD screen field
  reference, a figure, or the IA's functions. Where the FRD is silent, draw a reasonable choice and mark it: an item
  `proposal` ("Our proposal - not stated") or a customer query.
- **Customer queries.** Anything the customer must decide gets `m.add_query({'wf', 'area', 'question', 'assumption', 'oi'})`
  (CQ-01 ..) and an `<Ask id>` around that part of the screen. The screen is always drawn on the stated assumption, so
  nothing waits. Cite the OI when one exists. Answers are recorded with `m.answer_query(id, answer, session)` and
  taken into the next FRD run.
- **Spec** (`wf['spec']`): `group`, `url`, `headline` (what the screen is for, in plain words), `intro` (2-3 sentences),
  `items` (the numbered callouts, in the order of the `Mark` numbers: `n, label, ref, control, description`, optional
  `tone: 'open'`, `query {text, ref}`, `proposal`) and `missing {states, detail, most}` - states not drawn, detail not
  specified and the one most important omission.
- Sample data is illustrative, uses names seen in the sessions where possible, and the page says so.
- Layout follows the design system (spacing ladder, 44 px touch targets, sharp corners for data, pills only for
  states, lines instead of shadows). Check every screen at Desktop, Tablet and Mobile.

## 4a. States, IA <-> role map and ids (v2.4) - for the high-fidelity hand-over

**States.** List every state a screen has, drawn or not, in menu-flow order. A state is anything a reviewer must be able
to open on its own: a tab, a filter preset, a dialog, an error, an empty list, a read-only or locked variant, a role view.

```python
m.set_states('WF-21', [
    {'id': 'act', 'label': 'Act on the proposal'},
    {'id': 'return', 'label': 'Return with comment', 'view': 'act', 'modal': True},   # dialog over the 'act' state
    {'id': 'locked', 'label': 'Locked - discussion open'},
    {'id': 'approved', 'label': 'Approved - read only', 'drawn': False, 'note': 'drawn in the next batch'}])
```

In the screen: `const {state} = useWF();` and draw what differs. Number the callouts per screen as before; a callout that
belongs to one state says so in its description.

**IA <-> role map.** Decide it when the IAs are drawn and show it in the plan:

| Situation | Set on the IA visual | Effect |
|---|---|---|
| One role signs in to this IA | `role` (default `ia_kind: 'signin'`) | own menu and landing page |
| Several roles share the IA (same menus, rights differ) | `roles: ['A3', 'A4']` | one wireframe set; role views / states show the differences |
| A variant of another IA (same screens, other rules) | `variant_of: 'V04'` | the high-fidelity step builds it as a variant set |
| Work any user may get, no login of its own | `ia_kind: 'capability'`, `reached_from: ['V03', 'V04']` | its menu group is added to those IAs' menus |

**Ids.** `hf_code` on each IA (2-4 capital letters); high-fidelity id = `HF-<hf_code>-<screen number>`. Never renumber
a WF id once a high-fidelity screen points at it; a removed screen keeps its number as `kind: 'outside'` with a note.

**Queries and the per-IA review.** A customer query taken into a per-IA review gets `review: {'ia': 'V04', 'id': 'P-D3'}`;
its answer is recorded once (`answer_query`) and the review refers to the CQ id.

`render_wireframes.py` writes `hf-handover.json` next to the pages; `verify.py` checks state ids, the IA references and
the review links, and warns about drawn screens without states.

## 5. Render and check

```bash
python3 $S/render_wireframes.py <master.json> <site>/wireframes     # pages, matrix, register, wf-data.js, runtime
python3 $S/render_site.py <master.json> <site> --frd <FRD>.html      # Wireframes + Inputs needed from customer in the menu
```

Each page: Wireframe / Annotated wireframe, Desktop 1440 / Tablet 1024 / Mobile 390, a role switch when several roles
use the screen, Open ↗ (full size, new tab). Annotated view: headline, chips, callouts on the screen, the numbered
descriptions, Inputs needed from the customer, Mapping (features -> FRD sections and FRs; workflows -> the swimlane steps
on this screen; roles -> access and IA path), What is deliberately missing. A screen still to draw shows a placeholder
with the IA functions and the same mapping. `index.html` is the role x screen matrix with the gaps;
`customer-inputs.html` the register (by role too).

Links run both ways: IA boxes get a "Wireframe" line, workflow pages a "Screens (wireframes)" line, feature sections a
"wireframes WF-.." entry in their Shown in line, and the FRD html links every WF number.

Look at every drawn screen in all three widths and in the annotated view (screenshots), fix overlaps, then
`verify.py` (WIREFRAMES: unknown IA screens, actors, FR / OI references, queries pointing nowhere; warnings for IA
screens with no wireframe).
