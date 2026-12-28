---
name: create-high-fidelity-mockups
description: Turn annotated wireframes into reviewed, clickable high-fidelity (HF) mockups, one Information Architecture (IA) at a time - Phase A per-IA gap review (workflows vs wireframes, fix what needs no decision, a review document with suggested answers), Phase B HF build once the team has answered (every state openable, linked across IAs, screenshot and link checks, tracker updated). Generic for any <CLIENT> project that has IAs, IA workflows, annotated wireframes and a design system. Version 1.0 (5 Dec 2026).
---

# create-high-fidelity-mockups (v1.1)

Why it exists: high-fidelity screens built straight from wireframes discover the gaps late, while screens are being
drawn, and every role ends up with its own look, ids and loose ends. This skill makes the step repeatable: review each
IA first, ask the team only what needs a decision, then build the screens from one kit so that every IA looks, links and
checks the same way.

**Pipeline position:** `frd-from-transcript-v2` (FRD -> IA -> workflows per IA -> wireframes per IA with states and
`hf-handover.json`) -> **this skill** (Phase A review per IA -> Phase B HF build per IA) -> `create-epics`,
`create-user-stories` (name the HF screen) -> `check-hf-fidelity` (the built app matches the HF pages, state by state).

Scripts and the page kit live in this skill's `kit/` and `scripts/` folders. If they are not present (the skill was
saved from its instructions only), ask the user for the skill folder before doing anything else.

## The unit of work is the IA, not the role

Build an **IA <-> role map** before anything else and show it in the plan (`plan_from_handover.py` prints it):

| Situation | Example | How this skill treats it |
|---|---|---|
| One role signs in to one IA | Initiator | its own folder, menu, landing page |
| One IA, several roles | Report Viewer + Auditor | one set; the differences are states or menu items with `need` (role) |
| Two IAs, one role | First and Second Processor | one review each; the second is a **variant** set (`variant_of`) with its own screen ids |
| Capability IA (no login of its own) | instruction tracker, discussion participant | its own folder; its menu item / dashboard card is added to the IAs it is reached from |
| Login | sign-in flow every user takes | its own set; it holds the demo accounts and the landing page per workspace |

## Inputs (ask once per project; read only, never change them)

1. IA diagrams and IA workflow pages per IA. 2. Annotated wireframes per IA, with **states per screen** and customer
queries (`frd-from-transcript-v2` >= 2.4 writes `wireframes/hf-handover.json`; older wireframes: write the plan by hand).
3. Design system (tokens, fonts, components) - copied and mapped, never edited. Default when the client has none: the project's adopted copy of `reference/default-system-guide` (see `create-system-design`). 4. System design / HLD and the FRD (what
the screens may promise). 5. The contract scope (SOW) - which screens are in scope; new screens go through an addendum.
6. Where things go: the HF root folder, the tracker workbook, the review folder, the project notes.
7. Demo accounts (one per role / IA mix) - the same ones in every set and on the login set.

Ask, then wait: **"Where are we for this IA - no answers yet (Phase A) or team answers received (Phase B)?"**

## Phase A - per-IA gap review (details: `reference/phase-a-gap-review.md`)

1. Read the IA diagram, every workflow of the IA and every wireframe (all states, notes, open points, queries).
2. Check workflow <-> wireframe: every human step has a screen and a state; every IA item is drawn; shared copies exist in
   this IA's folder; header (role switcher, bell) and menu match the IA.
3. Sort each finding: **fix now** (no decision needed - a missing state, a missing link, a copy slip) or **ask** (a rule,
   a scope question, anything another person must own). Fix the "fix now" items in the IA's working copies (back up
   first; never the contract baseline), and log each as a gap `<X>-G<n>` with what was fixed.
4. Write the review document with `scripts/review_doc.py build` (template `templates/review.example.json`):
   workflow check, decisions `<X>-D<n>` each with a **suggested response** (options or "Accepted / edit"), gaps fixed,
   dependencies on other IAs, what changed. Reuse ids: a wireframe customer query (CQ-nn) that is taken in names its
   CQ id; a question already asked in another review is referenced, not repeated.
5. Add a TODO for the team input (`scripts/tracker.py add`), a project note per IA, and give the user the document.

## Phase B - HF build (details: `reference/phase-b-build.md`)

1. **Read the answers**: `scripts/review_doc.py answers <answered.docx>`. Every row flagged `check` (a condition, a
   clarification, "<customer> to confirm", "with one refinement") is read and resolved before building. Two answers that
   conflict (in this or another review) -> ask the user which wins, record it, add a TODO. A decision that is still open
   is drawn on the stated assumption and marked open on the review page - never silently.
2. **Knock-on check**: for each decision, which other IAs' screens, texts or rules does it change (a delegation rule
   changes every Out-of-office page; a new menu item changes the shells that reach this IA)? List them; they are part of
   this build.
3. **Set up once per project**: `scripts/new_project.py`, map `assets/hf-tokens.css` to the design system, fill
   `hf-project.json` (product, context, demo users, workspaces). Then per IA: `scripts/plan_from_handover.py
   <hf-handover.json> --write <build dir> --folders "V03=03-Initiator,..."` (or write `hf-ia.json` by hand).
