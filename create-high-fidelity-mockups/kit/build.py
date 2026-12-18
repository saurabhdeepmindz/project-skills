"""build.py - build the high-fidelity screens of one or more IAs.

    python build.py <build dir> [IA folder ...]        (no folder = every IA folder that has an hf-ia.json)

<build dir>/hf-project.json   project settings (hf_root, product, context, links, fonts_css, date)
<build dir>/assets/           hf-tokens.css (mapped to the client's design system), hf-ui.css, hf-shell.js
<build dir>/<IA folder>/      hf-ia.json + page modules p*.py (+ optional assets/*.css for this IA)

Writes <hf_root>/<IA folder>/: HF-*.html, assets/ (shared + IA css + hf-config.js), index.html (review page) and
wireframe-mapping.html. A variant IA (hf-ia.json "variant_of": "<base folder>") reuses the base folder's page modules.
"""
import importlib, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hfkit
E = hfkit.E


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def shell_config(project, ia):
    sh = dict(project.get('shell', {}))
    sh.update(ia.get('shell', {}))
    sh.setdefault('product', project.get('product', {}))
    sh.setdefault('context', project.get('context', {}))
    sh.setdefault('links', project.get('links', {}))
    sh.setdefault('today', project.get('today', ''))
    sh['ia'] = {'code': ia.get('sid_code') or ia['code'], 'label': ia['label'], 'png': ia.get('ia_png', ''),
                'wireframes': ia.get('wireframes', 'wireframes/'), 'role': ia.get('role', '')}
    return sh


def states_of(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'data-states="([^"]*)"', s)
    return [(x.split(':')[0], x.split(':')[1] if ':' in x else x) for x in (m.group(1) if m else '').split('|') if x]


