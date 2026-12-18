"""tracker.py - the project tracker workbook (TODO, Glossary, RTM, Change_Log), written by column NAME, never by position.

    python tracker.py init <tracker.xlsx>                      # new workbook with the standard sheets and columns
    python tracker.py add <tracker.xlsx> <updates.json>        # append / close rows (see templates/tracker-updates.example.json)
    python tracker.py next <tracker.xlsx>                      # print the next free T- / CL- ids

updates.json: {"todo": [{"Source / item": "R-D3", "Source — what it means": "...", "Item": "...", "Action needed": "...",
"Action Description-Layman": "...", "Artifacts affected": "...", "Category": "Design", "Priority": "Must have", "Owner": "...",
"Status": "Open", "Target": "..."}], "close": [{"ID": "T-094", "Closed on": "20-Nov-2026", "Notes": "..."}],
"change_log": [{...by header}], "rtm": [{...by header}], "glossary": [["K-xx", "Item in Addendum 10", "K-02 landing"]]}
Missing ID -> next free id; missing "Raised on" -> today. A TODO without "Source — what it means" or "Action Description-Layman"
is refused: every code is spelled out and every action has a plain-English line (agreed rule). Always back up first.
"""
import copy, datetime, json, re, sys
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

TODO = ['ID', 'Raised on', 'Source / item', 'Source — what it means', 'Item', 'Action needed', 'Action Description-Layman', 'Artifacts affected',
        'Category', 'Priority', 'Owner', 'Status', 'Target', 'Closed on', 'Notes']
CL = ['ID', 'Date', 'Raised by', 'Change', 'Decision / detail', 'Effort impact', 'Commercial impact', 'Schedule impact', 'IAs affected', 'Artifacts changed']
RTM = ['RTM ID', 'Requirement / screen', 'Type', 'Priority', 'Source section', 'Screen #', 'Source', 'Addendum item', 'IA module › submodule', 'Wireframe', 'HF ID', 'HF file', 'Planned sprint']
GLOSS = ['Code / prefix', 'Meaning', 'Example']
STATUS = '"Open,In progress,Done,Blocked,On hold"'; PRIO = '"Must have,Should have,Good to have"'
TEAL = PatternFill('solid', fgColor='00646B')


def header_row(ws, first=('ID', 'RTM ID', 'CL ID', 'Code / prefix')):
    for r in range(1, 10):
        if str(ws.cell(r, 1).value or '').strip() in first:
            return r
    raise SystemExit(f"sheet {ws.title}: no header row (first column 'ID') in rows 1-9")


def cols(ws):
    h = header_row(ws)
    return h, {str(c.value).strip(): c.column for c in ws[h] if c.value}


def last_row(ws, h):
    r = ws.max_row
    while r > h and all(c.value in (None, '') for c in ws[r]):
        r -= 1
    return r


def next_id(ws, prefix):
    h, c = cols(ws); col = c.get('ID') or c.get('RTM ID') or c.get('CL ID')
    n = [int(m.group(1)) for r in range(h + 1, ws.max_row + 1) for m in [re.match(prefix + r'-(\d+)$', str(ws.cell(r, col).value or ''))] if m]
    return f"{prefix}-{(max(n) if n else 0) + 1:03d}"


def append(ws, values):
    h, c = cols(ws); r = last_row(ws, h); n = r + 1
    unknown = [k for k in values if k not in c]
    if unknown: raise SystemExit(f"sheet {ws.title}: unknown column(s) {unknown}; columns are {list(c)}")
    for name, col in c.items():
        cell = ws.cell(n, col, values.get(name))
        if r > h: cell._style = copy.copy(ws.cell(r, col)._style)
        else: cell.alignment = Alignment(wrap_text=True, vertical='top')
    return n


