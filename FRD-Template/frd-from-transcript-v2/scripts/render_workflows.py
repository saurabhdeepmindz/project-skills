"""
render_workflows.py - companion HTML workflow pages generated from the master (v1.5).

    python3 render_workflows.py <master.json> <out_dir>

Writes <out_dir>/index.html (integrated business workflows, module map, coverage, external
systems, module-workflow index, glossary and codes) and one page per module that has workflows
(<out_dir>/<slug>.html: traceability table, optional lifecycle, one swimlane per workflow with the
data lane, worked examples, notes and a Sources line built from the linked requirements).

Swimlanes are laid out on a fixed grid - step columns x lanes - from each step's `col` and `lane`,
so a diagram does not move between runs unless its data changes. Box types:
human | auto | decision | start | end | data | optional (dashed). Nothing here is hand-edited.
"""
import os, re, sys, html, argparse
from frd_model import Master
import structure_view as sv
import web_theme as wt

E = lambda t: html.escape(str(t), quote=True)

CSS = """
:root{--navy:#1B3A5C;--blue:#1565C0;--teal:#0F6E6E;--grey:#555;--mid:#2E6DA4;--rule:#d9dee5;--amber:#A35C00}
*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;font-size:10pt;color:#111;background:#fff;line-height:1.35}
.wrap{display:flex;max-width:1400px;margin:0 auto}
nav{position:sticky;top:0;align-self:flex-start;width:260px;height:100vh;overflow:auto;border-right:1px solid var(--rule);padding:16px 14px;font-size:9pt;background:#FAFBFD;flex:none}
nav .brand{font-weight:bold;color:var(--navy);font-size:11pt;margin-bottom:2px}nav .sub{color:var(--grey);margin-bottom:12px}
nav a{display:block;color:var(--navy);text-decoration:none;padding:3px 0}nav a:hover{text-decoration:underline}
nav .grp{margin:12px 0 4px;color:var(--grey);font-size:8pt;letter-spacing:.06em;text-transform:uppercase}
main{flex:1;min-width:0;padding:22px 32px 80px}
.kicker{color:var(--mid);font-size:8.5pt;letter-spacing:.08em;text-transform:uppercase;font-weight:bold}
h1{color:var(--navy);font-size:20pt;margin:4px 0 10px}h2{color:var(--navy);font-size:14pt;margin:34px 0 6px;padding-top:14px;border-top:1px solid var(--rule)}
h3{color:var(--navy);font-size:11pt;margin:14px 0 6px}
.note{color:var(--blue);font-style:italic}.ind{background:#F3F6FA;border-left:3px solid var(--mid);padding:8px 12px;margin:10px 0}
.chip{display:inline-block;border-radius:10px;padding:1px 8px;font-size:8pt;font-weight:bold;margin-right:6px;border:1px solid}
.st-stated{color:#1d5e20;border-color:#1d5e20;background:#eef7ee}.st-analyst,.st-depends{color:var(--blue);border-color:var(--blue);background:#eef3fb}
.st-indicative{color:#555;border-color:#888;background:#f4f4f4}.st-differs{color:var(--amber);border-color:var(--amber);background:#fff4e5}
.meta{color:var(--grey);font-size:9pt;margin:2px 0 8px}
table{border-collapse:collapse;width:100%;margin:8px 0 14px;font-size:9pt}th{background:var(--navy);color:#fff;text-align:left;padding:5px 6px;border:1px solid #000}
th a{color:#fff}td{padding:4px 6px;border:1px solid #999;vertical-align:top}td.c{text-align:center}
.card{border:1px solid var(--rule);border-radius:6px;padding:12px 16px;margin:14px 0;background:#fff}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:8px 0}.grid4 div{background:#F7F9FC;padding:6px 8px;border-radius:4px}
.grid4 b{display:block;font-size:7.5pt;color:var(--grey);letter-spacing:.06em;text-transform:uppercase;margin-bottom:2px}
.svgwrap svg{display:block;width:100%;min-width:780px;height:auto}.svgwrap{overflow-x:auto;border:1px solid var(--rule);border-radius:4px;margin:10px 0;background:#fff}
.svgbox{position:relative}.full{position:absolute;top:6px;right:8px;z-index:2;background:#fff;border:1px solid var(--rule);border-radius:7px;
padding:2px 9px;font-size:16px;cursor:pointer;color:#1B3A5C;box-shadow:0 1px 4px rgba(0,0,0,.12)}.full:hover{border-color:#2E6DA4}
.legend{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0;font-size:8.5pt}.legend span{display:inline-flex;align-items:center;gap:5px}
.legend i{display:inline-block;width:22px;height:13px;border:1.5px solid;border-radius:3px}
.map{display:grid;gap:10px;margin:10px 0}.map .col{background:#F7F9FC;border-radius:6px;padding:8px}
.map .col>b{display:block;font-size:8pt;color:var(--grey);letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px}
.map .box{background:#fff;border:1px solid #9fb3cc;border-radius:4px;padding:5px 7px;margin:5px 0;font-size:9pt}
.map .box small{display:block;color:var(--mid);font-weight:bold}
.src{color:var(--grey);font-size:8.5pt;font-style:italic;border-top:1px dashed var(--rule);padding-top:6px;margin-top:8px}
.foot{color:var(--grey);font-size:8.5pt;border-top:1px solid var(--rule);margin-top:40px;padding-top:8px}
@media(max-width:900px){nav{display:none}main{padding:16px}.grid4{grid-template-columns:1fr 1fr}}
"""

