"""Fills the Deepmindz estimation template for one project from a project data file, sized to the project.

Usage: python3 build_estimate.py <project.py> <template.xlsx> <out.xlsx>

The template's row counts are only an example. Before filling, every repeating part of the workbook is sized to the
project with size_layout.py (as many business modules, platform services, endpoints, screens, sprints, milestones,
roles, tasks, DevOps rows and register rows as the project file lists; weeks of the Gantt from the timeline). The
workbook stays formula-driven: this script writes INPUT cells (blue) and labels only - never totals. After running:
make_team.py (team + 11B), import_queries.py (17), recalculate, check_estimate.py.

<project.py> is a plain Python file (see examples/sample_project/project.py). Everything is optional except the modules.
  PROJECT     dict(customer, project, phase='Phase 1', version='v1', date, short) - titles and README
  KEY         reference key line (SRC1 = ..., A## = assumption, Q## = query)
  README_NOTES list of notes (newest first) for README "NOTES FOR THIS ESTIMATE"
  KICKOFF     datetime (a Monday);  KICKOFF_NOTE
  TIMELINE    {00_Assumptions row: value} for Sec 19 (136 RA weeks, 137 sprint length, 138 sprints, 139 UAT weeks,
              140 security, 141 performance, 142 overlap, 143 final UAT, 144 go-live, 145 hypercare, 146 overlap)
  TIMELINE_NOTES {row: note};  UAT_EVERY  an incremental UAT window after every n sprints (default 2)
  HOLIDAY     dict(weeks=0, after_sprint=1, note='...')   multi-day break of the development team (single days are absorbed)
  DESIGN_NOTES {00_Assumptions row 120-125: note} (PRD, NFR, screens list, HLD, branding, user guides)
  BASELINE    {'RB-01': dict(status, basis, evidence, signed, notes, name, covers, std), ...}  template v5 sheet
              01A_Requirements_Baseline - work done before kick-off. status: 'Signed off' | 'Done, awaiting sign-off' |
              'Partly done' | 'Not done' | 'Not needed'; basis: 'In this estimate' | 'Separate agreement' |
              'Investment (not charged)'. Template v5 codes: A artefacts RB-01 FRD, 02 system overview, 03 functional
              landscape, 04 statechart, 05 business concepts / terms, 06 information architecture, 07 workflows,
              08 wireframes, 09 high-fidelity mock-ups, 10 epics, 11 user stories, 12 HLD, 13 database design (ERD);
              B build preparation RB-14 NFR, 15 screens list, 16 design system, 17 sprint plan, 18 LLD, 19 test
              strategy, 20 test cases; C RB-21, RB-22 spare (template v4 had RB-01..RB-17 — see pitfalls.md).
  BASELINE_PARAMS dict(awaiting=0.2, partly=0.5, lld_per_module=12, sprint_plan=16, test_strategy=0, test_case_share=0.3,
              system_overview=8, landscape=8, statecharts=2, statechart_hours=4, concepts=8, roles=5, ia_per_role=4,
              workflows=10, workflow_hours=6, wireframe_share=0.4, erd_share=0.2, sprint0=False)  sprint0=True relabels the requirement-analysis rows of 12 as Sprint 0 (set TIMELINE {136: 2})
  RATES       {00_Assumptions cell: value} - only with the user's approval (rates, %s)
  BUSINESS    [(name, web_screens, FE, BE, AI, Integ, addl_BE_units, UX, notes[, wireframes_done])]   any number of rows
              (wireframes_done is information only from template v4 - work done before kick-off goes in BASELINE)
  PLATFORM    [(name, ...same...)]                                                                     any number of rows
              names start with their code (B1 ..., P1 ...); complexity 'None' | 'Low' | 'Medium' | 'High'
              (older project files: MODULES {02 row: tuple} with rows 6-12 business and 14-19 platform still work)
  ENDPOINTS   [(module, endpoint, protocol, complexity, assumption_id)]   any number
  INTEG_SECTION {label in 05 col A (integration section): text}
  DEVOPS      [(label, complexity, design, implementation, validation, runbook)]  Table 1 rows, any number; the LAST
              row is production cutover (07 line 9.2 reads it). Older files: {06 row: tuple}.
  SECPERF     [(label, planning, build, fix, report)] x4 in the order OWASP implementation, security testing,
              performance testing, scalability testing (older files: {06 row 19-22: tuple})
  GRADES      [(grade, experience years)]   the pyramid grades, any number (11 rows 6.., 10)
  TEAM_ROLES  [(role, grade, skills, headcount, [seg1..seg5 FTE])] any number (or use make_team.py)
  ARCH_TASKS / QA_TASKS [(activity, basis, detail, hours)]  any number
  SCREENS     [(module_code, screen, source, assumption, sprint)]  any number; count per module must equal 02
  SPRINTS     {sprint_no: (theme, back_end_features)}  (screens per sprint are filled from SCREENS)
  TEST_PLAN   {'security'|'performance'|'final_uat'|'go_live'|'hypercare': text}  (older files: {14 row 20-24: text})
  MILESTONES  [(id, name, deliverables, pct, link)]  any number, total 100 %. link = the 12_Timeline row whose end week
              the milestone takes: 'Kick-off', 'RA', 'Sprint 3', 'UAT 2', 'Security', 'Performance', 'Final UAT',
              'Go-Live', 'Hypercare' (older files: '=D19' etc. in template v2 rows - translated)
  PAYMENT_NOTE text for the note under 15
  ASSUMPTIONS [(id, category, assumption, impact, linked_queries)] -> 16;  OUT_OF_SCOPE [(item, notes, route)] -> 18
  AI_IDEAS    [(feature, what, where, value, complexity)] -> 19
  REPLACE     [(old, new)] wording replacements in labels (e.g. template stack names -> project stack)
  CELLS       {(sheet, cell): value} any other label / note cell - coordinates AFTER sizing (check with
              `size_layout.py <out.xlsx> --show`); prefer the variables above
  SIZES       {group: rows} to force a size (e.g. {'queries': 40}); groups in size_layout.py
"""
import sys, os, re, runpy, datetime
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size_layout import Layout, S02, S05, S06, S10, S11, S11A, S12, S13, S14, S15, S16, S18, S19

