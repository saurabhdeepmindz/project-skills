---
name: check-hf-fidelity
description: Make the built screens match the project's high-fidelity (HF) mock-ups and prove it with a Playwright pixel comparison saved as screenshots in every sprint. Ports the HF stylesheets into the application in isolated form, maps each screen and state to its HF page, compares HF and app pixel by pixel, and feeds the result to the sprint, the release gate and the module completion test.
---

# check-hf-fidelity (v1.3)

Why it exists: a screen can pass every functional test and still look nothing like the design the customer signed off (found on 26 Nov 2026: the sign-in page was built from the acceptance criteria alone). This skill makes the HF mock-up a **required input of every front-end story** and makes the match a **test**, not an opinion.

Related skills: `create-user-stories` (names the HF screen), `create-epic-lld` (lists it per slice), `create-subtasks` (HF row on every front-end card), `prd-from-lld` (UX task and UX gate), `dev-from-lld` (builds from the HF styles and runs the UX test), `plan-module-completion` (UX completion run of a module).

## What "pixel by pixel" means here (read this before promising it)
The test opens the HF page and the application page at the **same browser size and the same state**, takes a full-page picture of each, and counts the pixels that differ. Rules that make this honest and repeatable:
1. **Same size is a pass condition.** If the two pages have a different width or height the screen fails (a missing block or a wrong spacing shows up here first).
2. **A pixel differs** when any colour channel differs by more than 24 (of 255). This ignores font anti-aliasing, not a wrong colour or a one-pixel shift of a border.
3. **Allowed share of differing pixels: 0.5 %** per screen (`maxDiffRatio`). A screen may set a lower value; a higher value needs a recorded decision (`accepted`).
4. **Mock-up chrome is removed, not compared**: the review strip, the demo-accounts button and toasts are hidden in the HF picture (they are not part of the product). Dynamic text (a clock, a random reference) is fixed by setting the browser clock and the random seed, or painted grey in both pictures (`mask`), with the reason written next to it. Never mask a whole block.
5. **States are compared, not only the first view**: every state the HF page offers (error, locked, empty, expired, long list) is a separate screen entry; the application is brought into the same state by mocking the API answer.
6. **Sizes**: desktop 1440 x 900 and mobile 390 x 844 for every screen that the HF design shows on a phone; others add the sizes the HF page names.
7. A zero-difference result is not expected; browser text rendering differs a little between the HF page (fonts from the web) and the app (self-hosted fonts). Any difference above the limit is a defect to fix, or a decision to accept and record.

## Steps
1. **Inventory.** List the HF pages of the module (`<HF root>/<IA folder>/HF-*.html`) with their states (hash or query views). Write it to `docs/modules/<MODULE>/ux/HF-MAP.md`: HF file, state, application route, story, wireframe id.
2. **Port the styles (once per HF folder).** Run
   `python scripts/port_hf_css.py --out <frontend>/src/styles/hf-<ia>.css --css <HF assets>/<tokens>.css <ui>.css <ia>.css --drop-selector .proto --drop-selector .demo`.
   The script puts every rule under one scope class and prefixes every class (`hf-`), so the HF rules cannot leak into the rest of the application and the application's own library cannot leak into the screen. A small hand-written `hf-overrides.css` maps the font variables. The generated file is never edited by hand; run the script again when the HF assets change.
3. **Build the screen from the HF markup.** Copy the structure, texts and icons of the HF page; wrap in the scope class; use the `hf()` class helper. Use the HF words exactly (titles, messages, button names). Where the HF page shows data the API cannot give yet, show what the HF shows only when the API gives it, and record the gap in the LLD.
4. **Write the UX spec** from `templates/ux-compare.ts` (copy to `<frontend>/tests/ux/`): one `UxScreen` per state, with the HF file and state, the application address, and the steps that bring the application into that state (mock the API with `page.route`, type, click). Run with `UX=1 npx playwright test ux/`.
5. **Read the pictures.** Results are in `test-results/ux/<id>/` (`hf.png`, `app.png`, `diff.png`, `result.json`). Open `diff.png` for every failure; red marks the differing pixels. Fix the application, not the test.
6. **Save the evidence** with the sprint: copy `test-results/ux/` to `docs/releases/R<n>/sprints/S<nn>/test-results/ux/<date>/` and write a table (screen, state, size, differing pixels, share, result) into the sprint `summary.md`. The pictures are kept for the team and the customer.
7. **Gate.** A front-end story is not Done until every UX screen of the story passes or has an `accepted` decision. A sprint with a front end ends with the UX run; a release gate and a module completion test repeat it for all earlier screens (they are part of the regression suite).

## Test-case ids
`UX-<screen id>-<state>`, for example `UX-LGN-01-locked`. They appear in the sub-task card (Test first), the RTM (test case column) and the sprint summary.

## Files
- `scripts/port_hf_css.py` - styles port (isolated stylesheet).
- `templates/ux-compare.ts` - Playwright comparison helper (copy into the project; needs `pngjs` and `@types/pngjs` as dev dependencies).
- `templates/ux-spec.example.ts` - an example spec for one screen with an error state.