4. **Build the screens** as page modules (`kit/hfkit.py`): one module per screen, one `data-view` per state, dialogs as
   states with a modal, the wireframe's state ids and labels, the screen numbering of the wireframes
   (`HF-<CODE>-<nn>-<slug>.html`). Every decision shows on screen where it applies, with its id in the help text
   (e.g. "Reminder on the reply-by date and 1 working day after (D-D3)"). Build: `python <build dir>/build.py <build dir> <IA folder>`.
5. **Link** (`reference/linking-and-checks.md`): menu items and dashboard cards in the IAs that reach this one, login
   landing and demo users, notifications that open the right state, the viewer index, deep links into other IAs.
   Prefer patching other IAs' files in place (they may carry the user's edits) after a backup.
6. **Check**: `node scripts/shoot_states.js <IA folder> <shots> --sizes 1440x900,390x844` and LOOK at every picture
   (no page errors, no overflow, dialogs open, the right state shows); `python scripts/check_links.py <HF root>` across
   ALL folders (0 broken); fix and re-run.
7. **Record**: close the review TODO, add a Change_Log entry, RTM rows (HF id + file), follow-up TODOs (addendum,
   admin settings, templates, FRD text, team review of the HF set) - each with "Source — what it means" and a
   plain-English line (`reference/tracker-and-records.md`); update the project note; reply briefly with what was built,
   what was linked, what is open.

## Files

| File | Use |
|---|---|
| `kit/hfkit.py`, `kit/build.py` | page helpers and the IA builder (writes pages, assets, `hf-config.js`, review page `index.html`, `wireframe-mapping.html`) |
| `kit/assets/hf-tokens.css`, `hf-ui.css`, `hf-shell.js` | neutral tokens (map per project), components, the frame (menu, header, role switcher, bell, review strip, states, dialogs, toasts, validation) |
| `scripts/new_project.py` | set up a project's build folder (copies the kit, so a skill update never changes a project silently) |
| `scripts/plan_from_handover.py` | per-IA plan from `hf-handover.json`; `--write` creates `hf-ia.json` and page stubs with every state |
| `scripts/review_doc.py` | Phase A document (`build`) and reading the team's answers (`answers`, with flags) |
| `scripts/shoot_states.js` | screenshot every state at every size, page errors, horizontal overflow (needs the npm package playwright) |
| `scripts/shoot_states.py` | the same with Playwright for Python (`--channel msedge` uses Edge); use it when the npm package is not installed |
| `scripts/copy_wireframes.py` | copies the wireframe pages once to `<HF root>/wireframes` and points the review strips at them (`../wireframes/`) |
| `scripts/check_links.py` | broken links and unknown `#state` deep links across all IA folders |
| `scripts/tracker.py` | TODO / Glossary / RTM / Change_Log by column name (`init`, `add`, `next`) |
| `scripts/update_viewer.py` | simple index of all HF folders (never overwrites a project's own viewer) |
| `templates/` | `review.example.json`, `tracker-updates.example.json` |
| `samples/demo-build/` | a working three-IA example (sign-in IA, its variant, a capability IA) |
| `reference/` | phase A, phase B, linking and checks, tracker and records, lessons learned |

## Contract with check-hf-fidelity (do not break)

Pages are `<HF root>/<IA folder>/HF-*.html`; every state opens by `#<state id>`; the review strip is `.proto`, demo
controls are `.demo`, toasts are `.toast` (all removed before a pixel comparison); assets are `hf-tokens.css`,
`hf-ui.css` and the IA's own css. Screen id = `<CODE>-<nn>` (same number as the wireframe), so the test id is
`UX-<CODE>-<nn>-<state>`.

## Rules

1. **IA first.** No HF screen without its IA, its workflows and its annotated wireframe. A screen no IA has is a gap:
   raise it (and its addendum item), do not invent it.
2. **Review before build.** Phase B starts only when every decision of the IA is answered or explicitly drawn as an
   assumption the user accepted. Never build over a conflicting or conditional answer without asking.
3. **One kit, one look.** Every IA uses the same tokens, components and shell; differences between IAs are config, not
   new CSS. The design system is mapped into `hf-tokens.css`, never edited at its source.
4. **States are the unit of review.** Every wireframe state is a HF state with the same id; every dialog, error, empty,
   read-only and role view is reachable from the review strip and by `#id`.
5. **Never invent behaviour.** Every field and rule traces to the FRD, a wireframe note or a team answer; the decision
   id appears in the help text where it applies. Illustrative data only, consistent across IAs (same people, numbers,
   dates).
6. **Protect the user's files.** Back up before changing anything; patch files that may carry the user's edits in place
   instead of regenerating them; never overwrite a file changed since you read it; never touch the contract baseline.
7. **Close the loop every time.** Links checked across all folders, screenshots looked at, tracker and project notes
   updated, the answer is short.
8. **Keep this skill client-agnostic**: no customer name, path, colour or data in the kit, scripts or templates.

## Version history
| Version | Date | Change |
|---|---|---|
| 1.0 | 12 Dec 2026 | First version |
| 1.1 | 27 Dec 2026 | From the first project built from this skill's hand-over: `plan_from_handover.py` lists every screen of an IA (it used only one screen per menu item); state labels may contain a colon or a bar (the kit encodes them); `shoot_states.py` (Python twin); `copy_wireframes.py`; `update_viewer.py` ignores the shared `wireframes` folder; three lessons added (15 to 17). v1.0 is in `archive/v1.0/` |
