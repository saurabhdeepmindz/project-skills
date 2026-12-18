# Secure coding baseline: control catalogue (v0.3)

Generic, for any web application project. No project names. Version 0.3 · 12 Dec 2026 (earlier versions are in `archive/`). The catalogue is the **reusable asset** of the skill `create-secure-coding-baseline`: each project copies it into its own baseline document, decides for every control whether it applies, and names the project component that builds it.

How to read a row:
- **ID** is permanent (`SC-A<code>-<nn>`). A project may add its own controls as `SC-A<code>-P<nn>`. Never renumber.
- **Behaviour to prove** is written so that a test can check it. It becomes the Given / When / Then of an `AC-SEC-...` criterion. It never names a technique ("use library X"); the technique goes in the project component column.
- **Test** is the kind of test that proves it: `API` (call the server), `Browser` (drive the screen), `Static` (code or configuration scan), `Config` (inspect the environment or pipeline), `Process` (a recorded review or document).
- **Floor** is the lowest severity if the control fails or is missing, by `reference/DEFECT-SEVERITY-v0.2.md` (S1 Critical, S2 High, S3 Medium). It can only be raised by the facts of the defect: S1 when it can be used without signing in or exposes other users' data.
- **Evidence or tool** is what the team keeps as proof. Tool names are examples; the project names its tools in its baseline document.

The wording rule of the skill holds: this is a **secure coding baseline**. Nothing here claims OWASP compliance, certification, a penetration test or any standard. The A-codes are an internal tag taken from the OWASP Top 10 **2021** list and are kept as the permanent spine of the control IDs. The 2025 list has different numbers and one new risk; the crosswalk at the end of this file gives the 2025 code of every control, so a team that works to the 2025 list can use the same IDs.

[TOC]

## A01 Broken access control (who may do what)

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A01-01 | Deny by default on every route | Given a caller without the permission, when they call any protected route, then the server refuses with the standard error and writes a security-log entry. No route is open unless it is on the written public list. | API | S2 | Route inventory test: every route has a guard or is on the public list |
| SC-A01-02 | Record and scope check | Given a signed-in user, when they change an ID in the request to another user's or another unit's record, then the record is not returned or changed. | API | S1 | Negative API tests per resource; repository filters reviewed |
| SC-A01-03 | The screen is not the control | Given a button hidden for a role, when the same action is called directly on the API as that role, then it is refused. | API | S2 | One direct-call test per restricted action |
| SC-A01-04 | Position and status checks in workflows | Given an item that waits for a named holder, when someone else tries to act on it, then it is refused and logged. | API | S2 | Workflow tests for wrong actor and wrong status |
| SC-A01-05 | Privilege changes are logged and take effect at once | Given a role or permission change, when the user makes their next request, then the new rights apply, and the change is in the audit log with who, what and when. | API | S2 | Test plus audit-log check |

## A02 Cryptographic failures (protection of data and secrets)

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A02-01 | Encrypted transport | Given any request over plain HTTP, when it reaches the entry point, then it is redirected or refused; secure transport settings are on for the database, cache and outside calls. | Config | S2 | Environment inspection; scan of the entry point |
| SC-A02-02 | Encrypted storage | Given stored business data, files and backups, when the storage settings are read, then encryption at rest is on and keys are held in a key service. | Config | S2 | Infrastructure configuration evidence |
| SC-A02-03 | Passwords and tokens stored only as salted hashes | Given the database after a password or token is saved, when the stored value is read, then it is a salted hash, never the original. | API | S1 | Data-store inspection test |
| SC-A02-04 | No secrets in code, images or logs | Given the repository, the build images, the test fixtures and the logs, when they are scanned, then no secret, key, token or password is found. | Static | S2 | Secrets scan in the pipeline |
| SC-A02-05 | Sensitive fields are masked | Given a response or a log line that carries a sensitive field, when it is produced, then the field is masked or left out. | API | S3 | Response and log tests for each sensitive field |
| SC-A02-06 | Sensitive responses are not cached | Given a response that carries sensitive data (sign-in, personal data, documents, tokens), when it is returned, then it tells browsers and proxies not to store it. | API | S3 | Header test on the sensitive routes |
| SC-A02-07 | Secrets and tokens come from a secure random source | Given a token, session value, reset link or one-time value, when it is created, then it comes from the platform's cryptographically secure random source and is long enough to be guessed only by chance; a non-secure random call in security code is refused by the static rule. | Static | S2 | Static rule against non-secure random calls; unit test of token length |

