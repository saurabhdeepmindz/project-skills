# Linking a new IA set into the others, and the checks

An HF set is not done when its own pages work: reviewers arrive from the login, from other roles' menus, cards and
notifications. Do every row that applies, every time.

## Linking checklist

| Where | What to add or change |
|---|---|
| Login set | the demo account(s) for this IA (same code, name, roles everywhere); the landing page per workspace (the role's dashboard); a per-user home when one user lands elsewhere (e.g. a final approver); the demo-accounts table on every login page |
| Shells of other IAs | a menu item for this IA where the IA diagram says it is reached from (capability IAs, "Reports" with a role `need`); workspace-switcher entries pointing at this IA's landing page |
| Dashboards of other IAs | a card or "Pending for you" panel when a decision says so (e.g. "Instructions I track", "discuss requests") |
| Pages of other IAs | deep links into this IA's states (`HF-X-34-....html#overdue`) instead of links to wireframes |
| Texts in other IAs | rules a decision changed (an Out-of-office page that said "not delegated" when the answer says "delegated") |
| Notifications | every bell entry opens the page AND the state it talks about |
| Viewer | the HF root index lists the new folder and pages (`update_viewer.py`, or add entries to the project's own viewer) |
| Wireframe copies | every wireframe the review / mapping pages link to exists in this IA's `wireframes/` |

Patch other IAs' files **in place** (python read-modify-write with an exact-match assert), after a backup; if a set's
build sources exist, apply the same change there so the next build does not undo it.

## Checks (run both; fix; run again)

```bash
node scripts/shoot_states.js <HF root>/<IA folder> <shots dir> --sizes 1440x900,390x844
python scripts/check_links.py <HF root>          # ALL folders, not only the new one
```

- Look at the pictures (make a montage of 3-4 per image to save time): right state, dialog open where expected, nothing
  cut off, no overlapping text, menus and header right for the user, the decision text where it belongs.
- `report.json` lists page errors and horizontal overflow per state; both must be empty.
- `check_links.py` must report 0 broken links. A missing wireframe copy or a renamed page in another IA shows up here.
- Spot-check the flows a reviewer will try first: sign in as each demo user -> landing -> the new menu item -> a state
  -> back.

## Publishing

When the user deploys the HF root (e.g. a static host), run `check_links.py` first: a missing file breaks the deploy
review. Do not deploy unless asked.
