# Default system guide (visual style guide + Storybook)

The design system every project uses **unless the client or tenant brings its own**. It comes from the IPL reference project
(a Next.js admin console on the UX4G base with a teal brand) and is kept here so that wireframes, high-fidelity mock-ups and the
built front end all look like one family.

## Contents
| Path | What it is |
|---|---|
| `visual-style-guide.html` | The visual style guide (colours, type, spacing, components, states). Open in a browser. |
| `tokens/brand.json`, `tokens/mapping.ts` | The brand tokens and how they map to the component library. **The only files to change for a new brand**, together with `storybook/src/styles/brand-tokens.css`. |
| `storybook/` | Storybook sources: `.storybook/`, stories for the base components, layout shell and tokens, and the small component library they import (`src/components/ui`, `src/components/layout`, `src/styles`, `src/app/globals.css`, `src/store/session.store.ts`). Domain stories of the reference project (users, roles, approvals) are left out. |
| `storybook-static-reference/` | A built copy of the reference Storybook. Serve it over http to browse (for example `python -m http.server` in this folder); opening `index.html` from disk may not work. It still shows the reference project's domain stories. |

## Who uses it, and how
- `frd-from-transcript-v2` and `screen-mockups` (wireframes): use it as the look **by default**. Ask the user once only whether the client or tenant has its **own** guide; if not, use this one without further questions.
- `create-system-design` (step S37): adopts it into the project (`docs/SystemDesign/`), swaps the brand, builds the project's Storybook and publishes it with the review site.
- `create-high-fidelity-mockups` and `check-hf-fidelity`: map the design system into `hf-tokens.css`; the system guide of the project (adopted from this default, or the client's own) is the source. Never edit the source guide.

## Using it in a project (summary; the steps are in `create-system-design`)
1. Copy this folder to `<project>/docs/SystemDesign/` (without `storybook-static-reference/` unless a browsable copy is wanted).
2. Brand: edit `tokens/brand.json` and `storybook/src/styles/brand-tokens.css` (primary colour, logo, font). Keep the token names.
3. Build Storybook inside the project front end (needs Node, Next.js, Tailwind v4, `@storybook/nextjs-vite`, `@storybook/addon-docs`, `@storybook/addon-a11y`): copy `storybook/.storybook` and `storybook/stories` beside the project's `src/`, run `npm run build-storybook`.
4. Publish the static output next to the review site (`SOW-HTML/system-design/`).

## Rules
- The default is the starting point, not a lock: a tenant with its own brand swaps tokens, it does not fork components.
- Never edit this reference copy for one project; change a project's copy.
- A change to the default itself is a new version of this folder (note it in `CHANGELOG.md` here).