## A03 Injection and untrusted input

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A03-01 | Server-side validation of every input | Given a request with a wrong type, length, format or range in any field, when it is sent, then the server refuses it with the standard error naming the field and nothing is saved. | API | S2 | One negative test per contract and field rule |
| SC-A03-02 | Data access is parameterised | Given hostile strings (quote, comment, statement separator) in any field or search, when they are sent, then they are treated as plain text and no query is altered. | API | S1 | Injection-string dataset; static rule against built queries |
| SC-A03-03 | Output is encoded | Given text that contains markup or script, when it is shown on any screen, then it is shown as text and does not run. | Browser | S2 | Browser test with a script-string dataset |
| SC-A03-04 | File upload checks | Given a file with a wrong type (by content, not name), too large, an unsafe name or damaged, when it is uploaded, then it is refused; accepted files are stored outside the web path and served only after a permission check. | API | S2 | Upload test set; storage configuration |
| SC-A03-05 | Search, filter and sort values are whitelisted | Given a sort or filter name that is not on the list, when it is sent, then it is refused. | API | S3 | Negative tests per list contract |
| SC-A03-06 | Line breaks cannot forge headers, log entries or e-mail | Given a value with line-break characters in any field that is written to a response header, a log line or an e-mail header, when it is used, then the line breaks are removed or encoded and no extra header, log entry or e-mail recipient appears. | API | S3 | Injection-string dataset with line breaks; log and mail trap check |
| SC-A03-07 | No operating-system commands built from input | Given the code, when it is scanned, then no operating-system command is started from input and no shell is used; where a command is unavoidable, the arguments are fixed or whitelisted. | Static | S1 | Static rule in the pipeline |

## A04 Insecure design (flaws in the flow itself)

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A04-01 | One state machine for status changes | Given an item in any status, when a change that is not an allowed transition is requested, then it is refused and the status is unchanged. | API | S2 | Transition table test (every pair) |
| SC-A04-02 | Repeat and double-submit are safe | Given an action sent twice (double click, retry, replay), when the second arrives, then it has no second effect. | API | S2 | Idempotency tests for money, status, approval and creation actions |
| SC-A04-03 | Business limits | Given a request beyond the stated size, page size or rate, when it is sent, then it is refused or limited with the standard error. | API | S3 | Limit tests from the NFR section |
| SC-A04-04 | Threat review of the sensitive flows | Given sign-in, signing, money, reassignment and similar flows, when the design is reviewed, then a short threat note exists with the abuse cases and the controls that answer them. | Process | S3 | Threat note per sensitive flow, kept with the LLD |
| SC-A04-05 | Fail closed | Given an error inside a security check (permission lookup, token check, outside identity service), when the request is handled, then it is refused with the standard error, never allowed. | API | S1 | Tests that make each check fail on purpose and expect a refusal |
| SC-A04-06 | A failed multi-step action leaves nothing half done | Given an action with several writes (import, approval, role change), when a step fails, then every earlier write of that action is undone and the caller gets the standard error. | API | S2 | Forced-failure test per multi-step action; transaction review |
| SC-A04-07 | Side effects wait for the commit | Given an action that also clears a cache, revokes a session or sends mail, when its database step is rolled back, then none of those effects has happened; and when it commits, they follow, through an outbox where delivery must not be lost. A read between the write and the commit cannot refill the cache with the old value. | API | S2 | Forced-rollback test for each action with effects; test that no cache or mail effect precedes the commit |

