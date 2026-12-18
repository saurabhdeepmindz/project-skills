"""How template v5 was made from template v3 (provenance; run once). v5 = v4 + the default requirements-phase
deliverable list (13 artefacts, each with its own standard hours) + a Contents sheet and a legend on every sheet
(scripts/sheet_guides.py). The v4 notes below still apply.

How template v4 was made from template v3:

v4 = v3 + sheet 01A_Requirements_Baseline: every requirements-phase deliverable (requirements, design, test preparation)
with its status before kick-off (Signed off / Done, awaiting sign-off / Partly done / Not done / Not needed), the
commercial basis (In this estimate / Separate agreement / Investment, not charged) and the effort % that follows.
The hours of 07 sections 1-5 come from it:
  - 03 / 04 col E (user stories) and F (wireframes + UI/UX) = standard hours (new cols T, U) x 01A effort %;
    the old "wireframes done" discounts (00 B54, B61) are retired.
  - 07 gets new lines 1.4 sprint & release plan, 1.5 test strategy & test cases (moved out of 7.1), 1.6 other,
    2.2 low-level design; 08 row 10 takes the net hours from 01A.

    python3 make_template_v5.py ../template/Deepmindz_Estimation_Toolkit_Template_v3.xlsx ../template/Deepmindz_Estimation_Toolkit_Template_v5.xlsx
"""
import sys, re, copy
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from xlgrow import Book

src, out = sys.argv[1:3]
wb = openpyxl.load_workbook(src); B = Book(wb)
RB = '01A_Requirements_Baseline'; Q = f"'{RB}'"
A0, S07, S08 = '00_Assumptions', '07_Line_Item_Estimate', '08_Consolidated_Dashboard'

# ------------------------------------------------------------------ 07: new lines (1.4, 1.5, 1.6 after row 8; 2.2 after 2.1)
L = wb[S07]
B.insert_rows(S07, 9, 3)          # rows 9-11 = 1.4-1.6 ; section 2 header -> 12, 2.1 -> 13
B.insert_rows(S07, 14, 1)         # row 14 = 2.2
L = wb[S07]
def style_like(src_r, dst_r):
    for c in range(1, 8): L.cell(dst_r, c)._style = copy.copy(L.cell(src_r, c)._style)
def line(r, num, text, f, basis):
    L.cell(r, 1).value = num; L.cell(r, 2).value = text; L.cell(r, 3).value = f
    L.cell(r, 4).value = f'=ROUND(C{r}/00_Assumptions!$B$6,1)'; L.cell(r, 5).value = f'=ROUND(C{r}/00_Assumptions!$B$8,2)'
    L.cell(r, 6).value = f'=C{r}/$C$49'; L.cell(r, 7).value = basis
for r in (9, 10, 11): style_like(8, r)
style_like(13, 14)

# ------------------------------------------------------------------ 01A sheet
ws = wb.create_sheet(RB); wb.move_sheet(RB, offset=wb.sheetnames.index('01_Estimation_Basis') + 1 - (len(wb.sheetnames) - 1))
NAVY = PatternFill('solid', fgColor='FF1E3A5F'); HEADF = PatternFill('solid', fgColor='FFE2E8F0'); INP = PatternFill('solid', fgColor='FFFEF9C3')
GRP = PatternFill('solid', fgColor='FFF1F5F9'); TOT = PatternFill('solid', fgColor='FFDBEAFE')
thin = Side(style='thin', color='FFCBD5E1'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name='Arial', size=k.pop('size', 9), **k)
WR = Alignment(wrap_text=True, vertical='top')
def put(r, c, v, bold=False, fill=None, inp=False, fmt=None, color=None):
    x = ws.cell(r, c, v); x.font = F(bold=bold, color=('FF1D4ED8' if inp else color)); x.alignment = WR; x.border = BOX
    if fill or inp: x.fill = INP if inp else fill
    if fmt: x.number_format = fmt
    return x
def head(r, cols):
    for k, h in enumerate(cols, 1):
        x = ws.cell(r, k, h); x.font = F(bold=True, color='FFFFFFFF'); x.fill = NAVY; x.border = BOX; x.alignment = WR
