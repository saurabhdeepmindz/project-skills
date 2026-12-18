# API contract conventions (template)

Reusable for any API project; no project names. Used in step 3 of `create-openapi-contract`. Replace every `{{placeholder}}` from the HLD; mark a value nobody stated as `{blue}Suggested - to confirm{/blue}`. The shared parts below go into the `components` of the OpenAPI file once; operations point at them with `$ref`.

## 1. Fixed facts of the contract file

| Item | Rule | Source |
|---|---|---|
| OpenAPI version | 3.1.0 | skill |
| Title and version | `info.title` = `{{product}} API`; `info.version` = the contract version (semantic: MAJOR is the path prefix, for example `1.x.y` under `/api/v1`) | HLD {{section}} |
| Base path | `{{/api/v1}}`; every path starts with it | HLD {{section}} |
| Servers | none listed with a real address; the page shows paths only | skill |
| Tags | one tag per API group: {{list of groups}} | HLD {{section}} |
| Contract ID | `x-contract-id: API-<AREA>-nn`, unique, permanent | skill |
| Extension fields | `x-contract-id`, `x-frd` (list of requirement IDs), `x-screens` (optional list), `x-status` (`draft`, `detailed`, `built`, `removed`), `x-owner-story` (set when stories exist), `x-public` (only with a reason), `x-async` (true when it returns 202), `x-list` (true on list operations), `x-idempotent` (`not-needed: <reason>` when a write needs no key) | skill |

## 2. Shared components (write once in `components`)

### 2.1 Envelope
Every success body is `{ "data": ..., "meta": { ... } }`; an error body is `{ "error": { ... } }` (HLD {{section}}). `meta` carries paging and the request identifier.

### 2.2 Error body (schema `Error`)
| Field | Type | Rule |
|---|---|---|
| `error.code` | string | A fixed code from the code list of the project, upper snake case |
| `error.message` | string | Plain language; no stack, path, query or library name (security baseline) |
| `error.request_id` | string | Same value as the `X-Request-Id` response header |
| `error.fields` | array of `{name, message}` | Present on validation errors only |

### 2.3 Standard error responses (component responses; every operation references the ones that apply)
`400` bad request · `401` not signed in · `403` not allowed · `404` not found · `409` conflict · `413` too large · `422` validation failed · `429` rate limit passed · `500` server error · `503` not ready. Each uses the `Error` schema. {{add or remove codes as the HLD states}}

### 2.4 Parameters
| Name | In | Rule |
|---|---|---|
| `Idempotency-Key` | header | On every `POST`, `PUT` and `PATCH`; a repeat returns the first result (HLD {{section}}) |
| `limit` | query | Integer, default {{n}}, maximum {{n}} {blue}Suggested{/blue} |
| `cursor` | query | Opaque string from `meta.next_cursor` |
| `sort` and filters | query | Only fields listed in the operation; others are refused |

### 2.5 Response headers
`X-Request-Id` on every response; rate-limit headers {{names}} on every authenticated response; `Deprecation` and `Sunset` on a deprecated operation (rules paper).

### 2.6 Security schemes
{{access key in a header (name); bearer token for console users; the tenant is taken from the proof of identity, never from the path or body}}. A public operation sets `security: []`, `x-public: true` and states why in its description.

### 2.7 Asynchronous work
An operation that starts background work returns `202` with a body `{ "data": { "job_id": ... } }` and the status path; it sets `x-async: true`.

### 2.8 Webhooks
Described in the top-level `webhooks` object, one entry per event, each with `x-contract-id`. Every delivery carries a signature header and a timestamp; a delivery older than {{minutes}} or repeated is refused by the receiver (security baseline SC-A08-07). The payload is the same envelope as the API.

## 3. How an operation is written

```json
"/documents": {
  "post": {
    "operationId": "createDocument",
    "tags": ["Documents"],
    "summary": "Upload a document",
    "description": "In plain words: ...",
    "x-contract-id": "API-DOC-01",
    "x-frd": ["FR-001"],
    "x-screens": ["WF-24"],
    "x-status": "draft",
    "x-async": true,
    "parameters": [{ "$ref": "#/components/parameters/IdempotencyKey" }],
    "responses": {
      "202": { "description": "Accepted; job started" },
      "401": { "$ref": "#/components/responses/Unauthorized" },
      "422": { "$ref": "#/components/responses/ValidationFailed" },
      "default": { "$ref": "#/components/responses/ServerError" }
    }
  }
}
```

## 4. Naming
Paths are plural nouns in kebab-case; path parameters are `{thing_id}`; JSON fields are `snake_case` {{or camelCase as the HLD states}}; `operationId` is camelCase verb plus noun and unique; enum values are lower snake case.

## 5. What a draft operation may leave out
Request and response bodies of an operation whose story does not exist yet. It then says in its description "Detail follows with story <area>" and keeps `x-status: draft`. It may never leave out the method, path, tag, `x-contract-id`, `x-frd`, security entry or error responses.
