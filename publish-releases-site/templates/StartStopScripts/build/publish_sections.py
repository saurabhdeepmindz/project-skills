"""publish_sections.py - copy the project documents named in site-menu.json into the site folder and write the site's landing page:
a LEFT MENU (one item per document set) and a RIGHT PANEL that lists the links of the chosen item.

Usage: python publish_sections.py <project root> <site folder name>
Needs: Python 3.8+; the `markdown` package renders Markdown files that have no HTML twin (without it they are shown as plain pages).

What it does, every run (the copies are rebuilt from scratch, never edited by hand):
  - mode "site"  : copies a finished HTML site (a folder with an entry page, e.g. index.html) and links its entry page;
  - mode "files" : copies the allowed files of the folders, renders .md to .html, lists every page with its title, grouped;
  - mode "link"  : only links something already in the site folder (e.g. the Releases site or Delivery built by other scripts).
  - an item whose source is missing or empty is left out of the menu, so a young project shows only what it has;
  - an item with "audience": "internal" is NOT published until its "approved" is true (the owner decides, see S50 in the pipeline);
  - SAFETY STOP: if any copied page holds an API-key shape or a private-key block, the run fails (exit code 1), so the rebuild fails and nothing is deployed;
  - never copied: folders named in "never_dirs" (default: keys, secrets, .git, node_modules, pseudo-code ...), .env files, Word copies of pages that
    exist as HTML, pseudo-code and source files (.py .ts .tsx .js .json .csv .log), files over 8 MB.
Nothing project-specific lives in this script: names, colours and sets come from site-menu.json (see templates/site-menu.default.json).
"""
import html
import json
import os
import re
import shutil
import sys

try:
    import markdown
except ImportError:  # plain pages when the package is missing
    markdown = None

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
SITE = sys.argv[2] if len(sys.argv) > 2 else "site"
CFG = json.load(open(os.path.join(ROOT, "site-menu.json"), encoding="utf-8"))
DEFAULT_EXT = [".html", ".md", ".png", ".svg", ".jpg", ".jpeg", ".xlsx", ".pdf", ".docx"]
NEVER_DIRS = set(CFG.get("never_dirs", ["testing-keys", "keys", "secrets", "__pycache__", ".git", "node_modules", "_build", "wireframes-src", "pseudo-code"]))
NEVER_NAMES = {".env", ".env.local"} | set(CFG.get("never_names", []))
SECRET = re.compile(r"fdk_[A-Za-z0-9]{24,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}")
BRAND = CFG.get("brand", "#00646B")
CSS = ("body{font:15px/1.55 system-ui,Segoe UI,Arial,sans-serif;color:#1b2a2f;background:#f6f8f9;margin:0}main{max-width:1000px;margin:0 auto;padding:32px 24px 64px;background:#fff;min-height:100vh}"
       f"h1{{font-size:26px;color:{BRAND};border-bottom:3px solid {BRAND};padding-bottom:8px}}h2{{font-size:20px;margin-top:32px;color:{BRAND}}}"
       "table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14px}th,td{border:1px solid #cfd8dc;padding:6px 10px;text-align:left;vertical-align:top}"
       "th{background:#e6f1f2}code{background:#eef2f3;padding:1px 4px;border-radius:3px;font-size:13px}pre{background:#eef2f3;padding:10px;overflow:auto}li{margin:4px 0}")


def title_of(path, text):
    if path.endswith(".html"):
        m = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S) or re.search(r"<title[^>]*>(.*?)</title>", text, re.S)
        if m:
            return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()[:140]
    elif path.endswith(".md"):
        m = re.match(r"\s*#\s+(.+)", text)
        if m:
            return m.group(1).strip()[:140]
    return os.path.splitext(os.path.basename(path))[0].replace("-", " ").replace("_", " ")


def render_md(text, title):
    text = re.sub(r"\]\(([^)#\s]+)\.md(#[^)]*)?\)", lambda m: "](" + m.group(1) + ".html" + (m.group(2) or "") + ")", text)
    body = markdown.markdown(text, extensions=["tables", "sane_lists", "fenced_code"]) if markdown else "<pre>" + html.escape(text) + "</pre>"
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>{body}</main></body></html>\n")


