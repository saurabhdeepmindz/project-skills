# Worked example - abridged (Tax Compass, a tax-filing SaaS for Indian SMBs)

Shows the target depth, tone and tagging. This is an excerpt - the real output has all 17 sections.
You can delete this file when you copy the skill to a project where the example should not ship.

## 2. Executive Summary (excerpt)

**Overview** Tax Compass is a SaaS platform enabling Indian SMBs and their accountants to automate tax computation,
document management, e-signature workflows and government filings. It integrates with EPFO, GST and bank account
aggregators, with notifications, analytics and admin controls for compliance.

**Architecture recommendation** [AI] A modular, microservices-oriented, cloud-native architecture on Kubernetes with
REST APIs and a React/Next.js frontend. It supports regulatory compliance and high availability while enabling
phased delivery.

**Key decisions**
- [AI] Microservices for core modules (auth, document, tax, integration, notification, admin, search, reporting)
- [AI] AWS EKS for orchestration, PostgreSQL for structured data, S3-compatible storage for documents
- Strong security: MFA, RBAC, encryption, audit trail
- Integrate via OAuth 2.0 APIs

## 8. Architecture Style Decision (excerpt)

| Option | Pros | Cons | Verdict |
|---|---|---|---|
| Monolith | Simple, fast to build | Not scalable, hard to maintain | Rejected |
| 3-Tier | Familiar, moderate scalability | Limited flexibility, bottleneck risk | Rejected |
| Microservices | Scalable, modular, resilient | More DevOps, operational complexity | Chosen |
| Serverless | Cost-efficient, auto-scaling | Cold starts, compliance/data residency | Partial use |
| Event-Driven | Decoupled, async, scalable | Complexity, debugging | Used for notifications/audit |
| Hybrid | Balanced, pragmatic | Integration overhead | Considered |

**Chosen style** Microservices, event-driven for notifications/audit, containerised on Kubernetes.

## 9. Technology Stack (excerpt)

- Presentation: React 18, Next.js 14 (App Router), TypeScript, Material UI
- Edge: AWS CloudFront, API Gateway
- Auth: Node.js 20, Express, JWT, OAuth 2.0, MFA (OTP via SMS/email)
- Event / messaging: [AI] AWS SNS/SQS for notifications and audit
- Data: PostgreSQL 15 (RDS), Redis (ElastiCache), S3
- DevOps: Docker, Kubernetes (EKS), Terraform, GitHub Actions (CI), ArgoCD (CD), Datadog, Sentry

## 12. AI Layer Architecture (a "not applicable" section - kept, not deleted)

**Applicable** [AI] Not applicable - this product has no conversational/AI layer.
**Components** [AI] N/A
**Safety controls** [AI] N/A

## 14. Multi-Tenancy & Data Isolation (single-tenant, kept short)

**Applicable** [AI] Single-tenant (per client instance); multi-tenancy/white-labelling deferred to future phases.
**Model** [AI] All data and access scoped to one organisation; no cross-tenant sharing.

## 16. PRD -> HLD Coverage Checklist (excerpt)

| PRD requirement / module | Covered in |
|---|---|
| User registration, auth, MFA (PRD 6.1) | §5, §11 |
| Document upload, parsing, retention (PRD 6.2) | §5, §11 |
| Integrations: EPFO, GST, bank, e-signature (PRD 6.4) | §5, §13 |
| Deployment, DevOps (PRD 12, 19) | §7 |

## Architecture Diagram - deployment (valid Mermaid, short labels)

```mermaid
graph TD
  Edge[CloudFront]
  API[API Gateway]
  K8s[Kubernetes EKS]
  Svc[Microservices]
  RDS[PostgreSQL]
  S3[S3 Storage]
  Redis[Redis]
  Mon[Datadog Prometheus Sentry]
  Edge --> API --> K8s --> Svc
  Svc --> RDS
  Svc --> S3
  Svc --> Redis
  Svc --> Mon
```

## What the structured views add on top of this (see references/band-views.md)

§3-§7 and §17 go beyond the free-text above: §3 is six layered bands plus a "what each layer represents" table;
§4/§5 are nine fixed technical layers; §6 adds the 3-Tier Module Pattern; §7 is a cloud service catalogue plus
service mapping, serverless choices, omissions and evolution; §17 gives concrete backend / per-module / frontend /
AI-agent folder trees and naming conventions.
