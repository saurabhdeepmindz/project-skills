#!/usr/bin/env python3
"""render_md.py - turn a Markdown file into one styled HTML page (HTML first; Word later).

Usage:
    python -I render_md.py <file.md> --out <file.html> [--title "Title"] [--subtitle "..."] [--brand-teal 0B5F5F] [--back-url ../index.html]

Features
  * tables, fenced code, table of contents (the [TOC] marker), attribute lists
  * a sticky left-hand menu built from the ## and ### headings (shown when there are 4 or more; highlights the section being read; a Menu button on a phone)
  * ```mermaid blocks are drawn in the browser with Mermaid loaded from a CDN (needs internet to view)
  * text in the form {blue}...{/blue} is shown blue = "Suggested - client to confirm"
Needs:  python -m pip install markdown
"""
import argparse
import html
import re
from pathlib import Path

import markdown

MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11.4.0/dist/mermaid.min.js"


MENU_JS = """<button class='menubtn' onclick="document.querySelector('nav.side').classList.toggle('open')">Menu</button>
<script>(function(){var nav=document.querySelector('nav.side');if(!nav)return;var links=[].slice.call(nav.querySelectorAll('a'));
var heads=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));});
function spy(){var y=window.scrollY+80,cur=0;heads.forEach(function(h,i){if(h&&h.offsetTop<=y)cur=i;});
links.forEach(function(a,i){a.classList.toggle('on',i===cur);});var on=links[cur];if(on){var r=on.getBoundingClientRect(),n=nav.getBoundingClientRect();if(r.top<n.top||r.bottom>n.bottom)nav.scrollTop+=r.top-n.top-60;}}
window.addEventListener('scroll',spy,{passive:true});spy();links.forEach(function(a){a.addEventListener('click',function(){nav.classList.remove('open');});});})();</script>"""


