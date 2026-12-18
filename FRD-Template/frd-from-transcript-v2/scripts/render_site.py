"""
render_site.py - one website for the FRD and its companion pages (v1.9): a left menu, the page on the right.

    python3 render_site.py <master.json> <site_dir> --frd <Project>_FRD-vN.html [--base-url https://<host>]

<site_dir> already holds (or will hold) the FRD html, workflows/ (render_workflows.py), visuals/
(render_visuals.py) and optionally downloads/ (any PNG / SVG / PDF to offer). This script writes:
    index.html   the shell: a fixed left menu (FRD and its sections; System Overview; Information Architecture;
                 Workflows with every W- / IBW-number; Downloads) and the selected page on the right
    home.html    the landing page shown first (cards for every part)

Every menu item has its own address (index.html#/workflows/m005-....html#W6), so a link opens straight to a
page; Back works; on a phone the menu folds into a button. Pages opened inside the site hide their own side
menus (embedded mode, built into render_html / render_workflows / render_visuals since v1.9).

--base-url sets structure.workflow_pages.base_url, structure.visual_pages.base_url and visual_pages.frd_url to
absolute addresses and saves the master: re-render the docx and html afterwards so the Word file carries
clickable links to the pages.
"""
import os, re, sys, json, html, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frd_model import Master
import web_theme as wt

E = lambda t: html.escape(str(t), quote=True)
KIND = {'landscape': 'Functional landscape', 'concept': 'Concept infographic', 'ecosystem': 'Ecosystem view', 'statechart': 'State machine (UML)', 'ia': 'Information architecture'}


def anchor(text):                       # same rule as render_html.anchor
    return 's-' + ''.join(ch if ch.isalnum() else '-' for ch in text.lower()).strip('-')[:60]


def vhref(v):
    """v1.15.3: a diagram made elsewhere (url / page_url) opens at its own address; a drawn one at visuals/<page>."""
    return v.get('page_url') or v.get('url') or f"visuals/{v['page']}"


def _frd_section(m, frd, title_end):
    """Link to the FRD heading that ends with title_end (e.g. '21.5 Business Workflows')."""
    if not frd: return ''
    from render_docx import toc_entries
    for lvl, t in toc_entries(m):
        if t.endswith(title_end): return f'{frd}#{anchor(t)}'
    return ''


