# Back-end structure (Python, FastAPI) — reusable for any project (v0.1)

Version 0.1 · 4 Dec 2026 · the Python counterpart of `BACKEND-STRUCTURE-v0.4` (NestJS). It says where every kind of file goes in a Python service and why, so the next project starts from the same shape. It is client-agnostic. The rules are those of the skill `create-project-structure`, profile `nextjs-fastapi` (rules B1 to B18, G1 to G11); the checker is `scripts/check_structure.py`. Where a rule is marked **[checked]** the checker fails the build when it is broken.

[TOC]

## 1. Principles

1. **Same idea as the NestJS back end:** `apps/` are the programs that run, `libs/` are the shared business knowledge, in layers. Only the names change (snake_case, `__init__.py`, Pydantic, SQLAlchemy).
2. **Dependencies run one way:** app → library; a library never imports an app; a lower layer never imports a higher one; no cycles. **[checked]**
3. **One public door per library:** callers import `libs.<lib>` (its `__init__.py`), never a file inside it. **[checked]**
4. **Thin routers, fat services:** a router validates, calls one service and returns; it never touches the database. **[checked]**
5. **Heavy or foreign tools sit behind a port:** the database, model runtimes, queues and caches are each owned by one library, with a fake for tests.
6. **A new module gets a new library** (and a layer); it does not grow an old one.

## 2. Top level

```text
backend/
├── apps/              programs that run (each has main.py)
├── libs/              shared code in layers
├── config/            typed settings read from the environment
├── migrations/        Alembic history
├── models/            large model files, fetched at build time, not committed
├── tests/             api/ · e2e/ · security/ · load/
├── scripts/           check_structure.py, header check, helpers
├── pyproject.toml     dependencies and tool settings, managed with uv
├── uv.lock            exact versions, committed; no requirements.txt
├── structure.config.json   layers, suffixes, ports of the checker
├── structure-allowlist.json known findings: owner and reason each
├── CLAUDE.md          commands and gotchas of this side
├── Makefile           lint-structure, test, run
└── Dockerfile
```

Never committed: `.venv`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `.env`, `models/*` files (G4). `.env` is never copied into an image (G11).

## 3. `apps/` — the programs

| App kind | What it is | Typical folders |
|---|---|---|
| **REST API** | FastAPI app | `main.py`, `routers/<module>/<name>_router.py`, `schemas/<area>/<name>_schema.py`, `presenters/`, `dependencies/`, `middleware/` |
| **Worker** | takes jobs off a queue | `main.py`, `handlers/<name>_handler.py` |
| **Scheduler** | jobs on a clock | `main.py`, `jobs/<name>_job.py` |
| **Control panel** | command-line tools (first data, first admin) | `main.py`, `commands/<name>_command.py` |

Rules: a file in `routers/` ends `_router.py`; schemas live in `schemas/<area>/` (B8); when an API serves several modules, routers are grouped `routers/<module>/` (B15); an app never imports another app (share through a library). **[checked]**

### Blueprint of a REST API app

```text
apps/<app>/
├── main.py                  creates FastAPI, mounts routers, middleware, lifespan
├── routers/<module>/        one *_router.py per resource; thin
├── schemas/<area>/         Pydantic request and response models (*_schema.py)
├── presenters/              turn a domain object into a response (*_presenter.py)
├── dependencies/            FastAPI Depends: current caller, session (*_dependency.py)
└── middleware/              request id, errors, timing (*_middleware.py)
```

## 4. `libs/` — shared code

```text
libs/<lib>/
├── __init__.py              the public door: the only thing others import
├── ports/                   what the lib needs from outside (Protocol classes, *_port.py)
├── services/                the rules (*_service.py)
├── repositories/<entity>/   contract.py · database.py · __init__.py   (B5)
├── models/                  SQLAlchemy tables (*_model.py)
├── errors/                  the lib's own errors (*_error.py)
└── tests/ or test_*.py      next to the code
```

### Layers (B3)

