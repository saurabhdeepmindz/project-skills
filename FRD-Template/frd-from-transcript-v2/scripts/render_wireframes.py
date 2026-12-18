"""
render_wireframes.py - role-wise wireframes as web pages (v1.14).

    python3 render_wireframes.py <master.json> <site>/wireframes

Wireframes come after the Information Architecture: one item per screen in structure.wireframes, each mapped to
the IA screens it covers (`ia`: [[visual id, screen name], ...]; '#login' / '#dashboard' for the login and landing
pages), with role access, FR ids, a spec (headline, intro, url, numbered callouts, what is deliberately missing)
and, once drawn, a screen component. Customer queries (structure.customer_queries, CQ-01 ..) record what the
customer must answer and the assumption the screen is drawn on.

Configuration - structure.wireframe_pages:
    {"base_url": "wireframes",                       # where the pages are published (relative or absolute)
     "src": "wireframes-src",                        # project folder (relative to the master) with theme.css,
                                                     #   shared *.jsx and screens/<WF-id>.jsx
     "design_system": {"src": "<folder>", "css": "styles.css", "bundle": "_ds_bundle.js", "ns": "<global>",
                       "copy": ["styles.css", "tokens", "_ds_bundle.js", "assets"]},   # optional
     "product": {"name": "...", "sub": "...", "host": "app.example.com", "logo": "ds/assets/logo.png"},
     "style_guide": "<path to the client's style guide PDF / HTML>",                 # optional; published with the pages
     "group_icons": {"Order Generation": "list-checks", ...}, "footer": "...", "chips": ["Responsive web app"]}

Writes, into the output folder: one page per wireframe (drawn or still to draw), index.html (role x screen matrix,
gaps), customer-inputs.html (register), wf-data.js (everything generated from the master), _wf/ (runtime, offline
React / Babel / Lucide, fonts), ds/ (the design system copy, web fonts made local) and kit/ (the project folder).
Every page works offline. The page shows the screen in a device frame (Desktop 1440 / Tablet 1024 / Mobile 390),
with a Wireframe / Annotated switch and a role switch; the annotated view adds callouts, the customer queries
(dotted amber outline on the screen), and the feature / workflow / role mapping.
"""
import os, re, sys, json, html, shutil, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from frd_model import Master
import web_theme as wt

E = lambda t: html.escape(str(t), quote=True)
ASSETS = os.path.normpath(os.path.join(HERE, '..', 'assets', 'wireframes'))
ACCESS_ORDER = {'Full': 0, 'Edit': 1, 'Approve': 2, 'View': 3}


# ------------------------------------------------------------------ model helpers (also used by other renderers)
def cfg(m):
    return (m.structure().get('wireframe_pages') or {})


def page_url(m, wf, frm='wireframes', role=None):
    """URL of a wireframe page as seen from a sibling folder (frm='visuals'/'workflows'), from the site root (frm='')
    or absolute when base_url is a full address."""
    b = (cfg(m).get('base_url') or 'wireframes').rstrip('/')
    q = f'?role={role}' if role else ''
    if frm: return f"../{b.rsplit('/', 1)[-1]}/{wf['page']}{q}"      # sibling pages link relatively, also when hosted
    return f"{b}/{wf['page']}{q}"


def ia_visuals(m):
    return [v for v in m.visuals() if v['kind'] == 'ia']


def ia_screens(v):
    """[(group name, screen dict)] of one IA, in menu order."""
    return [(g['name'], s) for g in (v.get('spec') or {}).get('groups', []) for s in g.get('screens', [])]


def lookup(m):
    """{(visual id, screen name lower): wf} including '#login' / '#dashboard' and '*' wildcards."""
    out = {}
    for w in m.wireframes():
        for vid, name in w.get('ia', []):
            out[(vid, name.lower())] = w
    return out


def wireframe_for(m, vid, name, _lk=None):
    lk = _lk or lookup(m)
    return lk.get((vid, name.lower())) or lk.get(('*', name.lower()))


FR_TOKEN = re.compile(r'FR-(\d{3})(\.\d+)?|(?<![\w.-])(\d{3}\.\d+)\b')


def fr_tokens(text):
    """FR ids in a text, expanding the short form ('FR-023.1, 023.7' -> FR-023.1, FR-023.7)."""
    out = []
    for a, b, c in FR_TOKEN.findall(text or ''):
        out.append(f'FR-{a}{b}' if a else f'FR-{c}')
    return out