cfg = runpy.run_path(sys.argv[1]); TPL, OUT = sys.argv[2], sys.argv[3]
G_ = lambda k, d=None: cfg.get(k, d)
wb = openpyxl.load_workbook(TPL)
from sheet_guides import strip_guides, apply_guides
strip_guides(wb)                      # legends are re-applied after sizing and filling
L = Layout(wb)

# ------------------------------------------------------------------ inputs in their v2 (row-keyed) or list form
def mods():
    if G_('BUSINESS') is not None or G_('PLATFORM') is not None:
        return list(G_('BUSINESS') or []), list(G_('PLATFORM') or [])
    M = G_('MODULES') or {}
    if isinstance(M, dict):
        return [M[r] for r in sorted(M) if r < 13], [M[r] for r in sorted(M) if r > 13]
    return [m for m in M if str(m[0]).startswith('B')], [m for m in M if str(m[0]).startswith('P')]
BUS, PLAT = mods()
assert BUS or PLAT, 'BUSINESS / PLATFORM (or MODULES) are required'
DEVOPS = G_('DEVOPS'); DEVOPS_ROWS = None
if isinstance(DEVOPS, dict):                  # older form: overrides of template v2 rows 6-13; the other rows keep the template
    DEVOPS_ROWS, DEVOPS = {r - 6: v for r, v in DEVOPS.items()}, None
SECPERF = G_('SECPERF')
if isinstance(SECPERF, dict): SECPERF = {r - 19: v for r, v in SECPERF.items()}
elif SECPERF: SECPERF = dict(enumerate(SECPERF))
TL = G_('TIMELINE') or {}
A = wb['00_Assumptions']
nsp = int(TL.get(138, A['B138'].value or 6))
if G_('SCREENS'): nsp = max(nsp, max(int(s[4]) for s in G_('SCREENS') if s[4]))

