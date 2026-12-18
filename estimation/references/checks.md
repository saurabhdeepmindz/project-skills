# Checks after every workbook change (scripts/check_estimate.py)

Cell addresses below are those of the template; in a sized workbook check_estimate.py finds the same cells through the
defined names (`anc.*`, `blk.*`). Recalculate first (LibreOffice headless / `/mnt/skills/public/xlsx/scripts/recalc.py <file> 150`), then run the checker on
the recalculated file. Report each line to the user; fix every FAIL before delivering.

| Check | Where | Pass |
|---|---|---|
| Formula errors | all sheets | 0 |
| 07 grand total = 08 grand total | 07 GRAND TOTAL row (C45 in v3, C49 in v4), 08 C23 | equal |
| 13 screens = 02 screens; per-module checks | 13 G49, F53:F65 | equal, all OK |
| All screens scheduled | 14 H18 | "All screens scheduled" |
| Payments | 15 F15 / G15 | 100 % |
| Team capacity vs planned effort | 11 B42 | within ±15 % |
| Architect / QA Lead named tasks | 11A D32 / D45 | within ±10 % |
| DevOps share | 08 C24 | 2–5 % |
| Reconciliation methods | 09 rows 29–31 | within ±15 % |
| Layer-share bands (advisory) | 09 rows 10–18 | report any "Outside band" |
| 11B summary | 11B K34, C36, H52 | planned + buffer = grand total; capacity within ±15 %; plan shares 100 % |
| Requirements baseline (v4) | 01A | every deliverable has a status and a basis; zero-hour rows (signed off / separate agreement) have evidence; awaiting-sign-off % between 0 and 100 % |
| Excel tables | `scripts/fix_tables.py` | no table with stale columns / autofilter |

For the budgetary workbook: 0 formula errors after recalculation; Effort totals = sum of the estimates (rounding ±1 per row);
each option's person-days = option grand total − base grand total; team sheets show the summary block; open-query counts
add up; the file opens without a repair prompt; render-check the pages (LibreOffice → PDF → look at them).
For HTML: no JS errors; at 390 px no horizontal page scroll (tables scroll inside their own box).
