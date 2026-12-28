---
name: create-system-design
description: Adopt the project's system guide (design system) before the high-fidelity mock-ups - copy the default system guide (visual style guide, brand tokens, Storybook) into the project, swap the brand for the tenant or client if it has one, build the project's Storybook, and publish it with the review site. The default is the IPL-derived guide in reference/default-system-guide; wireframes already use it without this step. Draft, defined from the reference projects and not yet run end to end. Storybook is always built, with or without a front end. Version 0.6 (28 Dec 2026).
---

# create-system-design (v0.6, draft)

Purpose: give the project one **system guide** (colours, type, spacing, components, states, layout shell) that the wireframes,
the high-fidelity mock-ups and the built front end all follow. Wireframes use the default guide from the start; this step makes
it the project's own (brand, Storybook, published) before the high-fidelity mock-ups (step S37, before S10).

Status: v0.6 is a defined draft. The standalone Storybook build (no front end) was run on the default guide on 28 Dec 2026 (41 stories drew). The brand swap has not been exercised by script.

**Storybook is never deferred (v0.6).** A project with no front end, or with no front end planned yet, still gets a built Storybook at this step. Why: a project deferred it "until the front end starts", no later step owned it, and seventeen sprints of screens were built without it.
should be watched, and the skill raised to 1.0 afterwards.

## Inputs
- The default system guide: `Project-Skills/reference/default-system-guide/` (visual style guide, `tokens/`, `storybook/`).
- The client's or tenant's own guide, logo, palette and font, if any (ask once; "none" is a normal answer: keep the default look).
- The kind of application (responsive web, desktop, handheld) and the front-end stack (default: Next.js, Tailwind v4, Storybook).

## Workflow
1. **Ask, in one message:** own guide yes / no; brand name, primary colour, logo, font (or "keep default"); where the front end lives (or "not yet"). Do not ask whether Storybook is wanted: it is.
2. **Adopt:** copy the default folder to `<project>/docs/SystemDesign/` (leave out `storybook-static-reference/` unless a browsable copy is wanted). Write `docs/SystemDesign/README.md`: source, date, brand decisions.
3. **Brand:** only when the client or tenant has a brand: change `tokens/brand.json` and `storybook/src/styles/brand-tokens.css` (primary, hover, focus, logo, font). Keep the token names. Never edit the reference copy. Check contrast of the new primary on the page and surface colours (AA).
4. **Storybook (always; never "deferred"):**
   - **A front end exists:** run `create-project-structure` `init_structure.py` (it sets up `.storybook/` and the scripts), install the printed packages, add stories for the guide's tokens and the project's components, run `npm run build-storybook`.
   - **No front end yet:** make `docs/SystemDesign/storybook/`: copy the default guide's `storybook/` contents, add the files of `templates/storybook-standalone/` (`package.json`, `tsconfig.json`, `postcss.config.mjs`, `gitignore.txt` renamed to `.gitignore`) and an empty `public/` folder, then `npm install` and `npm run build-storybook`. Record that it moves into the front end when that starts, and who does the move (the step that scaffolds the front end, S14).
5. **Publish:** build the Storybook into `docs/SystemDesign/storybook-site/` (`storybook build -o <that folder>`; add it as the script `publish-storybook`), link `storybook-site/index.html` from `docs/SystemDesign/index.html`, then redeploy the documents site (`start-vercel.bat rebuild`). **Do not copy into `SOW-HTML/` by hand:** the rebuild recreates that folder from `docs/` and deletes the copy. After deploying, open the Storybook page on the live site: a 401 without the password only shows that the gate is on, not that the page is there.
6. **Hand over:** tell `create-high-fidelity-mockups` and `check-hf-fidelity` the guide location, so they map it into `hf-tokens.css`.
7. **Done-check:** the guide opens; token names unchanged; contrast check passes; Storybook built (the build output exists and its stories draw; "deferred" is not an accepted result); the published copy opens behind the password.

## Rules
- The default is a starting point: a tenant with its own brand swaps tokens, it does not fork components.
- Never edit the reference copy or the client's own guide at its source.
- Output in HTML and Markdown together; client-agnostic text in the skill.

## To be defined after the first real run
- A script for the brand swap and the contrast check.
- The Storybook build for projects that use a different front-end stack.
- A "system guide changed" re-run mode (what must be re-checked in the mock-ups).