def index_pages(project, ia, out):
    P = {sid: (f, t, wf, d) for f, t, sid, wf, d, _ in hfkit.PAGES}
    order = [sid for _, _, sid, _, _, _ in hfkit.PAGES]
    meta = ia.get('screens', {})
    def mk(sid, k, default=''):
        base = sid.split('-', 1)[1] if '-' in sid else sid
        return (meta.get(sid) or meta.get(f"{ia['code']}-{base}") or {}).get(k, default)
    font = project.get('fonts_css', '')
    head = (f'<!doctype html><html lang="{project.get("lang", "en")}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{{t}}</title><meta name="robots" content="noindex,nofollow">' + (f'<link rel="stylesheet" href="{font}">' if font else '') +
            '<link rel="stylesheet" href="assets/hf-tokens.css"><link rel="stylesheet" href="assets/hf-ui.css"><style>'
            'body{background:var(--neutral-50)}.wrap{max-width:1440px;margin:0 auto;padding:32px 32px 72px}.hero{background:var(--primary-700);color:#fff}'
            '.hero .wrap{padding-bottom:24px}.hero small{font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--secondary-300)}'
            '.hero h1{color:#fff;margin:6px 0 8px}.hero p{margin:0;max-width:95ch}.hero a{color:#fff}.stripe{height:6px;background:linear-gradient(90deg,var(--secondary-400) 0 33%,var(--primary-400) 33% 66%,var(--primary-500) 66%)}'
            'h2.h{margin:40px 0 12px}.lead{color:var(--text-muted);max-width:100ch}.shot{display:flex;flex-direction:column;gap:8px;padding:20px;text-decoration:none;color:inherit}'
            '.shot b{font:600 var(--fs-4)/24px var(--font-heading);color:var(--primary-700)}.shot p{margin:0;font-size:var(--fs-2);color:var(--text-muted)}ul.list{margin:0;padding-left:20px}'
            '@media (max-width:767px){.wrap{padding:20px 16px 48px}.g-3{grid-template-columns:1fr}}</style></head><body>')
    idx = ia.get('index', {})
    date = ia.get('date') or project.get('date', '')
    links = ' · '.join(f'<a href="{E(h)}"{" target=_blank rel=noopener" if h.endswith(".png") else ""}>{E(l)}</a>' for l, h in
                       [('High-fidelity ↔ wireframe mapping', 'wireframe-mapping.html')] + [tuple(x) for x in idx.get('links', [])])
    cards = ''.join(f'<a class="card shot" href="{E(P[s][0])}">{hfkit.badge("Wireframe " + P[s][2][:3].upper(), "b-success") if P[s][2] else hfkit.badge("New screen", "b-primary")}'
                    f'<b>{E(s)} · {E(mk(s, "title", P[s][1]))}</b><p>{E(P[s][3])}</p></a>' for s in order)
    inv = ''.join(f'<tr><td class="mono">{E(s)}</td><td><a href="{E(P[s][0])}"><b>{E(mk(s, "title", P[s][1]))}</b></a></td><td>{E(mk(s, "source"))}</td><td>{E(mk(s, "workflow"))}</td>'
                  f'<td>{"<a href=" + chr(34) + E(ia.get("wireframes", "wireframes/") + P[s][2]) + chr(34) + " target=_blank rel=noopener>" + E(P[s][2][:3].upper()) + "</a>" if P[s][2] else "-"}</td>'
                  f'<td style="font-size:var(--fs-1)">{" · ".join(f"<a href={chr(34)}{E(P[s][0])}#{E(i)}{chr(34)}>{E(l)}</a>" for i, l in states_of(os.path.join(out, P[s][0])))}</td>'
                  f'<td>{hfkit.badge("Built · " + date, "b-success")}</td></tr>' for s in order)
    def tone(d):
        return 'b-warning' if re.search(r'open|to confirm|T-[0-9]', d, re.I) else 'b-success'
    dec = ''.join(f'<tr><td class="mono">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{hfkit.badge(E(d), tone(d))}</td></tr>'
                  for a, b, c, d in idx.get('decisions', []))
    notes = ''.join(f'<div class="card card-body"><ul class="list">{"".join("<li>" + n + "</li>" for n in col)}</ul></div>' for col in idx.get('notes', []))
    page = head.replace('{t}', E(ia['label'] + ' high-fidelity review')) + f'''<header class="hero"><div class="wrap"><small>{E(project.get('product', {}).get('name', ''))} · High-fidelity mockups · {E(ia['label'])}</small>
<h1>{E(ia['label'])} — all screens for review <span style="font-size:.6em;opacity:.8">({E(date)})</span></h1><p>{idx.get('intro', '')}</p>
<p style="margin-top:12px">{links}</p></div><div class="stripe"></div></header><main class="wrap">
<h2 class="h" style="margin-top:24px">Screens</h2><div class="grid g-3">{cards}</div>
{'<p class="lead" style="margin-top:12px">' + idx['how_to_review'] + '</p>' if idx.get('how_to_review') else ''}
<h2 class="h">Screen inventory and traceability</h2><p class="lead">Each screen with its source, workflow and wireframe, and the states you can open directly.</p>
<div class="card table-wrap"><table class="tbl"><thead><tr><th>ID</th><th>Screen</th><th>Source</th><th>Workflow</th><th>Wireframe</th><th>States</th><th>Status</th></tr></thead><tbody>{inv}</tbody></table></div>
{'<h2 class="h">Decisions and open points</h2><p class="lead">' + idx.get('decisions_intro', 'From the wireframe review of this IA.') + '</p><div class="card table-wrap"><table class="tbl"><thead><tr><th>ID</th><th>Point</th><th>Decision / proposal</th><th>Status</th></tr></thead><tbody>' + dec + '</tbody></table></div>' if dec else ''}
{'<h2 class="h">Design notes</h2><div class="grid g-2">' + notes + '</div>' if notes else ''}
</main></body></html>'''
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
    rows = ''
    for s in order:
        f = P[s][0]; st = states_of(os.path.join(out, f)) or [('', '')]
        for n, (i, l) in enumerate(st):
            first = (f'<td rowspan="{len(st)}" class="mono">{E(s)}</td><td rowspan="{len(st)}"><a href="{E(f)}"><b>{E(mk(s, "title", P[s][1]))}</b></a></td>'
                     f'<td rowspan="{len(st)}">{"<a class=mono href=" + chr(34) + E(ia.get("wireframes", "wireframes/") + P[s][2]) + chr(34) + " target=_blank rel=noopener>" + E(P[s][2]) + "</a>" if P[s][2] else "-"}</td>') if n == 0 else ''
            rows += f'<tr>{first}<td><a href="{E(f)}#{E(i)}">{E(l)}</a></td></tr>'
    mp = head.replace('{t}', E(ia['label'] + ' HF ↔ wireframe mapping')) + f'''<header class="hero"><div class="wrap"><small>{E(project.get('product', {}).get('name', ''))} · {E(ia['label'])}</small><h1>High-fidelity ↔ wireframe mapping</h1>
<p>Each high-fidelity screen, the wireframe it was built from, and a deep link to every state (the same state ids as the wireframe).</p><p style="margin-top:12px"><a href="index.html">← All {E(ia['label'])} screens</a></p></div><div class="stripe"></div></header>
<main class="wrap"><div class="card table-wrap" style="margin-top:24px"><table class="tbl"><thead><tr><th>ID</th><th>High-fidelity screen</th><th>Wireframe</th><th>State (deep link)</th></tr></thead><tbody>{rows}</tbody></table></div>
{'<p class="lead" style="margin-top:16px">' + idx['mapping_note'] + '</p>' if idx.get('mapping_note') else ''}</main></body></html>'''
    open(os.path.join(out, 'wireframe-mapping.html'), 'w', encoding='utf-8').write(mp)


