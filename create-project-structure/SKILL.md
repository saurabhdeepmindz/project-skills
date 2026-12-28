---
name: create-project-structure
description: Create a feature, component, library, router or app in the right folder of a Next.js + NestJS project or of a Next.js + Python (FastAPI) project and check the structure rules (one folder per component, no loose files in a feature root, libraries in layers, controllers by module, import direction, cycles, ignore files). Client-agnostic. Works for full-stack projects, for back end and SDK first projects with no front end yet, and for projects that add the front end later. Use at the start of a project (init) and before adding any file whose place is not obvious.
---

# create-project-structure (v1.10)

Client-agnostic. No project name, path or module code is inside the skill: the folder names and the author come from `structure.profile.json` of the project, and the rules are data (`structure.config.json`). Profiles shipped: `nextjs-nestjs` (feature-based front end, NestJS monorepo back end; rules in `rules/nextjs-nestjs.md`) and `nextjs-fastapi` (the same front end, Python back end in `apps/` and `libs/` with the same layers; rules in `rules/nextjs-fastapi.md`). Pick the profile with `init_structure.py --profile`.

## Screens compared and storied (v1.10, rule F20)
As soon as one page names a mock-up (`@hf HF-<screen>.html` in its header), the checker fails: a page with no `@hf` line; a mock-up missing from `tests/ux/hf-screens.ux.ts`; a screen component that no `*.stories` file uses. Configuration: `screens` in `structure.config.json` (`comparison`, `notCompared` with the owner's reason, or `false` with the owner's agreement). For an existing project: copy the new `check-structure.mjs` into its `scripts/`, add `@hf none` to pages without a mock-up, and close what the checker lists.

## Storybook from the first day (v1.9, rule F12)
`init` sets up `.storybook/`, the `storybook` and `build-storybook` scripts and the lint ignore, and prints the `npm install -D` command: **run it, then `npm run build-storybook`, before the step is called done**. `new_item.py component <Name> --area <area>` creates the story with the component. The checker fails on a missing setup or story. Do not defer this because there are few or no screens. A project with no front end yet keeps its Storybook beside the design system (skill `create-system-design`) and moves it here when the front end starts.

## Where the code lives (v1.7): one `source-code/` folder
All source code of a project sits in **one folder, `source-code/`**, at the project root: front end, back end, Python services, container, deploy and pipeline files, and the gate files (`Makefile`, `scripts/check.sh`, `CLAUDE.md` for developers, `.env.example`, `structure.profile.json`). Documents, to-do lists, site files and test reports stay outside it, so the code can be moved, built and scanned as one tree. Create the folder first (`mkdir <project>/source-code`), put or create `frontend/`, `backend/` and so on inside it, then:
```
python -I <skill>/scripts/init_structure.py --root <project> [--scaffold-root]        # code folder = <project>/source-code
python -I <skill>/scripts/new_item.py --root <project>/source-code feature orders      # every later command uses source-code as its root
```
`--source-root <name>` renames the folder; `--source-root .` keeps the older layout with the code at the project root (existing projects need no change). Paths printed by the skill and written into generated files (`check.sh`, `Makefile`, `CLAUDE.md`) are relative to `source-code/`. Documents that name code paths (LLD file tables, sub-tasks, pseudo-code headers) should therefore write them as `source-code/backend/...`.

