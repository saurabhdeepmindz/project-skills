"""Adds the "Module map" sheet to an estimate workbook: each estimate row (B1.., P1.. - as many as the project has) -> features, platform / shared
feature IDs, screens and workflows it covers, with a screen-count check against 02 and the items not costed. Effort is unchanged.

Usage: python3 add_module_map.py <in.xlsx> <out.xlsx> <module_map.json> [<new version, e.g. v2>]
module_map.json:
  {"title": "Module 1 — Field Service Portal",  "source": "SOW v0.3 Annexure H / FRD v1.2 (where the same map is published)",
   "rows": [["B1 Work Orders", "plain words", ["F1.1", "F1.2"], "shared / platform IDs or —", "S01, S02", "W1, W2"], ...],
   "not_costed": [["F9.9", "reason"], ...],
   "cross_cutting": ["Cross-cutting (not a module row)", "what it covers", "IDs"],
   "features_total": 37}      # number of module features in the source (for the completeness line)
Screens text: IDs like S01, M1-S01 or FD-S01 are counted; text in brackets (reused screens) and "Panel in ..." are not.
"""
import sys, os, re, copy, json
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size_layout import Layout
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

src, out, mp = sys.argv[1:4]
ver = sys.argv[4] if len(sys.argv) > 4 else None
J = json.load(open(mp, encoding='utf-8'))
title, rows, nots = J['title'], [tuple(r) for r in J['rows']], [tuple(n) for n in J.get('not_costed', [])]
CROSS = tuple(J.get('cross_cutting', ['Cross-cutting (not a module row)', 'Deployment, security, monitoring, CI/CD — carried in the DevOps / security / QA sheets', '—']))
wb = openpyxl.load_workbook(src)
from sheet_guides import strip_guides as _sg0; _sg0(wb)
NAVY, HEAD, BAND = PatternFill('solid', fgColor='FF0B1B2E'), PatternFill('solid', fgColor='FFE2E8F0'), PatternFill('solid', fgColor='FFDBEAFE')
thin = Side(style='thin', color='FFCBD5E1'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='top')
GREEN = Font(name='Arial', size=9, color='FF047857')
BLACK = Font(name='Arial', size=9, color='FF000000')

if 'Module map' in wb.sheetnames: del wb['Module map']
ws = wb.create_sheet('Module map', wb.sheetnames.index('02_Module_Inputs') + 1)
ws.sheet_view.showGridLines = False
ws['A1'] = f'MODULE MAP — estimate rows to features, screens and workflows · {title}' + (f' · {ver}' if ver else '')
ws['A1'].font = Font(name='Arial', size=13, bold=True, color='FFFFFFFF'); ws['A1'].fill = NAVY
for c in range(2, 12): ws.cell(1, c).fill = NAVY
ws['A2'] = (f"Same map as {J.get('source', 'the SOW / FRD')} (no hours or amounts there). Columns B and C are links to 02_Module_Inputs; "
            'column D counts the screens listed for the row (reused screens in brackets and panels are not counted); column E checks D against C. '
            'Shared / platform IDs show the parts of a common layer that the row builds or extends for this module.')
ws['A2'].font = Font(name='Arial', size=9, italic=True); ws['A2'].alignment = WRAP; ws.merge_cells('A2:K2'); ws.row_dimensions[2].height = 42
H = ['Row', 'Estimate module (02)', 'Web screens (02)', 'Screens listed', 'Check', 'What it covers', 'Features', 'Shared / platform IDs', 'Screens', 'Workflows', 'Features (count)']
for k, h in enumerate(H, 1):
    c = ws.cell(4, k, h); c.font = Font(name='Arial', size=9, bold=True); c.fill = HEAD; c.border = BOX; c.alignment = WRAP
for k, w in enumerate([6, 30, 9, 9, 8, 46, 26, 26, 22, 16, 9], 1): ws.column_dimensions[openpyxl.utils.get_column_letter(k)].width = w

def nscreens(t):
    if t.startswith('Panel in'): return 0
    t = re.sub(r'[A-Z0-9]+-S\d\d \(knowledge side\)', '', t)
    t = re.sub(r'\([^)]*\)', '', t)
    return len(re.findall(r'\b(?:[A-Z0-9]+-)?S\d{2,3}\b', t))

