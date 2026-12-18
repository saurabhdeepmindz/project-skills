"""hld_md.py - small Markdown reader shared by the create-hld renderers.

The HLD master is one Markdown file. This module turns it into a list of blocks
that render_docx.py, render_html.py, render_diagrams.py and verify.py all use, so
the Word file, the HTML page and the checks always see the same document.

Supported Markdown (kept deliberately small):
  front matter   --- key: value lines --- at the top (cover and style settings)
  headings       ## 1. Title  (section) / ### 1.1 Title / #### 1.1.1 Title
  paragraphs     plain text; a line starting with "Note:" is rendered as a note
  lists          "- item" (two-space indent per level) and "1. item"
  tables         pipe tables with a header row
  code           ``` fenced blocks (folder trees etc.)
  diagrams       <!-- diagram: ID | Title --> followed by a ```mermaid, ```bands or ```tierflow block
  inline         **bold**  _italic_  `code`  [text](url)
  source marker  [S] / [AI] / [DEFAULT] at the start of a paragraph, list item or
                 table cell = "suggested" item (rendered in the suggestion colour)
"""
import re

SUGGEST_TAGS = ("[S]", "[AI]", "[DEFAULT]")
DIAGRAM_RE = re.compile(r"<!--\s*diagram:\s*([A-Za-z0-9_-]+)\s*\|\s*(.*?)\s*-->")


def split_front_matter(text):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line and not line.strip().startswith("#"):
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"')
            text = text[end + 4:]
    return meta, text


def strip_tag(s):
    """Return (text, suggested?) with a leading source marker removed."""
    t = s.lstrip()
    for tag in SUGGEST_TAGS:
        if t.startswith(tag):
            return t[len(tag):].lstrip(), True
    return s, False


TAG_RE = re.compile(r"\[(?:S|AI|DEFAULT)\]\s*")


def segments(text):
    """Split an item into (text, suggested?) pieces.

    A marker at the very start marks the whole item. A marker inside the item marks the text
    from that point up to the next ' · ' separator, or to the end of the item.
    """
    t, whole = strip_tag(text)
    if whole:
        return [(TAG_RE.sub("", t), True)]
    if not TAG_RE.search(text):
        return [(text, False)]
    out, pos = [], 0
    for m in TAG_RE.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False))
        end = text.find(" · ", m.end())
        nxt = TAG_RE.search(text, m.end())
        stop = len(text)
        if end != -1: stop = end
        if nxt and nxt.start() < stop: stop = nxt.start()
        out.append((text[m.end():stop], True))
        pos = stop
    if pos < len(text):
        out.append((text[pos:], False))
    return [(a, b) for a, b in out if a]


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, i, code = [], "", 0, False
    while i < len(line):
        ch = line[i]
        if ch == "`":
            code = not code
        if ch == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"; i += 2; continue
        if ch == "|" and not code:
            cells.append(cur.strip()); cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur.strip())
    return cells


def parse(text):
    """Return (meta, blocks). Each block is a dict with a 'type' key."""
    meta, body = split_front_matter(text.replace("\r\n", "\n"))
    lines = body.split("\n")
    blocks, i, pending = [], 0, None
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1; continue
        m = DIAGRAM_RE.match(s)
        if m:
            pending = (m.group(1), m.group(2)); i += 1; continue
        if s.startswith("<!--"):
            while i < len(lines) and "-->" not in lines[i]:
                i += 1
            i += 1; continue
        if s.startswith("```"):
            lang = s[3:].strip()
            j = i + 1; buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                buf.append(lines[j]); j += 1
            src = "\n".join(buf)
            if lang in ("mermaid", "bands", "tierflow"):
                did, title = pending if pending else ("D%02d" % (1 + sum(1 for b in blocks if b["type"] == "diagram")), "Diagram")
                blocks.append({"type": "diagram", "kind": lang, "id": did, "title": title, "src": src})
                pending = None
            else:
                blocks.append({"type": "code", "lang": lang, "text": src})
            i = j + 1; continue
        m = re.match(r"^(#{1,5})\s+(.*)$", s)
        if m:
            blocks.append({"type": "heading", "level": len(m.group(1)), "text": m.group(2).strip()})
            i += 1; continue
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            header = split_row(s)
            j = i + 2; rows = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                r = split_row(lines[j])
                r = (r + [""] * len(header))[:len(header)]
                rows.append(r); j += 1
            blocks.append({"type": "table", "header": header, "rows": rows})
            i = j; continue
        if re.match(r"^\s*([-*]|\d+[.)])\s+", ln):
            items = []
            while i < len(lines) and lines[i].strip():
                mm = re.match(r"^(\s*)([-*]|\d+[.)])\s+(.*)$", lines[i])
                if mm:
                    items.append({"level": len(mm.group(1)) // 2, "ordered": mm.group(2)[0].isdigit(),
                                  "num": mm.group(2), "text": mm.group(3).strip()})
                elif items:
                    items[-1]["text"] += " " + lines[i].strip()
                i += 1
            blocks.append({"type": "list", "items": items})
            continue
        if s in ("---", "***"):
            i += 1; continue
        buf = [s]; j = i + 1
        while j < len(lines) and lines[j].strip() and not re.match(r"^(#{1,5}\s|```|\||\s*([-*]|\d+[.)])\s+|<!--)", lines[j]):
            buf.append(lines[j].strip()); j += 1
        blocks.append({"type": "para", "text": " ".join(buf)})
        i = j
    return meta, blocks


INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|(?<![A-Za-z0-9])_[^_\s][^_]*_(?![A-Za-z0-9]))")


def inline(text):
    """Split text into runs: list of dicts {t, b, i, code, url}."""
    out = []
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            for r in inline(part[2:-2]):
                r["b"] = True; out.append(r)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append({"t": part[1:-1], "code": True})
        elif part.startswith("[") and "](" in part and part.endswith(")"):
            label, url = part[1:-1].split("](", 1)
            out.append({"t": label, "url": url})
        elif part.startswith("_") and part.endswith("_") and len(part) > 2:
            for r in inline(part[1:-1]):
                r["i"] = True; out.append(r)
        else:
            out.append({"t": part})
    return out


def plain(text):
    return "".join(r["t"] for r in inline(TAG_RE.sub("", text)))


def slug(text):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-")


def sections(blocks):
    """Level-2 headings ('## 1. Title') in order: list of (number, title, text)."""
    out = []
    for b in blocks:
        if b["type"] == "heading" and b["level"] == 2:
            m = re.match(r"^(\d+)\.\s+(.*)$", b["text"])
            out.append((int(m.group(1)) if m else None, m.group(2) if m else b["text"], b["text"]))
    return out


def diagrams(blocks, kind=None):
    """All diagram blocks; kind = "mermaid" (arrows), "bands" (band view) or "tierflow" (flow in tier columns)."""
    return [b for b in blocks if b["type"] == "diagram" and (kind is None or b.get("kind", "mermaid") == kind)]


def load_figures(ddir):
    """id -> info for every drawn diagram (diagrams.json from render_diagrams, bands.json from render_bands)."""
    import json, os
    fig = {}
    for name in ("diagrams.json", "bands.json"):
        p = os.path.join(ddir or "", name)
        if ddir and os.path.exists(p):
            for d in json.load(open(p, encoding="utf-8")):
                fig[d["id"]] = d
    return fig
