# Phase B - high-fidelity build of one IA

## 1. Are all queries answered?

```bash
python scripts/review_doc.py answers <Team-Feedback>/<IA review>-<initials>.docx answers.json
```

- `answered`: build it. `no-answer`: stop - ask the user (or draw on the stated assumption only if the user says so, and
  mark it open on the review page and in the tracker).
- `check`: read the full text. Typical cases and what to do:

| Answer says | Do |
|---|---|
| "Accepted with a small clarification ..." | apply the clarification, not the original suggestion; say so in the reply |
| "Only if <someone> authorises it" | draw both cases (allowed / not allowed) as states; TODO for the authorisation |
| "Accepted - with one refinement" (refinement not described) | build the accepted part; TODO to ask what the refinement is |
| "<Customer> to confirm" | draw the assumption, mark it open, TODO with owner = customer |
| An answer that contradicts another review's answer | stop; ask the user which wins (AskUserQuestion with the two texts); record both and the choice |

- An answer referenced to another review ("Answer in S-D3") is read there.

## 2. Knock-on list (before building)

For every decision ask: which screens of OTHER IAs show this rule, text or menu? Examples: a delegation rule appears on
every Out-of-office page; "every user gets a Discussions item" changes every shell; a landing decision changes the login
set; a new dashboard card on one role links to a capability IA. The knock-on list is part of this build and of the reply.

## 3. Project set-up (once)

```bash
python scripts/new_project.py <project>/hf-build --hf-root ../HighFidelityMockups --product "<Product>" --sub "<subtitle>"
```

- `assets/hf-tokens.css`: copy the design system's values into the variables (colours, fonts, radii). Fonts: put the
  stylesheet link in `hf-project.json` `fonts_css`, or self-host. Do not add new variables in page code.
- `hf-project.json`: product, context (company / year lists), `today` (the demo date), links (sign out), `shell.users`
  (demo accounts: code -> name, designation, roles, optional scope), `defaultUser`, `workspaces` (role -> landing page
  and note). The same demo accounts as the login set - add new ones there too.

## 4. Per IA: plan, config, page stubs

```bash
python scripts/plan_from_handover.py <wireframes>/hf-handover.json --write <project>/hf-build --folders "V03=03-Initiator,V04=04-First-Processor"
```

Writes `<IA folder>/hf-ia.json` and `p<nn>.py` stubs (never overwrites). Edit `hf-ia.json`:

| Key | Meaning |
|---|---|
| `code`, `label`, `role` | screen-id code (from the IA's `hf_code`), the IA name, the workspace this set is |
| `pages` | page modules in menu order |
| `screens` | `<CODE>-<nn>`: title, source (SOW / screen no.), workflow ids - shown on the review page |
| `variant_of`, `sid_code` | a variant set reuses the base folder's modules; its screen ids use `sid_code` |
| `ia_kind`, `reached_from` | capability IA; list the folders whose shells must link to it |
| `shell.nav` | menu: id, label, icon, href, badge, `need` (only shown with that role) |
| `shell.notifications` | the bell: id, role, ic, tone, t, title, body, href (to a state), unread, only |
| `shell.users` / `workspaces` / `current` / `currentFrom` | override the project values for this IA (e.g. default user) |
| `index` | review page: intro, how_to_review, links, decisions [id, point, decision, status], notes, mapping_note |
| `ia_png`, `wireframes` | the IA diagram file and the wireframe folder (copied into the IA folder) |

Copy the IA's wireframes and IA picture into the IA folder (`wireframes/`, `IA-<nn>-<name>.png`); the review strip and
the mapping page link to them.

## 5. Write the screens

```python
from hfkit import *
main = crumbs(('Dashboard', 'HF-APR-20-dashboard.html'), 'GEN/26-27/00012') + views(
    act=head('Office chairs, HO') + split(card('Your decision', form_html), card('Path', timeline(rows))),
    returned=alert('warning', 'Returned to you', 'Attach the second quotation.', 'undo') + split(...))
modals = modal('retM', 'Return the proposal', fld('rr', 'Reason', ''), '<button ... data-close="retM">Cancel</button><button ... id="retGo">Return</button>')
js = r"""$('retGo').onclick=function(){if(!A.validate($('fR')))return;A.close('retM');A.toast('success','Returned','The initiator is told.')};
window.onState=function(s,v){ /* change titles, filters, breadcrumbs per state */ };"""
page('HF-APR-21-proposal-action.html', 'Proposal action', 'inbox', sid('21'), 's21-proposal-action.html',
     states(('act', 'Act on the proposal'), ('ret', 'Return', 'act', 'retM'), ('returned', 'Returned to you')), main, modals, js,
     desc='One sentence: what the screen is for and which decisions it shows.')
```

- **States**: same ids and order as the wireframe; a dialog state names its base view and the modal id; the first is
  the default. `window.onState(id, view)` adjusts details (breadcrumb, filter, selected tab).
- **Helpers**: `crumbs, head, kpi, tiles, card, table, alert, fld, split, timeline, modal, drawer, views, states, badge, ic`.
  In JS: `A.toast, A.open, A.close, A.validate(form), A.state(id), A.user, $()`; `data-open` / `data-close` attributes.
- **Content**: words from the wireframe and the answers; the decision id in help text where a rule applies; one set of
  sample people, numbers and dates for the whole project (a proposal number means the same thing on every screen).
- **Inline emphasis** inside an alert: `<strong>`, not `<b>` (alert `<b>` is the block title).
- **Validation**: required fields carry `data-rule="req"`; actions validate first, then toast; a destructive action
  asks first (modal).
- **Variant IA**: the base modules run again with `IA['sid_code']`; use `is_variant()` for the few differences.
- **Capability IA**: its shell repeats the menu of the role it is usually reached from, with its own item active.

Build: `python <project>/hf-build/build.py <project>/hf-build <IA folder>` -> pages, assets, `hf-config.js`,
`index.html` (review page: screens, inventory with states, decisions, notes) and `wireframe-mapping.html`.

## 6. Done means

Every state screenshotted and looked at (desktop and phone), no page errors, no horizontal overflow, 0 broken links
across all folders, knock-on changes made, tracker and project notes updated.
