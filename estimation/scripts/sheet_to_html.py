"""Renders one worksheet (values) as a standalone, responsive HTML page — e.g. 11B_Team_Rampup of the estimate or a
"Team Loading" sheet of the budgetary workbook — with the team charts redrawn as inline SVG.

Usage: python3 sheet_to_html.py <recalculated.xlsx> "<sheet name>" <out.html> [--title "Page title"] [--drop-cols B]
  --drop-cols  comma-separated column letters to leave out (e.g. B = Grade on 11B for a customer-facing page)
Charts are drawn when the sheet has a week header row ("Week #" / "Week"), role rows up to "Total FTE ..." and rows
labelled "Cumulative person-days ..." (team capacity and plan). No external scripts or fonts — one file.
"""
import sys, html, argparse, datetime
import openpyxl
from openpyxl.utils import column_index_from_string as CI

ap = argparse.ArgumentParser(); ap.add_argument('xlsx'); ap.add_argument('sheet'); ap.add_argument('out')
ap.add_argument('--title', default=None); ap.add_argument('--drop-cols', default='')
a = ap.parse_args()
ws = openpyxl.load_workbook(a.xlsx, data_only=True)[a.sheet]
drop = {CI(c.strip()) for c in a.drop_cols.split(',') if c.strip()}
esc = lambda s: html.escape(str(s))

def fmt(v, nf):
    if v is None: return ''
    if isinstance(v, (datetime.datetime, datetime.date)): return v.strftime('%d-%b')
    if isinstance(v, float):
        if '%' in (nf or ''): return f'{v:+.1%}' if nf.startswith('+') else f'{v:.0%}'
        if v == 0 and '"-"' in (nf or ''): return '-'
        return f'{v:,.0f}' if abs(v) >= 100 else (f'{v:,.2f}' if '0.00' in (nf or '') else f'{v:,.1f}')
    if isinstance(v, int): return f'{v:,}'
    return str(v)

# used range: last column / row with a value
maxc = max((c.column for row in ws.iter_rows() for c in row if c.value not in (None, '')), default=1)
maxr = max((c.row for row in ws.iter_rows() for c in row if c.value not in (None, '')), default=1)
cols = [c for c in range(1, maxc + 1) if c not in drop]
merged = {}
for rg in ws.merged_cells.ranges:
    if rg.min_row == rg.max_row: merged[(rg.min_row, rg.min_col)] = len([c for c in range(rg.min_col, rg.max_col + 1) if c not in drop])
skip = {(rg.min_row, c) for rg in ws.merged_cells.ranges if rg.min_row == rg.max_row for c in range(rg.min_col + 1, rg.max_col + 1)}

# team-chart detection
hdr_r = next((r for r in range(1, maxr + 1) if str(ws.cell(r, 1).value or '').strip() in ('Week #', 'Week')), None)
roles, wk, cum = [], [], {}
if hdr_r:
    first = 3 if str(ws.cell(hdr_r, 2).value or '') == 'Grade' else 2
    wk = [ws.cell(hdr_r, c).value for c in range(first, maxc + 1) if isinstance(ws.cell(hdr_r, c).value, (int, float))]
    r = hdr_r + 3
    while r <= maxr and not str(ws.cell(r, 1).value or '').upper().startswith('TOTAL FTE'):
        if ws.cell(r, 1).value: roles.append((ws.cell(r, 1).value, [ws.cell(r, first + k).value or 0 for k in range(len(wk))]))
        r += 1
    for rr in range(r, maxr + 1):
        lab = str(ws.cell(rr, 1).value or '')
        if lab.lower().startswith('cumulative person-days') or lab.lower().startswith('cumulative planned person-days'):
            cum[lab] = [ws.cell(rr, first + k).value or 0 for k in range(len(wk))]
PAL = ['#1D4ED8', '#0F766E', '#B45309', '#7C3AED', '#DB2777', '#059669', '#DC2626', '#2563EB', '#CA8A04', '#4B5563', '#0891B2', '#9333EA']

