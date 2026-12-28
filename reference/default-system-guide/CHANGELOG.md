# Changelog

## 1.0 - 2026-12-09

- First version: visual style guide, brand tokens, Storybook sources (components, layout, tokens stories) and a built reference Storybook, taken from the IPL reference project as the default system guide.

## 28 Dec 2026
- The Storybook sources did not build: `src/lib/utils.ts` and `src/constants/addressMap.ts` were missing (added, neutral). `AdminShell` needs a high-fidelity kit that is not in this folder; it and its story moved to `archive/admin-shell-needs-hf-kit/`. The standalone build then passed (41 stories).