def menu_model(m, site, frd):
    st = m.structure()
    groups = []
    if frd:
        from render_docx import toc_entries
        secs = [{'label': t, 'href': f'{frd}#{anchor(t)}'} for lvl, t in toc_entries(m) if lvl == 1]
        groups.append({'title': 'FRD', 'items': [{'label': f"Functional Requirements Document v{m.meta['version']}", 'sub': frd[:-5], 'href': frd, 'children': secs}]})
    so = sorted([v for v in m.visuals() if v['kind'] != 'ia'], key=lambda v: v['kind'] != 'landscape')
    ia = [v for v in m.visuals() if v['kind'] == 'ia']
    if so: groups.append({'title': 'System Overview', 'items': [{'label': f"{v['id']} {v['title']}", 'sub': f"{v['id'].lower()} · {KIND[v['kind']].lower()}", 'href': vhref(v)} for v in so]})
    if ia:
        items = [{'label': f"{v['id']} {v['title'].replace('Information architecture - ', '')}", 'sub': f"{v['id'].lower()} · " + ('IA diagram' if v.get('url') else 'information architecture'),
                  'href': vhref(v)} for v in ia]
        sec = _frd_section(m, frd, 'Information Architectures at a Glance')     # v1.15.2 register
        if sec: items.insert(0, {'label': 'Information Architectures at a glance', 'sub': 'all IAs in one table (FRD)', 'href': sec})
        groups.append({'title': 'Information Architecture', 'items': items})
    wf = st.get('workflows', [])
    pages = (st.get('workflow_pages') or {}).get('pages', {})
    if wf and os.path.isdir(os.path.join(site, 'workflows')):
        items = []
        ibw = [w for w in wf if w.get('kind') == 'integrated']
        items.append({'label': 'Business workflows', 'sub': f"{len(ibw)} integrated workflows" if ibw else 'index', 'href': 'workflows/index.html',
                      'children': [{'label': f"{w['id']} {w['title']}", 'href': f"workflows/index.html#{w['id']}"} for w in ibw]})
        mods = {x['id']: x for x in st.get('modules', [])}
        for mid, fname in pages.items():
            mine = [w for w in wf if w.get('kind') != 'integrated' and (w.get('module') or '') == mid]
            name = f"{mid} {mods[mid]['name']}" if mid in mods else 'Other workflows'
            items.append({'label': name, 'sub': f"{len(mine)} workflow{'s' if len(mine) != 1 else ''} · " + (f"{mine[0]['id']}-{mine[-1]['id']}" if len(mine) > 1 else (mine[0]['id'] if mine else '')), 'href': f'workflows/{fname}',
                          'children': [{'label': f"{w['id']} {w['title']}", 'href': f"workflows/{fname}#{w['id']}"} for w in mine]})
        for g in (st.get('ia_workflows') or {}).get('groups', []):                  # v2.2: workflows by information architecture
            mine = [w for w in wf if w.get('ia_group') == g['id']]
            fn = os.path.basename(g.get('url') or 'ia-' + re.sub(r'[^a-z0-9]+', '-', g['id'].lower()).strip('-') + '.html').split('#')[0]
            if mine and os.path.exists(os.path.join(site, 'workflows', fn)):
                items.insert(1, {'label': g['title'], 'sub': f"{len(mine)} workflows (IA)", 'href': f'workflows/{fn}',
                                 'children': [{'label': f"{w['id']} {w['title']}", 'href': f"workflows/{fn}#{w['id']}"} for w in mine]})
        groups.append({'title': 'Workflows', 'items': items})
    elif wf and (any(w.get('page') for w in wf) or (st.get('ia_workflows') or {}).get('groups')):   # v1.15.3: workflow pages made elsewhere
        items = []
        use = [w for w in wf if w.get('kind') != 'integrated' and not w.get('ia_group') and w.get('page')]
        if use:
            items.append({'label': 'Module / use-case workflows', 'sub': f"{len(use)} workflows", 'href': use[0]['page'].split('#')[0],
                          'children': [{'label': f"{w['id']} {w['title']}", 'href': w['page']} for w in use]})
        iacfg = st.get('ia_workflows') or {}
        if iacfg.get('index_url'):
            items.append({'label': 'Workflows by information architecture', 'sub': 'all roles - index', 'href': iacfg['index_url']})
        for g in iacfg.get('groups', []):
            mine = [w for w in wf if w.get('ia_group') == g['id']]
            kids = [{'label': f"{w['id']} {w['title']}", 'href': w.get('page') or g.get('url', '')} for w in mine] + \
                   [{'label': f"{x['id']} {x['title']} (shared - {x['see']})", 'href': x.get('page') or g.get('url', '')} for x in g.get('shared', [])]
            kids.sort(key=lambda c: c['label'])
            items.append({'label': g['title'], 'sub': f"{len(kids)} workflows", 'href': g.get('url') or (kids[0]['href'] if kids else ''), 'children': kids})
        ibw = [w for w in wf if w.get('kind') == 'integrated']
        sec = _frd_section(m, frd, 'Business Workflows')
        if ibw and sec:
            items.append({'label': 'Business workflows', 'sub': f"{len(ibw)} end-to-end scenarios (FRD)", 'href': sec})
        if items: groups.append({'title': 'Workflows', 'items': items})
    if m.wireframes() and os.path.isdir(os.path.join(site, 'wireframes')):            # v1.14: wireframes by IA role
        import render_wireframes as rw
        items = [{'label': 'Role \u00d7 screen matrix', 'sub': f"{len(m.wireframes())} screens · gaps", 'href': 'wireframes/index.html'}]
        sg = (st.get('wireframe_pages') or {}).get('style_guide')
        if sg and os.path.exists(os.path.join(site, 'wireframes', os.path.basename(sg))):
            items.append({'label': 'Style guide', 'sub': os.path.basename(sg), 'href': f"wireframes/{os.path.basename(sg)}"})
        src = os.path.join(site, 'wireframes', 'kit')
        for v in rw.ia_visuals(m):
            ws = rw.role_order(m, v); a = v['roles'][0]
            n_drawn = sum(1 for w in ws if os.path.exists(os.path.join(src, 'screens', f"{w['id']}.jsx")))
            kids = [{'label': f"{w['id']} {w['title']}" + ('' if os.path.exists(os.path.join(src, 'screens', f"{w['id']}.jsx")) else
                     (' (new screen)' if w.get('kind') == 'gap' else ' (to draw)')), 'href': f"wireframes/{w['page']}?role={a}"} for w in ws]
            ixn = rw.ia_index_name(v)
            if os.path.exists(os.path.join(site, 'wireframes', ixn)): kids.insert(0, {'label': 'Screen index of this IA', 'href': f'wireframes/{ixn}'})
            items.append({'label': v['title'].replace('Information architecture - ', ''), 'sub': f"{len(ws)} screens · {n_drawn} drawn",
                          'href': f"wireframes/{ixn}" if os.path.exists(os.path.join(site, 'wireframes', ixn)) else (f"wireframes/{ws[0]['page']}?role={a}" if ws else 'wireframes/index.html'), 'children': kids})
        groups.append({'title': 'Wireframes', 'items': items})
        qs = st.get('customer_queries', [])
        if qs:
            q_items = [{'label': 'All customer inputs', 'sub': f"{len(qs)} questions · {sum(1 for q in qs if q.get('status') != 'answered')} open",
                        'href': 'wireframes/customer-inputs.html',
                        'children': [{'label': f"{q['id']} {q['area']}", 'href': f"wireframes/customer-inputs.html#{q['id']}"} for q in qs]}]
            q_items.append({'label': 'Download all inputs (CSV)', 'sub': 'customer-inputs.csv - opens in Excel', 'href': 'wireframes/customer-inputs.csv'})
            for v in rw.ia_visuals(m):
                mine = [q for q in qs if any(r in v['roles'] for r in (rw.wireframe_roles(m, q['wf'])))]
                if mine: q_items.append({'label': v['title'].replace('Information architecture - ', ''), 'sub': f"{len(mine)} questions",
                                         'href': f"wireframes/customer-inputs.html#role-{v['roles'][0]}"})
            groups.append({'title': 'Inputs needed from customer', 'items': q_items})
    dl = os.path.join(site, 'downloads')
    if os.path.isdir(dl):
        files = sorted(f for f in os.listdir(dl) if f.lower().endswith(('.png', '.svg', '.pdf', '.jpg', '.docx', '.xlsx')))
        pretty = lambda f: f"{os.path.splitext(f)[0].replace('_', ' ').replace('-', ' - ')} ({os.path.splitext(f)[1][1:].upper()})"
        if files: groups.append({'title': 'Downloads', 'items': [{'label': pretty(f), 'sub': f, 'href': f'downloads/{f}'} for f in files]})
    return groups