def build_ia(bdir, folder, project):
    ia = load(os.path.join(bdir, folder, 'hf-ia.json'))
    ia.setdefault('folder', folder)
    base = ia.get('variant_of') or folder
    if ia.get('variant_of'):
        b = load(os.path.join(bdir, base, 'hf-ia.json'))
        ia['base_code'] = b['code']
        for k in ('pages', 'screens'):
            ia.setdefault(k, b.get(k))
    out = os.path.normpath(os.path.join(bdir, project['hf_root'], folder))
    hfkit.IA.clear(); hfkit.IA.update(ia); hfkit.PROJECT.clear(); hfkit.PROJECT.update(project); hfkit.OUT = out; hfkit.PAGES.clear()
    os.makedirs(os.path.join(out, 'assets'), exist_ok=True)
    for a in ('hf-tokens.css', 'hf-ui.css', 'hf-shell.js'):
        shutil.copy2(os.path.join(bdir, 'assets', a), os.path.join(out, 'assets', a))
    css = []
    for d in (os.path.join(bdir, base, 'assets'), os.path.join(bdir, folder, 'assets')):
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.endswith('.css'):
                    shutil.copy2(os.path.join(d, f), os.path.join(out, 'assets', f))
                    if f not in css: css.append(f)
    ia['css'] = css; hfkit.IA['css'] = css
    with open(os.path.join(out, 'assets', 'hf-config.js'), 'w', encoding='utf-8') as f:
        f.write('/* generated by build.py from hf-project.json + hf-ia.json - edit those, not this file */\nwindow.HF_CONFIG = ' +
                json.dumps(shell_config(project, ia), ensure_ascii=False, indent=1) + ';\n')
    pdir = os.path.join(bdir, base)
    sys.path.insert(0, pdir)
    try:
        for mod in ia['pages']:
            if mod in sys.modules: del sys.modules[mod]
            importlib.import_module(mod)
    finally:
        sys.path.remove(pdir)
    index_pages(project, ia, out)
    print(f"{folder}: {len(hfkit.PAGES)} screens, {sum(len(states_of(os.path.join(out, p[0]))) for p in hfkit.PAGES)} states -> {out}")
    return list(hfkit.PAGES)


def main(bdir, *folders):
    bdir = os.path.abspath(bdir)
    project = load(os.path.join(bdir, 'hf-project.json'))
    folders = folders or sorted(d for d in os.listdir(bdir) if os.path.isfile(os.path.join(bdir, d, 'hf-ia.json')))
    for f in folders:
        build_ia(bdir, f, project)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(*sys.argv[1:])