```text
base              common
technical         database · cache · queues · audit · observability · ml_runtime
domain            one library per business module
application core libraries that orchestrate several domain libraries (access, pipeline)
```

A library may import only the same layer (through its door, no cycles) or a lower one. Orchestration of several domain libraries belongs in the top layer, never in a router and never in a domain library.

## 5. Data access: SQLAlchemy 2 and Alembic

- Database packages (`sqlalchemy`, the driver) are imported only in `libs/database`, in `models/` and in `repositories/<entity>/database.py`. **[checked]**
- A repository folder holds `contract.py` (the Protocol), `database.py` (the SQLAlchemy version) and `__init__.py` (the door); there is no loose repository file. **[checked]** Tests use an in-memory fake of the contract.
- Table changes go through Alembic in `migrations/`; never edit the schema by hand.
- Multi-tenant systems: a tenant column on every table and one repository filter, with row-level security as the safety net.

## 6. Configuration

Typed settings (Pydantic Settings) in `config/`; the rest of the code reads settings through it, never `os.environ`. **[checked: B12]** `.env.example` lists every name with an empty value; real values come from the environment at run time.

## 7. Model and native-runtime libraries (machine learning)

- A model runtime (for example `onnxruntime`, `cv2`, a deep-learning framework) is imported only inside one library, `ml_runtime`, behind a port. **[checked: B16]**
- Inside it, each model family has a `ports/` contract, one file per back-end and a `factory.py` that picks the back-end from settings, so the rest of the code never names a back-end (B18).
- Heavy work runs in one bounded thread pool owned by that library so a slow input never blocks other requests; tests use a fake port.
- Model files are fetched at build time, not committed, and baked into the container when the system must start offline.

## 8. Queues, jobs and background work

A `queues` library owns the job queue behind a port; the worker app handles jobs; the scheduler app enqueues them on a clock. Job names live in one service so both sides agree.

## 9. Naming (B9)

Role suffix on the file name, snake_case: `_router`, `_schema`, `_presenter`, `_dependency`, `_middleware`, `_service`, `_port`, `_model`, `_handler`, `_job`, `_command`, `_error`. **[checked]** Libraries and apps are snake_case folders. Module codes from the requirements document appear in the module map, not in folder names.

## 10. Tests

| Kind | Where | Tool |
|---|---|---|
| Unit | next to the code, `test_*.py` | pytest |
| API | `tests/api/` | pytest + the FastAPI test client |
| End to end | `tests/e2e/` | pytest against a running stack |
| Security | `tests/security/` | pytest + the secure-coding baseline |
| Load | `tests/load/` | a load tool, results kept as numbers |

Tests are exempt from the import rules but must not hide a violation in the code they test.

## 11. Left out on purpose

A `utils/` dump folder; a `models.py` or `services.py` with everything; settings read from `os.environ` in random files; a repository that is also a service; a router that opens a database session; `requirements.txt` next to `pyproject.toml`; committed `.env` or model weights; a hard-coded connection string.

## 12. Checklists

**Adding a module:** new library in its layer (`new_item.py lib <name> --layer N`) → ports, services, repositories → routers in the right app under `routers/<module>/` → schemas and presenters → tests → `make lint-structure` at 0.

**Before saying done:** `make lint-structure`, header check, lint, types, tests; no new entry in `structure-allowlist.json` without an owner and a reason.

## Appendix — where this differs from the NestJS reference

| NestJS reference | Python reference |
|---|---|
| `apps/` and `libs/` (Nest monorepo) | the same, as Python packages with `__init__.py` |
| Prisma | SQLAlchemy 2 + Alembic |
| DTO classes | Pydantic schemas in `schemas/<area>/` |
| `*.controller.ts` | `*_router.py` |
| path aliases (`@libs/x`) | import `libs.x` (door only) |
| npm, `package.json` | uv, `pyproject.toml`, `uv.lock` |
| Jest | pytest |
| (none) | model-runtime isolation (B16) and swappable back-ends (B18) |