def label(r, t):
    ws.cell(r, 1, t).font = F(size=10, bold=True, color='FF1E3A5F')

ws['A1'] = '01A — REQUIREMENTS BASELINE · requirements-phase work done before kick-off, and what this estimate still includes'
ws['A1'].font = F(size=12, bold=True)
ws['A2'] = ('Ask at intake: was any requirements work done before kick-off, under which agreement, and what is signed off? One row per '
            'deliverable. Status sets the effort % (table below); "Separate agreement" sets 0 hours (costed elsewhere, e.g. T&M); '
            '"Investment (not charged)" keeps the hours in the plan but takes them out of the price. 07 sections 1-5 and 08 row 10 '
            'read the "Hours in estimate" column. Signed-off deliverables need evidence (document, version, date, link). '
            'When requirements were delivered before kick-off, set 00 row 136 to a short Sprint 0 (e.g. 2 weeks): low-level design '
            'and test cases then run one sprint ahead of development. Changes to signed-off deliverables are change requests.')
ws.merge_cells('A2:M2'); ws['A2'].alignment = WR; ws['A2'].font = F(italic=True); ws.row_dimensions[2].height = 64

label(4, 'STATUS → EFFORT % (blue = input)')
head(5, ['Status', 'Effort %', 'Meaning'])
STAT = [('Signed off', 0, False, 'Delivered and signed off before kick-off — no effort in this estimate'),
        ('Done, awaiting sign-off', 0.2, True, 'Delivered; review rounds and updates until sign-off'),
        ('Partly done', 0.5, True, 'Started or partly delivered; the rest is done in this project'),
        ('Not done', 1, False, 'Done in this project — full standard hours'),
        ('Not needed', 0, False, 'Not required for this project')]
for i, (s, p, inp, m) in enumerate(STAT):
    put(6 + i, 1, s, bold=True); put(6 + i, 2, p, inp=inp, fmt='0%'); put(6 + i, 3, m); ws.merge_cells(start_row=6 + i, start_column=3, end_row=6 + i, end_column=8)
label(12, 'COMMERCIAL BASIS')
head(13, ['Basis', 'Effect'])
BAS = [('In this estimate', 'Hours as the status sets them; part of the price'),
       ('Separate agreement', '0 hours — costed and paid under another agreement (e.g. T&M); listed for transparency'),
       ('Investment (not charged)', 'Hours stay in the plan, team loading and timeline but are taken out of the price (shown as "included at no cost")')]
for i, (b, m) in enumerate(BAS):
    put(14 + i, 1, b, bold=True); put(14 + i, 2, m); ws.merge_cells(start_row=14 + i, start_column=2, end_row=14 + i, end_column=8)
label(18, 'PARAMETERS (standard hours of the new lines)')
head(19, ['Parameter', 'Value', 'Unit'])
PAR = [('Low-level design — hours per business module / platform service', 12, True, 'hrs', '0'),
       ('Business modules + platform services (from 02)', '=COUNTIF(02_Module_Inputs!$B:$B,"Business")+COUNTIF(02_Module_Inputs!$B:$B,"Platform")', False, 'count', '0'),
       ('Sprint & release plan', 16, True, 'hrs', '0'),
       ('Test strategy & test plan (0 when the QA lead add-on covers it — 11A named tasks)', 0, True, 'hrs', '0'),
       ('Test-case documentation — share of functional testing (moved from 07 line 7.1)', 0.3, True, '%', '0%'),
       ('System overview (concept infographic, context / ecosystem diagram)', 8, True, 'hrs', '0'),
       ('Functional landscape (modules and features at a glance)', 8, True, 'hrs', '0'),
       ('Statecharts — number (e.g. order, request, document life cycles)', 2, True, 'count', '0'),
       ('Statechart — hours each', 4, True, 'hrs', '0'),
       ('Core business concepts / terms used (glossary)', 8, True, 'hrs', '0'),
       ('User roles — number (information architecture)', 5, True, 'count', '0'),
       ('Information architecture — hours per role', 4, True, 'hrs', '0'),
       ('Workflows — number (end-to-end and module workflows)', 10, True, 'count', '0'),
       ('Workflow — hours each (swimlane, steps, screens)', 6, True, 'hrs', '0'),
       ('Wireframes — share of the UX hours per screen (rest = high-fidelity mock-ups)', 0.4, True, '%', '0%'),
       ('Database design (ERD) — share of the HLD hours', 0.2, True, '%', '0%')]
