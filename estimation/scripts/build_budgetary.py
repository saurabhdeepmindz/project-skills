"""Builds the customer-facing BUDGETARY ESTIMATE workbook — an independent Excel file with values copied from the internal
estimate workbook(s). No links to the internal files; no hours, grades or rates (customer-safe by default).

Usage: python3 build_budgetary.py <budget_config.py> <out.xlsx>
The estimate workbooks named in the config must be RECALCULATED first (cached values are read).
See examples/sample_project/budget_config.py for every variable and references/budgetary-workbook.md for the rules.

Sheets: Summary · Scope · Sizing · Effort · Commercials · Timeline · <component>-Team Loading (+ one per option) · Not included ·
<Client> provides · Assumptions · Terms · Delivery approach · Open queries · Open queries list
"""
import sys, os, re, runpy
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.drawing.image import Image as XImage
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.series import SeriesLabel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase_effort import phases, PH
from size_layout import Layout

from build_budgetary_rows import rows12 as _rows12

def _team_rows(path):
    """(role rows of 11B, function: template v2 row below the roles -> row now) of a sized estimate."""
    wb_ = openpyxl.load_workbook(path, data_only=True); L_ = Layout(wb_)
    br = list(L_.rows('role', '11B_Team_Rampup'))
    return br, (lambda x: x + br[-1] - 18)

C = runpy.run_path(sys.argv[1]); OUT = sys.argv[2]
META = C['META']; VER, DATE = META.get('version', 'v0.1'), META.get('date', '')
CLIENT = META['customer']; SOLUTION = META.get('solution', META.get('project', ''))
CUR = META.get('currencies', ['INR (₹)', 'AED', 'USD'])
PHFMT = '#,##0;-#,##0;"[ to be filled ]"'

# ---------------- effort from the estimates
PD = lambda h: round(h / 8)
EFF = {}
for comp in C['COMPONENTS']:
    if comp.get('split_rows'):
        kw = [k.lower() for k in comp.get('split_integ', [])]
        res, _ = phases(comp['workbook'], fdsl_rows=set(comp['split_rows']), default='REST',
                        fdsl_integ=lambda tag, name, kw=kw: any(k in str(name).lower() for k in kw))
        EFF[comp['key']] = res['FDSL' if comp.get('part') == 'split' else 'REST']
    else:
        EFF[comp['key']] = phases(comp['workbook'])[0]['Module']
OPTS = []
for o in C.get('OPTIONS', []):
    a = phases(o['workbook'])[0]['Module']; b = phases(o['base_workbook'])[0]['Module']
    OPTS.append(dict(o, eff={p: a[p] - b[p] for p in PH}))
EFFPD = {k: sum(PD(v) for v in ph.values()) for k, ph in EFF.items()}
for o in OPTS: o['pd'] = sum(PD(v) for v in o['eff'].values())

# ---------------- styles / helpers
NAVY = PatternFill('solid', fgColor='FF0B1B2E'); HEAD = PatternFill('solid', fgColor='FFE2E8F0'); BAND = PatternFill('solid', fgColor='FFDBEAFE')
PRIO_FILL = ['FFFDE2E1', 'FFFEF3C7', 'FFDCFCE7']   # High / Medium / Low
INP = PatternFill('solid', fgColor='FFFFF2CC'); TOT = PatternFill('solid', fgColor='FFF1F5F9')
thin = Side(style='thin', color='FFCBD5E1'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k)
WRAP = Alignment(wrap_text=True, vertical='top'); CEN = Alignment(horizontal='center', vertical='top', wrap_text=True)
wb = openpyxl.Workbook(); wb.remove(wb.active)

