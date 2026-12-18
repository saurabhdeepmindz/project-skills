"""Stage 3 (Session 04): admin-console wireframes WF-01..WF-16 and customer queries CQ-01..CQ-06."""
import os, re
import wf_content as W
import content_a, content_b, content_c

S4 = 'Fri, 4 Dec 2026, 19:00 IST'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
FRMOD = {f['fr']: f['mod'] for f in content_a.FEATURES + content_b.FEATURES + content_c.FEATURES}


def apply(m, SEC):
    m.add_session({'id': '04', 'kind': 'document', 'date': S4, 'meeting_date': S4, 'span': 'Approval of the system design; admin-console wireframes drawn',
                   'source': 'Approval of the system design and the Vercel layout by the product owner (chat); admin-console wireframes drawn on the ABC client brand guidelines',
                   'speakers': 'Product owner, Deepmindz; Deepmindz presales'})
    src = os.path.join(OUT, 'wireframes-src', 'screens'); os.makedirs(src, exist_ok=True)
    open(os.path.join(OUT, 'wireframes-src', 'theme.css'), 'w', encoding='utf-8').write(THEME)
    screens = {s['name']: s['id'] for s in m.structure()['screens']}
    m.structure()['wireframe_pages'] = {
        'base_url': 'wireframes', 'src': 'wireframes-src',
        'product': {'name': 'FaceDetectAPI', 'sub': 'Administrator console', 'host': 'console.fdapi.example'},
        'chips': ['Responsive web app', 'Admin console only (Phase 1)'],
        'group_icons': {'Sign in': 'log-in', 'Platform Overview': 'layout-dashboard', 'Tenant Dashboard': 'layout-dashboard', 'Tenants': 'building-2', 'Usage': 'bar-chart-3',
                        'Administration': 'shield', 'Employees': 'users', 'Sites and Keys': 'key-round', 'Policy': 'sliders-horizontal', 'Monitoring': 'activity', 'Users': 'user-cog'},
        'footer': 'Wireframes for ABC. Sample data only. Look: ABC Client Brand Guidelines (system-design).',
        'style_guide': 'system-design/visual-style-guide.html'}
    for w in W.WFS:
        open(os.path.join(src, w['id'] + '.jsx'), 'w', encoding='utf-8').write(f"/* {w['id']} {w['title']} - generated from _build/wf_content.py */\n(function () {{\n{w['jsx'].strip()}\n}})();\n")
        mod = FRMOD.get(w['fr'][0])
        item = {'id': w['id'], 'title': w['title'], 'module': mod, 'ia': w['ia'], 'access': w['access'], 'access_stated': w['stated'], 'batch': w['batch'],
                'fr_ids': w['fr'],
                'spec': {'group': w['group'], 'url': w['url'], 'headline': w['headline'], 'intro': w['intro'], 'items': w['items'], 'missing': w['missing']}}
        ex = screens.get(w['title'])
        if ex: item['existing'] = [ex]
        m.add_item('wireframes', item, status=w['status'], session='04')
    for wfid, area, q, a in W.QUERIES:
        m.add_query({'wf': wfid, 'area': area, 'question': q, 'assumption': a})
    m.bump_version('04', 'Admin-console wireframes WF-01 to WF-16 added for the Platform Super Admin and Tenant Admin (login, landing pages and 14 screens; the KPI Dashboard is merged into the Tenant Dashboard); '
                         'six wireframe queries CQ-01 to CQ-06; accuracy and speed parameters table added to FR-043.', date=S4)


THEME = """/* FDAPI admin console - maps the generic --wf-* look to the ABC client brand guidelines (teal, yellow, Noto Sans). */
:root{--wf-font-display:'Noto Sans Display','Noto Sans',system-ui,sans-serif;--wf-font-body:'Noto Sans',system-ui,sans-serif;
--wf-ink:#171717;--wf-heading:#00646B;--wf-muted:#404040;--wf-page:#F5F5F5;--wf-sunken:#EDF3F3;
--wf-primary:#00646B;--wf-accent:#04939A;--wf-accent-tint:#E3F4F5;--wf-nav-bg:#00646B;--wf-marker:#00646B;
--wf-ok:#1A7F37;--wf-ok-bg:#DFF3E4;--wf-warn:#F2B705;--wf-warn-bg:#FFF4D1;--wf-warn-fg:#7A5A00;--wf-bad:#B42318;--wf-bad-bg:#FBE4E1;--wf-radius:2px;--wf-radius-field:4px}
"""
