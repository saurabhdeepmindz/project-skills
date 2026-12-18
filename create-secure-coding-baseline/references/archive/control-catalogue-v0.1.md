# Secure coding baseline: control catalogue (v0.1)

Generic, for any web application project. No project names. Version 0.1 · 27 Nov 2026. The catalogue is the **reusable asset** of the skill `create-secure-coding-baseline`: each project copies it into its own baseline document, decides for every control whether it applies, and names the project component that builds it.

How to read a row:
- **ID** is permanent (`SC-A<code>-<nn>`). A project may add its own controls as `SC-A<code>-P<nn>`. Never renumber.
- **Behaviour to prove** is written so that a test can check it. It becomes the Given / When / Then of an `AC-SEC-...` criterion. It never names a technique ("use library X"); the technique goes in the project component column.
- **Test** is the kind of test that proves it: `API` (call the server), `Browser` (drive the screen), `Static` (code or configuration scan), `Config` (inspect the environment or pipeline), `Process` (a recorded review or document).
- **Floor** is the lowest severity if the control fails or is missing, by `reference/DEFECT-SEVERITY-v0.2.md` (S1 Critical, S2 High, S3 Medium). It can only be raised by the facts of the defect: S1 when it can be used without signing in or exposes other users' data.
- **Evidence or tool** is what the team keeps as proof. Tool names are examples; the project names its tools in its baseline document.

The wording rule of the skill holds: this is a **secure coding baseline**. Nothing here claims OWASP compliance, certification, a penetration test or any standard. The A-codes are an internal tag taken from the OWASP Top 10 (2021) list.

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

## A03 Injection and untrusted input

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A03-01 | Server-side validation of every input | Given a request with a wrong type, length, format or range in any field, when it is sent, then the server refuses it with the standard error naming the field and nothing is saved. | API | S2 | One negative test per contract and field rule |
| SC-A03-02 | Data access is parameterised | Given hostile strings (quote, comment, statement separator) in any field or search, when they are sent, then they are treated as plain text and no query is altered. | API | S1 | Injection-string dataset; static rule against built queries |
| SC-A03-03 | Output is encoded | Given text that contains markup or script, when it is shown on any screen, then it is shown as text and does not run. | Browser | S2 | Browser test with a script-string dataset |
| SC-A03-04 | File upload checks | Given a file with a wrong type (by content, not name), too large, an unsafe name or damaged, when it is uploaded, then it is refused; accepted files are stored outside the web path and served only after a permission check. | API | S2 | Upload test set; storage configuration |
| SC-A03-05 | Search, filter and sort values are whitelisted | Given a sort or filter name that is not on the list, when it is sent, then it is refused. | API | S3 | Negative tests per list contract |

## A04 Insecure design (flaws in the flow itself)

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A04-01 | One state machine for status changes | Given an item in any status, when a change that is not an allowed transition is requested, then it is refused and the status is unchanged. | API | S2 | Transition table test (every pair) |
| SC-A04-02 | Repeat and double-submit are safe | Given an action sent twice (double click, retry, replay), when the second arrives, then it has no second effect. | API | S2 | Idempotency tests for money, status, approval and creation actions |
| SC-A04-03 | Business limits | Given a request beyond the stated size, page size or rate, when it is sent, then it is refused or limited with the standard error. | API | S3 | Limit tests from the NFR section |
| SC-A04-04 | Threat review of the sensitive flows | Given sign-in, signing, money, reassignment and similar flows, when the design is reviewed, then a short threat note exists with the abuse cases and the controls that answer them. | Process | S3 | Threat note per sensitive flow, kept with the LLD |

## A05 Security misconfiguration

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A05-01 | Security headers | Given any response, when its headers are read, then the project's header set is present (content policy, no content-type guessing, frame protection, referrer policy, transport policy). | API | S3 | Header test on a sample of routes; scan |
| SC-A05-02 | Strict cross-origin rules | Given a request from an origin that is not on the allow-list, when it is made, then it is refused. | API | S3 | Cross-origin test |
| SC-A05-03 | No default accounts; debug and API docs off in production | Given the production configuration, when it is inspected, then there are no default credentials and no debug or documentation endpoints. | Config | S2 | Configuration check per environment |
| SC-A05-04 | Errors reveal no internals | Given any failure, when the server answers, then the body is the standard failure body without stack, query, path or library names. | API | S3 | Forced-error tests |
| SC-A05-05 | Settings per environment, none in the repository | Given the repository, when it is searched, then no production value is stored; each environment reads its own settings. | Static | S2 | Configuration review; secrets scan |

