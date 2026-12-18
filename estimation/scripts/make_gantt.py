"""Consolidated programme Gantt (one row per component / module) drawn from the recalculated estimate workbooks.

Usage: python3 make_gantt.py <out.png|out.html> --est "Name|path.xlsx|offset" [--est ...] [--holidays holidays.json] [--title "..."]
  offset = programme week of the component's week 1 minus 1 (0 for the first component; e.g. 7 if it starts in week 8)
  holidays.json: [{"date": "2027-01-26", "label": "Republic Day"}, ...]  single-day markers on the calendar row
Phases, the holiday break, test, final UAT, go-live, hypercare and the payment milestones (week + %) are read from
12_Timeline_Gantt and 15_Milestones_Payment of each workbook. PNG needs Playwright + Chromium (pre-installed in Claude's
sandbox); otherwise write .html and screenshot it.
"""
import re, sys, json, html, argparse, datetime as dt
import openpyxl

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--est', action='append', required=True)
ap.add_argument('--holidays', default=None); ap.add_argument('--title', default=None)
a = ap.parse_args()
esc = lambda s: html.escape(str(s))
COL = dict(req='#94A3B8', dev='#2563EB', test='#B45309', uat='#0F766E', live='#15803D', hyper='#A7F3D0', hol='#CBD5E1', cal='#FDE68A')
INK, SUB, GRID = '#1B3A5C', '#3A4A5C', '#E2E8F0'

mods, start, NW = [], None, 0
for e in a.est:
    name, path, off = (e.split('|') + ['0'])[:3]; off = int(off)
    wb = openpyxl.load_workbook(path, data_only=True); G = wb['12_Timeline_Gantt']; F = wb['15_Milestones_Payment']; A = wb['00_Assumptions']
    k0 = A['B135'].value
    if start is None: start = k0.date() if hasattr(k0, 'date') else k0
    from build_budgetary_rows import rows12, milestone_rows      # rows found by their codes - any number of sprints / milestones
    W_ = rows12(G); RA, T1, T2, FU, GL, HC = (W_[k] for k in ('RA', 'T1', 'T2', 'F', 'G', 'H'))
    sp = [(G.cell(r, 3).value, G.cell(r, 4).value) for k_, r in sorted(((int(a[1:]), r) for a, r in W_.items() if re.fullmatch(r'S\d+', a)))
          if isinstance(G.cell(r, 4).value, (int, float))]
    hol = A['B147'].value or 0; after = A['B148'].value or 1
    g_ = lambda c, r: G[f'{c}{r}'].value
    ph = [(g_('C', RA), g_('D', RA), 'req', 'Req. & design')]
    if hol and after < len(sp):
        ph += [(sp[0][0], sp[after - 1][1], 'dev', f'Sprints 1–{after}' if after > 1 else 'Sprint 1'),
               (sp[after - 1][1] + 1, sp[after - 1][1] + hol, 'hol', 'Break'), (sp[after][0], sp[-1][1], 'dev', f'Sprints {after + 1}–{len(sp)}')]
    else:
        ph += [(sp[0][0], sp[-1][1], 'dev', f'Sprints 1–{len(sp)}')]
    t0 = min(g_('C', T1), g_('C', T2)); t1 = max(g_('D', T1), g_('D', T2))
    if t0 > sp[-1][1]: ph.append((t0, t1, 'test', 'Test'))
    ph += [(g_('C', FU), g_('D', FU), 'uat', 'Final UAT'), (g_('C', HC), g_('D', HC), 'hyper', 'Hypercare')]
    ms = [(F.cell(r, 4).value, f'{F.cell(r, 1).value} {F.cell(r, 6).value:.0%}') for r in milestone_rows(wb) if isinstance(F.cell(r, 4).value, (int, float)) and F.cell(r, 6).value]
    live = g_('D', GL)
    d0 = start + dt.timedelta(weeks=off)
    mods.append((name, f'{d0.strftime("%d %b %Y")} (wk {off + 1}) → go-live wk {live + off}', off, ph, live, ms))
    NW = max(NW, off + g_('D', HC))
W, H = 1180, 150 + 108 * len(mods) + 60
L, R, TOP = 205, 20, 70
PW = (W - L - R) / NW
x = lambda w, f=0.0: L + (w - 1 + f) * PW
xd = lambda d: L + ((d - start).days / 7) * PW
o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>']
d = start
while d < start + dt.timedelta(weeks=NW):
    nxt = (d.replace(day=1) + dt.timedelta(days=32)).replace(day=1); b = min(nxt, start + dt.timedelta(weeks=NW))
    xa, xb = xd(d), xd(b)
    o.append(f'<rect x="{xa:.1f}" y="{TOP - 44}" width="{xb - xa:.1f}" height="20" fill="#F1F5F9" stroke="#fff"/>')
    if xb - xa > 34: o.append(f'<text x="{(xa + xb) / 2:.1f}" y="{TOP - 30}" text-anchor="middle" font-size="12" font-weight="700" fill="{INK}">{d.strftime("%b %Y").upper()}</text>')
    d = nxt
