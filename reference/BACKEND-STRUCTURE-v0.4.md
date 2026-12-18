# Back-end structure (NestJS monorepo) — reusable for any project (v0.4)

Version 0.2 · 26 Nov 2026 · decisions confirmed by Saurabh (v0.1 is in `archive/`). Written from the back end that was built for the first module of this project and from the team's starter guide (`Backend_Structure.md`, 25 Nov 2026). It says where every kind of file goes and why, so that the next project, or the next module of this one, starts from the same shape. Items marked **[S]** are Deepmindz suggestions that become rules when this document is accepted.

**Version 0.4 · 28 Nov 2026 (R18; v0.3 is kept unchanged; changes in Appendix C). Version 0.3 · 28 Nov 2026 (release R16, sprint S31).** Adds the import layers, the rule that a new module gets a new library, the grouping of controllers by module and the planned libraries, from `ProjectStructure/28-Nov-2026/IPL_AMS_Project-Structure-v0.4` (rule IDs F, B and G are from its Section 0). v0.2 is kept unchanged. The changes are listed in Appendix B. Nothing in the code has moved yet; the controller grouping is done in S33 (PS-30).

[TOC]

**Decisions confirmed by Saurabh on 26 Nov 2026 (v0.2):** (1) Prisma is kept; Knex and Objection are not used. (2) **Jest is the unit-test runner of the back end; Vitest is the unit-test runner of the front end.** Each part of the project uses the runner that fits its toolchain (section on test tools). (3) The sign-in route names of the front end are adopted. (4) In the starter guide, Knex and the other differences listed in Appendix A are not followed.

## 1. Principles

1. **`apps/` are thin, `libs/` are heavy.** An app is something you can run (an HTTP API, a worker, a scheduler, a command-line tool). It handles transport (routes, validation, guards, response shape). Business rules, data access and integrations live in `libs/` and are imported by apps.
2. **One data-access tool: Prisma.** One `schema.prisma`, Prisma Migrate for every change. **Knex and Objection are not used**, and a hygiene test fails the build if either returns.
3. **Contract and implementation.** A repository has a `contract.ts` (the interface other code depends on) and a `database.ts` (the Prisma implementation). Services depend on the contract.
4. **Ports for neighbours that are not built yet.** When a module needs something that belongs to a later module, it calls a small interface (a *port*) and a stand-in answers until the real module exists. Stand-ins are recorded (section 9).
5. **Small files.** Class 250 lines, method 30 lines, 4 parameters, nesting 3 (Coding and Documentation Standard §2). Split into read and write services, mappers and validators early.
6. **Every file traces to a requirement.** Header and tags as in the Coding and Documentation Standard, so any line can be traced to a story, a sub-task and a test.

## 2. Top level

```text
backend/
├── apps/                  deployable processes (section 3)
├── libs/                  shared code: platform and domain libraries (section 4)
├── prisma/                schema.prisma and migrations/ (section 5)
├── config/                typed configuration read from the environment (section 6)
├── tests/                 pytest API and access tests, end-to-end, repository hygiene (section 10)
├── scripts/               check-headers.js and other CI helpers
├── resources/             language files, logos, e-mail assets
├── storage/               local file storage for development only
├── docs/                  pseudo-copy log written by the /prd step
├── nest-cli.json          the monorepo map: every app and its tsconfig
├── tsconfig.json          path aliases: @libs/<lib>, @config
├── prisma.config.ts       Prisma 7 configuration
├── docker-compose.yml     PostgreSQL and Redis for development
├── dockerfile             production image (today it builds the main API; [S] one image per app with the app name as a build argument)
├── .env.example           every variable with a safe example value (never real secrets)
└── eslint.config.mjs, .prettierrc, package.json
```

## 3. `apps/` — deployables

```text
apps/
├── <main>-apis/           the main REST API (the blueprint below)
├── auth-apis/             sign-in, tokens, password reset, sessions (see rule in section 7)
├── background-worker/     queue consumers: e-mail, imports, synchronisation, notifications
├── scheduler-job/         timed jobs: reminders, escalation, clean-up
├── control-panel/         command-line tasks: seed:roles, seed:admin, seed:masters
└── file-services/         upload, download, signed links, storage
```

### Blueprint of a REST API app

