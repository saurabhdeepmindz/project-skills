"""xlgrow.py - insert / delete rows and columns in an openpyxl workbook the way Excel does, and clone rows / columns.

openpyxl's own insert_rows / delete_rows move the cells but leave every formula, merged range, conditional format,
data validation, row height and defined name pointing at the old place. This module moves all of them:

    from xlgrow import Book
    bk = Book(wb)
    bk.insert_rows('02_Module_Inputs', at=12, n=3)        # rows 12.. move down by 3; ranges that span row 12 grow
    bk.delete_rows('05_Integration_Requirements', 7, 9)   # rows 7..9 removed; ranges shrink; lone refs become #REF!
    bk.clone_row('03_Phase1_Modulewise', src=10, dst=11, remap={('02_Module_Inputs', 11): 12, ...})
    bk.insert_cols('12_Timeline_Gantt', at=40, n=4); bk.clone_col('12_Timeline_Gantt', src=39, dst=40)

Rules (as Excel): a reference at or after the inserted position moves; a range that starts before it and ends at or
after it grows. On delete, a range keeps the rows that survive; a single reference to a deleted cell becomes #REF!.
Formulas are parsed with openpyxl's tokenizer, so text inside quotes is never touched.
Defined names (workbook and sheet scope) are rewritten too, so they can serve as anchors that follow the layout.
"""
import re, copy
from openpyxl.formula.tokenizer import Tokenizer
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter as CL, column_index_from_string as CI
from openpyxl.worksheet.cell_range import CellRange, MultiCellRange

_PART = re.compile(r"^(\$?)([A-Z]{1,3})?(\$?)(\d+)?$")


def _sheet_of(prefix, home):
    if not prefix: return home
    p = prefix[:-1]
    return p[1:-1].replace("''", "'") if p.startswith("'") else p


def _split(ref):
    """'Sheet'!$A$1:B2 -> (prefix incl. '!', [part1, part2])"""
    i = ref.rfind('!')
    pre, body = (ref[:i + 1], ref[i + 1:]) if i >= 0 else ('', ref)
    return pre, body.split(':')


def _parse(part):
    m = _PART.match(part)
    if not m or (m.group(2) is None and m.group(4) is None): return None
    return {'cabs': m.group(1), 'col': m.group(2), 'rabs': m.group(3), 'row': int(m.group(4)) if m.group(4) else None}


def _fmt(p):
    return f"{p['cabs'] if p['col'] else ''}{p['col'] or ''}{p['rabs'] if p['row'] is not None else ''}{'' if p['row'] is None else p['row']}"


def map_formula(f, home, fn):
    """Rewrite every cell / range reference of formula f (on sheet home). fn(sheet, axis_values) gets and returns
    a dict {'r1','r2','c1','c2'} (None for missing parts) or None for #REF!."""
    if not (isinstance(f, str) and f.startswith('=')): return f
    try: toks = Tokenizer(f).items
    except Exception: return f
    out, changed = [], False
    for t in toks:
        v = t.value
        if t.type == 'OPERAND' and t.subtype == 'RANGE':
            pre, parts = _split(v)
            ps = [_parse(p) for p in parts]
            if all(ps) and len(ps) in (1, 2):
                sh = _sheet_of(pre, home)
                a, b = ps[0], ps[-1]
                d = {'r1': a['row'], 'r2': b['row'], 'c1': CI(a['col']) if a['col'] else None, 'c2': CI(b['col']) if b['col'] else None}
                nd = fn(sh, dict(d))
                if nd is None:
                    v = '#REF!'; changed = True
                elif nd != d:
                    a2, b2 = dict(a), dict(b)
                    if a['row'] is not None: a2['row'] = nd['r1']
                    if b['row'] is not None: b2['row'] = nd['r2']
                    if a['col']: a2['col'] = CL(nd['c1'])
                    if b['col']: b2['col'] = CL(nd['c2'])
                    v = pre + (_fmt(a2) if len(ps) == 1 else _fmt(a2) + ':' + _fmt(b2)); changed = True
        out.append(v)
    return '=' + ''.join(out) if changed else f


def _shift_ins(lo, hi, at, n):
    """Insert n at position at: returns new (lo, hi)."""
    if lo is None: return lo, hi
    if lo >= at: return lo + n, hi + n
    if hi >= at: return lo, hi + n
    return lo, hi


