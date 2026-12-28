#!/usr/bin/env python3
"""build_documents_site.py - publish the project's documents as a static site with a landing page of menus.

Usage:
    python -I build_documents_site.py --project <project root> --manifest <site-manifest.json> --render-md <path of render_md.py>

The manifest says what is copied, which Markdown files are rendered to HTML with a left menu, and which cards the
landing page shows. Nothing project-specific lives in this script. A default manifest is in
references/site-manifest.default.json. The output folder is rebuilt from scratch each time.

Manifest keys (all paths are relative to the project root):
  title, subtitle, intro, note         landing page text
  brand_teal                           colour without #, default 00646B
  out                                  output folder, for example SOW-HTML/Delivery
  back_url, back_label                 link from the landing page to the main site page, optional
  site_card                            {"index": "SOW-HTML/index.html", "href": "Delivery/index.html", "title": "...", "sub": "..."}  (added once)
  extensions                           file types copied, default [.html .png .docx .csv .jpg .svg]
  copy                                 [{"from": "docs/foundation", "to": "foundation", "recursive": false, "skip": ["/archive/"]}]
  extra_files                          [{"from": "ToDo", "to": "ToDo", "pattern": "*.html"}]
  render                               [{"glob": "docs/MASTER-INDEX.md", "to": "MASTER-INDEX.html", "title": "Master index", "back": "index.html"}]
                                       A "*" that is a whole or part of a path segment is captured as {g1}, {g2}; {name} is the file name
                                       without extension. A "back" that contains "*" is resolved against the output folder of the page.
                                       Optional "index_page": {"to": ..., "title": ..., "intro": ..., "back": ...} writes a list page.
  link_fixes                           [["MASTER-INDEX.md", "MASTER-INDEX.html"]] text replaced in the copied html files
  sections                             [{"heading": "...", "cards": [{"href": "...", "title": "...", "sub": "..."}]}]
  module_table                         {"heading": "Modules", "glob": "docs/modules/*/MODULE-HOME.md", "epics_dir": "epics", "epic_prefix": "EPIC-"}  optional
"""
import argparse, fnmatch, glob, json, os, re, shutil, subprocess, sys
from urllib.parse import unquote

DEFAULT_EXT = [".html", ".png", ".docx", ".csv", ".jpg", ".svg"]
CSS = ("body{font-family:Segoe UI,Arial,sans-serif;max-width:980px;margin:2.5rem auto;padding:0 1rem;color:#1c2b2b}"
       "h1{color:#TEAL}h2{color:#TEAL;margin-top:2rem}a{color:#TEAL}table{border-collapse:collapse;width:100%}"
       "th{background:#TEAL;color:#fff;text-align:left}td,th{border:1px solid #cfdede;padding:6px 8px;font-size:14px}"
       ".note{color:#555;font-size:14px}.card{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:10px}"
       ".card a{display:block;padding:10px 12px;border:1px solid #cfdede;border-radius:6px;text-decoration:none;background:#fff}"
       ".card a small{display:block;color:#555;font-size:12.5px;margin-top:3px}")


