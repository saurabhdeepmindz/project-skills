"""
render_html.py - render the JSON master into a single self-contained HTML file.

    python3 render_html.py <master.json> <out.html> [--img-dir DIR] [--index]

Same walk as render_docx.py, same strings, same colour convention. Images are
embedded as data URIs; the TOC is a sticky side panel; a print stylesheet restores
A4 page breaks. --index also writes index.html beside the output (for Vercel/static hosts).
"""
import os, re, sys, base64, html, argparse, shutil
from frd_model import Master
import frd_new
from render_docx import section_heading, subsection_titles, next_no, toc_entries, figure_bytes, feature_parts
import structure_view as sv
import web_theme as wt

CSS = """
:root{--navy:#1B3A5C;--blue:#1565C0;--teal:#0F6E6E;--grey:#555555;--mid:#2E6DA4;--rule:#d9dee5}
*{box-sizing:border-box}
body{margin:0;font-family:Arial,Helvetica,sans-serif;font-size:10pt;line-height:1.15;color:#000;background:#fff}
.bar{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1.5px solid var(--navy);padding:8px 24px;
     display:flex;justify-content:space-between;font-size:9pt;color:var(--navy)}
.bar b{font-weight:bold}
.wrap{display:flex;gap:32px;max-width:1240px;margin:0 auto;padding:0 24px}
nav.toc{position:sticky;top:40px;align-self:flex-start;width:300px;max-height:calc(100vh - 56px);overflow:auto;
        padding:16px 0;font-size:9.5pt;flex:none}
nav.toc a{display:block;color:var(--navy);text-decoration:none;padding:3px 0}
nav.toc a.l2{padding-left:16px}
nav.toc a:hover{text-decoration:underline}
main{flex:1;min-width:0;padding:24px 0 80px;max-width:760px}
.cover{padding:40px 0 24px;border-bottom:1px solid var(--rule);margin-bottom:24px}
.cover .t{font-size:28pt;font-weight:bold;color:var(--navy);margin:0 0 2px}
.cover .s{font-size:20pt;color:var(--mid);margin:0 0 24px}
.cover .m{margin:3px 0;color:var(--navy);font-size:11pt}
.cover .m b{color:var(--grey)}
h1{font-size:16pt;color:var(--navy);margin:48px 0 11px;padding-top:24px;border-top:1px solid var(--rule)}
h2{font-size:13pt;color:var(--navy);margin:16px 0 7px}
h2.lay,h3.lay{color:var(--teal)}
h3{font-size:11pt;color:var(--navy);margin:12px 0 6px}
p{margin:8px 0}
p.note{color:var(--blue);font-style:italic}
p.fr b{color:var(--navy)}
p.fr .rev{color:var(--grey);font-size:9pt}
p.fr.blue span.t{color:var(--blue);font-style:italic}
p.lay{color:var(--teal)}
p.lay b{color:var(--teal)}
p.ex{color:var(--teal);font-style:italic;font-size:9.5pt;margin:3px 0 10px 17px}
p.ex b{font-style:italic}
p.trail{margin:3px 0 3px 17px;font-size:9.5pt}
p.src{color:var(--grey);font-style:italic;font-size:9pt;margin:-6px 0 8px}
p.trail b{color:var(--navy)}
ul{margin:4px 0 8px 20px;padding:0}
li{margin:4px 0}
figure{margin:10px 0;text-align:center}
figure img{max-width:100%;height:auto}
figcaption{color:var(--grey);font-style:italic;font-size:9pt;margin-top:4px}
table{border-collapse:collapse;width:100%;margin:8px 0 12px;font-size:9pt;table-layout:fixed}
th{background:var(--navy);color:#fff;font-weight:bold;text-align:left;padding:4px 6px;border:1px solid #000}
td{padding:4px 6px;border:1px solid #000;vertical-align:top;word-wrap:break-word}
td.blue{color:var(--blue);font-style:italic}
td.grey{color:#6B6B6B;font-style:italic}
td.amber{color:#A35C00}
p.label{color:var(--navy);font-weight:bold;margin:12px 0 4px}
p.empty{color:var(--grey);font-style:italic}
.conv{margin:16px 0 0}
.conv h3{font-size:10pt;color:var(--navy);margin:10px 0 4px}
.foot{color:var(--grey);font-size:9pt;border-top:1px solid var(--rule);margin-top:40px;padding-top:8px}
@media (max-width:900px){nav.toc{display:none}.wrap{padding:0 16px}}
@media print{
  @page{size:A4;margin:36mm 18mm 20mm 18mm}
  .bar,nav.toc{display:none}
  .wrap{display:block;padding:0}
  main{max-width:none}
  h1{page-break-before:always;border:0;margin-top:0;padding-top:0}
  .cover+h1,h1.first{page-break-before:avoid}
  figure,table,tr{page-break-inside:avoid}
  thead{display:table-header-group}
}
"""


