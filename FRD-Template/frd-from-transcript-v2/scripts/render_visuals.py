"""
render_visuals.py - System Overview and Information Architecture diagrams (v1.7).

    python3 render_visuals.py <master.json> <out_dir> [--png] [--only V01,V02]
    python3 render_visuals.py <master.json> --scaffold-ia A1 [--out ia_A1.json]

Reads structure.visuals from the master and writes, into <out_dir> (normally <frd folder>/visuals):
    index.html                    every diagram at a glance, grouped as in the FRD
    <page>.html                   one page per diagram: zoomable SVG, notes, FRD references
    <page>.svg  (+ <page>.png)    the diagram itself (PNG needs --png; uses Playwright)

Four kinds, all drawn from data in the master (no coordinates by hand - a fixed grid, so diagrams
do not move between runs):
    concept     how the key entities, formulas and rules connect (columns, flows, numbered notes)
    ecosystem   who takes part and how they interact (zones, parties, numbered interactions)
    statechart  UML state machine of a business object (states, composites, pseudostates, transitions)
    ia          information architecture of one login role (Login > Dashboard > menus > screens + FRD refs)
The spec shape of each kind is documented in reference/visuals.md.

--scaffold-ia drafts an IA spec for an actor from the modules, screens and FR families of the master;
every screen starts as "Assumed - confirm". Review it, edit it, then store it with
m.add_item('visuals', {..., 'kind': 'ia', 'role': 'A1', 'spec': <json>}).
"""
import os, sys, json, html, re, textwrap, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frd_model import Master
import web_theme as wt

E = lambda t: html.escape(str(t), quote=False)
FONT = 'Inter, Segoe UI, Arial, sans-serif'
NAVY, GREY, AMBER, BLUE = '#1B3A5C', '#555555', '#A35C00', '#1F5FBF'
TONES = {  # fill, stroke
    'normal': ('#EEF3FA', '#2E6DA4'), 'good': ('#EEF7EE', '#2E7D32'), 'warn': ('#FFF4E5', '#C77700'),
    'bad': ('#FFF6F6', '#C0392B'), 'neutral': ('#F4F4F4', '#777777'), 'wait': ('#F4EEF9', '#6B4C9A'),
    'key': ('#FFF1DC', '#D9A35B'), 'result': ('#E4ECF7', '#2E5C8A'), 'formula': ('#E4ECF7', '#2E5C8A'),
    'dashed': ('#FFFFFF', '#888888'), 'example': ('#FFFBEA', '#B08900'),
    # ecosystem zone colours (by role in the ecosystem, not by project)
    'demand': ('#FFF8EC', '#C77700'), 'client': ('#F8F5FC', '#6B4C9A'), 'operator': ('#F2F6FB', '#2E6DA4'),
    'platform': ('#FFF4E5', '#C77700'), 'channel': ('#F4F4F4', '#777777'), 'external': ('#EEF7EE', '#2E7D32'),
}
FLOW_COL = {'info': '#33475b', 'goods': '#2E7D32', 'money': '#A35C00', 'feedback': '#2E7D32', 'control': '#2E6DA4'}
ASSUMED = ('assumed', 'reference', 'indicative', 'depends', 'analyst')


# ---- clickable references (v1.10): Section / FR / OI / W-numbers in a diagram open the FRD or the workflow page
LINKS = {}
TOKEN = re.compile(r'(Sections? )(\d+(?:\.\d+)*)|\b(FR-\d{3}(?:\.\d+)?)|(?<![\w.-])(\d{3}\.\d+)\b|\b(OI-\d{3})\b|\b(IBW\d+|W\d+|M\d{3}|WF-\d{2,})\b')


def set_links(m, frd_href):
    """frd_href: the FRD html as seen from the diagram pages (e.g. '../Project_FRD-v1.0.html'); '' turns links off."""
    LINKS.clear()
    if not frd_href: return
    from render_docx import toc_entries
    sec = {}
    for lvl, t in toc_entries(m):
        lab = t.split(' ')[0].rstrip('.')
        if re.fullmatch(r'\d+(\.\d+)*', lab): sec.setdefault(lab, 's-' + ''.join(ch if ch.isalnum() else '-' for ch in t.lower()).strip('-')[:60])
    frs = {r['id'] for s in m.d['sections'] for r in s.get('requirements', [])}
    fam = {f: m.section_label(s) for s in m.d['sections'] for f in s.get('fr_ids', [])}
    st = m.d.get('structure') or {}
    pages = (st.get('workflow_pages') or {}).get('pages', {})
    wf = {}
    for w in st.get('workflows', []):
        pg = 'index.html' if w.get('kind') == 'integrated' else pages.get(w.get('module') or '', pages.get('', ''))
        if pg: wf[w['id']] = f'../workflows/{pg}#{w["id"]}'
    oi = sec.get(str(m.open_issues_no()))
    if m.module_layout():
        for x in st.get('modules', []): wf[x['id']] = f"{frd_href}#{sec.get(str(m.module_no(x['id'])), '')}"
    wfr = {}
    if st.get('wireframes'):                                          # v1.14: wireframe pages
        import render_wireframes as rw
        for w_ in st['wireframes']: wfr[w_['id']] = rw.page_url(m, w_, frm='visuals')
    LINKS.update(frd=frd_href, sec=sec, frs=frs, fam=fam, wf=wf, oi=oi, wfr=wfr)


def ref_href(tok):
    if not LINKS: return None
    f = LINKS['frd']
    if tok.startswith('FR-'):
        if tok in LINKS['frs']: return f'{f}#{tok}'
        lab = LINKS['fam'].get(tok[:6])
        return f"{f}#{LINKS['sec'][lab]}" if lab in LINKS['sec'] else None
    if tok.startswith('OI-'): return f"{f}#{LINKS['oi']}" if LINKS['oi'] else None
    if tok.startswith('WF-'): return LINKS.get('wfr', {}).get(tok)
    if tok[0] in 'WIM': return LINKS['wf'].get(tok)
    if tok in LINKS['sec']: return f"{f}#{LINKS['sec'][tok]}"
    return None


def linkify(s):
    """Escape a diagram text and turn each FRD reference in it into an SVG link."""
    s = str(s)
    if not LINKS: return E(s)
    out, i = [], 0
    for mt in TOKEN.finditer(s):
        if mt.group(2): tok, start = mt.group(2), mt.start(2)
        elif mt.group(4): tok, start = 'FR-' + mt.group(4), mt.start(4)
        else: tok = next(g for g in mt.groups()[2:] if g); start = mt.start()
        href = ref_href(tok)
        if not href: continue
        shown = s[start:mt.end()]
        out.append(E(s[i:start]))
        out.append(f'<a href="{E(href)}"><tspan text-decoration="underline">{E(shown)}</tspan></a>')
        i = mt.end()
    out.append(E(s[i:]))
    return ''.join(out)


def screen_workflows(m, name):
    """Workflows whose swimlane steps name this IA screen: ['W6 Generate scheduled orders', ...]."""
    n = name.lower(); out = []
    for w in (m.d.get('structure') or {}).get('workflows', []):
        if any(n in (s_.get('refs') or '').lower() for s_ in w.get('steps', [])):
            out.append(f"{w['id']} {w['title']}")
    return out


def tone(t):
    if isinstance(t, str) and t.startswith('#'): return ('#FFFFFF', t)
    return TONES.get(t or 'normal', TONES['normal'])


def wrap(s, chars):
    return textwrap.wrap(str(s), max(8, int(chars)), break_long_words=False) or ['']


def chars_for(width, size):
    return (width) / (size * 0.53)