SHELL_CSS = """:root{--navy:#1B3A5C;--ink:#222;--muted:#5a6470;--bg:#fff;--side:#F5F7FA;--line:#DDE2E8;--accent:#2E6DA4;--sel:#E3ECF7}
@media (prefers-color-scheme:dark){:root{--navy:#9CC3EA;--ink:#e8e8e8;--muted:#aab2bc;--bg:#15181c;--side:#1b1f25;--line:#333a44;--accent:#7fb2e5;--sel:#24344a}}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{font-family:Inter,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--bg);display:flex}
aside{width:320px;flex:none;height:100%;overflow:auto;background:var(--side);border-right:1px solid var(--line);font-size:13.5px}
aside .brand{padding:16px 16px 10px;border-bottom:1px solid var(--line)}
aside .brand a{color:var(--navy);text-decoration:none;font-weight:700;font-size:16px;display:block}
aside .brand span{color:var(--muted);font-size:12px}
.grp{border-bottom:1px solid var(--line)}
.grp>button{all:unset;cursor:pointer;display:flex;justify-content:space-between;width:100%;box-sizing:border-box;padding:11px 16px;
  font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--accent)}
.grp>button::after{content:'';flex:none;width:8px;height:8px;margin:1px 6px 0 0;border-right:2.2px solid currentColor;border-bottom:2.2px solid currentColor;
  transform:rotate(45deg);transition:transform .15s}.grp.closed>button::after{transform:rotate(-45deg)}
.grp.closed>ul{display:none}
ul{list-style:none;margin:0;padding:0 0 8px}
li>div{display:flex;align-items:flex-start}
li a{flex:1;display:block;padding:5px 16px 5px 16px;color:var(--ink);text-decoration:none;line-height:1.35;border-left:3px solid transparent}
li a:hover{background:var(--sel)}
li a.on{background:var(--sel);border-left-color:var(--accent);color:var(--navy);font-weight:600}
li .tw{all:unset;cursor:pointer;flex:none;width:28px;height:28px;margin-right:8px;border-radius:50%;display:flex;align-items:center;
  justify-content:center;color:var(--ink);opacity:.75}li .tw:hover{background:var(--sel);opacity:1}
li .tw::before{content:'';width:7px;height:7px;border-right:2.2px solid currentColor;border-bottom:2.2px solid currentColor;
  transform:translateY(-2px) rotate(45deg);transition:transform .15s}li.closed>div>.tw::before{transform:translateX(-2px) rotate(-45deg)}
li.closed>ul{display:none}
li ul a{padding-left:30px;font-size:12.5px;color:var(--muted)}
main{flex:1;min-width:0;height:100%;display:flex;flex-direction:column}
.top{display:none;align-items:center;gap:10px;padding:8px 12px;border-bottom:1px solid var(--line)}
.top button{all:unset;cursor:pointer;font-size:20px;padding:2px 8px;color:var(--navy)}
.top b{color:var(--navy);font-size:14px}
iframe{flex:1;width:100%;border:0;background:#fff}
@media (max-width:820px){aside{position:fixed;z-index:10;left:0;top:0;transform:translateX(-100%);transition:transform .2s;box-shadow:0 0 24px rgba(0,0,0,.25)}
  body.open aside{transform:none}.top{display:flex}}"""

