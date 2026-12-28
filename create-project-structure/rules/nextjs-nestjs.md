# Structure rules: profile `nextjs-nestjs` (feature-based front end, NestJS monorepo back end)

These are the rules the skill and the two checkers enforce. IDs: **G** general, **F** front end, **B** back end. A prompt, a skill or a person that creates files follows them exactly. Folder names (`frontend`, `backend`) come from `structure.profile.json`; the rules themselves are in `frontend/structure.config.json` and `backend/structure.config.json`. Which rule the checkers test is marked **[checked]**.

## General

| ID | Rule |
|---|---|
| G1 | **One thing, one place.** If a file has a home in the tables below, put it there. Do not invent a folder without asking. |
| G2 | **Check first.** Look whether the folder exists and follow its naming. Never overwrite, rename or delete an existing file unless asked. |
| G3 | **Dependencies run one way.** Front end: `app` → `features` → `components` / `lib`. Back end: `apps` → `libs`. A lower layer never imports a higher one. **[checked]** |
| G4 | **Never commit machine-made folders:** `node_modules`, `dist`, `.next`, `storybook-static`, `test-results`, caches, virtual environments, `*.tsbuildinfo`, `.env` (only `.env.example`). **[checked: the ignore files list them]** |
| G5 | **`.gitkeep` only in an empty folder;** delete it when the first file arrives. **[checked]** |
| G6 | If the project has a standard header block for source files, every file carries it (a separate check). |
| G7 | **Tests sit next to the code** (`*.test.tsx`, `*.spec.ts`); end-to-end and API tests live in the top-level `tests/` folder. |
| G8 | **Each module owns its slice:** group by feature (front end) and by domain library (back end), not by file type across the project. |

## Front end

| ID | Rule |
|---|---|
| F1 | `src/app/` holds routes only. A `page.tsx` is a thin wrapper: it reads the URL and renders one feature component. |
| F2 | **Every component has its own PascalCase folder** with `Name.tsx` and `index.ts` (add `Name.test.tsx`; `Name.types.ts` only if the types are large). **[checked]** |
| F3 | A whole screen is named `<Thing>Page`; a wrapper that reads URL parameters and renders a page is `<Thing>Route`; nothing else uses these suffixes. |
| F4 | No kebab-case folders in `components/`; URL names live in `src/app/`. **[checked]** |
| F5 | Used by one feature: `features/<feature>/components/<Name>/`. Used by two or more features: `src/components/<area>/<Name>/`. |
| F6 | **Feature anatomy:** `components/ hooks/ services/ schemas/ types/` plus `utils/ constants/ store/` when needed, and `index.ts`. No other folder. **[checked]** |
| F7 | A feature's `index.ts` is its public door: client code imports a feature only from `features/<feature>`. **Exception:** a page in `src/app` is a server component and imports the component folder it renders (or a util), because a door that also exports client hooks fails the server build. **[checked]** |
| F8 | Server data uses a query library through a hook in `features/<feature>/hooks/`; the hook calls a service; the service calls the shared HTTP client. A component or a page never imports the HTTP client. **[checked]** |
| F9 | A client-state store (Zustand or similar) holds client-only state; never a copy of a server list. |
| F10 | Forms use a form library and a schema in `schemas/`, named `<thing>Schema.ts`. |
| F11 | Styling follows the project's design system and tokens; no CSS modules. **[checked: no `.module.css`]** |
| F12 | Storybook is set up with the project, and every shared building block (`src/components/*`) has a story (`stories/<area>/<Name>.stories.tsx`). Screen components get one story per state of their mock-up (skill `dev-from-lld`). `"stories": false` in `structure.config.json` turns the check off, only with the owner's agreement and a named equivalent. **[checked: setup and shared stories]** |
| F13 | **File names:** component `PascalCase.tsx`; hook `useThing.ts` or `<feature>.keys.ts`; service `thing.service.ts`; types `thing.types.ts`; schema `thingSchema.ts`. **[checked for hooks, types, schemas and services]** |
| F14 | No loose file in a feature root except `index.ts`; helpers go to `utils/` or `constants/`. **[checked]** |
| F15 | Test folders: unit tests beside the code or in `tests/unit`; browser journeys in `tests/e2e`; visual checks in `tests/visual`. |
| F16 | Route groups are by shell (for example public, signed-in), not by role. |
| F17 | Features are named by module, not by role. A piece shared by several modules lives in the feature that owns it and is exported through its `index.ts`. |
| F18 | **The address (URL) of a page follows the menu and is written in one place.** Menu group, then page, then action or record, in lower case with no dash (for example `/users`, `/users/usermanagement`, `/users/usermanagement/new`, `/users/usermanagement/<id>/edit`). Every page address is a value of `ROUTES` in `src/constants/addressMap.ts`; links, buttons, redirects and menu items use `ROUTES`, never a typed address. A renamed address stays in `LEGACY_ADDRESSES` in the same file and redirects with HTTP 308, with one test for each row. API paths are not page addresses. **[checked when `routeMap` is set in the front-end configuration: a typed address of a guarded prefix outside the address map]** |
| F20 | A screen with a mock-up is compared with it and has a story. Once one page names a mock-up (`@hf HF-<screen>.html`), every `page.tsx` names its mock-up or says `@hf none`; the mock-up is in `tests/ux/hf-screens.ux.ts`; a `*.stories` file uses the screen component. **[checked]** |

