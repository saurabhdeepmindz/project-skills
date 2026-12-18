# Pitfalls already hit (read before editing a workbook)

- **openpyxl Excel tables:** never just change `table.ref` — autoFilter and tableColumns go stale and Excel shows
  "We found a problem with some content". Re-create the table or run `scripts/fix_tables.py <file>` before delivering.
- **Line charts lose their colour** after LibreOffice recalculation (lines become invisible in Excel). Always set an explicit
  `solidFill` and width on every line series (make_team.py and build_budgetary.py do).
- **openpyxl drops nothing it can read but keeps charts and images**: load → edit → save is fine; do not rebuild a workbook
  from scratch to change a few cells.
- **Merged cells:** unmerge a region before clearing or rewriting it (`MergedCell` values are read-only).
- **Labels starting with "="** are read as formulas (`#VALUE!`). Never start a label with "=", "+" or "-".
- **Cached values:** scripts that read values (`data_only=True`) need a recalculated file; a file saved by openpyxl has no
  cached values until LibreOffice / Excel recalculates it.
- **Files open in Excel on the user's PC are locked** — save under a new name and ask the user to close the file.
- **Excel lock files** (`~$...xlsx`) are left behind by Excel; ignore them.
- **Sheet names** max 31 characters; no `/ \ ? * [ ]`.
- **Team weeks:** 11B shows weeks 1..N (N from the timeline, +1). After changing the timeline, re-run make_team.py.
- **Holiday break:** a full-week break shifts later sprints (12_Timeline) and is not staffed (11 row 21, 11B). Do not add one for
  single public holidays.
- **Option twins:** if the option's team is not increased, its effort is silently absorbed by the base team's spare capacity —
  always add the option's own people.
- **Rounding:** person-days are rounded per phase; totals may differ by one from the grand total ÷ 8.
- **Do not reword customer queries**; copy them. Do not publish customer data in a generic template.
- **Sizing:** never insert or delete rows by hand in code — openpyxl leaves every formula pointing at the old place. Use
  `size_layout.py` (Layout.resize / resize_sprints / resize_weeks) or `xlgrow.py`; they move formulas, totals, merged
  cells, conditional formats, validations and names together. Grow from a template-sized block (2+ rows).
- **Row numbers move:** after sizing, a cell is no longer at its template address. Scripts find rows through the names
  (`blk.*`, `anc.*`) and the codes in 12 column A; `CELLS` in project.py uses the sized coordinates
  (`size_layout.py <file> --show`). Do not hard-code a template row number in a new script.
- **DevOps table:** its last row is production cutover (07 line 9.2 reads it) — keep it last.
- **Older project files** (`MODULES` keyed by 02 rows, `DEVOPS` keyed by 06 rows, milestone links like `=D19`, team.json
  `fte` keyed by rows 24–35) still work; new files use the list forms.
- **Fixed parts may change per project:** where the template keeps a fixed structure (06 Table 2, the cutover row, 07 /
  08 / 09 lines, 11 segments), a project may change it — then update the formulas that read those rows too, recalculate,
  run check_estimate.py and note it in README (sheet-guide.md, "Fixed parts").
- **Milestones are linked to 12:** a new milestone needs a link to the 12 row whose end it marks; after a change of the
  sprints or UAT windows, check every milestone link.

- Template v4 moved the 07 rows (new lines 1.4–1.6 and 2.2): grand total is row 49, 7.1 row 31. Scripts find 07 lines by
  their number; `CELLS` in project.py must use the v4 coordinates (e.g. 7.2 label B32, 8.1 label B37).
- 01A: do not set signed-off items to zero hours without evidence; "Done, awaiting sign-off" is paid at the effort % unless
  the user decides to treat it as an investment. Keep the test strategy in one place (QA lead add-on or RB-14, not both).
- Template v5 renumbered the 01A codes (RB-01..RB-22, default artefact list); a v4 project file's BASELINE must be
  re-keyed (e.g. v4 RB-06 backlog -> v5 RB-10 epics + RB-11 user stories; v4 RB-09 UX -> RB-08 wireframes + RB-09 mock-ups).
- Legends sit to the right of each table: scripts strip them before sizing and re-apply them last
  (sheet_guides.strip_guides / apply_guides) — a custom script that inserts rows must do the same.