BOX = {  # fill, stroke, dashed
    'human': ('#FFF4E5', '#C77700', False), 'auto': ('#E8F0FA', '#2E6DA4', False), 'decision': ('#FFF9DB', '#B08900', False),
    'start': ('#E6F4EA', '#2E7D32', False), 'end': ('#E6F4EA', '#2E7D32', False), 'data': ('#EEF7EE', '#5B8C5A', False),
    'optional': ('#FFFFFF', '#888888', True)}
LEGEND = [('auto', 'Automated - the system acts'), ('human', 'Human action'), ('decision', 'Decision'), ('start', 'Start / end'),
          ('data', 'Data and external systems (reads -> writes)'), ('optional', 'Optional / depends on client input')]

LABEL_W, COL_W, BOX_W, HEAD_H, LINE_H = 128, 172, 150, 26, 13


def wrap(text, n=24):
    words, lines, cur = str(text).split(), [], ''
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > n:
            if cur: lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur: lines.append(cur)
    return lines or ['']


def swimlane(w):
    lanes, steps = w.get('lanes', []), w.get('steps', [])
    if not lanes or not steps: return ''
    ncol = max(s['col'] for s in steps)
    # box sizes
    for s in steps:
        s['_lines'] = wrap(s['text'], 22 if s.get('kind') == 'decision' else 24)
        s['_refs'] = wrap(s['refs'], 30) if s.get('refs') else []          # refs wrap too (v1.7.1): screen names are long
        s['_h'] = 18 + LINE_H * len(s['_lines']) + LINE_H * len(s['_refs'])
    # lane heights: boxes sharing a lane and column stack
    lane_y, y = {}, HEAD_H
    stack = {}
    for ln in lanes:
        cells = {}
        for s in steps:
            if s['lane'] == ln['id']: cells.setdefault(s['col'], []).append(s)
        need = max([sum(x['_h'] + 8 for x in v) for v in cells.values()] or [40]) + 16
        h = max(need, 64)
        lane_y[ln['id']] = (y, h)
        for col, v in cells.items():
            total = sum(x['_h'] + 8 for x in v) - 8
            yy = y + (h - total) / 2
            for x in v:
                stack[x['id']] = yy; yy += x['_h'] + 8
        y += h
    W, H = LABEL_W + ncol * COL_W + 10, y + 6
    pos = {}
    for s in steps:
        x0 = LABEL_W + (s['col'] - 1) * COL_W + (COL_W - BOX_W) / 2
        pos[s['id']] = (x0, stack[s['id']], BOX_W, s['_h'])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial" font-size="10.5">',
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#4a5a6e"/></marker></defs>']
    for i, ln in enumerate(lanes):
        y0, h = lane_y[ln['id']]
        fill = '#EEF7EE' if ln.get('kind') in ('data', 'external') else ('#F7F9FC' if i % 2 == 0 else '#FFFFFF')
        o.append(f'<rect x="0" y="{y0}" width="{W}" height="{h}" fill="{fill}" stroke="#d9dee5"/>')
        o.append(f'<rect x="0" y="{y0}" width="{LABEL_W - 8}" height="{h}" fill="#1B3A5C" opacity="0.92"/>')
        ly = y0 + h / 2 - 6 * (len(wrap(ln["label"], 16)) - 1)
        for j, t in enumerate(wrap(ln['label'].upper(), 16)):
            o.append(f'<text x="{(LABEL_W - 8) / 2}" y="{ly + j * 12 + 4}" fill="#fff" font-size="9" font-weight="bold" text-anchor="middle">{E(t)}</text>')
    for c in range(1, ncol + 1):
        cx = LABEL_W + (c - 1) * COL_W + COL_W / 2
        o.append(f'<text x="{cx}" y="17" fill="#555" font-size="8.5" font-weight="bold" text-anchor="middle" letter-spacing="1">STEP {c}</text>')
    # arrows first (under boxes)
    for s in steps:
        for n in s.get('next', []):
            if n['to'] not in pos: continue
            x0, y0, w0, h0 = pos[s['id']]; x1, y1, w1, h1 = pos[n['to']]
            t = next(z for z in steps if z['id'] == n['to'])
            if t['col'] > s['col']:
                sx, sy, tx, ty = x0 + w0, y0 + h0 / 2, x1, y1 + h1 / 2
                mx = sx + (COL_W - BOX_W) / 2 - 2
                d = f'M{sx},{sy} H{mx} V{ty} H{tx}' if abs(sy - ty) > 1 else f'M{sx},{sy} H{tx}'
                lx, ly = sx + 3, sy - 4
            elif t['col'] == s['col']:
                down = y1 > y0
                sx, sy = x0 + w0 / 2, (y0 + h0 if down else y0)
                tx, ty = x1 + w1 / 2, (y1 if down else y1 + h1)
                d = f'M{sx},{sy} V{ty}'; lx, ly = sx + 4, sy + (12 if down else -4)
            else:
                lane_bottom = max(y0 + h0, y1 + h1) + 6
                sx, sy, tx, ty = x0 + w0 / 2, y0 + h0, x1 + w1 / 2, y1 + h1
                d = f'M{sx},{sy} V{lane_bottom} H{tx} V{ty}'; lx, ly = sx + 4, sy + 12
            dash = ' stroke-dasharray="4 3"' if n.get('dashed') else ''
            o.append(f'<path d="{d}" fill="none" stroke="#4a5a6e" stroke-width="1.3"{dash} marker-end="url(#ar)"/>')
            if n.get('label'):
                o.append(f'<text x="{lx}" y="{ly}" fill="#7a4b00" font-size="9" font-weight="bold">{E(n["label"])}</text>')
    for s in steps:
        x, y, bw, bh = pos[s['id']]
        fill, stroke, dashed = BOX.get(s.get('kind', 'auto'), BOX['auto'])
        if s.get('dashed'): dashed = True
        da = ' stroke-dasharray="5 3"' if dashed else ''
        k = s.get('kind', 'auto')
        if k == 'decision':
            c = 12
            o.append(f'<polygon points="{x + c},{y} {x + bw - c},{y} {x + bw},{y + bh / 2} {x + bw - c},{y + bh} {x + c},{y + bh} {x},{y + bh / 2}" '
                     f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"{da}/>')
        else:
            rx = bh / 2 if k in ('start', 'end') else 5
            o.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"{da}/>')
        fs = 9.5 if k == 'data' else 10.5
        for j, t in enumerate(s['_lines']):
            o.append(f'<text x="{x + bw / 2}" y="{y + 14 + j * LINE_H}" text-anchor="middle" font-size="{fs}" fill="#111"'
                     f'{" font-weight=\"bold\"" if k in ("start", "end") else ""}>{E(t)}</text>')
        for j, t in enumerate(s.get('_refs', [])):
            o.append(f'<text x="{x + bw / 2}" y="{y + 14 + (len(s["_lines"]) + j) * LINE_H}" text-anchor="middle" font-size="8.5" '
                     f'font-weight="bold" fill="#2E6DA4">{E(t)}</text>')
    o.append('</svg>')
    for s in steps:
        s.pop('_lines', None); s.pop('_h', None); s.pop('_refs', None)
    return '<div class="svgwrap">' + ''.join(o) + '</div>'


def legend():
    out = '<div class="legend">'
    for k, lab in LEGEND:
        f, s, d = BOX[k]
        out += f'<span><i style="background:{f};border-color:{s};{"border-style:dashed" if d else ""}"></i>{E(lab)}</span>'
    return out + '</div>'


def chip(m, it):
    return f'<span class="chip st-{it.get("status", "analyst")}">{E(sv.status_label(m, it))}</span>'


def sources_line(m, w):
    bits = []
    for fid in w.get('fr_ids', []):
        try:
            _, r = m.requirement(fid)
            bits.append(f"{fid} (S{r.get('session')}{' ' + r['ts'] if r.get('ts') else ''})" if r.get('session') else fid)
        except KeyError:
            bits.append(fid)
    out = []
    if bits: out.append('Requirements: ' + '; '.join(bits))
    if w.get('source_ref'): out.append('Source document: ' + w['source_ref'])
    if w.get('sources'): out.append(w['sources'])
    return ' · '.join(out)


def page(m, title, kicker, heading, intro, nav, body, links):
    meta = m.meta
    st = m.d['structure']
    note = st.get('workflow_note') or ('Indicative where marked. Statuses follow the FRD: Stated = confirmed in a requirement '
                                       'session; Assumed - confirm = analyst view; Indicative = from a source document, not yet '
                                       'discussed; Differs = changed against the source document (possible Change Request).')
    navh = (f'<nav><div class="brand">{E(meta["project"])} - workflows</div><div class="sub">{E(meta["module"])} · FRD v{E(meta["version"])}</div>'
            + ''.join(f'<a href="{E(h)}">{E(t)}</a>' if h else f'<div class="grp">{E(t)}</div>' for t, h in nav)
            + '<div class="grp">Pages</div>' + ''.join(f'<a href="{E(h)}">{E(t)}</a>' for t, h in links) + '</nav>')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><style>{CSS}{wt.head_css(m, "workflows")}.embedded nav{{display:none}}</style>'
            "<script>if(window.self!==window.top)document.documentElement.classList.add('embedded')</script>"
            f'</head><body><div class="wrap">{navh}<main>'
            f'<div class="kicker">{E(kicker)}</div><h1>{E(heading)}</h1><p>{E(intro)}</p><div class="ind note">{E(note)}</div>'
            f'{legend()}{body}<p class="foot">{E(meta["project"])} · {E(meta["module"])} · generated from the FRD master v{E(meta["version"])} · '
            'Confidential - Internal Use Only</p></main></div>' + FULL_JS + '</body></html>')