## Starting from the current Next.js and Nest starters (v1.8)
Make the two base projects first, inside `source-code/` (the skill refuses a folder that does not exist):
```
npx create-next-app@latest frontend --ts --eslint --app --src-dir --no-tailwind --use-npm --import-alias "@/*" --disable-git --yes
npx @nestjs/cli@latest new backend --package-manager npm --skip-git --strict
python -I <skill>/scripts/init_structure.py --root <project> --profile nextjs-nestjs --author "<team>" --component-areas ui,layout,shared --scaffold-root
```
`init` then deals with the four things that used to fail on a new project: (1) the back-end checker is installed as `scripts/check-structure.cjs`, so it runs in the ES-module projects that new Nest starters make (an older project that already has `check-structure.js` and is not an ES-module project keeps it); (2) the untouched starter page and `page.module.css` of `create-next-app` are replaced by a placeholder page (rule F11 forbids CSS modules; a page you changed is left alone and the file is named); (3) a `.gitignore` is written at `source-code/` when none exists (rule G4); (4) apps of the NestJS profile are made with `new_item.py app <name> [--kind rest|worker|scheduler|gateway|command]`, which writes `apps/<name>/src/main.ts`, `module.ts` and only the folders that kind needs. After `init`, edit the `layers` of `backend/structure.config.json` to the project's layers before adding libraries.
If the Nest starter writes its own `src/` (hello world), leave it until the first app is built; the checker does not look at it.

## What it does
1. **init** (once per project): installs the two checkers and their configuration, an empty allow-list for each side, the npm scripts (`lint:structure`, and the existing `lint` script runs it) and `structure.profile.json`.
2. **new item**: creates a feature, a component, a library or a controller where the rules say, refuses a request that breaks a rule (naming the rule: F4, F5, F6, B3, B9, B15 ...), and runs the checker.
3. **check**: `npm run lint:structure` in each folder; 0 violations, known findings in the allow-list with owner and reason.

## Python back end (profile `nextjs-fastapi`, v1.3)
Same idea as the NestJS profile, in Python names: `apps/<app>/` (`main.py`, `routers/<module>/`, `schemas/<area>/`, `dependencies/`, `presenters/`, `middleware/`, `tasks/`, `commands/`), `libs/<lib>/` (`__init__.py` as the public door, `services/ repositories/<entity>/ models/ errors/ ports/ policies/`), `config/`, `migrations/` (Alembic), `tests/`. Libraries sit in layers (base, technical, domain, application core). Extra rules against the NestJS profile: **B16** the model runtime and image libraries (`onnxruntime`, `cv2`) only inside the inference lib, **B17** another library is reached only through its `__init__.py` door, and the database tools only in `libs/database`, `models/` and `repositories/<entity>/database.py` (B5). Generic reference: `../reference/PYTHON-BACKEND-STRUCTURE-v0.1.md`. The back-end checker is `scripts/check_structure.py` (AST based, `make lint-structure`); the front end is unchanged.
```
python -I <skill>/scripts/init_structure.py --root <project> --profile nextjs-fastapi [--component-areas ui,layout,console]
python -I <skill>/scripts/new_item.py --root <project> app recognition_api            # a web API (default kind: rest)
python -I <skill>/scripts/new_item.py --root <project> app jobs --kind worker          # worker or scheduler: tasks/ ; control_panel: commands/
python -I <skill>/scripts/new_item.py --root <project> lib api_keys --layer 2
python -I <skill>/scripts/new_item.py --root <project> router keys --app admin_api --module workspace
python backend/scripts/check_structure.py backend
```
Python names are lower_snake_case (`api_keys`, not `api-keys`); a new library gets a layer (rules B3, B14); a router goes in `routers/<module>/` (B15), and a module can hold several routers (a router file that exists is refused, the module folder is not). `--kind rest|worker|scheduler|control_panel` on `app` gives a web API its `routers/ schemas/ dependencies/ middleware/ presenters/` and the other kinds only `tasks/` (worker, scheduler) or `commands/` (control panel). A library name sits in one layer only: one the profile already lists is not added twice, and asking for another layer is refused (B3). `--component-areas` on `init_structure.py` sets the shared-component areas of the front end (default `ui,layout,common`).

## Project shapes (v1.5)
Ask the user which shape the project has, then run `init_structure.py` once. The same rules apply to all of them.

