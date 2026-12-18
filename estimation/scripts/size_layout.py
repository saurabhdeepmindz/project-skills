"""size_layout.py - size the estimate workbook to the project: as many modules, platform services, endpoints, screens,
sprints, milestones, roles, tasks, DevOps rows, register rows and weeks as the project needs.

The template's row counts (7 business modules, 6 platform services, 6 endpoints, 43 screens, 8 sprints, 10 milestones,
12 roles, 32 weeks ...) are only an example. Each repeating part of the workbook is a GROUP of BLOCKS: one block per
sheet that shows the same list (e.g. the business modules appear in 02, 03, 03A, 03B, 03C, 10 and 13). Blocks are kept
in the workbook as defined names `blk.<group>.<n>` and fixed cells the scripts read as `anc.<name>` - so Excel (and this
module) move them when rows are added. Resizing a group adds or removes the same number of rows in every block, copies
the formulas of the neighbouring row with its references moved to the new row, and grows every total, range, merged
cell, conditional format and name that spans the block. Nothing is hard-coded to a count.

    python3 size_layout.py <in.xlsx> <out.xlsx> bus=10 plat=6 integ=8 screens=69 sprints=10 weeks=40 ...
    python3 size_layout.py <in.xlsx> --show            # print the groups and their current sizes

In code:  from size_layout import Layout;  L = Layout(wb);  L.resize('bus', 10);  L.rows('bus', '02_Module_Inputs')
Groups: see GROUPS below (and references/sheet-guide.md).
"""
import sys, re
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter as CL, column_index_from_string as CI
from xlgrow import Book

S02, S03, S03A, S03B, S03C, S04 = ('02_Module_Inputs', '03_Phase1_Modulewise', '03A_Req_Elaboration_Detail', '03B_Frontend_Detail',
                                   '03C_Backend_Detail', '04_Platform_Services')
S05, S06, S10, S11, S11A, S11B = ('05_Integration_Requirements', '06_DevOps_MLOps_LLMOps', '10_Executive_Summary', '11_Team_Plan',
                                  '11A_Roles_Responsibilities', '11B_Team_Rampup')
S12, S13, S14, S15 = '12_Timeline_Gantt', '13_Screen_List_Sprint_Map', '14_Sprint_Plan', '15_Milestones_Payment'
S16, S17, S18, S19 = '16_Assumptions_Register', '17_Customer_Queries', '18_Out_of_Scope', '19_Phase2_AI_Opportunities'

