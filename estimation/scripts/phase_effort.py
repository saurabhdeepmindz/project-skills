# Phase effort (hours) per component from an estimate workbook (values after recalc).
# Phases: RD = requirements & design, DEV, TEST, UAT, GL = go-live & hypercare.
# Management add-ons (PM, QA lead, architecture) and the fixed-bid buffer are spread pro rata over the phases.
# Optional split (e.g. a mandatory platform / foundation component carried inside the first module's estimate):
#   phases(path, fdsl_rows={'P1','P2'}, fdsl_integ=lambda tag, name: 'SMS' in name, default='M1') -> {'FDSL': {...}, 'M1': {...}}
#   the split part also takes DevOps (06 Table 1) and security / performance engineering (06 Table 2).
import re
import openpyxl

PH = ['RD', 'DEV', 'TEST', 'UAT', 'GL']

def load(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    rows = {}
    for sh in ('03_Phase1_Modulewise', '04_Platform_Services'):
        ws = wb[sh]
        for r in ws.iter_rows(min_row=4, max_row=ws.max_row, values_only=True):
            m = re.match(r'([BP]\d+)\b', str(r[0] or ''))       # every module row, however many the project has
            if m:
                rows[m.group(1)] = dict(RD=(r[4] or 0) + (r[5] or 0), DEV=(r[12] or 0) - (r[4] or 0) - (r[5] or 0), TEST=r[13] or 0, UAT=r[14] or 0, GL=r[15] or 0)
    integ = []
    ws = wb['05_Integration_Requirements']
    for r in ws.iter_rows(min_row=4, max_row=ws.max_row, values_only=True):
        if r[0] == 'TOTAL INTEGRATION': break
        if r[1] and isinstance(r[4], (int, float)): integ.append((str(r[0]), r[1], r[4]))
    moved = 0
    if '01A_Requirements_Baseline' in wb.sheetnames:
        rows_ = list(wb['01A_Requirements_Baseline'].iter_rows(min_row=1, values_only=True))
        lab = [r for r in rows_ if str(r[0] or '').startswith('Test cases moved from 7.1')]     # template v5 summary
        if lab: moved = lab[0][1] or 0
        else:                                                                                # template v4
            moved = next((r[4] or 0 for r in rows_ if r[0] == 'RB-15'), 0)
    L = wb['07_Line_Item_Estimate']
    li = {}
    for r in L.iter_rows(min_row=4, max_row=L.max_row, values_only=True):
        if r[0] is not None or r[1]:
            li[str(r[0]) if r[0] is not None else r[1]] = r[2] or 0
    return rows, integ, li, moved

def phases(path, fdsl_rows=(), fdsl_integ=lambda tag, name: False, default='Module'):
    rows, integ, li, moved = load(path)
    comps = {default: dict.fromkeys(PH, 0.0)}
    if fdsl_rows: comps['FDSL'] = dict.fromkeys(PH, 0.0)
    for code, v in rows.items():
        c = 'FDSL' if code in fdsl_rows else default
        for p in PH: comps[c][p] += v[p]
    for tag, name, h in integ:
        c = 'FDSL' if fdsl_rows and fdsl_integ(tag, name) else default
        comps[c]['DEV'] += h
    # platform-wide engineering: DevOps (6.7 dev, 9.2 cutover), security build 6.8, security/perf/scal tests 7.3-7.5
    plat = dict(RD=0.0, DEV=li['6.7'] + li['6.8'], TEST=li['7.3'] + li['7.4'] + li['7.5'], UAT=0.0, GL=li['9.2'])
    tgt = 'FDSL' if fdsl_rows else default
    for p in PH: comps[tgt][p] += plat[p]
    # design-phase deliverables (1.2, 1.3, 2, 3, 5) and user guides 9.3: pro rata by build hours so far
    rd_extra = sum(li.get(k, 0) for k in ('1.2', '1.3', '1.4', '1.5', '1.6', '2.1', '2.2', '3.1', '5.1')); gl_extra = li['9.3']
    # template v4 / v5: test cases (01A RB-15 / RB-20, standard hours) moved from 7.1 into line 1.5 - the module testing (03/04 col N)
    # still holds them, so take them out of TEST here (1.5 in rd_extra carries the hours that remain after the effort %)
    if moved:
        tt = sum(v['TEST'] for v in comps.values()) or 1
        for c in comps: comps[c]['TEST'] -= moved * comps[c]['TEST'] / tt
    tot = {c: sum(v.values()) for c, v in comps.items()}; T = sum(tot.values())
    for c in comps:
        comps[c]['RD'] += rd_extra * tot[c] / T; comps[c]['GL'] += gl_extra * tot[c] / T
    eng = sum(sum(v.values()) for v in comps.values())
    assert abs(eng - li['ENGINEERING EFFORT SUBTOTAL']) < 1.5, (eng, li['ENGINEERING EFFORT SUBTOTAL'])
    addon = li['10'] + li['11'] + li['12'] + li['13']
    f = 1 + addon / eng
    out = {c: {p: v[p] * f for p in PH} for c, v in comps.items()}
    assert abs(sum(sum(v.values()) for v in out.values()) - li['GRAND TOTAL']) < 1.5
    return out, li['GRAND TOTAL']

if __name__ == '__main__':
    # Usage: python3 phase_effort.py <recalculated estimate.xlsx>   -> hours and person-days per phase
    import sys
    out, g = phases(sys.argv[1])
    print('grand total', g, 'h', {p: round(h / 8) for p, h in out['Module'].items()}, 'person-days')