def skipped(name, patterns):
    """v1.5: an entry of "skip" is a name or a pattern (for example "DECISIONS*", "*.bak"); a plain name still matches itself."""
    import fnmatch
    return any(fnmatch.fnmatch(name, p) for p in patterns)


def add_redirect(item, entry):
    """v1.5: with trailingSlash false, /Section serves the section's index page from the site root and its relative links break.
    Every published site section therefore gets a redirect /Section -> /Section/<entry>, merged into the site's vercel.json."""
    import json
    path = os.path.join(ROOT, SITE, "vercel.json")
    if not os.path.isfile(path):
        return
    cfg = json.load(open(path, encoding="utf-8"))
    src, dst = "/" + item["to"].strip("/"), "/" + item["to"].strip("/") + "/" + entry
    reds = [r for r in cfg.get("redirects", []) if r.get("source") != src]
    reds.append({"source": src, "destination": dst, "permanent": False})
    cfg["redirects"] = reds
    json.dump(cfg, open(path, "w", encoding="utf-8"), indent=2)
    open(path, "a", encoding="utf-8").write("\n")


def check_secret(path, text):
    if SECRET.search(text):
        sys.exit(f"STOP: {path} looks like it holds a key or a private key. The run stops here, the landing page is not rewritten and the rebuild fails, so nothing is deployed. Remove the key from the document and run again.")


def copy_site(item):
    """Copies the first source folder as a finished HTML site; returns the links of the item or None when it is not made yet."""
    src = os.path.join(ROOT, item["from"][0] if isinstance(item["from"], list) else item["from"])
    entry = item.get("entry", "index.html")
    if not os.path.isfile(os.path.join(src, entry)):
        return None
    dst = os.path.join(ROOT, SITE, item["to"])
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    skip, suf = set(item.get("skip", [])) | NEVER_DIRS, tuple(item.get("skip_suffix", [".pyc", ".master.json"]))
    shutil.copytree(src, dst, ignore=lambda d, names: [n for n in names if skipped(n, skip) or n.endswith(suf) or n in NEVER_NAMES])
    for d, _, names in os.walk(dst):
        for n in names:
            if n.endswith((".html", ".md", ".txt")):
                check_secret(os.path.join(d, n), open(os.path.join(d, n), encoding="utf-8", errors="replace").read())
    add_redirect(item, entry)
    links = [{"t": item.get("link_title", "Open " + item["title"]), "h": f'{item["to"]}/{entry}'}]
    links += [{"t": x["t"], "h": f'{item["to"]}/{x["h"]}'} for x in item.get("extra_links", [])]
    return [{"name": "", "links": links}]


def group_of(mode, rel):
    parts = rel.split("/")
    if mode == "two":
        return " / ".join(parts[:2]) if len(parts) > 2 else (parts[0] if len(parts) > 1 else "Overview")
    if mode == "none":
        return ""
    return parts[0] if len(parts) > 1 else "Main"


def copy_files(item):
    """Copies the allowed files of the source folders, renders Markdown, returns the grouped links (None when nothing was found)."""
    ext_ok = set(item.get("extensions", DEFAULT_EXT))
    prefix = item.get("only_prefix")
    dst = os.path.join(ROOT, SITE, item["to"])
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    sources = item["from"] if isinstance(item["from"], list) else [item["from"]]
    chosen = []
    for s in sources:
        base = os.path.join(ROOT, s)
        for d, dirs, names in os.walk(base):
            dirs[:] = sorted(x for x in dirs if x not in NEVER_DIRS and not skipped(x, item.get("skip", [])) and not x.startswith("."))
            for n in sorted(names):
                ext = os.path.splitext(n)[1].lower()
                full = os.path.join(d, n)
                if n in NEVER_NAMES or n.startswith("~$") or ext not in ext_ok or skipped(n, item.get("skip", [])):
                    continue
                if prefix and not n.startswith(prefix):
                    continue
                twin = os.path.splitext(full)[0] + ".html"
                if ext in (".md", ".docx") and os.path.exists(twin):
                    continue  # the HTML page is published instead
                chosen.append((full, os.path.relpath(full, base).replace(os.sep, "/")))
    if not chosen:
        return None
    groups = {}
    for full, rel in chosen:
        out_rel = rel[:-3] + ".html" if rel.endswith(".md") else rel
        out = os.path.join(dst, out_rel)
        if full.endswith((".html", ".md")):
            text = open(full, encoding="utf-8", errors="replace").read()
            check_secret(full, text)
            title = title_of(full, text)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if full.endswith(".md"):
                open(out, "w", encoding="utf-8").write(render_md(text, title))
            else:
                shutil.copy2(full, out)
        else:
            if os.path.getsize(full) > 8_000_000:
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(full, out)
            title = os.path.basename(full)
        groups.setdefault(group_of(item.get("group_by", "first"), out_rel), []).append({"t": title, "h": f'{item["to"]}/{out_rel}'})
    first = [g for g in ("", "Main", "Overview") if g in groups]
    order = first + sorted(g for g in groups if g not in first)
    return [{"name": g, "links": sorted(groups[g], key=lambda x: x["h"])} for g in order]


