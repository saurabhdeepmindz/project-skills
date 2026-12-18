"""Builds Deepmindz_Estimation_Toolkit_Template_v2.xlsx from template v1 (run once; kept for provenance).

Usage: python3 make_template_v2.py <template_v1.xlsx> <template_v2.xlsx>
Adds to v1 (all improvements found on a real bid, no customer data):
  - 00_Assumptions Sec 19 rows 147-148: holiday break (weeks) and the sprint it follows; 12_Timeline sprint formulas shift by it
  - 11_Team_Plan row 21: holiday break inside the sprint segment; person-weeks net of the holiday
  - 11B_Team_Rampup rebuilt (via make_team.py): holiday week 0 FTE, People on board = headcount, Total column,
    person-day / person-month rows, plan line, summary block (planned effort + fixed-bid buffer = grand total), 2 charts
  - 17_Customer_Queries in the default tracker format (13 columns incl. Priority, see references/queries-format.md)
"""
import sys, os, copy, json, subprocess, tempfile
import openpyxl

src, out = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from import_queries import write_queries, DEFAULT_COLS

wb = openpyxl.load_workbook(src)

def style_copy(ws, src_row, dst_row, ncols):
    for c in range(1, ncols + 1):
        s, d = ws.cell(src_row, c), ws.cell(dst_row, c)
        if s.has_style: d._style = copy.copy(s._style)

A = wb['00_Assumptions']
style_copy(A, 146, 147, 4); style_copy(A, 146, 148, 4)
A['A147'] = 'Holiday break (e.g. Christmas / New Year, Diwali week)'; A['B147'] = 0; A['C147'] = 'weeks'
A['D147'] = 'Planned break of the development team, inserted after the sprint below; later sprints shift by this many weeks. Use only for multi-day breaks — single public holidays are absorbed.'
A['A148'] = 'Holiday break falls after sprint #'; A['B148'] = 1; A['C148'] = 'sprint'
A['D148'] = 'Used by the sprint formulas in 12_Timeline_Gantt and by 11_Team_Plan row 21 / 11B'

G = wb['12_Timeline_Gantt']
SROW = {1: 17, 2: 18, 3: 20, 4: 21, 5: 23, 6: 24, 7: 26, 8: 27}
for k, r in SROW.items():
    h = f'+IF({k}>00_Assumptions!$B$148,00_Assumptions!$B$147,0)'
    G.cell(r, 3).value = f'=IF({k}>00_Assumptions!$B$138,"",00_Assumptions!$B$136+1+({k}-1)*00_Assumptions!$B$137{h})'
    G.cell(r, 4).value = f'=IF({k}>00_Assumptions!$B$138,"",00_Assumptions!$B$136+{k}*00_Assumptions!$B$137{h})'
G['A2'] = (G['A2'].value or '') + ' Sprints shift by the holiday break in 00_Assumptions rows 147–148 (0 = no break).'

# 17 in the default tracker format, sample generic questions (replace per project)
SAMPLE = [
 ['Q01', 'B6 Reports', 'Please share samples or formats of the reports and dashboards you need (example: monthly status report by region).\nTechnical: drives the number of report screens and their complexity.', 'Medium – Behaviour change', 'Drives B6 screen count and complexity', '—', '—', 'B6', 'Deepmindz — presales review', '—', 'Open', '<Customer> business', 'Standard reports with filters (A11)'],
 ['Q02', 'P1 Workflow', 'Who approves what? Please confirm the organisation hierarchy and the approval / delegation rules.\nTechnical: drives the workflow engine states and rules.', 'High – Impacts estimate', 'Drives workflow engine design', '—', '—', 'P1', 'Deepmindz — presales review', '—', 'Open', '<Customer> business', 'Up to 3 approval levels (A06)'],
 ['Q03', 'P2 Masters', 'Please share the list of masters (reference data) with sample data, and who maintains each one.\nTechnical: drives the master screens and the import wizard.', 'High – Impacts estimate', 'Drives P2 screen count', '—', '—', 'P2', 'Deepmindz — presales review', '—', 'Open', '<Customer> business', 'Up to 10 masters (A05)'],
 ['Q04', 'Integrations', 'Which external systems must the application connect to, and what data goes each way?\nTechnical: system, version, API availability, direction and frequency per interface.', 'High – Impacts estimate', 'Drives 05 endpoints and complexity', '—', '—', '05', 'Deepmindz — presales review', '—', 'Open', '<Customer> technical team', 'As listed in 05 (A08)'],
 ['Q05', 'Users & access', 'How many people will use the system, in which roles, and how will they sign in?\nTechnical: user count, concurrency, SSO / identity provider.', 'High – Impacts estimate', 'Drives P3, sizing and SSO', '—', '—', 'P3', 'Deepmindz — presales review', '—', 'Open', '<Customer> business', 'Up to 500 users (A04, A09)'],
 ['Q06', 'Hosting & security', 'Where will the system be hosted, and which security standards must it meet?\nTechnical: cloud account / data centre, OWASP, VAPT, compliance audits.', 'High – Impacts estimate', 'Anything beyond the stated scope is a Change Request', '—', '—', '06', 'Deepmindz — presales review', '—', 'Open', '<Customer> technical team', 'Customer cloud account; OWASP testing by Deepmindz (A13, A15)'],
]
write_queries(wb['17_Customer_Queries'], DEFAULT_COLS, SAMPLE, title='17 — CUSTOMER QUERIES · to be answered by <Customer>',
              sub='SAMPLE generic questions in the default tracker format — replace them with the queries document of the project (scripts/import_queries.py copies them as written).')

R = wb['README']
R['A1'] = R['A1'].value.replace('TEMPLATE v1', 'TEMPLATE v2')
tmp = tempfile.mktemp(suffix='.xlsx'); wb.save(tmp)
cfg = {'notes': ['Requirements and design: BA and UX full time; Architect and PM part time; Team Lead, DevOps and QA Lead join part time for the HLD, environment set-up and test strategy.',
                 'Sprints: full team on board; a planned holiday break (00_Assumptions rows 147–148) is not staffed. Single public holidays are absorbed.',
                 'Test week: developers ramp down to fixes; QA and DevOps peak. Final UAT: fix team part time. Go-live and hypercare: core team only.'],
       'readme': 'Template v2 (Nov 2026): holiday break rows 147–148 and holiday-aware sprint formulas; 11_Team_Plan row 21 (person-weeks net of the holiday); 11B rebuilt — holiday week 0, People on board = headcount, Total column, person-day / person-month rows, plan line, summary (planned effort + fixed-bid buffer = grand total; capacity as a check), stacked FTE chart + cumulative person-days chart; 17 in the default queries-tracker format. Rates, percentages and formulas unchanged from v1.'}
cfgp = tempfile.mktemp(suffix='.json'); json.dump(cfg, open(cfgp, 'w'))
subprocess.run([sys.executable, os.path.join(HERE, 'make_team.py'), tmp, out, cfgp], check=True)
print('template v2:', out)