for w in range(1, NW + 1):
    o.append(f'<line x1="{x(w):.1f}" y1="{TOP - 24}" x2="{x(w):.1f}" y2="{H - 70}" stroke="{GRID}"/><text x="{x(w, .5):.1f}" y="{TOP - 10}" text-anchor="middle" font-size="10" fill="{SUB}">{w}</text>')
o.append(f'<text x="{L - 8}" y="{TOP - 10}" text-anchor="end" font-size="10" fill="{SUB}">Programme week</text>')
y = TOP + 4
o.append(f'<text x="{L - 8}" y="{y + 17}" text-anchor="end" font-size="12" font-weight="700" fill="{INK}">Calendar</text>')
if a.holidays:
    for hd in json.load(open(a.holidays, encoding='utf-8')):
        dd = dt.date.fromisoformat(hd['date'])
        if start <= dd < start + dt.timedelta(weeks=NW):
            o.append(f'<rect x="{xd(dd):.1f}" y="{y + 2}" width="{PW / 5:.1f}" height="22" rx="2" fill="{COL["cal"]}" stroke="#B45309" stroke-width=".6"><title>{esc(hd.get("label", ""))} {dd}</title></rect>')
def bar(yy, w1, w2, kind, label):
    xa, xb = x(w1), x(w2 + 1)
    o.append(f'<rect x="{xa:.1f}" y="{yy}" width="{xb - xa:.1f}" height="28" rx="4" fill="{COL[kind]}"/>')
    if label and xb - xa > 7 * len(label): o.append(f'<text x="{(xa + xb) / 2:.1f}" y="{yy + 18.5}" text-anchor="middle" font-size="11.5" font-weight="600" fill="{INK if kind in ("req", "hyper", "hol") else "#fff"}">{esc(label)}</text>')
def dia(cx, cy, col, s): o.append(f'<path d="M{cx:.1f},{cy - s} L{cx + s:.1f},{cy} L{cx:.1f},{cy + s} L{cx - s:.1f},{cy} z" fill="{col}" stroke="#fff"/>')
y = TOP + 48
for name, sub, off, ph, live, ms in mods:
    o.append(f'<rect x="{L - 195}" y="{y - 6}" width="{W - R - L + 195}" height="96" rx="8" fill="#FAFBFD" stroke="{GRID}"/>')
    o.append(f'<text x="{L - 187}" y="{y + 12}" font-size="13" font-weight="700" fill="{INK}">{esc(name)}</text><text x="{L - 187}" y="{y + 30}" font-size="10" fill="{SUB}">{esc(sub)}</text>')
    for w1, w2, k, lab in ph: bar(y, w1 + off, w2 + off, k, lab)
    gx = x(live + off, .5); dia(gx, y + 13, COL['live'], 9)
    o.append(f'<text x="{gx:.1f}" y="{y - 10}" text-anchor="middle" font-size="11" font-weight="700" fill="{COL["live"]}">Go-live wk {live + off}</text>')
    for k, (w, lab) in enumerate(ms):
        mx = x(w + off, 1.0); dy = 0 if k % 2 == 0 else 13
        o.append(f'<line x1="{mx:.1f}" y1="{y + 26}" x2="{mx:.1f}" y2="{y + 42}" stroke="{COL["test"]}" stroke-width="1.2"/>'); dia(mx, y + 44, COL['test'], 4)
        o.append(f'<text x="{mx:.1f}" y="{y + 60 + dy}" text-anchor="middle" font-size="10" font-weight="600" fill="{COL["test"]}">{esc(lab)}</text>')
    y += 108
lx, ly = L - 187, H - 46
for k, lab in (('req', 'Requirements'), ('dev', 'Sprints'), ('test', 'Test'), ('uat', 'Final UAT'), ('hyper', 'Hypercare'), ('hol', 'Break'), ('cal', 'Public holiday')):
    o.append(f'<rect x="{lx}" y="{ly}" width="14" height="12" rx="3" fill="{COL[k]}"/><text x="{lx + 19}" y="{ly + 10}" font-size="11" fill="{SUB}">{lab}</text>'); lx += 19 + len(lab) * 6 + 14
dia(lx + 6, ly + 6, COL['live'], 7); o.append(f'<text x="{lx + 19}" y="{ly + 10}" font-size="11" fill="{SUB}">Go-live</text>'); lx += 72
dia(lx + 6, ly + 6, COL['test'], 4); o.append(f'<text x="{lx + 19}" y="{ly + 10}" font-size="11" fill="{SUB}">Payment milestone (% of component)</text>')
if a.title: o.append(f'<text x="{W / 2}" y="{H - 14}" text-anchor="middle" font-size="12" font-weight="600" fill="{INK}">{esc(a.title)}</text>')
o.append('</svg>')
doc = '<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">' + ''.join(o) + '</body>'
if a.out.endswith('.html'):
    open(a.out, 'w', encoding='utf-8').write(doc)
else:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        pg.set_content(doc); pg.screenshot(path=a.out); b.close()
print('saved', a.out, '| weeks', NW, '| rows', len(mods))