def e(t):
    return html.escape(str(t), quote=False)


def anchor(text):
    return 's-' + ''.join(ch if ch.isalnum() else '-' for ch in text.lower()).strip('-')[:60]


# ---- cross references (v1.11): Section / FR / OI / AI / W / IBW / V / Figure numbers in the text become links
SKIP_TAGS = ('a', 'h1', 'h2', 'h3', 'h4', 'b', 'th', 'title', 'style', 'script', 'nav', 'figcaption')
XREF = re.compile(r'(Sections? )(\d+(?:\.\d+)*)|(Figures? )(\d+(?:\.\d+)*\.\d[a-z])|\b(FR-\d{3}(?:\.\d+)?)|'
                  r'(?<![\w.:-])(\d{3}\.\d+)\b|\b((?:OI|AI)-\d{3})\b|\b(IBW\d+|WF-\d{2,}|W\d+|V\d{2}|M\d{3})\b')


def xref_targets(m):
    sec = {}
    for lvl, t in toc_entries(m):
        lab = t.split(' ')[0].rstrip('.')
        if re.fullmatch(r'\d+(\.\d+)*', lab): sec.setdefault(lab, '#' + anchor(t))
    frs = {r['id'] for s in m.d['sections'] for r in s.get('requirements', [])}
    fam = {f: m.section_label(s) for s in m.d['sections'] for f in s.get('fr_ids', [])}
    figs = {f['id'] for s in m.d['sections'] for f in s.get('figures', [])}
    ids = {o['id'] for o in m.d.get('open_issues', [])} | {a['id'] for a in m.d.get('action_items', [])}
    st = m.d.get('structure') or {}
    wp = st.get('workflow_pages') or {}
    wbase = (wp.get('base_url') or 'workflows').rstrip('/'); pages = wp.get('pages', {})
    other = {}
    for w_ in st.get('workflows', []):
        pg = 'index.html' if w_.get('kind') == 'integrated' else pages.get(w_.get('module') or '', pages.get('', ''))
        if pg: other[w_['id']] = f'{wbase}/{pg}#{w_["id"]}'
    if m.module_layout():
        for x in st.get('modules', []):
            a_ = sec.get(str(m.module_no(x['id'])))
            if a_: other[x['id']] = a_
    vbase = ((st.get('visual_pages') or {}).get('base_url') or 'visuals').rstrip('/')
    for v in st.get('visuals', []): other[v['id']] = f"{vbase}/{v['page']}"
    if st.get('wireframes'):                                       # v1.14
        import render_wireframes as rw
        for w_ in st['wireframes']: other[w_['id']] = rw.page_url(m, w_, frm='')
    return sec, frs, fam, figs, ids, other