def covered_ia(m, w):
    """[(visual, group, screen)] that this wireframe covers."""
    out = []
    for v in ia_visuals(m):
        for g, s in ia_screens(v):
            if [v['id'], s['name']] in [list(x) for x in w.get('ia', [])] or ['*', s['name']] in [list(x) for x in w.get('ia', [])]:
                out.append((v, g, s))
    return out


def mapping(m, w):
    cov = covered_ia(m, w)
    frs = list(w.get('fr_ids', []))
    for _, _, s in cov:
        for line in s.get('frd', []): frs += fr_tokens(line)
    frs = list(dict.fromkeys(frs))
    fam_sec = {f: s for s in m.d['sections'] for f in s.get('fr_ids', [])}
    feats = {}
    for fr in frs:
        fam = fr[:6]
        s = fam_sec.get(fam)
        if not s: continue
        f = feats.setdefault(fam, {'family': fam, 'title': s['title'].split(':', 1)[-1].strip(), 'section': f"Section {m.section_label(s)}", 'frs': []})
        if fr != fam and fr not in f['frs']: f['frs'].append(fr)
    names = {s['name'].lower() for _, _, s in cov} | {w['id'].lower()} | {x.lower() for x in w.get('also_named', [])}
    existing = {x.lower() for x in w.get('existing', [])}
    all_names = {s['name'].lower() for v in ia_visuals(m) for _, s in ia_screens(v)}
    wfs = []
    for x in m.structure().get('workflows', []):
        steps = []
        for st in x.get('steps', []):
            refs = (st.get('refs') or '').lower()
            parts = [p.strip() for p in re.split(r'[·,;]', refs)]
            named = any(n in parts or (len(n) > 4 and n in refs) for n in names)
            by_id = any(e in parts for e in existing) and not any(n in refs for n in all_names)   # an S0n id only when no IA screen is named
            if named or by_id:
                steps.append({'step': st['id'], 'text': st.get('text', '')})
        if steps: wfs.append({'id': x['id'], 'title': x['title'], 'steps': steps})
    return {'features': sorted(feats.values(), key=lambda f: f['family']), 'workflows': wfs}


def wireframe_roles(m, wf_id):
    return [r['id'] for r in roles_of(m, m.item('wireframes', wf_id))]


def roles_of(m, w):
    """[{id, name, access, assumed, ia: [{visual, path}]}] - every actor whose IA reaches this screen."""
    acc = w.get('access', {})
    out, seen = [], {}
    for v in ia_visuals(m):
        spec = v.get('spec') or {}
        hits = []
        for vid, name in w.get('ia', []):
            if vid not in (v['id'], '*'): continue
            if name == '#login': hits.append(spec.get('login') or 'Login')
            elif name == '#dashboard': hits.append((spec.get('dashboard') or {}).get('title') or 'Landing page')
            else:
                hits += [f"{g} > {s['name']}" for g, s in ia_screens(v) if s['name'].lower() == name.lower()]
        if not hits: continue
        for a in v.get('roles', [v.get('role')]):
            if a in seen: seen[a]['ia'] += [{'visual': v['id'], 'path': h} for h in hits]; continue
            r = {'id': a, 'name': m.item('actors', a)['name'], 'access': acc.get(a, 'Full'),
                 'assumed': a not in w.get('access_stated', []) or acc.get(a, 'Full') != 'Full', 'ia': [{'visual': v['id'], 'path': h} for h in hits]}
            seen[a] = r; out.append(r)
    return out