# group -> (description, [(sheet, first row, last row, last column letter)]) - the positions in template v2 (Deepmindz
# Estimation Toolkit). Template v3 carries them as defined names, so they follow any later change of the layout.
GROUPS = {
    'bus': ('Business modules', [(S02, 6, 12, 'M'), (S03, 5, 11, 'S'), (S03A, 7, 13, 'N'), (S03B, 7, 13, 'M'), (S03C, 7, 13, 'L'),
                                 (S10, 31, 37, 'F'), (S13, 53, 59, 'F')]),
    'plat': ('Platform services', [(S02, 14, 19, 'M'), (S04, 5, 10, 'S'), (S03A, 15, 20, 'N'), (S03B, 15, 20, 'M'), (S03C, 15, 20, 'L'),
                                   (S10, 38, 43, 'F'), (S13, 60, 65, 'F')]),
    'integ': ('External integration endpoints', [(S05, 5, 10, 'H')]),
    'devops': ('DevOps workstreams (Table 1; the last row is production cutover)', [(S06, 6, 13, 'I'), (S06, 34, 41, 'H')]),
    'grade': ('Grades of the team pyramid', [(S11, 6, 10, 'C'), (S10, 48, 52, 'D')]),
    'role': ('Team roles', [(S11, 24, 35, 'M'), (S11B, 7, 18, 'AB')]),
    'arch': ('Solution architect named activities', [(S11A, 21, 29, 'E')]),
    'qa': ('QA lead named activities', [(S11A, 36, 42, 'E')]),
    'sprint': ('Sprints with incremental UAT windows (rows of 12 and 14)', [(S12, 17, 28, 'AN'), (S14, 6, 17, 'I')]),
    'milestone': ('Payment milestones', [(S12, 36, 45, 'AN'), (S15, 5, 14, 'H'), (S10, 57, 66, 'I')]),
    'screens': ('Screens', [(S13, 5, 47, 'G')]),
    'assump': ('Assumptions register', [(S16, 5, 51, 'E')]),
    'queries': ('Customer queries', [(S17, 5, 10, 'L')]),
    'oos': ('Out of scope', [(S18, 5, 23, 'D')]),
    'ai': ('Phase 2 AI opportunities', [(S19, 5, 13, 'F')]),
}
COLGROUPS = {'week': ('Weeks of the Gantt (12)', [(S12, 'I', 'AN', 4, 50)])}       # sheet, first col, last col, first row, last row
# fixed cells the scripts read; they move with the layout
ANCHORS = {
    'screens_total': (S13, 'G49'), 'sprint_check': (S14, 'H18'), 'testplan_first': (S14, 'A20'),
    'pay_total': (S15, 'F15'), 'pay_status': (S15, 'G15'), 'pay_note': (S15, 'A17'), 'gantt_weeks': (S12, 'D47'),
    'cap_mm': (S11, 'B40'), 'plan_mm': (S11, 'B41'), 'cap_pct': (S11, 'B42'), 'team_note': (S11, 'A43'), 'avg_fte': (S11, 'F37'),
    'arch_total': (S11A, 'E30'), 'arch_chk': (S11A, 'D32'), 'arch_ok': (S11A, 'E32'),
    'qa_total': (S11A, 'E43'), 'qa_chk': (S11A, 'D45'), 'qa_ok': (S11A, 'E45'),
    'devops_total': (S06, 'G14'), 'integ_total': (S05, 'E11'), 'integ_section': (S05, 'A13'),
    'mod_total': (S02, 'D21'), 'secperf_first': (S06, 'A19'), 'seg1': (S11, 'A15'), 'holiday': (S11, 'A21'),
}


def _q(sheet):
    return "'" + sheet.replace("'", "''") + "'"


def _parse_ref(text):
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$", text)
    if not m: return None
    s = m.group(1).replace("''", "'")
    return s, m.group(2), int(m.group(3)), m.group(4) or m.group(2), int(m.group(5) or m.group(3))