## A06 Vulnerable and outdated components

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A06-01 | Dependency audit in the pipeline | Given a build, when the dependency audit runs, then known critical and high findings that have a fix stop the build; findings without a fix are logged with a reason. | Static | by finding | Audit report per build |
| SC-A06-02 | Locked and pinned versions | Given the dependency files, when they are read, then versions are locked and updates are done on a schedule. | Static | S3 | Lock files; update schedule |
| SC-A06-03 | Component inventory | Given a release, when asked, then the list of components and versions is available. | Process | S4 | Inventory file per release (optional) |

## A07 Identification and authentication failures

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A07-01 | Lock-out after repeated failures | Given the stated number of failed sign-ins, when another is tried, then the account is locked for the stated time and there is a way to unlock it. | API | S2 | Lock-out tests with the project's numbers |
| SC-A07-02 | Password rules and reset | Given a new password that breaks the policy or repeats a recent one, when it is set, then it is refused; a reset link works once and expires. | API | S2 | Policy and reset tests |
| SC-A07-03 | Session lifetime | Given an idle or old session, when a request arrives after the limit, then it is refused; sign-out ends the session on the server; refresh values are rotated. | API | S2 | Session tests with the project's times |
| SC-A07-04 | Rate limit and neutral messages | Given repeated sign-in or reset requests, when the limit is passed, then they are limited; the answer does not say whether the account exists. | API | S2 | Rate and message tests |
| SC-A07-05 | Single sign-on mapping and fallback | Given a valid single sign-on identity with no application account (or the identity service down), when sign-in is tried, then the refusal or the fallback is as the design says. | API | S2 | Tests with a stubbed identity service |

## A08 Software and data integrity failures

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A08-01 | Reviewed changes and pipeline-only builds | Given a change to the main line, when it is merged, then it was reviewed and the release image was built by the pipeline. | Process | S3 | Branch rules; pipeline settings |
| SC-A08-02 | Stored file integrity | Given a stored file, when it is read, then its checksum is checked and a changed file is refused. | API | S2 | Tamper test |
| SC-A08-03 | Tamper-evident audit log | Given the audit log, when a past entry is changed or removed, then the change is detected. | API | S2 | Chain or append-only check |
| SC-A08-04 | Signed documents stay intact | Given a signed document, when it is changed after signing, then the signature check fails. | API | S2 | Only where the project signs documents |

## A09 Security logging and monitoring failures

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A09-01 | Security events are logged | Given a sign-in (success or failure), a refusal, an administrator action or a privilege change, when it happens, then an entry with who, what, when and result is written. | API | S2 | Audit-log tests per event type |
| SC-A09-02 | No secrets or personal data in logs | Given the logs of a test run, when they are scanned, then no secret or unmasked sensitive value is present. | Static | S2 | Log scan |
| SC-A09-03 | Alerts on repeated failures | Given repeated failures, when the stated threshold is passed, then an alert is raised to the named owner. | Config | S3 | Monitoring configuration |

## A10 Server-side request forgery (calls the server makes)

| ID | Control | Behaviour to prove (Given / When / Then) | Test | Floor | Evidence or tool |
|---|---|---|---|---|---|
| SC-A10-01 | Only configured addresses are called | Given a user-supplied address in any field, when the server would fetch it, then it is refused; the server calls only addresses in its configuration. | API | S2 | Test with internal and external addresses; static rule against free URL fetches |
| SC-A10-02 | Outside calls have limits and leak nothing | Given a slow or failing outside system, when the server calls it, then the call times out, the failure is handled and no internal detail is returned. | API | S3 | Tests with a stubbed slow and failing service |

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

## Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 27 Nov 2026 | First catalogue: 41 controls across A01 to A10, cross-cutting records, tooling categories |