# ------------------------------------------------------------------ size every part to the project
SZ = {'bus': len(BUS), 'plat': len(PLAT)}
for g, k in (('integ', 'ENDPOINTS'), ('devops', None), ('grade', 'GRADES'), ('role', 'TEAM_ROLES'), ('arch', 'ARCH_TASKS'),
             ('qa', 'QA_TASKS'), ('screens', 'SCREENS'), ('milestone', 'MILESTONES'), ('assump', 'ASSUMPTIONS'),
             ('oos', 'OUT_OF_SCOPE'), ('ai', 'AI_IDEAS')):
    v = DEVOPS if g == 'devops' else G_(k)
    if v: SZ[g] = len(v)
SZ.update(G_('SIZES') or {})
for g, n in SZ.items():
    if n: L.resize(g, n)
L.resize_sprints(nsp, int(G_('UAT_EVERY') or 2))
_v = lambda r: TL.get(r, A.cell(r, 2).value or 0)
weeks = int(_v(136) + nsp * _v(137) + (G_('HOLIDAY') or {}).get('weeks', _v(147)) + max(_v(140), _v(141)) + _v(143) - _v(146) + _v(144) + _v(145) + 2)
L.resize_weeks(weeks)

P = G_('PROJECT', {})
cust, proj, phase = P.get('customer', '<Customer>'), P.get('project', '<Project name>'), P.get('phase', 'Phase 1')
ver, short = P.get('version', 'v1'), P.get('short', f"{cust} — {P.get('project', '<Project>')}")
TITLE = f'{cust} — {proj} · {phase}'

# README
R = wb['README']
R['A1'] = f'DEEPMINDZ ESTIMATION · {TITLE} · {ver}'
if G_('KEY'): R['A3'] = G_('KEY')
if G_('README_NOTES'):
    R['A48'] = 'NOTES FOR THIS ESTIMATE'
    for r in range(49, 70):
        for c in (1, 2, 3): R.cell(r, c).value = None
    for k, t in enumerate(G_('README_NOTES')):
        R.cell(49 + k, 2).value = '•'; R.cell(49 + k, 3).value = t

# 00 Assumptions
for cell, v in (G_('RATES') or {}).items(): A[cell] = v
if G_('KICKOFF'): A['B135'] = G_('KICKOFF')
if G_('KICKOFF_NOTE'): A['D135'] = G_('KICKOFF_NOTE')
for r, v in TL.items(): A.cell(r, 2).value = v
A['B138'] = nsp
for r, v in (G_('TIMELINE_NOTES') or {}).items(): A.cell(r, 4).value = v
H = G_('HOLIDAY') or {}
if H: A['B147'] = H.get('weeks', 0); A['B148'] = H.get('after_sprint', 1); A['D147'] = H.get('note', A['D147'].value)
for r, v in (G_('DESIGN_NOTES') or {}).items(): A.cell(r, 4).value = v

# 01A Requirements baseline (template v4)
BL, BLP = G_('BASELINE') or {}, G_('BASELINE_PARAMS') or {}
if '01A_Requirements_Baseline' in wb.sheetnames:
    RBs = wb['01A_Requirements_Baseline']
    pos = {str(RBs.cell(r, 1).value): r for r in range(1, RBs.max_row + 1) if str(RBs.cell(r, 1).value or '').startswith('RB-')}
    for k, cell in (('awaiting', 'B7'), ('partly', 'B8'), ('lld_per_module', 'B20'), ('sprint_plan', 'B22'),
                    ('test_strategy', 'B23'), ('test_case_share', 'B24'), ('system_overview', 'B25'), ('landscape', 'B26'),
                    ('statecharts', 'B27'), ('statechart_hours', 'B28'), ('concepts', 'B29'), ('roles', 'B30'), ('ia_per_role', 'B31'),
                    ('workflows', 'B32'), ('workflow_hours', 'B33'), ('wireframe_share', 'B34'), ('erd_share', 'B35')):
        if k in BLP: RBs[cell] = BLP[k]
    for code, d in BL.items():
        assert code in pos, f'BASELINE: unknown deliverable {code} ({min(pos)} .. {max(pos)})'
        r = pos[code]
        for k, c in (('name', 2), ('covers', 3), ('std', 5), ('status', 6), ('basis', 7), ('evidence', 11), ('signed', 12), ('notes', 13)):
            if k in d: RBs.cell(r, c).value = d[k]
    if not BL and any(len(x) > 9 and x[9] for x in BUS + PLAT):
        print('NOTE: "wireframes done" is no longer a discount in template v4 - set BASELINE (01A) for work done before kick-off')