## A05 Security misconfiguration

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A05-01 | Security headers | Given any response, when its headers are read, then the project's header set is present (content policy, no content-type guessing, frame protection, referrer policy, transport policy). | API | S3 | Header test on a sample of routes; scan |
| SC-A05-02 | Strict cross-origin rules | Given a request from an origin that is not on the allow-list, when it is made, then it is refused. | API | S3 | Cross-origin test |
| SC-A05-03 | No default accounts; debug and API docs off in production | Given the production configuration, when it is inspected, then there are no default credentials and no debug or documentation endpoints. | Config | S2 | Configuration check per environment |
| SC-A05-04 | Errors reveal no internals | Given any failure, when the server answers, then the body is the standard failure body without stack, query, path or library names. | API | S3 | Forced-error tests |
| SC-A05-05 | Settings per environment, none in the repository | Given the repository, when it is searched, then no production value is stored; each environment reads its own settings. | Static | S2 | Configuration review; secrets scan |
| SC-A05-06 | Least privilege for services and containers | Given a running service or container, when its settings are read, then it does not run as the administrator user and holds only the cloud permissions it needs (no wildcard permissions). | Config | S2 | Image user setting; permission-policy review per service |
| SC-A05-07 | Required settings are checked at start; security values come from central configuration | Given a service or command-line tool started with a required setting missing or invalid, when it starts, then it refuses to start and names the setting; and given a security duration, threshold or cookie flag, when code needs it, then it reads it from typed central configuration, never from a number or flag written in the code. | Config | S3 | Start test with each required setting removed in turn; scan that finds no literal lock-out time, token life or cookie flag in service code |

## A06 Vulnerable and outdated components

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A06-01 | Dependency audit in the pipeline | Given a build, when the dependency audit runs, then known critical and high findings that have a fix stop the build; findings without a fix are logged with a reason. | Static | by finding | Audit report per build |
| SC-A06-02 | Locked and pinned versions | Given the dependency files, when they are read, then versions are locked and updates are done on a schedule. | Static | S3 | Lock files; update schedule |
| SC-A06-03 | Component inventory (SBOM) | Given a release, when asked, then the list of all components, direct and indirect, with versions is available for that exact release. | Static | S3 | Inventory file generated per release by the pipeline |
| SC-A06-04 | Packages come from the trusted source and are verified | Given a build, when dependencies are installed, then they come only from the approved registry, are installed from the lock file, and a package whose hash or signature does not match stops the build. | Static | S2 | Lock file with integrity hashes; install step in the pipeline |
| SC-A06-05 | The build system and its secrets are protected | Given the pipeline, when its settings are read, then the main line is protected, the person who writes a change is not the only one who can release it, build runners are isolated, and pipeline secrets are held in the secret service. | Config | S2 | Branch rules; pipeline and runner settings; access list |

## A07 Identification and authentication failures

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A07-01 | Lock-out after repeated failures | Given the stated number of failed sign-ins, when another is tried, then the account is locked for the stated time and there is a way to unlock it. | API | S2 | Lock-out tests with the project's numbers |
| SC-A07-02 | Password rules and reset | Given a new password that breaks the policy or repeats a recent one, when it is set, then it is refused; a reset link works once and expires. | API | S2 | Policy and reset tests |
| SC-A07-03 | Session lifetime | Given an idle or old session, when a request arrives after the limit, then it is refused; sign-out ends the session on the server; refresh values are rotated. | API | S2 | Session tests with the project's times |
| SC-A07-04 | Rate limit and neutral messages | Given repeated sign-in or reset requests, when the limit is passed, then they are limited; the answer does not say whether the account exists. | API | S2 | Rate and message tests |
| SC-A07-05 | Single sign-on mapping and fallback | Given a valid single sign-on identity with no application account (or the identity service down), when sign-in is tried, then the refusal or the fallback is as the design says. | API | S2 | Tests with a stubbed identity service |
| SC-A07-06 | Session cookies are protected and a new session starts at sign-in | Given a cookie that holds a session value, when it is set, then it is not readable by page scripts, is sent only over secure transport and is not sent on cross-site requests; and given a sign-in, when it succeeds, then a new session value is issued and the old one is no longer valid. | API | S2 | Cookie attribute test; session-fixation test |
| SC-A07-07 | Known weak and breached passwords are refused | Given a new password that is on the list of common or breached passwords, when it is set, then it is refused with the standard error and the rule is stated to the user. | API | S3 | Policy test with a sample of listed passwords |
| SC-A07-08 | Stronger sign-in for the most privileged roles | Given a role the project names as most privileged, when a person with that role signs in, then a second proof is required (or the project records why not). | API | S3 | Sign-in test for the named roles; or the recorded decision |
| SC-A07-09 | A refresh value is used once, atomically | Given two requests that arrive at the same moment with the same refresh value, when both are handled, then only one succeeds and one new session is issued; the other is refused and treated as a reuse. | API | S2 | Two parallel refresh calls with one value: exactly one succeeds |
| SC-A07-10 | One path ends every session | Given a session that ends for any reason (sign-out, idle or absolute time-out, reuse, account lock, role removal, administrator action), when it ends, then it is revoked, removed from the user's list of active sessions and an audit entry is written, all by one shared function. | API | S3 | One test per ending reason checks the three effects |