for i, (p, v, inp, u, fmt) in enumerate(PAR):
    put(20 + i, 1, p); put(20 + i, 2, v, inp=inp, fmt=fmt); put(20 + i, 3, u)
RAWF = '(03_Phase1_Modulewise!$N$12+04_Platform_Services!$N$11)*00_Assumptions!$B$129/00_Assumptions!$B$65'

H0 = 38
label(H0 - 1, 'DELIVERABLES (blue = input; one row per deliverable — rename, add in the spare rows or set "Not needed")')
COLS = ['Code', 'Deliverable', 'What it covers', 'Line in 07', 'Standard hours', 'Status', 'Commercial basis', 'Effort %',
        'Hours in estimate', 'Of which not charged', 'Evidence (document, version, date, link)', 'Signed off by / date', 'Notes']
head(H0, COLS)
UXS = '(03_Phase1_Modulewise!$U$12+04_Platform_Services!$U$11)'; RQS = '(03_Phase1_Modulewise!$T$12+04_Platform_Services!$T$11)'
ROWS = [
    'A. REQUIREMENTS AND DESIGN ARTEFACTS (the default list — mark what was signed off or partly done before kick-off)',
    ('RB-01', 'Functional Requirements Document (FRD)', 'Features, business rules, actors, open issues, queries', '1.2', '=00_Assumptions!$B$120'),
    ('RB-02', 'System Overview', 'Concept infographic, context / ecosystem diagram', '1.2', '=$B$25'),
    ('RB-03', 'Functional Landscape', 'Modules and features at a glance', '1.2', '=$B$26'),
    ('RB-04', 'Statechart', 'Life cycles of the main objects (states and transitions)', '1.2', '=ROUND($B$27*$B$28,0)'),
    ('RB-05', 'Core Business Concepts / Terms used', 'Glossary of business terms and definitions', '1.2', '=$B$29'),
    ('RB-06', 'Information Architecture', 'Roles, menus and screens per role', '1.2', '=ROUND($B$30*$B$31,0)'),
    ('RB-07', 'Workflows', 'End-to-end and module workflows (swimlanes)', '1.2', '=ROUND($B$32*$B$33,0)'),
    ('RB-08', 'Wireframes', 'Low-fidelity layout of every screen', '4.1', f'=ROUND({UXS}*$B$34,0)'),
    ('RB-09', 'High-Fidelity Mock-ups', 'Visual, clickable screens in the design system', '4.1', f'=ROUND({UXS}*(1-$B$34),0)'),
    ('RB-10', 'Epics', 'Epic identification and decomposition (03A)', '1.1', f'=ROUND({RQS}*00_Assumptions!$B$87,0)'),
    ('RB-11', 'User Stories', 'Stories, acceptance criteria, sub-tasks, reviews, sign-off (03A)', '1.1', f'=ROUND({RQS}*(1-00_Assumptions!$B$87),0)'),
    ('RB-12', 'High-Level Design', 'Architecture, services, deployment, integrations', '2.1', '=ROUND(00_Assumptions!$B$123*(1-$B$35),0)'),
    ('RB-13', 'Database Design – ERD', 'Entities, relationships, data dictionary', '2.1', '=ROUND(00_Assumptions!$B$123*$B$35,0)'),
    'B. BUILD PREPARATION AND OTHER DESIGN',
    ('RB-14', 'Non-functional requirements', 'Security, performance, availability, retention, browsers', '1.3', '=00_Assumptions!$B$121'),
    ('RB-15', 'Screens list & navigation map', 'Screen inventory, role-screen matrix (13)', '3.1', '=00_Assumptions!$B$122'),
    ('RB-16', 'Design system / branding', 'Tokens, components, style guide', '5.1', '=00_Assumptions!$B$124'),
    ('RB-17', 'Sprint & release plan', 'Sprint goals, release plan, screen-to-sprint map', '1.4', '=$B$22'),
    ('RB-18', 'Low-level design', 'Module design, API specifications, database schema', '2.2', '=ROUND($B$20*$B$21,0)'),
    ('RB-19', 'Test strategy & test plan', 'Approach, environments, entry / exit criteria', '1.5', '=$B$23'),
    ('RB-20', 'Test case documentation', 'Functional test cases per screen / story', '1.5', f'=ROUND({RAWF}*$B$24,0)'),
    'C. OTHER',
    ('RB-21', '(other deliverable)', '', '1.6', 0),
    ('RB-22', '(other deliverable)', '', '1.6', 0),
]
SPARE = ('RB-21', 'RB-22')
r = H0 + 1; POS = {}
dv_s = DataValidation(type='list', formula1='$A$6:$A$10', allow_blank=True)
dv_b = DataValidation(type='list', formula1='$A$14:$A$16', allow_blank=True)
ws.add_data_validation(dv_s); ws.add_data_validation(dv_b)
for it in ROWS:
    if isinstance(it, str):
        for c in range(1, 14): ws.cell(r, c).fill = GRP; ws.cell(r, c).border = BOX
        ws.cell(r, 1, it).font = F(bold=True); r += 1; continue
    code, name, cov, ln, std = it; POS[code] = r
    put(r, 1, code, bold=True); put(r, 2, name, inp=code in SPARE); put(r, 3, cov); put(r, 4, ln)
    put(r, 5, std, inp=code in SPARE, fmt='#,##0')
    put(r, 6, 'Not done', inp=True); put(r, 7, 'In this estimate', inp=True)
    put(r, 8, f'=IF(G{r}="Separate agreement",0,IFERROR(VLOOKUP(F{r},$A$6:$B$10,2,FALSE),1))', fmt='0%')
    put(r, 9, f'=ROUND(E{r}*H{r},0)', fmt='#,##0'); put(r, 10, f'=IF(G{r}="Investment (not charged)",I{r},0)', fmt='#,##0')
    put(r, 11, None, inp=True); put(r, 12, None, inp=True); put(r, 13, None, inp=True)
    dv_s.add(f'F{r}'); dv_b.add(f'G{r}'); r += 1
