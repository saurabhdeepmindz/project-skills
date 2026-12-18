# Content rules

How discussion becomes document. Read once per session.

## The colour convention - the core rule

| Colour | Used for | In the master |
|---|---|---|
| Black | Said in the meeting, or read off a source document on screen | `kind: "black"` (default) |
| Blue italic | Analyst inference - field descriptions, `Note:` commentary, rationale | `kind: "blue"` / `kind: "note"` |
| Navy | Headings, requirement labels, table headers, TOC | rendered |
| Dark teal | Layman Description - plain language plus a worked example | `layman[]` |
| Grey | Figure captions, cover labels, `[rev N]` markers | rendered |

A reader must be able to tell at a glance what came from the client and what came from you.
If a requirement is black but rests on your inference, say so in an adjacent blue note.
Workbook or slide text read off the shared screen is black - it is a source document.

## Sections

Pattern, fixed: `X.1 Overview` -> `X.2 Layman Description` -> `X.3 Functional Requirements`
-> `X.4+` reference tables -> unnumbered `Amendments from Session NN`. Sections 1 and 2 are
always Introduction and Definitions; requirement sections start at 3. Section headings carry
the FR families: `3. FR-001: Data Upload Settings`, `4. FR-002 / FR-003: OOQ Rule Settings`.

**Overview** carries the reasoning. Where the meeting explained *why* a rule exists - a
business constraint, an operational reality, a supplier behaviour - write it here. It is what
stops the implementation team reopening a settled decision. Cite timestamps as `(S01 04:33)`.

## Requirements

`FR-0NN.n` - one family per capability, `.n` per rule. Text is the requirement, positively
stated, with its timestamp. Decisions reached in the meeting become a requirement *and* a
`Decision`-priority open issue for traceability. Points left undecided are issues only.

**Correct in place, then explain.** When a session changes something already written:
`m.override(...)` rewrites the text and logs was/now/reason; add an amendment subsection to
the section pointing at Appendix A; search the whole master for the same defect in a table
row or definition and fix that too (`override_definition`, or edit the table row and note it
in the amendment). State the resulting rule positively - if a table row goes, nothing is
left to infer it from.

**Later session wins by default.** Present every override in the plan as "was -> now,
because" so the user can reverse it or send it to Open Issues as "both still open".

**Rejected alternatives.** When an idea was floated and dropped within a session, log it with
`reject_alternative` and the reason. It is what stops the point being reopened. Propose each
in the plan; the user may strike ones not worth recording.

**Reverts.** `override()` detects when the new wording equals an earlier one and records
`type: revert` naming the session that first wrote it. Say so in the amendment too.

**Deduplicate.** Where a session restates behaviour already captured, cross-reference instead
of repeating. Review sessions restate a great deal; "no new sections" is a correct outcome.

**Truncation.** Where the transcript cuts off, log an issue with the timestamp and the partial
wording. Never complete the thought.

## Layman Description (when `meta.layman` is true)

One block per capability in the section; each block is an explanation plus a worked example.

- **Explanation**, 700-850 characters (verifier accepts 500-1000). Start from something the
  reader already knows - a paper register, a courier at the door, a shopping bill. Say what
  the capability does and *why it is built that way*.
- **Example**, 350-450 characters (verifier accepts 250-600). Real numbers, real names, a real
  sequence. Where it helps, show what goes wrong without the capability.
- **Lead-in** names the capability and ends with ` - `; when two capabilities share a name,
  append the requirement reference: `Gate Entry Creation (FR-001.12) - `. Omit the lead when
  the section has a single capability.
- **No system vocabulary.** The verifier rejects `meta.jargon_terms` and the always-banned
  list. Write "already on order" not "OOQ", "goods received note" not "MRN". Set
  `jargon_terms` on the first run to every abbreviation in the Definitions table.
- Keep names and numbers consistent across sections (one fictional dealer, the same part
  numbers) and do not reuse an analogy; record the analogies used in `project-status.md`.
- Verbal-only sessions make the examples more important, not less - hold them to full length.

## Screens and field references

For each screen shown, a table `Field | Control Type | Description` (`col_styles`
`["black","black","blue"]`, widths `[2600, 2800, 4680]`) preceded by a blue note saying what
the screen is *for*. Screen numbering collides easily (`13A` vs `13a`); source labels beat
analyst labels, but where a source label collides with one in the document, assign a fresh
family and log the relabelling as an issue.

**Verbal-only sessions.** The image step yields zero frames; say so in the plan. Produce a
field table only where the discussion named fields explicitly, with a blue note "fields as
described verbally; screen not seen". Where a screen was clearly discussed but not shown,
log one issue per screen: "Screen X discussed but not shown; field reference to be completed
when a capture is available." Everything else is unchanged.

## Open issues

`OI-0NN`, continuous across sessions, grouped by originating session. Priority `High`,
`Medium`, `Low` or `Decision`. Each stands alone: what is unresolved, what was said, what
must be decided, which requirements it bears on. Reuse the owner labels already in the table
(`<Client> - <Name>`, `<Vendor> - <Name>`). A resolved issue stays in the table with
`Resolved in Session NN: ...`; it is never removed.

## Action items (Appendix C)

A task a named person committed to do after the meeting - "I will send the three files",
"please share the rules", "we will check feasibility and revert", "let us meet again next week".
Record as `AI-0NN` with task, owner (the person who committed, in the document's owner
labels), session, timestamp and due date if one was said. Not an open issue: an issue is an
undecided point about the system; an action item is work for a person. When a later session
shows the task done, `close_action_item` with the outcome - never delete. Where the speaker is
unclear, owner is the organisation ("Client - presenter") and the plan says so.

## Traceability

Every session entry carries `meeting_date` (the original meeting, not the capture) and `span`.
Every requirement carries `session` and `ts`. The renderers derive from these the per-section
"Source: Session NN (date, span)" line and Appendix B (Requirement Provenance); they are never
written by hand. A requirement moved or rewritten keeps its original `session`; the revision
trail records the later one.

## Every run also updates

Scope bullets (intro.scope) · definitions (new terms, and `override_definition` for changed
ones) · session entry (with crop boxes) · one history row via `bump_version` · amendments for
every override. The renderers rebuild cover, TOC and headings from the master, so there is
nothing to patch by hand.
