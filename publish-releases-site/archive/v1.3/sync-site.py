"""sync-site.py - copy the project documents named in site-sections.json into the site folder and add one card per section
to the site's index.html (once). Sections whose source has no index.html yet are skipped, so a young project shows only what it has.
Usage: python sync-site.py <project root> <site folder name>"""
import json, os, shutil, sys
root, site = os.path.abspath(sys.argv[1]), sys.argv[2]
cfg = json.load(open(os.path.join(root, "site-sections.json"), encoding="utf8"))
idx = os.path.join(root, site, "index.html")
page = open(idx, encoding="utf8").read()
for s in cfg["sections"]:
    src = os.path.join(root, s["from"]); entry = s.get("entry", "index.html")
    if not os.path.isfile(os.path.join(src, entry)):
        print("skip (not made yet):", s["from"]); continue
    dst = os.path.join(root, site, s["to"])
    if os.path.isdir(dst): shutil.rmtree(dst)
    skip, suf = set(s.get("skip", [])), tuple(s.get("skip_suffix", []))
    shutil.copytree(src, dst, ignore=lambda d, names: [n for n in names if n in skip or n.endswith(suf)])
    href = f'{s["to"]}/{entry}'
    if f'href="{href}"' not in page:
        card = f'<a href="{href}">{s["title"]}<small>{s["sub"]}</small></a>\n'
        page = page.replace("<!-- cards -->", card + "<!-- cards -->")
    print("synced:", s["from"], "->", s["to"], sum(len(f) for _, _, f in os.walk(dst)), "files")
open(idx, "w", encoding="utf8").write(page)
