---
name: screen-mockups
description: Build role-wise wireframes and clickable screen mockups from an Information Architecture - working dropdowns, list/form/view, click-through between screens, customer queries, and review comments (typed or spoken, pinned, tracked to Done). Use when asked for wireframes, mockups, clickable screens or screen review.
---

# Screen mockups

One web page per screen of every role's Information Architecture (IA). Each page shows the screen in a device frame
(Desktop 1440 / Tablet 1024 / Mobile 390), as a plain wireframe or annotated (numbered callouts, customer queries,
mapping to features, workflows and roles, what is deliberately missing). Screens can be **clickable**: controls work and
buttons open the next screen in the same tab. Reviewers can **comment on the screens** and follow each comment to Done.

Scripts live in `scripts/`, the runtime in `assets/kit/` (offline React / Babel / Lucide, fonts), the review service in
`assets/review-api/`. If they are missing (the skill was saved from its instructions only), ask the user for the skill
folder before doing anything else.

`S=<this skill>/scripts`

## Inputs

- **The project file** - an FRD master (e.g. from the frd-from-transcript skill: actors, modules, IAs as `visuals` of
  kind `ia`, workflows, requirements) or a standalone file from `python3 $S/new_project.py`. Only `project.py` reads and
  writes it; keys it does not know are kept.
- Ask once per project whether the client has its **own design system or style guide**; if not, use the **default system guide** (`../reference/default-system-guide`: visual style guide, brand tokens, Storybook) without asking again; the **kind of application** (responsive web,
  desktop, handheld, phone-first); **where the pages are published**; the **batch plan**; **which screens are clickable**
  (pilot first); whether **review comments** are wanted (needs the review service).

## Procedure - approval before every step

1. **Read `reference/mockups.md`.** Read `reference/review.md` too when review comments are wanted.
2. **Screen list, then STOP.** From the IAs: one wireframe per distinct screen, merges with reasons, login and landing
   pages, gaps (workflow steps that name no screen), access per role (Full / Approve / Edit / View, assumed unless
   stated). Show the list and the batch plan; wait for approval.
3. **Configure** `structure.wireframe_pages` (base URL, kit folder, design system copy, product, style guide,
   `project_key`, `review`). The design system is copied into the project and only read.
4. **Draw a batch.** `wireframes-src/screens/WF-nn.jsx` with the kit's parts and the design system's components.
   Never invent a field: every field, column, action and option traces to a requirement, a screen field reference, a
   figure or the IA's functions; anything else is a marked proposal or a customer query (`m.add_query`, CQ-nn, `<Ask>`)
   drawn on its assumption. Fill `spec` (headline, intro, numbered items matching the `<Mark>`s, missing).
5. **Make it clickable** (screens agreed for it): list -> form -> view by address, validation, save with message and
   highlighted row, dropdowns with their options, dependent dropdowns, search / sort / pages, row menus, confirm
   dialogs, side panels, sample data in `useStore`, click-through with `WFGo`; list each in `spec.flows`.
   A button or step that leads to something no IA screen covers is a **missing screen**: record it in the tracker
   (kind `gap`, its IA set, opened from, a description good enough to draw it later, source, customer query) and point
   the button at its "Coming soon" placeholder (`reference/mockups.md` 4b). Draw it once it is confirmed - or earlier,
   if the user agrees, as a proposal marked "to be confirmed" (a side panel, a step or a reused screen where enough).
6. **Render**: `python3 $S/render_mockups.py <project.json> <site>/wireframes`. With an FRD: run the FRD skill's
   `wireframe_links.py <master> --frd <FRD>.html` first (links back into the FRD), and its `render_site.py` after (menu).
7. **Check**: screenshots of every drawn screen at the three widths and annotated; a headless run of every flow of a
   clickable screen (no page error, every button does something); `python3 $S/check_mockups.py <project.json> <site>/wireframes`.
8. **Review comments** (when wanted): `python3 $S/install_review_api.py <site root>`, then the set-up in
   `reference/review.md` (private Blob store, passcodes, AI key) - the user does the dashboard steps or approves each.
9. **Deliver**: the pages, the matrix (`index.html`), `customer-inputs.html` / `.csv`, `missing-screens.html` / `.csv`,
   `review-comments.html`. Say which screens are clickable, which are missing (coming soon) and what is still static.

## Dashboard screens (v1.4)

A screen that shows figures, graphs or tables is a dashboard screen. Keep dashboards in their own menu group ("Dashboards" or the product's word for it) so the index shows them together, and annotate every panel on the annotated wireframe with: what it shows, the requirement id, whether the figure is **live** (operational records) or **measured** (a test run) and the target it is compared with. Every graph shows a Graph / Table switch and an export button (it is a marked proposal until the customer confirms it). Use illustrative numbers and say so on the screen. Accuracy-type rates (false-accept and similar) are never drawn as live figures. If the IA has no dashboard screen, say so in the index: "Not applicable - <reason>". The FRD's Dashboards section and the HLD's section 20 list the same panels with the same screen ids.

## Hard rules

- Approval before each batch; a pilot of 3-5 screens before making a whole role clickable.
- Never invent a field; proposals and customer queries are marked on the screen and listed.
- A missing screen drawn before the customer confirms it stays a marked proposal with an open customer query.
- Every control either works, opens a missing screen's placeholder, or says it is not wired up - no dead clicks, no
  `href="#"` that jumps.
- Sample data is illustrative and said to be; nothing real about people or money is shown.
- The client's design system is read, never changed; pages work offline (review comments excepted).
- Review comments: the recording is never removed while the comment exists; AI text is a suggestion until accepted;
  the original wording stays available; keys live only in the hosting settings.
- Keep the skill client-agnostic: nothing about a specific customer goes into this folder.
