#!/usr/bin/env python3
"""render_html.py - turn the HLD Markdown master into an HTML page and (optionally) a small website.

Usage:
  python render_html.py HLD-v1.md --out HLD-v1.html [--diagrams diagrams]
  python render_html.py HLD-v1.md --site site_folder [--diagrams diagrams] [--download HLD-v1.docx ...]
                         [--back-url ../index.html --back-label "Back to the SOW"]

--site writes: index.html (menu on the left, page on the right), home.html, <name>.html (the document),
diagrams/ (one page per diagram + SVG + PNG) and downloads/. The folder can be copied to any web host.
"""
import argparse, html, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hld_md, render_bands

CSS = """
:root{--navy:#1B3A5C;--blue:#1565C0;--grey:#555555;--mid:#2E6DA4;--rule:#d9dee5;--band:#F5F7FA}
*{box-sizing:border-box}
body{margin:0;font-family:Arial,Helvetica,sans-serif;font-size:10pt;line-height:1.35;color:#000;background:#fff}
.bar{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1.5px solid var(--navy);padding:8px 24px;display:flex;justify-content:space-between;font-size:9pt;color:var(--navy)}
.wrap{display:flex;gap:32px;max-width:1280px;margin:0 auto;padding:0 24px}
nav.toc{position:sticky;top:40px;align-self:flex-start;width:300px;max-height:calc(100vh - 56px);overflow:auto;padding:16px 0;font-size:9.5pt;flex:none}
nav.toc a{display:block;color:var(--navy);text-decoration:none;padding:3px 0}
nav.toc a.l2{padding-left:16px;font-size:9pt}
nav.toc a:hover{text-decoration:underline}
main{flex:1;min-width:0;padding:24px 0 80px;max-width:860px}
.cover{padding:40px 0 24px;border-bottom:1px solid var(--rule);margin-bottom:24px}
.cover .t{font-size:28pt;font-weight:bold;color:var(--navy);margin:0 0 2px}
.cover .s{font-size:20pt;color:var(--mid);margin:0 0 6px}
.cover .u{font-size:13pt;color:var(--grey);margin:0 0 24px}
.cover .m{margin:3px 0;color:var(--navy);font-size:11pt}
.cover .m b{color:var(--grey)}
.conv h3{font-size:10pt;color:var(--navy);margin:18px 0 4px}
h1{font-size:16pt;color:var(--navy);margin:48px 0 11px;padding-top:24px;border-top:1px solid var(--rule)}
h2{font-size:13pt;color:var(--navy);margin:20px 0 7px}
h3{font-size:11pt;color:var(--navy);margin:14px 0 6px}
h4{font-size:10pt;color:var(--navy);margin:12px 0 4px}
p{margin:8px 0}
p.note,.sug{color:var(--blue);font-style:italic}
p.na{color:var(--grey);font-style:italic}
ul,ol{margin:4px 0 8px 20px;padding:0}
li{margin:3px 0}
code{font-family:Consolas,Menlo,monospace;font-size:9pt;background:var(--band);padding:0 3px;border-radius:3px}
pre{font-family:Consolas,Menlo,monospace;font-size:8.5pt;line-height:1.3;background:var(--band);border:1px solid var(--rule);padding:10px 12px;overflow:auto}
figure{margin:14px 0;text-align:center}
figure img{max-width:100%;height:auto}
figcaption{color:var(--grey);font-style:italic;font-size:9pt;margin-top:4px}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;margin:8px 0 12px;font-size:9pt}
th{background:var(--navy);color:#fff;font-weight:bold;text-align:left;padding:4px 6px;border:1px solid #000}
td{padding:4px 6px;border:1px solid #000;vertical-align:top}
td.sug{color:var(--blue);font-style:italic}
a{color:var(--blue)}
.foot{color:var(--grey);font-size:9pt;border-top:1px solid var(--rule);margin-top:40px;padding-top:8px}
@media (max-width:900px){nav.toc{display:none}.wrap{padding:0 16px}}
@media print{@page{size:A4;margin:22mm 16mm 18mm 16mm}.bar,nav.toc{display:none}.wrap{display:block;padding:0}main{max-width:none}
 h1{page-break-before:always;border:0;margin-top:0;padding-top:0}figure,table,tr,pre{page-break-inside:avoid}thead{display:table-header-group}}
"""

