# Front-end structure (Next.js App Router) — reusable for any project (v0.4)

Version 0.2 · 26 Nov 2026 · decisions confirmed by Saurabh (v0.1 is in `archive/`). Written from the front end that was built for the first module of this project and from the team's repository overview (`frontend-overview 1.md`, 25 Nov 2026). Items marked **[S]** are Deepmindz suggestions that become rules when this document is accepted.

**Version 0.4 · 28 Nov 2026 (R18; v0.3 is kept unchanged; changes in Appendix C). Version 0.3 · 28 Nov 2026 (release R16, sprint S31).** Adds the component-folder rules, the route groups and the feature anatomy agreed with the team on 28 Nov 2026, from `ProjectStructure/28-Nov-2026/IPL_AMS_Project-Structure-v0.4` (rule IDs F, B and G are from its Section 0). v0.2 is kept unchanged. The changes are listed in Appendix B. Status of the code: `features/auth` follows the new rules (PS-10, S31); `users`, `roles`, `permissions`, `components/layout` and `components/ams` follow in S32.

[TOC]

**Decisions confirmed by Saurabh on 26 Nov 2026 (v0.2):** (1) Prisma is kept; Knex and Objection are not used. (2) **Jest is the unit-test runner of the back end; Vitest is the unit-test runner of the front end.** Each part of the project uses the runner that fits its toolchain (section on test tools). (3) The sign-in route names of the front end are adopted. (4) In the starter guide, Knex and the other differences listed in Appendix A are not followed.

## 1. Principles

1. **Pages are thin.** A file in `src/app` only picks a route, a layout and one feature component. Screens, hooks, calls and validation live in `src/features/<feature>/`.
2. **Server data through TanStack Query; no mock stores for real data.** Each call is a service function, wrapped by a hook that owns the query key. Zustand is only for small client state (the session, a UI flag).
3. **Forms with React Hook Form and Zod**; the Zod schema is the same rule set the server enforces, and the server is the authority.
4. **One design system, wrapped.** The government design system (UX4G) components are wrapped once in `src/components/ui`; brand colours, spacing and type come from design tokens; no new global CSS and no second modal or tab component.
5. **Small files.** Component 200 lines, function 30 lines, 4 parameters (props 7) [S].
6. **Vitest is the unit-test runner of the front end; Jest is the runner of the back end** (see "Test tools: what is used where" in section 8). Playwright for visual and journey tests.
7. **No secret and no token in the browser's storage.** The refresh token is an HTTP-only same-site cookie; the cookie only guides routing, the API authorises every call.

## 2. Top level

```text
frontend/
├── src/                    the application (section 3)
├── tokens/                 brand.json (source of colours, spacing, type) and mapping.ts
├── stories/                Storybook stories, one folder per area
├── tests/                  unit/, visual/, e2e/ (section 8)
├── scripts/                build-tokens.ts, check-headers.mjs
├── public/                 static files
├── .storybook/  .husky/  .github/  .nvmrc (Node 22)
├── next.config.ts  vitest.config.mts  playwright.config.ts  eslint.config.mjs  commitlint.config.ts
└── .env.example            NEXT_PUBLIC_API_BASE_URL and friends (typed in src/lib/env.ts)
```

## 3. `src/`

```text
src/
├── proxy.ts                request proxy: reads the session cookie, applies the route policy, redirects
├── app/
│   ├── layout.tsx          root layout: design-system styles, theme and query providers
│   ├── (public)/           pages that need no session: login and the sign-in family (section 4)
│   ├── (admin)/            pages of the Administrator inside the shell: sidebar, top bar, company and year in the header (was named (dashboard) in v0.2; the code uses (admin))
│   ├── (workspace)/        pages of the business users (Initiator, processors, approvers, finance …); added with the first business screen [S]
│   └── api/                only a development stand-in endpoint, removed before UAT; never real authentication
├── features/<feature>/
│   ├── components/<Name>/  one PascalCase folder per component: Name.tsx + index.ts (+ Name.test.tsx, Name.types.ts when needed); a whole screen is <Thing>Page, a URL-reading wrapper <Thing>Route
│   ├── hooks/              one hook per query or mutation; a keys file (`<feature>.keys.ts`)
│   ├── services/           the API calls (axios through src/lib/api-client)
│   ├── schemas/            Zod schemas
│   ├── types/              types of the feature
│   ├── utils/              small pure helpers of the feature (no loose files in the feature root)
│   ├── constants/          fixed values of the feature
│   ├── store/              only when the feature has real client-only state (Zustand)
│   └── index.ts            the public exports; other features import only from here
├── components/
│   ├── ui/                 wrappers of the design-system components (Button, Input, Select, Modal, Tabs, Switch, Badge)
│   ├── ams/                shared project components built on ui/ (StatusBadge, ReasonDialog, NoAccess) [name: the project's short name]
│   └── layout/             shell, side menu, top bar, breadcrumbs
├── lib/                    api-client (interceptors, refresh on 401), env (typed), errors, queryClient, token helpers, utils
├── providers/              theme and query providers
├── store/                  session.store.ts (client state only)
├── constants/              routes (names and access rules used by the proxy), config
├── styles/                 tokens output and the few global styles
└── types/                  shared types
```

