---
name: create-test-cases-owasp-web
description: Web-application test cases against the OWASP Top 10 (2021 spine, 2025 crosswalk) for the running application: what to probe per A-code, which tool (Semgrep, ZAP baseline, header and cookie checks, dependency audit), and how findings enter the defect register. Generic. Version 1.0 (30 Nov 2026).
---

# create-test-cases-owasp-web (v1.0)

Builds on `create-test-cases-security`. Where that skill tests code controls, this one probes the **running** web application and API from outside.

| A-code | Probe | Tool |
|---|---|---|
| A01 Broken access control | Every route with another role and another company; forged IDs; direct URL to a hidden page | Playwright and pytest role matrix |
| A02 Cryptographic failures | Cookie flags (Secure, HttpOnly, SameSite), TLS only, no secret in responses, no-store on sensitive pages | pytest, header check |
| A03 Injection | SQL, script, header and log injection strings in every text field and query | pytest with the payload list, ZAP baseline |
| A04 Insecure design | Abuse of the workflow (skip a step, repeat, race) | Playwright journeys |
| A05 Misconfiguration | Security headers, error pages without stack traces, default accounts, open ports, CORS | header check, ZAP baseline |
| A06 Vulnerable components | `npm audit` (production), component list | check-dependency-audit |
| A07 Authentication failures | Lock-out, session expiry, refresh, password rules, reset links | pytest, Playwright |
| A08 Integrity failures | Pipeline-only image builds, signed inputs, lock files | static checks |
| A09 Logging failures | Audit record for every sign-in and admin action; no password in logs | pytest on the audit store |
| A10 SSRF | Outbound calls only to allow-listed hosts | pytest with blocked hosts |

## Rules
1. The scope and the environment are named in the test plan; the probe runs only against the test or staging environment owned by the project, never against a client production system without written permission.
2. A finding is a defect: severity from `DEFECT-SEVERITY`, evidence file, the control it breaks.
3. A tool warning that is not a real defect is logged as an accepted risk with a reason, not deleted.
4. The report lists, per A-code: probes run, findings, skips with the owner.
