"""Contents sheet + a legend on every sheet of an estimate workbook (template v5).

apply_guides(wb) is idempotent: it (re)builds the "Contents" sheet (first sheet, one row per worksheet with a link,
purpose, inputs / outputs and audience), and on every sheet writes
  - a LEGEND block to the right of the sheet's table (colour key, purpose, every column: meaning and how it is derived),
    with a "← Contents" link at its top and a link to Formula_Basis;
  - a hover note on each column header it explains.
The block's position is kept in a defined name (lgd.<sheet>) and removed before it is written again, so the scripts that
change a sheet (build_estimate, make_team, import_queries, add_module_map) call apply_guides() last.
The texts are generic (no project content); counts in them are examples.
"""
import re
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as CL, column_index_from_string as CI
from openpyxl.workbook.defined_name import DefinedName

CONTENTS = 'Contents'
NAVY = PatternFill('solid', fgColor='FF1E3A5F'); LIGHT = PatternFill('solid', fgColor='FFF8FAFC'); INP = PatternFill('solid', fgColor='FFFEF9C3')
thin = Side(style='thin', color='FFCBD5E1'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name='Arial', size=k.pop('size', 9), **k)
WR = Alignment(wrap_text=True, vertical='top')

# sheet -> (purpose, inputs -> outputs, audience, [(column header, meaning and derivation)])
G = {
 'README': ('How to use the workbook, the reference key and the notes of each version.', 'Version notes → —', 'Internal', []),
 '00_Assumptions': ('Single source of truth for every rate, percentage, design-phase standard hour and timeline parameter.',
    'Rates and % (blue) → every effort formula', 'Internal (rates)',
    [('Parameter', 'Name of the rate or setting, grouped in numbered sections (Sec 2 front end … Sec 19 timeline).'),
     ('Value', 'Blue = input. Change only with approval: every sheet recalculates from here.'),
     ('Unit', 'hrs / screen, hrs, %, weeks, count …'),
     ('Note / Source', 'Why the value is what it is, or which sheet reads it.')]),
 '01_Estimation_Basis': ('Industry reference ranges the rates are calibrated against (reference only).', '— → justification of 00', 'Internal',
    [('Layer', 'Engineering layer (front end, back end, …).'), ('Complexity', 'Low / Medium / High.'),
     ('Range (hours)', 'Typical hours per screen seen in the industry for that layer and complexity.'), ('Basis / Notes', 'Source of the range.')]),
 '01A_Requirements_Baseline': ('Requirements-phase deliverables: what was signed off or partly done before kick-off, and what this estimate still includes.',
    'Status, basis, evidence (blue) → 07 sections 1–5, 03/04 cols E–F, 08 row 10', 'Internal; mirrored in the budgetary "Requirements baseline"',
    [('Status', 'Signed off 0 % · Done, awaiting sign-off (input, default 20 %) · Partly done (input, default 50 %) · Not done 100 % · Not needed 0 %.'),
     ('Effort %', 'From the status table; 0 when the commercial basis is "Separate agreement".'),
     ('Basis', 'In this estimate · Separate agreement (0 h, costed elsewhere, e.g. T&M) · Investment (hours stay in plan and timeline, out of the price).'),
     ('Code', 'RB-nn — the deliverable code used by the formulas of 07.'),
     ('Line in 07', 'The line of 07_Line_Item_Estimate the hours flow to.'),
     ('Standard hours', 'Hours if the deliverable is done in this project: from 00 Sec 17, the per-screen requirement / UX hours (03/04 cols T, U) or the parameters above (counts × hours).'),
     ('Hours in estimate', '= standard hours × effort %.'),
     ('Of which not charged', '= hours in estimate when the basis is "Investment (not charged)".'),
     ('Evidence', 'Document, version, date, link — required when the hours are zero.')]),
 '02_Module_Inputs': ('THE dial sheet: one row per business module and platform service with the drivers of the estimate.',
    'Screens, complexity, Addl BE units (blue) → 03 / 04 and everything after', 'Internal',
    [('Module', 'Code + name (B1… business modules, P1… platform services), grouped as in the FRD / HLD.'),
     ('Type', 'Business or Platform.'), ('Phase', 'Delivery phase (P1 unless the sources say otherwise).'),
     ('Web Screens', 'Number of web screens of the module (must equal its rows in 13).'), ('Mobile Screens', 'Native mobile screens (0 for responsive web only).'),
     ('FE Complexity', 'None / Low / Medium / High → front-end hours per screen, 00 Sec 2.'),
     ('BE Complexity', 'None / Low / Medium / High → back-end hours per screen or Addl BE unit, 00 Sec 4.'),
     ('AI Complexity', 'None unless the module carries AI in this phase (00 Sec 5).'),
     ('Integ Complexity', 'Intra-module integration (wiring screens, APIs, events) → 00 Sec 6.'),
     ('Wireframes Done?', 'Information only from template v4 — work done before kick-off is set in 01A.'),
     ('Addl BE Units', 'Extra back-end work with no screen of its own (engines, schedulers, sync jobs, imports). Counted by the estimator from the FRD / HLD; reason in Notes. '
                       'Priced like a screen at the module\'s BE rate: 03 col I = (web + mobile screens + Addl BE units) × BE rate (00 Sec 4).'),
     ('UX / Wireframe', 'UX complexity → hours per screen for wireframes and UI / UX (00 Sec 9). Templated admin / config screens → Low.'),
     ('Notes', 'Source references (document, section, page) and the reasons for the choices in this row.')]),
 '03_Phase1_Modulewise': ('Effort per business module by activity (all formulas from 02 and 00).', '02 + 00 → 07, 08, 09', 'Internal',
    [('Module', 'Row of 02.'), ('Web', 'Web screens (02).'), ('Mobile', 'Mobile screens (02).'),
     ('Req Elaboration', '= standard requirement hours (col T) × the 01A effort % of epics / user stories.'),
     ('Wireframes + UI/UX', '= standard UX hours (col U) × the 01A effort % of wireframes / mock-ups.'),
     ('Frontend Web Dev', '= web screens × FE rate (00 Sec 2) × (1 + responsive uplift).'), ('Frontend Mobile Dev', '= mobile screens × mobile rate (00 Sec 3).'),
     ('Backend Dev', '= (screens + Addl BE units) × BE rate (00 Sec 4).'), ('AI / ML', '= screens × AI rate (00 Sec 5).'),
     ('Integration', '= screens × intra-module integration rate (00 Sec 6).'), ('Platform Hook-up', '= screens × hook-up rate (00 Sec 7).'),
     ('Subtotal Dev', 'Sum of the columns to the left.'), ('Testing', '= (FE + BE) × testing % (00 Sec 10).'), ('UAT', '= (FE + BE) × UAT %.'),
     ('Go-Live', '= (FE + BE) × go-live %.'), ('MODULE TOTAL', 'Subtotal + testing + UAT + go-live.'),
     ('Req (standard)', '= screens × requirement-elaboration rate (00 Sec 8) — before 01A.'), ('UX (standard)', '= screens × UX rate (00 Sec 9) — before 01A.')]),
 '03A_Req_Elaboration_Detail': ('Requirement hours of 03 / 04 split by activity, with the epics, stories and sub-tasks they imply.', '03/04 col E × 00 Sec 13 → information', 'Internal',
    [('Total Req', 'Req Elaboration of the module (03 / 04 col E).'), ('Epic ID', '= total × allocation % (00 Sec 13); same for the next five columns.'),
     ('# Epics', '= epic hours ÷ hours per epic (00 Sec 16).'), ('# Stories', '= (story + acceptance-criteria hours) ÷ hours per story.'), ('# Sub-tasks', '= sub-task hours ÷ hours per sub-task.')]),
 '03B_Frontend_Detail': ('Front-end hours of 03 / 04 split by activity (00 Sec 14).', '03/04 → information', 'Internal',
    [('Total FE', 'Front-end hours of the module.'), ('Computed Total', 'Sum of the activity split.'), ('Variance', 'Must be 0.')]),
 '03C_Backend_Detail': ('Back-end hours of 03 / 04 split by activity (00 Sec 15).', '03/04 → information', 'Internal',
    [('Combined Screens', 'Screens + Addl BE units.'), ('Total BE', 'Back-end hours of the module.'), ('Variance', 'Must be 0.')]),
 '04_Platform_Services': ('Effort per platform service by activity — same columns and formulas as 03.', '02 + 00 → 07, 08, 09', 'Internal',
    [('Req Elaboration', '= col T × the 01A effort % of epics / user stories.'), ('Wireframes + UI/UX', '= col U × the 01A effort % of wireframes / mock-ups.'),
     ('Backend Dev', '= (screens + Addl BE units) × BE rate (00 Sec 4).'), ('MODULE TOTAL', 'Subtotal + testing + UAT + go-live.')]),
 '05_Integration_Requirements': ('External integration endpoints and the integration approach.', 'Endpoints, complexity (blue) → 07 line 6.6', 'Internal',
    [('Endpoint', 'One external system interface.'), ('Type / Protocol', 'REST, SFTP, SMTP, webhook …'),
     ('Complexity', 'Low / Medium / High → hours per endpoint (00 Sec 12).'), ('Effort', '= hours per endpoint for its complexity.'), ('Assumption', 'Assumption ID in 16.')]),
 '06_DevOps_MLOps_LLMOps': ('Table 1: infrastructure workstreams (last row = production cutover). Table 2: security and performance engineering.', 'Hours (blue) → 07 lines 6.7, 6.8, 7.3–7.5, 9.2', 'Internal',
    [('Area / Workstream', 'Infrastructure, CI/CD, containers, monitoring, backup, cutover …'), ('Complexity', 'Low / Medium / High (information).'),
     ('Design / Setup', 'Hours (blue).'), ('Implementation', 'Hours (blue).'), ('Infra Validation', 'Hours (blue).'), ('Runbook', 'Hours (blue).'), ('Total', 'Sum of the four.')]),
 '07_Line_Item_Estimate': ('The customer\'s line items — requirements, design, development, testing, UAT, go-live, PM, QA lead, architecture, buffer.', '03, 04, 05, 06, 01A, 08 → customer documents', 'Internal (hours)',
    [('#', 'Line number (1–13); scripts find lines by this number.'), ('Line item', 'What the line covers.'), ('Hours', 'Formula from the source in col G.'),
     ('Person-days', '= hours ÷ 8.'), ('Person-months', '= hours ÷ 168.'), ('% of total', '= hours ÷ grand total.'), ('Source', 'Where the hours come from.')]),
 '08_Consolidated_Dashboard': ('Grand total: layers, design-phase deliverables (01A net), add-ons and the fixed-bid buffer.', '03–06, 01A → 07, 10, 11', 'Internal',
    [('Layer', 'Business modules, platform services, integrations, DevOps, security & performance, design-phase deliverables.'),
     ('Hours', 'Layer total; add-ons = % of the effort subtotal (00 Sec 11); buffer = % of the subtotal.'), ('Days', '= hours ÷ 8.')]),
 '09_Reconciliation': ('Three methods (bottom-up, layer-share benchmark, team plan) — each within ±15 %; layer bands are advisory.', '07, 11 → checks', 'Internal', []),
 '10_Executive_Summary': ('One-page summary of effort, timeline, team and milestones.', '07, 11, 12, 15 → management view', 'Internal', []),
 '11_Team_Plan': ('Team pyramid, roles, FTE per segment, capacity vs planned effort (±15 %).', 'Team (blue) → 11B, 09', 'Internal (grades)',
    [('Grade', 'Grade of the pyramid.'), ('Experience', 'Years.'), ('People', 'Headcount per grade.')]),
 '11A_Roles_Responsibilities': ('Tasks per role; named activities that justify the architect and QA lead add-ons (±10 %).', 'Tasks (blue) → checks', 'Internal',
    [('Role', 'Team role.'), ('Tasks', 'What the role does.'), ('Costed in', 'The 07 line that carries the hours.')]),
 '11B_Team_Rampup': ('Week-by-week FTE per role, person-days, plan line and the summary that ties to the grand total.', '11 + 12 → budgetary team loading', 'Internal',
    [('Week #', 'Week from kick-off; the columns are the weeks of the plan.'), ('Grade', 'Grade of the role.')]),
 '12_Timeline_Gantt': ('Timeline in weeks: requirements / Sprint 0, sprints and incremental UATs, testing, final UAT, go-live, hypercare, payment milestones.', '00 Sec 19 → 14, 15, budgetary timeline', 'Internal / customer',
    []),
 '13_Screen_List_Sprint_Map': ('Every screen with its source, assumption and sprint; counts per module tie to 02.', 'Screens (blue) → 14', 'Internal / customer',
    [('Module', 'Module code.'), ('Screen', 'Screen name.'), ('Source', 'Document and page.'), ('Assumption', 'Assumption ID.'), ('Sprint', 'Sprint that delivers it (blue).')]),
 '14_Sprint_Plan': ('Screens and back-end features per sprint, and the test plan.', '12, 13 → customer plan', 'Internal / customer',
    [('Sprint', 'Sprint or UAT window.'), ('# Screens', '= screens of 13 mapped to the sprint.'), ('Screens delivered', 'List from 13.')]),
 '15_Milestones_Payment': ('Payment milestones, each linked to a row of 12 for its week; total 100 %.', 'Milestones (blue) → budgetary commercials', 'Internal / customer',
    [('Milestone', 'Name.'), ('Deliverables', 'Acceptance criteria.'), ('Week', 'End week of the linked row of 12.'), ('Payment %', 'Blue; must add up to 100 %.'), ('Cumulative %', 'Running total.')]),
 '16_Assumptions_Register': ('Numbered assumptions behind the estimate and their impact if different.', 'Assumptions → customer documents', 'Internal / customer',
    [('ID', 'A-number used across the workbook.'), ('Assumption', 'What the estimate assumes.'), ('Impact if different', 'Effect on effort or timeline.'), ('Linked queries', 'Query IDs in 17.')]),
 '17_Customer_Queries': ('Customer queries copied as written from the queries document, with priority and the assumption used until answered.', 'Queries document → budgetary open queries', 'Internal / customer',
    [('#', 'Query ID.'), ('Question', 'As written in the queries document.'),
     ('Priority', 'High – Impacts estimate · Medium – Behaviour change · Low – Label change (what the answer can change).'),
     ('Status', 'Open / Answered …'), ('To be answered by', 'Customer business or technical team.'), ('Assum', 'The assumption used until the answer comes.')]),
 '18_Out_of_Scope': ('Explicit exclusions and how they could be taken up.', '→ customer documents', 'Internal / customer',
    [('Item', 'What is excluded.'), ('Notes', 'Why / what is included instead.'), ('Route', 'Change request, later phase, separate estimate.')]),
 '19_Phase2_AI_Opportunities': ('AI value-adds for a later phase (not in this estimate).', '→ customer documents', 'Internal / customer', []),
 'Module map': ('Map of estimate rows to the features, screens and workflows of the SOW / FRD.', 'module_map.json → traceability', 'Internal / customer', []),
 'Formula_Basis': ('Plain-English documentation of the main formulas.', '— → reference', 'Internal',
    [('Sheet', 'Sheet of the formula.'), ('Column', 'Column.'), ('Formula', 'The formula in words.')]),
}
COLOURS = [('Blue text on yellow', 'Input — the only cells to edit', INP, 'FF1D4ED8'),
           ('Black text', 'Formula — never type over it', None, 'FF000000'),
           ('Navy / grey rows', 'Headers and totals', LIGHT, 'FF1E3A5F')]