Rules: a feature never imports another feature's internals (a piece shared by several business modules lives in the feature that owns it and is exported through its `index.ts`, rule F17); shared pieces move to `components/` or `lib/`; a component does not call axios, it uses a hook.

### 3a. Component folders and naming (v0.3)

- **One folder per component** (rule F2): `components/ConfirmDialog/ConfirmDialog.tsx` and `index.ts` (`export * from './ConfirmDialog'`). Importers use the folder name, so a folder can grow without changing any import.
- **Names:** a whole screen is `<Thing>Page`; a wrapper that reads URL parameters and renders a page is `<Thing>Route`; nothing else uses these suffixes (rule F3). Kebab-case folders such as `set-password/` are only for URLs inside `src/app/` (rule F4).
- **Where a component goes** (rule F5): used by one feature, in `features/<feature>/components/`; used by two or more features, in `src/components/` (`ui` basic pieces, `layout` the frame, `ams` project-specific shared pieces).
- **File naming** (rule F13): component `PascalCase.tsx`; hook `useThing.ts`; service `thing.service.ts`; types `thing.types.ts`; schema `thingSchema.ts`; keys `thing.keys.ts`.
- **No loose files in a feature root** (rule F14): helpers go to `utils/` or `constants/`; the only file at the root is `index.ts`.
- **Public door and server pages (rule F7 and its exception):** other features and client code import a feature through its `index.ts`. A page in `src/app` is a server component: it imports the component folder it renders (`@/features/<f>/components/<Name>`), never the door, because the door also exports client hooks and Next.js refuses that (found in R16 S32, run 1 of the exit run).
- **Features are named by module, not by role** (rule F17): `proposals` serves Initiator, processors and approvers alike.

## 4. Routes and the route policy

- `src/constants/routes.ts` lists every route with its access rule (public, signed in, role). `proxy.ts` reads it; the API still authorises every call.
- Public sign-in family (the names the team already built, adopted): `/login`, `/signing-in` (waiting for single sign-on), `/forgot-password`, `/set-password` (reset link), `/choose-password` (temporary password), `/choose-work` (company and financial year), `/no-company-access`. Added [S]: `/session-ended`, `/signed-out`. States of a screen (error, locked, link sent, link expired) are states of its page, not extra routes.
- The shell group has one URL per feature area (`/dashboard`, `/users`, `/users/new`, `/users/import`, `/users/[code]`, `/roles`, `/permissions`, `/master-data` …); the section menu is built from the routes file.

## 5. Data flow

`component → hook (TanStack Query) → service → api-client → API`. The api-client adds the access token, reads the failure body `{ error: { code, message, fields[] } }` into a typed error, and on `401 SESSION_ENDED` clears local data and shows the session-ended page. Query keys are built in the feature's keys file so a mutation can refresh the right lists. A rights check on the screen only hides a button; the server decides.

## 6. Design system and tokens

- `npm run tokens:build` turns `tokens/brand.json` into the style variables; Storybook shows them; the visual test compares them.
- Tailwind (`tw:` prefix) only for layout gaps; no colours, no custom components in Tailwind.
- No inline `style={{}}`, no CSS modules for new work, no new global file; a new look is a token change.
- Every component in `ui/` and `ams/` has a story with the accessibility add-on; every control has a label; an error is shown in words and an icon, not colour alone.

## 7. Session handling in the browser

An idle timer shows the warning before the time-out and calls the keep-alive on "Stay signed in"; sign-out in one tab signs out the others (browser channel) [S]; after sign-out no protected page is shown from the cache; the company and year come from the session, never typed into a request.

## 8. Tests

| Kind | Tool | Where | Notes |
|---|---|---|---|
| Unit: components, hooks, services | Vitest + Testing Library | `tests/unit/...` mirrors `src/` | a mock server for the API |
| Stories | Vitest (storybook project) | `stories/` | one story per state; accessibility checked |
| Visual (design tokens) | Playwright against the built Storybook | `tests/visual/` | `npx playwright test` |
| Story journeys | Playwright, `E2E=1`, real API and web build | `tests/e2e/<story>.spec.ts` | one test per acceptance criterion; screenshots `TC-<id>_<step>.png` |
| Workflow journeys `WF-<id>` | Playwright | `tests/e2e/workflows/` | one per workflow, start to end |
| Integration journeys `IT-<from>-<to>` | Playwright | `tests/e2e/integration/` | across modules |

Lessons: the framework keeps visited pages hidden in the page, so use `.filter({ visible: true })` for labels and test ids; pick unused employee codes or names for data a journey creates; set `E2E_SHOTS` and `RBAC_OUT` so output goes where the sprint keeps it. A test is never an empty body: use `it.todo` or `test.fixme` with a reason.