def cross_link(m, doc):
    sec, frs, fam, figs, ids, other = xref_targets(m)

    def href(tok, kind):
        if kind == 'sec': return sec.get(tok)
        if kind == 'fig': return f'#fig-{tok}' if tok in figs else None
        if tok.startswith('FR-'):
            if tok in frs: return f'#{tok}'
            return sec.get(fam.get(tok[:6], ''))
        if tok[:3] in ('OI-', 'AI-'): return f'#{tok}' if tok in ids else None
        return other.get(tok)

    def sub(text):
        out, i = [], 0
        for mt in XREF.finditer(text):
            g = mt.groups()
            if g[1]: tok, kind, st_ = g[1], 'sec', mt.start(2)
            elif g[3]: tok, kind, st_ = g[3], 'fig', mt.start(4)
            elif g[5]: tok, kind, st_ = 'FR-' + g[5], 'fr', mt.start(6)
            else: tok = next(x for x in (g[4], g[6], g[7]) if x); kind, st_ = 'id', mt.start()
            h = href(tok, kind)
            if not h: continue
            out.append(text[i:st_]); out.append(f'<a class="xref" href="{h}">{text[st_:mt.end()]}</a>'); i = mt.end()
        out.append(text[i:])
        return ''.join(out)

    body_at = doc.find('<main>')
    head, body = doc[:body_at], doc[body_at:]
    parts = re.split(r'(<[^>]+>)', body)
    depth = {t: 0 for t in SKIP_TAGS}
    for k, p in enumerate(parts):
        if p.startswith('<'):
            mt = re.match(r'<(/?)([a-zA-Z0-9]+)', p)
            if mt and mt.group(2).lower() in depth and not p.endswith('/>'):
                depth[mt.group(2).lower()] += -1 if mt.group(1) else 1
        elif p and not any(depth.values()):
            parts[k] = sub(p)
    return head.replace('</style>', 'a.xref{color:inherit;text-decoration:underline;text-decoration-color:#1F5FBF;text-decoration-thickness:1.5px;text-underline-offset:2px}a.xref:hover{color:#1F5FBF}</style>', 1) + ''.join(parts)