## A08 Software and data integrity failures

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A08-01 | Reviewed changes and pipeline-only builds | Given a change to the main line, when it is merged, then it was reviewed and the release image was built by the pipeline. | Process | S3 | Branch rules; pipeline settings |
| SC-A08-02 | Stored file integrity | Given a stored file, when it is read, then its checksum is checked and a changed file is refused. | API | S2 | Tamper test |
| SC-A08-03 | Tamper-evident audit log | Given the audit log, when a past entry is changed or removed, then the change is detected. | API | S2 | Chain or append-only check |
| SC-A08-04 | Signed documents stay intact | Given a signed document, when it is changed after signing, then the signature check fails. | API | S2 | Only where the project signs documents |
| SC-A08-05 | Scripts and styles from outside are integrity-checked | Given a page that loads a script or style from another origin, when it is loaded, then the page names the expected hash and a changed file is refused by the browser. | Browser | S3 | Browser test; static check of the layout files |
| SC-A08-06 | No unsafe deserialisation | Given input that is turned back into objects (files, messages, queue jobs), when it is read, then only plain data formats are accepted, with a schema, and no code or object type comes from the input. | Static | S2 | Static rule; test with a crafted payload |
| SC-A08-07 | Inbound callbacks are signed and cannot be replayed | Given a call that an outside system makes to the server (callback, webhook), when it arrives, then its signature is checked and an old or repeated call is refused. | API | S2 | Only where the project accepts such calls; tests with a bad signature and a replay |

## A09 Security logging and monitoring failures

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A09-01 | Security events are logged | Given a sign-in (success or failure), a refusal, an administrator action or a privilege change, when it happens, then an entry with who, what, when and result is written. | API | S2 | Audit-log tests per event type |
| SC-A09-02 | No secrets or personal data in logs | Given the logs of a test run, when they are scanned, then no secret or unmasked sensitive value is present. | Static | S2 | Log scan |
| SC-A09-03 | Alerts on repeated failures | Given repeated failures, when the stated threshold is passed, then an alert is raised to the named owner. | Config | S3 | Monitoring configuration |
| SC-A09-04 | Logs are central, protected and kept for the stated time | Given the logs of every service, when the settings are read, then they go to one store, cannot be changed by the services that write them, and are kept for the stated number of days. | Config | S2 | Log store settings; retention setting |
| SC-A09-05 | An incident plan exists and has been rehearsed | Given a suspected security event, when the team needs to act, then a short written plan names the owner, the steps, the contacts and the evidence to keep; it was walked through at least once. | Process | S3 | Plan document; record of the walk-through |

## A10 Server-side request forgery (calls the server makes)

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A10-01 | Only configured addresses are called | Given a user-supplied address in any field, when the server would fetch it, then it is refused; the server calls only addresses in its configuration. | API | S2 | Test with internal and external addresses; static rule against free URL fetches |
| SC-A10-02 | Outside calls have limits and leak nothing | Given a slow or failing outside system, when the server calls it, then the call times out, the failure is handled and no internal detail is returned. | API | S3 | Tests with a stubbed slow and failing service |
| SC-A10-03 | Outside calls are retried safely and cannot pile up | Given an outside system that fails or is slow, when the server calls it repeatedly, then retries wait longer each time and stop after a stated number, a breaker stops further calls for a stated time, and the number of calls at once is capped. | API | S3 | Tests with a stubbed failing service; limits in the configuration |

## Cross-cutting records