def role_menus(m):
    """{actor id: {name, user, ia, landing, landingName, menu: [{group, icon, items: [{name, wf}]}]}} from the IAs."""
    lk = lookup(m); icons = cfg(m).get('group_icons', {})
    out = {}
    caps = []
    for v in sorted(ia_visuals(m), key=lambda x: x.get('ia_kind') == 'capability'):   # v2.4: sign-in IAs first
        spec = v.get('spec') or {}
        menu = []
        for g in spec.get('groups', []):
            items, seen = [], set()
            for s in g.get('screens', []):
                w = wireframe_for(m, v['id'], s['name'], lk)
                key = w['id'] if w else s['name']
                if key in seen: continue
                seen.add(key)
                items.append({'name': (w['title'] if w and w.get('menu_title_from_wf') else s['name']), 'wf': w['id'] if w else None})
            menu.append({'group': g['name'], 'icon': icons.get(g['name'], 'folder'), 'items': items})
        land = wireframe_for(m, v['id'], '#dashboard', lk)
        if v.get('ia_kind') == 'capability':           # v2.4: a capability adds its menu groups to the IAs it is reached from
            caps.append((v, menu)); continue
        for a in v.get('roles', [v.get('role')]):
            act = m.item('actors', a)
            out[a] = {'name': v['title'].replace('Information architecture - ', ''), 'actor': act['name'], 'user': act['name'].split(' (')[0],
                      'ia': v['id'], 'landing': land['id'] if land else None, 'landingName': (spec.get('dashboard') or {}).get('title', 'Home'), 'menu': menu}
    for v, menu in caps:
        targets = [a for a, r in out.items() if r['ia'] in v.get('reached_from', [])] or list(v.get('roles') or [v.get('role')])
        for a in targets:
            if a in out: out[a]['menu'] = out[a]['menu'] + [g for g in menu if g['group'] not in {x['group'] for x in out[a]['menu']}]
            else:
                act = m.item('actors', a)
                out[a] = {'name': v['title'], 'actor': act['name'], 'user': act['name'].split(' (')[0], 'ia': v['id'], 'landing': None, 'landingName': 'Home', 'menu': menu}
    return out


def role_order(m, v):
    """The wireframes of one IA in menu order: login, landing page, then each menu group (merged screens once),
    with gap wireframes placed after the group they belong to (`after`: [visual, group])."""
    lk = lookup(m); out = []
    def add(w):
        if w and w['id'] not in [x['id'] for x in out]: out.append(w)
    add(wireframe_for(m, v['id'], '#login', lk)); add(wireframe_for(m, v['id'], '#dashboard', lk))
    for g in (v.get('spec') or {}).get('groups', []):
        for s in g.get('screens', []): add(wireframe_for(m, v['id'], s['name'], lk))
        for w in m.wireframes('gap'):
            if list(w.get('after', [])) == [v['id'], g['name']]: add(w)
    return out


def drawn(m, w, src):
    return bool(src) and os.path.exists(os.path.join(src, 'screens', f"{w['id']}.jsx"))


def links(m, frd):
    """Display text -> href, for every reference a wireframe page may show."""
    import render_visuals as rv
    rv.set_links(m, frd)
    out = {}
    if not frd: return out
    for s in m.d['sections']:
        lab = m.section_label(s)
        h = rv.ref_href(str(lab))
        if h: out[f'Section {lab}'] = h
        for f in s.get('fr_ids', []):
            h = rv.ref_href(f)
            if h: out[f] = h
        for r in s.get('requirements', []): out[r['id']] = f"{frd}#{r['id']}"
    for o in m.d['open_issues']: out[o['id']] = f"{frd}#{o['id']}"
    for k, h in rv.LINKS.get('wf', {}).items(): out[k] = h
    for v in m.visuals(): out[v['id']] = f"../visuals/{v['page']}"
    for w in m.wireframes(): out[w['id']] = w['page']
    return out


