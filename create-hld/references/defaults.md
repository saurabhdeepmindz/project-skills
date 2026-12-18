# Defaults - used only when the user and the PRD are silent

Tag every value taken from here with `[DEFAULT]` and list it in §1 *Inputs & defaults applied*.
Defaults are a sensible starting point, not a recommendation to override what the PRD or team already decided.

**Contract mode:** when a contract or SOW is the baseline, the rows marked `(not in contract mode)` below are never
applied. A silent contract becomes a client query, not a default. See `contract-mode.md`.

## 1. Default technology stack

| Layer | Default |
|---|---|
| Presentation | Next.js 14 (App Router) · React 18 · TypeScript · Tailwind CSS (or Material UI if the PRD names it) |
| API style | REST + OpenAPI 3.0 · JSON · versioned `/api/v1` |
| Backend | Node.js 20 or later · NestJS 12 or later · TypeScript (modular; one module per PRD capability). Do not pin NestJS 10 or 11: their Express and Fastify HTTP adapters carry high or critical dependency advisories that only version 12 removes (found on a real project, Dec 2026). Run `npm audit` before the HLD names a version |
| Database | PostgreSQL 15 · Prisma ORM · migrations in VCS |
| Cache / sessions | Redis 7 |
| Object storage | S3-compatible (documents, uploads) |
| Search | PostgreSQL full-text first; OpenSearch only if the PRD needs faceted/fuzzy search at scale |
| Auth | JWT access (15-30 min) + rotating refresh · OAuth 2.0 / OIDC for external · RBAC · MFA for admins |
| Async / events | Managed queue + topic (SQS/SNS or equivalent) - only if the PRD has notifications, audit fan-out or long jobs |
| AI layer (only if applicable) | Python 3.11 · FastAPI service · provider SDKs behind a gateway · pgvector for RAG |
| Containers | Docker · one image per service |
| IaC / CI-CD | Terraform · Jenkins (standard pipeline) with GitHub Actions as the alternative · environment promotion dev -> UAT -> prod (override with `cicd=` / `alt=`) |
| Workflow / process engine (only if applicable) | In-application engine: state tables + action services + queue-backed timers. A separate BPM product only if the PRD asks for user-drawn processes |
| Background jobs | Queue-backed worker (BullMQ on Redis, or the cloud queue) + scheduled jobs |
| Documents | Object storage + PDF generation and Office-to-PDF conversion in a worker |
| Observability | OpenTelemetry · cloud-native metrics/logs · Sentry for errors |
| Testing | Jest/Vitest (unit) · supertest (API) · Playwright (E2E) · >= 80% coverage target |

Compute rule: **<= ~8 services or POC/MVP -> managed container service without cluster ops** (ECS Fargate / Cloud Run /
Container Apps); **> ~8 services, several teams, or custom networking/compliance -> Kubernetes** (EKS / AKS / GKE).

If the user supplies a stack that conflicts with a default (e.g. Spring Boot instead of NestJS), the user's
stack wins everywhere, including §17 folder names and naming conventions.

## 2. Architecture style decision matrix (`style=auto`)

| Signals in the PRD | Chosen style |
|---|---|
| POC/MVP, one domain, <= ~6 modules, one team (<= ~8 devs), no independent scaling or isolation need | **Modular monolith** - 3-tier, module-per-capability, extract on forcing functions |
| Many bounded contexts, independent scaling, separate teams, compliance/data isolation per domain, heterogeneous load | **Microservices** (+ event-driven overlay) |
| Mostly bursty / scheduled / webhook-driven, low steady load, no long-lived state | **Serverless-first** (functions + managed services) |
| Notifications, audit, integrations needing decoupling | add **Event-driven overlay** for those paths only |
| Regulated data residency / full control required | favour containers over pure serverless |

Always fill the §8 options table with all six rows (Monolith · 3-Tier · Microservices · Serverless · Event-Driven ·
Hybrid) and justify the verdict with PRD facts. A user override (`style=`) is respected - document the trade-off.