def init(path):
    wb = openpyxl.Workbook(); rd = wb.active; rd.title = 'README'
    rd['A1'] = 'Project tracker — TODO, Glossary, RTM and Change log'; rd['A1'].font = Font(bold=True, size=14)
    for i, (k, v) in enumerate([('Purpose', 'Keeps every gap found during design connected: what must change (TODO), what the codes mean (Glossary), where each requirement lives (RTM) and what was decided (Change_Log).'),
                                ('Rule', 'Close a TODO only when every artifact in "Artifacts affected" is updated. Every TODO spells out its codes and has a plain-English line.'),
                                ('Written by', 'tracker.py (create-high-fidelity-mockups) - by column name, so columns may be reordered or added.')], start=3):
        rd.cell(i, 1, k).font = Font(bold=True); rd.cell(i, 2, v)
    rd.column_dimensions['A'].width = 16; rd.column_dimensions['B'].width = 120
    for name, hdr, widths in [('TODO', TODO, [8, 12, 18, 36, 30, 48, 48, 40, 14, 13, 20, 12, 18, 12, 32]), ('Glossary', GLOSS, [30, 80, 38]),
                              ('RTM', RTM, [14, 36, 14, 12, 16, 10, 18, 14, 24, 30, 10, 34, 12]), ('Change_Log', CL, [8, 12, 22, 40, 60, 22, 18, 18, 14, 40])]:
        ws = wb.create_sheet(name); ws['A1'] = name.replace('_', ' '); ws['A1'].font = Font(bold=True, size=13)
        ws['A2'] = {'TODO': 'Every row names the artifacts that must change. Close it only when all of them are updated.',
                    'Glossary': 'What the codes in this tracker mean.', 'RTM': 'Source -> IA -> wireframe -> high-fidelity screen.',
                    'Change_Log': 'Every decision with its impact.'}[name]
        for i, h in enumerate(hdr, 1):
            c = ws.cell(4, i, h); c.font = Font(bold=True, color='FFFFFF'); c.fill = TEAL; c.alignment = Alignment(wrap_text=True, vertical='center')
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = widths[i - 1]
        ws.freeze_panes = 'C5' if name == 'TODO' else 'A5'; ws.auto_filter.ref = f"A4:{openpyxl.utils.get_column_letter(len(hdr))}4"
        if name == 'TODO':
            for col, f in (('L', STATUS), ('J', PRIO)):
                dv = DataValidation(type='list', formula1=f, allow_blank=True); dv.add(f'{col}5:{col}1000'); ws.add_data_validation(dv)
    wb.save(path); print('created', path)


def add(path, upd):
    u = json.load(open(upd, encoding='utf-8')); wb = openpyxl.load_workbook(path)
    today = datetime.date.today().strftime('%d-%b-%Y'); done = []
    t = wb['TODO']
    for x in u.get('todo', []):
        for k in ('Source — what it means', 'Action Description-Layman', 'Item', 'Action needed'):
            if not str(x.get(k, '')).strip(): raise SystemExit(f"TODO {x.get('ID', '(new)')}: '{k}' is required")
        x.setdefault('ID', next_id(t, 'T')); x.setdefault('Raised on', today); x.setdefault('Status', 'Open')
        append(t, x); done.append(x['ID'])
    for x in u.get('close', []):
        h, c = cols(t)
        r = next((r for r in range(h + 1, t.max_row + 1) if t.cell(r, c['ID']).value == x['ID']), None)
        if not r: raise SystemExit(f"close: {x['ID']} not found")
        t.cell(r, c['Status'], x.get('Status', 'Done')); t.cell(r, c['Closed on'], x.get('Closed on', today))
        if x.get('Notes'): t.cell(r, c['Notes'], x['Notes'])
        done.append(x['ID'] + ' closed')
    if u.get('change_log'):
        ws = wb['Change_Log']
        for x in u['change_log']:
            k = 'CL ID' if 'CL ID' in cols(ws)[1] else 'ID'
            x.setdefault(k, next_id(ws, 'CL')); x.setdefault('Date', today); append(ws, x); done.append(x[k])
    for x in u.get('rtm', []):
        append(wb['RTM'], x); done.append(x.get('RTM ID', 'RTM row'))
    for g in u.get('glossary', []):
        ws = wb['Glossary']; h, c = cols(ws)
        if not any(ws.cell(r, 1).value == g[0] for r in range(h + 1, ws.max_row + 1)):
            append(ws, dict(zip(GLOSS, g))); done.append('glossary ' + g[0])
    h, c = cols(t)
    t.auto_filter.ref = f"A{h}:{openpyxl.utils.get_column_letter(max(c.values()))}{last_row(t, h)}"
    wb.save(path); print('updated', path, '-', ', '.join(done))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'init': init(a[1])
    elif a[0] == 'add': add(a[1], a[2])
    elif a[0] == 'next':
        wb = openpyxl.load_workbook(a[1]); print(next_id(wb['TODO'], 'T'), next_id(wb['Change_Log'], 'CL'))
    else: sys.exit(__doc__)