T = r; FR, LR = H0 + 1, r - 1
put(T, 2, 'TOTAL', bold=True, fill=TOT)
for c in range(1, 14): ws.cell(T, c).fill = TOT; ws.cell(T, c).border = BOX
for c in (5, 9, 10): put(T, c, f'=SUM({chr(64 + c)}{FR}:{chr(64 + c)}{LR})', bold=True, fill=TOT, fmt='#,##0')
S = T + 2
label(S, 'SUMMARY')
SUM = [('Hours in this estimate — requirements, design and test preparation (07 sections 1-5 + line 1.5)', f'=I{T}'),
       ('Saved against the standard (work done before kick-off or not needed)', f'=E{T}-I{T}'),
       ('Of which not charged — investment (engineering hours)', f'=J{T}'),
       ('Investment incl. project management, QA lead, architecture and buffer (pro rata)', f'=IF(08_Consolidated_Dashboard!$C$11=0,0,ROUND(J{T}*08_Consolidated_Dashboard!$C$23/08_Consolidated_Dashboard!$C$11,0))'),
       ('Chargeable grand total (08 grand total − investment)', f'=08_Consolidated_Dashboard!$C$23-B{S + 4}'),
       ('Net to 08 row 10 (excl. epics, user stories, wireframes and mock-ups, which sit in 03 / 04, and the test cases moved from 7.1)',
        f'=I{T}-I{POS["RB-08"]}-I{POS["RB-09"]}-I{POS["RB-10"]}-I{POS["RB-11"]}-E{POS["RB-20"]}'),
       ('Test cases moved from 7.1 (standard hours)', f'=E{POS["RB-20"]}')]
for i, (t, f) in enumerate(SUM):
    put(S + 1 + i, 1, t); put(S + 1 + i, 2, f, bold=True, fmt='#,##0')
