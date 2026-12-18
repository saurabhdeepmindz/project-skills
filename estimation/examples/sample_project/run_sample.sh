#!/usr/bin/env bash
# End-to-end run of the sample project: internal estimate + option twin + budgetary workbook + Gantt + HTML pages.
# Usage: bash run_sample.sh [output_dir]      (needs python3 + openpyxl, LibreOffice; Playwright for PNG / checks)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; S="$HERE/../../scripts"; T="$HERE/../../template/Deepmindz_Estimation_Toolkit_Template_v5.xlsx"
OUT="${1:-$HERE/output}"; mkdir -p "$OUT"
RECALC="${RECALC:-/mnt/skills/public/xlsx/scripts/recalc.py}"
recalc() { if [ -f "$RECALC" ]; then python3 "$RECALC" "$1" 150 >/dev/null; else soffice --headless --convert-to xlsx --outdir "$OUT/_recalc" "$1" >/dev/null && mv -f "$OUT/_recalc/$(basename "$1")" "$1"; fi; }
BASE="$OUT/Deepmindz_Estimation_SampleCo_FieldService_Phase1_v1.xlsx"
OPT="$OUT/Deepmindz_Estimation_SampleCo_FieldService_Phase1_v1-offline-option.xlsx"
# 1. internal estimate
python3 "$S/build_estimate.py" "$HERE/project.py" "$T" "$OUT/_a.xlsx"
python3 "$S/make_team.py" "$OUT/_a.xlsx" "$OUT/_b.xlsx" "$HERE/team.json"
python3 "$S/import_queries.py" "$OUT/_b.xlsx" "$OUT/_c.xlsx" "$HERE/SampleCo_Queries_v1.xlsx" --sheet "Open questions" --customer SampleCo
python3 "$S/add_module_map.py" "$OUT/_c.xlsx" "$BASE" "$HERE/module_map.json" v1
recalc "$BASE"; python3 "$S/fix_tables.py" "$BASE"; python3 "$S/check_estimate.py" "$BASE"
# 2. option twin (offline mode)
python3 "$S/build_estimate.py" "$HERE/project_option_offline.py" "$T" "$OUT/_d.xlsx"
python3 "$S/make_team.py" "$OUT/_d.xlsx" "$OUT/_e.xlsx" "$HERE/team_option_offline.json"
python3 "$S/import_queries.py" "$OUT/_e.xlsx" "$OPT" "$HERE/SampleCo_Queries_v1.xlsx" --sheet "Open questions" --customer SampleCo
recalc "$OPT"; python3 "$S/check_estimate.py" "$OPT"
# 3. Gantt + budgetary workbook
python3 "$S/make_gantt.py" "$OUT/gantt.png" --est "Field Service Portal|$BASE|0" --holidays "$HERE/holidays_india_2027.json" --title "Programme: kick-off 4 Jan 2027 → go-live 14 May 2027" || echo "(Gantt PNG skipped — Playwright not available)"
EST_DIR="$OUT" python3 "$S/build_budgetary.py" "$HERE/budget_config.py" "$OUT/SampleCo_FieldService_Budgetary_Estimate_v0.1.xlsx"
recalc "$OUT/SampleCo_FieldService_Budgetary_Estimate_v0.1.xlsx"; python3 "$S/fix_tables.py" "$OUT/SampleCo_FieldService_Budgetary_Estimate_v0.1.xlsx"
# 4. HTML pages
python3 "$S/sheet_to_html.py" "$BASE" 11B_Team_Rampup "$OUT/team-rampup-internal.html"
python3 "$S/sheet_to_html.py" "$OUT/SampleCo_FieldService_Budgetary_Estimate_v0.1.xlsx" "Portal-Team Loading" "$OUT/team-loading.html"
python3 "$S/queries_to_html.py" "$HERE/SampleCo_Queries_v1.xlsx" "$OUT/open-questions.html" --title "SampleCo — Open questions" --xlsx-link SampleCo_Queries_v1.xlsx
rm -f "$OUT"/_?.xlsx; echo "Done: $OUT"