# ------------------------------------------------------------------ data for the pages
def data(m, src):
    c = cfg(m); st = m.structure()
    frd_url = (st.get('visual_pages') or {}).get('frd_url', '')
    frd = ('../' + frd_url.rsplit('/', 1)[-1]) if frd_url else ''
    mods = {x['id']: x['name'] for x in st.get('modules', [])}
    menus = role_menus(m)
    wfs = {}
    meta = m.meta
    for w in m.wireframes():
        cov = covered_ia(m, w)
        sp = w.get('spec') or {}
        roles = sorted(roles_of(m, w), key=lambda r: ACCESS_ORDER.get(r['access'], 9))
        funcs = [f for _, _, s in cov for f in s.get('functions', [])] or sp.get('functions', [])
        chips = [f"Prepared by {meta.get('vendor', '')}".strip(), w['id']] + ([f"{w['module']} {mods.get(w['module'], '')}"] if w.get('module') else []) + \
                list(c.get('chips', [])) + [f"FRD v{meta.get('version', '')}", {'stated': 'Stated', 'analyst': 'Assumed - confirm', 'indicative': 'Indicative',
                'depends': 'Depends on client input', 'differs': 'Differs from source'}.get(w.get('status'), w.get('status', ''))]
        wfs[w['id']] = {'id': w['id'], 'title': w['title'], 'kind': w.get('kind', 'screen'), 'module': w.get('module', ''),
                        'module_name': (f"{w['module']} {mods.get(w['module'], '')}" if w.get('module') else ''),
                        'group': sp.get('group', ''), 'headline': sp.get('headline', ''), 'intro': sp.get('intro', ''), 'url': sp.get('url', ''),
                        'device': sp.get('device', 'desktop'), 'items': sp.get('items', []), 'missing': sp.get('missing'), 'note': sp.get('note', ''),
                        'chips': [x for x in chips if x], 'functions': funcs, 'batch': w.get('batch'), 'drawn': drawn(m, w, src),
                        'roles': roles, 'mapping': mapping(m, w), 'queries': [q['id'] for q in st['customer_queries'] if q['wf'] == w['id']],
                        'page': w['page'], 'states': sp.get('states', []), 'hf': w.get('hf') or {}}
    qs = {q['id']: dict(q) for q in st['customer_queries']}
    ds = c.get('design_system') or {}
    return {'product': c.get('product', {}), 'footer': c.get('footer', ''), 'roles': menus, 'wireframes': wfs, 'queries': qs,
            'links': links(m, frd), 'ds_ns': ds.get('ns', ''), 'frd': frd}


# ------------------------------------------------------------------ copying the runtime
def _copy_tree(src, dst):
    if os.path.isdir(src):
        if os.path.exists(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst)
    elif os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)


GOOGLE = re.compile(r'@import\s+url\(["\']?https://fonts\.googleapis\.com[^)]*\)\s*;?')


def copy_runtime(m, out, master_dir):
    rt = os.path.join(out, '_wf')
    os.makedirs(rt, exist_ok=True)
    _copy_tree(os.path.join(ASSETS, 'vendor'), os.path.join(rt, 'vendor'))
    for f in ('WfKit.jsx', 'wf.css'): shutil.copyfile(os.path.join(ASSETS, f), os.path.join(rt, f))
    wt.copy_fonts(rt)
    open(os.path.join(rt, 'fonts.css'), 'w').write(fonts_css('fonts/'))
    c = cfg(m)
    ds = c.get('design_system') or {}
    if ds.get('src'):
        dsrc = os.path.normpath(os.path.join(master_dir, ds['src']))
        for item in ds.get('copy', [ds.get('css', 'styles.css'), 'tokens', ds.get('bundle', ''), 'assets']):
            if item: _copy_tree(os.path.join(dsrc, item), os.path.join(out, 'ds', item))
        for root, _, files in os.walk(os.path.join(out, 'ds')):            # offline: web fonts come from _wf/fonts.css
            for f in files:
                if f.endswith('.css'):
                    p = os.path.join(root, f); t = open(p, encoding='utf-8').read()
                    if GOOGLE.search(t): open(p, 'w', encoding='utf-8').write(GOOGLE.sub('/* web fonts: served locally from _wf/fonts.css */', t))
    sg = c.get('style_guide')                                         # v1.14.2: the client's style guide, published with the pages
    if sg:
        sgp = os.path.normpath(os.path.join(master_dir, sg))
        if os.path.exists(sgp): shutil.copyfile(sgp, os.path.join(out, os.path.basename(sgp)))
    src = os.path.normpath(os.path.join(master_dir, c['src'])) if c.get('src') else ''
    if src and os.path.isdir(src): _copy_tree(src, os.path.join(out, 'kit'))
    return src


def fonts_css(prefix):
    faces = wt.font_faces(prefix)
    for fam, stem, ws in (('Barlow Semi Condensed', 'barlow-semi-condensed', (500, 600, 700)), ('IBM Plex Mono', 'ibm-plex-mono', (400, 500, 600))):
        for wgt in ws:
            if os.path.exists(os.path.join(wt.FONT_SRC, f'{stem}-latin-{wgt}-normal.woff2')):
                faces += (f"@font-face{{font-family:'{fam}';font-style:normal;font-display:swap;font-weight:{wgt};"
                          f"src:url({prefix}{stem}-latin-{wgt}-normal.woff2) format('woff2');unicode-range:{wt.LATIN}}}")
    return faces


