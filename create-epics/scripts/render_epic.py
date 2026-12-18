#!/usr/bin/env python3
"""render_epic.py - turn one EPIC source file (epic.json) into a Word file and an HTML page.

Usage:
    python -I render_epic.py <epic.json> --out-dir <folder> [--docx-name X.docx] [--html-name X.html]
                             [--brand-teal 0B5F5F] [--index-url ../index.html] [--index-label "Module home"]

The images named in epic.json are read relative to the folder that holds epic.json.
The HTML refers to the images as relative paths (images/x.png), so copy the images folder beside it.

epic.json shape (see SKILL.md for the full field list):
{
  "meta": {...}, "header": [[label, value], ...],
  "blocks": [ {"t": "h2", "text": "..."}, {"t": "p", "text": "..."}, ... ]
}
Block types:
  h2 h3 h4 h5     headings (h4 is the mandatory "Section N - Name" level)
  p               paragraph            ul / ol   {"items": [...]}
  table           {"headers": [...], "rows": [[...]], "widths": [..optional % ..]}
  img             {"file": "images/a.png", "caption": "...", "link": "https://..."}
  code            {"text": "..."}      note   {"text": "..."}      pagebreak
Colour rule: text starting with "{blue}" is a suggestion (shown blue). Everything else is black.
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from sidemenu import add_side_menu  # left menu on every page (rule of the project skills)
import argparse
import html
import json
import re
import struct
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BLUE = "1F4FBF"
BLUE_TAG = "{blue}"


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def is_blue(t):
    return isinstance(t, str) and t.startswith(BLUE_TAG)


def clean(t):
    return t[len(BLUE_TAG):] if is_blue(t) else (t if isinstance(t, str) else str(t))


# ----------------------------------------------------------------------------- DOCX
def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def add_runs(par, text, bold=False, size=None):
    """Write text into a paragraph. **bold** and `code` inline markers are honoured."""
    blue = is_blue(text)
    text = clean(text)
    for part in re.split(r"(\*\*.+?\*\*|`.+?`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(9)
        else:
            r = par.add_run(part); r.bold = bold
        if size and not (part.startswith("`")):
            r.font.size = Pt(size)
        if blue:
            r.font.color.rgb = RGBColor.from_string(BLUE)


def build_docx(spec, base, out_path, teal):
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Inches(0.8)
    sec.top_margin = sec.bottom_margin = Inches(0.8)
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    for lvl, sz in ((1, 20), (2, 15), (3, 12.5), (4, 11.5)):
        h = doc.styles[f"Heading {lvl}"]
        h.font.name = "Calibri"; h.font.size = Pt(sz); h.font.color.rgb = RGBColor.from_string(teal)

    m = spec["meta"]
    t = doc.add_paragraph(); r = t.add_run(m["title"]); r.bold = True; r.font.size = Pt(22)
    r.font.color.rgb = RGBColor.from_string(teal)
    s = doc.add_paragraph(); r = s.add_run(m["subtitle"]); r.font.size = Pt(11); r.font.color.rgb = RGBColor(90, 90, 90)
    p = doc.add_paragraph(); add_runs(p, m.get("colour_note", ""), size=9)

    if spec.get("header"):
        tb = doc.add_table(rows=0, cols=2); tb.style = "Table Grid"
        for k, v in spec["header"]:
            row = tb.add_row().cells
            row[0].text = ""; add_runs(row[0].paragraphs[0], k, bold=True, size=9.5); shade(row[0], "E6F2F2")
            row[1].text = ""; add_runs(row[1].paragraphs[0], v, size=9.5)
            row[0].width = Inches(1.7); row[1].width = Inches(5.2)
        doc.add_paragraph()

    for b in spec["blocks"]:
        t = b["t"]
        if t in ("h2", "h3", "h4"):
            doc.add_heading(clean(b["text"]), level={"h2": 1, "h3": 2, "h4": 3}[t] if t != "h4" else 3)
        elif t == "h5":
            p = doc.add_paragraph(); add_runs(p, b["text"], bold=True)
        elif t == "p":
            p = doc.add_paragraph(); add_runs(p, b["text"])
        elif t == "note":
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.2)
            add_runs(p, b["text"], size=9.5)
            for r in p.runs: r.italic = True
        elif t in ("ul", "ol"):
            for it in b["items"]:
                p = doc.add_paragraph(style="List Bullet" if t == "ul" else "List Number")
                add_runs(p, it)
        elif t == "code":
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.2)
            for i, line in enumerate(b["text"].split("\n")):
                r = p.add_run(line); r.font.name = "Consolas"; r.font.size = Pt(8.5)
                if i < len(b["text"].split("\n")) - 1: r.add_break()
        elif t == "table":
            hd = b["headers"]; n = len(hd)
            tb = doc.add_table(rows=1, cols=n); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, h in enumerate(hd):
                c = tb.rows[0].cells[i]; c.text = ""; add_runs(c.paragraphs[0], h, bold=True, size=9); shade(c, teal)
                for r in c.paragraphs[0].runs: r.font.color.rgb = RGBColor(255, 255, 255)
            for row in b["rows"]:
                cells = tb.add_row().cells
                for i in range(n):
                    val = row[i] if i < len(row) else ""
                    cells[i].text = ""
                    add_runs(cells[i].paragraphs[0], val, size=9)
            if b.get("widths"):
                tot = 6.9
                for row in tb.rows:
                    for i, w in enumerate(b["widths"]):
                        row.cells[i].width = Inches(tot * w / 100)
            doc.add_paragraph()
        elif t == "img":
            f = base / b["file"]
            if f.exists():
                w, h = png_size(f)
                width_in = 6.6
                if h / w * width_in > 7.6:
                    width_in = 7.6 * w / h
                doc.add_picture(str(f), width=Inches(width_in))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap = doc.add_paragraph(); add_runs(cap, b.get("caption", ""), size=9)
            for r in cap.runs: r.italic = True
            if b.get("link"):
                lp = doc.add_paragraph(); add_runs(lp, "Live page: " + b["link"], size=9)
        elif t == "pagebreak":
            doc.add_page_break()
    doc.save(out_path)


# ----------------------------------------------------------------------------- HTML
def inline(text):
    blue = is_blue(text)
    s = html.escape(clean(text))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"(https?://[^\s<)]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)
    return f'<span class="blue">{s}</span>' if blue else s


def build_html(spec, out_path, docx_name, teal, index_url, with_word=True, index_label="All epics"):
    m = spec["meta"]
    h = []
    ap = h.append
    ap("<!doctype html><html lang='en'><head><meta charset='utf-8'>")
    ap("<meta name='viewport' content='width=device-width,initial-scale=1'>")
    ap(f"<title>{html.escape(m['title'])}</title><style>")
    ap(f""":root{{--teal:#{teal};--bg:#f6f8f8;--ink:#1c2b2b;--blue:#{BLUE};--line:#cfdede}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.55 'Segoe UI',Calibri,Arial,sans-serif;color:var(--ink);background:var(--bg)}}
header.top{{background:var(--teal);color:#fff;padding:22px 24px}}header.top h1{{margin:0 0 4px;font-size:26px}}
header.top p{{margin:0;opacity:.9}}.wrap{{max-width:1100px;margin:0 auto;padding:18px 16px 60px}}
nav.toc{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:14px 0}}
nav.toc a{{display:inline-block;margin:2px 10px 2px 0;color:var(--teal);text-decoration:none;font-size:13px}}
h2{{color:var(--teal);border-bottom:2px solid var(--teal);padding-bottom:4px;margin-top:34px}}
h3{{color:var(--teal);margin-top:26px}}h4{{color:var(--teal);margin-top:22px}}h5{{margin:14px 0 4px}}
table{{border-collapse:collapse;width:100%;background:#fff;margin:10px 0;font-size:13.5px}}
th{{background:var(--teal);color:#fff;text-align:left;padding:7px 9px}}td{{border:1px solid var(--line);padding:6px 9px;vertical-align:top}}
table.hdr td:first-child{{background:#e6f2f2;font-weight:600;width:200px}}
.blue{{color:var(--blue)}}code{{background:#eef3f3;padding:1px 4px;border-radius:3px;font-size:12.5px}}
pre{{background:#fff;border:1px solid var(--line);padding:10px;overflow:auto;font-size:12.5px}}
figure{{margin:14px 0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px;text-align:center}}
figure img{{max-width:100%;height:auto;border:1px solid var(--line)}}figcaption{{font-size:13px;color:#445;margin-top:6px;text-align:left}}
.note{{font-style:italic;color:#445;margin:6px 0}}.cn{{font-size:13px;color:#445}}
.btn{{display:inline-block;background:#fff;color:var(--teal);padding:6px 12px;border-radius:6px;text-decoration:none;font-weight:600;margin-right:8px;margin-top:10px}}
@media print{{header.top{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}nav.toc{{display:none}}}}
</style></head><body>""")
    ap(f"<header class='top'><div class='wrap' style='padding:0 16px'><h1>{html.escape(m['title'])}</h1><p>{html.escape(m['subtitle'])}</p>")
    if with_word:
        ap(f"<a class='btn' href='{html.escape(docx_name)}'>Download Word file</a>")
    if index_url:
        ap(f"<a class='btn' href='{html.escape(index_url)}'>{html.escape(index_label)}</a>")
    ap("</div></header><div class='wrap'>")
    ap(f"<p class='cn'>{inline(m.get('colour_note', ''))}</p>")
    heads = [b for b in spec["blocks"] if b["t"] in ("h2", "h4")]
    ap("<nav class='toc'><b>Contents:</b> " + " ".join(
        f"<a href='#{i}'>{html.escape(clean(b['text']))}</a>" for i, b in enumerate(heads)) + "</nav>")
    if spec.get("header"):
        ap("<table class='hdr'>")
        for k, v in spec["header"]:
            ap(f"<tr><td>{inline(k)}</td><td>{inline(v)}</td></tr>")
        ap("</table>")
    hi = 0
    for b in spec["blocks"]:
        t = b["t"]
        if t in ("h2", "h3", "h4"):
            aid = ""
            if t in ("h2", "h4"):
                aid = f" id='{hi}'"; hi += 1
            ap(f"<{t}{aid}>{inline(b['text'])}</{t}>")
        elif t == "h5":
            ap(f"<h5>{inline(b['text'])}</h5>")
        elif t == "p":
            ap(f"<p>{inline(b['text'])}</p>")
        elif t == "note":
            ap(f"<p class='note'>{inline(b['text'])}</p>")
        elif t in ("ul", "ol"):
            ap(f"<{t}>" + "".join(f"<li>{inline(i)}</li>" for i in b["items"]) + f"</{t}>")
        elif t == "code":
            ap(f"<pre>{html.escape(b['text'])}</pre>")
        elif t == "table":
            ap("<div style='overflow-x:auto'><table><tr>" + "".join(f"<th>{inline(x)}</th>" for x in b["headers"]) + "</tr>")
            for row in b["rows"]:
                ap("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
            ap("</table></div>")
        elif t == "img":
            link = f" <a href='{html.escape(b['link'])}' target='_blank' rel='noopener'>Open the live page</a>" if b.get("link") else ""
            ap(f"<figure><a href='{html.escape(b['file'])}' target='_blank'><img src='{html.escape(b['file'])}' alt='{html.escape(b.get('caption',''))}'></a>"
               f"<figcaption>{inline(b.get('caption', ''))}{link}</figcaption></figure>")
    ap("</div></body></html>")
    out_path.write_text(add_side_menu("\n".join(h)), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("epic_json")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--docx-name")
    ap.add_argument("--html-name")
    ap.add_argument("--brand-teal", default="0B5F5F")
    ap.add_argument("--index-url", default="")
    ap.add_argument("--index-label", default="All epics", help="text of the back button, for example Module home")
    ap.add_argument("--html-only", action="store_true",
                    help="build the HTML page only (use while the content is still changing); run again without this flag to make the Word file")
    a = ap.parse_args()
    src = Path(a.epic_json)
    spec = json.load(open(src, encoding="utf-8"))
    base = src.parent
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    stem = spec["meta"]["file_stem"]
    dn = a.docx_name or stem + ".docx"
    hn = a.html_name or stem + ".html"
    if not a.html_only:
        build_docx(spec, base, out / dn, a.brand_teal)
        print("WROTE", out / dn)
    build_html(spec, out / hn, dn, a.brand_teal, a.index_url, with_word=not a.html_only, index_label=a.index_label)
    print("WROTE", out / hn)


if __name__ == "__main__":
    main()
