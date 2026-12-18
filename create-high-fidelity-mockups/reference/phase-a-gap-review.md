# Phase A - per-IA gap review

Goal: when the team gets the review document, every question in it is one only they can answer, and everything else is
already fixed in the wireframes. One document per IA. Never start Phase B on an IA whose review is not answered.

## 1. Read everything of the IA

- The IA diagram: menu groups, screens, landing page, the role(s), what is reached from other IAs.
- Every IA workflow page of the IA (and the shared ones it lists): each human step, the screen and state it names,
  decisions, loops, hand-overs to other IAs.
- Every wireframe of the IA in all states and in the annotated view: callouts, notes, open points (a), (b) ...,
  customer queries (CQ-nn), "what is deliberately missing".
- What earlier reviews already decided (project notes, tracker): do not ask twice; reference the earlier id.

## 2. The checks (write each finding down with the screen and state)

| Check | Typical finding |
|---|---|
| Every human workflow step names a screen and a state that exists | a step "consult one more person" with no state drawn |
| Every IA item is drawn | an IA report listed but no result drawn |
| Every screen of the IA folder is the right variant | a shared copy still carries another role's header or actions |
| Shared screens exist in this IA's folder | a wireframe linked from the IA page missing from the folder |
| Header and menu match the IA and the login decisions | no role switcher, no bell, wrong menu |
| States that every list / form needs | empty, error, read-only, locked, overdue, sent back, closed |
| Who sees what (access per role) is drawn | the auditor's read-only view missing |
| Hand-overs to other IAs are reachable | a capability IA with no menu item or card anywhere |
| Rules a screen relies on are stated | reminders, time limits, who can reassign, retention |

## 3. Fix now or ask

**Fix now** (no decision needed, the answer is in the FRD / IA / another review): missing states, missing copies, header
and menu slips, typos in the IA picture, a link to the read-only view. Back up the files first (outside the project
folder), change only the IA-folder working copies, never the contract baseline, add a note on the wireframe, and log it
as `<X>-G<n>` with "Fixed <date>: ...".

**Ask** (someone must own the answer): rules (who may, how long, how many), scope (is it in Phase 1), visibility, what a
role may do, anything that changes effort. Each becomes `<X>-D<n>`.

Id letters: pick one letter per IA and keep it for the whole project (e.g. P = First Processor, S = Second Processor,
T = Terminator, F = Finance, A = AWI assignee, D = Discussion, R = Report Viewer). Record them in the tracker Glossary.

## 4. The decision rows - write them so they can be answered in one line

- **Decision**: the question in plain words ("Who can be consulted").
- **Detail**: where it shows (screen, state, open point) and why it matters.
- **Suggested response**: "Choose one:" with 2-3 options, the recommended one first and starting with "Accepted — ...",
  and "Other: …". For a list (notifications), one line "Accepted / edit — <the list>".
- A customer query from the wireframes that is taken in keeps its CQ id in the Detail ("CQ-04").
- Do not ask what another review already asks - reference it (`See FP P6`).

## 5. The document (`scripts/review_doc.py build review.json out.docx`)

Sections: 1 workflow <-> wireframe check (per workflow: wireframes, status, team input), 2 decisions needed, 3 gaps in the
wireframes (fixed ones say "No input needed — fixed"), 4 dependencies on other IAs' screens, 5 what was changed (and
in which copies). Yellow Team input cells. Name: `<Project>_<IA>_Wireframe_Review_<date>.docx` in the review folder; the
team returns it with a suffix (initials), e.g. `-AB.docx`, in a Team-Feedback folder.

## 6. Record

TODO "<IA> review - team input" (Source = the decision ids, with "Source — what it means" and a plain-English line),
Change_Log entry for the fixes, project note `<ia>-wireframe-review.md` (what was fixed, what is asked, backups).
Tell the user: what was checked, how many fixed, how many questions, where the document is.