## Rules
1. The HF folder is the source of truth for look and wording. If the HF page and the wireframe or the story disagree, stop and ask; do not pick one silently.
2. Do not re-draw an HF screen with a different component library unless the user approved the difference; if the project's library must be used, port its tokens into the HF styles instead, and say so.
3. A known gap that the user accepts is recorded as `accepted: '<decision id>'` in the screen entry and in the module's HF-MAP; it still appears in the report.
4. Keep this skill client-agnostic: no customer name, path or colour in the scripts or templates.

## UX decisions name the screen (added 26 Nov 2026, v1.1)
Every open decision that the comparison finds (a control painted grey, an accepted difference, a missing field) has an id `UX-ACC-<nn>` and is written as: **id · screen name and HF id (view) · what differs · suggested answer**. The screen name is in the description itself, not only in a column, so a reader of a summary, a mail or a ticket sees at once which screen it is about, for example `UX-ACC-04 · Role Management list (HF-ADM-02 #list): the "What it allows" column needs a field in the role list API`. The `accepted` entry of the screen in the spec and the module's HF-MAP repeat the id. A decision's status (Open, Accepted, Done) and the customer's answer are kept next to it in `RELEASE.md`.

## Coming soon for parts of a screen built later (added 26 Nov 2026, v1.1)
When the design shows a screen, a menu item, a button or a bell that a **later release** builds, the application shows a **Coming soon** page for it, never a disabled or dead control and never a silent gap:
1. One reusable placeholder component (title = the feature name as the design names it, the words "Coming soon", a short explanation, a button back, default "Back to Dashboard"; when the dashboard itself is not built, the nearest built screen with its own label).
2. A single route (`/coming-soon?feature=<name>`) and a link from every unbuilt menu item and every unbuilt control. The frame (menu, top bar) stays in place.
3. A **Coming soon register** in the module's `HF-MAP.md` (feature, HF page, where it is linked from, the release that builds it). The release notes list what is new in the register each sprint.
4. When a story builds the real screen, the real page replaces the placeholder at the same address, the register line is closed, and the screen gets its `UX-*` cases (they cannot exist before). A journey proves that the placeholder opens and leads back until it is replaced.

## Pipeline step S31 runs in every sprint with a front end (added 28 Dec 2026, v1.2)
Why: the comparison above was already required, yet sprints closed with "no browser is available" and a markup comparison in its place. Screens then shipped with lost branding, unreadable dark mode, a button bar that scrolled away and a failing production build. None of these shows in markup.

1. **Every sprint that adds or changes a screen, a shared component or a stylesheet runs S31 before it closes**, for the screens of the sprint and all earlier screens.
2. **No substitute.** A markup, class-name or text comparison never counts as this check. If Playwright's own browser cannot be downloaded, use an installed one (`channel: 'msedge'` or `'chrome'`). If the check still cannot run, the result is **NOT CHECKED**: the sprint stays open, and only the owner can accept that in writing.
3. **Walk the real journey.** Besides opening each state by its address, go through the screens by clicking, and compare again after a full page reload. State that lives only in memory is lost there.
4. **Also check, on every screen:** the device in dark colour scheme (`colorScheme: 'dark'`); content taller than the window (the pinned bars stay pinned, scrolled to top and bottom); and that the product fills the window as the HF page does.
5. **The production build passes** (for example `next build`). A screen that only runs in development mode has not been delivered.
6. **Start the harness early.** If the project has no UX harness, building it is the first task of the sprint. If a project rule forbids the packages it needs, ask the owner before the sprint starts.
7. **Record** `S31 HF fidelity: <n> screens, <n> passed, <n> accepted, <n> failed` (or `NOT CHECKED: <reason>`) in the sprint `summary.md` and in `RELEASE.md`. A failure that is not fixed in the sprint is logged as a defect.

## Nobody has to look for differences by hand (added 28 Dec 2026, v1.3)
The comparison only protects the screens that are in it, and only when something runs it. So three things are checked by machine, not by memory:

1. **Every screen is in the list.** Each `page.tsx` names its mock-up in its header (`@hf HF-<screen>.html`, or `@hf none`). Structure rule **F20** (`create-project-structure`) fails a page whose mock-up is not in `tests/ux/hf-screens.ux.ts`, or whose screen component no story uses. An exclusion needs the owner's reason in `screens.notCompared` of `structure.config.json`.
2. **The build runs it.** The pipeline runs, for the front end: unit tests, structure check, production build, `test:ux` and the Storybook build (`create-ci-cd`, stage `screenChecks`). A hand-written pipeline gets the same steps. A step that is skipped or allowed to fail does not count.
3. **A test in the list reaches its state the way a customer does** (by clicking, then after a full page load), and waits until the screen runs before it clicks.

Storybook does not replace this: it shows a component alone, without the page journey and without the security policy, so it cannot show a style the policy refuses or a value lost between pages (both were found this way in one project).

**Still a person's job, and said so in the sprint summary:** states and languages that are not in the list, other screen sizes, the run against a real back end and a production build, and whether an accepted difference is right.