def segs(pattern, path):
    """Return the captured wildcard segments of path for a glob pattern, in order."""
    ps, fs = pattern.split("/"), path.split("/")
    out = []
    for p, f in zip(ps, fs):
        if "*" in p:
            out.append(f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--render-md", required=True)
    a = ap.parse_args()
    root = os.path.abspath(a.project); os.chdir(root)
    m = json.load(open(a.manifest, encoding="utf8"))
    teal = m.get("brand_teal", "00646B"); out = m["out"]
    ext = tuple(m.get("extensions", DEFAULT_EXT))
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(out)
    n = 0

    def cp(src, dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)

    for c in m.get("copy", []):
        base = c["from"].rstrip("/"); to = c["to"].strip("/")
        pat = base + ("/**/*" if c.get("recursive") else "/*")
        for f in glob.glob(pat, recursive=True):
            f = f.replace("\\", "/")
            if not os.path.isfile(f) or not f.endswith(ext): continue
            if any(s in f for s in c.get("skip", ["/archive/"])): continue
            cp(f, f"{out}/{to}/{f[len(base) + 1:]}" if to else f"{out}/{f[len(base) + 1:]}"); n += 1
    for c in m.get("extra_files", []):
        for f in glob.glob(c["from"].rstrip("/") + "/" + c.get("pattern", "*")):
            f = f.replace("\\", "/")
            if os.path.isfile(f): cp(f, f"{out}/{c['to'].strip('/')}/{os.path.basename(f)}"); n += 1

    def render(md, html, title, back, subtitle):
        os.makedirs(os.path.dirname(html), exist_ok=True)
        cmd = [sys.executable, a.render_md, md, "--out", html, "--title", title, "--subtitle", subtitle, "--brand-teal", teal]
        if back: cmd += ["--back-url", back]
        subprocess.run(cmd, capture_output=True)

    sub = m.get("subtitle", m.get("title", ""))
    for r in m.get("render", []):
        files = sorted(glob.glob(r["glob"], recursive=True))
        names = []
        for f in files:
            f = f.replace("\\", "/"); g = segs(r["glob"], f); name = os.path.splitext(os.path.basename(f))[0]
            fmt = {"name": name}; fmt.update({f"g{i + 1}": v for i, v in enumerate(g)})
            html = f"{out}/{r['to'].format(**fmt)}"
            back = r.get("back", "").format(**fmt)
            if "*" in back:
                hits = sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(html)), back.replace("../", "", 1))))
                back = "../" + os.path.basename(hits[0]) if hits else ""
            render(f, html, r.get("title", name).format(**fmt), back, sub); names.append(os.path.basename(html))
        ip = r.get("index_page")
        if ip and names:
            items = "".join(f"<li><a href='{x}'>{x[:-5]}</a></li>" for x in names)
            open(f"{out}/{ip['to']}", "w", encoding="utf8").write(
                f"<!doctype html><meta charset=utf-8><title>{ip['title']}</title><body style='font-family:Segoe UI,Arial;max-width:900px;margin:2rem auto'>"
                f"<h1>{ip['title']}</h1><p>{ip.get('intro', '')} <a href='{ip.get('back', 'index.html')}'>Back</a></p><ul>{items}</ul></body>")
    for fx in m.get("link_fixes", []):
        for f in glob.glob(out + "/**/*.html", recursive=True):
            t = open(f, encoding="utf8").read(); t2 = t.replace(fx[0], fx[1])
            if t2 != t: open(f, "w", encoding="utf8").write(t2)

    # ---- landing page ----
    def card(c): return f"<a href='{c['href']}'>{c['title']}<small>{c.get('sub', '')}</small></a>"
    body = [f"<h1>{m.get('title', 'Documents')}</h1>"]
    back = f" <a href='{m['back_url']}'>{m.get('back_label', 'Back')}</a>" if m.get("back_url") else ""
    if m.get("intro"): body.append(f"<p>{m['intro']}{back}</p>")
    if m.get("note"): body.append(f"<p class='note'>{m['note']}</p>")
    for s in m.get("sections", []):
        cards = [c for c in s["cards"] if os.path.exists(os.path.join(out, c["href"])) or c["href"].startswith(("../", "http"))]
        if cards: body.append(f"<h2>{s['heading']}</h2><div class='card'>\n" + "\n".join(card(c) for c in cards) + "\n</div>")
    mt = m.get("module_table")
    if mt:
        rows = ""
        for f in sorted(glob.glob(mt["glob"])):
            code = f.replace("\\", "/").split("/")[2]
            ed = os.path.join(os.path.dirname(f), mt.get("epics_dir", "epics"))
            ep = ([d for d in os.listdir(ed) if d.startswith(mt.get("epic_prefix", "EPIC-"))] or [""])[0] if os.path.isdir(ed) else ""
            rows += f"<tr><td><a href='modules/{code}/MODULE-HOME.html'>{code}</a></td><td>{ep}</td></tr>"
        body.append(f"<h2>{mt.get('heading', 'Modules')}</h2><table><tr><th>Module</th><th>Epic</th></tr>{rows}</table>")
    css = CSS.replace("#TEAL", "#" + teal)
    open(f"{out}/index.html", "w", encoding="utf8").write(
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{m.get('title', 'Documents')}</title><style>{css}</style></head><body>\n" + "\n".join(body) + "\n</body></html>")
    sc = m.get("site_card")
    if sc and os.path.exists(sc["index"]):
        t = open(sc["index"], encoding="utf8").read()
        if sc["href"] not in t:
            card_html = f"<a href=\"{sc['href']}\">{sc['title']}<small>{sc.get('sub', '')}</small></a>\n"
            t = t.replace("</body></html>", card_html + "</body></html>") if "</body></html>" in t else t + card_html
            open(sc["index"], "w", encoding="utf8").write(t)

    # ---- link check ----
    bad = chk = 0
    for f in glob.glob(out + "/**/*.html", recursive=True):
        t = open(f, encoding="utf8", errors="ignore").read()
        for mm in re.finditer(r"""href=['"]([^'"#:]+?)(?:#[^'"]*)?['"]""", t):
            h = mm.group(1)
            if h.startswith(("http", "mailto", "javascript")): continue
            chk += 1
            if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), unquote(h)))):
                bad += 1
                if bad <= 15: print("BROKEN", f.replace(out, ""), "->", h)
    print(f"copied {n}; links checked {chk} broken {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