# ------------------------------------------------------------------ pages
def head(m, title, src_dir):
    c = cfg(m); ds = c.get('design_system') or {}
    css = ['_wf/fonts.css'] + ([f"ds/{ds.get('css', 'styles.css')}"] if ds.get('src') else []) + ['_wf/wf.css'] + \
          (['kit/theme.css'] if src_dir and os.path.exists(os.path.join(src_dir, 'theme.css')) else [])
    js = ['_wf/vendor/lucide.min.js', '_wf/vendor/react.production.min.js', '_wf/vendor/react-dom.production.min.js', '_wf/vendor/babel.min.js'] + \
         ([f"ds/{ds['bundle']}"] if ds.get('src') and ds.get('bundle') else []) + ['wf-data.js']
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title>' + ''.join(f'<link rel="stylesheet" href="{x}">' for x in css) +
            f"<script>window.SC_ASSET_BASE='ds';</script>" + ''.join(f'<script src="{x}"></script>' for x in js) + '</head>')


def shared_jsx(src_dir):
    if not src_dir or not os.path.isdir(src_dir): return []
    return sorted(f for f in os.listdir(src_dir) if f.endswith('.jsx'))


def wf_page(m, w, src_dir):
    scripts = ['_wf/WfKit.jsx'] + [f'kit/{f}' for f in shared_jsx(src_dir)]
    if drawn(m, w, src_dir): scripts.append(f"kit/screens/{w['id']}.jsx")
    return (head(m, f"{w['id']} {w['title']}", src_dir) + '<body class="wf-doc"><div id="root"></div>' +
            ''.join(f'<script type="text/babel" src="{s}"></script>' for s in scripts) +
            f'<script type="text/babel">WFBoot({json.dumps(w["id"])});</script></body></html>')


def acc_cell(r):
    if not r: return ''
    return f'<span class="wf-acc {E(r["access"].lower())}">{E(r["access"])}</span>' + (' <small title="assumed - confirm">*</small>' if r['assumed'] else '')


def gaps(m):
    """Swimlane human steps that name no IA screen and no wireframe: candidate new screens."""
    names = {s['name'].lower() for v in ia_visuals(m) for _, s in ia_screens(v)} | {w['id'].lower() for w in m.wireframes()} | {w['title'].lower() for w in m.wireframes()}
    out = []
    for x in m.structure().get('workflows', []):
        if x.get('kind') == 'integrated': continue          # scenario steps name workflows, not screens
        for st in x.get('steps', []):
            if st.get('kind') != 'human': continue
            refs = (st.get('refs') or '').lower()
            if not any(n and n in refs for n in names):
                out.append((x['id'], st['id'], st.get('text', ''), st.get('refs', '')))
    return out