| Topic | Rule |
|---|---|
| Audit entry | Who, what, when, before and after values (where a value changes), result, and the request or session ID. Written by one shared component, never by hand in each feature. |
| Standard failure body | One shape for every error (code, message, fields). No internals. |
| Sensitive data classes | The baseline document lists which data is sensitive (credentials, personal data, financial values, documents) so that A02 controls apply to named fields. |
| Public routes | A written list; everything else is protected. |

## Tooling categories (the project chooses the tool and names it in its baseline document)

| Category | Used for | Where it runs |
|---|---|---|
| Static analysis | A03, A05, A10 rules in the code | `/dev` security gate, pipeline |
| Dependency audit | A06 | `/dev` security gate, pipeline |
| Secrets scan | A02, A05, A09 | `/dev` security gate, pipeline |
| Dynamic scan | Headers, cross-origin, error pages, known weaknesses on a running test system | `run-tests` security mode (optional per project) |
| Configuration check | A02, A05 environment settings | Pipeline, release gate |

## Crosswalk to the OWASP Top 10 2025 list

The 2025 list renumbers most risks: Security Misconfiguration moves to A02, Software Supply Chain Failures (A03) replaces Vulnerable and Outdated Components, Cryptographic Failures moves to A04, Injection to A05, Insecure Design to A06, Server-Side Request Forgery is folded into A01, Logging and Monitoring becomes Logging and Alerting, and A10 is new: Mishandling of Exceptional Conditions. This table gives the 2025 code(s) of every control. It is a label for reading and reporting; the control ID stays the permanent key.

| 2021 code | 2021 title | 2025 code | 2025 title |
|---|---|---|---|
| A01 | Broken Access Control | A01 | Broken Access Control |
| A02 | Cryptographic Failures | A04 | Cryptographic Failures |
| A03 | Injection | A05 | Injection |
| A04 | Insecure Design | A06 | Insecure Design |
| A05 | Security Misconfiguration | A02 | Security Misconfiguration |
| A06 | Vulnerable and Outdated Components | A03 | Software Supply Chain Failures (wider) |
| A07 | Identification and Authentication Failures | A07 | Authentication Failures |
| A08 | Software and Data Integrity Failures | A08 | Software or Data Integrity Failures |
| A09 | Security Logging and Monitoring Failures | A09 | Security Logging and Alerting Failures |
| A10 | Server-Side Request Forgery | A01 | (merged into Broken Access Control) |
| none | none | A10 | Mishandling of Exceptional Conditions (new) |