SHELL_CSS = """
:root{--navy:#1B3A5C;--ink:#222;--muted:#5a6470;--bg:#fff;--side:#F5F7FA;--line:#DDE2E8;--accent:#2E6DA4;--sel:#E3ECF7}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{font-family:Inter,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--bg);display:flex}
aside{width:320px;flex:none;height:100%;overflow:auto;background:var(--side);border-right:1px solid var(--line);font-size:13.5px}
aside .brand{padding:16px 16px 10px;border-bottom:1px solid var(--line)}
aside .brand a{color:var(--navy);text-decoration:none;font-weight:700;font-size:16px;display:block}
aside .brand span{color:var(--muted);font-size:12px}
aside .brand small{display:block;color:var(--muted);font-size:12px;margin-bottom:6px}
.grp{border-bottom:1px solid var(--line)}
.grp>button{all:unset;cursor:pointer;display:flex;justify-content:space-between;width:100%;box-sizing:border-box;padding:11px 16px;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;font-weight:700;color:var(--accent)}
.grp>button::after{content:'';flex:none;width:8px;height:8px;margin:1px 6px 0 0;border-right:2.2px solid currentColor;border-bottom:2.2px solid currentColor;transform:rotate(45deg);transition:transform .15s}
.grp.closed>button::after{transform:rotate(-45deg)}.grp.closed>ul{display:none}
ul{list-style:none;margin:0;padding:0 0 8px}
li a{display:block;padding:5px 16px;color:var(--ink);text-decoration:none;line-height:1.35;border-left:3px solid transparent}
li a:hover{background:var(--sel)}li a.on{background:var(--sel);border-left-color:var(--accent);color:var(--navy);font-weight:600}
li a .s{display:block;font-size:11.5px;color:var(--muted)}
li a.sub{padding-left:30px;font-size:12.5px;color:var(--muted)}
main{flex:1;min-width:0;height:100%;display:flex;flex-direction:column}
.top{display:none;align-items:center;gap:10px;padding:8px 12px;border-bottom:1px solid var(--line)}
.top button{all:unset;cursor:pointer;font-size:20px;padding:2px 8px;color:var(--navy)}.top b{color:var(--navy);font-size:14px}
iframe{flex:1;width:100%;border:0;background:#fff}
@media (max-width:820px){aside{position:fixed;z-index:10;left:0;top:0;transform:translateX(-100%);transition:transform .2s;box-shadow:0 0 24px rgba(0,0,0,.25)}body.open aside{transform:none}.top{display:flex}}
"""

SHELL_JS = """
const frame=document.getElementById('f');const links=[...document.querySelectorAll('aside a[data-href]')];
function mark(path){let best=null;for(const a of links){if(a.dataset.href===path)best=a;}
 if(!best){const p=path.split('#')[0];for(const a of links){if(a.dataset.href===p){best=a;break;}}}
 links.forEach(a=>a.classList.toggle('on',a===best));if(best){const g=best.closest('.grp');if(g)g.classList.remove('closed');best.scrollIntoView({block:'nearest'});}}
function openp(path,push){path=(path||'').replace(/^\\/+/,'')||'home.html';if(frame.getAttribute('src')!==path)frame.setAttribute('src',path);mark(path);
 const h='#/'+path;if(location.hash!==h){push?history.pushState(null,'',h):history.replaceState(null,'',h);}document.body.classList.remove('open');}
links.forEach(a=>a.addEventListener('click',e=>{if(a.target==='_blank')return;e.preventDefault();openp(a.dataset.href,true);}));
document.querySelectorAll('.grp>button').forEach(b=>b.addEventListener('click',()=>b.parentElement.classList.toggle('closed')));
document.getElementById('menu').addEventListener('click',()=>document.body.classList.toggle('open'));
window.addEventListener('popstate',()=>openp(location.hash.replace(/^#\\/?/,''),false));
openp(location.hash.replace(/^#\\/?/,''),false);
"""