class Layout:
    def __init__(self, wb):
        self.wb = wb; self.bk = Book(wb)
        if not any(n.startswith('blk.') for n in wb.defined_names.keys()): self.define()

    # ---------------------------------------------------------------- names
    def _set(self, name, sheet, c1, r1, c2=None, r2=None):
        ref = f'{_q(sheet)}!${c1}${r1}' + (f':${c2}${r2}' if c2 else '')
        if name in self.wb.defined_names: del self.wb.defined_names[name]
        self.wb.defined_names[name] = DefinedName(name, attr_text=ref)

    def define(self):
        """Write the block and anchor names of template v2 (run once on a template without names)."""
        for g, (_, blocks) in GROUPS.items():
            for i, (sh, f, l, lc) in enumerate(blocks, 1): self._set(f'blk.{g}.{i}', sh, 'A', f, lc, l)
        for g, (_, blocks) in COLGROUPS.items():
            for i, (sh, c1, c2, r1, r2) in enumerate(blocks, 1): self._set(f'col.{g}.{i}', sh, c1, r1, c2, r2)
        for a, (sh, cell) in ANCHORS.items():
            m = re.match(r'([A-Z]+)(\d+)', cell); self._set(f'anc.{a}', sh, m.group(1), int(m.group(2)))

    def blocks(self, g):
        out, i = [], 1
        while f'blk.{g}.{i}' in self.wb.defined_names:
            s, c1, r1, c2, r2 = _parse_ref(self.wb.defined_names[f'blk.{g}.{i}'].attr_text)
            out.append((s, r1, r2)); i += 1
        if not out: raise KeyError(f'no block names for group {g}')
        return out

    def rows(self, g, sheet=None, i=None):
        """range of rows of the group's block on a sheet (first block of that sheet, or block number i)."""
        bl = self.blocks(g)
        if i: s, f, l = bl[i - 1]
        else: s, f, l = next(b for b in bl if b[0] == sheet) if sheet else bl[0]
        return range(f, l + 1)

    def size(self, g):
        s, f, l = self.blocks(g)[0]; return l - f + 1

    def anchor(self, a):
        """(sheet, row, column) of a fixed cell."""
        s, c1, r1, _, _ = _parse_ref(self.wb.defined_names[f'anc.{a}'].attr_text)
        return s, r1, CI(c1)

    def cell(self, a):
        s, r, c = self.anchor(a); return self.wb[s].cell(r, c)

    def cols(self, g):
        s, c1, r1, c2, r2 = _parse_ref(self.wb.defined_names[f'col.{g}.1'].attr_text)
        return s, CI(c1), CI(c2), r1, r2

    def show(self):
        for g, (d, _) in GROUPS.items():
            bl = self.blocks(g); print(f'{g:<10} {self.size(g):>4}  {d}  ' + '; '.join(f'{s} {f}-{l}' for s, f, l in bl))
        for g, (d, _) in COLGROUPS.items():
            s, c1, c2, r1, r2 = self.cols(g); print(f'{g:<10} {c2 - c1 + 1:>4}  {d}  {s} {CL(c1)}-{CL(c2)}')

    # ---------------------------------------------------------------- resizing
    def resize(self, g, n):
        """Make every block of group g n rows long (n >= 1). Rows are added before the last row of each block (so
        totals and ranges grow) as copies of the row above with their references moved; rows are removed from the
        middle (n >= 2) or the end (n = 1)."""
        if g == 'sprint': raise ValueError('use resize_sprints() for sprints')
        n = max(1, int(n)); cur = self.size(g)
        if n > cur:
            add = n - cur
            if cur < 2: raise ValueError(f'group {g} has {cur} row - build again from the template to grow it')
            for i in range(len(self.blocks(g))):         # re-read: a block lower on the same sheet has moved
                s, f, l = self.blocks(g)[i]; self.bk.insert_rows(s, l, add)
            bl = self.blocks(g)                          # each block now ends add rows lower; new rows are l-add .. l-1
            models = [(s, l - add - 1) for s, f, l in bl]
            for k in range(1, add + 1):
                remap = {(s, r): r + k for s, r in models}
                for (s, f, l), (_, mr) in zip(bl, models):
                    self.bk.clone_row(s, mr, mr + k, remap)
        elif n < cur:
            drop = cur - n
            for i in range(len(self.blocks(g))):
                s, f, l = self.blocks(g)[i]
                if n >= 2: self.bk.delete_rows(s, f + 1, f + drop)
                else: self.bk.delete_rows(s, f + 1, l)
        return self.size(g)

    def resize_sprints(self, nsprints, uat_every=2):
        """Rows of 12_Timeline_Gantt (sprints + incremental UAT windows) and 14_Sprint_Plan for nsprints sprints, a
        client UAT window after every uat_every sprints (and after the last one). The formulas of each row are
        written for its sprint number, as in the template. 00_Assumptions B138 (sprints used) stays the input."""
        plan = []
        for k in range(1, nsprints + 1):
            plan.append(('S', k))
            if k % uat_every == 0 or k == nsprints: plan.append(('U', k))
        nrows = len(plan); cur = self.size('sprint')
        bl0 = self.blocks('sprint')
        if nrows > cur:
            add = nrows - cur
            for i in range(len(bl0)):
                s, f, l = self.blocks('sprint')[i]; self.bk.insert_rows(s, l, add)
            bl = self.blocks('sprint'); models = [(s, l - add - 1) for s, f, l in bl]
            for k in range(1, add + 1):
                remap = {(s, r): r + k for s, r in models}
                for (s, f, l), (_, mr) in zip(bl, models): self.bk.clone_row(s, mr, mr + k, remap)
        elif nrows < cur:
            for i in range(len(bl0)):
                s, f, l = self.blocks('sprint')[i]; self.bk.delete_rows(s, f + 1, f + (cur - nrows))
        (s12, f12, l12), (s14, f14, l14) = self.blocks('sprint')
        G, P = self.wb[s12], self.wb[s14]
        A = '00_Assumptions!$B$'
        scr = self.blocks('screens')[0]; srng = f'{S13}!$G${scr[1]}:$G${scr[2]}'
        last_s = None; prev_u = 0
        for i, (kind, k) in enumerate(plan):
            r, p = f12 + i, f14 + i
            if kind == 'S':
                G.cell(r, 1).value = f'S{k}'; G.cell(r, 2).value = f'Sprint {k}'; G.cell(r, 8).value = 'Sprint'
                G.cell(r, 3).value = f'=IF({k}>{A}138,"",{A}136+1+({k}-1)*{A}137+IF({k}>{A}148,{A}147,0))'
                G.cell(r, 4).value = f'=IF({k}>{A}138,"",{A}136+{k}*{A}137+IF({k}>{A}148,{A}147,0))'
                P.cell(p, 1).value = f'Sprint {k}'; P.cell(p, 7).value = f'=COUNTIF({srng},{k})'
                last_s = r
            else:
                j = sum(1 for x in plan[:i + 1] if x[0] == 'U'); a = prev_u + 1; prev_u = k
                G.cell(r, 1).value = f'U{j}'
                G.cell(r, 2).value = f'Client incremental UAT {j} (Sprints {a}–{k})' if a != k else f'Client incremental UAT {j} (Sprint {k})'
                G.cell(r, 8).value = 'UAT'
                G.cell(r, 3).value = f'=IF({k}>{A}138,"",D{last_s}+1)'
                G.cell(r, 4).value = f'=IF({k}>{A}138,"",D{last_s}+{A}139)'
                P.cell(p, 1).value = f'UAT {j}'; P.cell(p, 2).value = 'Client incremental UAT'; P.cell(p, 7).value = None
            for c in (3, 4, 5, 6):                         # 14 dates link to the 12 row of the same position
                P.cell(p, c).value = f'={S12}!{"CDFG"[c - 3]}{r}'
        return plan

    def resize_weeks(self, nweeks):
        """Columns of the 12_Timeline_Gantt week grid (W1..Wn). Only grows (extra weeks stay empty)."""
        s, c1, c2, r1, r2 = self.cols('week'); cur = c2 - c1 + 1
        if nweeks <= cur: return cur
        add = nweeks - cur
        self.bk.insert_cols(s, c2, add)                    # before the last week column: ranges and formats grow
        ws = self.wb[s]
        s, c1, c2, r1, r2 = self.cols('week')
        model = c2 - add - 1
        for k in range(1, add + 1): self.bk.clone_col(s, model, model + k, rows=range(1, ws.max_row + 1))
        w = ws.column_dimensions[CL(c1)].width or 4.5
        for k, c in enumerate(range(c1, c2 + 1), 1):
            ws.cell(r1, c).value = k
            lab = ws.cell(r1 + 1, c)
            if isinstance(lab.value, str) and lab.value.startswith('W'): lab.value = f'W{k}'
            ws.column_dimensions[CL(c)].width = w
        return nweeks


def main(a):
    import openpyxl
    wb = openpyxl.load_workbook(a[0]); L = Layout(wb)
    if '--show' in a: L.show(); return
    out = a[1]
    for kv in a[2:]:
        g, v = kv.split('=')
        if g == 'sprints': L.resize_sprints(int(v))
        elif g == 'weeks': L.resize_weeks(int(v))
        else: L.resize(g, int(v))
    wb.save(out); L.show(); print('saved', out)


if __name__ == '__main__':
    main(sys.argv[1:])