# v1.12: a button on every swimlane opens the whole diagram, full size, in a new tab
FULL_JS = """<script>document.querySelectorAll('.svgwrap').forEach(function(w){var b=document.createElement('button');
b.className='full';b.title='Open the whole diagram in a new tab';b.innerHTML='&#8599;';
var box=document.createElement('div');box.className='svgbox';w.parentNode.insertBefore(box,w);box.appendChild(b);box.appendChild(w);
b.onclick=function(){var s=w.querySelector('svg');if(!s)return;var t=document.title,el=box;outer:while(el){var q=el.previousElementSibling;while(q){if(q.tagName==='H2'){t=q.textContent;break outer;}q=q.previousElementSibling;}el=el.parentElement;}var cs=getComputedStyle(document.body),h=getComputedStyle(document.querySelector('h1'));var html='<!doctype html><meta charset="utf-8"><base href="'+location.href+'"><style>'+([].map.call(document.querySelectorAll('style'),function(x){return x.textContent}).join('').match(/@font-face{[^}]*}/g)||[]).join('')+'</style><title>'+t+'</title><body style="margin:16px;font-family:'+cs.fontFamily+';background:'+cs.backgroundColor+'">'+
'<h3 style="font-family:'+h.fontFamily+';color:'+h.color+'">'+t+'</h3><div style="background:#fff;display:inline-block">'+s.outerHTML+'</div></body>';window.open(URL.createObjectURL(new Blob([html],{type:'text/html'})),'_blank');};});</script>"""


