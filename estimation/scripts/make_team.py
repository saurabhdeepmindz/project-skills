"""Team plan + 11B_Team_Rampup rebuild for a Deepmindz estimate workbook.

Usage:  python3 make_team.py <in.xlsx> <out.xlsx> <team.json>

team.json (all keys optional):
  "weeks":  number of weeks shown in 11B (default: computed from 00_Assumptions Sec 19, +1, at least 12)
  "team":   [["Role", "Grade", "Skills / stack", headcount, [seg1, seg2, seg3, seg4, seg5]], ...]   as many roles as the
            project needs - the role rows of 11_Team_Plan and 11B are sized to the list (size_layout.py)
  "fte":    {"24": [headcount, [seg1..seg5]], ...}  older form, keyed by the template v2 role rows 24.. (still accepted)
  "roles":  {"24": ["Role name", "Grade", "Skills / stack"], ...}       older form of renames
  "notes":  ["ramp-up note 1", ...]                                     shown under the 11B summary
  "assump": [["B147", 1], ["D147", "note"], ...]                        00_Assumptions cells to set (e.g. holiday week)
  "rd_upfront": 1.0                                                     share of 07 sections 1-5 done before sprint 1 (rest runs
            in the sprints, e.g. low-level design and test cases one sprint ahead after a short Sprint 0); plan line only
  "ver":    "v2"  and  "readme": "v2 (date): what changed"              README title version + new note on top
What it does: holiday break row (11_Team_Plan row 21) and person-weeks net of the holiday; 11B weeks 1..N with a Total
column, holiday week = 0 FTE, People on board = headcount, person-day / person-month rows, plan line, summary block
(planned effort + fixed-bid buffer = grand total; capacity as a check), stacked FTE chart and cumulative person-days chart.
Run it again after any change to the team or the timeline. Effort is never changed by this script.
"""
import sys, copy
import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL

import json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size_layout import Layout
from openpyxl.workbook.defined_name import DefinedName
src, out, cfgp = sys.argv[1:4]
C = json.load(open(cfgp, encoding='utf-8'))
wb = openpyxl.load_workbook(src)
from sheet_guides import strip_guides as _sg0; _sg0(wb)
LY = Layout(wb)
for (cell, val) in C.get('assump', []): wb['00_Assumptions'][cell] = val
T = wb['11_Team_Plan']; B = wb['11B_Team_Rampup']
TP = "'11_Team_Plan'"
if C.get('team'): LY.resize('role', len(C['team']))
ROLES = list(LY.rows('role', '11_Team_Plan')); BR = list(LY.rows('role', '11B_Team_Rampup'))
R0, RL = BR[0], BR[-1]                       # role rows of 11B (template v2: 7..18)
R = lambda x: x + (RL - 18)                  # template v2 row of 11B below the role rows -> row now
_, S1, _ = LY.anchor('seg1'); SG = [S1 + k for k in range(5)]  # segment rows of 11_Team_Plan (template: 15..19)
_, HR, _ = LY.anchor('holiday')
# ---------------- 11_Team_Plan: holiday row + person-weeks net of holiday + rebalanced FTEs
T[f'A{HR}'] = 'Holiday break inside Seg 2 (not staffed) — weeks · from wk · to wk'
T[f'B{HR}'] = '=00_Assumptions!$B$147'
T[f'C{HR}'] = '=00_Assumptions!$B$136+00_Assumptions!$B$148*00_Assumptions!$B$137+1'
T[f'D{HR}'] = f'=C{HR}+B{HR}-1'
for c in 'ABCD': T[f'{c}{HR}']._style = copy.copy(T[f'{c}{SG[4]}']._style)
KF = lambda r: (f'=E{r}*(F{r}*$B${SG[0]}+G{r}*($B${SG[1]}-$B${HR})+H{r}*$B${SG[2]}+I{r}*$B${SG[3]}+J{r}*$B${SG[4]})')
rowof = lambda k: ROLES[int(k) - 24]         # older team.json keys = template v2 rows 24..
FTE = {rowof(k): v for k, v in C.get('fte', {}).items()}
for r, v_ in {rowof(k): v for k, v in C.get('roles', {}).items()}.items():
    T.cell(r, 1).value, T.cell(r, 2).value, T.cell(r, 4).value = v_
