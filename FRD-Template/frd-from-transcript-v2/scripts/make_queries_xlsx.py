"""Writes <out>/downloads/<Project>_Queries_for_<Client>.xlsx from the master's client queries (customer-facing, no internal references).
Usage: python make_queries_xlsx.py <master.json> [--out <project folder>] [--project "<name>"]
Customer fills columns F-I (reply dropdown, answer, name, date) and returns the file. Regenerating overwrites a filled copy: keep returned copies elsewhere."""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

import argparse
ap = argparse.ArgumentParser(); ap.add_argument('master'); ap.add_argument('--out'); ap.add_argument('--project')
args = ap.parse_args()
OUT = os.path.abspath(args.out or os.path.dirname(os.path.abspath(args.master)))
master = json.load(open(args.master, encoding='utf-8'))
meta = master['meta']
PROJ = args.project or meta.get('project') or meta.get('title') or 'Project'
CLIENT = meta.get('client_short') or meta.get('client') or 'Client'
SAFE = ''.join(ch for ch in PROJ if ch.isalnum()) or 'Project'
mods = {x['id']: x['name'] for x in master['structure']['modules']}
qs = master['client_queries'] if 'client_queries' in master else master['structure'].get('client_queries', [])
ver = f"FRD v{meta['version']}"
NAVY, BLUE, PALE, INPUT = '1F3864', '2E75B6', 'EAF1FB', 'FFF8E1'
thin = Side(style='thin', color='B7C4D6'); box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()
# ------------------------------------------------------------------ sheet 1: how to use
ws = wb.active; ws.title = 'How to use'
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 3; ws.column_dimensions['B'].width = 110
rows = [(f'{PROJ} - Questions for {CLIENT}', 'title'),
        (f"Prepared by {meta['vendor']}  |  Companion to {ver}  |  Prepared {meta['date']}", 'sub'),
        ('', None),
        ('Why we are asking', 'h'),
        ('The features in the FRD are written on some assumptions. Each question below has our assumption written as a full sentence. Where the assumption is right, you only need to say "Agree". Where it is not, please tell us what is right.', 'p'),
        ('How to fill the sheet', 'h'),
        ('1.  Open the sheet "Questions".', 'p'),
        ('2.  In column F choose Agree, Disagree or Need to discuss.', 'p'),
        ('3.  In column G write your answer or correction (the yellow cells). A short sentence is enough; add numbers where we ask for them.', 'p'),
        ('4.  Optionally add your name and the date in columns H and I.', 'p'),
        ('5.  Save the file and send it back to Deepmindz presales. You do not need to answer every question at once; unanswered questions keep our assumption.', 'p'),
        ('What happens next', 'h'),
        ('Your answers are copied into the FRD, which is then reissued. Questions marked "Before FRD sign-off" are the ones we need before the document can be approved.', 'p')]
for i, (t, k) in enumerate(rows, 2):
    c = ws.cell(row=i, column=2, value=t); c.alignment = Alignment(wrap_text=True, vertical='top')
    if k == 'title': c.font = Font(name='Calibri', size=18, bold=True, color=NAVY)
    elif k == 'sub': c.font = Font(name='Calibri', size=10, italic=True, color='5B6675')
    elif k == 'h': c.font = Font(name='Calibri', size=12, bold=True, color=BLUE)
    elif k == 'p': c.font = Font(name='Calibri', size=11); ws.row_dimensions[i].height = 32 if len(t) > 110 else 18

# ------------------------------------------------------------------ sheet 2: questions
ws = wb.create_sheet('Questions')
hdr = ['No.', 'Area', 'Question (what we need to know and why)', 'Our assumption (used until you answer)', 'Needed by',
       'Your reply\n(Agree / Disagree / Need to discuss)', 'Your answer or correction', 'Answered by', 'Date answered']
widths = [8, 22, 62, 62, 16, 20, 48, 18, 15]
ws['A1'] = f'{PROJ} - Questions for {CLIENT}'; ws['A1'].font = Font(name='Calibri', size=14, bold=True, color=NAVY)
ws['A2'] = f"{ver}  |  Please fill the yellow columns F to I and return the file to Deepmindz presales."; ws['A2'].font = Font(name='Calibri', size=10, italic=True, color='5B6675')
for j, (h, w) in enumerate(zip(hdr, widths), 1):
    c = ws.cell(row=4, column=j, value=h)
    c.font = Font(name='Calibri', size=11, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=NAVY if j <= 5 else BLUE)
    c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center'); c.border = box
    ws.column_dimensions[chr(64 + j)].width = w
ws.row_dimensions[4].height = 44
for i, q in enumerate(qs, 5):
    area = mods.get(q.get('module') or '', 'General')
    vals = [q['id'], area, q['question'], q['suggestion'], q.get('needed_by') or '', '', q.get('answer', '') or '', '', '']
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=i, column=j, value=v); c.border = box
        c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if j in (1, 5, 6, 9) else 'left')
        c.font = Font(name='Calibri', size=10, bold=(j == 1))
        if j in (6, 7, 8, 9): c.fill = PatternFill('solid', fgColor=INPUT)
        elif j == 4: c.fill = PatternFill('solid', fgColor=PALE)
    ws.row_dimensions[i].height = max(90, 15 * (max(len(q['question']), len(q['suggestion'])) // 58 + 1))
last = 4 + len(qs)
dv = DataValidation(type='list', formula1='"Agree,Disagree,Need to discuss"', allow_blank=True, showErrorMessage=True,
                    errorTitle='Choose from the list', error='Please choose Agree, Disagree or Need to discuss.')
ws.add_data_validation(dv); dv.add(f'F5:F{last}')
ws.freeze_panes = 'C5'; ws.auto_filter.ref = f'A4:I{last}'
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = '4:4'
wb.active = 1
os.makedirs(os.path.join(OUT, 'downloads'), exist_ok=True)
p = os.path.join(OUT, 'downloads', f'{SAFE}_Queries_for_{CLIENT}.xlsx'); wb.save(p); print('saved', p, len(qs), 'queries')