_norm = lambda v: re.sub(r'\s+', ' ', str(v or '')).strip().lower()


def _clear_old(wb, ws):
    nm = 'lgd.' + re.sub(r'[^A-Za-z0-9]', '_', ws.title)
    if nm in wb.defined_names:
        ref = wb.defined_names[nm].attr_text.split('!')[-1].replace('$', '')
        a, b = ref.split(':')
        c1, r1 = CI(re.match(r'[A-Z]+', a).group()), int(re.search(r'\d+', a).group())
        c2, r2 = CI(re.match(r'[A-Z]+', b).group()), int(re.search(r'\d+', b).group())
        for (r, c) in [k for k in list(ws._cells) if r1 <= k[0] <= r2 and c1 <= k[1] <= c2]: del ws._cells[(r, c)]
        del wb.defined_names[nm]
    for row in ws.iter_rows(max_row=12):
        for c in row:
            if c.comment is not None and c.comment.author == 'Legend': c.comment = None
    return nm


def _last_col(ws):
    return max([k[1] for k, c in ws._cells.items() if c.value not in (None, '')] or [1])


def _legend(wb, ws):
    nm = _clear_old(wb, ws)
    if ws.title == CONTENTS: return
    purpose, io, aud, cols = G.get(ws.title, ('Sheet added for this project.', '', 'Internal', []))
    lc = _last_col(ws) + 2; L = CL(lc)
    r = 1
    c = ws.cell(r, lc, '← Contents'); c.hyperlink = f"#'{CONTENTS}'!A1"; c.font = F(size=10, bold=True, color='FF1D4ED8', underline='single'); r += 1
    c = ws.cell(r, lc, f'LEGEND — {ws.title}'); c.font = F(size=10, bold=True, color='FFFFFFFF'); c.fill = NAVY; r += 1
    for t in (f'Purpose: {purpose}', f'Inputs → outputs: {io}' if io else None, f'Audience: {aud}'):
        if t: c = ws.cell(r, lc, t); c.font = F(); c.alignment = WR; r += 1
    for t, m, fill, col in COLOURS:
        c = ws.cell(r, lc, f'{t}: {m}'); c.font = F(color=col, bold=t.startswith('Navy')); c.alignment = WR
        if fill: c.fill = fill
        r += 1
    if cols:
        c = ws.cell(r, lc, 'Columns — meaning and how the value is derived'); c.font = F(bold=True, color='FF1E3A5F'); r += 1
    hdrs = [(cell, _norm(cell.value)) for row in ws.iter_rows(max_row=min(ws.max_row, 40)) for cell in row
            if isinstance(cell.value, str) and not cell.value.startswith('=') and cell.column < lc - 1]
    for key, meaning in cols:
        c = ws.cell(r, lc, f'{key}: {meaning}'); c.font = F(); c.alignment = WR; r += 1
        hit = next((cell for cell, t in hdrs if t.startswith(_norm(key))), None)
        if hit is not None and hit.comment is None:
            cm = Comment(f'{key}: {meaning}', 'Legend'); cm.width = 320; cm.height = 120; hit.comment = cm
    c = ws.cell(r, lc, 'Formulas in words: Formula_Basis'); c.hyperlink = "#'Formula_Basis'!A1"; c.font = F(color='FF1D4ED8', underline='single')
    for k in range(1, r + 1): ws.cell(k, lc).border = BOX
    ws.column_dimensions[L].width = 70; ws.column_dimensions[CL(lc - 1)].width = max(ws.column_dimensions[CL(lc - 1)].width or 0, 3)
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'{ws.title}'!${L}$1:${L}${r}")