SHELL_JS = """
const frame=document.getElementById('f');
const links=[...document.querySelectorAll('aside a[data-href]')];
function norm(h){return (h||'').replace(/^\\/+/,'')}
function mark(path){
  let best=null;
  for(const a of links){const h=a.dataset.href;if(h===path)best=a;}
  if(!best){const p=path.split('#')[0];for(const a of links){if(a.dataset.href===p){best=a;break;}}}
  links.forEach(a=>a.classList.toggle('on',a===best));
  if(best){let li=best.closest('li');while(li){li.classList.remove('closed');li=li.parentElement.closest('li');}
    const g=best.closest('.grp');if(g)g.classList.remove('closed');best.scrollIntoView({block:'nearest'});}
}
function open(path,push){
  path=norm(path)||'home.html';
  const cur=frame.getAttribute('src');
  if(cur!==path){frame.setAttribute('src',path);}
  mark(path);
  const h='#/'+path;if(location.hash!==h){push?history.pushState(null,'',h):history.replaceState(null,'',h);}
  document.body.classList.remove('open');
}
links.forEach(a=>a.addEventListener('click',e=>{e.preventDefault();open(a.dataset.href,true);}));
document.querySelectorAll('.grp>button').forEach(b=>b.addEventListener('click',()=>b.parentElement.classList.toggle('closed')));
document.querySelectorAll('li .tw').forEach(b=>b.addEventListener('click',()=>b.closest('li').classList.toggle('closed')));
document.getElementById('menu').addEventListener('click',()=>document.body.classList.toggle('open'));
window.addEventListener('popstate',()=>open(location.hash.replace(/^#\\/?/,''),false));
frame.addEventListener('load',()=>{try{const l=frame.contentWindow.location;
  const base=location.href.replace(/[#?].*$/,'').replace(/[^/]*$/,'');
  if(!l.href.startsWith(base))return;
  const path=l.href.slice(base.length);mark(path);
  const h='#/'+path;if(location.hash!==h)history.replaceState(null,'',h);
  frame.contentWindow.addEventListener('hashchange',()=>{const p=frame.contentWindow.location.href.slice(base.length);mark(p);history.replaceState(null,'','#/'+p);});
  document.title=(frame.contentDocument.title||'')+' | '+document.querySelector('.brand a').textContent;
}catch(e){}});
open(location.hash.replace(/^#\\/?/,''),false);
"""