def sheet(name, title, sub, widths):
    ws = wb.create_sheet(name[:31]); ws.sheet_view.showGridLines = False
    for k, w in enumerate(widths, 1): ws.column_dimensions[CL(k)].width = w
    n = len(widths)
    ws.cell(1, 1, title).font = F(size=14, bold=True, color='FFFFFFFF')
    for k in range(1, n + 1): ws.cell(1, k).fill = NAVY
    ws.row_dimensions[1].height = 26
    ws.cell(2, 1, f'{CLIENT} · {SOLUTION} · Budgetary estimate {VER} · {DATE} · {META.get("prepared_by", "Deepmindz Innovations")}').font = F(size=9, color='FF64748B')
    if sub:
        c = ws.cell(3, 1, sub); c.font = F(size=9, italic=True); c.alignment = WRAP
        ws.merge_cells(start_row=3, start_column=1, end_row=3, end_column=n)
        ws.row_dimensions[3].height = max(15, 13 * (len(sub) // int(sum(widths) * 1.1) + 1))
    return ws
def hdr(ws, r, cols):
    for k, h in enumerate(cols, 1):
        c = ws.cell(r, k, h); c.font = F(size=9, bold=True); c.fill = HEAD; c.border = BOX; c.alignment = WRAP
def put(ws, r, vals, bold=False, fill=None, center_from=None):
    for k, v in enumerate(vals, 1):
        c = ws.cell(r, k, v); c.border = BOX; c.alignment = WRAP; c.font = F(size=9, bold=bold)
        if fill: c.fill = fill
        if center_from and k >= center_from: c.alignment = CEN
def band(ws, r, text, n):
    ws.cell(r, 1, text).font = F(size=9, bold=True)
    for k in range(1, n + 1): ws.cell(r, k).fill = BAND; ws.cell(r, k).border = BOX
def label(ws, r, text): ws.cell(r, 1, text).font = F(size=11, bold=True, color='FF0B1B2E')
def note(ws, r, text, n):
    c = ws.cell(r, 1, text); c.font = F(size=9); c.alignment = WRAP
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
    ws.row_dimensions[r].height = max(15, 12.5 * (len(text) // 120 + 1))
def lines(n): return 15 * n + 4
def rows_table(ws, start, rows, first_bold=True):
    r = start
    for row in rows:
        if row is None: continue
        if isinstance(row, str): band(ws, r, row, ws.max_column or 4); r += 1; continue
        put(ws, r, list(row))
        if first_bold: ws.cell(r, 1).font = F(size=9, bold=True)
        ws.row_dimensions[r].height = lines(max(str(v).count('\n') + 1 + len(str(v)) // 60 for v in row if v is not None))
        r += 1
    return r

COMPS = C['COMPONENTS']; NC = len(COMPS)

# ---------------- timeline / milestones read from the estimates (entries {'auto': workbook} in the config)
WEEKS_ONLY = bool(META.get('weeks_only'))   # True: no calendar dates anywhere — weeks counted from kick-off (T0 = week 1)
def _d(v): return v.strftime('%d %b %Y') if hasattr(v, 'strftime') else str(v)
def auto_timeline(name, path):
    G = openpyxl.load_workbook(path, data_only=True)['12_Timeline_Gantt']
    W = _rows12(G); RA, FU, GL, HC = W['RA'], W['F'], W['G'], W['H']
    sp = [r for a, r in W.items() if re.fullmatch(r'S\d+', a) and isinstance(G.cell(r, 4).value, (int, float))]
    dev = max(sp, key=lambda r: G.cell(r, 4).value)
    wk = lambda a, b: f'wk {a}' if a == b else f'wks {a}–{b}'
    w2m = lambda w: f'{w} weeks ≈ {round(w / 4.33 * 2) / 2:g} months'.replace('.5 ', '½ ').replace('0½', '½')
    v = lambda c, r: G[f'{c}{r}'].value
    if WEEKS_ONLY:
        return (name, 'T0 (wk 1)', f'wk {G.cell(dev, 4).value}', wk(v("C", FU), v("D", FU)), wk(v("C", GL), v("D", GL)),
                f'wk {v("D", HC)}', w2m(v('D', GL)), w2m(v('D', HC)))
    return (name, f'{_d(v("F", RA))} (wk 1)', f'{_d(G.cell(dev, 7).value)} (wk {G.cell(dev, 4).value})',
            f'{_d(v("F", FU))} – {_d(v("G", FU))} ({wk(v("C", FU), v("D", FU))})',
            f'{_d(v("F", GL))} – {_d(v("G", GL))} ({wk(v("C", GL), v("D", GL))})',
            f'{_d(v("G", HC))} (wk {v("D", HC)})', w2m(v('D', GL)), w2m(v('D', HC)))
def auto_milestones(paths):
    Fs = [openpyxl.load_workbook(p, data_only=True)['15_Milestones_Payment'] for p in paths]
    out = []
    for r in Layout(Fs[0].parent).rows('milestone', '15_Milestones_Payment'):
        name, pct = Fs[0].cell(r, 2).value, Fs[0].cell(r, 6).value
        if not name or name == '(spare)' or not pct: continue
        out.append((f'{Fs[0].cell(r, 1).value} {name}', pct, [f'wk {F_.cell(r, 4).value}' + ('' if WEEKS_ONLY else f' — {_d(F_.cell(r, 5).value)}') for F_ in Fs]))
    return out
C['TIMELINE'] = [auto_timeline(t['name'], t['auto']) if isinstance(t, dict) else t for t in C.get('TIMELINE', [])]
if isinstance(C.get('MILESTONES'), dict): C['MILESTONES'] = auto_milestones(C['MILESTONES']['auto'])

# =============================================================== Summary (filled at the end)
S = sheet('Summary', 'Budgetary Estimate — Summary', None, [40, 15, 12, 12, 15, 15, 20, 18])

# =============================================================== Scope
sc = sheet('Scope', 'Scope at a Glance — What Each Component Includes', C.get('SCOPE_SUB', 'Scope as described in the Statement of Work / FRD. "Optional" lines are priced separately. Items under "Not included" can be taken up later as a change request or a later phase.'), [28, 60, 34, 44])
hdr(sc, 5, ['Component', 'Included', 'Optional (priced separately)', 'Not included / later phase'])
for i, row in enumerate(C.get('SCOPE', [])):
    put(sc, 6 + i, list(row)); sc.cell(6 + i, 1).font = F(size=9, bold=True)
    sc.row_dimensions[6 + i].height = 15 * max(str(x).count('\n') + 1 for x in row) + 18

# =============================================================== Requirements baseline (template v4 sheet 01A)
RBC = C.get('REQUIREMENTS_BASELINE', {'workbook': COMPS[0]['workbook']})
RB_INV_PD = 0
if RBC:
    _rw = openpyxl.load_workbook(RBC['workbook'], data_only=True)
    if '01A_Requirements_Baseline' in _rw.sheetnames:
        _R = _rw['01A_Requirements_Baseline']
        items = []
        for rr in range(1, _R.max_row + 1):
            a = _R.cell(rr, 1).value
            if isinstance(a, str) and re.match(r'^[A-Z]\. ', a): items.append(a)
            elif isinstance(a, str) and a.startswith('RB-'):
                v = [_R.cell(rr, c).value for c in range(1, 14)]
                if v[5] == 'Not needed' and not RBC.get('show_not_needed'): continue
                if str(v[1] or '').startswith('(') and not v[4]: continue          # unused spare row
                items.append(v)
        if any(not isinstance(x, str) and (x[5] != 'Not done' or x[6] != 'In this estimate') for x in items):
            rb = sheet('Requirements baseline', 'Requirements Baseline — Work Delivered Before Kick-off and What This Estimate Includes',
                       RBC.get('sub', f'Requirements, design and test-preparation deliverables. Items signed off under a separate agreement carry no effort here; '
                                     f'items still to be done (or finalised) are part of this estimate. Changes to signed-off deliverables are handled through a change request.'),
                       [44, 40, 22, 24, 46, 22, 16])
            hdr(rb, 5, ['Deliverable', 'What it covers', 'Status', 'Commercial basis', 'Evidence (document, version, date)', 'Signed off by / date', 'Effort in this estimate (person-days)'])
            r = 6; tot = 0
            for x in items:
                if isinstance(x, str): band(rb, r, x, 7); r += 1; continue
                pdv = round((x[8] or 0) / 8, 1); tot += pdv; RB_INV_PD += (x[9] or 0) / 8
                basis = 'Included at no cost' if x[6] == 'Investment (not charged)' else x[6]
                eff = pdv if x[8] else ('included' if str(x[3] or '').endswith('(incl.)') and x[5] not in ('Signed off', 'Not needed') and x[6] != 'Separate agreement' else '—')
                put(rb, r, [x[1], x[2], x[5], basis, x[10], x[11], eff])
                rb.cell(r, 7).number_format = '0.0'; rb.cell(r, 1).font = F(size=9, bold=True); r += 1
            put(rb, r, ['Total', '', '', '', '', '', round(tot, 1)], bold=True, fill=TOT, center_from=7); rb.cell(r, 7).number_format = '0.0'; r += 2
            notes = RBC.get('notes', []) + ([f'{round(RB_INV_PD)} person-days of this work are included at no cost (investment in the relationship).'] if RB_INV_PD >= 0.5 else [])
            for t in notes: note(rb, r, t, 7); r += 1
            rb.freeze_panes = 'B6'

# =============================================================== Sizing
sz = sheet('Sizing', 'Size of the Solution — per Component', C.get('SIZING_SUB', 'What will be built, counted from the FRD, the high-level design and the screen list.'), [36] + [22] * NC + [40])
hdr(sz, 5, ['Measure'] + [c['name'] for c in COMPS] + ['What it means'])
r = 6
for row in C.get('SIZING', []):
    if isinstance(row, str): band(sz, r, row, NC + 2); r += 1; continue
    name, vals, meaning = row
    vals = list(vals) + [''] * (NC - len(vals))
    put(sz, r, [name] + vals + [meaning]); sz.cell(r, 1).font = F(size=9, bold=True)
    sz.row_dimensions[r].height = 13 * max(1, max(len(str(v)) // 21 + 1 for v in vals + [meaning])) + 6
    r += 1
sz.freeze_panes = 'B6'

# =============================================================== Effort
ef = sheet('Effort', 'Effort per Component and Phase — Person-days and Person-months',
           C.get('EFFORT_RD_TEXT', 'Requirements and design includes requirements (PRD with functional and non-functional requirements), high-level design, screens list, wireframes, UI/UX and the design system. ') +
           'Project management, quality management, architecture governance and delivery contingency are included in the phases. 1 person-month = 21 person-days (8 hours a day).',
           [46, 10, 9, 10, 9, 10, 9, 10, 9, 10, 9, 11, 10])
heads = [C.get('RD_PHASE_NAME', 'Requirements and design'), 'Development', 'Testing', 'UAT', 'Go-live and hypercare', 'Total']
c = ef.cell(5, 1, 'Component'); c.font = F(size=9, bold=True); c.fill = HEAD; c.border = BOX
for k, h in enumerate(heads):
    col = 2 + 2 * k; ef.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
    c = ef.cell(5, col, h); c.font = F(size=9, bold=True); c.alignment = CEN
    for cc in (col, col + 1): ef.cell(5, cc).border = BOX; ef.cell(5, cc).fill = HEAD
    for j, t in enumerate(('Person-days', 'Person-months')):
        c = ef.cell(6, col + j, t); c.font = F(size=8, bold=True); c.fill = HEAD; c.border = BOX; c.alignment = CEN
ef.cell(6, 1).fill = HEAD; ef.cell(6, 1).border = BOX; ef.merge_cells('A5:A6')
def style_eff(rr, bold=False, fill=None):
    for k in range(1, 14):
        c = ef.cell(rr, k); c.border = BOX; c.font = F(size=9, bold=bold or k in (12, 13))
        if fill: c.fill = fill
        if k > 1: c.alignment = Alignment(horizontal='right', vertical='top'); c.number_format = '#,##0' if k % 2 == 0 else '0.0'
        else: c.alignment = WRAP
def effrow(rr, name, ph):
    ef.cell(rr, 1, name)
    for k, p in enumerate(PH):
        ef.cell(rr, 2 + 2 * k, PD(ph[p])); ef.cell(rr, 3 + 2 * k, f'={CL(2 + 2 * k)}{rr}/21')
    ef.cell(rr, 12, '=' + '+'.join(f'{CL(2 + 2 * k)}{rr}' for k in range(5))); ef.cell(rr, 13, f'=L{rr}/21')
    style_eff(rr)
r = 7; band(ef, r, 'COMPONENTS', 13); r += 1; EFR = {}
for comp in COMPS: effrow(r, comp['name'], EFF[comp['key']]); EFR[comp['key']] = r; r += 1
ef.cell(r, 1, 'Total — all components')
for k in range(2, 14): ef.cell(r, k, f'=SUM({CL(k)}{min(EFR.values())}:{CL(k)}{r - 1})')
style_eff(r, True, TOT); EF_TOT = r; r += 1
ef.cell(r, 1, 'Share of total effort per phase')
for k in range(5): ef.cell(r, 2 + 2 * k, f'={CL(2 + 2 * k)}{EF_TOT}/$L${EF_TOT}'); ef.cell(r, 2 + 2 * k).number_format = '0%'
for k in range(1, 14): ef.cell(r, k).border = BOX; ef.cell(r, k).font = F(size=9, italic=True)
r += 2
if OPTS or C.get('EXTRA_OPTIONS'):
    band(ef, r, 'OPTIONAL LINES (added to the module they belong to)', 13); r += 1
    for o in OPTS: effrow(r, o['name'], o['eff']); o['efrow'] = r; r += 1
    for x in C.get('EXTRA_OPTIONS', []):
        ef.cell(r, 1, x['name']); ef.cell(r, 2, x.get('note', 'Estimated on selection')); ef.merge_cells(start_row=r, start_column=2, end_row=r, end_column=13)
        for k in range(1, 14): ef.cell(r, k).border = BOX; ef.cell(r, k).font = F(size=9); ef.cell(r, k).alignment = WRAP
        ef.row_dimensions[r].height = 26; r += 1
r += 1
for t in C.get('EFFORT_NOTES', []) + ['Figures are rounded to whole person-days; totals may differ by one from the sum of rounded values.']:
    note(ef, r, t, 13); r += 1
ef.freeze_panes = 'B7'

# =============================================================== Commercials
nc = len(CUR)
cm = sheet('Commercials', 'Commercials — Fixed Price per Component (Budgetary)',
           f'Enter the budgetary amounts in the yellow cells, in each currency. Amounts exclude taxes and the running costs listed in "Not included". Each currency is entered separately; no exchange-rate conversion is applied.',
           [50, 13, 13] + [18] * nc + [40] + [18] * len(C.get('MILESTONE_GROUPS', [])))
hdr(cm, 5, ['Component', 'Selection', 'Effort (person-days)'] + [f'Amount — {x}' for x in CUR] + ['Notes'])
r = 6; CMR = {}
def money(rr):
    for k in range(4, 4 + nc): cm.cell(rr, k).fill = INP; cm.cell(rr, k).font = F(size=10, color='FF1D4ED8'); cm.cell(rr, k).number_format = '#,##0'
for comp in COMPS:
    put(cm, r, [comp['name'], comp.get('selection', 'Selectable'), EFFPD[comp['key']]] + [None] * nc + [comp.get('note', '')]); CMR[comp['key']] = r
    money(r); cm.cell(r, 3).number_format = '#,##0'; r += 1
f0, f1 = min(CMR.values()), r - 1
put(cm, r, ['Total — all components', '', f'=SUM(C{f0}:C{f1})'] + [f'=SUM({CL(k)}{f0}:{CL(k)}{f1})' for k in range(4, 4 + nc)] + ['Sum of the lines above'], bold=True, fill=TOT)
for k in range(3, 4 + nc): cm.cell(r, k).number_format = '#,##0' if k == 3 else PHFMT
CM_TOT = r; r += 1
MINSEL = C.get('MIN_SELECTION')
if MINSEL:
    put(cm, r, ['Total — smallest valid selection (' + ' + '.join(next(c['name'] for c in COMPS if c['key'] == k) for k in MINSEL) + ')', '',
                '=' + '+'.join(f'C{CMR[k]}' for k in MINSEL)] + ['=' + '+'.join(f'{CL(c_)}{CMR[k]}' for k in MINSEL) for c_ in range(4, 4 + nc)] + [''], bold=True, fill=TOT)
    for k in range(3, 4 + nc): cm.cell(r, k).number_format = '#,##0' if k == 3 else PHFMT
    r += 1
r += 1
if OPTS or C.get('EXTRA_OPTIONS'):
    band(cm, r, 'OPTIONAL LINES', 4 + nc); r += 1
    for o in OPTS:
        put(cm, r, [o['name'], 'Optional', o['pd']] + [None] * nc + [o.get('note', '')]); money(r); r += 1
    for x in C.get('EXTRA_OPTIONS', []):
        put(cm, r, [x['name'], 'Optional', '—'] + [x.get('note', 'Estimated on selection')] * nc + ['']); r += 1
    r += 1
MS = C.get('MILESTONES', []); MG = C.get('MILESTONE_GROUPS', [])
if MS:
    label(cm, r, 'Payment milestones — the same milestones and percentages for every component'); r += 1
    hdr(cm, r, ['Milestone', '% of the component', 'Cumulative'] + [f'{g[0]} — ' + ('week' if WEEKS_ONLY else 'date') for g in MG] + [f'{g[0]} — amount in {CUR[0]}' for g in MG]); r += 1
    m0 = r
    for name, pct, dates in MS:
        vals = [name, pct, f'=SUM(B{m0}:B{r})'] + list(dates)
        vals += ['=B{0}*({1})'.format(r, '+'.join(f'D{CMR[k]}' for k in g[1])) for g in MG]
        put(cm, r, vals); cm.cell(r, 2).number_format = '0%'; cm.cell(r, 3).number_format = '0%'
        for k in range(4 + len(MG), 4 + 2 * len(MG)): cm.cell(r, k).number_format = PHFMT
        r += 1
    r += 1
for t in C.get('COMMERCIAL_NOTES', []): note(cm, r, t, 4 + nc); r += 1
cm.freeze_panes = 'A6'

# =============================================================== Timeline
tl = sheet('Timeline', 'Timeline — Kick-off to Go-live per Component', C.get('TIMELINE_SUB', ''), [30, 18, 18, 22, 20, 16, 18, 16])
hdr(tl, 5, ['Component', 'Start (kick-off)', 'Development end', 'Final UAT', 'Go-live', 'Hypercare end', 'Duration to go-live', 'Incl. hypercare'])
r = 6
for i, row in enumerate(C.get('TIMELINE', [])):
    last = str(row[0]).lower().startswith('programme')
    put(tl, r, list(row), bold=last, fill=TOT if last else None); tl.cell(r, 1).font = F(size=9, bold=True); r += 1
if C.get('PHASES'):
    r += 1; label(tl, r, 'Phases per component (each component\'s own weeks)'); r += 1
    ph_cols = C.get('PHASE_COLUMNS', [c['name'] for c in COMPS])
    hdr(tl, r, ['Phase'] + ph_cols + ['What happens']); r += 1
    for row in C['PHASES']: put(tl, r, list(row)); tl.cell(r, 1).font = F(size=9, bold=True); r += 1
r += 1
for t in C.get('TIMELINE_NOTES', []): note(tl, r, t, 8); r += 1
if C.get('HOLIDAYS'):
    r += 1; label(tl, r, C.get('HOLIDAY_TITLE', 'Holidays checked against the plan (development team calendar)')); r += 1
    hdr(tl, r, ['Holiday (date)', 'Where it falls', 'Impact', 'Treatment', '', '', '', '']); tl.merge_cells(start_row=r, start_column=4, end_row=r, end_column=8); r += 1
    for row in C['HOLIDAYS']:
        put(tl, r, list(row) + [''] * 4); tl.merge_cells(start_row=r, start_column=4, end_row=r, end_column=8); tl.row_dimensions[r].height = 40; r += 1
    if C.get('HOLIDAY_NOTE'): note(tl, r, C['HOLIDAY_NOTE'], 8); tl.row_dimensions[r].height = 30; r += 1
    r += 1
if C.get('GANTT') and os.path.exists(C['GANTT']):
    label(tl, r, 'Figure — consolidated timeline with payment milestones'); r += 1
    img = XImage(C['GANTT']); s_ = 1060 / img.width; img.width = int(img.width * s_); img.height = int(img.height * s_); tl.add_image(img, f'A{r}')

# =============================================================== Team loading sheets (values from the estimates' 11B)
PHN = {'RA': 'Req. & design', 'Dev': 'Sprint', 'Holiday': 'Holiday', 'Test': 'Test', 'F-UAT': 'Final UAT', 'Go-live/HC': 'Go-live / HC'}
def team_sheet(name, title, sub, path, nwk, total_note, base_path=None, opt_pd=None):
    tw = openpyxl.load_workbook(path, data_only=True)['11B_Team_Rampup']
    bw = openpyxl.load_workbook(base_path, data_only=True)['11B_Team_Rampup'] if base_path else None
    BR, RT = _team_rows(path)
    assert tw[f'A{RT(30)}'].value and 'SUMMARY' in str(tw[f'A{RT(30)}'].value), f'{path}: run make_team.py and recalculate first'
    ws = sheet(name, title, sub + ' HC = hypercare. Person-day = 8 hours; person-month = 21 person-days.', [40] + [6.2] * nwk + [9])
    r = 5
    for lab, src_r, fmt in (('Week', 4, '0'), ('Week starting', 5, 'dd-mmm'), ('Phase', 6, None)):
        if src_r == 5 and WEEKS_ONLY: lab, fmt = 'Month from T0', None
        c = ws.cell(r, 1, lab); c.font = F(size=9, bold=True, color='FFFFFFFF'); c.fill = NAVY; c.border = BOX
        for k in range(nwk):
            v = tw.cell(src_r, 3 + k).value
            if src_r == 6: v = PHN.get(v, v)
            if src_r == 5 and WEEKS_ONLY: v = f'M{int(k // (52 / 12)) + 1}'
            c = ws.cell(r, 2 + k, v); c.font = F(size=8, bold=True, color='FFFFFFFF'); c.fill = NAVY; c.border = BOX; c.alignment = CEN
            if fmt: c.number_format = fmt
        c = ws.cell(r, 2 + nwk, 'Total' if src_r == 4 else None); c.font = F(size=8, bold=True, color='FFFFFFFF'); c.fill = NAVY; c.border = BOX; c.alignment = CEN
        r += 1
    ws.row_dimensions[7].height = 34
    LAST, TOTC = CL(1 + nwk), CL(2 + nwk)
    def rolerows(rows):
        nonlocal r
        r0 = r
        for nm, vals in rows:
            put(ws, r, [nm] + vals + [f'=SUM(B{r}:{LAST}{r})'])
            for k in range(2, nwk + 3): ws.cell(r, k).number_format = '0.00;-0.00;"-"'; ws.cell(r, k).alignment = Alignment(horizontal='right', vertical='top')
            r += 1
        return r0, r - 1
    roles = [(tw.cell(sr, 1).value, [tw.cell(sr, 3 + k).value or 0 for k in range(nwk)]) for sr in BR if tw.cell(sr, 1).value]
    T0, T1 = rolerows(roles)
    def tlrow(lab, fn, fmt, tot, bold=True, fill=TOT):
        nonlocal r
        ws.cell(r, 1, lab)
        for k in range(nwk): ws.cell(r, 2 + k, fn(CL(2 + k), k))
        if tot == 'sum': ws.cell(r, 2 + nwk, f'=SUM(B{r}:{LAST}{r})')
        elif tot == 'last': ws.cell(r, 2 + nwk, f'={LAST}{r}')
        for k in range(1, nwk + 3):
            c = ws.cell(r, k); c.border = BOX; c.font = F(size=9, bold=bold)
            if fill: c.fill = fill
            if k > 1: c.number_format = fmt; c.alignment = Alignment(horizontal='right', vertical='top')
        rr = r; r += 1; return rr
    R_FTE = tlrow('Total FTE in the week (Total = person-weeks)', lambda c, k: f'=SUM({c}{T0}:{c}{T1})', '0.0', 'sum')
    tlrow('People on board', lambda c, k: tw.cell(RT(20), 3 + k).value, '0', None, bold=False, fill=None)
    R_PD = tlrow('Person-days in the week', lambda c, k: f'={c}{R_FTE}*5', '0.0', 'sum')
    tlrow('Person-months in the week', lambda c, k: f'={c}{R_PD}/21', '0.00', 'sum', bold=False, fill=None)
    R_CPD = tlrow('Cumulative person-days — team', lambda c, k: f'={c}{R_PD}' if k == 0 else f'={CL(1 + k)}{r}+{c}{R_PD}', '#,##0', 'last')
    R_PLN = tlrow('Cumulative person-days — plan', lambda c, k: round(tw.cell(RT(28), 3 + k).value or 0, 1), '#,##0', 'last', bold=False, fill=None)
    R_X = None
    if bw:
        r += 1; label(ws, r, 'Extra team for the option (FTE added to the base module team)'); r += 1
        diffs = []
        bbr = {bw.cell(x, 1).value: x for x in _team_rows(base_path)[0]}        # match roles by name (sizes may differ)
        for sr in BR:
            br_ = bbr.get(tw.cell(sr, 1).value)
            d = [round((tw.cell(sr, 3 + k).value or 0) - ((bw.cell(br_, 3 + k).value or 0) if br_ else 0), 2) for k in range(nwk)]
            if any(abs(x) > 1e-9 for x in d): diffs.append((tw.cell(sr, 1).value, d))
        if diffs:
            X0, X1 = rolerows(diffs)
            R_X = tlrow('Extra person-days for the option', lambda c, k: f'=SUM({c}{X0}:{c}{X1})*5', '0.0', 'sum')
    r += 1; label(ws, r, 'Summary — effort and capacity'); r += 1
    for k, h in enumerate(['', 'Person-days', 'Person-months', 'Note']):
        col = [1, 2, 5, 8][k]; c = ws.cell(r, col, h); c.font = F(size=9, bold=True); c.fill = HEAD; c.border = BOX
        ws.merge_cells(start_row=r, start_column=col, end_row=r, end_column=[1, 4, 7, max(8, 2 + nwk)][k])
    r += 1
    PLN, BUF, TOT_ = (round(tw[f'C{RT(x)}'].value, 1) for x in (32, 33, 34))
    srows = [('Planned effort (team work)' + (' — module + option' if bw else ''), PLN, 'Effort of the delivery team across all phases', False),
             ('+ Fixed-bid buffer', BUF, 'Reserve for the fixed price (open questions, integration unknowns); not assigned to a role', False),
             ('Total effort' + (' — module + option' if bw else ''), TOT_, total_note, True)]
    if bw:
        srows.append(('Of which the option line (effort)', opt_pd, 'Option line in the "Effort" and "Commercials" sheets', False))
        if R_X: srows.append(('Extra team for the option (person-days)', f'={TOTC}{R_X}', 'People added to the base team for the option (block above)', False))
    srows.append(('Check: team capacity planned above (cumulative, last week)', f'={TOTC}{R_CPD}', 'Team planned slightly above the effort; within ±15 %', False))
    for lab, pd, nt, b in srows:
        if src_r == 5 and WEEKS_ONLY: lab, fmt = 'Month from T0', None
        c = ws.cell(r, 1, lab); c.font = F(size=9, bold=b); c.alignment = WRAP
        c = ws.cell(r, 2, pd); c.number_format = '#,##0'; c.font = F(size=9, bold=b); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        c = ws.cell(r, 5, f'=B{r}/21'); c.number_format = '0.0'; c.font = F(size=9, bold=b); ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=7)
        c = ws.cell(r, 8, nt); c.font = F(size=9); ws.merge_cells(start_row=r, start_column=8, end_row=r, end_column=max(8, 2 + nwk))
        for k in range(1, max(8, nwk + 2) + 1): ws.cell(r, k).border = BOX
        ws.row_dimensions[r].height = 26; r += 1
    r += 1
    ch = BarChart(); ch.type = 'col'; ch.grouping = 'stacked'; ch.overlap = 100; ch.gapWidth = 40
    ch.title = 'Resource loading — FTE per role by week'; ch.y_axis.title = 'FTE'; ch.x_axis.title = 'Week'
    for rr in range(T0, T1 + 1):
        ch.add_data(Reference(ws, min_col=2, max_col=1 + nwk, min_row=rr), from_rows=True, titles_from_data=False)
        ch.series[-1].tx = SeriesLabel(v=ws.cell(rr, 1).value)
    ch.set_categories(Reference(ws, min_col=2, max_col=1 + nwk, min_row=5)); ch.width = 26; ch.height = 9; ch.legend.position = 'b'
    ws.add_chart(ch, f'A{r}')
    lc = LineChart(); lc.title = 'Cumulative person-days — team against the plan'; lc.y_axis.title = 'Person-days'; lc.x_axis.title = 'Week'
    for rr in (R_CPD, R_PLN):
        lc.add_data(Reference(ws, min_col=2, max_col=1 + nwk, min_row=rr), from_rows=True, titles_from_data=False)
        lc.series[-1].tx = SeriesLabel(v=ws.cell(rr, 1).value)
    for s_, col_ in zip(lc.series, ('1D4ED8', 'D97706')):          # explicit colours: LibreOffice re-saves charts with invisible lines otherwise
        s_.graphicalProperties.line.solidFill = col_; s_.graphicalProperties.line.width = 28575; s_.smooth = False
    lc.series[1].graphicalProperties.line.dashStyle = 'dash'
    lc.set_categories(Reference(ws, min_col=2, max_col=1 + nwk, min_row=5)); lc.width = 26; lc.height = 9; lc.legend.position = 'b'
    ws.add_chart(lc, f'A{r + 19}')
    ws.freeze_panes = 'B8'
for t in C.get('TEAM_SHEETS', []):
    note_ = t.get('total_note') or f'Matches the "Effort" sheet ({" + ".join(str(EFFPD[k]) for k in t.get("effort_keys", []))} person-days, rounded)'
    opd = next((o['pd'] for o in OPTS if o['name'] == t.get('option')), None)
    team_sheet(t['name'], t['title'], t.get('sub', ''), t['workbook'], t['weeks'], note_, t.get('base_workbook'), opd)

# =============================================================== Not included / Client provides / Assumptions / Terms / Delivery
ni = sheet('Not included', 'Not Included in the Price — Running Costs and Third-party Items', C.get('NOT_INCLUDED_SUB', 'The prices in "Commercials" cover Deepmindz\'s delivery services only. The items below are paid by the customer directly to the provider (or quoted separately).'), [42, 58, 26])
hdr(ni, 5, ['Item', 'What drives the cost', 'Applies to']); r = rows_table(ni, 6, C.get('NOT_INCLUDED', []))
if C.get('NOT_INCLUDED_NOTE'): note(ni, r + 1, C['NOT_INCLUDED_NOTE'], 3)
cp = sheet(f'{META.get("customer_short", CLIENT)} provides'[:31], f'What {CLIENT} Provides — Inputs That Keep the Price and Dates Valid', 'The price and timeline assume these inputs are available when the plan needs them. A delay is handled through the change-request process.', [30, 70, 26])
hdr(cp, 5, ['Item', f'{CLIENT} responsibility', 'Needed by']); rows_table(cp, 6, C.get('CLIENT_PROVIDES', []))
asn = sheet('Assumptions', 'Key Assumptions Behind the Budgetary Estimate', 'If an assumption changes, its impact on price and dates is assessed and handled through a change request.', [6, 100])
hdr(asn, 5, ['#', 'Assumption'])
for i, t in enumerate(C.get('ASSUMPTIONS', [])): put(asn, 6 + i, [i + 1, t]); asn.row_dimensions[6 + i].height = 15 * (len(t) // 110 + 1) + 4
tm = sheet('Terms', 'Budgetary Quote — Conditions', 'This is a budgetary estimate to support budgeting and module selection. It becomes a fixed price in the signed Statement of Work.', [36, 80, 9])
hdr(tm, 5, ['Condition', 'Detail'])
for i, (a, b) in enumerate(C.get('TERMS', [])):
    rr = 6 + i
    if b is None:
        put(tm, rr, [a, f'=" ± "&TEXT(C{rr},"0%")&" on the effort and price shown (budgetary estimate)."'])
        tm.cell(rr, 3, C.get('ACCURACY', 0.15)); tm.cell(rr, 3).fill = INP; tm.cell(rr, 3).font = F(size=10, color='FF1D4ED8'); tm.cell(rr, 3).number_format = '0%'; tm.cell(rr, 3).border = BOX
    else: put(tm, rr, [a, b])
    tm.cell(rr, 1).font = F(size=9, bold=True)
da = sheet('Delivery approach', 'How We Deliver', 'The same delivery approach is used for every component.', [30, 90])
hdr(da, 5, ['Stage', 'What happens and what the customer receives']); rows_table(da, 6, C.get('DELIVERY', []))

# =============================================================== Open queries (counts + list)
Q = C.get('QUERIES')
if Q:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from import_queries import find_header, map_columns, DEFAULT_COLS, PRIORITIES, PRIORITY_SCALE, norm_priority
    qwb = openpyxl.load_workbook(Q['path'], data_only=True); qs = qwb[Q.get('sheet')] if Q.get('sheet') else qwb.active
    hr, src_hdr = find_header(qs); mapping, extra = map_columns(src_hdr)
    rows = []
    for rr in range(hr + 1, qs.max_row + 1):
        vals = [qs.cell(rr, c + 1).value for c in range(len(src_hdr))]
        if not any(v not in (None, '') for v in vals): continue
        st = str((vals[mapping['Status']] if 'Status' in mapping else '') or '')
        if Q.get('status', 'open') == 'open' and st and not st.strip().lower().startswith('open'): continue
        rows.append([vals[mapping[d]] if d in mapping else None for d in DEFAULT_COLS] + [vals[i] for i in extra])
    PI = DEFAULT_COLS.index('Priority')
    for row in rows: row[PI] = norm_priority(row[PI])
    HASP = any(row[PI] in PRIORITIES for row in rows)
    # customer-facing list: drop the example columns that are empty for every question (always keep the core ones)
    COLS = DEFAULT_COLS + [src_hdr[i] for i in extra]
    WID0 = [9, 13, 60, 22, 34, 14, 14, 18, 22, 22, 16, 18, 26] + [20] * len(extra)
    CORE = {'#', 'Module', 'Question', 'Status', 'To be answered by'} | ({'Priority'} if HASP else set())
    KEEP = [k for k, h in enumerate(COLS) if h in CORE or any(r_[k] not in (None, '') for r_ in rows)]
    rows = [[r_[k] for k in KEEP] for r_ in rows]; COLS = [COLS[k] for k in KEEP]; WID0 = [WID0[k] for k in KEEP]
    PI = COLS.index('Priority') if 'Priority' in COLS else None
    gmap, order = Q.get('group_map', {}), Q.get('group_order')
    grp = lambda m: gmap.get(m, Q.get('default_group', 'Shared / platform'))
    order = order or sorted({grp(r_[1]) for r_ in rows})
    rows = [x for _, x in sorted(enumerate(rows), key=lambda t: (order.index(grp(t[1][1])) if grp(t[1][1]) in order else 99, t[0]))]
    oq = sheet('Open queries', 'Open Queries — Count per Component', f'Questions for {CLIENT} whose answers confirm the scope behind this estimate. The full list, with the same columns as the queries tracker, is in "Open queries list". Until a question is answered, the assumption shown against it applies.', [42, 14, 18, 18, 16])
    who = Q.get('who', [f'{CLIENT} business', f'{CLIENT} technical team'])
    PC = [p for p in PRIORITIES] if HASP else []
    hdr(oq, 5, ['Component', 'Open queries', f'For {who[0]}', f'For {who[1]}', 'Other teams'] + PC)
    for k in range(len(PC)): oq.column_dimensions[CL(6 + k)].width = 18
    n = len(rows) + 5; L_ = lambda name: CL(2 + COLS.index(name))
    GR = f"'Open queries list'!$A$6:$A${n}"; WR = f"'Open queries list'!${L_('To be answered by')}$6:${L_('To be answered by')}${n}"
    PR = f"'Open queries list'!${L_('Priority')}$6:${L_('Priority')}${n}" if PC else ''
    r = 6
    for g in order:
        put(oq, r, [g, f'=COUNTIF({GR},A{r})', f'=COUNTIFS({GR},A{r},{WR},"{who[0]}")', f'=COUNTIFS({GR},A{r},{WR},"{who[1]}")', f'=B{r}-C{r}-D{r}']
            + [f'=COUNTIFS({GR},$A{r},{PR},"{p}")' for p in PC], center_from=2)
        oq.cell(r, 1).font = F(size=9, bold=True); r += 1
    put(oq, r, ['Total', f'=SUM(B6:B{r - 1})', f'=SUM(C6:C{r - 1})', f'=SUM(D6:D{r - 1})', f'=SUM(E6:E{r - 1})']
        + [f'=SUM({CL(6 + k)}6:{CL(6 + k)}{r - 1})' for k in range(len(PC))], bold=True, fill=TOT, center_from=2)
    if PC:
        r += 2; label(oq, r, 'Priority — what the answer can change'); r += 1
        hdr(oq, r, ['Priority', 'Meaning', '', '', '']); oq.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5 + len(PC)); r += 1
        for p, d in PRIORITY_SCALE:
            put(oq, r, [p, d]); oq.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5 + len(PC))
            oq.cell(r, 1).font = F(size=9, bold=True); oq.row_dimensions[r].height = 28; oq.cell(r, 2).alignment = WRAP; r += 1
    hdrs = COLS
    ql = sheet('Open queries list', f'Open Queries — List for {CLIENT}', f'All open questions, grouped by component, copied as written from {Q.get("label", os.path.basename(Q["path"]))} (same columns, plus "Component" for filtering; columns empty for every question are left out).',
               [16] + WID0)
    hdr(ql, 5, ['Component'] + hdrs)
    for i, row in enumerate(rows):
        put(ql, 6 + i, [grp(row[1])] + row); ql.cell(6 + i, 2).font = F(size=9, bold=True)
        if PI is not None and row[PI] in PRIORITIES: ql.cell(6 + i, 2 + PI).fill = PatternFill('solid', fgColor=PRIO_FILL[PRIORITIES.index(row[PI])])
        ql.row_dimensions[6 + i].height = min(400, 13 * (len(str(row[2])) // 70 + 2))
    ql.auto_filter.ref = f'A5:{CL(len(hdrs) + 1)}{5 + max(1, len(rows))}'; ql.freeze_panes = 'C6'
    NQ = len(rows)

# =============================================================== Summary content
r = 3
for t in [f'Prepared for: {META.get("prepared_for", CLIENT)}', f'Prepared by: {META.get("prepared_by", "Deepmindz Innovations Pvt. Ltd.")}', f'Version {VER} · {DATE} · Status: budgetary estimate for discussion', f'Basis: {META.get("basis", "Statement of Work / FRD and the Deepmindz estimate per component")}']:
    S.cell(r, 1, t).font = F(size=10); r += 1
r += 1; label(S, r, 'Key figures per component'); r += 1
hdr(S, r, ['Component', 'Selection', 'Screens', 'Features', 'Effort (person-days)', 'Effort (person-months)', 'Go-live', f'Amount ({CUR[0]})']); r += 1
k0 = r
for comp in COMPS:
    put(S, r, [comp['name'], comp.get('selection', 'Selectable'), comp.get('screens'), comp.get('features'), EFFPD[comp['key']], f'=E{r}/21', comp.get('go_live', ''), f'=Commercials!D{CMR[comp["key"]]}'], center_from=2)
    S.cell(r, 5).number_format = '#,##0'; S.cell(r, 6).number_format = '0.0'; S.cell(r, 8).number_format = PHFMT; S.cell(r, 1).font = F(size=9, bold=True); r += 1
put(S, r, ['Total', '', f'=SUM(C{k0}:C{r - 1})', f'=SUM(D{k0}:D{r - 1})', f'=SUM(E{k0}:E{r - 1})', f'=SUM(F{k0}:F{r - 1})', C.get('LAST_GO_LIVE', ''), f'=SUM(H{k0}:H{r - 1})'], bold=True, fill=TOT, center_from=2)
S.cell(r, 5).number_format = '#,##0'; S.cell(r, 6).number_format = '0.0'; S.cell(r, 8).number_format = PHFMT; r += 1
if OPTS: note(S, r, 'Optional lines (' + ', '.join(o['name'] for o in OPTS) + ') are shown in "Effort" and "Commercials". Amounts in other currencies are in "Commercials".', 8); r += 1
r += 1; label(S, r, 'Main conditions'); r += 1
conds = C.get('SUMMARY_CONDITIONS', []) + (['Deliverables signed off before kick-off are listed in "Requirements baseline"; changes to them are change requests.'] if 'Requirements baseline' in wb.sheetnames else []) + ([f'{NQ} open questions for {CLIENT} (sheet "Open queries"); the stated assumptions apply until they are answered.'] if Q else [])
for t in conds:
    c = S.cell(r, 1, '•  ' + t); c.font = F(size=9); c.alignment = WRAP; S.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8); S.row_dimensions[r].height = 15 * (len(t) // 150 + 1); r += 1
r += 1; label(S, r, 'Contents'); r += 1
for ws in wb.worksheets[1:]:
    c = S.cell(r, 1, ws.title); c.font = F(size=9, bold=True, color='FF1D4ED8', underline='single'); c.hyperlink = f"#'{ws.title}'!A1"
    c = S.cell(r, 2, str(ws['A1'].value or '')); c.font = F(size=9); S.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8); r += 1
S.cell(1, 1).value = f'{CLIENT} · {SOLUTION} — Budgetary Estimate'
for ws in wb:
    ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
wb.save(OUT)
print('saved', OUT, '| effort PD', EFFPD, '| options', {o['name']: o['pd'] for o in OPTS})