HOME_CSS = """
body{margin:0;font-family:Inter,Segoe UI,Arial,sans-serif;color:#222;background:#fff;line-height:1.5}
.wrap{padding:28px 32px 48px;max-width:1300px}.kicker{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#2E6DA4;font-weight:700}
h1{margin:6px 0;font-size:28px;color:#1B3A5C}p.lead{color:#5a6470;margin:0 0 12px;max-width:900px;font-size:14px}
h2{color:#1B3A5C;font-size:19px;margin:30px 0 8px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
a.card{display:block;background:#F7F8FA;border:1px solid #DDE2E8;border-radius:12px;padding:12px;color:inherit;text-decoration:none}
a.card:hover{border-color:#2E6DA4}.thumb{background:#fff;border:1px solid #DDE2E8;border-radius:8px;height:170px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.thumb img{max-width:100%;max-height:100%}a.card b{display:block;margin-top:8px;color:#1B3A5C}a.card span{font-size:13px;color:#5a6470}
.open{display:flex;align-items:center;justify-content:space-between;gap:20px;background:#F7F8FA;border:1px solid #DDE2E8;border-radius:12px;padding:14px 18px;max-width:900px}
.open p{margin:2px 0 0;color:#5a6470;font-size:13px}.btn{background:#1B3A5C;color:#fff;text-decoration:none;padding:8px 14px;border-radius:8px;font-size:13px;white-space:nowrap}
ul.cols{columns:2;padding-left:18px;max-width:900px}a{color:#2E6DA4}
"""


def esc(s):
    return html.escape(s, quote=True)


def inl(text):
    out = []
    for r in hld_md.inline(text):
        t = esc(r["t"])
        if r.get("url"):
            ext = not r["url"].startswith("#")
            t = '<a href="%s"%s>%s</a>' % (esc(r["url"]), ' target="_blank" rel="noopener"' if ext else "", t)
        elif r.get("code"):
            t = "<code>%s</code>" % t
        if r.get("b"): t = "<b>%s</b>" % t
        if r.get("i"): t = "<i>%s</i>" % t
        out.append(t)
    return "".join(out)


def tagged(text):
    """Return (html, whole_item_suggested). Inline markers become <span class="sug">."""
    segs = hld_md.segments(text)
    if len(segs) == 1:
        return inl(segs[0][0]), segs[0][1]
    return "".join('<span class="sug">%s</span>' % inl(t) if sug else inl(t) for t, sug in segs), False


def sid(text):
    return "s-" + hld_md.slug(text)


