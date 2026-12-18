"""Self-test of the sizing: grows and shrinks every group of the template, recalculates, and checks that no formula
breaks and that the totals still tie (07 = 08, 13 screens = 02 screens, every sprint / milestone row in place).

Usage: python3 selftest_sizes.py <template.xlsx> [work_dir]        (needs LibreOffice for the recalculation)
Run it after any change to the template or to xlgrow.py / size_layout.py.
"""
import sys, os, subprocess, shutil, tempfile
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size_layout import Layout, GROUPS

CASES = {
    'grow': dict(bus=12, plat=9, integ=10, devops=11, grade=6, role=16, arch=12, qa=9, milestone=13, screens=90,
                 assump=60, queries=25, oos=25, ai=12, sprints=14, weeks=48),
    'shrink': dict(bus=2, plat=1, integ=1, devops=2, grade=3, role=3, arch=2, qa=1, milestone=2, screens=5,
                   assump=2, queries=1, oos=1, ai=1, sprints=2, weeks=20),
}


def recalc(path, work):
    r = '/mnt/skills/public/xlsx/scripts/recalc.py'
    if os.path.exists(r):
        subprocess.run([sys.executable, r, path, '200'], check=True, capture_output=True); return
    subprocess.run(['soffice', '--headless', '--convert-to', 'xlsx', '--outdir', work, path], check=True, capture_output=True)


def run(tpl, work):
    ok_all = True
    for name, sz in CASES.items():
        wb = openpyxl.load_workbook(tpl); L = Layout(wb)
        for g, n in sz.items():
            if g == 'sprints': L.resize_sprints(n)
            elif g == 'weeks': L.resize_weeks(n)
            else: L.resize(g, n)
        wb['00_Assumptions']['B138'] = sz['sprints']
        M = wb['02_Module_Inputs']
        for g in ('bus', 'plat'):
            for k, r in enumerate(L.rows(g, '02_Module_Inputs'), 1): M.cell(r, 1).value = f"{'B' if g == 'bus' else 'P'}{k} test"
        out = os.path.join(work, f'selftest_{name}.xlsx'); wb.save(out)
        recalc(out, work)
        v = openpyxl.load_workbook(out, data_only=True); Lv = Layout(v)
        errs = [(ws.title, c.coordinate, c.value) for ws in v for row in ws.iter_rows() for c in row
                if isinstance(c.value, str) and c.value.startswith('#') and c.value[:4] in ('#REF', '#VAL', '#DIV', '#NAM', '#N/A', '#NUM', '#NUL')]
        W7 = v['07_Line_Item_Estimate']; gt = next(r for r in range(4, W7.max_row + 1) if str(W7.cell(r, 2).value or '').strip() == 'GRAND TOTAL')
        g07, g08 = W7.cell(gt, 3).value, v['08_Consolidated_Dashboard']['C23'].value
        sizes = {g: Lv.size(g) for g in GROUPS}
        want = {g: n for g, n in sz.items() if g in GROUPS}
        sp = [str(v['12_Timeline_Gantt'].cell(r, 1).value) for r in Lv.rows('sprint', '12_Timeline_Gantt')]
        ok = not errs and g07 == g08 and all(sizes[g] == n for g, n in want.items()) and sum(1 for x in sp if x.startswith('S')) == sz['sprints']
        ok_all &= ok
        print(f"{'PASS' if ok else 'FAIL'} {name}: formula errors {len(errs)} {errs[:3]} · 07 {g07} = 08 {g08} · sizes "
              f"{ {g: sizes[g] for g in want if sizes[g] != want[g]} or 'as asked'} · sprint rows {sp}")
    return ok_all


if __name__ == '__main__':
    tpl = sys.argv[1]; work = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp()
    os.makedirs(work, exist_ok=True)
    sys.exit(0 if run(tpl, work) else 1)