for c, w in zip('ABCDEFGHIJKLM', [44, 40, 34, 11, 11, 22, 22, 9, 11, 11, 40, 20, 30]): ws.column_dimensions[c].width = w
ws.column_dimensions['A'].width = 44
ws.freeze_panes = None          # no frozen rows: the list starts at row H0 and must stay reachable on any screen
c = ws['A3']; c.value = f'↓ Go to the deliverables list (row {H0}) — mark each one Signed off / Done, awaiting sign-off / Partly done / Not done / Not needed'
c.hyperlink = f"#'{RB}'!A{H0}"; c.font = F(size=10, bold=True, color='FF1D4ED8', underline='single')
NET = f'{Q}!$B${S + 6}'; INV = f'{Q}!$B${S + 4}'
P = {k: f'{Q}!$I${v}' for k, v in POS.items()}; PE = {k: f'{Q}!$E${v}' for k, v in POS.items()}
H_ = lambda k: f'{Q}!$H${POS[k]}'
P['REQF'] = f'(00_Assumptions!$B$87*{H_("RB-10")}+(1-00_Assumptions!$B$87)*{H_("RB-11")})'
P['UXF'] = f'({Q}!$B$34*{H_("RB-08")}+(1-{Q}!$B$34)*{H_("RB-09")})'

# ------------------------------------------------------------------ 03 / 04: standard cols T, U; E, F x effort %
for sh, tot in (('03_Phase1_Modulewise', 12), ('04_Platform_Services', 11)):
    W = wb[sh]
    for c, h in ((20, 'Req\n(standard)'), (21, 'UX\n(standard)')):
        W.cell(4, c).value = h; W.cell(4, c)._style = copy.copy(W.cell(4, 5)._style); W.column_dimensions[chr(64 + c)].width = 10
    for rr in range(5, tot):
        for col, std_c, key in ((5, 20, 'REQF'), (6, 21, 'UXF')):
            f = W.cell(rr, col).value
            m = re.match(r'^=ROUND\((.*)\*\(1-IF\(02_Module_Inputs!\$J\$\d+=TRUE\(\),00_Assumptions!\$B\$\d+,0\)\),0\)$', f)
            assert m, (sh, rr, col, f)
            W.cell(rr, std_c).value = f'=ROUND({m.group(1)},0)'; W.cell(rr, std_c)._style = copy.copy(W.cell(rr, col)._style)
            W.cell(rr, col).value = f'=ROUND({chr(64 + std_c)}{rr}*{P[key]},0)'
    for c in (20, 21):
        W.cell(tot, c).value = f'=SUM({chr(64 + c)}5:{chr(64 + c)}{tot - 1})'; W.cell(tot, c)._style = copy.copy(W.cell(tot, 5)._style)
    W['A2'] = (W['A2'].value or '') + ' Req and UX = standard hours (cols T, U) × the effort % of 01A (epics / user stories RB-10, RB-11; wireframes / mock-ups RB-08, RB-09).'