def _contents(wb):
    if CONTENTS in wb.sheetnames: del wb[CONTENTS]
    ws = wb.create_sheet(CONTENTS, 0); ws.sheet_view.showGridLines = False
    ws['A1'] = 'CONTENTS — click a sheet name to open it; every sheet has a legend on the right and a "← Contents" link'
    ws['A1'].font = F(size=12, bold=True, color='FFFFFFFF')
    for k in range(1, 6): ws.cell(1, k).fill = NAVY
    title = next((wb[s]['A1'].value for s in wb.sheetnames if s == 'README'), '')
    ws['A2'] = str(title or ''); ws['A2'].font = F(italic=True, color='FF64748B')
    for k, h in enumerate(['#', 'Sheet', 'Purpose', 'Inputs → outputs', 'Audience'], 1):
        c = ws.cell(4, k, h); c.font = F(bold=True, color='FFFFFFFF'); c.fill = NAVY; c.border = BOX
    r = 5
    for i, s in enumerate([s for s in wb.sheetnames if s != CONTENTS], 1):
        purpose, io, aud, _ = G.get(s, ('Sheet added for this project.', '', 'Internal', []))
        vals = [i, s, purpose, io, aud]
        for k, v in enumerate(vals, 1):
            c = ws.cell(r, k, v); c.font = F(); c.alignment = WR; c.border = BOX
        c = ws.cell(r, 2); c.hyperlink = f"#'{s}'!A1"; c.font = F(bold=True, color='FF1D4ED8', underline='single')
        if 'Internal' == aud.split(' ')[0] and '/' not in aud: ws.cell(r, 5).font = F(color='FFB91C1C')
        r += 1
    ws.cell(r + 1, 1, 'Audience: "Internal" sheets show hours, grades or rates — never share them with the customer; customer documents are built from the budgetary workbook.').font = F(italic=True)
    for col, w in zip('ABCDE', [5, 30, 70, 44, 26]): ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A5'
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def strip_guides(wb):
    """Remove the legends (and keep Contents) before a script resizes sheets; apply_guides() puts them back."""
    for ws in wb.worksheets: _clear_old(wb, ws)
    return wb