def index_page(m, D, src_dir):
    vis = ia_visuals(m)
    cols = []
    for v in vis:
        for a in v.get('roles', [v.get('role')]): cols.append((v, a))
    ws = []
    for v in vis:
        for w in role_order(m, v):
            if w['id'] not in [x['id'] for x in ws]: ws.append(w)
    ws += [w for w in m.wireframes() if w['id'] not in [x['id'] for x in ws]]
    rows = []
    for w in ws:
        d = D['wireframes'][w['id']]
        rmap = {r['id']: r for r in d['roles']}
        st = 'gap' if w.get('kind') == 'gap' else ('done' if d['drawn'] else 'todo')
        stl = {'gap': 'new screen', 'done': 'drawn', 'todo': f"to draw{' · batch ' + str(w['batch']) if w.get('batch') else ''}"}[st]
        rows.append(f'<tr><td style="white-space:nowrap"><a href="{E(w["page"])}">{E(w["id"])}</a></td><td>{E(w["title"])}'
                    + (f'<div style="font-size:12.5px;color:var(--wf-muted)">{E(w.get("note", ""))}</div>' if w.get('kind') == 'outside' else '')
                    + f'</td><td>{E(w.get("module", ""))}</td>'
                    + ''.join(f'<td class="c">{acc_cell(rmap.get(a))}</td>' for v, a in cols)
                    + f'<td><span class="wf-st {st}">{E(stl)}</span></td><td class="c">{len(d["queries"]) or ""}</td></tr>')
    head_cells = ''.join(f'<th class="c" title="{E(v["title"])}">{E(m.item("actors", a)["name"].split(" (")[0])}</th>' for v, a in cols)
    g = gaps(m)
    unmapped = [(v['id'], gname, s['name']) for v in vis for gname, s in ia_screens(v) if not wireframe_for(m, v['id'], s['name'])]
    n_drawn = sum(1 for w in ws if D['wireframes'][w['id']]['drawn'])
    body = (f'<div class="wf-index"><div class="wf-eyebrow">Wireframes · {E(m.meta.get("project", ""))}</div><h1>Role &times; screen matrix</h1>'
            f'<p class="lead">{len(ws)} screens across {len(cols)} roles, {n_drawn} drawn so far. Each row is one wireframe; a cell gives the '
            'access that role has (Full, Approve, View). An asterisk marks access assumed from the Information Architecture and still to be '
            'confirmed by the customer. Open a role in the left menu to walk its screens in menu order.</p>'
            f'<div class="wf-matrix"><table><thead><tr><th>Id</th><th>Screen</th><th>Module</th>{head_cells}<th>Status</th><th class="c">Inputs</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            '<div class="wf-sec"><h2>Gaps</h2><p class="lead">How a missing screen is found: a workflow step that names no screen of the '
            'Information Architecture, or an IA screen with no wireframe.</p>'
            + (('<table class="wf-t"><thead><tr><th>Workflow</th><th>Step</th><th>What happens</th><th>Refers to</th></tr></thead><tbody>' +
                ''.join(f'<tr><td><a href="{E(D["links"].get(a, "#"))}" target="_top">{E(a)}</a></td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d_)}</td></tr>' for a, b, c, d_ in g) +
                '</tbody></table>') if g else '<p>Every human workflow step names a screen.</p>')
            + ((f'<p style="margin-top:14px"><b>IA screens with no wireframe:</b> ' + ', '.join(f"{E(a)} {E(b)} &gt; {E(c)}" for a, b, c in unmapped) + '</p>') if unmapped else '')
            + '</div></div>')
    return head(m, 'Wireframes - role x screen matrix', src_dir) + f'<body class="wf-doc">{body}</body></html>'


def ia_index_name(v):
    return f"ia-{v['id'].lower()}.html"


def _ia_wf_page(m, wid):
    """The generated IA workflow page (and anchor) of a workflow, or '' for a workflow that is not in an IA group."""
    st = m.structure(); w = next((x for x in st.get('workflows', []) if x['id'] == wid), None)
    if not w or not w.get('ia_group'): return ''
    g = next((x for x in (st.get('ia_workflows') or {}).get('groups', []) if x['id'] == w['ia_group']), None)
    if not g: return ''
    fn = os.path.basename(g.get('url') or 'ia-' + re.sub(r'[^a-z0-9]+', '-', g['id'].lower()).strip('-') + '.html').split('#')[0]
    return f'../workflows/{fn}#{wid}'