| Control | Title | 2025 code(s) | Note |
|---|---|---|---|
| SC-A01-01 | Deny by default on every route | A01 |  |
| SC-A01-02 | Record and scope check | A01 |  |
| SC-A01-03 | The screen is not the control | A01 |  |
| SC-A01-04 | Position and status checks in workflows | A01 |  |
| SC-A01-05 | Privilege changes are logged and take effect at once | A01 |  |
| SC-A02-01 | Encrypted transport | A04 |  |
| SC-A02-02 | Encrypted storage | A04 |  |
| SC-A02-03 | Passwords and tokens stored only as salted hashes | A04 |  |
| SC-A02-04 | No secrets in code, images or logs | A04, A02 |  |
| SC-A02-05 | Sensitive fields are masked | A04 |  |
| SC-A02-06 | Sensitive responses are not cached | A04 |  |
| SC-A02-07 | Secrets and tokens come from a secure random source | A04 |  |
| SC-A03-01 | Server-side validation of every input | A05 |  |
| SC-A03-02 | Data access is parameterised | A05 |  |
| SC-A03-03 | Output is encoded | A05 |  |
| SC-A03-04 | File upload checks | A05 |  |
| SC-A03-05 | Search, filter and sort values are whitelisted | A05 |  |
| SC-A03-06 | Line breaks cannot forge headers, log entries or e-mail | A05, A09 |  |
| SC-A03-07 | No operating-system commands built from input | A05 |  |
| SC-A04-01 | One state machine for status changes | A06 |  |
| SC-A04-02 | Repeat and double-submit are safe | A06, A10 |  |
| SC-A04-03 | Business limits | A06, A10 |  |
| SC-A04-04 | Threat review of the sensitive flows | A06 |  |
| SC-A04-05 | Fail closed | A10 | The 2025 A10 risk (mishandling of exceptional conditions) has no 2021 equivalent. |
| SC-A04-06 | A failed multi-step action leaves nothing half done | A10 | 2025 A10: actions are completed or rolled back. |
| SC-A04-07 | Side effects wait for the commit | A10 | Complete or roll back an action before its effects leave the system. |
| SC-A05-01 | Security headers | A02 |  |
| SC-A05-02 | Strict cross-origin rules | A02 |  |
| SC-A05-03 | No default accounts; debug and API docs off in production | A02 |  |
| SC-A05-04 | Errors reveal no internals | A02, A10 | 2025 A10 also asks for no internals in errors. |
| SC-A05-05 | Settings per environment, none in the repository | A02 |  |
| SC-A05-06 | Least privilege for services and containers | A02 |  |
| SC-A05-07 | Required settings are checked at start; security values come from central configuration | A02 |  |
| SC-A06-01 | Dependency audit in the pipeline | A03 |  |
| SC-A06-02 | Locked and pinned versions | A03 |  |
| SC-A06-03 | Component inventory (SBOM) | A03 | 2025 A03 asks for a full inventory including indirect components. |
| SC-A06-04 | Packages come from the trusted source and are verified | A03 |  |
| SC-A06-05 | The build system and its secrets are protected | A03 |  |
| SC-A07-01 | Lock-out after repeated failures | A07 |  |
| SC-A07-02 | Password rules and reset | A07 |  |
| SC-A07-03 | Session lifetime | A07 |  |
| SC-A07-04 | Rate limit and neutral messages | A07, A10 |  |
| SC-A07-05 | Single sign-on mapping and fallback | A07 |  |
| SC-A07-06 | Session cookies are protected and a new session starts at sign-in | A07 |  |
| SC-A07-07 | Known weak and breached passwords are refused | A07 |  |
| SC-A07-08 | Stronger sign-in for the most privileged roles | A07 |  |
| SC-A07-09 | A refresh value is used once, atomically | A07 |  |
| SC-A07-10 | One path ends every session | A07 |  |
| SC-A08-01 | Reviewed changes and pipeline-only builds | A08, A03 |  |
| SC-A08-02 | Stored file integrity | A08 |  |
| SC-A08-03 | Tamper-evident audit log | A08 |  |
| SC-A08-04 | Signed documents stay intact | A08 |  |
| SC-A08-05 | Scripts and styles from outside are integrity-checked | A08 |  |
| SC-A08-06 | No unsafe deserialisation | A08 |  |
| SC-A08-07 | Inbound callbacks are signed and cannot be replayed | A08 |  |
| SC-A09-01 | Security events are logged | A09 |  |
| SC-A09-02 | No secrets or personal data in logs | A09 |  |
| SC-A09-03 | Alerts on repeated failures | A09 |  |
| SC-A09-04 | Logs are central, protected and kept for the stated time | A09 |  |
| SC-A09-05 | An incident plan exists and has been rehearsed | A09 |  |
| SC-A10-01 | Only configured addresses are called | A01 | Server-side request forgery is part of A01 in the 2025 list. |
| SC-A10-02 | Outside calls have limits and leak nothing | A01, A10 |  |
| SC-A10-03 | Outside calls are retried safely and cannot pile up | A10 | 2025 A10: time-outs, back-off, breakers and quotas. |

## Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 27 Nov 2026 | First catalogue: 41 controls across A01 to A10, cross-cutting records, tooling categories |
| 0.2 | 29 Nov 2026 | Added 18 controls from the OWASP Top 10 2025 guide (exceptional conditions, supply chain, cookies, secure random, line breaks, least privilege, breached passwords, integrity checks, deserialisation, signed callbacks, central logs, incident plan, outside-call limits). SC-A06-03 is now a required inventory (was optional, floor S4 to S3). Added the 2025 crosswalk. No ID renumbered. Total 59 controls |
| 0.3 | 12 Dec 2026 | Added 4 controls promoted from a delivered project's project controls: SC-A04-07 (side effects wait for the commit), SC-A05-07 (settings checked at start, security values from central configuration), SC-A07-09 (refresh value used once, atomically), SC-A07-10 (one path ends every session). No ID renumbered. Total 63 controls |