class Canvas:
    """Three layers so arrows pass under boxes and badges sit on top."""
    def __init__(self):
        self.under, self.mid, self.top = [], [], []
        self.markers = set()

    def text(self, x, y, s, size=13, color='#222', weight='normal', anchor='start', italic=False, layer='mid', halo=None):
        st = ' font-style="italic"' if italic else ''
        h = f' style="paint-order:stroke" stroke="{halo}" stroke-width="5" stroke-linejoin="round"' if halo else ''
        getattr(self, layer).append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" font-weight="{weight}" '
                                    f'text-anchor="{anchor}"{st}{h}>{linkify(s)}</text>')

    def rect(self, x, y, w, h, fill, stroke='none', rx=10, sw=1.6, dashed=False, layer='mid'):
        da = ' stroke-dasharray="7 5"' if dashed else ''
        getattr(self, layer).append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
                                    f'stroke="{stroke}" stroke-width="{sw}"{da}/>')

    def path(self, d, color='#33475b', width=1.9, dashed=False, arrow=True, both=False, layer='under', fill='none', cap='round'):
        mid = 'm' + color[1:]
        self.markers.add(color)
        da = ' stroke-dasharray="7 5"' if dashed else ''
        me = f' marker-end="url(#{mid})"' if arrow else ''
        ms = f' marker-start="url(#{mid})"' if both else ''
        getattr(self, layer).append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}"{da}{me}{ms} '
                                    f'stroke-linecap="{cap}" stroke-linejoin="round"/>')

    def raw(self, s, layer='mid'):
        getattr(self, layer).append(s)

    def badge(self, x, y, n, color=AMBER, r=12):
        self.top.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>')
        self.text(x, y + 4.5, str(n), 12.5 if len(str(n)) < 3 else 10.5, '#fff', 'bold', 'middle', layer='top')

    def svg(self, w, h, title=''):
        defs = ''.join(f'<marker id="m{c[1:]}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" '
                       f'orient="auto-start-reverse"><path d="M1,1 L11,6 L1,11 Z" fill="{c}"/></marker>' for c in sorted(self.markers))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" '
                f'font-family="{FONT}"><title>{E(title)}</title><defs>{defs}</defs><rect width="{w:.0f}" height="{h:.0f}" fill="#fff"/>'
                + '\n'.join(self.under + self.mid + self.top) + '</svg>')


def header(c, title, subtitle, W):
    c.text(40, 52, title, 28, NAVY, 'bold')
    y = 82
    for l in wrap(subtitle, chars_for(W - 80, 14.5)):
        c.text(40, y, l, 14.5, GREY); y += 20
    return y + 10


def notes_panel(c, x, y, w, notes, cols=2, title='Notes', color=AMBER):
    """notes: [(n, heading, text, colour?)] - returns the bottom y."""
    if not notes: return y
    colw = (w - 40) / cols
    rows = (len(notes) + cols - 1) // cols
    blocks = []
    for n, head, txt, *col in notes:
        lines = wrap(txt, chars_for(colw - 50, 12.6))
        blocks.append((n, head, lines, col[0] if col else color))
    hs = [26 + (18 if b[1] else 0) + len(b[2]) * 17 for b in blocks]
    col_h = [sum(hs[k * rows:(k + 1) * rows]) for k in range(cols)]
    H = 56 + max(col_h) + 10
    c.rect(x, y, w, H, '#FBFBF7', '#DDDDDD', 14)
    c.text(x + 20, y + 32, title, 16.5, NAVY, 'bold')
    for k in range(cols):
        yy = y + 56
        for i in range(k * rows, min(len(blocks), (k + 1) * rows)):
            n, head, lines, colr = blocks[i]
            bx = x + 20 + k * colw
            c.badge(bx + 12, yy + 4, n, colr)
            ty = yy + 9
            if head:
                c.text(bx + 34, ty, head, 13.4, NAVY, 'bold'); ty += 18
            for l in lines:
                c.text(bx + 34, ty, l, 12.6, '#333'); ty += 17
            yy += hs[i]
    return y + H


def legend_row(c, x, y, items):
    """items: [(kind, label)] kind in box:<tone> | line:<colour> | dline:<colour> | badge"""
    for kind, label in items:
        if kind.startswith('box:'):
            f, s = tone(kind[4:]); c.rect(x, y - 12, 30, 18, f, s, 5, dashed=kind[4:] == 'dashed')
        elif kind.startswith('line:') or kind.startswith('dline:'):
            col = kind.split(':')[1]; c.path(f'M{x},{y - 3} H{x + 30}', col, dashed=kind.startswith('dline'), layer='mid')
        elif kind == 'badge':
            c.badge(x + 12, y - 3, 1)
        elif kind.startswith('tag:'):
            t = kind[4:]; tw = len(t) * 7 + 16
            c.rect(x, y - 12, tw, 18, '#FFFFFF', '#B9AFCF', 5, 1); c.text(x + tw / 2, y + 1, t, 10.5, '#6b5a8a', 'bold', 'middle'); x += tw - 30
        c.text(x + 40, y + 2, label, 12.6, '#333')
        x += 40 + len(label) * 6.9 + 34
    return x


def box_lines(c, x, y, w, title, lines, tn, dashed=False, ts=14.5, tag='', tag_col=None):
    f, s = tone(tn)
    dark = False                      # v1.12: pastel fills everywhere, dark text
    h = box_height(w, title, lines, ts)
    c.rect(x, y, w, h, f, s, 10, 2, dashed or tn == 'dashed')
    tc = '#fff' if dark else NAVY
    ty = y + 23
    for l in wrap(title, chars_for(w - 24, ts)):
        c.text(x + 12, ty, l, ts, tc, 'bold'); ty += ts + 4
    if tag: c.text(x + w - 10, y + 20, tag, 11, tag_col or s, 'bold', 'end')
    ty += 2
    for l in lines:
        for ll in wrap(l, chars_for(w - 24, 12.4)):
            c.text(x + 12, ty, ll, 12.4, '#fff' if dark else '#2b2b2b'); ty += 16
    return h


def box_height(w, title, lines, ts=14.5):
    n_t = len(wrap(title, chars_for(w - 24, ts)))
    n_l = sum(len(wrap(l, chars_for(w - 24, 12.4))) for l in lines)
    return 16 + n_t * (ts + 4) + (6 + n_l * 16 if lines else 0) + 10


# =================================================================== concept infographic
def render_concept(v, m):
    sp = v.get('spec') or {}
    cols = sp.get('columns', [])
    W = sp.get('width') or max(1500, 300 * len(cols) + 200)
    c = Canvas()
    y0 = header(c, v['title'], v.get('purpose', ''), W)
    GUT = 80
    n = max(1, len(cols))
    colw = (W - 80 - GUT * (n - 1)) / n
    pos = {}
    top = y0 + 50
    bottoms = []
    for i, col in enumerate(cols):
        x = 40 + i * (colw + GUT)
        f, s = tone(col.get('tone', 'normal'))
        c.rect(x, y0, colw, 36, f, s, 8, 1.6)
        c.text(x + colw / 2, y0 + 24, f"{i + 1}. {col.get('title', '')}", 15, NAVY, 'bold', 'middle')
        y = top
        for it in col.get('items', []):
            h = box_lines(c, x, y, colw, it.get('title', ''), it.get('lines', []), it.get('style', 'normal'),
                          tag=it.get('tag', ''))
            pos[it['id']] = (x, y, colw, h, i)
            y += h + 26
        bottoms.append(y)
    bottom = max(bottoms or [top])
    # flows (under the boxes)
    used = {}
    for k, fl in enumerate(sp.get('flows', [])):
        if fl['from'] not in pos or fl['to'] not in pos: continue
        x1, y1, w1, h1, c1 = pos[fl['from']]; x2, y2, w2, h2, c2 = pos[fl['to']]
        col = FLOW_COL.get(fl.get('kind', 'info'), fl.get('kind', '#33475b'))
        if c1 == c2:
            ax = x1 + w1 * (0.3 + 0.1 * (used.get(('v', c1), 0) % 4)); used[('v', c1)] = used.get(('v', c1), 0) + 1
            if y2 > y1: d = f'M{ax},{y1 + h1} V{y2 - 2}'
            else: d = f'M{ax},{y1} V{y2 + h2 + 2}'
        else:
            fwd = c2 > c1
            sx = x1 + w1 if fwd else x1; tx = x2 - 2 if fwd else x2 + w2 + 2
            key = (min(c1, c2), max(c1, c2)); slot = used.get(key, 0); used[key] = slot + 1
            sy = y1 + min(h1 - 12, 22 + 8 * (slot % 3)); ty = y2 + min(h2 / 2, 26)
            if abs(c2 - c1) == 1:
                gx = (sx + tx) / 2 + ((slot % 5) - 2) * 9
                d = f'M{sx},{sy} H{gx} V{ty} H{tx}'
            else:  # skip columns: run along the top channel
                ch = top - 14 - 7 * (slot % 4)
                g1 = sx + (GUT / 2 if fwd else -GUT / 2); g2 = tx - (GUT / 2 if fwd else -GUT / 2)
                d = f'M{sx},{sy} H{g1} V{ch} H{g2} V{ty} H{tx}'
        c.path(d, col, dashed=fl.get('dashed', False))
        if fl.get('label'):
            mx = (x1 + w1 + x2) / 2 if c1 != c2 else x1 + w1 * 0.35 + 8
            my = (y1 + y2 + h2 / 2) / 2 if c1 != c2 else (y1 + h1 + y2) / 2
            c.text(mx, my - 6, fl['label'], 11.6, col, anchor='middle', layer='top', halo='#fff')
    lp = sp.get('loop')
    if lp and lp.get('from') in pos and lp.get('to') in pos:
        x1, y1, w1, h1, _ = pos[lp['from']]; x2, y2, w2, h2, _ = pos[lp['to']]
        ly = bottom + 20
        c.path(f'M{x1 + w1 / 2},{y1 + h1} V{ly} H{x2 + w2 / 2} V{y2 + h2 + 2}', FLOW_COL['feedback'], 2.4, dashed=True)
        c.text((x1 + x2 + w1 / 2 + w2 / 2) / 2, ly + 20, lp.get('label', ''), 13, FLOW_COL['feedback'], 'bold', 'middle', layer='top', halo='#fff')
        bottom = ly + 40
    for nt in sp.get('notes', []):
        if nt.get('on') in pos:
            x, y, w, h, _ = pos[nt['on']]
            c.badge(x + w - 4, y + 2, nt['n'])
    y = bottom + 26
    legend_row(c, 40, y, sp.get('legend') or [('box:normal', 'building block'), ('box:key', 'key quantity'),
                                                         ('box:formula', 'formula / result'), ('box:dashed', 'to be confirmed'),
                                                         ('line:#33475b', 'feeds into'), ('dline:#2E7D32', 'feedback loop'),
                                                         ('badge', 'numbered note below')])
    y += 30
    y = notes_panel(c, 30, y, W - 60, [(nt['n'], nt.get('title', ''), nt['text']) for nt in sp.get('notes', [])], cols=2,
                    title='What the numbers mean')
    return c.svg(W, y + 30, v['title']), W, y + 30