| Shape | Command | Effect |
|---|---|---|
| Full stack from day 1 | `--frontend frontend --backend backend` (default) | both sides installed |
| Back end and SDK first | `--frontend none` | no front-end files; `structure.profile.json` has `"frontend": null`; `new_item.py feature` and `component` are refused with a clear message |
| Front end added later | run `init` again with `--frontend frontend` | front-end checker and config added; the back end and the profile's other fields are untouched |
| Front end only | `--backend none` | the mirror of back end first |

`--runtime vision,documents,llm` (Python profile) names the runtime libraries of the project (`ml_runtime`, `document_runtime`, `llm_runtime`) and the modules only they may import (rule B16). Presets are data in `profiles/runtimes.json`; a project may add its own entries to `runtimes` in the back-end `structure.config.json`. With no runtime named, rule B16 is off.
`--scaffold-root` makes `Makefile` (`make check`), `scripts/check.sh` (runs the structure checks and, if present, lint, types, tests and the secret scan; front-end steps only when there is a front end), `CLAUDE.md`, `.env.example` and `.dockerignore` at the project root. Nothing that exists is overwritten. Container, pipeline and migration files are not made here (see `create-ci-cd`).
Rules B19 (slow or heavy work is a job, not a request) and B20 (uploaded files are handled in one place) are in `rules/nextjs-fastapi.md`; they are guidance for the person or prompt, not checked.
When a front end is added later, the project ignore file must list the front-end machine-made folders (rule G4: `.next`, `storybook-static`, `test-results`, `*.tsbuildinfo`).