```text
apps/<name>-apis/
├── tsconfig.app.json
├── test/                  end-to-end tests of this app (Nest test module)
└── src/
    ├── main.ts            bootstrap: port, global filter, interceptors, pipes, OpenAPI (dev and UAT only)
    ├── module.ts          wires controllers, services and library modules
    ├── controllers/       routes only: route, guards, one service call, the response wrapper; once the app serves more than one module, one folder per module: `controllers/<module>/<thing>.controller.ts` (rule B15)
    ├── dtos/<area>/       request and response shapes with validation (class-validator)
    ├── services/          use cases that join domain services; no queries here
    ├── transformer/       domain object to response shape (never leak internal columns)
    ├── mappings/          input mapping when a use case needs it [S]
    ├── interceptors/      logging, idempotency key, response timing
    ├── enums/  interfaces/  constants/  utils/    app-level only
    └── guards/            only when a guard is specific to this app; shared guards live in libs/core
```

Rules: a controller is thin (no query, no business rule); every write call takes an idempotency key (an interceptor in the app); every protected route carries a permission decorator; the response is `{ data, meta? }` and every failure is `{ error: { code, message, fields[] } }`.

### The other apps

| App | What it holds |
|---|---|
| `background-worker` | `processors/` (one per queue), `jobs/` (job declarations), `mailMessages/` (e-mail templates and composers) |
| `scheduler-job` | `tasks/` (one class per timed job); runs as a container with a scheduler, not a serverless file, unless the hosting says otherwise |
| `control-panel` | `commands/` (seed and repair commands), `test/` |
| `file-services` | upload with type and size checks, private storage, signed links through the API after a permission check |

## 4. `libs/` — shared code

```text
libs/
├── common/               errors (typed exceptions with HTTP and error code), filters, pipes, decorators, pagination, response bodies, utils
├── core/                 auth (tokens, sessions, JwtAuthGuard, SessionUser), authorization (permission guard, company guard, data scope), redis helpers
├── database/             PrismaService, client extension (tenant filter, audit columns), repository bases
├── infrastructure/       cache, mail provider, storage: contract plus implementation
├── mailman/              the one mail service apps use (section 8)
├── queues/               queue names, job contracts, processors
├── dmz/                  REST bootstrap helpers, console runner, base controllers
├── audit/                AuditService: who, what, when, before and after, reason
├── organisation/         companies, departments, designations, user-company-role rows [domain, project-specific name]
├── roles-and-permissions/  roles, permission matrix, matrix versions
├── users/                users, one-time passwords, ports to later modules
└── settings/             system settings (contact details, time-outs) [S: add when the first setting is needed]
```

### Inside a domain library

```text
libs/<domain>/src/
├── index.ts              the public exports (import from here only)
├── module.ts             Nest module: providers and exports
├── repositories/<entity>/  contract.ts (interface) · database.ts (Prisma) · <entity>.repository.spec.ts
├── services/             use-case services (query, command, lifecycle: split to stay under 250 lines)
├── errors/               one exception per business failure, with HTTP status and error code
├── ports/                interfaces to later modules and their stand-ins (*.port.ts, *.stand-in.ts)
├── enums/  interfaces/  policies/
```

Rules: apps import a library only through its `index.ts`; a library never imports an app; platform libraries (`common`, `core`, `database`, `infrastructure`) never import domain libraries; models are generated by Prisma, there is no hand-written models folder.

### Layers and planned libraries (v0.3, corrected 28 Nov 2026)

Import direction (rule B3): **apps → application core → domain → technical → base**. A library imports only from its own layer or a lower one; a library never imports an app. **Correction:** the first text of v0.3 put `core` and `organisation` in a "shared" layer below the domain; the structure checker built in R16 S33 showed that the code is different (`core` uses `users`, `roles-and-permissions` and `organisation`). The layers below are those of `backend/structure.config.json`.