for r, (role, grade, skills, hc, f) in zip(ROLES, C.get('team', [])):
    T.cell(r, 1).value, T.cell(r, 2).value, T.cell(r, 4).value = role, grade, skills
    FTE[r] = [hc, f]
for r in ROLES: T.cell(r, 11).value = KF(r)
for r, (hc, f) in FTE.items():
    T.cell(r, 5).value = hc
    for k, v in enumerate(f): T.cell(r, 6 + k).value = v
for (rr, txt) in C.get('skill_notes', []): T[f'D{rr}'] = (T[f'D{rr}'].value or '') + txt
LY.cell('team_note').value = ('Team capacity is compared with planned effort excluding the fixed-bid buffer (the buffer is a commercial reserve, not staffed). '
            'Seg 2 person-weeks exclude the holiday break (row 21). Keep Capacity vs estimate within ±15%: change headcount / segment FTEs (blue), not the formulas.')

# ---------------- 11B rebuild
HOL = f'AND({{c}}$4>={TP}!$C${HR},{{c}}$4<={TP}!$D${HR},{TP}!$B${HR}>0)'
A_ = wb['00_Assumptions']
def _v(c, d=0):
    v = A_[c].value
    return v if isinstance(v, (int, float)) else d
_tot = (_v('B136') + _v('B138') * _v('B137') + _v('B147') + max(_v('B140'), _v('B141')) + _v('B143') - _v('B146') + _v('B144') + _v('B145') + 1)
NW = int(C.get('weeks') or max(12, _tot)); LASTC = 2 + NW; TOTC = LASTC + 1          # weeks from column C, then Total
LC, TC = CL(LASTC), CL(TOTC)
# week columns beyond the template's: copy column C (fill right) for the header and role rows
from xlgrow import ungroup_cols
ungroup_cols(B)
_have = max(c for c in range(3, B.max_column + 1) if isinstance(B.cell(4, c).value, (int, float)) or c == 3)
from openpyxl.formula.translate import Translator
for col in range(_have + 1, LASTC + 1):
    for r in [4, 5, 6] + BR:
        s_, t_ = B.cell(r, 3), B.cell(r, col)
        v_ = s_.value
        t_.value = Translator(v_, origin=s_.coordinate).translate_formula(t_.coordinate) if isinstance(v_, str) and v_.startswith('=') else v_
        if s_.has_style: t_._style = copy.copy(s_._style)
    B.cell(4, col).value = col - 2
    B.column_dimensions[CL(col)].width = B.column_dimensions['C'].width
for _rg in list(B.merged_cells.ranges):
    if _rg.min_row > RL: B.unmerge_cells(str(_rg))
STY = {k: copy.copy(B[k.replace('19', str(R(19))).replace('21', str(R(21)))]._style) for k in ('C19', 'C21', 'A21')}
# clear old columns beyond the last week and old rows below the role rows
for row in B.iter_rows(min_row=1, max_row=max(B.max_row, R(60))):
    for c in row:
        if (c.column > LASTC and c.row >= 4) or c.row > RL:
            c.value = None; c._style = copy.copy(B['ZZ100']._style)
B._charts = []
hdr_style = copy.copy(B['A4']._style); num_style = STY['C21']; bold_lab = STY['A21']
for k in range(1, NW + 1):
    col = CL(2 + k)
    for r in BR:
        base = B[f'{col}{r}'].value
        if isinstance(base, str) and base.startswith('=') and 'IF(AND' not in base:
            B[f'{col}{r}'] = f'=IF({HOL.format(c=col)},0,{base[1:]})'
    p = B[f'{col}6'].value
    if isinstance(p, str) and 'Holiday' not in p:
        B[f'{col}6'] = f'=IF({HOL.format(c=col)},"Holiday",{p[1:]})'