def build_menu():
    menu, left_out = [], []
    for block in CFG["groups"]:
        entries = []
        for item in block["items"]:
            if item.get("enabled", True) is False:
                continue
            if item.get("audience") == "internal" and not item.get("approved", False):
                left_out.append(f'{item["title"]} (internal, not approved: set "approved": true in site-menu.json once the owner agrees)')
                continue
            mode = item.get("mode", "files")
            if mode == "link":
                links = [x for x in item["links"] if os.path.exists(os.path.join(ROOT, SITE, x["h"])) or x["h"].startswith(("http", "../"))]
                groups = [{"name": "", "links": links}] if links else None
            elif mode == "site":
                groups = copy_site(item)
            else:
                groups = copy_files(item)
            if groups is None:
                left_out.append(f'{item["title"]} (nothing to publish yet)')
                continue
            entries.append({"id": item["id"], "title": item["title"], "desc": item.get("desc", ""), "groups": groups})
            print(f'{item["title"]}: {sum(len(g["links"]) for g in groups)} links')
        if entries:
            menu.append({"heading": block.get("heading", ""), "items": entries})
    for x in left_out:
        print("left out:", x)
    return menu


def main():
    menu = build_menu()
    page = LANDING
    for k, v in (("__TITLE__", html.escape(CFG.get("title", "Project documents"))), ("__SUB__", html.escape(CFG.get("subtitle", ""))),
                 ("__FOOT__", html.escape(CFG.get("footer", "Confidential"))), ("__BRAND__", BRAND)):
        page = page.replace(k, v)
    page = page.replace("__MENU__", json.dumps(menu, ensure_ascii=False).replace("</", "<\\/"))
    open(os.path.join(ROOT, SITE, "index.html"), "w", encoding="utf-8").write(page)
    n_links = sum(len(g["links"]) for b in menu for i in b["items"] for g in i["groups"])
    print("landing page written:", n_links, "links in", sum(len(b["items"]) for b in menu), "menu items")