# 12 Gantt: the requirement-analysis rows become Sprint 0 when the requirements were delivered before kick-off
if BLP.get('sprint0'):
    G12 = wb['12_Timeline_Gantt']
    assert 'REQUIREMENT' in str(G12['A7'].value).upper(), '12_Timeline_Gantt rows 7-14 are not the requirement-analysis rows'
    for r, t in ((7, 'SPRINT 0 — BUILD PREPARATION (requirements delivered before kick-off, 01A)'), (8, 'Requirement Analysis — Sprint 0 (M1)'),
                 (9, 'Backlog — epics, user stories, acceptance criteria'), (10, 'Sprint & release plan; test strategy and test plan'),
                 (11, 'Low-level design — first sprints (then one sprint ahead)'), (12, 'Requirements baseline check and sign-off (01A)'),
                 (13, 'Test cases — first sprints (then one sprint ahead)'), (14, 'Design system hand-over and UI kit check')):
        G12.cell(r, 1 if r == 7 else 2).value = t

# 02 Module inputs (+ 13 module check rows)
M = wb[S02]
M['A1'] = f'02 — MODULE INPUTS (edit blue cells) · {TITLE}'
S = wb[S13]
for g, rows_ in (('bus', BUS), ('plat', PLAT)):
    for r, row in zip(L.rows(g, S02), rows_):
        name, web, fe, be, ai, ig, addl, ux, notes = row[:9]
        M.cell(r, 1).value = name; M.cell(r, 3).value = phase.replace('Phase ', 'P'); M.cell(r, 4).value = web; M.cell(r, 5).value = 0
        M.cell(r, 6).value = fe; M.cell(r, 7).value = be; M.cell(r, 8).value = ai; M.cell(r, 9).value = ig
        if len(row) > 9: M.cell(r, 10).value = '=TRUE()' if row[9] else '=FALSE()'
        M.cell(r, 11).value = addl; M.cell(r, 12).value = ux; M.cell(r, 13).value = notes
    for r, row in zip(L.rows(g, S13), rows_):
        S.cell(r, 2).value = str(row[0]).split()[0]; S.cell(r, 3).value = row[0]
names = {str(v[0]).split()[0]: v[0] for v in BUS + PLAT}

# 05 Integrations
I = wb[S05]
if G_('ENDPOINTS') is not None:
    eps = list(G_('ENDPOINTS')) or [('—', '(no external endpoint)', '—', 'None', None)]
    for r, (mod, ep, prot, cx, asm) in zip(L.rows('integ'), eps):
        I.cell(r, 1).value = mod; I.cell(r, 2).value = ep; I.cell(r, 3).value = prot; I.cell(r, 4).value = cx; I.cell(r, 8).value = asm
_, r0, _ = L.anchor('integ_section')
for r in range(r0, I.max_row + 1):
    lab = I.cell(r, 1).value
    if lab in (G_('INTEG_SECTION') or {}): I.cell(r, 2).value = G_('INTEG_SECTION')[lab]

# 06 DevOps & security
D = wb[S06]
if DEVOPS and 'cutover' not in str(DEVOPS[-1][0]).lower():
    print('NOTE: the last DevOps row is read as production cutover (07 line 9.2) - make it the cutover row')
_dv = list(L.rows('devops', i=1))
for r, (lab, cx, a, b, c, d) in (zip(_dv, DEVOPS) if DEVOPS else ((_dv[k], v) for k, v in (DEVOPS_ROWS or {}).items())):
    D.cell(r, 1).value = lab; D.cell(r, 2).value = cx
    for i, v in enumerate((a, b, c, d)): D.cell(r, 3 + i).value = v
