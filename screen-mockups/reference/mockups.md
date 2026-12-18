# Wireframes and clickable mockups (screen-mockups v1.0)

The last stage of the analysis: landscape and features -> System Overview -> Information Architecture -> workflows ->
**wireframes**. Every screen of every role's IA gets one wireframe page, so a reader can walk a role's screens in menu
order and see at once which exist, which are still to draw and which are missing.

Read this before drawing a wireframe. Never start a batch without the user's go-ahead on the plan for that batch.

The project file is an FRD master (from frd-from-transcript or any tool writing the same keys) or a standalone file
made with `new_project.py`; `project.py` is the only code that reads or writes it.

## 1. Inputs to ask for (once per project)

| Input | Why |
|---|---|
| The client's design system or style guide (folder with tokens / components, or a PDF guide) | the wireframes look like the client's product; without one the skill's neutral look is used |
| Kind of application (responsive web, desktop only, handheld, mobile app) | decides the device switch and the shell |
| Where the pages go (the website folder of the FRD) | `structure.wireframe_pages.base_url` |
| Batch plan | which role / screens are drawn first; review the look on 3-4 screens before the rest |
| Clickable or static | which screens get working controls and click-through (pilot first), see section 4a |
| Review comments | whether reviewers comment on the screens (needs the review service, `reference/review.md`) |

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
from project import Project
m = Project.load('<project>.json')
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
    'style_guide': 'design-system/<Client>-Style-Guide.pdf',      # published with the pages, linked in the menu
    'project_key': '<short-name>',                                # names the project in the review store
    'review': {'api': '/api/review'}}                             # review comments on (reference/review.md)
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

Clickable parts (Interact.jsx):

| Part | Use |
|---|---|
| `Select options={[...]} onChange` | a working dropdown (`multi` gives a checklist); without `options` it keeps the static look and says "not wired up" when clicked |
| `Input`, `TextArea`, `Toggle` | working fields; `required`, `error`, `hint` |
| `FilterBar search query onSearch filters=[{label, value, options, onChange}]` | live search and filters |
| `DataTable onRow pageSize={8} flash={key}`, column `sortable` (sort value in `row.sort`) | row click, pages, sorting, the highlighted row after a save |
| `useRoute()` / `parseRoute(route)` | views inside one screen by address: `''` list, `new`, `view/<code>`, `edit/<code>`, or filters `status=Active` |
| `WFGo('WF-12', {hash: 'new'})` | open another screen in the same tab (view, device and role carried over) |
| `useStore('dealers', seed)` | sample data kept for the browser tab and shared by every screen and component ("Reset sample data" clears it); `wfStoreGet` / `wfStoreSet` outside a component |
| `Check`, `Tabs` without handlers | tick and switch on their own - enough for settings that need no logic |
| `flash(key)` / `takeFlash()` | mark the saved row before going back to the list; the list reads it once |
| `wfToast(tone, text)`, `await wfConfirm({title, body, ok, danger, input})` | messages and dialogs, placed in the part of the screen the reader sees |
| `Drawer`, `RowMenu`, `Steps` | side panel, row action menu, onboarding steps |
| `wfNotBuilt(label)` | what any button without `onClick` and any `href="#"` link shows - "not wired up in this clickable mockup" |
| `Stats items=[{..., onClick, hint}]` | KPI tiles that open another screen |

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

## 4a. Clickable mockups

Same page, same annotations - the screen simply works. Follow the high-fidelity reference behaviour:

- **List -> form -> view in one screen**, switched by the address (`#new`, `#view/<code>`, `#edit/<code>`); the browser
  Back button works. Save validates (required fields, duplicates), shows a message, returns to the list and highlights
  the saved row.
- **Click-through**: the IA menu, tiles, buttons and links open the next screen in the same tab (`WFGo`); a tile can open
  a list already filtered (`WFGo('WF-45', {hash: 'status=Active'})`).
- **Working controls**: dropdowns with their options, dependent dropdowns (location follows the dealer), live search,
  sort and pages, toggles, row menus, confirm dialogs for anything that cannot be undone, side panels for sub-forms.
- **Sample data in `useStore`**, seeded from the shared project file (e.g. `<Shared>.jsx`), so a record added on one
  screen shows on the others. Everything else a screen shows stays illustrative.
- Controls not wired up say so - never a dead click.
- Project helpers make a whole role clickable quickly: a project `Select` that takes its options from the sample
  data, editable condition tables, a save that asks for the effective date and adds a version, a generic radio list.
  Keep them in the project kit (`<Shared>.jsx`), not in the skill.
- List what each working control does in `spec.flows` = `[{action, to: 'WF-nn', hash, view, note}]`; the annotated view
  prints it as **Click-through**, `check_mockups.py` checks every `to`.
- Pilot first (3-5 screens: login, landing page, one master list/form/view, one rule screen), review, then the rest.