B.cell(4, TOTC, 'Total')._style = copy.copy(hdr_style)
for r in (5, 6): B.cell(r, TOTC)._style = copy.copy(B['C5' if r == 5 else 'C6']._style)
for r in BR:
    B.cell(r, TOTC, f'=SUM(C{r}:{LC}{r})')._style = STY['C19']
PC = lambda c: CL(openpyxl.utils.column_index_from_string(c) - 1)
ROWS = [(R(19), 'TOTAL FTE on project (Total = person-weeks)', lambda c: f'=SUM({c}{R0}:{c}{RL})', 'sum', '0.0'),
        (R(20), 'People on board (headcount with FTE > 0)', lambda c: f"=SUMPRODUCT(({c}{R0}:{c}{RL}>0)*{TP}!$E${ROLES[0]}:$E${ROLES[-1]})", None, '0'),
        (R(21), 'Hours in week (FTE × 40)', lambda c: f'={c}{R(19)}*40', 'sum', '#,##0'),
        (R(22), 'Cumulative hours', lambda c: f'=C{R(21)}' if c == 'C' else f'={PC(c)}{R(22)}+{c}{R(21)}', 'last', '#,##0'),
        (R(23), 'Person-days in week (hours ÷ 8)', lambda c: f'={c}{R(21)}/00_Assumptions!$B$6', 'sum', '#,##0.0'),
        (R(24), 'Person-months in week (hours ÷ 168)', lambda c: f'={c}{R(21)}/00_Assumptions!$B$8', 'sum', '0.00'),
        (R(25), 'Cumulative person-days (team capacity)', lambda c: f'={c}{R(22)}/00_Assumptions!$B$6', 'last', '#,##0'),
        (R(26), 'Cumulative person-months (team capacity)', lambda c: f'={c}{R(22)}/00_Assumptions!$B$8', 'last', '0.0'),
        (R(27), 'Planned person-days in week (plan line, see block below)', lambda c: f'=IF({c}6="RA",$F${R(47)},IF({c}6="Dev",$F${R(48)},IF({c}6="Test",$F${R(49)},IF({c}6="F-UAT",$F${R(50)},IF({c}6="Go-live/HC",$F${R(51)},0)))))', 'sum', '#,##0.0'),
        (R(28), 'Cumulative planned person-days (plan)', lambda c: f'=C{R(27)}' if c == 'C' else f'={PC(c)}{R(28)}+{c}{R(27)}', 'last', '#,##0')]
for r, lab, f, tot, fmt in ROWS:
    B.cell(r, 1, lab)._style = copy.copy(bold_lab)
    for k in range(1, NW + 1):
        c = CL(2 + k); cell = B[f'{c}{r}']; cell.value = f(c); cell._style = copy.copy(num_style); cell.number_format = fmt
    t = B.cell(r, TOTC); t._style = copy.copy(num_style); t.number_format = fmt
    t.value = f'=SUM(C{r}:{LC}{r})' if tot == 'sum' else (f'={LC}{r}' if tot == 'last' else None)