# ------------------------------------------------------------------ 07 formulas
L.cell(6, 2).value = '   Epics, user stories & acceptance criteria (backlog)'; L.cell(6, 7).value = '03/04 col E (standard × 01A RB-10, RB-11)'
L.cell(7, 2).value = '   FRD and requirement artefacts — system overview, landscape, statecharts, business concepts, IA, workflows'; L.cell(7, 3).value = '=' + '+'.join(P[f'RB-0{k}'] for k in range(1, 8)); L.cell(7, 7).value = '01A RB-01–RB-07'
L.cell(8, 3).value = f'={P["RB-14"]}'; L.cell(8, 7).value = '01A RB-14'
line(9, '1.4', '   Sprint & release plan', f'={P["RB-17"]}', '01A RB-17')
line(10, '1.5', '   Test strategy & test case documentation (test cases moved from 7.1)', f'={P["RB-19"]}+{P["RB-20"]}', '01A RB-19, RB-20')
line(11, '1.6', '   Other pre-development deliverables', f'={P["RB-21"]}+{P["RB-22"]}', '01A RB-21, RB-22')
L['C5'] = '=SUM(C6:C11)'
L['B5'] = 'REQUIREMENT ANALYSIS & BUILD PREPARATION (backlog, plans, test preparation)'
L['B12'] = 'DESIGN (HLD + LLD)'; L['C12'] = '=SUM(C13:C14)'
L['C13'] = f'={P["RB-12"]}+{P["RB-13"]}'; L['G13'] = '01A RB-12, RB-13'; L['B13'] = '   HLD and database design (ERD) — architecture, services, deployment, integrations, data model'
line(14, '2.2', '   Low-level design — module design, API specifications, database schema', f'={P["RB-18"]}', '01A RB-18')
L['C16'] = f'={P["RB-15"]}'; L['G16'] = '01A RB-15'
L['G18'] = '03/04 col F (standard × 01A RB-08, RB-09)'; L['B18'] = '   Wireframes and high-fidelity mock-ups for all screens (responsive layouts)'
L['C20'] = f'={P["RB-16"]}'; L['G20'] = '01A RB-16'
assert str(L['A31'].value) == '7.1' and str(L['A32'].value) == '7.2' and L['B49'].value == 'GRAND TOTAL', (L['A31'].value, L['B49'].value)
L['C31'] = f'=ROUND({RAWF},0)-{PE["RB-20"]}'; L['G31'] = '03/04 col N × functional share (00 Sec 18) − test cases (01A RB-20)'
L['C32'] = f'=(03_Phase1_Modulewise!N12+04_Platform_Services!N11)-ROUND({RAWF},0)'
for rr in range(5, 50):
    f = L.cell(rr, 6).value
    if isinstance(f, str) and f.startswith('=C'): L.cell(rr, 6).value = f'=C{rr}/$C$49'

# 09 layer bands: test cases (1.5) count as testing, not as requirements & design
R9 = wb['09_Reconciliation']
R9['C10'] = R9['C10'].value + '-07_Line_Item_Estimate!C10'; R9['B10'] = 'Requirements & design (07 §1–5 excl. 1.5 test cases)'
R9['C15'] = R9['C15'].value + '+07_Line_Item_Estimate!C10'; R9['B15'] = 'Testing + UAT (07 §7–8 + 1.5 test cases)'

# ------------------------------------------------------------------ 08, 00, 02, README
D = wb[S08]
D['B10'] = 'Design-phase deliverables (01A net: PRD/FRD, NFR, plans, test preparation, screens list, HLD/LLD, branding) + user guides'
D['C10'] = f'={NET}+00_Assumptions!$B$125'
D['B28'] = 'Design — HLD + LLD (07 · 2)'; D['C28'] = "='07_Line_Item_Estimate'!C12"
A = wb[A0]
for rr, t in ((54, 'Wireframes-done · Req discount (retired — see 01A)'), (61, 'Wireframes-done · UX discount (retired — see 01A)')):
    A.cell(rr, 1).value = t; A.cell(rr, 2).value = 0
    A.cell(rr, 4).value = 'Retired in template v4: the effort for work done before kick-off is set per deliverable in 01A_Requirements_Baseline.'
A['A118'] = "SECTION 17 · DESIGN-PHASE STANDARD HOURS — effort % applied in 01A_Requirements_Baseline"
A['A136'] = 'Requirement analysis duration (or Sprint 0)'
A['D136'] = ('Full requirements phase, or a short Sprint 0 (e.g. 2 weeks) when the requirements were delivered before kick-off (01A); '
             'low-level design and test cases then run one sprint ahead of development (M1)')
M = wb['02_Module_Inputs']; M['J4'] = 'Wireframes\nDone? (info)'
R = wb['README']; R['B47'] = RB; R['C47'] = 'Requirements baseline: deliverables done before kick-off, status, commercial basis, effort % (feeds 07 sections 1-5)'
for c in (2, 3): R.cell(47, c)._style = copy.copy(R.cell(46, c)._style)
R['A1'] = str(R['A1'].value).replace('v3', 'v5')
from sheet_guides import apply_guides
apply_guides(wb)
wb.save(out); print('saved', out, '| 01A rows', POS, '| summary row', S)