## 3. Cloud service map (use for §7 and §9)

| Concern | AWS (default) | Azure | GCP | On-prem / self-hosted |
|---|---|---|---|---|
| CDN / edge | CloudFront | Front Door | Cloud CDN | Nginx / CDN of choice |
| API gateway | API Gateway / ALB | API Management / App Gateway | API Gateway / Cloud Load Balancing | Kong / Nginx |
| WAF / DDoS | AWS WAF · Shield | Front Door WAF | Cloud Armor | ModSecurity |
| Containers | ECS Fargate / EKS | Container Apps / AKS | Cloud Run / GKE | Kubernetes (k3s / OpenShift) |
| Serverless | Lambda | Functions | Cloud Functions | (none - workers) |
| Relational DB | RDS / Aurora PostgreSQL | Azure Database for PostgreSQL | Cloud SQL / AlloyDB | PostgreSQL (HA: Patroni) |
| Cache | ElastiCache (Redis) | Azure Cache for Redis | Memorystore | Redis |
| Object storage | S3 | Blob Storage | Cloud Storage | MinIO |
| Queue / topic | SQS · SNS | Service Bus | Pub/Sub | RabbitMQ / Kafka |
| Events / schedule | EventBridge | Event Grid · Logic Apps timer | Cloud Scheduler · Eventarc | cron / Airflow |
| Secrets / keys | Secrets Manager · KMS | Key Vault | Secret Manager · Cloud KMS | HashiCorp Vault |
| Identity | Cognito (or IdP federation) | Entra External ID | Identity Platform | Keycloak |
| Search | OpenSearch Service | Azure AI Search | Elastic / Vertex AI Search | OpenSearch / Elasticsearch |
| LLM runtime | Bedrock | Azure OpenAI | Vertex AI | Self-hosted / provider API |
| Observability | CloudWatch · X-Ray | Azure Monitor · App Insights | Cloud Operations | Prometheus · Grafana · Loki |
| IaC | Terraform / CDK | Terraform / Bicep | Terraform | Terraform / Ansible |

`cloud=agnostic`: name capabilities, not products, in §7 ("managed relational database") and list one example
per row. On-prem: replace §7.2 Serverless with "Background workers" and say so.

## 4. Default project structure (Template-v3) - adapt names to the PRD's real modules

Backend (`<module>` = auth, user, <domain modules from the PRD>):
```
backend/
├── apps/
│   └── <module>-api/                 # one deployable per module (or one app, many modules for a monolith)
├── libs/                             # shared, no business logic
│   ├── common/                       # errors, logging, pagination, response envelope
│   ├── db/                           # prisma client, migrations
│   ├── security/                     # guards, crypto helpers
│   └── messaging/                    # event publisher / consumer abstractions
├── config/                           # typed env config, validated at startup
├── database/                         # migrations, seeds
├── scripts/                          # dev/CI helper scripts
├── docker/                           # Dockerfiles, compose
└── test/                             # e2e / contract tests
```
Per module (`apps/<module>-api/src/`):
```
├── interface/       # * public contract (types exported to other modules)
├── controller/      # * HTTP handlers - thin, validation only
├── service/         # * use-case orchestration
├── workflow/        #   multi-step / saga flows
├── policy/          #   business rules, authorization decisions
├── repository/      # * data access behind an interface
├── entity/          # * persistence models
├── dto/             # * request/response schemas (validated)
├── mapper/          #   entity <-> dto
├── event/           #   domain events, outbox
├── exception/       #   typed domain errors
├── guard/           #   authN/authZ guards
└── test/            # * unit tests beside the code
```
(`*` = must-have for POC.)

Frontend:
```
frontend/
├── app/                              # thin routes only (Next.js App Router)
├── features/
│   └── <module>/
│       ├── components/               # private to the feature
│       ├── hooks/
│       ├── api/                      # typed client calls
│       └── types.ts
├── components/
│   ├── ui/                           # app-wide primitives
│   ├── shared/                       # cross-feature
│   └── layout/
├── lib/                              # api client, auth, utils
├── styles/
├── public/
└── tests/                            # unit + Playwright e2e
```

