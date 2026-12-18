---
name: create-test-cases-security
description: Rules for security test cases (letter S) of a story, on top of create-test-cases-core. Cases come from the secure-coding baseline: control, acceptance criterion AC-SEC-..., test ID TC-SEC01-<story>-S<nn>; abuse cases per role, company separation, rate limits. Generic. Version 1.0 (30 Nov 2026).
---

# create-test-cases-security (v1.0)

Source of the cases: the secure-coding baseline (`create-secure-coding-baseline`) rows `SC-Axx-nn`, the acceptance criteria `AC-SEC-<MODULE>-nn`, and the LLD section "OWASP control table".

## Rules
1. One case per applicable control; a control marked N/A in the baseline gets no case (the reason is in the baseline).
2. Platform controls use `TC-SEC01-<story>-S<nn>`. A module-specific abuse case uses the module's own prefix with letter S, for example `TC-LGN01-001-S01` (lock-out), `TC-ADM01-003-S01` (a user of company 1000 reads company 2000).
3. Every case carries the `@owasp <A-code> <AC>  (<control>)` tag so `check_owasp.py` can trace it.
4. Abuse cases to include for every module that exposes a route: missing or expired session, wrong role, wrong company, forged ID in the path, repeated attempts (rate limit), oversized and malformed input, injected control characters.
5. A control that needs the real environment (headers behind the load balancer, certificates, container user) is tested in the environment where it exists; elsewhere it is a named skip with the owner.
6. A failed security case is a defect with the severity from `DEFECT-SEVERITY`; S1 and S2 stop the release.