## Commands (`<skill>` = this folder)
```
python -I <skill>/scripts/init_structure.py --root <project> [--frontend frontend] [--backend backend] [--author "<team>"]
python -I <skill>/scripts/new_item.py --root <project> feature orders
python -I <skill>/scripts/new_item.py --root <project> component OrderForm --feature orders
python -I <skill>/scripts/new_item.py --root <project> component Chip --area ui
python -I <skill>/scripts/new_item.py --root <project> lib billing --layer 2
python -I <skill>/scripts/new_item.py --root <project> controller invoices --app main-api --module billing
python -I <skill>/scripts/new_item.py --root <project> app customer-api [--kind rest|worker|scheduler|gateway|command]   # NestJS apps (v1.8)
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

## Projects that mix Node and Python (v1.6)
A Node core (NestJS) and Python services can live in one repository, each with its own checked tree:
1. `init_structure.py --root . --profile nextjs-nestjs ...` for `frontend/` and `backend/`.
2. `init_structure.py --root <python folder> --profile nextjs-fastapi --frontend none --backend . --runtime <kinds> [--no-database]` makes the Python folder its own root: `apps/`, `libs/`, `structure.config.json`, `scripts/check_structure.py`, `Makefile`. Use `new_item.py --root <python folder> lib|app ...` for its items.
3. `--no-database` is for a Python tree that must not touch the database (it calls another service for records): no `database` library, and the database tools are refused in every file (B5).
4. The project gate (`scripts/check.sh`) runs each tree's own check; the skill does not write that step for a second tree, add it by hand.
Folder names in a Python tree are `lower_snake_case`; the Node tree keeps kebab-case.

## Page addresses (rule F18)
- Page addresses follow the menu and are written once, in `src/constants/addressMap.ts` (`ROUTES`, and `LEGACY_ADDRESSES` for renamed addresses, redirected with 308 by the request proxy).
- To switch the check on, list the menu-group prefixes in `routeMap.prefixes` of the front-end `structure.config.json` (for example `["/users", "/reports"]`). With an empty list the rule is off. A typed address of a listed prefix in a link, button, redirect or menu item outside the address map is a violation; API paths in `*.service.ts`, tests and stories are not.

## Tests
`python -I scripts/test_skill.py` (32 cases; 7 of them for the v1.5 project shapes, runtimes and root scaffold; 11 of them for the Python profile: init, items pass, refused requests, every back-end rule named, cycles, allow-list, nothing overwritten. The 9 original cases: no client name inside the skill; init on a blank project; items pass the checkers; a rule-breaking request is refused with the rule; nothing is overwritten; the checkers name a broken rule). On a real project, read-only: `python -I scripts/test_skill.py --project <folder holding frontend and backend>` runs the checkers with the project's own configuration.

## Versions
v1.9 (28 Dec 2026): Storybook from the first day. Rule F12 was written but not checked, so a project built its screens with no Storybook. `init` now sets it up, the checker fails on a missing setup or shared story, a new shared component gets its story, and `check.sh` builds Storybook. v1.8 is in `archive/v1.8/`. An existing project gets the check with `init --update` (its components without a story are then reported).
v1.8 (27 Dec 2026): four fixes found when scaffolding a real project from the current starters: back-end checker installed as `.cjs` (works in ES-module Nest projects); the `create-next-app` demo page and `page.module.css` replaced (F11); `.gitignore` written when missing (G4); `new_item.py app` for the NestJS profile (`apps/<name>/src/...`); 4 more tests (36). v1.7 is in `archive/v1.7/`.
v1.7 (14 Dec 2026): `--source-root` (default `source-code`): all source code in one folder; `.` keeps the old layout; 3 more tests (32). v1.6 is in `archive/v1.6/`.
v1.6 (11 Dec 2026): `--no-database` for a Python tree that never touches the database; a documented way to keep a Python tree beside a Node tree (own root folder with `--backend .`); 2 more tests (29). v1.5 is in `archive/v1.5/`.
v1.5 (9 Dec 2026): project shapes (back end first with `--frontend none`, front end added later, front end only); runtime libraries as data (`runtimes`, presets vision, documents, llm in `profiles/runtimes.json`; the v1.4 keys `inferenceLib` and `inferenceImports` still work); rule B16 and B18 reworded for any runtime (model, PDF, OCR, LLM client); new rules B19 and B20 for heavy work and uploaded files; `--scaffold-root` for the root gate files; the shipped profile no longer lists `ml_runtime` by default. v1.4 is in `archive/v1.4/`. Existing projects keep their own configuration and pass unchanged (checked on a real Python project).
v1.4 (5 Dec 2026): five fixes found when scaffolding a real Python project: (1) `router` no longer refuses a module folder that already holds a router, so a module can have several (the same router twice is still refused); (2) `app --kind rest|worker|scheduler|control_panel`, so worker, scheduler and control panel apps no longer get web folders; (3) `lib` adds a name to its layer once, refuses a name listed in another layer (B3), and the profile no longer carries a `core` placeholder in the top layer; (4) `init_structure.py --component-areas` sets the front-end component areas per project; (5) the read-only `--project` test runs the Python checker for a Python project (it ran the NestJS one). Four more tests. Earlier files are in `archive/v1.3/`.
v1.3 (4 Dec 2026): profile `nextjs-fastapi` (Python back end): `rules/nextjs-fastapi.md` (rules B1 to B18, G10, G11), `profiles/nextjs-fastapi/`, the checker `scripts/check_structure.py`, `init_structure.py --profile`, `new_item.py` commands `app`, `lib` and `router` in Python names, seven more tests. Earlier files are in `archive/`.
v1.2 (28 Nov 2026): rule F18 (page addresses follow the menu and live in one address map) in the rules file and in the front-end checker, switched on by `routeMap.prefixes`; one more test. v1.1 (28 Nov 2026): the checkers also test B2 (module file), B4 (thin controllers), B5 (repository shape), B8 (DTO area folder), B12 (`process.env`), F8 (no HTTP client in components or pages), F11 (no CSS modules) and F13 for services; the rules file marks what is checked. v1.0 (28 Nov 2026): first generic version. Earlier versions go in `archive/`.

## Set up the HLD stack before the first story
When the project has an HLD, `init` is not the end of set-up. Before the first story is planned: install the libraries of the HLD technology stack in the front end and back end, write `docs/foundation/stack-map.json` (skill `create-epic-lld`), connect the database of the HLD with a migration runner, make every app start with a health check, and add `check_stack.py`, lint and the type check to `make check` and to the build pipeline.