## Back end

| ID | Rule |
|---|---|
| B1 | `apps/` holds what runs (an API, a worker, a scheduler, a command tool): `main.ts`, `module.ts` and the folders it needs among `controllers dtos guards interceptors services transformer utils constants enums interfaces`. |
| B2 | `libs/` holds the business knowledge several apps share. Each lib has `src/index.ts` (its public door) and `src/module.ts`. **[checked]** |
| B3 | **Direction of imports:** `apps` import `libs`; a lib never imports an app. Libraries are in layers (`layers` in `backend/structure.config.json`, lowest first); a lib imports only its own layer or a lower one; every library is listed in a layer; two libraries must not import each other (list a known exception in the allow-list). **[checked]** |
| B4 | Controllers are thin: route, guard, validation (DTO), one service call; no repository and no database client is imported. **[checked]** |
| B5 | Repositories are the only code that touches the database: one folder per entity with `contract.ts`, `database.ts` (the implementation) and `index.ts`; services depend on the contract. **[checked]** |
| B6 | One data-access tool and one migration owner, as the project decides. |
| B7 | One exception per file, `<reason>.exception.ts`, in the lib's `errors/` folder. **[checked: suffix]** |
| B8 | Request and response shapes are DTOs, one per file, `<thing>.dto.ts`, in `dtos/<area>/`; responses are shaped by a `*.transformer.ts`. **[checked: suffix and area folder]** |
| B9 | File names are kebab-case with a role suffix: `.controller.ts .service.ts .dto.ts .guard.ts .module.ts .exception.ts .transformer.ts .interceptor.ts .processor.ts .message.ts .command.ts .policy.ts .spec.ts .fakes.ts`. **[checked for controllers, dtos, guards, interceptors, transformer, errors]** |
| B10 | Keep authentication in its own app if the project has one; shared sign-in rules live in a core library. |
| B11 | Background work: queue names and job contracts in a queues lib; the code that runs a job in the worker app; timed jobs in the scheduler app; uploads in a file-services app. |
| B12 | Settings come from `config/` (typed, read from environment variables); no `process.env` outside it (a small reader in `config/` serves code that runs before the settings are loaded). **[checked]** |
| B13 | Tests: `*.spec.ts` beside the code; API tests in `tests/api`; end-to-end in `tests/e2e`; permission checks in `tests/rbac` if the project has them. |
| B14 | **A new module gets a new library**, listed in a layer; do not add its code to an older library. |
| B15 | **Controllers are grouped by module** (`controllers/<module>/<name>.controller.ts`) once an app has more than one module or more than three controllers. **[checked]** |

## Decision table: where does it go?

| I am adding… | Put it in… |
|---|---|
| A page address (URL) | `<frontend>/src/app/<route group>/<menu group>/<page>/page.tsx`, thin, and its value in `ROUTES` in `src/constants/addressMap.ts` (F18) |
| A link, button or redirect to a page | `ROUTES.<name>`; never a typed address (F18) |
| A renamed page address | A row in `LEGACY_ADDRESSES` (redirects with 308) and one test for the row (F18) |
| A whole screen | `features/<f>/components/<Thing>Page/` |
| A part of one feature's screen | `features/<f>/components/<Name>/` |
| A basic piece used everywhere | `src/components/<area>/<Name>/` |
| A call to the server | `features/<f>/services/<thing>.service.ts` |
| A load or save hook | `features/<f>/hooks/useThing.ts` |
| A form's rules | `features/<f>/schemas/thingSchema.ts` |
| A TypeScript shape | `features/<f>/types/thing.types.ts` |
| A new program (API, worker, scheduler, gateway, command tool) | `new_item.py app <name> --kind ...` -> `apps/<name>/src/main.ts`, `module.ts`, folders for its kind |
| A new API endpoint | `apps/<app>/src/controllers/<module>/<thing>.controller.ts` + DTO + one service call |
| A business rule | `libs/<domain>/src/services/<thing>.service.ts` |
| A database read or write | `libs/<domain>/src/repositories/<entity>/` |
| An error case | `libs/<domain>/src/errors/<reason>.exception.ts` |
| A new module | A new feature (front end) and a new library in a layer (back end) |

## Checks before finishing

1. `npm run lint` in both folders (it runs the structure check) shows 0 violations; a known finding is in `structure-allowlist.json` with an owner and a reason, never silent.
2. Every new component folder has `index.ts`.
3. No import goes upward (G3) and no client code imports a feature's internal file (F7).
4. If the project builds server pages, run its build after a change to imports.