_, s0, _ = L.anchor('secperf_first')
for k, (lab, a, b, c, d) in (SECPERF or {}).items():
    D.cell(s0 + k, 1).value = lab
    for i, v in enumerate((a, b, c, d)): D.cell(s0 + k, 3 + i).value = v

# 08 / 10 titles
wb['08_Consolidated_Dashboard']['B23'] = f'GRAND TOTAL — {TITLE} (fixed bid)'
E = wb[S10]
E['A1'] = f'{cust.upper()} — {proj.upper()} · {phase.upper()} · EXECUTIVE SUMMARY'
E['A2'] = f'{short} · Deepmindz Innovations · effort estimate {ver} ({P.get("date", datetime.date.today().strftime("%d %b %Y"))})'

# 11 Team plan / 11A
T = wb[S11]
for r, (grade, exp) in zip(L.rows('grade', S11), G_('GRADES') or []):
    T.cell(r, 1).value = grade; T.cell(r, 2).value = exp
for r, (role, grade, skills, hc, fte) in zip(L.rows('role', S11), G_('TEAM_ROLES') or []):
    T.cell(r, 1).value = role; T.cell(r, 2).value = grade; T.cell(r, 4).value = skills; T.cell(r, 5).value = hc
    for i, v in enumerate(fte): T.cell(r, 6 + i).value = v
RR = wb[S11A]
for g, key in (('arch', 'ARCH_TASKS'), ('qa', 'QA_TASKS')):
    if G_(key):
        for r, (act, basis, det, hrs) in zip(L.rows(g), G_(key)):
            RR.cell(r, 1).value = act; RR.cell(r, 2).value = basis; RR.cell(r, 3).value = det; RR.cell(r, 5).value = hrs

# 13 Screens
if G_('SCREENS'):
    scr = G_('SCREENS')
    S['A1'] = f'13 — SCREENS LIST & SPRINT MAP · {len(scr)} screens'
    for k, (r, (mod, name, src, asm, sp)) in enumerate(zip(L.rows('screens'), scr)):
        S.cell(r, 1).value = k + 1; S.cell(r, 2).value = mod; S.cell(r, 3).value = names.get(mod, mod)
        S.cell(r, 4).value = name; S.cell(r, 5).value = src; S.cell(r, 6).value = asm; S.cell(r, 7).value = sp

# 14 Sprint plan (rows sized by size_layout: 'Sprint n' and 'UAT j' in column A)
Pn = wb[S14]
for r in L.rows('sprint', S14):
    lab = str(Pn.cell(r, 1).value or '')
    m = re.match(r'Sprint (\d+)', lab)
    if m:
        k = int(m.group(1)); th, be = (G_('SPRINTS') or {}).get(k, (None, None))
        Pn.cell(r, 2).value = th; Pn.cell(r, 9).value = be
        Pn.cell(r, 8).value = '\n'.join(f'{x[0]} {x[1]}' for x in (G_('SCREENS') or []) if x[4] == k)
    else:
        rng = re.search(r'\((Sprints? [^)]*)\)', str(wb[S12].cell(r - L.rows('sprint', S14)[0] + L.rows('sprint', S12)[0], 2).value or ''))
        Pn.cell(r, 2).value = 'Client incremental UAT'
        Pn.cell(r, 8).value = f'{cust} tests {rng.group(1) if rng else "the last sprints"} on the UAT environment (in parallel with the next activity)'
_, t0, _ = L.anchor('testplan_first')
TKEY = {'security': 0, 'performance': 1, 'final_uat': 2, 'go_live': 3, 'hypercare': 4}
for k, v in (G_('TEST_PLAN') or {}).items():
    Pn.cell(t0 + (TKEY[k] if k in TKEY else int(k) - 20), 8).value = v