# =================================================================== ecosystem
SLOTS = {'top-left': (0, 0), 'top': (1, 0), 'top-right': (2, 0), 'left': (0, 1), 'center': (1, 1), 'right': (2, 1),
         'bottom-left': (0, 2), 'bottom': (1, 2), 'bottom-right': (2, 2)}


def render_ecosystem(v, m):
    sp = v.get('spec') or {}
    W = sp.get('width') or 1900
    colw = sp.get('col_widths') or [440, 720, 420]
    GUT = (W - 80 - sum(colw)) / 2
    c = Canvas()
    y0 = header(c, v['title'], v.get('purpose', ''), W)
    xs = [40, 40 + colw[0] + GUT, 40 + colw[0] + colw[1] + 2 * GUT]
    # measure zones
    zones = sp.get('zones', [])
    meas = {}
    for z in zones:
        cx, ry = SLOTS[z.get('slot', 'center')]
        zw = colw[cx] if not z.get('span') else sum(colw[cx:cx + z['span']]) + GUT * (z['span'] - 1)
        ps = z.get('parties', [])
        if z.get('layout') == 'row' and ps:
            pw = (zw - 30 - 14 * (len(ps) - 1)) / len(ps)
            ph = max(box_height(pw, p['title'], p.get('lines', []), 14) for p in ps)
            zh = 44 + ph + 16
        else:
            pw = zw - 30
            zh = 44 + sum(box_height(pw, p['title'], p.get('lines', []), 14) + 14 for p in ps) + 6
        if not ps: zh = 44 + box_height(zw - 30, '', z.get('lines', []), 14)
        meas[z['id']] = (cx, ry, zw, zh, pw)
    row_h = [0, 0, 0]
    for z in zones:
        cx, ry, zw, zh, pw = meas[z['id']]
        row_h[ry] = max(row_h[ry], zh)
    VG = 90
    row_y = [y0 + 10, y0 + 10 + row_h[0] + (VG if row_h[0] else 0)]
    row_y.append(row_y[1] + row_h[1] + (VG if row_h[1] else 0))
    pos, cell, zone_of, rowp = {}, {}, {}, set()
    for z in zones:
        cx, ry, zw, zh, pw = meas[z['id']]
        x, y = xs[cx], row_y[ry]
        f, s = tone(z.get('tone', 'operator'))
        c.rect(x, y, zw, zh, f, s, 16, 2.2, z.get('dashed', False), layer='under')
        c.text(x + 16, y + 28, z.get('title', ''), 15, s, 'bold', halo=f, layer='top')
        pos[z['id']] = (x, y, zw, zh); cell[z['id']] = (cx, ry)
        ps = z.get('parties', [])
        if not ps:
            yy = y + 52
            for l in z.get('lines', []):
                c.text(x + 16, yy, l, 12.6, '#333'); yy += 17
        py = y + 44
        for j, p in enumerate(ps):
            if z.get('layout') == 'row':
                px = x + 15 + j * (pw + 14); ph = zh - 60
                c.rect(px, py, pw, ph, '#fff', s, 10, 1.8, p.get('dashed', False))
                ty = py + 22
                for l in wrap(p['title'], chars_for(pw - 20, 14)):
                    c.text(px + 10, ty, l, 14, NAVY, 'bold'); ty += 18
                for l in p.get('lines', []):
                    for ll in wrap(l, chars_for(pw - 20, 12.4)):
                        c.text(px + 10, ty, ll, 12.4, '#2b2b2b'); ty += 16
                pos[p['id']] = (px, py, pw, ph); cell[p['id']] = (cx, ry); zone_of[p['id']] = z['id']; rowp.add(p['id'])
            else:
                px = x + 15
                h = box_height(pw, p['title'], p.get('lines', []), 14)
                c.rect(px, py, pw, h, '#fff', s, 10, 1.8, p.get('dashed', False))
                ty = py + 22
                for l in wrap(p['title'], chars_for(pw - 24, 14)):
                    c.text(px + 12, ty, l, 14, NAVY, 'bold'); ty += 18
                if p.get('tag'): c.text(px + pw - 10, py + 20, p['tag'], 11, s, 'bold', 'end')
                ty += 2
                for l in p.get('lines', []):
                    for ll in wrap(l, chars_for(pw - 24, 12.4)):
                        c.text(px + 12, ty, ll, 12.4, '#2b2b2b'); ty += 16
                pos[p['id']] = (px, py, pw, h); cell[p['id']] = (cx, ry); zone_of[p['id']] = z['id']
                py += h + 14
    H_diag = max(pos[z['id']][1] + pos[z['id']][3] for z in zones) if zones else y0
    # interactions
    ports = {}

    def side_point(bid, side, k, n):
        x, y, w, h = pos[bid]
        t = (k + 1) / (n + 1)
        return {'r': (x + w, y + h * t), 'l': (x, y + h * t), 'b': (x + w * t, y + h), 't': (x + w * t, y)}[side]

    occupied = {(meas[z['id']][0], meas[z['id']][1]) for z in zones}
    gut_x = lambda i: xs[i] + colw[i] + GUT / 2                       # vertical gutter right of column i
    bottom_mid = row_y[1] + row_h[1]
    chan = {'top': row_y[1] - VG / 2, 'bottom': bottom_mid + (VG / 2 if row_h[2] else 45)}
    plan = []
    for it in sp.get('interactions', []):
        a, b = it['from'], it['to']
        if a not in pos or b not in pos: continue
        (ca, ra), (cb, rb) = cell[a], cell[b]
        ax, ay, aw, ah = pos[a]; bx, by, bw, bh = pos[b]
        if (ca, ra) == (cb, rb) or (ca == cb and abs(ra - rb) == 1) or (ca == cb and (ca, 1) not in occupied):
            mode = 'vert'; s1, s2 = ('b', 't') if by >= ay + ah else ('t', 'b')
        elif ca == cb:                                                 # same column, a zone in between: go round it
            mode = 'side'; s1 = s2 = 'r' if ca < 2 else 'l'
        elif abs(ca - cb) == 1:
            mode = 'gutter'; s1, s2 = ('r', 'l') if cb > ca else ('l', 'r')
        else:
            mode = 'channel'; s1, s2 = ('r', 'l') if cb > ca else ('l', 'r')
        if mode in ('gutter', 'channel'):                              # parties side by side leave by top / bottom
            if a in rowp: s1 = 't' if rb < ra else 'b'
            if b in rowp: s2 = 't' if ra < rb else 'b'
        if it.get('sides'): s1, s2 = it['sides']
        plan.append((it, s1, s2, mode))
        ports.setdefault((a, s1), []).append(it['n']); ports.setdefault((b, s2), []).append(it['n'])
    lanes = {}

    def lane(key, step):
        k = lanes.get(key, 0); lanes[key] = k + 1
        return (k % 2 * 2 - 1) * ((k + 1) // 2) * step

    deepest = H_diag
    placed = []
    for it, s1, s2, mode in plan:
        a, b = it['from'], it['to']
        (ca, ra), (cb, rb) = cell[a], cell[b]
        p1 = side_point(a, s1, ports[(a, s1)].index(it['n']), len(ports[(a, s1)]))
        p2 = side_point(b, s2, ports[(b, s2)].index(it['n']), len(ports[(b, s2)]))
        col = FLOW_COL.get(it.get('kind', 'info'), '#33475b')
        if it.get('via'):
            pts = [p1] + [tuple(q) for q in it['via']] + [p2]
        elif mode == 'vert':
            gy = (p1[1] + p2[1]) / 2 + lane(('y', ra, rb, ca), 16)
            pts = [p1, (p1[0], gy), (p2[0], gy), p2]
        elif mode == 'side':
            gx = (gut_x(ca) if s1 == 'r' else xs[ca] - GUT / 2) + lane(('x', ca, s1), 18)
            pts = [p1, (gx, p1[1]), (gx, p2[1]), p2]
        else:
            def out_of(pid, side, pt):                                 # leave a side-by-side party through its zone edge
                if side in 'rl': return [pt]
                zx, zy, zw_, zh_ = pos[zone_of[pid]]
                gy = (zy - 28 if side == 't' else zy + zh_ + 28) + lane(('g', zone_of[pid], side), 12)
                return [pt, (pt[0], gy)]
            head = out_of(a, s1, p1); tail = list(reversed(out_of(b, s2, p2)))
            if mode == 'gutter':
                gx = gut_x(min(ca, cb)) + lane(('x', min(ca, cb)), 22)
                pts = head + [(gx, head[-1][1]), (gx, tail[0][1])] + tail
            else:
                ch = 'top' if max(ra, rb) == 0 else 'bottom'
                cy = chan[ch] + lane(('c', ch), 14)
                g1 = (gut_x(ca) if cb > ca else gut_x(ca - 1)) + lane(('x', min(ca, ca + (1 if cb > ca else -1))), 22)
                g2 = (gut_x(cb - 1) if cb > ca else gut_x(cb)) + lane(('x', min(cb, cb + (-1 if cb > ca else 1))), 22)
                pts = head + [(g1, head[-1][1]), (g1, cy), (g2, cy), (g2, tail[0][1])] + tail
                deepest = max(deepest, cy + 30)
        d = 'M' + ' L'.join(f'{q[0]:.0f},{q[1]:.0f}' for q in pts)
        c.path(d, col, 2.1, dashed=it.get('dashed', False), both=it.get('both', False))
        segs = list(zip(pts, pts[1:]))
        qa, qb = max(segs, key=lambda sg: abs(sg[0][0] - sg[1][0]) + abs(sg[0][1] - sg[1][1]))
        L = max(1.0, abs(qb[0] - qa[0]) + abs(qb[1] - qa[1]))
        t = 0.5
        for k in range(12):                                             # keep badges apart
            mx, my = qa[0] + (qb[0] - qa[0]) * t, qa[1] + (qb[1] - qa[1]) * t
            if all(abs(mx - x) + abs(my - y) > 60 for x, y in placed): break
            t = 0.5 + ((k // 2) + 1) * (45 / L) * (1 if k % 2 == 0 else -1)
            t = min(0.9, max(0.1, t))
        placed.append((mx, my))
        c.badge(mx, my, it['n'], col)
        if it.get('label') and sp.get('labels_on_arrows', True):
            horiz = abs(qa[1] - qb[1]) < 1
            if horiz: c.text(mx, my - 17, it['label'], 11.8, col, anchor='middle', layer='top', halo='#fff')
            else: c.text(mx + 17, my + 4, it['label'], 11.8, col, layer='top', halo='#fff')
    H_diag = deepest
    y = H_diag + 40
    legend_row(c, 40, y, [('line:#33475b', 'information / data'), ('line:#2E7D32', 'goods move'), ('line:#A35C00', 'money / value'),
                          ('box:dashed', 'to be confirmed'), ('badge', 'interaction - explained below')])
    notes = [(it['n'], it.get('label', ''), it.get('text', ''), FLOW_COL.get(it.get('kind', 'info'), '#33475b'))
             for it in sorted(sp.get('interactions', []), key=lambda q: q['n'])]
    y = notes_panel(c, 30, y + 30, W - 60, notes, 2, 'The interactions, in the order they happen')
    return c.svg(W, y + 30, v['title']), W, y + 30


# =================================================================== UML statechart
def render_statechart(v, m):
    sp = v.get('spec') or {}
    CW, RH = (sp.get('grid') or {}).get('col_w', 300), (sp.get('grid') or {}).get('row_h', 210)
    states, pseudo = sp.get('states', []), sp.get('pseudo', [])
    ncol = max([s['col'] for s in states + pseudo] + [0]) + 1
    nrow = max([s['row'] for s in states + pseudo] + [0]) + 1
    W = max(sp.get('width') or 0, 80 + ncol * CW + 150)          # room for self-transitions and labels on the right
    c = Canvas()
    y0 = header(c, v['title'], v.get('purpose', '') or 'Transitions read  event [guard] / effect.', W)
    FX, FY = 40, y0 + 6
    gx0, gy0 = FX + 40, FY + 30
    box = {}
    for s in states:
        acts = s.get('acts', [])
        w = s.get('w') or min(CW - 60, max(CW - 110, 24 + 6.6 * max([len(x) for x in acts] + [len(s['name']) * 1.2])))
        h = s.get('h', 40 + (len(acts) * 16 + 14 if acts else 0) + 6)
        cx = gx0 + s['col'] * CW + CW / 2 + s.get('dx', 0); cy = gy0 + s['row'] * RH + RH / 2 + s.get('dy', 0)
        box[s['id']] = (cx - w / 2, cy - h / 2, w, h)
    for p in pseudo:
        cx = gx0 + p['col'] * CW + CW / 2 + p.get('dx', 0); cy = gy0 + p['row'] * RH + RH / 2 + p.get('dy', 0)
        r = 14 if p['type'] == 'choice' else 12
        box[p['id']] = (cx - r, cy - r, 2 * r, 2 * r)
    # composites behind
    for cp in sp.get('composites', []):
        bs = [box[i] for i in cp['states'] if i in box]
        if not bs: continue
        x1 = min(b[0] for b in bs) - 30; y1 = min(b[1] for b in bs) - 52
        x2 = max(b[0] + b[2] for b in bs) + 30; y2 = max(b[1] + b[3] for b in bs) + 26
        c.rect(x1, y1, x2 - x1, y2 - y1, '#FAFBFD', '#33475b', 20, 2, layer='under')
        tw = len(cp['name']) * 8.6 + 30
        c.raw(f'<path d="M{x1},{y1 + 20} Q{x1},{y1} {x1 + 20},{y1} H{x1 + tw} V{y1 + 28} H{x1} Z" fill="#E7ECF3" stroke="#33475b" stroke-width="2"/>', 'under')
        c.text(x1 + 14, y1 + 20, cp['name'], 14.5, NAVY, 'bold', layer='under')
        box[cp['id']] = (x1, y1, x2 - x1, y2 - y1)
    # transitions (under)
    def anchor_pt(b, side, off=0):
        x, y, w, h = b
        return {'r': (x + w, y + h / 2 + off), 'l': (x, y + h / 2 + off), 't': (x + w / 2 + off, y), 'b': (x + w / 2 + off, y + h)}[side]

    for t in sp.get('transitions', []):
        if t['from'] not in box or t['to'] not in box: continue
        a, b = box[t['from']], box[t['to']]
        col = '#2E7D32' if t.get('kind') == 'dependency' else '#33475b'
        if t['from'] == t['to']:
            side = t.get('self', 'left'); x, y, w, h = a
            if side == 'left': d = f'M{x},{y + h * 0.3} C{x - 70},{y + h * 0.3} {x - 70},{y + h * 0.8} {x + 2},{y + h * 0.8}'; lx, ly, an = x - 76, y + h * 0.55, 'end'
            elif side == 'right': d = f'M{x + w},{y + h * 0.3} C{x + w + 70},{y + h * 0.3} {x + w + 70},{y + h * 0.8} {x + w - 2},{y + h * 0.8}'; lx, ly, an = x + w + 76, y + h * 0.55, 'start'
            else: d = f'M{x + w * 0.3},{y + h} C{x + w * 0.3},{y + h + 60} {x + w * 0.7},{y + h + 60} {x + w * 0.7},{y + h + 2}'; lx, ly, an = x + w / 2, y + h + 66, 'middle'
            c.path(d, col)
            for i, l in enumerate(t.get('label', '').split('\n')):
                c.text(lx, ly + i * 15, l, 12.2, col, anchor=an, layer='top', halo='#fff')
            continue
        ax, ay, aw, ah = a; bx, by, bw, bh = b
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        if t.get('sides'):
            s1, s2 = t['sides']
        elif abs(acy - bcy) < 30: s1, s2 = ('r', 'l') if bcx > acx else ('l', 'r')
        elif abs(acx - bcx) < 30: s1, s2 = ('b', 't') if bcy > acy else ('t', 'b')
        elif bcy > acy: s1, s2 = ('r', 't') if bcx > acx else ('l', 't')
        else: s1, s2 = ('t', 'l') if bcx > acx else ('t', 'r')
        p1 = anchor_pt(a, s1, t.get('off', [0, 0])[0]); p2 = anchor_pt(b, s2, t.get('off', [0, 0])[1])
        if t.get('via'):
            pts = [p1] + [(gx0 + q[0] * CW, gy0 + q[1] * RH) for q in t['via']] + [p2]
            d = 'M' + ' L'.join(f'{q[0]:.0f},{q[1]:.0f}' for q in pts)
            segs = list(zip(pts, pts[1:]))
        elif s1 in 'rl' and s2 in 'rl':
            mx = (p1[0] + p2[0]) / 2
            pts = [p1, (mx, p1[1]), (mx, p2[1]), p2]
            d = f'M{p1[0]:.0f},{p1[1]:.0f} H{mx:.0f} V{p2[1]:.0f} H{p2[0]:.0f}'
            segs = list(zip(pts, pts[1:]))
        elif s1 in 'tb' and s2 in 'tb':
            my = (p1[1] + p2[1]) / 2
            pts = [p1, (p1[0], my), (p2[0], my), p2]
            d = f'M{p1[0]:.0f},{p1[1]:.0f} V{my:.0f} H{p2[0]:.0f} V{p2[1]:.0f}'
            segs = list(zip(pts, pts[1:]))
        elif s1 in 'rl':
            pts = [p1, (p2[0], p1[1]), p2]; d = f'M{p1[0]:.0f},{p1[1]:.0f} H{p2[0]:.0f} V{p2[1]:.0f}'; segs = list(zip(pts, pts[1:]))
        else:
            pts = [p1, (p1[0], p2[1]), p2]; d = f'M{p1[0]:.0f},{p1[1]:.0f} V{p2[1]:.0f} H{p2[0]:.0f}'; segs = list(zip(pts, pts[1:]))
        c.path(d, col, 1.9, dashed=t.get('kind') == 'dependency')
        if t.get('label'):
            (qa, qb) = max(segs, key=lambda sg: abs(sg[0][0] - sg[1][0]) + abs(sg[0][1] - sg[1][1]))
            lx, ly = (qa[0] + qb[0]) / 2, (qa[1] + qb[1]) / 2
            dx, dy = t.get('label_at', [0, 0])
            horiz = abs(qa[1] - qb[1]) < 1
            lines = t['label'].split('\n')
            for i, l in enumerate(lines):
                c.text(lx + dx + (0 if horiz else 8), ly + dy + (-8 - 15 * (len(lines) - 1) + i * 15 if horiz else i * 15),
                       l, 12.2, col, anchor='middle' if horiz else 'start', layer='top', halo='#fff')
    # states and pseudostates
    for s in states:
        x, y, w, h = box[s['id']]
        f, st = tone(s.get('tone', 'normal'))
        c.rect(x, y, w, h, f, st, 16, 2)
        c.text(x + w / 2, y + 25, s['name'], 15, NAVY, 'bold', 'middle')
        if s.get('acts'):
            c.raw(f'<line x1="{x:.1f}" y1="{y + 36:.1f}" x2="{x + w:.1f}" y2="{y + 36:.1f}" stroke="{st}" stroke-width="1.2"/>')
            for i, a in enumerate(s['acts']):
                c.text(x + 10, y + 55 + i * 16, a, 12.2, '#222')
    for p in pseudo:
        x, y, w, h = box[p['id']]; cx, cy = x + w / 2, y + h / 2
        if p['type'] == 'initial': c.raw(f'<circle cx="{cx}" cy="{cy}" r="11" fill="{NAVY}"/>', 'top')
        elif p['type'] == 'final':
            c.raw(f'<circle cx="{cx}" cy="{cy}" r="13" fill="#fff" stroke="{NAVY}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="8" fill="{NAVY}"/>', 'top')
        else: c.raw(f'<polygon points="{cx},{cy - 14} {cx + 14},{cy} {cx},{cy + 14} {cx - 14},{cy}" fill="#fff" stroke="#33475b" stroke-width="2"/>', 'top')
    for nt in sp.get('notes', []):
        if nt.get('on') in box:
            x, y, w, h = box[nt['on']]; c.badge(x + w - 6, y + 2, nt['n'])
    FW = W - 80; FH = gy0 + nrow * RH - FY + 20
    c.rect(FX, FY, FW, FH, 'none', '#33475b', 0, 1.5, layer='under')
    frame = f"stm  {sp.get('object', 'Object')}" + (f" ({sp['context']})" if sp.get('context') else '')
    tw = len(frame) * 8.2 + 30
    c.raw(f'<path d="M{FX},{FY} H{FX + tw} V{FY + 22} L{FX + tw - 14},{FY + 36} H{FX} Z" fill="#F0F3F7" stroke="#33475b" stroke-width="1.5"/>', 'under')
    c.text(FX + 10, FY + 24, frame, 14, NAVY, 'bold', layer='under')
    y = FY + FH + 34
    c.text(40, y, 'UML notation used', 15, NAVY, 'bold')
    y += 30
    x = 40
    for kind, lab in [('initial', 'Initial state'), ('final', 'Final state'), ('state', 'State (name; entry / do activities)'),
                      ('choice', 'Choice pseudostate'), ('comp', 'Composite state'), ('trans', 'Transition  event [guard] / effect'),
                      ('dep', '«uses» dependency'), ('badge', 'Numbered note')]:
        if kind == 'initial': c.raw(f'<circle cx="{x + 10}" cy="{y}" r="8" fill="{NAVY}"/>')
        elif kind == 'final': c.raw(f'<circle cx="{x + 10}" cy="{y}" r="10" fill="#fff" stroke="{NAVY}" stroke-width="2"/><circle cx="{x + 10}" cy="{y}" r="6" fill="{NAVY}"/>')
        elif kind == 'state': c.rect(x, y - 10, 30, 20, '#EEF3FA', '#2E6DA4', 7)
        elif kind == 'choice': c.raw(f'<polygon points="{x + 10},{y - 10} {x + 20},{y} {x + 10},{y + 10} {x},{y}" fill="#fff" stroke="#33475b" stroke-width="1.6"/>')
        elif kind == 'comp': c.rect(x, y - 12, 34, 24, '#FAFBFD', '#33475b', 8)
        elif kind == 'trans': c.path(f'M{x},{y} H{x + 30}', '#33475b', layer='mid')
        elif kind == 'dep': c.path(f'M{x},{y} H{x + 30}', '#2E7D32', dashed=True, layer='mid')
        else: c.badge(x + 12, y, 1)
        c.text(x + 42, y + 4, lab, 12.5, '#333')
        x += 42 + len(lab) * 7.0 + 30
    y += 30
    y = notes_panel(c, 30, y, W - 60, [(nt['n'], '', nt['text']) for nt in sp.get('notes', [])], 2, 'Notes')
    plain = sp.get('plain', [])
    if plain:
        y += 30
        c.text(40, y, 'States in plain words', 15, NAVY, 'bold')
        half = (len(plain) + 1) // 2
        colw = (W - 80) / 2
        yy0 = y + 28
        for k in range(2):
            yy = yy0
            for row in plain[k * half:(k + 1) * half]:
                c.text(40 + k * colw, yy, row['state'], 13.5, NAVY, 'bold'); yy += 18
                for l in wrap(row['text'], chars_for(colw - 40, 12.8)):
                    c.text(40 + k * colw, yy, l, 12.8, '#222'); yy += 16
                yy += 12
            y = max(y, yy)
    return c.svg(W, y + 30, v['title']), W, y + 30


# =================================================================== information architecture (one role)
GREY_BOX, GREY_LINE, GREEN = '#ECEEF1', '#B3B3B3', '#CFEFD6'      # v1.12 pastel (was #D9D9D9 / #66D575)
NOT_SHOWN = 'Screen - not shown (to be designed)'


def _status_colour(s):
    return BLUE if s and s.lower().startswith(ASSUMED) else '#4a4a4a'


def _bullets(items, chars):
    out = []
    for it in items:
        ls = wrap(it, chars)
        out.append((True, ls[0])); out += [(False, l) for l in ls[1:]]
    return out


def render_ia(v, m):
    sp = v.get('spec') or {}
    GW, RW, GAP = 540, 420, 40
    COLW = 70 + GW + GAP + RW + 90
    groups = sp.get('groups', [])
    W = max(1600, 120 + COLW * max(1, len(groups)))
    c = Canvas()

    def line(d): c.raw(f'<path d="{d}" fill="none" stroke="{GREY_LINE}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>', 'under')

    def head_down(x, y): line(f'M{x - 9},{y - 10} L{x},{y} L{x + 9},{y - 10}')

    def head_right(x, y): line(f'M{x - 10},{y - 9} L{x},{y} L{x - 10},{y + 9}')

    def screen_h(sc):
        return 54 + (22 if sc.get('status') else 0) + len(_bullets(sc.get('functions', []), chars_for(GW - 64, 15))) * 22 + 22

    def ref_lines(sc):
        out = []
        used = screen_workflows(m, sc.get('name', ''))
        wfx = []
        if (m.d.get('structure') or {}).get('wireframes'):
            import render_wireframes as rw
            w_ = rw.wireframe_for(m, v['id'], sc.get('name', ''))
            if w_: wfx = [f"{w_['id']} {w_['title']}" + ('' if w_['title'] == sc.get('name') else ' (shared)')]
        for head, items in (('FRD', sc.get('frd', [])), ('Screen', sc.get('screen', []) or [NOT_SHOWN])) + \
                ((('Wireframe', wfx),) if wfx else ()) + ((('Workflows', used),) if used else ()):
            out.append(('h', head))
            for it in items:
                ls = wrap(it, chars_for(RW - 64, 15)); out.append(('b', ls[0])); out += [('c', l) for l in ls[1:]]
        return out

    def ref_h(sc): return 24 + len(ref_lines(sc)) * 22 + 18

    dash = sp.get('dashboard', {})
    dl = _bullets(dash.get('items', []) or ['To be defined'], 80)
    dash_h = 64 + (26 if dash.get('status') else 0) + len(dl) * 24 + 26
    y_start, y_login = 300, 440
    y_dash = 580
    bus_y = y_dash + dash_h + 70
    head_y = bus_y + 60
    heights = []
    for g in groups:
        y = head_y + 114
        for sc in g.get('screens', []): y += max(screen_h(sc), ref_h(sc)) + 46
        heights.append(y)
    H = max(heights + [head_y + 200]) + 80
    # frame, title, legend
    c.rect(20, 20, W - 40, H - 40, 'none', '#CFCFCF', 0, 2, layer='under')
    c.text(40, 62, v['title'], 30, NAVY, 'bold')
    c.text(40, 96, v.get('purpose', ''), 17, '#555')
    lx, ly = 40, 130
    c.rect(lx, ly, 34, 22, GREY_BOX, rx=4); c.text(lx + 46, ly + 17, 'menu / screen and what the user can do there', 15, '#333')
    c.rect(lx, ly + 34, 34, 22, GREEN, rx=4); c.text(lx + 46, ly + 51, 'where it is defined in the FRD, and the screen or figure that shows it', 15, '#333')
    c.text(lx, ly + 90, 'Assumed - confirm', 15, BLUE, 'bold', italic=True)
    c.text(lx + 160, ly + 90, '= assembled by the analyst or taken from a source document; to be confirmed with the client', 15, '#333')
    c.text(lx, ly + 116, 'Screen - not shown', 15, '#222', 'bold'); c.text(lx + 160, ly + 116, '= no screen or wireframe yet', 15, '#333')
    cx = W / 2
    for yy, label, w in [(y_start, 'Start', 220), (y_login, sp.get('login', 'Login'), 340)]:
        c.rect(cx - w / 2, yy, w, 80, GREY_BOX, rx=8)
        c.text(cx, yy + 48, label, 19, '#222', anchor='middle')
    line(f'M{cx},{y_start + 88} V{y_login - 8}'); head_down(cx, y_login - 8)
    line(f'M{cx},{y_login + 88} V{y_dash - 8}'); head_down(cx, y_dash - 8)
    dw = 880
    c.rect(cx - dw / 2, y_dash, dw, dash_h, GREY_BOX, rx=8)
    c.text(cx - dw / 2 + 36, y_dash + 46, dash.get('title', 'Dashboard'), 19, '#222', 'bold')
    yy = y_dash + 46
    if dash.get('status'):
        yy += 26
        for l in wrap(dash['status'], 100)[:1]: c.text(cx - dw / 2 + 36, yy, l, 14, _status_colour(dash['status']), 'bold', italic=True)
    yy += 8
    for bul, l in dl:
        yy += 24
        if bul: c.raw(f'<circle cx="{cx - dw / 2 + 50}" cy="{yy - 5}" r="3" fill="#222"/>')
        c.text(cx - dw / 2 + 64, yy, l, 16)
    if groups:
        line(f'M{cx},{y_dash + dash_h + 8} V{bus_y}')
        xs = [60 + i * COLW + 30 + min(GW + 40, max(320, len(g.get('name', '')) * 9.4 + 40)) / 2 for i, g in enumerate(groups)]
        line(f'M{min(xs + [cx])},{bus_y} H{max(xs + [cx])}')
        for x in xs:
            line(f'M{x},{bus_y} V{head_y - 8}'); head_down(x, head_y - 8)
    for i, g in enumerate(groups):
        x0 = 60 + i * COLW
        hw = min(GW + 40, max(320, len(g.get('name', '')) * 9.4 + 40))
        c.rect(x0 + 30, head_y, hw, 64, GREY_BOX, rx=8)
        c.text(x0 + 30 + hw / 2, head_y + 30, g.get('name', ''), 17, '#222', anchor='middle')
        c.text(x0 + 30 + hw / 2, head_y + 52, g.get('tag', ''), 13.5, '#555', anchor='middle')
        y = head_y + 114; bx = x0 + 70; mids = []
        for sc in g.get('screens', []):
            h1, h2 = screen_h(sc), ref_h(sc)
            c.rect(bx, y, GW, h1, GREY_BOX, rx=8)
            c.text(bx + 20, y + 38, sc.get('name', ''), 16.5, '#222', 'bold')
            ty = y + 38
            if sc.get('status'):
                ty += 22; c.text(bx + 20, ty, sc['status'], 13.5, _status_colour(sc['status']),
                                 'bold' if _status_colour(sc['status']) == BLUE else 'normal', italic=True)
            for bul, l in _bullets(sc.get('functions', []), chars_for(GW - 64, 15)):
                ty += 22
                if bul: c.raw(f'<circle cx="{bx + 32}" cy="{ty - 5}" r="2.6" fill="#222"/>')
                c.text(bx + 44, ty, l, 15)
            rx_ = bx + GW + GAP
            c.rect(rx_, y, RW, h2, GREEN, rx=8)
            ty = y + 16
            for k, l in ref_lines(sc):
                ty += 22
                if k == 'h': c.text(rx_ + 20, ty, l, 15.5, '#0d2a12', 'bold')
                else:
                    if k == 'b': c.raw(f'<circle cx="{rx_ + 32}" cy="{ty - 5}" r="2.6" fill="#0d2a12"/>')
                    bold = 'not shown' in l.lower() or 'missing' in l.lower()
                    c.text(rx_ + 44, ty, l, 15, '#0d2a12', 'bold' if bold else 'normal')
            mids.append(y + min(h1, 140) / 2 + 10)
            y += max(h1, h2) + 46
        if mids:
            lx_ = x0 + 18
            line(f'M{x0 + 30},{head_y + 32} H{lx_ + 16} Q{lx_},{head_y + 32} {lx_},{head_y + 48} V{mids[-1] - 16}')
            for mm in mids:
                line(f'M{lx_},{mm - 16} Q{lx_},{mm} {lx_ + 16},{mm} H{bx - 8}'); head_right(bx - 8, mm)
    return c.svg(W, H, v['title']), W, H


# =================================================================== functional landscape (v1.12)
BAND_TONES = [('#FCEFE8', '#FBE3D8', '#E8A88C'), ('#F8F5EF', '#FFFFFF', '#CFC6B8'), ('#F1F6FB', '#FFFFFF', '#B9CBE0'),
              ('#F1EEF5', '#E9E3F6', '#BCAEDD'), ('#FBF5E6', '#F8ECCB', '#E2C47E'), ('#EEF6EF', '#DDF0E0', '#9FCFA8')]


def render_landscape(v, m):
    """Bands top to bottom, the modules of each band as cards (id · name, a few keywords, a tag), the band note under
    the cards and an arrow to the next band. Drawn from structure.bands / structure.modules; spec may add
    {"taglines": {"M001": "keywords"}, "tags": {"M009": "TO CONFIRM"}, "caption": "...", "per_row": 5}."""
    sp = v.get('spec') or {}
    st = m.d.get('structure') or {}
    bands = st.get('bands') or [{'id': '', 'name': 'Modules', 'scope': '', 'note': ''}]
    mods = st.get('modules', [])
    W = sp.get('width') or 1800
    per = sp.get('per_row') or 6
    c = Canvas()
    y = header(c, v['title'], v.get('purpose', '') or 'The modules of the solution grouped into bands, with their scope.', W)
    LW, X0 = 200, 40
    cx0, cw = X0 + LW + 16, W - 80 - LW - 16
    for bi, b in enumerate(bands):
        mine = [x for x in mods if x.get('band') in (b['id'], b.get('name'))] if b['id'] else mods
        if not mine: continue
        band_bg, card_bg, card_line = BAND_TONES[bi % len(BAND_TONES)]
        n = min(per, len(mine)); rows = (len(mine) + per - 1) // per
        gap = 14; cwid = (cw - 32 - gap * (n - 1)) / n
        def tag_of(x):
            t = (sp.get('tags') or {}).get(x['id']) or ('' if (x.get('scope') or '').lower().startswith('in scope') or not x.get('scope') else x['scope'].upper())
            return t or x['id']
        def title_w(x):                       # keep the title clear of the tag on both sides (it is centred)
            return cwid - 2 * (len(tag_of(x)) * 7 + 28)
        def card_h(x):
            words_ = (sp.get('taglines') or {}).get(x['id']) or x.get('tagline') or ''
            return 34 + 18 * len(wrap(f"{x['id']} · {x['name']}", chars_for(title_w(x), 14))) + (18 * len(wrap(words_, chars_for(cwid - 24, 12))) if words_ else 0)
        ch = max(card_h(x) for x in mine) + 10
        note = wrap(b.get('note', ''), chars_for(cw - 32, 12.5)) if b.get('note') else []
        bh = 22 + rows * (ch + 14) + len(note) * 17 + 18
        c.rect(X0, y, W - 80, bh, band_bg, '#E3DED6', 12, 1.2)
        c.rect(X0, y, LW, bh, '#FFFFFF', '#E3DED6', 12, 1.2)
        ty = y + bh / 2 - 12
        for l in wrap(b['name'].upper(), 18):
            c.text(X0 + LW / 2, ty, l, 13.5, NAVY, 'bold', 'middle'); ty += 17
        if b.get('scope'):
            c.text(X0 + LW / 2, ty + 4, b['scope'].upper(), 11, '#6b6b6b', anchor='middle')
        for i, x in enumerate(mine):
            r_, k = divmod(i, per)
            px = cx0 + 16 + k * (cwid + gap); py = y + 22 + r_ * (ch + 14)
            dashed = x.get('status') in ('indicative', 'analyst', 'depends')
            c.rect(px, py, cwid, ch, card_bg, card_line, 10, 1.6, dashed)
            tag = tag_of(x)
            tw = len(tag) * 7 + 16
            c.rect(px + cwid - tw - 8, py + 8, tw, 18, '#FFFFFF', card_line, 5, 1)
            c.text(px + cwid - 8 - tw / 2, py + 21, tag, 10.5, '#8A4B2D' if tag != x['id'] else '#6b5a8a', 'bold', 'middle')
            tyy = py + 30
            for l in wrap(f"{x['id']} · {x['name']}", chars_for(title_w(x), 14)):
                c.text(px + cwid / 2, tyy, l, 14, '#1f2a37', 'bold', 'middle'); tyy += 18
            words_ = (sp.get('taglines') or {}).get(x['id']) or x.get('tagline') or ''
            for l in wrap(words_, chars_for(cwid - 24, 12)):
                c.text(px + cwid / 2, tyy + 2, l, 12, '#555', anchor='middle', italic=True); tyy += 18
        ny = y + 22 + rows * (ch + 14) + 8
        for l in note:
            c.text(cx0 + 16, ny + 4, l, 12.5, '#6b6b6b', italic=True); ny += 17
        y += bh
        if bi < len(bands) - 1:
            c.raw(f'<polygon points="{W / 2 - 6},{y + 4} {W / 2 + 6},{y + 4} {W / 2},{y + 14}" fill="#8b8b8b"/>'); y += 20
    if sp.get('caption'):
        y += 16
        for l in wrap(sp['caption'], chars_for(W - 80, 14)):
            c.text(X0, y + 14, l, 14, '#555'); y += 20
    y += 20
    legend_row(c, X0, y, [('box:normal', 'stated module'), ('box:dashed', 'indicative / to confirm'), ('tag:M001', 'module id, or its scope when not in scope')])
    return c.svg(W, y + 30, v['title']), W, y + 30


RENDER = {'landscape': render_landscape, 'concept': render_concept, 'ecosystem': render_ecosystem, 'statechart': render_statechart, 'ia': render_ia}


# =================================================================== scaffold an IA from the master
def scaffold_ia(m, actor_id):
    st = m.d.get('structure') or {}
    actor = m.item('actors', actor_id)
    sec_by_fam = {}
    for s in m.d['sections']:
        for f in s.get('fr_ids', []): sec_by_fam[f] = s
    groups = []
    for mod in st.get('modules', []):
        screens, covered = [], set()
        for scr in [x for x in st.get('screens', []) if x.get('module') == mod['id']]:
            fams = scr.get('features', [])
            covered |= set(fams)
            frd = [f"Section {m.section_label(sec_by_fam[f])} - {f}" for f in fams if f in sec_by_fam]
            figs = scr.get('figures', [])
            screens.append({'name': scr['name'], 'status': 'Assumed - confirm', 'functions': [scr.get('purpose', '')] if scr.get('purpose') else [],
                            'frd': frd, 'screen': [f"{scr['id']} {scr['name']}"] + ([f"Figures {', '.join(figs)}"] if figs else [])})
        for s in m.module_sections(mod['id']):
            if any(f in covered for f in s.get('fr_ids', [])): continue
            reqs = s.get('requirements', [])
            fn = []
            for r in reqs[:4]:
                t = re.sub(r'^(The |A |An )?[\w /()-]{0,40}? (shall|should|must|may) (be able to |provide |allow |support |let \w+ )?',
                           '', r['text']).split('. ')[0].rstrip('.')
                t = t[:1].upper() + t[1:]
                fn.append(t[:70].rsplit(' ', 1)[0] + ' ...' if len(t) > 70 else t)
            rng = f"{reqs[0]['id']} to {reqs[-1]['id']}" if len(reqs) > 1 else (reqs[0]['id'] if reqs else '')
            screens.append({'name': s['title'], 'status': 'Assumed - confirm', 'functions': fn,
                            'frd': [f"Section {m.section_label(s)} - {rng}"], 'screen': [NOT_SHOWN]})
        if screens:
            groups.append({'name': mod['name'], 'tag': f"{mod['id']}  ·  Section {m.module_no(mod['id']) if m.module_layout() else ''}".strip(),
                           'screens': screens})
    return {'login': f"{actor['name']} Login",
            'dashboard': {'title': f"{actor['name']} - Home", 'status': 'Assumed - confirm: landing page not discussed', 'items': []},
            'groups': groups}


# =================================================================== pages
CSS = """:root{--navy:#1B3A5C;--ink:#222;--muted:#555;--bg:#fff;--card:#F7F8FA;--line:#DDE2E8}
@media (prefers-color-scheme:dark){:root{--navy:#9CC3EA;--ink:#e8e8e8;--muted:#b0b0b0;--bg:#16181c;--card:#1f2329;--line:#333a44}}
body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--bg)}
header{padding:22px 28px;border-bottom:1px solid var(--line)}h1{margin:0;font-size:24px;color:var(--navy)}
.sub{color:var(--muted);margin-top:6px;font-size:14px;line-height:1.45}main{padding:20px 28px;max-width:1500px}
h2{color:var(--navy);font-size:19px;margin:26px 0 10px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;text-decoration:none;color:inherit;display:block}
.card .thumb{background:#fff;border-radius:8px;height:180px;overflow:hidden;display:flex;align-items:center;justify-content:center}
.card .thumb img{max-width:100%;max-height:100%}.card b{display:block;margin-top:10px;color:var(--navy)}.card span{font-size:13px;color:var(--muted)}
.empty{font-style:italic;color:var(--muted)}.bar{display:flex;gap:8px;align-items:center;margin:10px 0}
button{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:6px 12px;cursor:pointer;font-size:14px}
.view{border:1px solid var(--line);border-radius:10px;overflow:auto;background:#fff;max-height:78vh}.view img{display:block;transform-origin:0 0}
.vwrap{position:relative}.full{position:absolute;top:8px;right:22px;z-index:2;background:#fff;border:1px solid var(--line);
border-radius:8px;padding:4px 10px;font-size:18px;text-decoration:none;color:var(--navy);box-shadow:0 1px 4px rgba(0,0,0,.12)}
.full:hover{border-color:#2E6DA4}
.meta{font-size:14px;line-height:1.6}.meta td{padding:3px 12px 3px 0;vertical-align:top}a{color:#2E6DA4}
@media (max-width:600px){header,main{padding:14px 16px}}"""


def page_html(v, svg_file, frd_url, back='index.html', svg_inline='', extra=''):
    st = v.get('status', 'analyst')
    status = {'stated': 'Stated', 'analyst': 'Assumed - confirm', 'indicative': 'Indicative', 'depends': 'Depends on client input',
              'differs': 'Differs from source'}.get(st, st)
    frs = ', '.join(f'<a href="{E(ref_href(x))}">{E(x)}</a>' if ref_href(x) else E(x) for x in v.get('fr_ids', [])) or '-'
    frd_link = f' · <a href="{E(frd_url)}">open the FRD</a>' if frd_url else ''
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(v['title'])}</title><style>{CSS}{extra}.embedded .back{{display:none}}</style><script>if(window.self!==window.top)document.documentElement.classList.add('embedded')</script></head><body>
<header><h1>{E(v['title'])}</h1><div class="sub">{E(v.get('purpose', ''))}</div></header><main>
<table class="meta"><tr><td>Reference</td><td>{E(v['id'])} · {E(KIND_TITLE[v['kind']])}</td></tr>
<tr><td>Status</td><td>{E(status)}</td></tr><tr><td>Requirements cited</td><td>{frs}</td></tr></table>
<div class="bar"><button onclick="z(1.25)">Zoom in</button><button onclick="z(0.8)">Zoom out</button><button onclick="fit()">Fit width</button>
<a href="{E(svg_file)}" download>Download SVG</a><span class="back"> · <a href="{back}">All diagrams</a>{frd_link}</span></div>
<p class="sub" style="margin:4px 0 8px">Underlined references open the FRD section, the requirement or the workflow.</p>
<div class="vwrap"><a class="full" href="{E(svg_file)}" target="_blank" rel="noopener" title="Open the whole diagram in a new tab">&#8599;</a>
<div class="view" id="v">{svg_inline}</div></div></main>
<script>var s=1,box=document.getElementById('v'),img=box.querySelector('svg'),nw=parseFloat(img.getAttribute('width'));
img.removeAttribute('height');img.style.display='block';img.style.height='auto';
function fit(){{s=box.clientWidth/nw;img.style.width=(nw*s)+'px'}}
function z(k){{s*=k;img.style.width=(nw*s)+'px'}}fit();
if(s<0.4){{s=0.75;img.style.width=(nw*s)+'px';box.scrollTop=0;box.scrollLeft=(box.scrollWidth-box.clientWidth)/2}}</script></body></html>"""


KIND_TITLE = {'landscape': 'Functional landscape', 'concept': 'Concept infographic', 'ecosystem': 'Ecosystem view', 'statechart': 'State machine (UML)',
              'ia': 'Information architecture'}


def index_html(m, items, extra=''):
    meta = m.meta
    def cards(vs):
        if not vs: return '<p class="empty">None in this FRD - see the FRD section for the statement.</p>'
        return '<div class="grid">' + ''.join(
            (f'<a class="card" href="{E(v.get("page_url") or v["url"])}"><div class="thumb">' +
             (f'<img src="{E(v["url"])}" alt="">' if re.search(r'\.(png|svg|jpe?g)$', v['url'], re.I) else '') + '</div>'
             if v.get('url') else                    # v1.15.3: a diagram made elsewhere opens at its own address
             f'<a class="card" href="{E(v["page"])}"><div class="thumb"><img src="{E(v["page"][:-5])}.svg" alt=""></div>') +
            f'<b>{E(v["id"])} {E(v["title"])}</b><span>{E(KIND_TITLE[v["kind"]])}</span></a>' for v in vs) + '</div>'
    so = [v for v in items if v['kind'] != 'ia']; ia = [v for v in items if v['kind'] == 'ia']
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(meta.get('project', ''))} diagrams</title><style>{CSS}{extra}</style></head><body>
<header><h1>{E(meta.get('project', ''))} {E(meta.get('module', ''))} - System Overview and Information Architecture</h1>
<div class="sub">Companion pages of the FRD v{E(meta.get('version', ''))}. Each diagram is generated from the FRD master; FR numbers refer to the FRD.</div></header>
<main><h2>System Overview</h2>{cards(so)}<h2>Information Architecture</h2>{cards(ia)}</main></body></html>"""


def build(master, out_dir, png=False, only=None):
    m = Master.load(master)
    st = m.structure()
    items = [v for v in st.get('visuals', []) if not only or v['id'] in only]
    os.makedirs(out_dir, exist_ok=True)
    global GREY_BOX
    warm = wt.theme(m) == 'warm'
    extra = wt.head_css(m, 'pages')
    if warm:
        wt.copy_fonts(out_dir)
        GREY_BOX = '#F0EEE6'                    # v1.13 warm theme: IA boxes on warm paper
    frd_url = (st.get('visual_pages') or {}).get('frd_url', '')
    set_links(m, ('../' + frd_url.rsplit('/', 1)[-1]) if frd_url else '')
    done = []
    for v in items:
        if v.get('url'): continue          # v1.15: existing page made outside the skill - linked, never redrawn
        svg, w, h = RENDER[v['kind']](v, m)
        if warm:                                # the .svg opened on its own (the arrow button) finds the fonts next to it
            svg = svg.replace('<defs>', f'<defs><style>{wt.font_faces("fonts/")}</style>', 1)
        stem = v['page'][:-5]
        open(os.path.join(out_dir, stem + '.svg'), 'w', encoding='utf-8').write(svg)
        open(os.path.join(out_dir, v['page']), 'w', encoding='utf-8').write(page_html(v, stem + '.svg', frd_url, svg_inline=svg, extra=extra))
        done.append((v, stem, w, h))
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(index_html(m, st.get('visuals', []), extra))
    if png and done:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                b = p.chromium.launch(args=['--disable-gpu'])
            except Exception:                      # v2: no downloaded browser - use the Microsoft Edge / Chrome already installed
                try: b = p.chromium.launch(channel='msedge', args=['--disable-gpu'])
                except Exception: b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
            for v, stem, w, h in done:
                pg = b.new_page(viewport={'width': int(w), 'height': int(h)}, device_scale_factor=1 if w > 6000 else 1.5)
                pg.set_content('<html><head><meta charset="utf-8"><style>' + wt.font_faces('file://' + wt.FONT_SRC + '/') + '</style></head><body style="margin:0;background:#fff">' + open(os.path.join(out_dir, stem + '.svg'), encoding='utf-8').read() + '</body></html>')
                pg.wait_for_timeout(300)
                pg.screenshot(path=os.path.join(out_dir, stem + '.png'), clip={'x': 0, 'y': 0, 'width': int(w), 'height': int(h)}, timeout=180000)
                pg.close()
            b.close()
    for v, stem, w, h in done:
        print(f"{v['id']} {v['kind']:<10} {stem}.html  ({int(w)} x {int(h)})")
    print(f'index: {os.path.join(out_dir, "index.html")}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('out_dir', nargs='?')
    ap.add_argument('--png', action='store_true'); ap.add_argument('--only', default='')
    ap.add_argument('--scaffold-ia'); ap.add_argument('--out')
    a = ap.parse_args()
    if a.scaffold_ia:
        spec = scaffold_ia(Master.load(a.master), a.scaffold_ia)
        s = json.dumps(spec, indent=2, ensure_ascii=False)
        if a.out: open(a.out, 'w', encoding='utf-8').write(s); print('written', a.out)
        else: print(s)
    else:
        build(a.master, a.out_dir, a.png, [x for x in a.only.split(',') if x])
