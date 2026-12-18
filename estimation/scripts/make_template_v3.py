"""How template v3 was made from template v2 (provenance; run once).

v3 = v2 + defined names for every repeating block (blk.<group>.<n>), the week grid (col.week.1) and the fixed cells
the scripts read (anc.<name>) - see size_layout.py - and labels that no longer name fixed row numbers or counts.
Sizes in v3 are still the worked example (7 business modules, 6 platform services, ...): size_layout.py sizes every
block to the project.

    python3 make_template_v3.py ../template/Deepmindz_Estimation_Toolkit_Template_v2.xlsx ../template/Deepmindz_Estimation_Toolkit_Template_v3.xlsx
"""
import sys
import openpyxl
from size_layout import Layout

src, out = sys.argv[1:3]
wb = openpyxl.load_workbook(src)
Layout(wb).define()
LAB = {
    ('00_Assumptions', 'D122'): 'Screen inventory, menu / navigation map, role-screen matrix (sheet 13; as many screens as the project has)',
    ('00_Assumptions', 'D138'): 'Sprints used. The sprint rows of 12 / 14 are sized to the project by size_layout.py (an incremental UAT '
                                'window after every 2 sprints by default). Re-map 13 col G when changed.',
    ('05_Integration_Requirements', 'A25'): 'Hours of the endpoints covered by the allowance (edit the range in B)',
    ('07_Line_Item_Estimate', 'G25'): '06 Table 2 · OWASP implementation', ('07_Line_Item_Estimate', 'G29'): '06 Table 2 · performance testing',
    ('07_Line_Item_Estimate', 'G30'): '06 Table 2 · security testing', ('07_Line_Item_Estimate', 'G31'): '06 Table 2 · scalability testing',
    ('07_Line_Item_Estimate', 'G36'): '06 Table 1 · last row (production cutover)',
    ('Formula_Basis', 'E24'): 'Total must equal the screens in 02_Module_Inputs.',
    ('README', 'C23'): 'Business modules and platform services (as many as the project has): screens, complexity per layer, headless BE units (THE dial sheet)',
    ('README', 'C24'): 'Business modules rollup (one row per module of 02)', ('README', 'C28'): 'Platform services rollup (one row per service of 02)',
    ('README', 'C42'): 'Numbered assumptions (as many as needed)', ('README', 'C43'): "Customer queries, copied as written from the project's queries document",
    ('08_Consolidated_Dashboard', 'B5'): 'Business Modules (03)', ('08_Consolidated_Dashboard', 'B6'): 'Platform Services (04)',
}
NOTE = ('Template v3 (Nov 2026): every repeating part (modules, platform services, endpoints, DevOps rows, grades, roles, tasks, sprints, '
        'milestones, screens, registers, weeks) is sized to the project by scripts/size_layout.py; the counts in this file are only a '
        'worked example. Blocks and fixed cells carry defined names (blk.*, anc.*) so they follow any later insert.')
for (sh, c), v in LAB.items():
    if wb[sh][c].value is not None: wb[sh][c].value = v
R = wb['README']
R['A1'] = str(R['A1'].value).replace('v2', 'v3') if R['A1'].value else R['A1'].value
notes = [(R.cell(k, 2).value, R.cell(k, 3).value) for k in range(49, 70)]
n = max([i for i, x in enumerate(notes) if x[1]] or [-1]) + 1
import copy
for i in range(n, 0, -1):
    R.cell(49 + i, 2).value, R.cell(49 + i, 3).value = notes[i - 1]
    R.cell(49 + i, 2)._style = copy.copy(R.cell(49, 2)._style); R.cell(49 + i, 3)._style = copy.copy(R.cell(49, 3)._style)
R.cell(49, 2).value = '•'; R.cell(49, 3).value = NOTE
wb.save(out); print('saved', out)