def side_menu(tokens):
    """Left-hand menu from the heading tokens of the markdown engine; empty when there are fewer than 4 headings."""
    def count(ts):
        return sum(1 + count(t.get("children", [])) for t in ts)

    def render(ts):
        out = "<ul>"
        for t in ts:
            out += f"<li><a href='#{html.escape(t['id'])}'>{html.escape(html.unescape(re.sub(r'<[^>]+>', '', t['name'])))}</a>"
            if t.get("children"):
                out += render(t["children"])
            out += "</li>"
        return out + "</ul>"

    tops = [c for t in tokens for c in (t.get("children", []) if t["level"] == 1 else [t])]
    if count(tops) < 4:
        return ""
    return "<nav class='side'><div class='t'>Contents</div>" + render(tops) + "</nav>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--brand-teal", default="0B5F5F")
    ap.add_argument("--back-url", default="")
    a = ap.parse_args()
    text = Path(a.md).read_text(encoding="utf-8")
    title = a.title or (re.search(r"^#\s+(.+)$", text, re.M).group(1) if re.search(r"^#\s+(.+)$", text, re.M) else Path(a.md).stem)

    # mermaid blocks -> placeholders so the markdown engine leaves them alone
    blocks = []

    def keep(m):
        blocks.append(m.group(1))
        return f"\n\nMERMAIDBLOCK{len(blocks) - 1}END\n\n"

    text = re.sub(r"```mermaid\n(.*?)```", keep, text, flags=re.S)
    text = re.sub(r"\{blue\}(.*?)\{/blue\}", r'<span class="blue">\1</span>', text, flags=re.S)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists"],
                           extension_configs={"toc": {"permalink": False, "toc_depth": "2-3"}})
    body = md.convert(text)
    menu = side_menu(md.toc_tokens)
    for i, b in enumerate(blocks):
        body = body.replace(f"<p>MERMAIDBLOCK{i}END</p>", f'<pre class="mermaid">{html.escape(b)}</pre>')
    teal = a.brand_teal
    css = f""":root{{--teal:#{teal};--bg:#f6f8f8;--ink:#1c2b2b;--line:#cfdede;--blue:#1F4FBF}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.6 'Segoe UI',Calibri,Arial,sans-serif;color:var(--ink);background:var(--bg)}}
header.top{{background:var(--teal);color:#fff;padding:22px 24px}}header.top h1{{margin:0 0 4px;font-size:26px}}header.top p{{margin:0;opacity:.9}}
.wrap{{max-width:1100px;margin:0 auto;padding:18px 16px 60px}}
.toc{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px 18px;margin:14px 0;font-size:13.5px}}.toc ul{{margin:4px 0 4px 18px;padding:0}}.toc a{{color:var(--teal);text-decoration:none}}
h1{{display:none}}h2{{color:var(--teal);border-bottom:2px solid var(--teal);padding-bottom:4px;margin-top:38px}}h3{{color:var(--teal);margin-top:26px}}h4{{margin-top:18px}}
table{{border-collapse:collapse;width:100%;background:#fff;margin:10px 0;font-size:13.5px}}th{{background:var(--teal);color:#fff;text-align:left;padding:6px 8px}}td{{border:1px solid var(--line);padding:5px 8px;vertical-align:top}}
code{{background:#eef3f3;padding:1px 4px;border-radius:3px;font-size:12.5px}}pre{{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px 12px;overflow:auto;font-size:12.5px;line-height:1.45}}pre code{{background:none;padding:0}}
pre.mermaid{{background:#fff;text-align:center}}.blue{{color:var(--blue)}}mark.fix{{background:#fff176;color:inherit;padding:1px 3px;border-radius:2px;box-shadow:0 0 0 1px #f9a825}}blockquote{{border-left:4px solid var(--teal);margin:12px 0;padding:4px 14px;background:#eef6f6}}
.layout{{display:grid;grid-template-columns:290px minmax(0,1fr);gap:0;align-items:start}}.layout.nomenu{{display:block}}
nav.side{{position:sticky;top:0;max-height:100vh;overflow:auto;background:#fff;border-right:1px solid var(--line);padding:14px 10px 40px;font-size:13px}}
nav.side ul{{list-style:none;margin:0;padding:0}}nav.side ul ul{{margin:2px 0 6px 12px;border-left:2px solid var(--line)}}nav.side a{{display:block;color:var(--ink);text-decoration:none;padding:3px 8px;border-radius:4px}}
nav.side a:hover{{background:#eef6f6}}nav.side a.on{{background:var(--teal);color:#fff}}nav.side .t{{font-weight:700;color:var(--teal);padding:2px 8px 8px}}
.menubtn{{display:none}}
@media(max-width:900px){{.layout{{display:block}}nav.side{{display:none;position:fixed;inset:0 25% 0 0;z-index:20;max-height:100vh;box-shadow:4px 0 16px #0004}}nav.side.open{{display:block}}.menubtn{{display:block;position:fixed;right:12px;bottom:12px;z-index:30;background:var(--teal);color:#fff;border:0;border-radius:20px;padding:10px 16px;font-weight:600}}}}
.btn{{display:inline-block;background:#fff;color:var(--teal);padding:6px 12px;border-radius:6px;text-decoration:none;font-weight:600;margin-top:10px}}"""
    back = f"<a class='btn' href='{html.escape(a.back_url)}'>Back</a>" if a.back_url else ""
    page = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)}</title><style>{css}</style></head><body>"
            f"<header class='top'><div class='wrap' style='padding:0 16px'><h1 style='display:block'>{html.escape(title)}</h1><p>{html.escape(a.subtitle)}</p>{back}</div></header>"
            f"<div class='layout{'' if menu else ' nomenu'}'>{menu}<div class='wrap'>{body}</div></div>"
            f"{MENU_JS if menu else ''}"
            f"<script src='{MERMAID}'></script><script>if(window.mermaid){{mermaid.initialize({{startOnLoad:true,securityLevel:'loose'}});}}</script></body></html>")
    # put the toc in a box if the marker was used
    page = page.replace('<div class="toc">', '<div class="toc">')
    Path(a.out).write_text(page, encoding="utf-8")
    print("WROTE", a.out)


if __name__ == "__main__":
    main()