def ia_index_page(m, D, v, src_dir):
    """v2.2: one index per information architecture: its screens in menu order, access, status, the workflows that use each."""
    ws = role_order(m, v); a = (v.get('roles') or [v.get('role')])[0]
    sp = v.get('spec') or {}
    grp = {}
    for w in ws:
        gname = '-'
        for vid, name in w.get('ia', []):
            if vid != v['id'] and vid != '*': continue
            if name == '#login': gname = 'Sign in'
            elif name == '#dashboard': gname = 'Landing page'
            else:
                gname = next((g['name'] for g in sp.get('groups', []) if any(s['name'] == name for s in g.get('screens', []))), gname)
            break
        grp.setdefault(gname, []).append(w)
    rows = []
    for gname, lst in grp.items():
        rows.append(f'<tr class="grp"><td colspan="6"><b>{E(gname)}</b></td></tr>')
        for w in lst:
            d = D['wireframes'][w['id']]
            rmap = {r['id']: r for r in d['roles']}
            wfs = ', '.join((f'<a href="{E(_ia_wf_page(m, y["id"]))}" target="_top">{E(y["id"])}</a>' if _ia_wf_page(m, y['id']) else E(y['id'])) for y in mapping(m, w)['workflows']) or '-'
            st = 'done' if d['drawn'] else 'todo'
            rows.append(f'<tr><td style="white-space:nowrap"><a href="{E(w["page"])}?role={E(a)}">{E(w["id"])}</a></td><td>{E(w["title"])}</td>'
                        f'<td class="c">{acc_cell(rmap.get(a))}</td><td>{wfs}</td><td><span class="wf-st {st}">{"drawn" if d["drawn"] else "to draw"}</span></td>'
                        f'<td class="c">{len(d["queries"]) or ""}</td></tr>')
    g = next((x for x in (m.structure().get('ia_workflows') or {}).get('groups', []) if x.get('visual') == v['id']), None)
    wlink = ''
    if g:
        fn = os.path.basename(g.get('url') or 'ia-' + re.sub(r'[^a-z0-9]+', '-', g['id'].lower()).strip('-') + '.html').split('#')[0]
        wlink = f' · <a href="../workflows/{E(fn)}" target="_top">Workflows of this IA</a>'
    anames = {x['id']: x['name'] for x in m.structure().get('actors', [])}
    vt = {x['id']: (x.get('ia_label') or x['title']) for x in ia_visuals(m)}
    rmap = (f'<p class="lead">Roles: {E(", ".join(anames.get(r, r) for r in (v.get("roles") or [v.get("role")])))} · '
            f'{"Capability - reached from " + E(", ".join(vt.get(x, x) for x in v.get("reached_from", []))) if v.get("ia_kind") == "capability" else "Signs in"}'
            f'{" · Variant of " + E(vt.get(v["variant_of"], v["variant_of"])) if v.get("variant_of") else ""}</p>')   # v2.4 IA-role map
    body = (f'<div class="wf-index"><div class="wf-eyebrow">Wireframes · {E(m.meta.get("project", ""))}</div><h1>{E(v.get("ia_label") or v["title"])} - screens</h1>'
            f'{rmap}<p class="lead">{E(v.get("overview") or "")} {len(ws)} screens in menu order; landing page: {E(v.get("landing") or "-")}.'
            f'{wlink} · <a href="index.html">Role &times; screen matrix</a></p>'
            '<div class="wf-matrix"><table><thead><tr><th>Id</th><th>Screen</th><th class="c">Access</th><th>Used in workflows</th><th>Status</th><th class="c">Inputs</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div>')
    return head(m, f'{v["title"]} - wireframe index', src_dir) + f'<body class="wf-doc">{body}</body></html>'


def register_page(m, D, src_dir):
    qs = m.structure()['customer_queries']
    by_role = {}
    for q in qs:
        for r in D['wireframes'][q['wf']]['roles']: by_role.setdefault(r['id'], []).append(q)
    def card(q):
        w = D['wireframes'][q['wf']]
        return (f'<div class="wf-cq" id="{E(q["id"])}"><h3><code>{E(q["id"])}</code>{E(q["area"])}</h3><dl>'
                f'<dt>Screen</dt><dd><a href="{E(w["page"])}?view=annotated#{E(q["id"])}">{E(w["id"])} {E(w["title"])}</a></dd>'
                f'<dt>Question</dt><dd>{E(q["question"])}</dd><dt>Assumed</dt><dd>{E(q["assumption"])}</dd>'
                + (f'<dt>Related</dt><dd>{E(q["oi"])}</dd>' if q.get('oi') else '')
                + f'<dt>Status</dt><dd>{"Answered - " + E(q.get("answer", "")) if q.get("status") == "answered" else "Open"}</dd></dl></div>')
    n_open = sum(1 for q in qs if q.get('status') != 'answered')
    body = (f'<div class="wf-index"><div class="wf-eyebrow">Wireframes · {E(m.meta.get("project", ""))}</div><h1>Inputs needed from the customer</h1>'
            f'<p class="lead">{len(qs)} questions, {n_open} open. Each screen was drawn on the assumption shown, so nothing waits for the '
            'answer - but the answer may change the screen. On the screen itself each one is outlined with a dotted amber line '
            '(Annotated wireframe view). Answers are taken into the next FRD run.</p>'
            '<p><a class="wf-open" href="customer-inputs.csv" download>Download all inputs (CSV, opens in Excel)</a></p>'
            + (''.join(card(q) for q in qs) if qs else '<p>No customer inputs recorded yet.</p>'))
    for a, lst in by_role.items():
        body += (f'<div class="wf-sec" id="role-{E(a)}"><h2>{E(m.item("actors", a)["name"])}</h2><p class="lead">{len(lst)} input(s) on the screens of this role.</p>'
                 + ''.join(f'<div><a href="#{E(q["id"])}"><code>{E(q["id"])}</code></a> {E(q["area"])} - {E(D["wireframes"][q["wf"]]["title"])}</div>' for q in lst) + '</div>')
    return head(m, 'Inputs needed from the customer', src_dir) + f'<body class="wf-doc">{body}</div></body></html>'