def bars():
    if not roles: return ''
    W, H, L, B_, T = 1000, 320, 50, 40, 20
    tot = [sum(v[k] for _, v in roles) for k in range(len(wk))]; mx = max(tot + [1])
    bw = (W - L - 10) / len(wk)
    o = [f'<svg viewBox="0 0 {W} {H + 70 + 18 * ((len(roles) + 2) // 3)}" class="chart" role="img" aria-label="Resource loading — FTE per role by week">']
    for g in range(0, int(mx) + 2):
        y = T + (H - T - B_) * (1 - g / (int(mx) + 1))
        o.append(f'<line x1="{L}" x2="{W - 10}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/><text x="{L - 6}" y="{y + 4:.1f}" class="ax" text-anchor="end">{g}</text>')
    for k in range(len(wk)):
        y0 = H - B_
        for i, (nm, v) in enumerate(roles):
            h = (H - T - B_) * v[k] / (int(mx) + 1)
            if h > 0: o.append(f'<rect x="{L + k * bw + 2:.1f}" y="{y0 - h:.1f}" width="{bw - 4:.1f}" height="{h:.1f}" fill="{PAL[i % 12]}"><title>{esc(nm)}: {v[k]:.2f}</title></rect>')
            y0 -= h
        o.append(f'<text x="{L + k * bw + bw / 2:.1f}" y="{H - B_ + 16}" class="ax" text-anchor="middle">{wk[k]}</text>')
    o.append(f'<text x="{(W + L) / 2}" y="{H - 4}" class="ax" text-anchor="middle">Week</text>')
    for i, (nm, _) in enumerate(roles):
        x, y = L + (i % 3) * 310, H + 20 + 18 * (i // 3)
        o.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" fill="{PAL[i % 12]}"/><text x="{x + 18}" y="{y}" class="lg">{esc(nm)}</text>')
    return ''.join(o) + '</svg>'

def lines():
    if not cum: return ''
    W, H, L, B_, T = 1000, 300, 60, 40, 20
    mx = max(max(v) for v in cum.values()) or 1
    xs = lambda k: L + (W - L - 20) * k / max(1, len(wk) - 1)
    ys = lambda v: T + (H - T - B_) * (1 - v / mx)
    o = [f'<svg viewBox="0 0 {W} {H + 40}" class="chart" role="img" aria-label="Cumulative person-days">']
    for g in range(6):
        v = mx * g / 5; y = ys(v)
        o.append(f'<line x1="{L}" x2="{W - 20}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/><text x="{L - 6}" y="{y + 4:.1f}" class="ax" text-anchor="end">{v:,.0f}</text>')
    for k in range(len(wk)): o.append(f'<text x="{xs(k):.1f}" y="{H - B_ + 16}" class="ax" text-anchor="middle">{wk[k]}</text>')
    for i, (lab, v) in enumerate(cum.items()):
        col = ['#1D4ED8', '#D97706'][i % 2]; dash = ' stroke-dasharray="7 5"' if i else ''
        o.append(f'<polyline fill="none" stroke="{col}" stroke-width="2.5"{dash} points="{" ".join(f"{xs(k):.1f},{ys(x):.1f}" for k, x in enumerate(v))}"/>')
        o.append(f'<line x1="{L + i * 380}" x2="{L + i * 380 + 30}" y1="{H + 20}" y2="{H + 20}" stroke="{col}" stroke-width="2.5"{dash}/><text x="{L + i * 380 + 36}" y="{H + 24}" class="lg">{esc(lab)}</text>')
    return ''.join(o) + '</svg>'

rows = []
for r in range(1, maxr + 1):
    cells = []
    for c in cols:
        if (r, c) in skip: continue
        cell = ws.cell(r, c); v = fmt(cell.value, cell.number_format)
        span = merged.get((r, c), 1)
        bold = cell.font is not None and cell.font.b
        fill = cell.fill.fgColor.rgb if cell.fill is not None and cell.fill.fill_type == 'solid' and isinstance(cell.fill.fgColor.rgb, str) else None
        cls = []
        if isinstance(cell.value, (int, float)) and not isinstance(cell.value, bool): cls.append('n')
        if bold: cls.append('b')
        st = f' style="background:#{fill[-6:]};{"color:#fff;" if fill and fill[-6:].upper() in ("1E3A5F", "0B1B2E", "0B2A4A") else ""}"' if fill and fill[-6:].upper() not in ('FFFFFF', '000000') else ''
        cells.append(f'<td{" colspan=" + str(span) if span > 1 else ""}{" class=" + chr(34) + " ".join(cls) + chr(34) if cls else ""}{st}>{esc(v)}</td>')
    if any('></td>' not in x for x in cells): rows.append('<tr>' + ''.join(cells) + '</tr>')
    elif rows and rows[-1] != '<tr class="gap"><td></td></tr>': rows.append('<tr class="gap"><td></td></tr>')

title = a.title or str(ws['A1'].value or a.sheet)
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>
:root{{--ink:#1d2733;--mute:#5b6878;--line:#d9e0e8;--navy:#0B2A4A}}
body{{margin:0;background:#fff;color:var(--ink);font:14px/1.45 "Segoe UI",Arial,sans-serif}}
main{{max-width:1400px;margin:0 auto;padding:20px 16px}} h1{{font-size:20px;color:var(--navy);margin:0 0 4px}} .sub{{color:var(--mute);margin:0 0 16px}}
.wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:8px}} table{{border-collapse:collapse;font-size:12px;min-width:100%}}
td{{border:1px solid var(--line);padding:4px 6px;vertical-align:top;white-space:nowrap}} td:first-child{{white-space:normal;min-width:220px;max-width:420px}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}} td.b{{font-weight:600}} tr.gap td{{border:0;height:8px}}
.chart{{width:100%;height:auto;margin:18px 0}} .grid{{stroke:#e5e9f0}} .ax{{font-size:11px;fill:#5b6878}} .lg{{font-size:12px;fill:#1d2733}}
h2{{font-size:16px;color:var(--navy);margin:26px 0 6px}}
</style></head><body><main>
<h1>{esc(title)}</h1><p class="sub">{esc(ws['A2'].value or '')}</p>
<div class="wrap"><table>{''.join(rows[2:] if str(ws['A1'].value or '') == title else rows)}</table></div>
{('<h2>Resource loading — FTE per role by week</h2>' + bars()) if roles else ''}
{('<h2>Cumulative person-days — team against the plan</h2>' + lines()) if cum else ''}
</main></body></html>'''
open(a.out, 'w', encoding='utf-8').write(page)
print('saved', a.out, '| roles', len(roles), '| weeks', len(wk), '| lines', list(cum))