def screens_line(m, w):
    """v1.14: the wireframes whose screens this workflow's steps use, linked (step ids in brackets)."""
    if not m.wireframes(): return ''
    import render_wireframes as rw
    hits = []
    for x in m.wireframes():
        mp = rw.mapping(m, x)
        for y in mp['workflows']:
            if y['id'] == w['id']:
                hits.append(f'<a href="{E(rw.page_url(m, x, frm="workflows"))}">{E(x["id"])} {E(x["title"])}</a> ({E(", ".join(s_["step"] for s_ in y["steps"]))})')
    return f'<p class="meta"><b>Screens (wireframes):</b> {" · ".join(hits)}</p>' if hits else ''


def slug(x):
    return re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')


def render(master_path, out_dir):
    m = Master.load(master_path)
    st = m.structure()
    os.makedirs(out_dir, exist_ok=True)
    if wt.theme(m) == 'warm': wt.copy_fonts(out_dir)
    wf = st['workflows']
    mods = st['modules']
    pages = st['workflow_pages'].setdefault('pages', {})
    for x in mods:
        if any(w.get('module') == x['id'] and w.get('kind') != 'integrated' and not w.get('ia_group') for w in wf):
            pages.setdefault(x['id'], f"{slug(x['id'] + '-' + x['name'])}.html")
    orphan = [w for w in wf if w.get('kind') != 'integrated' and not w.get('ia_group') and w.get('module') not in pages]
    iacfg = st.get('ia_workflows') or {}                                    # v2.2: one page per information architecture
    iag = [g for g in iacfg.get('groups', []) if g.get('generate', True) and any(w.get('ia_group') == g['id'] for w in wf)]
    ia_file = lambda g: os.path.basename(g.get('url') or f"ia-{slug(g['id'])}.html").split('#')[0]
    if orphan: pages.setdefault('', 'other-workflows.html')
    gfile = {g['id']: ia_file(g) for g in iag}
    page_of = lambda w: gfile[w['ia_group']] if w.get('ia_group') in gfile else pages.get(w.get('module') or '', pages.get('', ''))
    links = [('Index - business workflows', 'index.html')] + [(f"{g['title']}", gfile[g['id']]) for g in iag] + \
            [(f"{k} {next((x['name'] for x in mods if x['id'] == k), 'Other')}", v) for k, v in pages.items()]
    actors = {a['id']: a['name'] for a in st['actors']}
    an = lambda w: ', '.join(actors.get(x, x) for x in w.get('actors', []))
    ibw = [w for w in wf if w.get('kind') == 'integrated']
    use = [w for w in wf if w.get('kind') != 'integrated' and not w.get('ia_group')]
    iaw_all = [w for w in wf if w.get('kind') != 'integrated' and w.get('ia_group') in gfile]
    use_idx = use + iaw_all
    written = []

    def wf_link(wid):
        t = next((w for w in wf if w['id'] == wid), None)
        return f'<a href="{E(page_of(t))}#{E(t["id"])}">{E(wid)}</a>' if t and t.get('kind') != 'integrated' else E(wid)

    def wblock(w, feats):
        b = []
        fl = ', '.join(f'{fid} {feats[fid]}' if fid in feats else fid for fid in w.get('features', []))
        b.append(f'<h2 id="{E(w["id"])}">{E(w["id"])} · {E(w["title"])}</h2><p class="meta">{chip(m, w)}'
                 f'{E(" · ".join(v for v in (w.get("module", ""), fl, an(w)) if v))}</p>')
        if w.get('description'): b.append(f'<p>{E(w["description"])}</p>')
        if any(w.get(k) for k in ('trigger', 'preconditions', 'outcome')):
            b.append('<div class="grid4">' + ''.join(f'<div><b>{t}</b>{E(v)}</div>' for t, v in
                     (('Trigger', w.get('trigger', '-')), ('Actors', an(w) or '-'), ('Preconditions', w.get('preconditions', '-')),
                      ('Outcome', w.get('outcome', '-')))) + '</div>')
        b.append(swimlane(w)); b.append(screens_line(m, w))
        for ex in w.get('examples', []):
            b.append(f'<h3>{E(ex.get("title", "Worked example"))}</h3><table><tr><th style="width:18%">Step</th><th>What happens (illustrative)</th></tr>'
                     + ''.join(f'<tr><td>{E(r[0])}</td><td>{E(r[1])}</td></tr>' for r in ex.get('rows', [])) + '</table>')
        if w.get('main_path') and not w.get('steps'):
            b.append('<ol>' + ''.join(f'<li>{E(s_)}</li>' for s_ in w['main_path']) + '</ol>')
        for n_ in w.get('notes', []): b.append(f'<p class="note">{E(n_)}</p>')
        if w.get('alternatives'):
            b.append('<h3>What can go wrong / alternative paths</h3><ul>' + ''.join(f'<li>{E(a["text"])}</li>' for a in w['alternatives']) + '</ul>')
        sl = sources_line(m, w)
        if sl: b.append(f'<p class="src">{E(sl)}</p>')
        return b

    # ---------------- index
    b, nav = [], [('Start', None), ('Business workflows at a glance', '#glance')]
    if ibw:
        b.append('<h2 id="glance">Business workflows at a glance</h2><table><tr><th>ID</th><th>Business workflow</th><th>Scenario</th>'
                 '<th>Module workflows used</th><th>Status</th></tr>')
        for w in ibw:
            b.append(f'<tr><td><a href="#{E(w["id"])}">{E(w["id"])}</a></td><td>{E(w["title"])}</td><td>{E(w.get("scenario") or w.get("description", ""))}</td>'
                     f'<td>{", ".join(wf_link(x) for x in w.get("uses", []))}</td><td>{chip(m, w)}</td></tr>')
        b.append('</table>')
    # module map
    if mods:
        nav.append(('How the modules work together', '#map'))
        bands = st.get('bands') or [{'id': b_, 'name': b_} for b_ in dict.fromkeys(x.get('band') or 'Modules' for x in mods)]
        cols = [('Users', [f'<div class="box">{E(a["name"])}<small>{E(a.get("type", ""))}</small></div>' for a in st['actors']
                           if a.get('type', '').lower() not in ('system', 'external')])]
        for bd in bands:
            boxes = []
            for x in mods:
                if (x.get('band') or 'Modules') in (bd['id'], bd.get('name')):
                    ws = [w['id'] for w in use_idx if w.get('module') == x['id']]
                    boxes.append(f'<div class="box"><b>{E(x["id"])}</b> {E(x["name"])}<small>{" ".join(wf_link(i) for i in ws)}</small></div>')
            cols.append((bd.get('name', bd['id']), boxes))
        ext = [a for a in st['actors'] if a.get('type', '').lower() in ('system', 'external')]
        if ext or st.get('external_systems'):
            names = {x['system'] for x in st.get('external_systems', [])}
            cols.append(('External systems', [f'<div class="box">{E(a["name"])}</div>' for a in ext if a['name'] not in names] +
                         [f'<div class="box">{E(x["system"])}<small>{E(x.get("direction", ""))}</small></div>' for x in st.get('external_systems', [])]))
        b.append(f'<h2 id="map">How the modules work together</h2><div class="map" style="grid-template-columns:repeat({len(cols)},1fr)">'
                 + ''.join(f'<div class="col"><b>{E(t)}</b>{"".join(v) or "<i>-</i>"}</div>' for t, v in cols) + '</div>')
    integ = [w for w in wf if w.get('kind') == 'integration']
    if integ:
        nav.append(('Integration workflows', '#integration'))
        b.append('<h2 id="integration">Integration workflows</h2><table><tr><th>ID</th><th>Workflow</th><th>Description</th>'
                 '<th>Module</th><th>Status</th></tr>' + ''.join(
                     f'<tr><td>{wf_link(w["id"])}</td><td>{E(w["title"])}</td><td>{E(w.get("description", ""))}</td>'
                     f'<td>{E(w.get("module", ""))}</td><td>{chip(m, w)}</td></tr>' for w in integ) + '</table>')
    if ibw: nav.append(('Business workflows', None))
    for w in ibw:
        nav.append((f'{w["id"]} · {w["title"]}', f'#{w["id"]}'))
        b.append(f'<h2 id="{E(w["id"])}">{E(w["id"])} · {E(w["title"])}</h2><p class="meta">{chip(m, w)} Uses {", ".join(wf_link(x) for x in w.get("uses", []))}</p>')
        b.append('<div class="card">')
        if w.get('scenario') or w.get('description'): b.append(f'<p><b>Scenario.</b> {E(w.get("scenario") or w.get("description"))}</p>')
        b.append('<div class="grid4">' + ''.join(f'<div><b>{t}</b>{E(v)}</div>' for t, v in
                 (('Trigger', w.get('trigger', '-')), ('Actors', an(w) or '-'), ('Preconditions', w.get('preconditions', '-')),
                  ('Outcome', w.get('outcome', '-')))) + '</div>')
        b.append(swimlane(w)); b.append(screens_line(m, w))
        for n_ in w.get('notes', []): b.append(f'<p class="note">{E(n_)}</p>')
        if w.get('main_path'): b.append('<h3>Main path</h3><ol>' + ''.join(f'<li>{E(x)}</li>' for x in w['main_path']) + '</ol>')
        if w.get('alternatives'):
            b.append('<h3>What can go wrong / alternative paths</h3><ul>' +
                     ''.join(f'<li>{E(a["text"])}{" (" + wf_link(a["ref"]) + ")" if a.get("ref") else ""}</li>' for a in w['alternatives']) + '</ul>')
        sl = sources_line(m, w)
        if sl: b.append(f'<p class="src">{E(sl)}</p>')
        b.append('</div>')
    if ibw and use_idx:
        nav.append(('Coverage', '#coverage'))
        b.append('<h2 id="coverage">Coverage - scenarios x workflows</h2><p class="note">● = the module workflow is part of the integrated '
                 'workflow. A module workflow used by no scenario is shown in amber.</p><table><tr><th>ID</th><th>Integrated workflow</th>'
                 + ''.join(f'<th>{wf_link(u["id"])}</th>' for u in use_idx) + '</tr>')
        for w in ibw:
            b.append(f'<tr><td>{E(w["id"])}</td><td>{E(w["title"])}</td>' + ''.join(
                f'<td class="c">{"●" if u["id"] in w.get("uses", []) else ""}</td>' for u in use_idx) + '</tr>')
        cnt = [sum(1 for w in ibw if u['id'] in w.get('uses', [])) for u in use_idx]
        b.append('<tr><td></td><td><b>Scenarios using it</b></td>' + ''.join(
            f'<td class="c" style="{"color:#A35C00;font-weight:bold" if c == 0 else ""}">{c}</td>' for c in cnt) + '</tr></table>')
    if st.get('external_systems'):
        nav.append(('External systems', '#systems'))
        b.append('<h2 id="systems">External systems by scenario</h2><table><tr><th>System</th><th>Direction</th><th>Module workflows</th>'
                 '<th>Integrated workflows</th><th>Dependency</th></tr>' + ''.join(
                     f'<tr><td>{E(x.get("system", ""))}</td><td>{E(x.get("direction", ""))}</td><td>{", ".join(wf_link(i) for i in x.get("workflows", []))}</td>'
                     f'<td>{E(", ".join(x.get("integrated", [])))}</td><td>{E(x.get("dependency", ""))}</td></tr>' for x in st['external_systems']) + '</table>')
    if use_idx:
        nav.append(('Module workflows index', '#index'))
        b.append('<h2 id="index">Module workflows</h2><table><tr><th>ID</th><th>Workflow</th><th>Status</th><th>Actor</th><th>Module</th><th>Page</th></tr>'
                 + ''.join(f'<tr><td>{wf_link(w["id"])}</td><td>{E(w["title"])}</td><td>{chip(m, w)}</td><td>{E(an(w))}</td><td>{E(w.get("module", ""))}</td>'
                           f'<td><a href="{E(page_of(w))}">{E(page_of(w))}</a></td></tr>' for w in use_idx) + '</table>')
    glossary = glossary_html(m)
    if glossary: nav.append(('Glossary and codes', '#terms')); b.append(glossary)
    intro = st.get('workflow_intro') or ('Start with the integrated workflows at a glance, then the module map, then each integrated business '
                                         'workflow - trigger, actors, preconditions, the main path, what can go wrong and the outcome - drawn as '
                                         'one swimlane across the module workflows it uses. Click a W-number to open the detailed workflow.')
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page(m, f'{m.meta["project"]} - business workflows', f'{m.meta["project"]} · business workflows',
                     st.get('workflow_heading') or 'How users, modules and systems work together', intro, nav, ''.join(b), links))
    written.append('index.html')

    # ---------------- module pages
    for mid, fname in pages.items():
        x = next((y for y in mods if y['id'] == mid), {'id': '', 'name': 'Other workflows', 'purpose': ''})
        ws = [w for w in use if (w.get('module') or '') == mid or (not mid and w in orphan)]
        b, nav = [], [('Start', None), ('Traceability at a glance', '#trace')]
        feats = {f['id']: f['name'] for f in st['features']}
        feats.update({fam: sec['title'] for sec in m.d['sections'] for fam in sec.get('fr_ids', [])})
        b.append('<h2 id="trace">Traceability at a glance</h2><table><tr><th>ID</th><th>Workflow</th><th>Type</th><th>Status</th><th>Actor</th>'
                 '<th>Features</th><th>Requirements</th></tr>' + ''.join(
                     f'<tr><td><a href="#{E(w["id"])}">{E(w["id"])}</a></td><td>{E(w["title"])}</td>'
                     f'<td>{"Integration" if w.get("kind") == "integration" else "Use case"}</td><td>{chip(m, w)}</td><td>{E(an(w))}</td>'
                     f'<td>{E(", ".join(w.get("features", [])))}</td><td>{E(", ".join(w.get("fr_ids", [])) or "-")}</td></tr>' for w in ws) + '</table>')
        nav.append(('Workflows', None))
        for w in ws:
            nav.append((f'{w["id"]} · {w["title"]}', f'#{w["id"]}'))
            b.extend(wblock(w, feats))
        others = [f'<a href="{E(v)}">{E(t)}</a>' for t, v in links if v != fname]
        b.append(f'<h2>Other workflows (not on this page)</h2><p>{" · ".join(others)}</p>')
        g = glossary_html(m)
        if g: nav.append(('Glossary and codes', '#terms')); b.append(g)
        with open(os.path.join(out_dir, fname), 'w', encoding='utf-8') as f:
            f.write(page(m, f'{x["name"]} - workflows', f'{m.meta["project"]} · {x["id"]} {x["name"]}'.strip(),
                         f'{x["id"]} · {x["name"]} - workflows' if x['id'] else 'Other workflows',
                         x.get('purpose') or 'The workflows of this module.', nav, ''.join(b), links))
        written.append(fname)
    # ---------------- v2.2: one page per information architecture (IA): its workflows in menu order, each step naming an IA screen
    import render_wireframes as rw
    for g in iag:
        mine = [w for w in iaw_all if w['ia_group'] == g['id']]
        v = next((x for x in m.visuals('ia') if x['id'] == g.get('visual')), None)
        feats = {f['id']: f['name'] for f in st['features']}
        feats.update({fam: sec['title'] for sec in m.d['sections'] for fam in sec.get('fr_ids', [])})
        b, nav = [], [('Start', None), ('Traceability at a glance', '#trace')]
        b.append('<h2 id="trace">Traceability at a glance</h2><table><tr><th>ID</th><th>Workflow</th><th>Relation</th><th>Status</th><th>Actor</th>'
                 '<th>Screens (wireframes)</th><th>Requirements</th></tr>' + ''.join(
                     f'<tr><td><a href="#{E(w["id"])}">{E(w["id"])}</a></td><td>{E(w["title"])}</td><td>{E(w.get("relation", "-"))}</td><td>{chip(m, w)}</td><td>{E(an(w))}</td>'
                     f'<td>{E(w.get("screens", "-"))}</td><td>{E(", ".join(w.get("fr_ids", [])) or "-")}</td></tr>' for w in mine) + '</table>')
        if g.get('shared'):
            b.append('<h3>Shared with another information architecture</h3><table><tr><th>ID</th><th>Workflow</th><th>Screens</th><th>Owned by</th></tr>' + ''.join(
                f'<tr><td>{E(x["id"])}</td><td>{E(x["title"])}</td><td>{E(x.get("screens", "-"))}</td><td><a href="{E(x.get("page") or "#")}">{E(x["see"])}</a></td></tr>' for x in g['shared']) + '</table>')
        nav.append(('Workflows', None))
        for w in mine:
            nav.append((f'{w["id"]} · {w["title"]}', f'#{w["id"]}'))
            b.extend(wblock(w, feats))
        others = [f'<a href="{E(h)}">{E(t)}</a>' for t, h in links if h != gfile[g['id']]]
        b.append(f'<h2>Other workflows (not on this page)</h2><p>{" · ".join(others)}</p>')
        gl = glossary_html(m)
        if gl: nav.append(('Glossary and codes', '#terms')); b.append(gl)
        wfi = f"../wireframes/{rw.ia_index_name(v)}" if v else ''
        intro = (g.get('intro') or (v or {}).get('overview') or 'The workflows of this role.') + \
                (' The screens of this role are listed, in menu order, on its wireframe index.' if v else '')
        with open(os.path.join(out_dir, gfile[g['id']]), 'w', encoding='utf-8') as f:
            f.write(page(m, f'{g["title"]} - workflows', f'{m.meta["project"]} · {g["title"]}', f'{g["title"]} - workflows', intro, nav, ''.join(b),
                         links + ([('Wireframe index of this IA', wfi)] if wfi else [])))
        written.append(gfile[g['id']])
    m.save()
    return written