def shell(m, groups, title):
    def item(it):
        kids = it.get('children') or []
        tw = '<button class="tw" aria-label="show or hide the sections" title="Show / hide"></button>' if kids else ''
        sub = ('<ul>' + ''.join(f'<li><div><a href="#/{E(c["href"])}" data-href="{E(c["href"])}">{E(c["label"])}</a></div></li>' for c in kids) + '</ul>') if kids else ''
        line = f'<span class="s">{E(it["sub"])}</span>' if warm and it.get('sub') else ''
        return f'<li class="{"closed" if kids else ""}"><div><a href="#/{E(it["href"])}" data-href="{E(it["href"])}">{E(it["label"])}{line}</a>{tw}</div>{sub}</li>'
    warm = wt.theme(m) == 'warm'
    nav = ''.join(f'<div class="grp"><button>{E(g["title"])}</button><ul>' + ''.join(item(i) for i in g['items']) + '</ul></div>' for g in groups)
    meta = m.meta
    vendor = meta.get('vendor') or ''
    org = (f'<div class="org"><div class="logo">{E(vendor[:1].upper())}</div><div><b>{E(vendor)}</b>'
           f'<small>{E(meta.get("client") or "")}</small></div></div>') if warm and vendor else ''
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><style>{SHELL_CSS}{wt.head_css(m, 'site')}</style></head><body>
<aside><div class="brand">{org}<a href="#/home.html" data-href="home.html">{E(title)}</a><span>FRD v{E(meta.get('version', ''))} · {E(meta.get('status', ''))}</span></div>{nav}</aside>
<main><div class="top"><button id="menu" aria-label="menu">&#9776;</button><b>{E(title)}</b></div><iframe id="f" title="page"></iframe></main>
<script>{SHELL_JS}</script></body></html>"""


HOME_CSS = """:root{--navy:#1B3A5C;--ink:#222;--muted:#5a6470;--bg:#fff;--card:#F7F8FA;--line:#DDE2E8;--accent:#2E6DA4}
@media (prefers-color-scheme:dark){:root{--navy:#9CC3EA;--ink:#e8e8e8;--muted:#aab2bc;--bg:#15181c;--card:#1e2329;--line:#333a44;--accent:#7fb2e5}}
*{box-sizing:border-box}body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.5}
.wrap{padding:28px 32px 48px;max-width:1300px}.kicker{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:700}
h1{margin:6px 0;font-size:28px;color:var(--navy)}p.lead{color:var(--muted);margin:0 0 12px;max-width:900px;font-size:14px}
h2{color:var(--navy);font-size:19px;margin:30px 0 4px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
a.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;color:inherit;text-decoration:none}
a.card:hover{border-color:var(--accent)}.thumb{background:#fff;border:1px solid var(--line);border-radius:8px;height:160px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.thumb img{max-width:100%;max-height:100%}a.card b{display:block;margin-top:8px;color:var(--navy)}a.card span{font-size:13px;color:var(--muted)}
ul.cols{columns:2;padding-left:18px}a{color:var(--accent)}@media (max-width:640px){.wrap{padding:16px}ul.cols{columns:1}}"""


def home(m, groups, title, frd):
    meta = m.meta
    out = [f'<div class="kicker">{E(meta.get("client") or meta.get("project", ""))} · FRD v{E(meta.get("version", ""))}</div><h1>{E(title)}</h1>'
           f'<p class="lead">Functional Requirements Document v{E(meta.get("version", ""))} ({E(meta.get("status", ""))}) and its companion pages. '
           'Choose an item in the menu on the left; every page is generated from the same FRD master, so numbers and references match.</p>']
    warm = wt.theme(m) == 'warm'
    lay = 'layman descriptions, ' if meta.get('layman', True) else ''
    if frd and warm:
        out.append(f'<h2>The FRD</h2><div class="open"><div><code>{E(frd)}</code><p>The modules, their requirements, {lay}'
                   f'open issues and appendices.</p></div><a class="btn" target="_top" href="index.html#/{E(frd)}">Open the document &#8599;</a></div>')
    elif frd:
        out.append(f'<h2>The FRD</h2><p class="lead"><a target="_top" href="index.html#/{E(frd)}">Open the FRD v{E(meta.get("version", ""))}</a> - '
                   f'the modules, their requirements, {lay}open issues and appendices.</p>')
    for kind_title, vs, lead in (('System Overview', sorted([v for v in m.visuals() if v['kind'] != 'ia'], key=lambda v: v['kind'] != 'landscape'), 'The whole picture before the detail.'),
                                 ('Information Architecture', m.visuals('ia'), 'One diagram per role that signs in: menus, screens and the FRD section behind each.')):
        if not vs: continue
        def thumb(v):
            if v.get('url'):
                return v['url'] if re.search(r'\.(png|svg|jpe?g)$', v['url'], re.I) else ''
            return f'visuals/{v["page"][:-5]}.{"png" if v["kind"] == "ia" else "svg"}'
        cards = ''.join(f'<a class="card" target="_top" href="index.html#/{E(vhref(v))}"><div class="thumb">' +
                        (f'<img loading="lazy" src="{E(thumb(v))}" alt="">' if thumb(v) else '') + f'</div><b>{E(v["id"])} {E(v["title"])}</b>'
                        f'<span>{E(KIND[v["kind"]])}</span></a>' for v in vs)
        out.append(f'<h2>{kind_title}</h2><p class="lead">{lead}</p><div class="grid">{cards}</div>')
    wf = next((g for g in groups if g['title'] == 'Workflows'), None)
    if wf:
        out.append('<h2>Workflows</h2><p class="lead">Swimlanes for every workflow; each human step names its screen.</p><ul class="cols">' +
                   ''.join(f'<li><a target="_top" href="index.html#/{E(i["href"])}">{E(i["label"])}</a></li>' for i in wf['items']) + '</ul>')
    wfg = next((g for g in groups if g['title'] == 'Wireframes'), None)
    if wfg:
        out.append('<h2>Wireframes</h2><p class="lead">Every screen, role by role in menu order, drawn to the client\'s design system - '
                   'responsive (desktop, tablet, phone), each with a clean and an annotated view linked to features and workflows.</p><ul class="cols">' +
                   ''.join(f'<li><a target="_top" href="index.html#/{E(i["href"])}">{E(i["label"])}</a>' + (f' <small>{E(i["sub"])}</small>' if i.get('sub') else '') + '</li>' for i in wfg['items']) + '</ul>')
    sgi = next((i for i in (wfg or {}).get('items', []) if i['label'] == 'Style guide'), None)
    if sgi:
        out.append(f'<p class="lead">The wireframes are drawn to the client\'s style guide: <a target="_top" href="index.html#/{E(sgi["href"])}">open the style guide</a>.</p>')
    cqg = next((g for g in groups if g['title'] == 'Inputs needed from customer'), None)
    if cqg:
        i = cqg['items'][0]
        out.append(f'<h2>Inputs needed from the customer</h2><p class="lead">{E(i["sub"])} - the screens are drawn on stated assumptions; '
                   f'<a target="_top" href="index.html#/{E(i["href"])}">open the register</a>.</p>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Home</title><style>{HOME_CSS}{wt.head_css(m, 'home')}</style></head><body><div class="wrap">{''.join(out)}</div></body></html>"""


def build(master, site, frd=None, base_url=None, title=None, theme=None):
    m = Master.load(master)
    st = m.structure()
    if theme and theme != m.meta.get('web_theme'):
        m.meta['web_theme'] = theme; m.save()
        print(f'web theme "{theme}" saved in the master - re-render the html, workflow and diagram pages to apply it')
    if base_url:
        b = base_url.rstrip('/')
        if os.path.isdir(os.path.join(site, 'workflows')):          # v1.15.3: only when the site has its own workflow pages
            st['workflow_pages']['base_url'] = f'{b}/workflows'
        st['visual_pages']['base_url'] = f'{b}/visuals'
        if frd: st['visual_pages']['frd_url'] = f'{b}/{frd}'
        m.save()
        print('base URLs set in the master - re-render the docx and html so the FRD carries these links')
    title = title or f"{m.meta.get('project', '')} - {m.meta.get('system') or m.meta.get('module', '')}".split(' (')[0]
    groups = menu_model(m, site, frd)
    os.makedirs(site, exist_ok=True)
    if wt.theme(m) == 'warm': wt.copy_fonts(site)
    open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(shell(m, groups, title))
    open(os.path.join(site, 'home.html'), 'w', encoding='utf-8').write(home(m, groups, title, frd))
    n = sum(len(g['items']) + sum(len(i.get('children') or []) for i in g['items']) for g in groups)
    print(f'site: {site}/index.html - {len(groups)} menu groups, {n} entries')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('site_dir')
    ap.add_argument('--frd', help='file name of the FRD html inside the site'); ap.add_argument('--base-url'); ap.add_argument('--title')
    ap.add_argument('--theme', choices=['warm', 'classic'], help='look of the web pages (saved in the master; default warm)')
    a = ap.parse_args()
    build(a.master, a.site_dir, a.frd, a.base_url, a.title, a.theme)