def document_html(meta, blocks, fig, diagram_prefix="diagrams/", icons=None):
    icons = icons or render_bands.Icons(meta.get("icons"))
    m = meta
    title = "%s - %s %s" % (m.get("product", ""), m.get("document", "HLD"), m.get("version", ""))
    H = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         "<title>%s</title><style>%s%s</style></head><body>" % (esc(title), CSS, render_bands.CSS + ".bandwrap{overflow-x:auto;margin:14px 0 4px}.bandcap{color:var(--grey);font-style:italic;font-size:9pt;text-align:center;margin:4px 0 14px}"),
         '<div class="bar"><b>%s</b><span>%s</span></div><div class="wrap"><nav class="toc">' % (esc(m.get("header_left", m.get("product", ""))), esc(m.get("header_right", m.get("document", ""))))]
    for b in blocks:
        if b["type"] == "heading" and b["level"] in (2, 3):
            H.append('<a class="l%d" href="#%s">%s</a>' % (b["level"] - 1, sid(b["text"]), esc(b["text"])))
    H.append('</nav><main><div class="cover"><p class="t">%s</p><p class="s">%s</p>' % (esc(m.get("product", "")), esc(m.get("document", "High-Level Design (HLD)"))))
    if m.get("subtitle"):
        H.append('<p class="u">%s</p>' % esc(m["subtitle"]))
    for label, key in (("Client", "client"), ("Prepared by", "vendor"), ("System", "system"), ("Source", "source"), ("Version", "version"), ("Status", "status"), ("Date", "date"), ("Author", "author")):
        if m.get(key):
            H.append('<p class="m"><b>%s:</b> %s</p>' % (label, esc(m[key])))
    if m.get("colour_note"):
        H.append('<div class="conv"><h3>Note on Colour Convention</h3>')
        for part in m["colour_note"].split(" || "):
            t, sug = tagged(part)
            H.append('<p%s>%s</p>' % (' class="sug"' if sug else "", t))
        H.append("</div>")
    H.append("</div>")
    for b in blocks:
        t = b["type"]
        if t == "heading":
            if b["level"] == 1:
                continue
            H.append('<h%d id="%s">%s</h%d>' % (b["level"] - 1, sid(b["text"]), esc(b["text"]), b["level"] - 1))
        elif t == "para":
            txt, sug = tagged(b["text"])
            raw = hld_md.strip_tag(b["text"])[0]
            cls = "note" if (sug or re.match(r"^(Note|Scope note|Reading note):", raw)) else ("na" if re.match(r"^(Not applicable|Deferred|Not required)\b", raw) else "")
            H.append('<p%s>%s</p>' % (' class="%s"' % cls if cls else "", txt))
        elif t == "list":
            stack = []
            for it in b["items"]:
                lv = it["level"]; tag = "ol" if it["ordered"] else "ul"
                while len(stack) > lv + 1:
                    H.append("</li></%s>" % stack.pop())
                if len(stack) == lv + 1:
                    H.append("</li>")
                while len(stack) < lv + 1:
                    H.append("<%s>" % tag); stack.append(tag)
                txt, sug = tagged(it["text"])
                H.append('<li%s>%s' % (' class="sug"' if sug else "", txt))
            while stack:
                H.append("</li></%s>" % stack.pop())
        elif t == "table":
            H.append('<div class="tw"><table><thead><tr>%s</tr></thead><tbody>' % "".join("<th>%s</th>" % esc(hld_md.plain(c)) for c in b["header"]))
            for r in b["rows"]:
                cells = []
                for c in r:
                    parts = []
                    sug_any = False
                    for part in re.split(r"\s*<br\s*/?>\s*", c):
                        txt, sug = tagged(part); sug_any = sug_any or sug; parts.append(txt)
                    cells.append('<td%s>%s</td>' % (' class="sug"' if sug_any else "", "<br>".join(parts)))
                H.append("<tr>%s</tr>" % "".join(cells))
            H.append("</tbody></table></div>")
        elif t == "code":
            H.append("<pre>%s</pre>" % esc(b["text"]))
        elif t == "diagram" and b.get("kind", "mermaid") != "mermaid":
            info = fig.get(b["id"])
            try:
                frag = render_bands.fragment(b, icons)
            except Exception as e:
                frag = "<pre>%s</pre>" % esc(str(e))
            link = ' &middot; <a href="%s%s.html" target="_blank">open on its own page</a>' % (diagram_prefix, info["base"]) if info else ""
            H.append('<div class="bandwrap" id="fig-%s">%s</div><div class="bandcap">Figure %s - %s%s</div>' % (b["id"].lower(), frag, b["id"], esc(b["title"]), link))
        elif t == "diagram":
            info = fig.get(b["id"])
            if info:
                H.append('<figure id="fig-%s"><a href="%s%s.svg" target="_blank"><img src="%s%s.svg" alt="%s"></a><figcaption>Figure %s - %s</figcaption></figure>'
                         % (b["id"].lower(), diagram_prefix, info["base"], diagram_prefix, info["base"], esc(b["title"]), b["id"], esc(b["title"])))
            else:
                H.append("<pre>%s</pre>" % esc(b["src"]))
    H.append('<p class="foot">%s &middot; %s %s &middot; %s</p></main></div></body></html>' % (esc(m.get("product", "")), esc(m.get("document", "")), esc(m.get("version", "")), esc(m.get("footer_left", "Confidential"))))
    return "\n".join(H)