def glossary_html(m):
    defs, codes = m.d.get('definitions', []), m.d['structure'].get('codes', [])
    if not defs and not codes: return ''
    out = '<h2 id="terms">Glossary and codes</h2>'
    if defs:
        out += '<table><tr><th style="width:24%">Term</th><th>Meaning</th></tr>' + ''.join(
            f'<tr><td>{E(d["term"])}</td><td>{E(d["meaning"])}</td></tr>' for d in defs) + '</table>'
    if codes:
        out += '<h3>Codes used in the diagrams</h3><table><tr><th style="width:12%">Code</th><th style="width:16%">Kind</th><th>Meaning</th></tr>' + ''.join(
            f'<tr><td>{E(c["code"])}</td><td>{E(c.get("kind", ""))}</td><td>{E(c["meaning"])}</td></tr>' for c in codes) + '</table>'
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('out_dir', nargs='?')
    ap.add_argument('--scaffold', help='W6,W7 or all: write draft swimlanes (see swimlanes.py) instead of rendering')
    ap.add_argument('--out', default='swimlanes.draft.json')
    a = ap.parse_args()
    if a.scaffold:
        import json
        from swimlanes import scaffold
        mm = Master.load(a.master)
        ids = [w['id'] for w in mm.d['structure']['workflows']] if a.scaffold == 'all' else a.scaffold.split(',')
        open(a.out, 'w', encoding='utf-8').write(json.dumps([scaffold(mm, x) for x in ids], indent=1, ensure_ascii=False))
        print(f'{len(ids)} draft swimlane(s) written to {a.out} - edit, then: python3 swimlanes.py apply <master> {a.out}')
        sys.exit(0)
    print('wrote', render(a.master, a.out_dir))
