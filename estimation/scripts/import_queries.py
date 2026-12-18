"""Copies customer queries from the project's queries document into 17_Customer_Queries of an estimate workbook.

Usage:
  python3 import_queries.py <estimate.xlsx> <out.xlsx> <queries.xlsx> [--sheet "Open questions"] [--status open|all]
                            [--customer "Customer name"] [--source-label "file · sheet"]
                            [--format default|source] [--map columns.json] [--header-row N] [--status-col "Status"]
The queries document has the format the project chose. Three ways to bring it in:
  --format default  (default) map the source columns onto the 13 standard columns below (by name / alias, or --map)
  --format source   keep the project's own columns exactly as they are in the source (header and order)
  --map file.json   {"Question": "Query text", "Status": "State", ...} - standard column -> source column header
Standard 13 columns (references/queries-format.md; an example, not a rule):
  # | Module | Question | Priority | Why it matters | Affects (data sets) | Related RTM rows | Related workflows / features |
  Raised in | Prototype evidence | Status | To be answered by | Assumed until answered · needed by
The header row is found automatically (first row with "#" and a column containing "question").
Columns are matched by name; source columns that do not match a default column are kept at the right (as written)
and listed on screen so they can be confirmed with the user. Text is copied exactly as written — never reworded.
--status open (default) keeps rows whose Status starts with "Open" (or is empty); --status all keeps every row.
"""
import sys, argparse, copy, re, json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL

DEFAULT_COLS = ['#', 'Module', 'Question', 'Priority', 'Why it matters', 'Affects (data sets)', 'Related RTM rows', 'Related workflows / features',
                'Raised in', 'Prototype evidence', 'Status', 'To be answered by', 'Assumed until answered · needed by']
WIDTHS = [8, 16, 70, 24, 34, 16, 14, 18, 22, 22, 22, 18, 30]
ALIASES = {'#': ['#', 'id', 'q#', 'query id', 'no', 'sr'], 'Module': ['module', 'section', 'area', 'component'], 'Question': ['question', 'query'], 'Priority': ['priority', 'impact level'],
           'Why it matters': ['why', 'impact', 'reason'], 'Affects (data sets)': ['affects', 'data set'], 'Related RTM rows': ['rtm', 'requirement'],
           'Related workflows / features': ['workflow', 'feature'], 'Raised in': ['raised', 'source'], 'Prototype evidence': ['prototype', 'evidence'],
           'Status': ['status'], 'To be answered by': ['answered by', 'owner', 'to be answered'], 'Assumed until answered · needed by': ['assum', 'needed by']}

# Priority scale — the label says what the answer can change, so customer and team see at once why a query matters.
# (references/queries-format.md "Priority"; the words may be adapted per project, the three levels and their order stay)
PRIORITY_SCALE = [('High – Impacts estimate', 'The answer can change scope, effort, cost or timeline noticeably (new or dropped '
                   'features / screens / integrations, hosting, volumes, performance, rule engines)'),
                  ('Medium – Behaviour change', 'The answer changes how a feature works (a rule, a flow, who may do what) '
                   'but not the size of the work'),
                  ('Low – Label change', 'The answer changes only a label, wording, layout or default value')]
PRIORITIES = [p for p, _ in PRIORITY_SCALE]
PRIO_FILL = ['FFFDE2E1', 'FFFEF3C7', 'FFDCFCE7']   # light red / amber / green for High / Medium / Low

def norm_priority(v):
    """Maps High / Medium / Low (any case, with or without the description) onto the PRIORITY_SCALE label."""
    t = str(v or '').strip().lower()
    for p in PRIORITIES:
        if t and (t == p.lower() or t.split()[0].strip('–-:') == p.split()[0].lower()): return p
    return v