# frozen panes that leave the sheet scrollable on any screen (older templates froze up to 57 rows)
FREEZE = {'07_Line_Item_Estimate': 'C5', '11_Team_Plan': None, '11A_Roles_Responsibilities': 'A6', '12_Timeline_Gantt': 'I7',
          '01A_Requirements_Baseline': None}


def _fix_freeze(ws):
    from openpyxl.worksheet.views import Selection
    f = ws.freeze_panes
    if ws.title in FREEZE: f = FREEZE[ws.title]
    else:
        m = re.match(r'([A-Z]+)(\d+)', f or '')
        if m and int(m.group(2)) > 12: f = f'{m.group(1)}1' if m.group(1) != 'A' else None
    if f in ('A1', 'A1'.lower()): f = None
    # rebuild the view cleanly: openpyxl's setter only adds selections, so stale or duplicate selections (for panes that
    # no longer exist) pile up and Excel then reports "We found a problem with some content"
    v = ws.sheet_view
    v.pane = None; v.selection = [Selection(activeCell='A1', sqref='A1')]; v.topLeftCell = None
    ws.freeze_panes = f


def apply_guides(wb):
    for ws in wb.worksheets: _fix_freeze(ws)
    _contents(wb)
    for ws in wb.worksheets:
        _legend(wb, ws)
    for i, ws in enumerate(wb.worksheets): ws.sheet_view.tabSelected = (i == 0)   # one selected tab (no grouped sheets)
    wb.active = 0
    return wb