LANDING = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title><meta name="robots" content="noindex,nofollow">
<style>
*{box-sizing:border-box}body{margin:0;background:#F5F5F5;color:#171717;font:15px/1.5 system-ui,sans-serif}
header{background:__BRAND__;color:#fff;padding:18px 24px}header h1{margin:0;font-size:22px}header div{opacity:.9;font-size:14px}.s{height:6px;background:linear-gradient(90deg,#F2B705 0 33%,#22B7BF 33% 66%,#04939A 66%)}
.layout{display:flex;min-height:calc(100vh - 90px)}
nav{width:290px;flex:none;background:#fff;border-right:1px solid #D9D9D9;padding:12px 0;overflow:auto}
nav a{display:block;padding:9px 20px;color:#171717;text-decoration:none;border-left:4px solid transparent;font-weight:500}
nav a:hover{background:#eef6f6}nav a.on{background:#e3f2f3;border-left-color:__BRAND__;color:__BRAND__;font-weight:700}
nav .h{padding:14px 20px 4px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#555}
nav .n{float:right;color:#777;font-size:12px;font-weight:400}
main{flex:1;padding:24px 32px;max-width:1100px}
main h2{margin:0 0 4px;color:__BRAND__}main p.d{margin:0 0 18px;color:#404040}
.g{background:#fff;border:1px solid #D9D9D9;border-radius:8px;margin:0 0 14px}.g>summary{cursor:pointer;padding:10px 16px;font-weight:600;color:__BRAND__}
.g ul{margin:0;padding:4px 16px 12px 36px}.g li{margin:3px 0}a{color:__BRAND__}
.f{background:#fff;border:1px solid #D9D9D9;border-radius:8px;padding:6px 16px;margin:0 0 14px}
input{width:100%;padding:9px 12px;border:1px solid #bbb;border-radius:6px;margin:0 0 16px;font:inherit}
footer{color:#404040;font-size:13px;padding:14px 24px}
@media(max-width:760px){.layout{flex-direction:column}nav{width:auto;border-right:0;border-bottom:1px solid #D9D9D9}}
</style></head><body>
<header><h1>__TITLE__</h1><div>__SUB__</div></header><div class="s"></div>
<div class="layout"><nav id="nav" aria-label="Documents"></nav><main id="panel" tabindex="-1"></main></div>
<footer>__FOOT__</footer>
<script>
var MENU=__MENU__;var ITEMS=[];MENU.forEach(function(b){b.items.forEach(function(i){ITEMS.push(i)})});
var nav=document.getElementById('nav'),panel=document.getElementById('panel');
function count(m){var n=0;m.groups.forEach(function(g){n+=g.links.length});return n}
function show(id){
  var m=ITEMS.filter(function(x){return x.id===id})[0]||ITEMS[0];if(!m)return;
  Array.prototype.forEach.call(nav.querySelectorAll('a'),function(a){a.classList.toggle('on',a.dataset.id===m.id)});
  panel.innerHTML='';
  var h=document.createElement('h2');h.textContent=m.title;panel.appendChild(h);
  var p=document.createElement('p');p.className='d';p.textContent=m.desc;panel.appendChild(p);
  var total=count(m);
  if(total>12){var q=document.createElement('input');q.type='search';q.placeholder='Filter the '+total+' links';q.setAttribute('aria-label','Filter links');panel.appendChild(q);q.oninput=function(){filter(q.value.toLowerCase())}}
  m.groups.forEach(function(g,i){
    var box=document.createElement(g.name?'details':'div');box.className=g.name?'g':'f';
    if(g.name){var s=document.createElement('summary');s.textContent=g.name+' ('+g.links.length+')';box.appendChild(s);if(m.groups.length<=3||i===0)box.open=true}
    var ul=document.createElement('ul');ul.style.listStyle=g.name?'disc':'none';if(!g.name)ul.style.padding='4px 0 8px 0';
    g.links.forEach(function(l){var li=document.createElement('li');var a=document.createElement('a');a.href=l.h;a.textContent=l.t;a.target='_blank';a.rel='noopener';li.appendChild(a);ul.appendChild(li)});
    box.appendChild(ul);panel.appendChild(box)});
}
function filter(t){Array.prototype.forEach.call(panel.querySelectorAll('li'),function(li){li.style.display=li.textContent.toLowerCase().indexOf(t)>-1?'':'none'});
  Array.prototype.forEach.call(panel.querySelectorAll('details'),function(d){var any=Array.prototype.some.call(d.querySelectorAll('li'),function(li){return li.style.display!=='none'});d.style.display=any?'':'none';if(t&&any)d.open=true})}
MENU.forEach(function(b){
  if(b.heading){var h=document.createElement('div');h.className='h';h.textContent=b.heading;nav.appendChild(h)}
  b.items.forEach(function(m){
    var a=document.createElement('a');a.href='#'+m.id;a.dataset.id=m.id;a.textContent=m.title;
    var c=count(m);if(c>1){var n=document.createElement('span');n.className='n';n.textContent=c;a.appendChild(n)}
    a.onclick=function(e){e.preventDefault();location.hash=m.id;show(m.id)};nav.appendChild(a)})});
window.onhashchange=function(){show(location.hash.slice(1))};
show(location.hash.slice(1)||(ITEMS[0]&&ITEMS[0].id));
</script></body></html>
"""

if __name__ == "__main__":
    main()
