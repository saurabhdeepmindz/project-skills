---
name: create-project-structure
description: Create a feature, component, library or controller in the right folder of a Next.js + NestJS project and check the structure rules (one folder per component, no loose files in a feature root, libraries in layers, controllers by module, import direction, cycles, ignore files). Client-agnostic. Use at the start of a project (init) and before adding any file whose place is not obvious.
---

# create-project-structure (v1.2)

Client-agnostic. No project name, path or module code is inside the skill: the folder names and the author come from `structure.profile.json` of the project, and the rules are data (`structure.config.json`). Profile shipped: `nextjs-nestjs` (feature-based front end, NestJS monorepo back end). The rules are in `rules/nextjs-nestjs.md`.

## What it does
1. **init** (once per project): installs the two checkers and their configuration, an empty allow-list for each side, the npm scripts (`lint:structure`, and the existing `lint` script runs it) and `structure.profile.json`.
2. **new item**: creates a feature, a component, a library or a controller where the rules say, refuses a request that breaks a rule (naming the rule: F4, F5, F6, B3, B9, B15 ...), and runs the checker.
3. **check**: `npm run lint:structure` in each folder; 0 violations, known findings in the allow-list with owner and reason.

## Commands (`<skill>` = this folder)
```
python -I <skill>/scripts/init_structure.py --root <project> [--frontend frontend] [--backend backend] [--author "<team>"]
python -I <skill>/scripts/new_item.py --root <project> feature orders
python -I <skill>/scripts/new_item.py --root <project> component OrderForm --feature orders
python -I <skill>/scripts/new_item.py --root <project> component Chip --area ui
python -I <skill>/scripts/new_item.py --root <project> lib billing --layer 2
python -I <skill>/scripts/new_item.py --root <project> controller invoices --app main-api --module billing
python -I <skill>/scripts/init_structure.py --root <project> --update      # replace the two checker scripts with this version
```
- `--layer` is the index in `layers` of `<backend>/structure.config.json` (the profile: 0 base, 1 technical, 2 domain, 3 application core).
- Nothing that exists is overwritten; `init` keeps an edited configuration.

## Making the rules fit the project
- Edit `structure.config.json` (feature folders, component areas, layers, file suffixes, ignore patterns). Optional `traceTag` (front end): a header tag every component must carry; a missing tag is a warning.
- A known finding that cannot be fixed now goes in `structure-allowlist.json`: `{"rule": "...", "key": "...", "owner": "...", "reason": "..."}`. An entry that no longer matches is reported as stale and fails the check, so the list cannot rot.
- A project that copies design pseudo-code into the source can use the `--layout nested` option of its copy script so that new files follow the same layout.

## Rules for the person or prompt
- Follow the decision table in `rules/nextjs-nestjs.md`; never create a folder that is not in it without asking.
- Never overwrite a file; stop when the target exists.
- Keep `npm run lint` at 0 structure violations; do not edit the allow-list to hide a new finding without the owner's agreement.
- If a project builds server pages (Next.js), run its build after a change to imports: unit tests do not see a server page that imports client code.

## Page addresses (rule F18)
- Page addresses follow the menu and are written once, in `src/constants/addressMap.ts` (`ROUTES`, and `LEGACY_ADDRESSES` for renamed addresses, redirected with 308 by the request proxy).
- To switch the check on, list the menu-group prefixes in `routeMap.prefixes` of the front-end `structure.config.json` (for example `["/users", "/reports"]`). With an empty list the rule is off. A typed address of a listed prefix in a link, button, redirect or menu item outside the address map is a violation; API paths in `*.service.ts`, tests and stories are not.

## Tests
`python -I scripts/test_skill.py` (9 cases: no client name inside the skill; init on a blank project; items pass the checkers; a rule-breaking request is refused with the rule; nothing is overwritten; the checkers name a broken rule). On a real project, read-only: `python -I scripts/test_skill.py --project <folder holding frontend and backend>` runs the checkers with the project's own configuration.

## Versions
v1.2 (28 Nov 2026): rule F18 (page addresses follow the menu and live in one address map) in the rules file and in the front-end checker, switched on by `routeMap.prefixes`; one more test. v1.1 (28 Nov 2026): the checkers also test B2 (module file), B4 (thin controllers), B5 (repository shape), B8 (DTO area folder), B12 (`process.env`), F8 (no HTTP client in components or pages), F11 (no CSS modules) and F13 for services; the rules file marks what is checked. v1.0 (28 Nov 2026): first generic version. Earlier versions go in `archive/`.
