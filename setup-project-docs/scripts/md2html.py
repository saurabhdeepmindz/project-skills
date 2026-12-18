#!/usr/bin/env python3
"""md2html.py - turn a small Markdown file into a self-contained HTML twin (no packages needed).

Usage:  python md2html.py <file.md> [<file.md> ...]        writes <file>.html beside each file
Handles: # headings, paragraphs, - and 1. lists, | tables |, ``` code, **bold**, `code`, [text](link), > quotes.
Every .md file the standard tree makes in ToDo/ gets an .html twin, so the two never differ.
"""
import html
import re
import sys
from pathlib import Path

CSS = ("body{font:15px/1.5 -apple-system,Segoe UI,Arial,sans-serif;color:#1f2937;max-width:1100px;margin:2rem auto;padding:0 1.2rem}"
       "h1{font-size:1.6rem;border-bottom:3px solid #1f4e79;padding-bottom:.4rem;color:#1f4e79}h2{margin-top:1.8rem;color:#1f4e79}"
       "table{border-collapse:collapse;width:100%;margin:.6rem 0 1.2rem;font-size:.92rem}th{background:#1f4e79;color:#fff;text-align:left}"
       "th,td{border:1px solid #cbd5e1;padding:.4rem .55rem;vertical-align:top}tr:nth-child(even) td{background:#f4f7fb}"
       "code{background:#eef2f7;padding:0 .25rem;border-radius:3px}pre{background:#f3f4f6;padding:.7rem;overflow:auto}"
       "blockquote{border-left:4px solid #94a3b8;margin:.6rem 0;padding:.1rem .9rem;color:#475569}")


def inline(s: str) -> str:
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2).replace(".md", ".html") if not m.group(2).startswith("http") else m.group(2)}">{m.group(1)}</a>', s)
    return s


def convert(text: str, title: str) -> str:
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:j])) + "</pre>")
            i = j + 1
        elif re.match(r"#{1,6} ", ln):
            n = len(ln) - len(ln.lstrip("#"))
            out.append(f"<h{n}>{inline(ln[n:].strip())}</h{n}>")
            i += 1
        elif ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1]):
            head = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            out.append("<table><tr>" + "".join(f"<th>{inline(h)}</th>" for h in head) + "</tr>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>")
            i = j
        elif re.match(r"\s*([-*]|\d+\.) ", ln):
            tag = "ol" if re.match(r"\s*\d+\. ", ln) else "ul"
            items, j = [], i
            while j < len(lines) and re.match(r"\s*([-*]|\d+\.) ", lines[j]):
                items.append(re.sub(r"^\s*([-*]|\d+\.) ", "", lines[j]))
                j += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            i = j
        elif ln.startswith(">"):
            out.append(f"<blockquote>{inline(ln.lstrip('> '))}</blockquote>")
            i += 1
        elif ln.strip():
            para = [ln]
            j = i + 1
            while j < len(lines) and lines[j].strip() and not re.match(r"(#{1,6} |\||```|>|\s*([-*]|\d+\.) )", lines[j]):
                para.append(lines[j])
                j += 1
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            i = j
        else:
            i += 1
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{CSS}</style></head><body>\n"
            + "\n".join(out) + "\n</body></html>\n")


def md_to_html_file(md: Path) -> Path:
    text = md.read_text(encoding="utf-8")
    first = next((l.lstrip("# ").strip() for l in text.split("\n") if l.startswith("#")), md.stem)
    dst = md.with_suffix(".html")
    dst.write_text(convert(text, first), encoding="utf-8")
    return dst


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print("written:", md_to_html_file(Path(a)))