AI agent (only if applicable):
```
ai-agent/
├── tool/        # callable tools -> Domain Service over HTTP
├── graph/       # orchestration / state machine
├── prompt/      # versioned prompt templates
├── client/      # LLM provider clients + routing
├── schema/      # structured-output schemas
├── guard/       # PII redaction, injection defence, output validation
├── exception/
└── test/        # incl. evaluation sets
```

## 5. Default naming conventions

| Concern | Convention | Example |
|---|---|---|
| Module / folder names | kebab-case | `tax-service`, `user-management` |
| Source files | kebab-case + role suffix | `filing.service.ts`, `filing.controller.ts` |
| Classes / components / types | PascalCase | `FilingService`, `UserProfile` |
| Functions / variables | camelCase | `calculateTax` |
| Constants / env vars | UPPER_SNAKE_CASE | `DATABASE_URL` |
| DB tables / columns | snake_case, plural tables | `tax_filings`, `created_at` |
| API routes | kebab-case, versioned, plural nouns | `/api/v1/documents` |
| Events | `<module>.<entity>.<past-tense-verb>` | `filing.submitted` |
| Branches / commits | `type/short-name` · Conventional Commits | `feat/doc-upload` |
| Python (AI agent) | snake_case files/functions, PascalCase classes | `intent_graph.py` |

## 6. Default NFR targets (only for values the PRD does not give) (not in contract mode)

| Area | Default target |
|---|---|
| Availability | 99.9% monthly |
| API latency | p95 < 300 ms (reads), < 800 ms (writes); page load < 2.5 s |
| Scalability | stateless services, horizontal scaling; size for 10x launch load |
| Security | TLS 1.2+ in transit, AES-256 at rest, OWASP Top 10 secure-coding controls, secrets in a manager, MFA for admins |
| Privacy | consent tracked; erase/export on request; PII minimisation (cite the applicable law if the PRD names one) |
| Audit / retention | all auth + data-change events logged; retention per PRD, else 1 year online |
| Backup / DR | RPO <= 1 h, RTO <= 4 h |
| Accessibility | WCAG 2.1 AA |
| Observability | structured logs, metrics, traces, alerting on SLO burn |
| Quality | >= 80% unit coverage; E2E for critical journeys; CI gate on lint + tests + dependency scan |

## 7. Default phasing (if the PRD has none)
Phase 1 = MVP of the core capabilities · Phase 2 = secondary capabilities + integrations hardening · Phase 3 = scale,
analytics, mobile. Record as `[AI]` and add a gap asking the user to confirm.

## 8. Default second hosting option (`hosting2=onprem`)

When the client has not decided where to host, the default is **AWS as Option A** (region nearest the users, e.g.
ap-south-1 Mumbai for India) and **on-premise as Option B**; both are marked `[S]` and the choice is a client query.

| Concern | On-premise equivalent | Note for §7.6 |
|---|---|---|
| Compute | Docker hosts or a small Kubernetes cluster on client VMs | client provides and patches the VMs |
| Database | PostgreSQL on a VM, streaming replica, scheduled dumps | client DBA or vendor under a support contract |
| Object storage | MinIO or a file share behind the application | size and backup by the client |
| Load balancer / WAF | Nginx or HAProxy, ModSecurity if a WAF is wanted | certificates by the client |
| Cache / queue | Redis on a VM | - |
| E-mail | client SMTP relay | - |
| Monitoring | Prometheus · Grafana · Loki, or the client's tool | - |
| Backup | client backup tool; restore tested before go-live | - |

## 9. Default data dictionary conventions (`datamodel=tables`)

Common columns on every table: `id` (uuid or bigint), `created_at`, `created_by`, `updated_at`, `updated_by`; the tenant /
company key where §14 applies; soft-delete or status column only where the requirements need it. Money as
`numeric(18,2)`, timestamps as `timestamptz`, enumerations as `varchar` with a check constraint or a lookup table.
