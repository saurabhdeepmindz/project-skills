# Contract mode, existing work and customer labels

Read this when a contract or SOW is supplied (`contract=`), when the team has already produced work
(`existing=`), or when the HLD will be read and signed by a customer (`labels=customer`).

## 1. Contract mode - the contract is the baseline

A fixed-price contract or SOW usually names the stack, hosting, NFR targets, integrations, exclusions and the
deliverable itself ("HLD - architecture, technology stack, services list, deployment architecture").
The HLD must deliver what the contract names and must not quietly promise more.

Rules:
1. **Read the contract first.** Note the clauses that define the HLD, the stack, hosting, NFR, integrations,
   exclusions, assumptions, client responsibilities and the change-request process. Cite clauses ("SOW §7").
2. **Contract values win over skill defaults.** Never apply a default that raises a target or adds a promise:
   availability, latency, load multiple, RPO/RTO, test coverage, accessibility level, MFA, compliance or
   security standards, DR, multi-region. Where the contract is silent, write the gap and ask; do not fill it.
3. **Exclusions stay visible.** Anything the contract excludes appears in the HLD as
   `Not required - outside the agreed scope (<clause>); can be taken up as a change request`.
4. **Client responsibilities are named** next to the design item they affect (licences, cloud cost, network
   route, test systems, identity provider set-up, certificates).
5. **Deliverable coverage.** §1 carries a small table: each item the contract asks the HLD to contain ->
   the section(s) that deliver it.
6. **Sign-off note.** If the contract makes the signed HLD part of the scope baseline, say so in §1.

## 2. Differences from the contract (the register)

Every place where the design differs from, or goes beyond, the contract is recorded once, in
**Gaps & Assumptions -> Differences from the contract**, and referenced from the section where it arises
(§9.2 for stack items).

| ID | Area | Contract says (clause) | HLD says | Why | Effect on client (cost / responsibility / scope) | Decision needed |
|---|---|---|---|---|---|---|

Typical rows: a different ORM or library; an extra platform service (cache, queue) with a running cost; a
different CI/CD tool; a design system chosen for a sector; a second hosting option; a security practice
adopted although the contract excludes its certification or testing.

Wording rule for "we do more than the contract": say exactly what is built in, and what stays excluded.
Example: "Secure-coding controls for <standard> are built into development. Independent testing,
verification and certification against <standard> remain outside the agreed scope."

The register is the input for a contract addendum or change note. Offer to draft it; do not draft it unasked.

## 3. Existing team work (`existing=`)

Earlier architecture pages, repository structure notes and technical overviews are **inputs, used as given**.
- Describe the real folders, apps, libraries and tools. Do not rename or restructure them.
- If two inputs disagree (for example an older and a newer structure note), use the newer one and list the
  difference under assumptions.
- Where the existing work stops (for example only sign-in and users are built), show the remaining modules as
  marked additions that follow the same conventions.
- If existing work differs from the contract, that is a row in the differences register - not something to
  hide or silently "correct".
- Never overwrite the team's files. The HLD is a new, versioned file beside them.

## 4. Customer labels (`labels=customer`)

In a customer document the internal markers `[AI]` and `[DEFAULT]` are replaced by one marker, `[S]`:

- **No marker (black):** stated in the contract, the requirements or an addendum, agreed by the client, or a
  fact about work already done.
- **`[S]` (suggestion colour):** suggested by the vendor - the client is asked to confirm. Use it for choices
  that affect the client's cost, responsibilities or scope, differ from the contract, or fill a gap the
  sources leave open.

Put `[S]` at the start of the paragraph, bullet or table cell. The renderers hide the marker and colour the
item. The cover carries the colour note (front matter `colour_note`). Keep the client's own vocabulary: if a
word is a business term for the client (for example "proposal"), do not use it for your suggestions.
Front matter `avoid_words:` lists words the customer document must not contain; `verify.py` enforces it.

## 5. Hosting options and CI/CD alternatives

- `cloud=` is the primary design. `hosting2=` adds a **second option** in §7.6 with its own diagram and a
  comparison table (what changes, who provides what, effect on NFR, contract status). Use it when the customer
  has not decided, or when the contract and the customer's statements disagree.
- `cicd=` names the standard pipeline tool; `alt=` adds one alternative in §7.9 with the reason to switch.