r = 5; first = r
inp = wb['02_Module_Inputs']
LY = Layout(wb)
CODE = {}                                  # module code (B1, P3 ...) -> row of 02, read from the sized workbook
for g in ('bus', 'plat'):
    for ir in LY.rows(g, '02_Module_Inputs'):
        v = str(inp.cell(ir, 1).value or '')
        if v: CODE[v.split(' ', 1)[0]] = ir
for grp, pfx in (('BUSINESS MODULES', 'B'), ('PLATFORM SERVICES', 'P')):
    c = ws.cell(r, 1, grp); c.font = Font(name='Arial', size=9, bold=True)
    for k in range(1, 12): ws.cell(r, k).fill = BAND; ws.cell(r, k).border = BOX
    r += 1
    for row in rows:
        if not row[0].startswith(pfx): continue
        code = row[0].split(' ', 1)[0]
        assert code in CODE, f'module {code} is not a row of 02_Module_Inputs ({sorted(CODE)})'
        ir = CODE[code]
        vals = [code, f"='02_Module_Inputs'!A{ir}", f"='02_Module_Inputs'!D{ir}", nscreens(row[4]), f'=IF(C{r}=D{r},"OK","Check")',
                row[1], ', '.join(row[2]) or '—', row[3], row[4], row[5], len(row[2])]
        for k, v in enumerate(vals, 1):
            c = ws.cell(r, k, v); c.border = BOX; c.alignment = WRAP
            c.font = GREEN if k in (2, 3) else BLACK
        ws.cell(r, 1).font = Font(name='Arial', size=9, bold=True)
        r += 1
last = r - 1
c = ws.cell(r, 1, 'CROSS-CUTTING'); c.font = Font(name='Arial', size=9, bold=True)
for k in range(1, 12): ws.cell(r, k).fill = BAND; ws.cell(r, k).border = BOX
r += 1
for k, v in enumerate(['—', CROSS[0], '—', '—', '—', CROSS[1], '—', CROSS[2], '—', '—', 0], 1):
    c = ws.cell(r, k, v); c.border = BOX; c.alignment = WRAP; c.font = BLACK
r += 2
tot = [('Total web screens in 02_Module_Inputs', f"=SUM(C{first}:C{last})"), ('Total screens listed in this map', f"=SUM(D{first}:D{last})"),
       ('Module features mapped to a row', f"=SUM(K{first}:K{last})"), ('Module features in the source (FRD / SOW)', J.get('features_total', len([f for x in rows for f in x[2]]))),
       ('Rows failing the screen check', f'=COUNTIF(E{first}:E{last},"Check")')]
for lab, v in tot:
    ws.cell(r, 2, lab).font = Font(name='Arial', size=9, bold=True)
    c = ws.cell(r, 4, v); c.font = BLACK; c.border = BOX
    r += 1
r += 1
ws.cell(r, 1, 'NOT COSTED IN THIS ESTIMATE').font = Font(name='Arial', size=9, bold=True); r += 1
for a, b in nots:
    ws.cell(r, 2, a).font = Font(name='Arial', size=9, bold=True)
    c = ws.cell(r, 6, b); c.font = BLACK; c.alignment = WRAP; ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=10)
    ws.row_dimensions[r].height = 26; r += 1
ws.freeze_panes = 'C5'

# README: title version, new note on top, sheet named in the notes
R = wb['README']
if ver: R['A1'] = re.sub(r'· v\d+', '· ' + ver, R['A1'].value, count=1)
notes = [(R.cell(k, 2).value, R.cell(k, 3).value) for k in range(49, 70)]
n = max([i for i, x in enumerate(notes) if x[1]] or [-1]) + 1
for i in range(n, 0, -1):
    R.cell(49 + i, 2).value, R.cell(49 + i, 3).value = notes[i - 1]
    R.cell(49 + i, 2)._style = copy.copy(R.cell(49, 2)._style); R.cell(49 + i, 3)._style = copy.copy(R.cell(49, 3)._style)
R.row_dimensions[49 + n].height = R.row_dimensions[49].height
R.cell(49, 2).value = '•'
R.cell(49, 3).value = (f'{ver or "this version"}: sheet "Module map" (after 02_Module_Inputs) — each estimate row (B / P rows) mapped to the features, '
                       f"shared IDs, screens and workflows it covers, with a screen-count check against 02 and the items not costed (same map as {J.get('source', 'the SOW / FRD')}). No effort change.")
from sheet_guides import strip_guides as _sg, apply_guides as _ag; _ag(wb)
wb.save(out)
print('saved', out, 'rows', first, last)
