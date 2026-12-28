# Structure rules: profile `nextjs-fastapi` (feature-based Next.js front end, Python FastAPI back end in apps and libs)

These are the rules the skill and the two checkers enforce. IDs: **G** general, **F** front end, **B** back end. A prompt, a skill or a person that creates files follows them exactly. Folder names (`frontend`, `backend`) come from `structure.profile.json`; the rules themselves are in `frontend/structure.config.json` and `backend/structure.config.json`. Which rule the checkers test is marked **[checked]**.

**Project shapes.** The same rules apply to a full-stack project, to a back-end and SDK project that has no front end yet, and to a project that adds its front end later. With no front end, ignore the F rules; `structure.profile.json` says `"frontend": null` and `new_item.py` refuses feature and component requests until `init_structure.py --frontend <folder>` is run. Root files (`Makefile` with `make check`, `scripts/check.sh`, `CLAUDE.md`, `.env.example`, `.dockerignore`) are made by `init_structure.py --scaffold-root`.

## General

| ID | Rule |
|---|---|
| G1 | **One thing, one place.** If a file has a home in the tables below, put it there. Do not invent a folder without asking. |
| G2 | **Check first.** Look whether the folder exists and follow its naming. Never overwrite, rename or delete an existing file unless asked. |
| G3 | **Dependencies run one way.** Front end: `app` → `features` → `components` / `lib`. Back end: `apps` → `libs`. A lower layer never imports a higher one. **[checked]** |
| G4 | **Never commit machine-made folders:** `node_modules`, `dist`, `.next`, `storybook-static`, `test-results`, caches, virtual environments, `*.tsbuildinfo`, `__pycache__`, `.venv`, `.env` (only `.env.example`). **[checked: the ignore files list them]** |
| G5 | **`.gitkeep` only in an empty folder;** delete it when the first file arrives. **[checked]** |
| G6 | If the project has a standard header block for source files, every file carries it (a separate check). |
| G7 | **Tests sit next to the code** (`*.test.tsx`, `test_*.py`); end-to-end and API tests live in the top-level `tests/` folder. |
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
| F12 | Every shared building block (`src/components/*`) has a Storybook story (or the project's equivalent). |
| F13 | **File names:** component `PascalCase.tsx`; hook `useThing.ts` or `<feature>.keys.ts`; service `thing.service.ts`; types `thing.types.ts`; schema `thingSchema.ts`. **[checked for hooks, types, schemas and services]** |
| F14 | No loose file in a feature root except `index.ts`; helpers go to `utils/` or `constants/`. **[checked]** |
| F15 | Test folders: unit tests beside the code or in `tests/unit`; browser journeys in `tests/e2e`; visual checks in `tests/visual`. |
| F16 | Route groups are by shell (for example public, signed-in), not by role. |
| F17 | Features are named by module, not by role. A piece shared by several modules lives in the feature that owns it and is exported through its `index.ts`. |
| F18 | **The address (URL) of a page follows the menu and is written in one place.** Menu group, then page, then action or record, in lower case with no dash (for example `/users`, `/users/usermanagement`, `/users/usermanagement/new`, `/users/usermanagement/<id>/edit`). Every page address is a value of `ROUTES` in `src/constants/addressMap.ts`; links, buttons, redirects and menu items use `ROUTES`, never a typed address. A renamed address stays in `LEGACY_ADDRESSES` in the same file and redirects with HTTP 308, with one test for each row. API paths are not page addresses. **[checked when `routeMap` is set in the front-end configuration: a typed address of a guarded prefix outside the address map]** |
| F20 | A screen with a mock-up is compared with it and has a story (`@hf` in each page header, the screen in `tests/ux/hf-screens.ux.ts`, a story that uses its component). Same rule as in `nextjs-nestjs.md`. **[checked]** |

## Back end (Python, FastAPI)

The back end is a Python project with two top-level packages: `apps/` (what runs) and `libs/` (the business knowledge). Import them as `apps.<app>` and `libs.<lib>`; the back-end folder is the source root. Names of folders and files are `lower_snake_case`.

| ID | Rule |
|---|---|
| B1 | `apps/` holds what runs (an API, a worker, a scheduler, a command tool). Each app has `__init__.py`, `main.py` (with `create_app()` or the worker entry) and the folders it needs among `routers dependencies schemas presenters middleware tasks commands utils constants enums`. |
| B2 | `libs/` holds the business knowledge several apps share. Each lib is a package with `__init__.py` (its public door, with `__all__`) and the folders it needs among `services repositories models errors ports policies enums`. **[checked]** |
| B3 | **Direction of imports:** `apps` import `libs`; a lib never imports an app and an app never imports another app (share code through a lib). Libraries are in layers (`layers` in `backend/structure.config.json`, lowest first); a lib imports only its own layer or a lower one; every library is listed in a layer; two libraries must not import each other (list a known exception in the allow-list). **[checked]** |
| B4 | Routers are thin: route, dependency (guard), schema validation, one service call; no repository and no database tool is imported. **[checked]** |
| B5 | Repositories are the only code that touches the database: one folder per entity with `contract.py` (a `Protocol`), `database.py` (the implementation) and `__init__.py`; services depend on the contract. The database tools (`sqlalchemy`, the drivers, `pgvector`) are imported only in `libs/database`, in `models/` and in `repositories/<entity>/database.py`. **[checked]** |
| B6 | One ORM (SQLAlchemy 2, async) and one migration owner (Alembic, folder `migrations/` at the back-end root). A model lives in the lib that owns the table (`models/<entity>_model.py`); the migration environment imports them through `libs/database`. Hand-written SQL only inside a migration. |
| B7 | One exception per file, `<reason>_exception.py`, in the lib's `errors/` folder, extending the base exception in `libs/common`. **[checked: suffix]** |
| B8 | Request and response shapes are Pydantic schemas, one per file, `<thing>_schema.py`, in the app's `schemas/<area>/`, never directly in `schemas/`; a response is shaped by a `*_presenter.py` so that secrets (a password or key hash, a face template) never leave the server. **[checked: suffix and area folder]** |
| B9 | **File names are `snake_case` with a role suffix:** `_router.py _service.py _schema.py _dependency.py _middleware.py _presenter.py _exception.py _port.py _policy.py _model.py _task.py _command.py _util.py`; tests `test_*.py`; test stand-ins `*_fakes.py`. **[checked for the folders in `suffixes`]** |
| B10 | Keep each kind of caller on its own app with its own sign-in: for example a device-facing API (key based) and an administrator API (user, password, second factor). Shared sign-in rules live in a lib in the top layer. |
| B11 | Background work: queue names and job contracts in a queues lib; the code that runs a job in the worker app (`tasks/`); timed jobs in the scheduler app; command-line tasks (seed data, first administrator) in a command app (`commands/`). |
| B12 | Settings come from `config/` (typed, read from environment variables, for example with pydantic-settings); no `os.environ` or `os.getenv` outside `config/`. **[checked]** |
| B13 | Tests: `test_*.py` beside the code; API tests in `tests/api`; end-to-end in `tests/e2e`; security in `tests/security`; load in `tests/load`; quality against a labelled set in `tests/accuracy` if the project has a model or an extraction pipeline (recognition, OCR, parsing, classification). |
| B14 | **A new module gets a new library**, listed in a layer; do not add its code to an older library. |
| B15 | **Routers are grouped by module** (`routers/<module>/<name>_router.py`) once an app has more than one module or more than three routers. **[checked]** |
| B16 | **Runtimes are isolated.** A heavy or swappable runtime is imported only inside its own runtime library, behind a port, so that tests use a fake and blocking work runs in one bounded thread pool. Which libraries and modules count is data: `runtimes` in `structure.config.json` (each entry names the library and the modules only it may import). Presets in `profiles/runtimes.json`: `vision` (`ml_runtime`: `onnxruntime`, `cv2`), `documents` (`document_runtime`: PDF and OCR tools) and `llm` (`llm_runtime`: model-provider clients). A project picks them with `init_structure.py --runtime` and may add its own. With no runtime named the rule is off. **[checked]** |
| B17 | **A library's `__init__.py` is its public door.** Code outside a lib imports it as `libs.<lib>`, never `libs.<lib>.<file>`. **[checked]** |
| B18 | **Runtime back-ends are swappable behind one port.** Inside a runtime library each family of back-ends (a model, an OCR engine, an LLM provider) has a `ports/` contract, one file per back-end and a `factory.py` that picks the back-end from `config/`. Callers never name a back-end. Quality gates and provider failures return coded errors, not a bare 500. |
| B19 | **Slow or heavy work is a job, not a request.** Anything that can take more than a moment (OCR, extraction, a model or LLM call, a large file, a bulk import, a report) is queued: the request validates, stores what it needs, returns a job id, and the worker app runs it (`tasks/`). Status and result are read through a status endpoint or a callback. Each stage of a multi-stage pipeline is one step with its own input, output and error, so a failed stage can be retried alone. |
| B20 | **Uploaded files are handled in one place.** A storage library owns upload, size and type checks (by content, not by name), virus or malformed-file handling, streaming to storage, and retention. Files never sit inside an app folder or the repository; the database holds a reference, not the bytes. Limits come from `config/`. |
| G10 | **One gate, one guide.** `make check` at the root runs every check; a short `CLAUDE.md` at the root and in each side gives the service map, commands and gotchas. |
| G11 | **No secrets in images or repositories.** `.env` is not copied into a container (`.dockerignore`); no password or connection string in source. **[checked: G4, B12]** |

## Decision table: where does it go?

| I am adding… | Put it in… |
|---|---|
| A page address (URL) | `<frontend>/src/app/<route group>/<menu group>/<page>/page.tsx`, thin, and its value in `ROUTES` in `src/constants/addressMap.ts` (F18) |
| A link, button or redirect to a page | `ROUTES.<name>`; never a typed address (F18) |
| A whole screen | `features/<f>/components/<Thing>Page/` |
| A part of one feature's screen | `features/<f>/components/<Name>/` |
| A basic piece used everywhere | `src/components/<area>/<Name>/` |
| A call to the server | `features/<f>/services/<thing>.service.ts` |
| A load or save hook | `features/<f>/hooks/useThing.ts` |
| A form's rules | `features/<f>/schemas/thingSchema.ts` |
| A new API endpoint | `apps/<app>/routers/<module>/<thing>_router.py` + schema + one service call |
| A request or response shape | `apps/<app>/schemas/<area>/<thing>_schema.py` (+ a presenter for a response) |
| A guard (sign-in, key, role) | `apps/<app>/dependencies/<thing>_dependency.py` |
| A business rule | `libs/<domain>/services/<thing>_service.py` |
| A database read or write | `libs/<domain>/repositories/<entity>/` (contract, database, door) |
| A table | `libs/<domain>/models/<entity>_model.py` and an Alembic migration in `migrations/` |
| An error case | `libs/<domain>/errors/<reason>_exception.py` |
| A model, image, PDF, OCR or LLM step | the project's runtime library (`libs/ml_runtime`, `libs/document_runtime`, `libs/llm_runtime`) behind a port; callers use the port |
| An uploaded file | the storage library: checks, streaming, reference in the database (B20) |
| A slow pipeline stage | one step in the pipeline library, run by the worker app (B19) |
| A background job | contract in `libs/queues`; runner in `apps/worker/tasks/<name>_task.py` |
| A command-line task | `apps/<command app>/commands/<name>_command.py` |
| A new setting | `backend/config/<area>.py` and `.env.example` |
| A new module | A new feature (front end) and a new library in a layer (back end) |

## Checks before finishing

1. `npm run lint` in the front end and `make lint-structure` in the back end show 0 violations; a known finding is in `structure-allowlist.json` with an owner and a reason, never silent.
2. Every new library has `__init__.py`; every new component folder has `index.ts`.
3. No import goes upward (G3), no code reaches into another library or feature (B17, F7).
4. Type check, lint and tests pass; if the project builds server pages, run its build after a change to imports.