| Layer | Libraries today | Planned (created only when the module's first story is built, rule G5) |
|---|---|---|
| application core | `core` (sign-in, authorization), `security` | - |
| domain | `organisation`, `users`, `roles-and-permissions` | `masters`, `workflow`, `documents`, `signature`, `notifications`, `proposals`, `approvals`, `finance`, `awi`, `delegation`, `reports` |
| technical | `database`, `infrastructure`, `mailman`, `queues`, `settings`, `audit`, `dmz`, `integrations` | - |
| base | `common` | - |

Known exceptions (listed in `structure-allowlist.json`): `organisation` and `users` import each other; `core` and `security` import each other. Inside the domain layer: `proposals` first; `approvals`, `finance`, `awi` and `delegation` may import `proposals`; `reports` reads from the others through read-only repositories. **A new module gets a new library** (rule B14) and a place in a layer of `structure.config.json`; vendor, plant and purchase-group masters and the Excel import go in `masters`, not in `organisation`.

## 5. Data access: Prisma only

- `prisma/schema.prisma` is the single description of the database; every model and field has a comment in plain words.
- `prisma/migrations/` holds the migrations made by `prisma migrate`; never edit an applied migration.
- `libs/database` exposes `PrismaService` and a client extension that adds the company (tenant) filter and the audit columns to every query, so a repository cannot forget them.
- Repositories use the generated client; raw SQL only for a reason written beside it.
- No `knexfile.js`, no `database/` folder of Knex migrations, no Objection models.

## 6. Configuration and environments

- `config/` has one typed file per area (`app.ts`, `auth.ts`, `cache.ts`, `database.ts`, `http.ts`, `mail.ts`, `storage.ts`) and `env.validation.ts` that stops the app at start when a value is missing or wrong.
- One `APP_ENV` value selects the stage. Map the hosting stages to the names the team uses (for example Dev, UAT, Prod); do not keep a different `.env` file per stage in the repository, only `.env.example`. Secrets come from the secrets store, never from the repository or the image.

## 7. Authentication app: separate or a module?

Rule [S]: make `auth-apis` its own app when (a) the identity provider needs a public callback address, (b) sign-in must scale or be locked down differently from the business API, or (c) the architecture document names it. Otherwise keep authentication as a module of the main API. Either way the guards and the token and session code live in `libs/core/auth` so every app checks tokens the same way, and `libs/users` holds the user data.

Blueprint of `auth-apis`: `controllers/auth.controller.ts` (sign-in, SSO start and callback, refresh, sign-out), `controllers/password.controller.ts` (forgot, reset, change temporary password), `dtos/`, `services/` (local sign-in, SSO sign-in, session, password reset), `transformer/` (never return a hash), `enums/auth-provider.enum.ts` (LOCAL, SSO), its own `main.ts` and port.

## 8. Mail, queues and jobs

- `libs/mailman` has one `send` method and transports chosen by configuration: Amazon SES, an SMTP relay, and a **log transport** for development and tests that never talks to a server.
- Mail is sent from a queue job, so a slow mail server never slows a user screen. E-mail text and composers live in `apps/background-worker/mailMessages/`; transports live in `libs/mailman`.
- `libs/queues` holds queue names and job contracts; processors live in the worker. Jobs retry with back-off; after the last try the failure is logged and alarmed.

## 9. Stand-ins

A stand-in is a temporary class that answers for a module that is not built (for example a mailer that logs, a workflow port that returns 0). Rules: the real class replaces it behind the same port; [S] the app **refuses to start in production** with a stand-in registered (not built yet: today a stand-in answers FAILED or does nothing outside development and test); every stand-in is listed in the module checklist with the integration test that removes it.

## 10. Tests

| Kind | Tool | Where |
|---|---|---|
| Unit and service | **Jest** (back end only) | beside the code: `*.spec.ts` |
| API contract and access (every route × every role) | pytest | `tests/api`, `tests/rbac` |
| End to end of an app | Jest with a Nest test module | `apps/<name>/test` |
| Journeys across screens | Playwright | in the front-end repository |
| Repository hygiene | Jest | `tests/repo-hygiene.spec.ts`: no banned dependency (Knex, Objection), aliases resolve |
| Header and trace tags | script | `scripts/check-headers.js` |

Every new route is added to the access pack (`tests/api/rbac_routes.py`) in the same change; a test fails if a route is missing.

### Test tools: what is used where

| Part | Unit-test runner | Why |
|---|---|---|
| **Back end (NestJS)** | **Jest** (with `ts-jest`) | It is the NestJS standard: the testing module, mocks and the generated specs all assume Jest; the controllers, services and repositories are plain Node code |
| Back end API and access tests | pytest | Calls the running API from outside, like a client; keeps the contract honest |
| Front end (Next.js, React) | **Vitest** (not Jest) | It reuses the Vite and TypeScript set-up, runs the Storybook stories as tests, and is fast; see the front-end structure |
| Journeys across screens | Playwright | In the front-end repository, against the real API |

Rule: one unit-test runner per part. Do not add Vitest to the back end or Jest to the front end.

## 11. Naming and aliases

Files are `kebab-case.type.ts` (`users-command.service.ts`, `duplicate-email.exception.ts`). Aliases: `@libs/<lib>` for a library, `@config` for configuration. One exported class per file. Tests carry the test-case ID in a tag.

## 12. Left out on purpose

PM2 process files (processes run as containers), serverless deployment files for scheduled jobs (a scheduler container is used), payment, location and tenant libraries that belong to other products, a hand-written models folder (Prisma generates the types).

## 13. Checklists

**New app:** copy the blueprint; add it to `nest-cli.json`, `dockerfile` build argument and `docker-compose`; add a health route that needs no token; add its routes to the access pack.
**New library:** `index.ts`, `module.ts`, contract plus database repository, errors, a spec for each repository; import it through its alias only.
**New module (business area):** a new domain library, its DTOs and controller in the app, its Prisma models and migration, its routes in the access pack, its stand-ins and ports registered.

## Appendix A — Differences from the starter guide (25 Nov 2026)

| Starter guide says | This structure | Why |
|---|---|---|
| Knex migrations, `knexfile.js`, Objection base model | Prisma and Prisma Migrate only | One tool; typed queries; decided in the architecture (DS-01) |
| PM2 ecosystem files; scheduler as serverless | Containers; a scheduler container | Hosting is container-based |
| `.env.dev`, `.env.qa`, `.env.stage` | `.env.example` and one `APP_ENV` | Secrets stay out of the repository |
| Guards inside each app | Shared guards in `libs/core` | Every app checks tokens the same way |
| Response `{ status, data, meta }` | `{ data, meta? }` and `{ error: { code, message, fields[] } }` | HTTP status already says success or failure |
| E-mail templates in the worker | Same: templates in the worker, transports in `libs/mailman` | Agreed with the guide |
| Libraries for payment, location, sample domain | Not used | Belong to other products |
| `auth-apis` copied from `sample-apis` | Same, with the rule in section 7 | Agreed with the guide and the architecture |

## Appendix B — Changes from v0.2 (28 Nov 2026)

| v0.2 says | v0.3 says | Why |
|---|---|---|
| Platform libraries never import domain libraries | Five named layers with a fixed order, and the order inside the domain layer (rule B3) | Business modules are coming; the rule must cover them |
| Controllers in one folder | Grouped by module once an app serves more than one (rule B15) | The list becomes long with each module |
| (not stated) | A new FRD module gets a new library (rule B14); planned library names listed | A named home for every module |
| Prisma only | Unchanged. Kysely is allowed later for a complex report query, only after the team agrees (rule B6) | The team's backend guide mentions Kysely |
| `auth-apis` and the main API | Unchanged: sign-in in `auth-apis`, everything else in the main API (rule B10) | The code works this way; the project `STRUCTURE.md` is updated to match |

## Appendix C — Changes from v0.3 (R18, 28 Nov 2026)

| v0.3 says | v0.4 says | Why |
|---|---|---|
| A library has `index.ts` and `module.ts` (text) | The structure check tests both; every library has `src/module.ts` (rule B2) | Four libraries used another name |
| A repository has a `contract.ts` and a `database.ts` | The folder holds `contract.ts`, `database.ts` and `index.ts`; no repository file sits directly in `repositories/` (rule B5) | Three folders lacked `index.ts` |
| Settings from `config/` | No `process.env` outside `config/`; `config/env.ts` serves code that runs before the settings load; both `main.ts` read the port and the CORS origin through `ConfigService` (rule B12); `npm run boot:check` starts both APIs in dev, test, uat and prod | Seven places read the environment directly |
| Controllers are thin | The check fails a controller that imports a repository or the database client (rule B4) | |
| DTOs in `dtos/<area>/` | The check fails a DTO directly in `dtos/` (rule B8); `auth-apis` DTOs moved | |
| One exception per file | Three files with 13 exceptions were split; `core/auth/errors/index.ts` is the barrel | |
| Library cycles allowed in a list | None: `MastersPort` lives in `organisation`, `RedisService` in `infrastructure` | |
