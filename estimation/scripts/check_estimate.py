"""Reports the standard checks of a Deepmindz estimate workbook (run AFTER recalculation, on the recalculated file).

Usage: python3 check_estimate.py <estimate.xlsx> [--json]
Recalculate first, e.g.  python3 /mnt/skills/public/xlsx/scripts/recalc.py <file> 150   (or LibreOffice headless).
Checks (references/checks.md): formula errors · 07 = 08 · 13 screens = 02 screens and per-module OK · 14 all screens scheduled ·
15 payments = 100 % · 11 capacity within ±15 % · 11A Architect / QA Lead within ±10 % · DevOps 2–5 % · 09 methods within ±15 % ·
11B summary (planned + buffer = grand total, capacity check, plan shares 100 %) · 01A status, basis and evidence (template v4).
Exit code 1 if any hard check fails.
"""
import sys, os, json
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size_layout import Layout

def run(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    L = Layout(wb)                                   # block and anchor names: positions follow the project's sizes
    g = lambda s, c: wb[s][c].value
    a = lambda n: L.cell(n).value
    out, hard = [], True
    def chk(name, ok, detail, is_hard=True):
        nonlocal hard
        out.append({'check': name, 'ok': bool(ok), 'detail': detail, 'hard': is_hard})
        if is_hard and not ok: hard = False
    errs = [(ws.title, c.coordinate, c.value) for ws in wb for row in ws.iter_rows() for c in row
            if isinstance(c.value, str) and c.value.startswith('#') and c.value.rstrip('!?0/').upper() in ('#REF', '#VALUE', '#DIV', '#NAME', '#N/A', '#NUM', '#NULL') or (isinstance(c.value, str) and c.value in ('#REF!', '#VALUE!', '#DIV/0!', '#NAME?', '#N/A', '#NUM!', '#NULL!'))]
    chk('Formula errors = 0', not errs, f'{len(errs)} errors' + (f' e.g. {errs[:5]}' if errs else ''))
    if g('08_Consolidated_Dashboard', 'C23') is None:
        chk('Workbook recalculated', False, 'No cached values — recalculate the file first (LibreOffice / recalc.py)'); return out, False
    W7 = wb['07_Line_Item_Estimate']
    gt = next((r for r in range(4, W7.max_row + 1) if str(W7.cell(r, 2).value or '').strip() == 'GRAND TOTAL'), 45)
    c07, c08 = W7.cell(gt, 3).value, g('08_Consolidated_Dashboard', 'C23')
    chk('07 grand total = 08 grand total', c07 == c08, f'07 {c07} h · 08 {c08} h · {g("08_Consolidated_Dashboard", "E23")} PM')
    s13, s02 = a('screens_total'), a('mod_total')
    mods = [g('13_Screen_List_Sprint_Map', f'F{r}') for gr in ('bus', 'plat') for r in L.rows(gr, '13_Screen_List_Sprint_Map')]
    chk('13 screens = 02 screens, every module OK', s13 == s02 and all(m == 'OK' for m in mods if m), f'13: {s13} · 02: {s02} · module checks {mods}')
    sc = a('sprint_check')
    chk('14 all screens scheduled', str(sc or '').startswith('All') or 'OK' in str(sc), str(sc))
    chk('15 payments = 100 %', 'OK' in str(a('pay_status')), f"{a('pay_total')} · {a('pay_status')}")
    cap = a('cap_pct')
    chk('11 capacity within ±15 %', cap is not None and abs(cap) <= 0.15, f'capacity {a("cap_mm")} MM vs planned {a("plan_mm")} MM ({cap:+.1%})' if cap is not None else 'n/a')
    for lab, x, y in (('11A Architect named tasks within ±10 %', 'arch_chk', 'arch_ok'), ('11A QA Lead named tasks within ±10 %', 'qa_chk', 'qa_ok')):
        v = a(x)
        chk(lab, str(a(y)) == 'OK', f'{v:+.1%}' if isinstance(v, (int, float)) else str(v))
    dv = g('08_Consolidated_Dashboard', 'C24')
    chk('DevOps 2–5 % of grand total', isinstance(dv, (int, float)) and 0.02 <= dv <= 0.05, f'{dv:.1%}' if isinstance(dv, (int, float)) else str(dv))
    R = wb['09_Reconciliation']
    for r in (29, 30, 31):
        lab, v, st = R.cell(r, 2).value, R.cell(r, 6).value, R.cell(r, 7).value
        if lab and st and st != 'baseline': chk(f'09 {lab}', 'Within' in str(st), f'{v:+.1%} {st}' if isinstance(v, (int, float)) else str(st))
    bands = [(R.cell(r, 2).value, R.cell(r, 7).value) for r in range(10, 19) if R.cell(r, 7).value and 'Outside' in str(R.cell(r, 7).value)]
    chk('09 layer-share bands (advisory)', not bands, f'outside band: {[b[0] for b in bands]}' if bands else 'all in band', is_hard=False)
    if '01A_Requirements_Baseline' in wb.sheetnames:          # template v4: requirements baseline
        RBs = wb['01A_Requirements_Baseline']
        rows = [[RBs.cell(r, c).value for c in range(1, 13)] for r in range(1, RBs.max_row + 1) if str(RBs.cell(r, 1).value or '').startswith('RB-')]
        STAT = {str(RBs.cell(r, 1).value) for r in range(6, 11)}; BAS = {str(RBs.cell(r, 1).value) for r in range(14, 17)}
        bad = [x[0] for x in rows if x[5] not in STAT or x[6] not in BAS]
        chk('01A every deliverable has a status and a commercial basis', not bad, f'check {bad}' if bad else f'{len(rows)} deliverables')
        noev = [x[0] for x in rows if (x[5] == 'Signed off' or x[6] == 'Separate agreement') and (x[4] or 0) >= 0 and not x[10]]
        chk('01A zero-hour deliverables (signed off / separate agreement) have evidence', not noev, f'no evidence: {noev}' if noev else 'all have evidence')
        aw = RBs['B7'].value
        chk('01A effort % for "Done, awaiting sign-off" between 0 and 100 %', isinstance(aw, (int, float)) and 0 <= aw <= 1, f'{aw}')
    # sheet views: a selection for a pane that does not exist, or a pane listed twice, makes Excel "repair" the file
    import zipfile, re as _re
    badv = []
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if not _re.match(r'xl/worksheets/sheet\d+\.xml$', n): continue
            sv = _re.search(r'<sheetView[ >].*?</sheetView>|<sheetView [^>]*/>', z.read(n).decode('utf-8', 'ignore'), _re.S)
            if not sv: continue
            sv = sv.group(0); panes = _re.findall(r'<pane [^>]*>', sv)
            sp = [(_re.search(r'pane="(\w+)"', x).group(1) if 'pane=' in x else 'topLeft') for x in _re.findall(r'<selection[ /][^>]*>', sv)]
            if len(sp) != len(set(sp)) or (not panes and any(p != 'topLeft' for p in sp)): badv.append(n.split('/')[-1])
    chk('Sheet views clean (Excel opens without a repair prompt)', not badv, f'fix with sheet_guides.apply_guides(): {badv}' if badv else 'all clean')
    if 'anc.tr_title' in wb.defined_names and 'SUMMARY' in str(a('tr_title')):
        chk('11B planned + buffer = grand total', str(a('tr_sum_chk')).startswith('OK'), str(a('tr_sum_chk')))
        chk('11B capacity within ±15 %', str(a('tr_cap_st')).startswith('Within'), f"{a('tr_cap'):+.1%} {a('tr_cap_st')}" if isinstance(a('tr_cap'), (int, float)) else str(a('tr_cap_st')))
        chk('11B plan shares = 100 %', str(a('tr_plan_chk')).startswith('OK'), str(a('tr_plan_chk')))
    else:
        chk('11B rebuilt (make_team.py)', False, 'run scripts/make_team.py to add the summary, plan line and charts', is_hard=False)
    return out, hard

if __name__ == '__main__':
    res, ok = run(sys.argv[1])
    if '--json' in sys.argv: print(json.dumps(res, indent=1, default=str))
    else:
        for x in res: print(('OK   ' if x['ok'] else ('FAIL ' if x['hard'] else 'NOTE ')) + x['check'] + ' — ' + str(x['detail']))
        print('ALL HARD CHECKS PASS' if ok else 'SOME CHECKS FAIL')
    sys.exit(0 if ok else 1)