# 15 Milestones (+ 12 milestone rows and 10 summary rows follow by formula)
F = wb[S15]; Gt = wb[S12]
V2ROWS = {8: 'RA', 30: 'Security', 31: 'Performance', 32: 'Final UAT', 33: 'Go-Live', 34: 'Hypercare',
          17: 'Sprint 1', 18: 'Sprint 2', 19: 'UAT 1', 20: 'Sprint 3', 21: 'Sprint 4', 22: 'UAT 2', 23: 'Sprint 5', 24: 'Sprint 6',
          25: 'UAT 3', 26: 'Sprint 7', 27: 'Sprint 8', 28: 'UAT 4'}
def gantt_row(label):
    lab = label.strip()
    m = re.fullmatch(r'=D(\d+)', lab)
    if m: lab = V2ROWS.get(int(m.group(1)), lab)
    if lab.lower() in ('kick-off', 'kickoff', '=1', 'start'): return None
    code = {'ra': None, 'security': 'T1', 'performance': 'T2', 'final uat': 'F', 'go-live': 'G', 'go live': 'G', 'hypercare': 'H'}
    m = re.fullmatch(r'(Sprint|UAT) (\d+)', lab, re.I)
    want = (('S' if m.group(1).lower() == 'sprint' else 'U') + m.group(2)) if m else code.get(lab.lower(), lab)
    for r in range(1, Gt.max_row + 1):
        a, b = str(Gt.cell(r, 1).value or ''), str(Gt.cell(r, 2).value or '')
        if (want is None and b.startswith('Requirement Analysis')) or (want and a == want): return r
    raise ValueError(f'milestone link {label!r}: no such row in 12_Timeline_Gantt')
_, gw, _ = L.anchor('gantt_weeks')
if G_('MILESTONES'):
    ms = G_('MILESTONES'); assert abs(sum(m[3] for m in ms) - 1) < 1e-9, 'milestone payments must total 100 %'
    for r, gr, (mid, name, deliv, pct, link) in zip(L.rows('milestone', S15), L.rows('milestone', S12), ms):
        F.cell(r, 1).value = mid; F.cell(r, 2).value = name; F.cell(r, 3).value = deliv; F.cell(r, 6).value = pct
        F.cell(r, 4).value = f'={S12}!D{gr}'; F.cell(r, 5).value = f'={S12}!G{gr}'
        F.cell(r, 8).value = f'=D{r}/{S12}!$D${gw}'
        tr = gantt_row(str(link)); ref = '=1' if tr is None else f'=D{tr}'
        Gt.cell(gr, 1).value = mid; Gt.cell(gr, 2).value = f'{mid} · {name}'; Gt.cell(gr, 3).value = ref; Gt.cell(gr, 4).value = ref
if G_('PAYMENT_NOTE'): L.cell('pay_note').value = G_('PAYMENT_NOTE')

# 16-19 registers
def put(sheet, g, rows_, ncols):
    ws = wb[sheet]
    for r, row in zip(L.rows(g), rows_):
        for c in range(1, ncols + 1): ws.cell(r, c).value = row[c - 1] if c - 1 < len(row) else None
if G_('ASSUMPTIONS'):
    if G_('KEY'): wb[S16]['A2'] = G_('KEY')
    put(S16, 'assump', G_('ASSUMPTIONS'), 5)
if G_('OUT_OF_SCOPE'): put(S18, 'oos', [(k + 1,) + tuple(o) for k, o in enumerate(G_('OUT_OF_SCOPE'))], 4)
if G_('AI_IDEAS'): put(S19, 'ai', [(k + 1,) + tuple(a) for k, a in enumerate(G_('AI_IDEAS'))], 6)
wb['17_Customer_Queries']['A1'] = f'17 — CUSTOMER QUERIES · to be answered by {cust}'

# wording replacements and free cells
REPL = G_('REPLACE') or []
for ws in wb:
    if ws.title in ('16_Assumptions_Register', '17_Customer_Queries', '18_Out_of_Scope'): continue
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and not c.value.startswith('='):
                v = c.value
                for a, b in REPL: v = v.replace(a, b)
                v = v.replace('<Customer>', cust).replace('<Project name>', proj)
                if v != c.value: c.value = v
for (sh, cell), v in (G_('CELLS') or {}).items(): wb[sh][cell] = v
apply_guides(wb)
wb.save(OUT)
print('saved', OUT); L.show()
