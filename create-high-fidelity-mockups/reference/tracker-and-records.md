# Tracker and records

One workbook for the project (TODO, Glossary, RTM, Change_Log; `scripts/tracker.py init` creates it). Write by column
name (`tracker.py add`); columns may be reordered or added by the user.

## TODO columns

ID · Raised on · Source / item · **Source — what it means** · Item · Action needed · **Action Description-Layman** ·
Artifacts affected · Category · Priority · Owner · Status · Target · Closed on · Notes

- **Source — what it means** spells out every code in the source: "K-02 = Addendum 10 (Report Viewer / Auditor), item
  02: landing page". A reader who has never seen the code understands the row.
- **Action Description-Layman**: one or two plain sentences, no codes or system words ("Let the IT team switch report
  exports on or off per role, and record every export").
- Artifacts affected: every file / screen / document that must change. Close the row only when all of them are done.
- Owner: a person or "<Customer>". Target: a meeting, a batch or a date.

## When to write what

| Moment | Records |
|---|---|
| Phase A sent | TODO "<IA> review - team input"; Change_Log for the fixes; project note |
| Phase B done | close the review TODO (Closed on, Notes: what was applied); Change_Log "<IA> review answered and HF built" (decisions in one line each, impact); RTM rows (screen, wireframe, HF id, HF file); follow-up TODOs; project note |
| Typical follow-up TODOs | addendum update with the decisions; wireframe updates for the decisions; admin settings (timings, permissions, templates) the decisions need; FRD text a decision changed; conflicts to confirm with the customer; team review of the HF set |
| New code family | a Glossary row (prefix, meaning, example) |

## Project notes

One note per IA (`<ia>-wireframe-review.md`): fixed gaps, decisions and answers, what was built (screens and states),
links made, backups, tracker ids. Keep a `tracker-layout.md` note when the workbook layout changes.

## The reply to the user

Short: are all queries answered (and which needed care), what was built, what was linked in other sets, what was
checked, the new TODO ids with one line each. No step-by-step recap.
