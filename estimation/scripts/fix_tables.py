import openpyxl, sys
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import range_boundaries, get_column_letter
def check(path, fix_out=None):
    wb = openpyxl.load_workbook(path); bad = []
    for ws in wb:
        for name in list(ws.tables.keys()):
            t = ws.tables[name]
            c1, r1, c2, r2 = range_boundaries(t.ref)
            heads = [ws.cell(r1, c).value for c in range(c1, c2 + 1)]
            names = [tc.name for tc in t.tableColumns]
            af = t.autoFilter.ref if t.autoFilter else None
            ok = (names == [str(h) for h in heads]) and (af in (None, t.ref)) and len(set(names)) == len(names) and all(h not in (None, '') for h in heads)
            if not ok:
                bad.append((ws.title, name, t.ref, af, len(names), len(heads)))
                if fix_out:
                    style = t.tableStyleInfo
                    del ws.tables[name]
                    nt = Table(displayName=name, ref=t.ref)
                    nt.tableStyleInfo = style or TableStyleInfo(name='TableStyleLight1', showRowStripes=False)
                    ws.add_table(nt)
    if fix_out: wb.save(fix_out)
    return bad
if __name__ == '__main__':
    for p in sys.argv[1:]: print(p.split('/')[-1], check(p))