## 4b. Missing screens found while linking

Linking screens shows where a button or a workflow step leads to something no IA screen covers. Do not leave a dead
click and do not draw it on the spot: record it, give it a placeholder, and draw it after the customer confirms.

```python
m.add_item('wireframes', {'id': 'WF-53', 'title': 'Reset password and first sign-in verification', 'kind': 'gap', 'module': 'M007',
    'access': {'A1': 'Full'}, 'after': ['V04', 'User & Access Management'],          # the IA set and menu group it belongs to
    'spec': {'group': 'User & Access Management', 'url': 'reset-password', 'headline': '...',
             'tracker': {'opened_from': 'WF-01 Login › Forgot password', 'description': 'what the user does, the fields and actions, what happens on save',
                         'source': 'FR-027.1; not discussed (CQ-10)', 'kind': 'Screen | Side panel or screen | Screen, or drop the button',
                         'status': 'Identified', 'found': 'Linking the Admin screens, <date>'}}}, status='analyst')
m.add_query({'wf': 'WF-53', 'area': '...', 'question': 'Is this screen wanted, and ...?', 'assumption': '...'})
```

- Ids continue after the last wireframe. Write the description so the wireframe can be drawn later without the sessions.
- Point the button at it (`WFGo('WF-53')`) and list it in that screen's `spec.flows` ("Missing screen - coming soon").
- Status: Identified (placeholder) -> Developed - proposed, to be confirmed -> Confirmed / Dropped. When it is drawn, keep
  the tracker entry (it is the record of why the screen exists) and add the screen file as for any other wireframe.

### Drawing missing screens as proposals (only when the user agrees)

The user may ask for the missing screens to be drawn before the customer confirms them, so the customer reviews a
picture instead of a description. Then:

- Draw it from the tracker description and its query's assumption; every field still traces to a requirement or is marked.
- Leave `kind: 'gap'` and the tracker status `Identified`: once its screen exists it shows as **Developed - proposed,
  to be confirmed** in the tracker (Status column) and the matrix, and the page carries a "Proposed screen - to be
  confirmed (CQ-nn)" strip. Its customer query stays open (`check_mockups.py` requires one). Set `tracker.developed`
  to say what it became: `Screen`, `Side panel on WF-46`, `Step of WF-48`, `Same screen as WF-35`.
- Prefer the lighter form the tracker's Kind allows: a side panel or a step of an existing screen, or the same screen
  opened from another menu. The missing screen keeps its own page by **reusing** the parent:
  `spec['reuse'] = {'screen': 'WF-46', 'route': 'my-requests'}` - the page loads WF-46's screen opened on that route, so the
  parent must open the panel / step on that route (`useRoute`). Put `<Proposed id="WF-65"/>` at the top of the panel or step
  (a whole page gets the strip by itself). Without a route (`{'screen': 'WF-35'}`) the page simply shows that screen.
- Re-stitch: the buttons already open the page; open the panel / step in place from the parent screen, add the new
  screen's own click-through (`spec.flows`) and links back, then run every flow of the role again.
- Do not change the IA or the FRD for them until the customer confirms.

## 5. Render and check

```bash
python3 $FRD/wireframe_links.py <master.json> --frd <FRD>.html      # only with an FRD: links back into it (mockup-bridge.json)
python3 $S/render_mockups.py <project.json> <site>/wireframes          # pages, matrix, registers, wf-data.js, runtime
python3 $S/check_mockups.py <project.json> <site>/wireframes           # unknown IA screens, actors, FR / OI, flows; missing pages
python3 $FRD/render_site.py <master.json> <site> --frd <FRD>.html     # only with an FRD website: the menu
```

Each page: Wireframe / Annotated wireframe, Desktop 1440 / Tablet 1024 / Mobile 390, a role switch when several roles
use the screen, Open ↗ (full size, new tab). Annotated view: headline, chips, callouts on the screen, the numbered
descriptions, Inputs needed from the customer, Mapping (features -> FRD sections and FRs; workflows -> the swimlane steps
on this screen; roles -> access and IA path), What is deliberately missing. A screen still to draw shows a placeholder
with the IA functions and the same mapping. `index.html` is the role x screen matrix with the gaps;
`customer-inputs.html` the register (by role too); `review-comments.html` every review comment.

With an FRD, links run both ways (the FRD skill's part): IA boxes get a "Wireframe" line, workflow pages a "Screens (wireframes)" line, feature sections a
"wireframes WF-.." entry in their Shown in line, and the FRD html links every WF number.

Look at every drawn screen in all three widths and in the annotated view (screenshots), fix overlaps. For a clickable
screen, run its flows in a headless browser (Playwright: the screen is the iframe whose URL has `frame=1`): every
button, filter, save and navigation, then check that no page logs an error. Then `check_mockups.py`.