thin = Side(style='thin', color='FFCBD5E1'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
NAVY = PatternFill('solid', fgColor='FF1E3A5F'); BAND = PatternFill('solid', fgColor='FFDBEAFE'); INP = PatternFill('solid', fgColor='FFFFF2CC')
def put(r, c, v, bold=False, fmt=None, fill=None, color=None, merge_to=None, wrap=False):
    r = R(r)
    cell = B.cell(r, c, v); cell.font = Font(name='Arial', size=9, bold=bold, color=color); cell.border = BOX
    if fmt: cell.number_format = fmt
    if fill: cell.fill = fill
    cell.alignment = Alignment(wrap_text=wrap, vertical='top', horizontal='left' if c == 1 else 'right')
    if merge_to:
        B.merge_cells(start_row=r, start_column=c, end_row=r, end_column=merge_to)
        for k in range(c + 1, merge_to + 1): B.cell(r, k).border = BOX
    return cell
def title(r, text):
    r = R(r)
    c = B.cell(r, 1, text); c.font = Font(name='Arial', size=10, bold=True, color='FF0B1B2E')

# summary block
D = "'08_Consolidated_Dashboard'"
title(30, 'SUMMARY — planned effort, fixed-bid buffer and grand total (person-day = 8 h; person-month = 21 days = 168 h)')
for c, h, m in ((1, '', None), (2, 'Hours', None), (3, 'Person-days', 6), (7, 'Person-months', 10), (11, 'Check', 14)):
    x = put(31, c, h, bold=True, fill=NAVY, color='FFFFFFFF', merge_to=m)
SUMR = [(32, 'Planned effort — team work, excluding the buffer', f'={D}!C21', None),
        (33, '+ Fixed-bid buffer — commercial reserve, not assigned to any role', f'={D}!C20', None),
        (34, 'GRAND TOTAL of the estimate (= planned effort + buffer)', f'={D}!C23', f'=IF(ABS(B{R(32)}+B{R(33)}-B{R(34)})<1,"OK — planned + buffer = grand total","Check")'),
        (35, 'Check: team capacity in this sheet (cumulative hours, last week)', f'=MAX(C{R(22)}:{LC}{R(22)})', None)]
for r, lab, f, chk in SUMR:
    put(r, 1, lab, bold=(r == 34), wrap=True); put(r, 2, f, bold=(r == 34), fmt='#,##0')
    put(r, 3, f'=B{R(r)}/00_Assumptions!$B$6', bold=(r == 34), fmt='#,##0', merge_to=6)
    put(r, 7, f'=B{R(r)}/00_Assumptions!$B$8', bold=(r == 34), fmt='0.0', merge_to=10)
    put(r, 11, chk, merge_to=14)
    B.row_dimensions[R(r)].height = 24
put(36, 1, 'Capacity against planned effort (target within ±15 %)', wrap=True); put(36, 2, f'=B{R(35)}/B{R(32)}-1', fmt='+0.0%;-0.0%')
put(36, 3, f'=IF(ABS(B{R(36)})<=0.15,"Within ±15 %","Rebalance the team in 11_Team_Plan")', merge_to=14)
_W7_ = wb['07_Line_Item_Estimate']; _GT = next(r for r in range(4, _W7_.max_row + 1) if str(_W7_.cell(r, 2).value or '').strip() == 'GRAND TOTAL')
put(37, 1, 'Grand total check against 07_Line_Item_Estimate', wrap=True); put(37, 2, f"='07_Line_Item_Estimate'!C{_GT}", fmt='#,##0')
put(37, 3, f'=IF(B{R(37)}=B{R(34)},"OK — ties to 07 and 08","Check")', merge_to=14)
c = B.cell(R(38), 1, 'The buffer is added to planned effort (not to capacity): planned effort + buffer = grand total. Capacity is planned slightly above the effort, so capacity + buffer would exceed the grand total — it is shown as a check only.')
c.font = Font(name='Arial', size=8, italic=True); B.merge_cells(f'A{R(38)}:{LC}{R(38)}'); B.row_dimensions[R(38)].height = 24; c.alignment = Alignment(wrap_text=True, vertical='top')

# plan-line block
title(44, 'PLAN LINE — planned effort (excl. buffer) spread over the phases, used for the cumulative chart')
for c, h, m in ((1, 'Segment', None), (2, 'Share of planned effort', None), (3, 'Planned person-days', 4), (5, 'Working weeks', None), (6, 'Person-days per week', 7), (8, 'Basis (07 line items)', 22)):
    put(45, c, h, bold=True, fill=NAVY, color='FFFFFFFF', merge_to=m)
put(46, 1, 'Split assumptions (blue): share of functional + integration testing done inside the sprints · share of UAT support in the incremental UATs · share of requirements & design done before sprint 1 (E)', wrap=True)
put(46, 2, 0.7, fmt='0%', fill=INP, color='FF1D4ED8'); put(46, 3, 2 / 3, fmt='0%', fill=INP, color='FF1D4ED8', merge_to=4)
B.row_dimensions[R(46)].height = 24
L = "'07_Line_Item_Estimate'"
# rows of the 07 lines, found by their number in column A (template v3 and v4 have different rows)
_W7 = wb['07_Line_Item_Estimate']; L7 = {}
for _r in range(4, _W7.max_row + 1):
    _k = _W7.cell(_r, 1).value; _b = str(_W7.cell(_r, 2).value or '')
    if _k is not None: L7[str(_k)] = _r
    elif 'ENGINEERING EFFORT SUBTOTAL' in _b: L7['SUB'] = _r
    elif _b.strip() == 'GRAND TOTAL': L7['GT'] = _r
c7 = lambda k: f"{L}!C{L7[k]}"
ENG = f"{L}!$C${L7['SUB']}"
RD = '+'.join(c7(k) for k in ('1', '2', '3', '4', '5'))
# share of the requirements & design work done before sprint 1 (the rest - e.g. low-level design and test cases one
# sprint ahead after a short Sprint 0 - runs inside the sprints); team.json "rd_upfront" (default 1)
put(46, 5, C.get('rd_upfront', 1), fmt='0%', fill=INP, color='FF1D4ED8')
SEG = [(47, 'Seg 1 · Requirements and design (or Sprint 0)', f'=$E${R(46)}*({RD})/{ENG}', f'={TP}!B{SG[0]}', '07 items 1–5 × up-front share'),
       (48, 'Seg 2 · Development sprints (holiday excluded)', f"=({c7('6')}+(1-$E${R(46)})*({RD})+$B${R(46)}*({c7('7.1')}+{c7('7.2')})+$C${R(46)}*{c7('8')})/{ENG}", f'={TP}!B{SG[1]}-{TP}!B{HR}', '6 + rest of 1–5 + sprint share of 7.1–7.2 + incremental-UAT share of 8'),
       (49, 'Seg 3 · Security, performance testing, last UAT window', f"=({c7('7.3')}+{c7('7.4')}+{c7('7.5')}+(1-$B${R(46)})*({c7('7.1')}+{c7('7.2')}))/{ENG}", f'={TP}!B{SG[2]}', '7.3–7.5 + rest of 7.1–7.2'),
       (50, 'Seg 4 · Final UAT', f"=(1-$C${R(46)})*{c7('8')}/{ENG}", f'={TP}!B{SG[3]}', 'rest of 8'),
       (51, 'Seg 5 · Go-live and hypercare', f"={c7('9')}/{ENG}", f'={TP}!B{SG[4]}', '9')]
for r, lab, share, wk, basis in SEG:
    put(r, 1, lab); put(r, 2, share, fmt='0.0%'); put(r, 3, f'=B{R(r)}*{D}!$C$21/00_Assumptions!$B$6', fmt='#,##0', merge_to=4)
    put(r, 5, wk, fmt='0'); put(r, 6, f'=IF(E{R(r)}>0,C{R(r)}/E{R(r)},0)', fmt='#,##0.0', merge_to=7); put(r, 8, basis, merge_to=max(8, LASTC))
put(52, 1, 'Total', bold=True); put(52, 2, f'=SUM(B{R(47)}:B{R(51)})', bold=True, fmt='0.0%'); put(52, 3, f'=SUM(C{R(47)}:C{R(51)})', bold=True, fmt='#,##0', merge_to=4)
put(52, 5, '', merge_to=7); put(52, 8, f'=IF(ABS(B{R(52)}-1)<0.0001,"OK — shares add up to 100 %","Check")', merge_to=max(8, LASTC))
put(53, 1, 'Project management, QA lead and architecture add-ons are spread over the phases in proportion (same shares).', merge_to=max(8, LASTC))

# ramp-up notes
title(40, 'RAMP-UP NOTES')
NOTES = C.get('notes', [])
for k, t in enumerate(NOTES):
    c = B.cell(R(41) + k, 1, t); c.font = Font(name='Arial', size=9); B.merge_cells(start_row=R(41) + k, start_column=1, end_row=R(41) + k, end_column=max(8, LASTC))
B['A2'] = ('FTE per week = headcount × segment FTE from 11_Team_Plan for the segment the week falls in (segments from 12_Timeline_Gantt); the holiday week is 0. '
           'Edit FTEs in 11_Team_Plan, not here. Person-day = 8 h; person-month = 21 person-days = 168 h. Summary below reconciles to the grand total incl. the fixed-bid buffer.')

# charts
ch = BarChart(); ch.type = 'col'; ch.grouping = 'stacked'; ch.overlap = 100; ch.gapWidth = 40
ch.title = 'Resource loading — FTE per role by week'; ch.y_axis.title = 'FTE'; ch.x_axis.title = 'Week'
for r in BR:
    ch.add_data(Reference(B, min_col=3, max_col=LASTC, min_row=r), from_rows=True, titles_from_data=False)
    ch.series[-1].tx = openpyxl.chart.series.SeriesLabel(strRef=openpyxl.chart.data_source.StrRef(f"'11B_Team_Rampup'!$A${r}"))
ch.set_categories(Reference(B, min_col=3, max_col=LASTC, min_row=4)); ch.width = 26; ch.height = 9; ch.legend.position = 'b'
B.add_chart(ch, f'A{R(56)}')
lc = LineChart(); lc.title = 'Cumulative person-days — team capacity against the plan'; lc.y_axis.title = 'Person-days'; lc.x_axis.title = 'Week'
for r in (R(25), R(28)):
    lc.add_data(Reference(B, min_col=3, max_col=LASTC, min_row=r), from_rows=True, titles_from_data=False)
    lc.series[-1].tx = openpyxl.chart.series.SeriesLabel(strRef=openpyxl.chart.data_source.StrRef(f"'11B_Team_Rampup'!$A${r}"))
for _s, _col in zip(lc.series, ('1D4ED8', 'D97706')):
    _s.graphicalProperties.line.solidFill = _col; _s.graphicalProperties.line.width = 28575; _s.smooth = False
lc.series[1].graphicalProperties.line.dashStyle = 'dash'
lc.set_categories(Reference(B, min_col=3, max_col=LASTC, min_row=4)); lc.width = 26; lc.height = 9; lc.legend.position = 'b'
B.add_chart(lc, f'A{R(76)}')
B.column_dimensions[TC].width = 9

# names for the checks (check_estimate.py reads them)
for nm, ref in (('anc.tr_title', f'$A${R(30)}'), ('anc.tr_sum_chk', f'$K${R(34)}'), ('anc.tr_cap', f'$B${R(36)}'),
                ('anc.tr_cap_st', f'$C${R(36)}'), ('anc.tr_plan_chk', f'$H${R(52)}')):
    if nm in wb.defined_names: del wb.defined_names[nm]
    wb.defined_names[nm] = DefinedName(nm, attr_text="'11B_Team_Rampup'!" + ref)

# README version + note
import re
RM = wb['README']
if C.get('ver'): RM['A1'] = re.sub(r'· v\d+', '· ' + C['ver'], RM['A1'].value, count=1)
if C.get('readme'):
    notes = [(RM.cell(k, 2).value, RM.cell(k, 3).value) for k in range(49, 70)]
    n = max([i for i, x in enumerate(notes) if x[1]] or [-1]) + 1
    for i in range(n, 0, -1):
        RM.cell(49 + i, 2).value, RM.cell(49 + i, 3).value = notes[i - 1]
        RM.cell(49 + i, 2)._style = copy.copy(RM.cell(49, 2)._style); RM.cell(49 + i, 3)._style = copy.copy(RM.cell(49, 3)._style)
    RM.cell(49, 2).value = '•'
    RM.cell(49, 3).value = C['readme']
from sheet_guides import strip_guides as _sg, apply_guides as _ag; _ag(wb)
wb.save(out); print('saved', out)
