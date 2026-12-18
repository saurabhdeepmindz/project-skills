---
product: {{Product}}
document: High-Level Design (HLD)
document_short: HLD
subtitle: {{one line}}
client: {{Client}}
vendor: {{Vendor}}
system: {{System}}
source: {{contract and requirement documents with versions}}
version: 0.1 - Draft
status: For Review
date: {{DD Mon YYYY}}
author: {{author}}
header_left: {{Product - System}}
header_right: High-Level Design (HLD)
footer_left: Confidential
colour_note: {{black sentence}} || [S] {{suggestion sentence}}
engagement: {{contract | discovery | plain}}
site_url: {{web address of the HTML site, if any}}
---

# {{Product}} - High-Level Design (HLD)

## 1. Document Control
{{field table · version history · references · how to read · inputs & defaults applied · contract coverage}}

## 2. Executive Summary
**Overview** {{...}}

**Architecture recommendation** {{...}}

**Key decisions**
- {{...}}

**Design basis at a glance** {{counts}}

**Architectural positions**
- {{...}}

## 3. 50,000-ft System View
{{six bands + diagram + "six layers" table - band-views.md §3}}

## 4. Layered Technical View
{{nine layers + diagram + table - band-views.md §4}}

## 5. Detailed Component View
{{nine layers with subtext + diagram}}
### 5.1 Reading the detailed view
### 5.2 How modules show up in this view
### 5.3 Services list
### 5.4 Module-to-service matrix
### 5.5 API groups and conventions
### 5.6 Main request flows

## 6. Architecture Style & Patterns View
{{tiers + diagram}}
### 6.1 What this view tells you that the others do not
### 6.2 Design patterns visible in this view
### 6.3 The 3-Tier Module Pattern

## 7. Deployment View
{{header line · intro · scope note · service catalogue + diagram}}
### 7.1 Service mapping
### 7.2 Serverless choices
### 7.3 Deliberately not in this view
### 7.4 How this view evolves
### 7.5 Flow diagrams
### 7.6 Hosting options
### 7.7 Environments
### 7.8 Connectivity to client and external systems
### 7.9 CI/CD and release flow
### 7.10 Backup, restore and monitoring
### 7.11 Indicative sizing

## 8. Architecture Style Decision
{{options table with six rows · chosen style · rationale · not chosen}}

## 9. Technology Stack
{{layer map}}
### 9.1 Supporting libraries
### 9.2 Differences from the contract stack

## 10. Design Patterns Catalogue

## 11. Auth & Security Design
{{identity sources · token spec · MFA · RBAC · sensitive data · session and password policy · secure-coding controls · items outside the scope}}

## 12. AI Layer Architecture
{{Applicable ... / Not applicable - reason}}

## 13. Integration Architecture
### 13.1 Integration principles
### 13.2 Integration point catalogue
### 13.3 Interface designs
### 13.4 Error handling and recovery
### 13.5 Monitoring and reconciliation
### 13.6 Integration security and responsibilities

## 14. Multi-Tenancy & Data Isolation

## 15. Non-Functional Requirements
{{targets}}
### 15.1 Design approach per target
### 15.2 Architectural risks

## 16. Requirements -> HLD Coverage Checklist

## 17. Project Structure
### 17.1 Backend project structure
### 17.2 Per-module structure
### 17.3 Frontend project structure
### 17.4 AI agent project structure
### 17.5 Naming conventions across all stacks

## 18. Workflow & Process Engine Design
### 18.1 Engine overview
{{18.2 - 18.10, or Not applicable - reason}}

## 19. Data Architecture
### 19.1 Logical data model
{{19.2 - 19.9}}

## 20. Dashboards and Analytics
### 20.1 Dashboards in scope
### 20.2 Panels mapped to requirements, screens, calls and data
### 20.3 Where each figure is captured
{{20.4 - 20.6, or Not applicable - reason}}

## Gaps & Assumptions
### G.1 Open design decisions
### G.2 Assumptions
### G.3 Client queries
### G.4 Differences from the contract

## Appendix A. Data dictionary
{{only when datamodel=tables}}