thin = Side(style='thin', color='FFCBD5E1'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = PatternFill('solid', fgColor='FF1E3A5F')

def find_header(ws, row=None):
    if row: return row, [ws.cell(row, c).value for c in range(1, ws.max_column + 1)]
    for r in range(1, min(ws.max_row, 30) + 1):
        vals = [str(ws.cell(r, c).value or '').strip().lower() for c in range(1, ws.max_column + 1)]
        if any(v in ('#', 'id', 'q#') for v in vals) and any('question' in v or 'query' in v for v in vals):
            return r, [ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
    raise SystemExit('No header row with "#" and "Question" found — tell the user and ask which row / columns to use.')

def map_columns(src_hdr, explicit=None):
    mapping, used = {}, set()
    for d, h in (explicit or {}).items():
        idx = [i for i, x in enumerate(src_hdr) if str(x or '').strip().lower() == str(h).strip().lower()]
        if not idx: raise SystemExit(f'--map: column {h!r} not found in the source header {src_hdr}')
        mapping[d] = idx[0]; used.add(idx[0])
    for d in DEFAULT_COLS:
        for i, h in enumerate(src_hdr):
            hl = str(h or '').strip().lower()
            if i in used or not hl: continue
            if hl == d.lower() or any(a == hl or (len(a) > 2 and a in hl) for a in ALIASES[d]):
                mapping[d] = i; used.add(i); break
    extra = [i for i, h in enumerate(src_hdr) if h and i not in used]
    return mapping, extra

def write_queries(ws, header, rows, title=None, sub=None):
    """Clears rows 4+ of the sheet and writes the header in row 4 and the rows from row 5."""
    for rg in list(ws.merged_cells.ranges):
        if rg.min_row >= 4: ws.unmerge_cells(str(rg))
    for r in range(4, max(ws.max_row, 60) + 1):
        for c in range(1, max(ws.max_column, len(header)) + 1):
            cell = ws.cell(r, c); cell.value = None; cell._style = copy.copy(ws['ZZ200']._style)
    if title: ws['A1'] = title
    if sub: ws['A2'] = sub
    for k, h in enumerate(header, 1):
        c = ws.cell(4, k, h); c.font = Font(name='Arial', size=9, bold=True, color='FFFFFFFF'); c.fill = HEAD; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.column_dimensions[CL(k)].width = (WIDTHS[k - 1] if k <= len(WIDTHS) else 22) if header[:len(DEFAULT_COLS)] == DEFAULT_COLS else max(10, min(60, len(str(h)) + 6 if k != 3 else 60))
    for i, row in enumerate(rows):
        r = 5 + i
        for k, v in enumerate(row, 1):
            c = ws.cell(r, k, v); c.font = Font(name='Arial', size=9, bold=(k == 1)); c.border = BOX
            c.alignment = Alignment(wrap_text=True, vertical='top')
            if str(header[k - 1] or '').strip().lower() == 'priority' and v in PRIORITIES:
                c.fill = PatternFill('solid', fgColor=PRIO_FILL[PRIORITIES.index(v)])
        q = str(row[2] if len(row) > 2 else '')
        ws.row_dimensions[r].height = min(300, 13 * (len(q) // 80 + 2 + q.count('\n')))
    ws.auto_filter.ref = f'A4:{CL(len(header))}{4 + max(1, len(rows))}'
    ws.freeze_panes = 'D5'

def _set_block(wb, last, ncols):
    """Keep the block name of the queries register (size_layout.py) on the rows just written."""
    from openpyxl.workbook.defined_name import DefinedName
    if 'blk.queries.1' in wb.defined_names: del wb.defined_names['blk.queries.1']
    wb.defined_names['blk.queries.1'] = DefinedName('blk.queries.1', attr_text=f"'17_Customer_Queries'!$A$5:${CL(max(ncols, 1))}${last}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('estimate'); ap.add_argument('out'); ap.add_argument('queries')
    ap.add_argument('--sheet', default=None); ap.add_argument('--status', default='open'); ap.add_argument('--customer', default='<Customer>')
    ap.add_argument('--source-label', default=None); ap.add_argument('--format', default='default', choices=['default', 'source'])
    ap.add_argument('--map', default=None); ap.add_argument('--header-row', type=int, default=None); ap.add_argument('--status-col', default=None)
    a = ap.parse_args()
    qwb = openpyxl.load_workbook(a.queries, data_only=True)
    qs = qwb[a.sheet] if a.sheet else next((w for w in qwb if 'question' in w.title.lower() or 'quer' in w.title.lower()), qwb.active)
    hr, src_hdr = find_header(qs, a.header_row)
    while src_hdr and src_hdr[-1] in (None, ''): src_hdr.pop()
    explicit = json.load(open(a.map, encoding='utf-8')) if a.map else None
    if a.format == 'source':
        mapping, extra = {}, []
        header = [h for h in src_hdr]
        st_i = next((i for i, h in enumerate(src_hdr) if str(h or '').strip().lower() == (a.status_col or 'status').lower()), None)
    else:
        mapping, extra = map_columns(src_hdr, explicit)
        header = DEFAULT_COLS + [src_hdr[i] for i in extra]
        st_i = mapping.get('Status')
    rows, total = [], 0
    for r in range(hr + 1, qs.max_row + 1):
        vals = [qs.cell(r, c + 1).value for c in range(len(src_hdr))]
        if not any(v not in (None, '') for v in vals): continue
        total += 1
        st = str((vals[st_i] if st_i is not None else '') or '')
        if a.status == 'open' and st and not st.strip().lower().startswith('open'): continue
        rows.append(vals if a.format == 'source' else [vals[mapping[d]] if d in mapping else None for d in DEFAULT_COLS] + [vals[i] for i in extra])
    pi = next((i for i, h in enumerate(header) if str(h or '').strip().lower() == 'priority'), None)
    if pi is not None:
        for row in rows: row[pi] = norm_priority(row[pi])
    wb = openpyxl.load_workbook(a.estimate)
    from sheet_guides import strip_guides as _sg0; _sg0(wb)
    label = a.source_label or f'{a.queries.split("/")[-1]} · sheet {qs.title}'
    write_queries(wb['17_Customer_Queries'], header, rows,
                  title=f'17 — CUSTOMER QUERIES · to be answered by {a.customer}',
                  sub=f'Copied as written from {label} — {len(rows)} of {total} questions ({"open only" if a.status == "open" else "all"}). Until a question is answered, the assumption shown against it applies.')
    _set_block(wb, 4 + max(1, len(rows)), len(header))
    from sheet_guides import strip_guides as _sg, apply_guides as _ag; _ag(wb)
    wb.save(a.out)
    print(f'saved {a.out}: {len(rows)} of {total} questions' + (' (source columns kept)' if a.format == 'source' else ''))
    if a.format == 'source': return
    missing = [d for d in DEFAULT_COLS if d not in mapping]
    if missing: print('Default columns not found in the source (left blank):', missing)
    if extra: print('Source columns kept at the right (confirm with the user):', [src_hdr[i] for i in extra])

if __name__ == '__main__':
    main()