def _shift_del(lo, hi, a, b):
    """Delete a..b: new (lo, hi) or None when nothing survives."""
    if lo is None: return lo, hi
    n = b - a + 1
    nlo = lo if lo < a else (a if lo <= b else lo - n)
    nhi = hi if hi < a else (a - 1 if hi <= b else hi - n)
    if nlo > nhi: return None
    return nlo, nhi


def ungroup_cols(ws):
    """Give every column of a grouped <col min..max> its own dimension, so widths can be set per column without
    overlapping <col> elements (which make Excel ask to repair the file)."""
    import copy as _c
    for key, d in list(ws.column_dimensions.items()):
        lo, hi = d.min or CI(key), d.max or CI(key)
        if hi > lo:
            for c in range(lo, hi + 1):
                nd = _c.copy(d); nd.index = CL(c); nd.min = nd.max = c
                ws.column_dimensions[CL(c)] = nd


class Book:
    def __init__(self, wb):
        self.wb = wb

    # ---------------------------------------------------------------- generic reference rewrite
    def _rewrite_all(self, fn):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and c.value.startswith('='):
                        c.value = map_formula(c.value, ws.title, fn)
            for dv in ws.data_validations.dataValidation:
                for k in ('formula1', 'formula2'):
                    v = getattr(dv, k)
                    if v and not v.startswith('"'): setattr(dv, k, map_formula('=' + v, ws.title, fn)[1:])
        for scope in [self.wb] + list(self.wb.worksheets):
            names = scope.defined_names
            for nm in list(names.keys()) if hasattr(names, 'keys') else []:
                dn = names[nm]
                home = scope.title if scope is not self.wb else None
                dn.attr_text = map_formula('=' + dn.attr_text, home or '', fn)[1:]

    # ---------------------------------------------------------------- per-sheet structures
    @staticmethod
    def _unmerge(ws):
        ms = [(rg.min_row, rg.max_row, rg.min_col, rg.max_col) for rg in ws.merged_cells.ranges]
        for t in ms: ws.unmerge_cells(start_row=t[0], end_row=t[1], start_column=t[2], end_column=t[3])
        return ms

    @staticmethod
    def _remerge(ws, ms, mover):
        for t in ms:
            n = mover(t)
            if n and not (n[0] == n[1] and n[2] == n[3]):
                ws.merge_cells(start_row=n[0], end_row=n[1], start_column=n[2], end_column=n[3])

    def _ranges_on(self, ws, mover):
        """Conditional formats and data validations. mover((min_row,max_row,min_col,max_col)) -> tuple or None."""
        # conditional formatting
        from openpyxl.formatting.formatting import ConditionalFormattingList
        old = ws.conditional_formatting; ws.conditional_formatting = ConditionalFormattingList()
        for cf in old:
            rs = []
            for rg in cf.sqref.ranges:
                t = mover((rg.min_row, rg.max_row, rg.min_col, rg.max_col))
                if t: rs.append(CellRange(min_row=t[0], max_row=t[1], min_col=t[2], max_col=t[3]).coord)
            if rs:
                for rule in cf.rules: ws.conditional_formatting.add(' '.join(rs), rule)
        for dv in ws.data_validations.dataValidation:
            rs = []
            for rg in dv.sqref.ranges:
                t = mover((rg.min_row, rg.max_row, rg.min_col, rg.max_col))
                if t: rs.append(CellRange(min_row=t[0], max_row=t[1], min_col=t[2], max_col=t[3]).coord)
            dv.sqref = MultiCellRange(' '.join(rs))

    # ---------------------------------------------------------------- rows
    def insert_rows(self, sheet, at, n):
        if n <= 0: return
        ws = self.wb[sheet]
        heights = {r: d.height for r, d in ws.row_dimensions.items() if d.height}
        ms = self._unmerge(ws)
        ws.insert_rows(at, n)
        for r in list(ws.row_dimensions.keys()):
            if r >= at: ws.row_dimensions[r].height = None
        for r, h in heights.items():
            ws.row_dimensions[r + n if r >= at else r].height = h

        def fn(sh, d):
            if sh != sheet or d['r1'] is None: return d
            d['r1'], d['r2'] = _shift_ins(d['r1'], d['r2'], at, n); return d
        self._rewrite_all(fn)
        mv = lambda t: (*_shift_ins(t[0], t[1], at, n), t[2], t[3])
        self._remerge(ws, ms, mv); self._ranges_on(ws, mv)

    def delete_rows(self, sheet, a, b):
        if b < a: return
        ws = self.wb[sheet]; n = b - a + 1
        heights = {r: d.height for r, d in ws.row_dimensions.items() if d.height}

        def fn(sh, d):
            if sh != sheet or d['r1'] is None: return d
            t = _shift_del(d['r1'], d['r2'], a, b)
            if t is None: return None
            d['r1'], d['r2'] = t; return d
        def mv(t):
            s = _shift_del(t[0], t[1], a, b)
            return (s[0], s[1], t[2], t[3]) if s else None
        ms = self._unmerge(ws)
        self._ranges_on(ws, mv)
        ws.delete_rows(a, n)
        self._remerge(ws, ms, mv)
        self._rewrite_all(fn)
        for r in list(ws.row_dimensions.keys()):
            if r >= a: ws.row_dimensions[r].height = None
        for r, h in heights.items():
            if a <= r <= b: continue
            ws.row_dimensions[r - n if r > b else r].height = h

    # ---------------------------------------------------------------- columns
    def insert_cols(self, sheet, at, n):
        if n <= 0: return
        ws = self.wb[sheet]
        ungroup_cols(ws)
        widths = {CI(k): d.width for k, d in ws.column_dimensions.items() if d.width}
        ms = self._unmerge(ws)
        ws.insert_cols(at, n)
        for c, w in widths.items():
            ws.column_dimensions[CL(c + n if c >= at else c)].width = w

        def fn(sh, d):
            if sh != sheet or d['c1'] is None: return d
            d['c1'], d['c2'] = _shift_ins(d['c1'], d['c2'], at, n); return d
        self._rewrite_all(fn)
        mv = lambda t: (t[0], t[1], *_shift_ins(t[2], t[3], at, n))
        self._remerge(ws, ms, mv); self._ranges_on(ws, mv)

    # ---------------------------------------------------------------- cloning
    def clone_row(self, sheet, src, dst, remap, ncols=None):
        """Copy row src to row dst (styles, values, height). In formulas, a reference to (sheet, row) listed in
        remap {(sheet, row): new_row} moves to new_row; other references stay as they are."""
        ws = self.wb[sheet]; ncols = ncols or ws.max_column

        def fn(sh, d):
            if d['r1'] is None: return d
            d['r1'] = remap.get((sh, d['r1']), d['r1']); d['r2'] = remap.get((sh, d['r2']), d['r2']); return d
        for c in range(1, ncols + 1):
            s, t = ws.cell(src, c), ws.cell(dst, c)
            if type(t).__name__ == 'MergedCell' or type(s).__name__ == 'MergedCell': continue
            if s.has_style: t._style = copy.copy(s._style)
            v = s.value
            t.value = map_formula(v, sheet, fn) if isinstance(v, str) and v.startswith('=') else v
        h = ws.row_dimensions[src].height
        if h: ws.row_dimensions[dst].height = h
        for rg in list(ws.merged_cells.ranges):              # merged cells inside the source row
            if rg.min_row == rg.max_row == src:
                ws.merge_cells(start_row=dst, end_row=dst, start_column=rg.min_col, end_column=rg.max_col)

    def clone_col(self, sheet, src, dst, rows=None):
        """Copy column src to column dst; relative references move with the column (Excel fill-right)."""
        ws = self.wb[sheet]
        for r in rows or range(1, ws.max_row + 1):
            s, t = ws.cell(r, src), ws.cell(r, dst)
            if type(t).__name__ == 'MergedCell' or type(s).__name__ == 'MergedCell': continue
            if s.has_style: t._style = copy.copy(s._style)
            v = s.value
            t.value = Translator(v, origin=s.coordinate).translate_formula(t.coordinate) if isinstance(v, str) and v.startswith('=') else v
        w = ws.column_dimensions[CL(src)].width
        if w: ws.column_dimensions[CL(dst)].width = w