def load_fig(ddir):
    return hld_md.load_figures(ddir)


def build_site(md_path, site, ddir, downloads, back_url=None, back_label=None, icon_dir=None):
    meta, blocks = hld_md.parse(open(md_path, encoding="utf-8").read())
    if icon_dir:
        meta["icons"] = icon_dir
    fig = load_fig(ddir)
    os.makedirs(os.path.join(site, "diagrams"), exist_ok=True); os.makedirs(os.path.join(site, "downloads"), exist_ok=True)
    name = os.path.splitext(os.path.basename(md_path))[0]
    doc_file = name + ".html"
    open(os.path.join(site, doc_file), "w", encoding="utf-8").write(document_html(meta, blocks, fig))
    figs = hld_md.diagrams(blocks)
    for d in figs:
        info = fig.get(d["id"])
        if not info:
            continue
        if info.get("kind") in ("bands", "tierflow"):
            for ext in ("html", "png"):
                src = os.path.join(ddir, info["base"] + "." + ext)
                if os.path.exists(src):
                    shutil.copyfile(src, os.path.join(site, "diagrams", info["base"] + "." + ext))
            continue
        for ext in ("svg", "png"):
            shutil.copyfile(os.path.join(ddir, info["base"] + "." + ext), os.path.join(site, "diagrams", info["base"] + "." + ext))
        page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s %s</title>'
                '<style>body{margin:0;font-family:Arial,sans-serif;color:#222}.w{padding:24px 28px}h1{font-size:20px;color:#1B3A5C;margin:0 0 4px}p{color:#5a6470;font-size:13px;margin:0 0 16px}'
                'img{max-width:100%%;height:auto;border:1px solid #DDE2E8;border-radius:8px;padding:10px;background:#fff}a{color:#2E6DA4}</style></head><body><div class="w">'
                '<h1>%s - %s</h1><p>Shown in the HLD: <a href="../%s#fig-%s">open the figure in the document</a> &middot; <a href="%s.png" download>download PNG</a></p>'
                '<img src="%s.svg" alt="%s"></div></body></html>') % (d["id"], esc(d["title"]), d["id"], esc(d["title"]), doc_file, d["id"].lower(), info["base"], info["base"], esc(d["title"]))
        open(os.path.join(site, "diagrams", info["base"] + ".html"), "w", encoding="utf-8").write(page)
    dl = []
    for f in downloads or []:
        if os.path.exists(f):
            shutil.copyfile(f, os.path.join(site, "downloads", os.path.basename(f))); dl.append(os.path.basename(f))
    product = meta.get("product", "Product"); label = "%s - HLD" % product
    ver = "%s %s" % (meta.get("document_short", "HLD"), meta.get("version", ""))
    A = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><style>%s</style></head><body>' % (esc(label), SHELL_CSS),
         '<aside><div class="brand"><small>%s &middot; %s</small><a href="#/home.html" data-href="home.html">%s</a><span>%s &middot; %s</span></div>' % (esc(meta.get("vendor", "")), esc(meta.get("client", "")), esc(label), esc(ver), esc(meta.get("status", "")))]
    if back_url:
        A.append('<div class="grp"><ul style="padding-top:8px"><li><a href="%s" target="_top">&larr; %s</a></li></ul></div>' % (esc(back_url), esc(back_label or "Back")))
    A.append('<div class="grp"><button>HLD sections</button><ul>')
    for b in blocks:
        if b["type"] == "heading" and b["level"] == 2:
            h = "%s#%s" % (doc_file, sid(b["text"]))
            A.append('<li><a href="#/%s" data-href="%s">%s</a></li>' % (h, h, esc(b["text"])))
    A.append('</ul></div><div class="grp"><button>Diagrams</button><ul>')
    for d in figs:
        if d["id"] in fig:
            h = "diagrams/%s.html" % fig[d["id"]]["base"]
            A.append('<li><a href="#/%s" data-href="%s">%s %s</a></li>' % (h, h, d["id"], esc(d["title"])))
    A.append('</ul></div><div class="grp"><button>Downloads</button><ul>')
    for f in dl:
        A.append('<li><a href="downloads/%s" target="_blank" download>%s</a></li>' % (esc(f), esc(f)))
    for d in figs:
        if d["id"] in fig and os.path.exists(os.path.join(site, "diagrams", fig[d["id"]]["base"] + ".png")):
            A.append('<li><a class="sub" href="diagrams/%s.png" target="_blank" download>%s (PNG)</a></li>' % (fig[d["id"]]["base"], d["id"]))
    A.append('</ul></div></aside><main><div class="top"><button id="menu" aria-label="menu">&#9776;</button><b>%s</b></div><iframe id="f" title="page"></iframe></main><script>%s</script></body></html>' % (esc(label), SHELL_JS))
    open(os.path.join(site, "index.html"), "w", encoding="utf-8").write("\n".join(A))
    Hm = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><style>%s</style></head><body><div class="wrap">' % (esc(label), HOME_CSS),
          '<div class="kicker">%s &middot; %s</div><h1>%s</h1><p class="lead">%s</p>' % (esc(meta.get("client", "")), esc(ver), esc(label), esc(meta.get("site_lead", "High-Level Design and its diagrams. Choose an item in the menu on the left; every page is generated from the same HLD master, so numbers and references match."))),
          '<h2>The document</h2><div class="open"><div><code>%s</code><p>%s</p></div><a class="btn" target="_top" href="index.html#/%s">Open the document &#8599;</a></div>' % (doc_file, esc(meta.get("subtitle", "")), doc_file),
          '<h2>Diagrams</h2><div class="grid">']
    for d in figs:
        if d["id"] in fig:
            base = fig[d["id"]]["base"]
            ext = "svg" if fig[d["id"]].get("kind", "mermaid") == "mermaid" else "png"
            thumb = '<img loading="lazy" src="diagrams/%s.%s" alt="">' % (base, ext) if os.path.exists(os.path.join(site, "diagrams", base + "." + ext)) else ""
            Hm.append('<a class="card" target="_top" href="index.html#/diagrams/%s.html"><div class="thumb">%s</div><b>%s %s</b></a>' % (base, thumb, d["id"], esc(d["title"])))
    Hm.append('</div><h2>Sections</h2><ul class="cols">')
    for b in blocks:
        if b["type"] == "heading" and b["level"] == 2:
            Hm.append('<li><a target="_top" href="index.html#/%s#%s">%s</a></li>' % (doc_file, sid(b["text"]), esc(b["text"])))
    Hm.append("</ul></div></body></html>")
    open(os.path.join(site, "home.html"), "w", encoding="utf-8").write("\n".join(Hm))
    return doc_file, len(figs), dl


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("md"); ap.add_argument("--out"); ap.add_argument("--site"); ap.add_argument("--diagrams")
    ap.add_argument("--download", nargs="*", default=[]); ap.add_argument("--back-url"); ap.add_argument("--back-label"); ap.add_argument("--icons")
    a = ap.parse_args()
    ddir = a.diagrams or os.path.join(os.path.dirname(os.path.abspath(a.md)), "diagrams")
    if a.site:
        doc, n, dl = build_site(a.md, a.site, ddir, a.download, a.back_url, a.back_label, a.icons)
        print("site written to %s: %s, %d diagram page(s), %d download(s)" % (a.site, doc, n, len(dl)))
    if a.out:
        meta, blocks = hld_md.parse(open(a.md, encoding="utf-8").read())
        if a.icons:
            meta["icons"] = a.icons
        open(a.out, "w", encoding="utf-8").write(document_html(meta, blocks, load_fig(ddir), os.path.relpath(ddir, os.path.dirname(os.path.abspath(a.out))).replace(os.sep, "/") + "/"))
        print("wrote", a.out)