def handover(m, D):
    """v2.4: everything the high-fidelity step needs, in one file: the IA <-> role map, the screens per IA in menu order
    with their states, access, queries and the proposed high-fidelity id, and the customer queries."""
    st = m.structure(); anames = {x['id']: x['name'] for x in st.get('actors', [])}
    ias = []
    for v in ia_visuals(m):
        ias.append({'id': v['id'], 'label': v.get('ia_label') or v['title'], 'code': v.get('hf_code', ''), 'roles': [{'id': r, 'name': anames.get(r, r)} for r in (v.get('roles') or [v.get('role')])],
                    'ia_kind': v.get('ia_kind', 'signin'), 'reached_from': v.get('reached_from', []), 'variant_of': v.get('variant_of', ''),
                    'landing': v.get('landing', ''), 'index': ia_index_name(v), 'screens': [w['id'] for w in role_order(m, v)]})
    screens = {}
    for wid, d in D['wireframes'].items():
        screens[wid] = {k: d[k] for k in ('id', 'title', 'kind', 'group', 'headline', 'page', 'states', 'hf', 'queries', 'drawn', 'batch')}
        screens[wid]['roles'] = [{'id': r['id'], 'name': r['name'], 'access': r['access']} for r in d['roles']]
        src_w = next((w for w in m.wireframes() if w['id'] == wid), {})
        screens[wid]['fr_ids'] = src_w.get('fr_ids', [])
        screens[wid]['ia'] = src_w.get('ia', [])          # [visual id | *, screen | #login | #dashboard]
    qs = [{k: q.get(k, '') for k in ('id', 'wf', 'area', 'question', 'assumption', 'oi', 'status', 'answer', 'review')} for q in st['customer_queries']]
    return {'project': m.meta.get('project', ''), 'version': m.meta.get('version', ''), 'base_url': cfg(m).get('base_url', ''),
            'design_system': cfg(m).get('design_system') or {}, 'ias': ias, 'screens': screens, 'queries': qs}


def build(master, out):
    m = Master.load(master)
    os.makedirs(out, exist_ok=True)
    src = copy_runtime(m, out, os.path.dirname(os.path.abspath(master)))
    D = data(m, src)
    open(os.path.join(out, 'wf-data.js'), 'w', encoding='utf-8').write('window.WF_DATA=' + json.dumps(D, ensure_ascii=False) + ';')
    for w in m.wireframes():
        open(os.path.join(out, w['page']), 'w', encoding='utf-8').write(wf_page(m, w, src))
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(index_page(m, D, src))
    open(os.path.join(out, 'customer-inputs.html'), 'w', encoding='utf-8').write(register_page(m, D, src))
    for v in ia_visuals(m):
        open(os.path.join(out, ia_index_name(v)), 'w', encoding='utf-8').write(ia_index_page(m, D, v, src))
    import csv                                     # v1.14.1: the same register as one file to send to the customer
    with open(os.path.join(out, 'customer-inputs.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['Id', 'Screen', 'Roles', 'Area', 'Question', 'Assumed (screen drawn on this)', 'Related', 'Status', 'Answer'])
        for q in m.structure()['customer_queries']:
            w = D['wireframes'][q['wf']]
            wr.writerow([q['id'], f"{w['id']} {w['title']}", ', '.join(r['name'] for r in w['roles']), q['area'], q['question'], q['assumption'],
                         q.get('oi', ''), q.get('status', 'open'), q.get('answer', '')])
    with open(os.path.join(out, 'hf-handover.json'), 'w', encoding='utf-8') as f:     # v2.4: input of create-high-fidelity-mockups
        json.dump(handover(m, D), f, ensure_ascii=False, indent=1)
    n = sum(1 for w in D['wireframes'].values() if w['drawn'])
    print(f"wireframes: {len(D['wireframes'])} pages ({n} drawn), {len(D['queries'])} customer inputs -> {out}")
    return D


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('out_dir')
    a = ap.parse_args()
    build(a.master, a.out_dir)
