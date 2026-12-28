---
name: create-system-design
description: Adopt the project's system guide (design system) before the high-fidelity mock-ups - copy the default system guide (visual style guide, brand tokens, Storybook) into the project, swap the brand for the tenant or client if it has one, build the project's Storybook, and publish it with the review site. The default is the IPL-derived guide in reference/default-system-guide; wireframes already use it without this step. Draft, defined from the reference projects and not yet run end to end. Version 0.5 (9 Dec 2026).
---

# create-system-design (v0.5, draft)

Purpose: give the project one **system guide** (colours, type, spacing, components, states, layout shell) that the wireframes,
the high-fidelity mock-ups and the built front end all follow. Wireframes use the default guide from the start; this step makes
it the project's own (brand, Storybook, published) before the high-fidelity mock-ups (step S37, before S10).

Status: v0.5 is a defined draft. The brand swap and the Storybook build have not been exercised on a project yet; the first run
should be watched, and the skill raised to 1.0 afterwards.

## Inputs
- The default system guide: `Project-Skills/reference/default-system-guide/` (visual style guide, `tokens/`, `storybook/`).
- The client's or tenant's own guide, logo, palette and font, if any (ask once; "none" is a normal answer: keep the default look).
- The kind of application (responsive web, desktop, handheld) and the front-end stack (default: Next.js, Tailwind v4, Storybook).

## Workflow
1. **Ask, in one message:** own guide yes / no; brand name, primary colour, logo, font (or "keep default"); where the front end lives (or "not yet": back end first); whether the Storybook is wanted now.
2. **Adopt:** copy the default folder to `<project>/docs/SystemDesign/` (leave out `storybook-static-reference/` unless a browsable copy is wanted). Write `docs/SystemDesign/README.md`: source, date, brand decisions.
3. **Brand:** only when the client or tenant has a brand: change `tokens/brand.json` and `storybook/src/styles/brand-tokens.css` (primary, hover, focus, logo, font). Keep the token names. Never edit the reference copy. Check contrast of the new primary on the page and surface colours (AA).
4. **Storybook:** if a front end exists, copy `storybook/.storybook` and `storybook/stories` beside its `src/` and run `npm run build-storybook`; if not (back end first), keep the sources and build later, when the front end starts. Record which.
5. **Publish:** copy the built Storybook and `visual-style-guide.html` to `SOW-HTML/system-design/` (the password-gated review site; `create-pipeline` step S05).
6. **Hand over:** tell `create-high-fidelity-mockups` and `check-hf-fidelity` the guide location, so they map it into `hf-tokens.css`.
7. **Done-check:** the guide opens; token names unchanged; contrast check passes; Storybook built or "deferred, no front end" recorded; the published copy opens behind the password.

## Rules
- The default is a starting point: a tenant with its own brand swaps tokens, it does not fork components.
- Never edit the reference copy or the client's own guide at its source.
- Output in HTML and Markdown together; client-agnostic text in the skill.

## To be defined after the first real run
- A script for the brand swap and the contrast check.
- The Storybook build for projects that use a different front-end stack.
- A "system guide changed" re-run mode (what must be re-checked in the mock-ups).
