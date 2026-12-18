---
name: maintain-decision-register
description: Keep the decision register of a project from one JSON file: decisions taken, assumptions and confirmations we made on the client's behalf (shown blue until confirmed), and open points. Seeds from the HLD gaps-and-assumptions lists, adds and closes rows, makes the two pages (taken, pending), and checks them. Version 1.0 (12 Dec 2026).
---

# maintain-decision-register (v1.0)

Step S47. Generic: no client or project names. Rule: this skill never invents a decision; every row comes from a document, a person's answer, or `add` with a named decider.

## Model
`ToDo/decisions.json` is the truth. `ToDo/DECISIONS-TAKEN.md/.html` and `ToDo/DECISIONS-PENDING.md/.html` are made from it (never edited by hand). Each row: ID `DEC-nn`, kind (decision, assumption, confirmation, open), title, detail, status, decided by, date, source (the HLD or other ID), affects, owner, needed by, re-check, superseded-by.

| Status | Meaning |
|---|---|
| Taken | Decided and final on our side; needs who and when. |
| Suggested | We decided on the client's behalf; shown in blue until the client confirms. |
| Pending | Open; no answer yet; needs an owner. |
| Superseded | Replaced by a later decision (named); kept for history. |

## How to run
1. **Seed once:** `python -I scripts/decisions.py seed --project <root> --hld <hld.md>`. Reads the HLD appendix lists G.1 open design decisions (a row the product owner decided becomes Taken, or Suggested when it says "to confirm"; others Pending), G.2 assumptions (Suggested), G.4 differences (Taken, with the decider and date), G.5 confirmations (Suggested). Refuses to replace an existing register without `--force`.
2. **Add:** `decisions.py add --title ... --status Pending --owner ... --source ...`.
3. **Close:** `decisions.py close --id DEC-nn --status Taken --by <who> --date <d> [--note ...]`. A client confirmation turns a Suggested row into Taken. It prints the re-check list: the person then runs `pipeline.py reopen` for any signed-off step the decision changes and updates the named documents; this skill edits none of them.
4. **Render:** `decisions.py render` (also run after every change).
5. **Check:** `python -I scripts/check_decisions.py --project <root> --hld <hld.md>`: unique IDs, valid statuses, Taken rows have decider and date, replacements exist, sources exist in the HLD, pages match the JSON; warns on Suggested rows older than 30 days and Pending rows with no owner.

Each change archives the previous JSON in `ToDo/archive/`. After a change, run the pipeline refresh, export and status as usual, and show the result before marking the step Done.

## Limits
- The seed reads the HLD tables by their headings (G.1, G.2, G.4, G.5); another layout needs the reader adapted.
- Suggested versus Taken in the seed comes from wording ("[S]", "to confirm", "decided by the product owner"); check the first render by eye.
- The check proves sources exist, not that the affected documents were updated; that stays a person's step.