### Test tools: what is used where

| Part | Unit-test runner | Why |
|---|---|---|
| **Front end (Next.js, React)** | **Vitest** with Testing Library | One tool for components, hooks, services and the Storybook stories (the `storybook` project); it shares the TypeScript and path set-up of the app |
| **Back end (NestJS)** | **Jest** | It is the NestJS standard; see the back-end structure |
| Journeys, visual tests | Playwright | Always against the built Storybook (visual) or the real API and web build (journeys) |

Rule: one unit-test runner per part. The starter front-end repository had Jest and Vitest both configured; the front end keeps **Vitest only**, and Jest stays in the back end.

## 9. Quality gates

`npm run lint` (ESLint and the header check), `npm run typecheck`, `npm test` (unit), `npm run test:stories`, `npm run test:visual`, `npm run build`; husky runs lint and commit-message checks; every file has the standard header and trace tags.

## 10. New feature checklist

1. `src/features/<feature>/` with `components/<Name>/` (one folder per component), hooks, services, schemas, types, `utils/` and `constants/` when needed, `index.ts`.
2. A route file in `src/app/(dashboard)/` (or `(public)/`) that renders one feature component; the route and its access rule in `routes.ts`.
3. Hooks with a keys file; no mock data in production code.
4. Stories for each new component; unit tests per hook and component; a journey per acceptance criterion.
5. Header and tags on every file; files under 200 lines.

## Appendix A — Differences from the starter repository overview (25 Nov 2026)

| Starter overview says | This structure | Why |
|---|---|---|
| Users and master data use fixtures and a local Zustand store; a full reload restores them | Services and TanStack Query hooks against the real API | A real system; the alignment list items 1 and 7 |
| Demo sign-in through a local `POST /api/auth/login`; session saved in the browser | Real sign-in through the Auth API; refresh token in an HTTP-only cookie; the demo endpoint is removed before UAT | HLD §11.2; alignment list item 2 |
| `npm test` runs Jest; Jest and Vitest are both configured | **Vitest only in the front end** (Jest stays in the back end) | One runner per part; confirmed 26 Nov 2026 |
| Group `(dashboard)` for the admin shell | The same name, shared by every role [S] | Other roles need the same shell |
| User import updates existing employee codes (in memory) | Import creates users only; update from file is a change request | Scope of the first release |
| Custom CSS files (`ams.css` and others) and own Modal and Tabs | Design-system wrappers and tokens | Alignment list items 3 to 5 |
| Login routes `/login`, `/signing-in`, `/choose-work`, `/forgot-password`, `/set-password`, `/choose-password`, `/no-company-access` | Adopted; `/session-ended` and `/signed-out` added | The names already match the screens |

## Appendix B — Changes from v0.2 (28 Nov 2026)

| v0.2 says | v0.3 says | Why |
|---|---|---|
| Components are files in `features/<feature>/components/` | One PascalCase folder per component with `index.ts` (rule F2); `<Thing>Page` and `<Thing>Route` names (rule F3) | The team's frontend guide; easy search and room to grow |
| Feature anatomy: components, hooks, services, schemas, types, `index.ts` | Adds `utils/`, `constants/`, optional `store/`; no loose files in the feature root (rules F6, F14) | `landing.map.ts` and `rememberChoices.ts` sat loose in `features/auth` |
| Route group `(dashboard)` | `(admin)` for the Administrator (what the code uses) and `(workspace)` for business users (rule F16) | The roles need different shells; the name now matches the code |
| A shared piece may be used by any feature | Features are named by module, shared business pieces are owned by one feature and exported through its `index.ts` (rule F17) | Proposal viewer and approval path are shared by several roles |
| Stories are in `stories/` | Unchanged; every shared piece has a story (rule F12) | — |
| No CSS modules for new work | Unchanged; styling is Tailwind and tokens (rule F11) | — |

## Appendix C — Changes from v0.3 (R18, 28 Nov 2026)

| v0.3 says | v0.4 says | Why |
|---|---|---|
| A component does not call axios; it uses a hook (text only) | The structure check fails a component or a page that imports the HTTP client (rule F8) | Found by the conformance review |
| Pure helpers are not described | `utils/` holds helpers that are not a server call; `services/` holds `*.service.ts` only (rule F13); no CSS modules (rule F11) | `users-import` kept five helpers in `services/` |
| A shared piece may import what it needs | A shared piece imports no feature; the shell receives the company box through `ShellSlots` from the admin layout (rule G3) | `CompanySwitcher` and `providers` imported features |
| Lookups were exported by the feature that owned them | A feature `directory` holds the read-only lists several features use (roles, departments, designations, companies) | `users` and `roles` imported each other |
| Server pages and doors | A page in `src/app` imports the component folder it renders, not the door (exception to F7) | The Next.js build failed in R16 S32 |
