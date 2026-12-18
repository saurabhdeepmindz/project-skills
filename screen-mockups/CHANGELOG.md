# Changelog

- Unreleased: the page has a State list when the screen declares `spec.states`; screens read `useWF().state` (kit Frame passes `state` from `?state=`); `render_mockups.py` writes `states` into wf-data. (Found when a project's screens were moved from the FRD skill's wireframe kit to this one: the state list had disappeared.)
## 1.4.0 - 2026-12-05

- Dashboard screens: own menu group, panel annotations (what it shows, requirement id, live or measured, target), Graph / Table switch and export, a Not-applicable line when the IA has none.

## 1.3.0 - 2026-11-19

- Missing screens can be drawn as proposals (when the user agrees): once its screen exists a missing screen shows as
  "Developed - proposed, to be confirmed" in the tracker and the matrix, and its page carries a "Proposed screen - to be
  confirmed (CQ-nn)" strip (`<Proposed id/>`, also for use inside a side panel)
- Tracker: Status column moved next to the screen name, new "Developed as" column (`tracker.developed`: screen, side
  panel on WF-nn, step of WF-nn, same screen as WF-nn)
- `spec.reuse = {screen, route}`: a page shows another drawn screen, opened on a route (a side panel or a step of it),
  so a lighter form keeps its own page, link and review comments
- `check_mockups.py`: a reused screen must exist; a missing screen drawn as a proposal needs a customer query

## 1.2.2 - 2026-11-19

- A menu item that is not a screen of the application (kind `outside`, e.g. messages read in e-mail or WhatsApp) opens a
  page that says so, with its note, instead of "Wireframe to be drawn"
- `render_mockups.py`: a wireframe's note may sit in `spec.note` or on the wireframe itself

## 1.2.1 - 2026-11-19

- `WFGo` to the screen already open changes its view (route) without reloading the page

## 1.2.0 - 2026-11-19

- Missing-screens tracker: a screen found missing while linking screens is a wireframe of kind `gap` with
  `after: [IA visual, menu group]` and `spec.tracker` (set, opened from, description, source, kind, status, found);
  `missing-screens.html` lists them with a CSV download (`missing-screens.csv`)
- Its page is a "Coming soon: <name>" placeholder inside the role's application frame, showing the description;
  the annotated view adds the tracker entry. The button that leads there opens it, so there is no dead click
- A missing screen belongs to the roles of its IA set (role switch, matrix, register by role)
- `check_mockups.py`: a missing screen needs a known IA set and menu group and a description; "opened from" must name
  known screens
- Customer-query ids (CQ-nn) link to the customer-inputs register on every page

## 1.1.0 - 2026-11-19

- `useStore`: every component using the same key now sees a change at once (a version saved by one part shows in
  another); `wfStoreGet` / `wfStoreSet` read and write the same store outside a component
- `Check` and `Tabs` work on their own when no `onClick` / `onChange` is given (a drawn tick box ticks, a tab switches)
- `FilterBar` draws its dropdowns with `window.Select`, so a project can extend Select (e.g. options taken from its
  sample data) and every filter follows

## 1.0.0 - 2026-11-18

- New skill, split out of frd-from-transcript 1.14.2 (its wireframe renderer, kit and offline runtime moved here)
- `project.py`: reads and writes the project file - an FRD master or a standalone file (`new_project.py`); writes the
  same wireframe / customer-query shape as the FRD master
- Clickable mockups (`assets/kit/Interact.jsx`): working dropdowns (single, checklist), inputs, toggles, live search,
  sorting, pages, row menus, confirm dialogs, side panels, toasts; list -> form -> view by address; click-through to
  other screens in the same tab (`WFGo`); sample data shared across screens for the browser tab (`useStore`, Reset
  sample data); the saved row highlighted; anything not wired up says so
- IA menu, tablet rail fly-outs and sign-out navigate; KPI tiles can open another screen
- `spec.flows` - the annotated view lists each working control and what it opens ("Click-through")
- Review comments (`assets/kit/Review.jsx`, `assets/review-api/api/review.js`): typed or recorded comments pinned to
  the screen, Convert to English (any spoken language), Make clearer (accepted suggestion, original kept), status
  Open -> Incorporated -> Done / Reopened with history, register page with CSV; private Vercel Blob store, passcodes
  for customer and delivery team; `install_review_api.py`, `review_dev_server.js` for local testing
- `check_mockups.py` (was the FRD verify WIREFRAMES check) also checks flows and rendered pages
- Sample: `samples/acme` - a standalone project with one clickable screen