def render(master_path, out_path, img_dir=None, write_index=False):
    m = Master.load(master_path)
    meta = m.meta
    img_dir = img_dir or os.path.dirname(os.path.abspath(master_path))
    sessions = m.d['sessions']
    source = '; '.join(f"Session {s['id']} - {s['source']}" for s in sessions) or 'No session yet'
    layman = meta.get('layman', True)
    o = []
    w = o.append

    def table(headers, rows, styles):
        w('<table><thead><tr>' + ''.join(f'<th>{e(h)}</th>' for h in headers) + '</tr></thead><tbody>')
        for r in rows:
            rid = f' id="{e(r[0])}"' if re.fullmatch(r'(OI|AI)-\d+', str(r[0])) else ''
            w(f'<tr{rid}>' + ''.join(f'<td class="{"blue" if styles[i] == "blue" else ""}">{e(c)}</td>'
                               for i, c in enumerate(r)) + '</tr>')
        w('</tbody></table>')

    def urls(t):                     # web addresses inside notes become links (v1.10)
        return re.sub(r'(https?://[^\s)]+[^\s).,;]|downloads/[\w./-]+\.(?:xlsx|docx|pdf))', lambda mm: f'<a href="{mm.group(1)}">{mm.group(1)}</a>', e(t))

    def cell(c):
        c = str(c)
        return f'<a href="{e(c)}">{e(c)}</a>' if re.match(r'(https?://\S+|[\w./-]+\.html)$', c) else e(c)

    def emit(blocks):
        for b in blocks:
            k = b[0]
            if k == 'h1': w(f'<h1 id="{anchor(b[1])}">{e(b[1])}</h1>')
            elif k == 'h2': w(f'<h2 id="{anchor(b[1])}">{e(b[1])}</h2>')
            elif k == 'h3': w(f'<h3 id="{anchor(b[1])}">{e(b[1])}</h3>')
            elif k == 'src': w(f'<p class="src">{e(b[1])}</p>')
            elif k == 'body': w(f'<p>{e(b[1])}</p>')
            elif k == 'note': w(f'<p class="note">{urls(b[1])}</p>')
            elif k == 'label': w(f'<p class="label">{e(b[1])}</p>')
            elif k == 'empty': w(f'<p class="empty">{e(b[1])}</p>')
            elif k == 'table':
                w('<table><thead><tr>' + ''.join(f'<th>{e(h)}</th>' for h in b[1]) + '</tr></thead><tbody>')
                for r, st in zip(b[2], b[4]):
                    w('<tr>' + ''.join(f'<td class="{"" if st[i] == "black" else st[i]}">{cell(c)}</td>' for i, c in enumerate(r)) + '</tr>')
                w('</tbody></table>')

    def para(block):
        kind = block.get('kind', 'body')
        if kind == 'note': w(f'<p class="note">{e(block["text"])}</p>')
        elif kind == 'bullet': w(f'<ul><li>{e(block["text"])}</li></ul>')
        else: w(f'<p>{e(block["text"])}</p>')

    def figure(fig):
        data = base64.b64encode(figure_bytes(fig, img_dir)).decode()
        ext = 'png'
        if fig.get('file', '').lower().endswith(('.jpg', '.jpeg')): ext = 'jpeg'
        pct = round(100 * fig.get('width_emu', 5943600) / 5943600)
        w(f'<figure id="fig-{e(fig["id"])}"><img src="data:image/{ext};base64,{data}" style="width:{pct}%" alt="Figure {e(fig["id"])}">'
          f'<figcaption>Figure {e(fig["id"])} - {e(fig["caption"])}</figcaption></figure>')

    title = f"{meta['project']} - {meta['module']}"
    ver = f"{meta['version']} - {'Final' if meta['status'] == 'Final' else 'Draft'}"
    w('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">')
    w(f'<title>{e(title)} - FRD v{e(meta["version"])}</title><style>{CSS}{wt.head_css(m, "frd")}'
      '.embedded nav.toc,.embedded .bar{display:none}.embedded main{max-width:900px}</style>'
      "<script>if(window.self!==window.top)document.documentElement.classList.add('embedded')</script></head><body>")
    w(f'<div class="bar"><b>{e(title)}</b><span>Functional Requirements Document (FRD)</span></div><div class="wrap">')

    # ---- side TOC
    entries = toc_entries(m)
    w('<nav class="toc">')
    for lvl, t in entries:
        w(f'<a class="l{lvl}" href="#{anchor(t)}">{e(t)}</a>')
    w('</nav><main>')

    # ---- cover
    w('<div class="cover">')
    w(f'<p class="t">{e(meta["project"])}</p><p class="s">{e(meta.get("module_long") or meta["module"])}</p>')
    for lab, val in (('Module:  ', meta['module']), ('System:  ', meta.get('system', '')), ('Source:  ', source),
                     ('Version:  ', ver), ('Status:  ', meta['status']), ('Prepared by:  ', meta['author'])):
        w(f'<p class="m"><b>{e(lab)}</b>{e(val)}</p>')
    sess_ = m.d['sessions']
    conv = frd_new.convention_text(meta.get('layman', True), bool(sess_) and all(x.get('kind') == 'document' for x in sess_))
    css_ = {'black': '', 'blue': 'color:var(--blue);font-style:italic', 'teal': 'color:var(--teal)'}
    w('<div class="conv"><h3>Note on Colour Convention</h3>' + ''.join(
        '<p>' + ''.join((f'<span style="{css_[c]}">{e(t)}</span>' if css_[c] else e(t)) for t, c in para) + '</p>' for para in conv) + '</div>')
    w('</div>')

    # ---- history
    w(f'<h1 class="first" id="{anchor("Document History")}">Document History</h1>')
    rows = [[h['version'], h['date'], h['author'], h['summary']] for h in m.d['history']] or \
           [['0.1', meta['date'], meta['author'], 'Initial draft created from ' + source + '.']]
    table(['Version', 'Date', 'Author', 'Summary of Change'], rows, ['black'] * 4)

    # ---- TOC (in-body, mirrors Word)
    w(f'<h1 id="{anchor("Table of Contents")}">Table of Contents</h1>')
    w('<p class="note">Note: In Microsoft Word, right-click the TOC entries and select Update Field to refresh page numbers.</p>')
    for lvl, t in entries:
        w(f'<p style="margin:{"3px 0 0" if lvl == 1 else "1px 0 1px 20px"};color:var(--navy)"><a style="color:inherit;text-decoration:none" href="#{anchor(t)}">{e(t)}</a></p>')

    # ---- 1 Introduction
    w(f'<h1 id="{anchor("1. Introduction")}">1. Introduction</h1>')
    w(f'<h2 id="{anchor("1.1 Purpose")}">1.1 Purpose</h2><p>{e(m.d["intro"]["purpose"])}</p>')
    for n in m.d['intro'].get('notes', []): w(f'<p class="note">{e(n)}</p>')
    w(f'<h2 id="{anchor("1.2 Scope")}">1.2 Scope</h2><ul>' + ''.join(f'<li>{e(b)}</li>' for b in m.d['intro']['scope']) + '</ul>')
    w(f'<h2 id="{anchor("1.3 Source Sessions")}">1.3 Source Sessions</h2>')
    table(['Session', 'Date / Duration', 'Source', 'Speakers'],
          [[s['id'], s.get('date', ''), s.get('source', ''), s.get('speakers', '')] for s in sessions], ['black'] * 4)
    if m.d['intro'].get('source_note'): w(f'<p class="note">{e(m.d["intro"]["source_note"])}</p>')

    # ---- 2 Definitions
    w(f'<h1 id="{anchor("2. Definitions")}">2. Definitions</h1>')
    table(['Term', 'Meaning'], [[d['term'], d['meaning']] for d in m.d['definitions']], ['black', 'black'])
    if m.d['intro'].get('definitions_note'): w(f'<p class="note">{e(m.d["intro"]["definitions_note"])}</p>')

    # ---- requirement (feature) sections; in module layout they sit inside their module
    def feature(s, nested):
        H, Hs = ('h2', 'h3') if nested else ('h1', 'h2')
        no = m.section_label(s); k = 1
        h = section_heading(m, s)
        w(f'<{H} id="{anchor(h)}">{e(h)}</{H}>')
        src = ', '.join(m.session_label(x) for x in m.section_sessions(s))
        if src: w(f'<p class="src">Source: {e(src)}</p>')
        tl = sv.tag_line(s)
        if tl: w(f'<p class="src"><b>{e(tl)}</b></p>')
        si = sv.shown_in(m, s)
        if si: w(f'<p class="note">{e(si)}</p>')
        w(f'<{Hs} id="{anchor(f"{no}.{k} Overview")}">{no}.{k} Overview</{Hs}>')
        for b in s.get('overview', []): para(b)
        for f in s.get('figures', []): figure(f)
        if layman:
            k += 1
            w(f'<{Hs} class="lay" id="{anchor(f"{no}.{k} Layman Description")}">{no}.{k} Layman Description</{Hs}>')
            caps = s.get('layman', [])
            for i, c in enumerate(caps):
                w(f'<p class="lay"><b>{e(c.get("lead", ""))}</b>{e(c["explanation"])}</p>')
                ref = f'{no}.2{chr(97 + i)}' if len(caps) > 1 else None
                w(f'<p class="ex"><b>{"Example " + ref + ": " if ref else "Example: "}</b>{e(c["example"])}</p>')
        k += 1
        w(f'<{Hs} id="{anchor(f"{no}.{k} Functional Requirements")}">{no}.{k} Functional Requirements</{Hs}>')
        for r in s.get('requirements', []):
            rev = len([x for x in r.get('revisions', []) if x['type'] != 'rejected-alternative'])
            mark = f'<span class="rev">[rev {rev}] </span>' if rev else ''
            cls = 'fr blue' if r.get('kind') == 'blue' else 'fr'
            w(f'<p class="{cls}" id="{e(r["id"])}"><b>{e(r["id"])}: </b>{mark}<span class="t">{e(r["text"])}</span></p>')
            if r.get('source_text'): w(f'<p class="note">Source wording: {e(r["source_text"])}</p>')
        for title, t, msg in feature_parts(m, s):
            k += 1
            tt = f'{no}.{k} {title}'
            w(f'<{Hs} id="{anchor(tt)}">{e(tt)}</{Hs}>')
            if t is None:
                w(f'<p class="empty">{e(msg)}</p>'); continue
            if t.get('note'): w(f'<p class="note">{e(t["note"])}</p>')
            table(t['headers'], t['rows'], t['col_styles'])
            if t.get('after_note'): w(f'<p class="note">{e(t["after_note"])}</p>')
        for a in s.get('amendments', []):
            w(f'<{Hs}>Amendments from Session {e(a["session"])}</{Hs}><p>{e(a["text"])}</p>')

    if m.module_layout():
        emit(sv.front_blocks(m)[0])
        for mod in m.modules_in_order():
            emit(sv.module_head_blocks(m, mod))
            for s in m.module_sections(mod['id']): feature(s, True)
            emit(sv.module_tail_blocks(m, mod))
        emit(sv.visual_blocks(m)[0])
        emit(sv.overall_workflows_blocks(m)[0])
    else:
        for s in m.d['sections']: feature(s, False)
        emit(sv.visual_blocks(m)[0])

    # ---- Open Issues
    oi = f'{next_no(m)}. Open Issues'
    w(f'<h1 id="{anchor(oi)}">{e(oi)}</h1>')
    if not m.d['open_issues'] and m.fixed_template():
        w(f'<p class="empty">{e(m.empty_message(m.d, "open_issues", "No open issue has been raised."))}</p>')
    by = {}
    for x in m.d['open_issues']: by.setdefault(x['session'], []).append(x)
    for sid in sorted(by):
        w(f'<p>From {e(m.session_label(sid))}:</p>')
        rows = []
        for x in by[sid]:
            desc, pri = x['description'], x.get('priority', '')
            if x.get('status') == 'resolved':
                pri = 'Resolved'; desc += f" Resolved in Session {x['resolved_in']}: {x['resolution']}"
            rows.append([x['id'], pri, desc, x.get('owner', '')])
        table(['ID', 'Priority', 'Description', 'Owner'], rows, ['black'] * 4)

    # ---- Queries for the customer (v1.15)
    emit(sv.client_query_blocks(m)[0])

    # ---- Revision trail
    trail = m.revision_trail()
    if not trail and m.fixed_template():
        w(f'<h1 id="{anchor("Appendix A. Revision Trail")}">Appendix A. Revision Trail</h1>')
        w(f'<p class="empty">{e(m.empty_message(m.d, "appendix_a", "No requirement, definition or item has been revised since it was first written."))}</p>')
    if trail:
        w(f'<h1 id="{anchor("Appendix A. Revision Trail")}">Appendix A. Revision Trail</h1>')
        w('<p class="note">Note: Every change to a requirement after it was first written is listed here, oldest first, '
          'with the wording before and after and the reason given in the session. Requirements that have changed carry a grey '
          '[rev N] marker in the body; N is the count of overrides and reverts. Alternatives that were raised and dropped within '
          'a session are recorded as "considered and rejected".</p>')
        for fr_id, sec_no, entries_ in trail:
            w(f'<p>{e(fr_id)} (Section {sec_no})</p>')
            for x in entries_:
                lab = f"Session {x['session']}" + (f" ({x.get('ts')})" if x.get('ts') else '') + f", v{x['version']} - "
                if x['type'] == 'confirmed':
                    txt = f"Confirmed in the session (was { x['previous'] })." + (f" { x['reason'] }" if x.get('reason') and x['reason'] != 'Confirmed in the session.' else '')
                elif x['type'] == 'rejected-alternative':
                    txt = f"Considered and rejected: \"{x['new']}\" Reason: {x['reason']}"
                elif x['type'] == 'revert':
                    txt = (f"Reverted to the Session {x['reverts_to']} wording. Was: \"{x['previous']}\" "
                           f"Now: \"{x['new']}\" Reason: {x['reason']}")
                else:
                    txt = f"Was: \"{x['previous']}\" Now: \"{x['new']}\" Reason: {x['reason']}"
                w(f'<p class="trail"><b>{e(lab)}</b>{e(txt)}</p>')

    # ---- Appendix B provenance
    w(f'<h1 id="{anchor("Appendix B. Requirement Provenance")}">Appendix B. Requirement Provenance</h1>')
    w('<p class="note">Note: Where each requirement came from - the session and the original meeting date it was discussed in, '
      'the transcript timestamp cited, whether it was stated by the client (black) or derived by the analyst (blue), '
      'and how many times it has been revised since. Use it to trace any feature back to its meeting.</p>')
    sess = {x['id']: x for x in m.d['sessions']}
    with_refs = any(r.get('related_refs') for s in m.d['sections'] for r in s.get('requirements', []))
    rows = []
    for s in m.d['sections']:
        for r in s.get('requirements', []):
            sid = r.get('session') or ''
            md = sess.get(sid, {}).get('meeting_date', '') or sess.get(sid, {}).get('date', '')
            revs = [x for x in r.get('revisions', []) if x['type'] != 'rejected-alternative']
            last = f"; last revised S{revs[-1]['session']}" if revs else ''
            if r.get('origin') == 'reference':
                docs = {m.reference(l['ref'])['doc'] for l in r.get('related_refs', [])}
                row = [r['id'], 'Not discussed - ' + ', '.join(m.reference_doc_title(d) for d in sorted(docs)), '', 'reference', f'{len(revs)}{last}']
            else:
                row = [r['id'], f'S{sid} - {md}', r.get('ts', ''), 'analyst' if r.get('kind') == 'blue' else 'stated', f'{len(revs)}{last}']
            if with_refs:
                row.append(', '.join(l['ref'] + ('' if l['relation'] == 'confirms' else f" ({l['relation']})") for l in r.get('related_refs', [])))
            rows.append(row)
    if with_refs:
        table(['Requirement', 'Session - meeting date', 'Timestamp', 'Origin', 'Revisions', 'Related FR (reference)'], rows, ['black'] * 6)
    else:
        table(['Requirement', 'Session - meeting date', 'Timestamp', 'Origin', 'Revisions'], rows, ['black'] * 5)
    # ---- Appendix C action items
    if not m.d.get('action_items') and m.fixed_template():
        w(f'<h1 id="{anchor("Appendix C. Action Items")}">Appendix C. Action Items</h1>')
        w(f'<p class="empty">{e(m.empty_message(m.d, "appendix_c", "No one has committed to a task in the sessions."))}</p>')
    if m.d.get('action_items'):
        w(f'<h1 id="{anchor("Appendix C. Action Items")}">Appendix C. Action Items</h1>')
        w('<p class="note">Note: Tasks that individuals committed to in the sessions, with the person responsible. Items are never removed; '
          'a completed item stays here marked Done with the session in which it was closed.</p>')
        by = {}
        for a in m.d['action_items']: by.setdefault(a['session'], []).append(a)
        for sid in sorted(by):
            w(f'<p>From {e(m.session_label(sid))}:</p>')
            rows = []
            for a in by[sid]:
                st = 'Open' if a.get('status', 'open') == 'open' else f"Done (Session {a.get('closed_in', '')}): {a.get('outcome', '')}"
                task = a['task'] + (f" (S{sid} {a['ts']})" if a.get('ts') else '')
                rows.append([a['id'], task, a.get('owner', ''), a.get('due', '') or '-', st])
            table(['ID', 'Task', 'Owner', 'Due', 'Status'], rows, ['black'] * 5)
    # ---- Appendix D (v1.5)
    emit(sv.appendix_d_blocks(m)[0])
    w('<p class="foot">Confidential - Internal Use Only</p></main></div></body></html>')
    if wt.theme(m) == 'warm': wt.copy_fonts(os.path.dirname(os.path.abspath(out_path)))
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(cross_link(m, '\n'.join(o)))
    if write_index:
        idx = os.path.join(os.path.dirname(os.path.abspath(out_path)), 'index.html')
        if os.path.abspath(out_path) != idx: shutil.copy(out_path, idx)
    return out_path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('out'); ap.add_argument('--img-dir'); ap.add_argument('--index', action='store_true')
    a = ap.parse_args()
    print('rendered', render(a.master, a.out, a.img_dir, a.index))
