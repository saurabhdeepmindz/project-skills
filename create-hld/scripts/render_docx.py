#!/usr/bin/env python3
"""render_docx.py - turn the HLD Markdown master into a Word file in the house style.

Usage:  python render_docx.py HLD-v1.md --out HLD-v1.docx [--diagrams diagrams] [--style style.json]

Needs: python-docx (pip install python-docx). Diagrams must be drawn first (render_diagrams.py).
The look (fonts, colours, page, header/footer) comes from style.json; the defaults below are the
house style used for requirement documents (Arial, navy headings, navy table headers).
Cover, document history and colour note come from the front matter of the Markdown file.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hld_md
from docx import Document
from docx.shared import Pt, Emu, RGBColor, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

DEFAULT_STYLE = {
    "font": "Arial", "mono": "Consolas",
    "navy": "1B3A5C", "mid": "2E6DA4", "blue": "1565C0", "grey": "555555", "band": "F5F7FA",
    "page_w_cm": 21.59, "page_h_cm": 27.94, "margin_lr_cm": 1.905, "margin_top_cm": 3.0, "margin_bottom_cm": 2.1,
    "body_pt": 10, "table_pt": 9, "h1_pt": 16, "h2_pt": 13, "h3_pt": 11, "h4_pt": 10,
    "footer_left": "Confidential", "h1_new_page": True,
}


def rgb(h):
    return RGBColor.from_string(h.upper())


class Writer:
    def __init__(self, meta, style, diagram_dir):
        self.m, self.st, self.ddir = meta, style, diagram_dir
        self.doc = Document()
        self.usable = None
        self._setup()
        self.fig = hld_md.load_figures(diagram_dir)

    # ---------- set-up ----------
    def _setup(self):
        st, doc = self.st, self.doc
        from docx.shared import Cm
        s = doc.sections[0]
        s.page_width, s.page_height = Cm(st["page_w_cm"]), Cm(st["page_h_cm"])
        s.left_margin = s.right_margin = Cm(st["margin_lr_cm"])
        s.top_margin, s.bottom_margin = Cm(st["margin_top_cm"]), Cm(st["margin_bottom_cm"])
        s.header_distance = Cm(1.25); s.footer_distance = Cm(1.0)
        self.usable = s.page_width - s.left_margin - s.right_margin
        self.usable_tw = int(self.usable / 635)
        n = doc.styles["Normal"]
        n.font.name = st["font"]; n.font.size = Pt(st["body_pt"])
        n.element.rPr.rFonts.set(qn("w:eastAsia"), st["font"])
        n.paragraph_format.space_after = Pt(6); n.paragraph_format.space_before = Pt(0)
        for lvl, key, before, after in ((1, "h1_pt", 0, 10), (2, "h2_pt", 14, 6), (3, "h3_pt", 10, 4), (4, "h4_pt", 8, 3)):
            h = doc.styles["Heading %d" % lvl]
            h.font.name = st["font"]; h.font.size = Pt(st[key]); h.font.bold = True; h.font.italic = False
            h.font.color.rgb = rgb(st["navy"])
            rf = h.element.rPr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts"); h.element.rPr.insert(0, rf)
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rf.set(qn(a), st["font"])
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
                if rf.get(qn(a)) is not None:
                    del rf.attrib[qn(a)]
            h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.keep_with_next = True
        for name in ("List Bullet", "List Bullet 2", "List Bullet 3", "List Number", "List Number 2"):
            ls = doc.styles[name]; ls.font.name = st["font"]; ls.font.size = Pt(st["body_pt"])
            ls.paragraph_format.space_after = Pt(3)
        self._header_footer(s)

    def _run(self, p, text, size=None, bold=None, italic=None, color=None, font=None):
        r = p.add_run(text)
        f = r.font
        f.name = font or self.st["font"]
        r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), f.name)
        if size: f.size = Pt(size)
        if bold is not None: f.bold = bold
        if italic is not None: f.italic = italic
        if color: f.color.rgb = rgb(color)
        return r

    def _field(self, p, instr, size, color):
        for kind, text in (("begin", None), (None, instr), ("separate", None), (None, "1"), ("end", None)):
            r = self._run(p, "", size=size, color=color)
            if kind:
                fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), kind); r._r.append(fc)
            elif text == instr:
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = " %s " % instr; r._r.append(it)
            else:
                r.text = text

    def _tab_right(self, p):
        pPr = p._p.get_or_add_pPr(); tabs = OxmlElement("w:tabs")
        for pos in ("4320", "4680", "8640", "9360"):  # clear the template's centre and right stops
            c = OxmlElement("w:tab"); c.set(qn("w:val"), "clear"); c.set(qn("w:pos"), pos); tabs.append(c)
        t = OxmlElement("w:tab")
        t.set(qn("w:val"), "right"); t.set(qn("w:pos"), str(self.usable_tw)); tabs.append(t); pPr.append(tabs)

    def _header_footer(self, s):
        st, m = self.st, self.m
        hp = s.header.paragraphs[0]; self._tab_right(hp)
        self._run(hp, m.get("header_left", m.get("product", "")), size=9, bold=True, color=st["navy"])
        self._run(hp, "\t" + m.get("header_right", m.get("document", "High-Level Design (HLD)")), size=9, color=st["navy"])
        pPr = hp._p.get_or_add_pPr(); bd = OxmlElement("w:pBdr"); b = OxmlElement("w:bottom")
        for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "4"), ("w:color", st["navy"])):
            b.set(qn(k), v)
        bd.append(b); pPr.append(bd)
        fp = s.footer.paragraphs[0]; self._tab_right(fp)
        self._run(fp, m.get("footer_left", st["footer_left"]), size=9, bold=True, color=st["grey"])
        self._run(fp, "\tPage ", size=9, color=st["grey"]); self._field(fp, "PAGE", 9, st["grey"])
        self._run(fp, " of ", size=9, color=st["grey"]); self._field(fp, "NUMPAGES", 9, st["grey"])

    # ---------- inline ----------
    def _link(self, p, text, url, size, italic=False):
        if url.startswith("#"):
            h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), url[1:])
        else:
            rid = p.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
            h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
        r = OxmlElement("w:r"); rPr = OxmlElement("w:rPr")
        rf = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), self.st["font"])
        rPr.append(rf)
        if italic:
            rPr.append(OxmlElement("w:i"))
        c = OxmlElement("w:color"); c.set(qn("w:val"), self.st["blue"]); rPr.append(c)
        u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rPr.append(u)
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rPr.append(sz)
        r.append(rPr); t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = text; r.append(t)
        h.append(r); p._p.append(h)

    def inline(self, p, text, size=None, color=None, italic=None, bold=None):
        size = size or self.st["body_pt"]
        any_sug = False
        for seg, sug in hld_md.segments(text):
            c, it = (self.st["blue"], True) if sug else (color, italic)
            any_sug = any_sug or sug
            for r in hld_md.inline(seg):
                if r.get("url"):
                    self._link(p, r["t"], r["url"], size, bool(it))
                elif r.get("code"):
                    self._run(p, r["t"], size=size - 0.5, color=c or "000000", font=self.st["mono"], italic=it)
                else:
                    self._run(p, r["t"], size=size, bold=True if (r.get("b") or bold) else None,
                              italic=True if (r.get("i") or it) else None, color=c or "000000")
        return any_sug

    # ---------- blocks ----------
    def bookmark(self, p, name):
        self._bm = getattr(self, "_bm", 0) + 1
        a = OxmlElement("w:bookmarkStart"); a.set(qn("w:id"), str(self._bm)); a.set(qn("w:name"), name)
        b = OxmlElement("w:bookmarkEnd"); b.set(qn("w:id"), str(self._bm))
        p._p.insert(0, a); p._p.append(b)

    def heading(self, level, text, first=False):
        lvl = max(1, min(4, level - 1))
        p = self.doc.add_heading("", level=lvl)
        if lvl == 1 and self.st.get("h1_new_page") and not first:
            p.paragraph_format.page_break_before = True
        self._run(p, text, size=self.st["h%d_pt" % lvl], bold=True, color=self.st["navy"])
        self.bookmark(p, "s_" + hld_md.slug(text)[:36].replace("-", "_"))

    def para(self, text):
        p = self.doc.add_paragraph()
        if re.match(r"^(\[S\]\s*)?(Note|Scope note|Reading note):", text):
            self.inline(p, text, color=self.st["blue"], italic=True)
        elif re.match(r"^(Not applicable|Deferred|Not required)\b", hld_md.strip_tag(text)[0]):
            self.inline(p, text, color=self.st["grey"], italic=True)
        else:
            self.inline(p, text)

    def list(self, items):
        for it in items:
            lv = min(it["level"], 2)
            if it["ordered"]:
                # numbers are written out, so every list starts again at the number in the Markdown
                p = self.doc.add_paragraph()
                p.paragraph_format.left_indent = Pt(18 * (lv + 1)); p.paragraph_format.first_line_indent = Pt(-18)
                p.paragraph_format.space_after = Pt(3)
                self._run(p, it["num"].rstrip(".)") + ".\t", size=self.st["body_pt"], color="000000")
                pPr = p._p.get_or_add_pPr(); tabs = OxmlElement("w:tabs"); t = OxmlElement("w:tab")
                t.set(qn("w:val"), "left"); t.set(qn("w:pos"), str(360 * (lv + 1))); tabs.append(t); pPr.append(tabs)
            else:
                p = self.doc.add_paragraph(style="List Bullet" + ("" if lv == 0 else " %d" % (lv + 1)))
            self.inline(p, it["text"])

    def _cell(self, cell, text, header=False, width=None):
        st = self.st
        tcPr = cell._tc.get_or_add_tcPr()
        if width:
            w = tcPr.find(qn("w:tcW"))
            if w is None:
                w = OxmlElement("w:tcW"); tcPr.insert(0, w)
            w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(width))
        if header:
            shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), st["navy"]); tcPr.append(shd)
        parts = re.split(r"\s*<br\s*/?>\s*", text) if text else [""]
        for k, part in enumerate(parts):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            p.paragraph_format.space_before = Twips(60); p.paragraph_format.space_after = Twips(60)
            if header:
                self._run(p, hld_md.plain(part), size=st["table_pt"], bold=True, color="FFFFFF")
            else:
                self.inline(p, part, size=st["table_pt"])

    def table(self, header, rows):
        n = len(header); total = self.usable_tw
        mins, weights = [], []
        for c in range(n):
            col = [header[c]] + [r[c] for r in rows]
            words = [w for x in col for w in re.split(r"[\s/]+|<br\s*/?>", hld_md.plain(x)) if w]
            longest = max((len(w) for w in words), default=4)
            mins.append(min(int(longest * 104) + 230, int(total * 0.45)))
            avg = sum(min(len(hld_md.plain(x)), 120) for x in col) / max(1, len(col))
            weights.append(max(avg, 3) ** 0.8)
        if sum(mins) >= total:
            widths = [int(m * total / sum(mins)) for m in mins]
        else:
            spare = total - sum(mins)
            widths = [m + int(spare * w / sum(weights)) for m, w in zip(mins, weights)]
        widths[widths.index(max(widths))] += total - sum(widths)
        t = self.doc.add_table(rows=1 + len(rows), cols=n)
        t.alignment = WD_TABLE_ALIGNMENT.LEFT; t.autofit = False
        tblPr = t._tbl.tblPr
        bd = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement("w:" + side)
            for k, v in (("w:val", "single"), ("w:sz", "4"), ("w:space", "0"), ("w:color", "auto")):
                e.set(qn(k), v)
            bd.append(e)
        tblPr.append(bd)
        tw = OxmlElement("w:tblW"); tw.set(qn("w:type"), "dxa"); tw.set(qn("w:w"), str(total))
        old = tblPr.find(qn("w:tblW"))
        if old is not None: tblPr.remove(old)
        tblPr.append(tw)
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
        grid = t._tbl.tblGrid
        for k, gc in enumerate(grid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(widths[k]))
        for c in range(n):
            self._cell(t.rows[0].cells[c], header[c], header=True, width=widths[c])
        trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); trPr.append(th)
        for ri, r in enumerate(rows):
            tr = t.rows[ri + 1]
            cs = OxmlElement("w:cantSplit"); tr._tr.get_or_add_trPr().append(cs)
            for c in range(n):
                self._cell(tr.cells[c], r[c], width=widths[c])
        sp = self.doc.add_paragraph(); sp.paragraph_format.space_after = Pt(2)

    def code(self, text):
        t = self.doc.add_table(rows=1, cols=1); t.autofit = False
        cell = t.rows[0].cells[0]
        tcPr = cell._tc.get_or_add_tcPr()
        w = OxmlElement("w:tcW"); w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(self.usable_tw)); tcPr.append(w)
        shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), self.st["band"]); tcPr.append(shd)
        lines = text.split("\n")
        for k, ln in enumerate(lines):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
            self._run(p, ln if ln else " ", size=8, font=self.st["mono"], color="222222")
        sp = self.doc.add_paragraph(); sp.paragraph_format.space_after = Pt(2)

    def _picture(self, path, width, keep=True):
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = keep
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(path, width=width)

    def _caption(self, d, extra=""):
        c = self.doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._run(c, "Figure %s - %s%s" % (d["id"], d["title"], extra), size=9, italic=True, color=self.st["grey"])
        return c

    def _html_link(self, d, info, lead):
        base = self.m.get("site_url", "").rstrip("/")
        if not base or not info:
            return
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._run(p, lead + " ", size=9, color=self.st["grey"])
        self._link(p, "%s/diagrams/%s.html" % (base, info["base"]), "%s/diagrams/%s.html" % (base, info["base"]), 9)

    def _split_tall(self, path, parts):
        """Cut a tall picture into `parts` pieces at white rows (between bands), so each piece fits a page."""
        from PIL import Image
        im = Image.open(path).convert("RGB"); w, h = im.size
        grey = im.convert("L"); cuts = [0]
        for k in range(1, parts):
            target = int(h * k / parts); best = target
            for off in range(0, int(h * 0.12)):
                found = False
                for y in (target - off, target + off):
                    # a "white row" may still be crossed by the thin side borders of the card and of a group
                    if 0 < y < h and sum(grey.crop((0, y, w, y + 1)).histogram()[:248]) <= 14:
                        best = y; found = True; break
                if found:
                    break
            cuts.append(best)
        cuts.append(h); out = []
        for k in range(parts):
            f = "%s-part%d.png" % (path[:-4], k + 1)
            im.crop((0, cuts[k], w, cuts[k + 1])).save(f); out.append((f, cuts[k + 1] - cuts[k]))
        return out, w

    def diagram(self, d):
        info = self.fig.get(d["id"]); kind = d.get("kind", "mermaid")
        path = os.path.join(self.ddir, info["base"] + ".png") if info else None
        max_w = self.usable; max_h = int(Emu(914400 * 7.6))
        if kind == "mermaid":
            if path and os.path.exists(path):
                from PIL import Image
                w, h = Image.open(path).size
                width = max_w if w / h >= max_w / max_h else int(max_h * w / h)
                natural = int(914400 * w / float(info.get('dpi', 170)))
                self._picture(path, min(width, int(natural * 1.05)))
            else:
                p = self.doc.add_paragraph(); self._run(p, "[diagram %s not drawn]" % d["id"], color="AA0000")
            self._caption(d)
            if info and info.get("scale", 1) < 0.7:
                self._html_link(d, info, "Larger version:")
            return
        # band view or tier-column flow: a picture taken from its HTML page, or a link when there is no picture
        if path and info.get("png") and os.path.exists(path):
            from PIL import Image
            w, h = Image.open(path).size
            css_w = w / float(info.get("px_per_css", 2))
            width = int(max_w * min(1.0, css_w / 700.0))
            height = width * h / w
            if height > max_h and max_h / height >= 0.8:      # a little too tall: shrink slightly to keep it on one page
                width = int(width * max_h / height); height = max_h
            if height <= max_h * 1.04:
                self._picture(path, width); self._caption(d)
            else:
                parts = int(height // max_h) + 1
                pieces, pw = self._split_tall(path, parts)
                for k, (f, ph) in enumerate(pieces):
                    self._picture(f, width); self._caption(d, " (part %d of %d)" % (k + 1, len(pieces)))
            self._html_link(d, info, "HTML version:")
        else:
            c = self._caption(d)
            if self.m.get("site_url") and info:
                self._html_link(d, info, "This diagram is in the HTML version of the document:")
            else:
                p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                self._run(p, "This diagram is drawn in the HTML version of the document.", size=9, italic=True, color=self.st["grey"])

    # ---------- front pages ----------
    def cover(self, blocks):
        m, st = self.m, self.st
        self.doc.add_paragraph()
        p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
        self._run(p, m.get("product", "Product"), size=28, bold=True, color=st["navy"])
        p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
        self._run(p, m.get("document", "High-Level Design (HLD)"), size=20, color=st["mid"])
        if m.get("subtitle"):
            p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(16)
            self._run(p, m["subtitle"], size=13, color=st["grey"])
        self.doc.add_paragraph()
        for label, key in (("Client", "client"), ("Prepared by", "vendor"), ("System", "system"), ("Source", "source"),
                           ("Version", "version"), ("Status", "status"), ("Date", "date"), ("Author", "author")):
            if m.get(key):
                p = self.doc.add_paragraph(); p.paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(3)
                self._run(p, label + ":  ", size=11, bold=True, color=st["grey"])
                self._run(p, m[key], size=11, color=st["navy"])
        if m.get("colour_note"):
            self.doc.add_paragraph()
            p = self.doc.add_paragraph(); self._run(p, "Note on Colour Convention", size=10, bold=True, color=st["navy"])
            for part in m["colour_note"].split(" || "):
                p = self.doc.add_paragraph()
                if part.startswith("[S]"):
                    self.inline(p, part)
                else:
                    self.inline(p, part)
        # table of contents (static, two levels, with links)
        p = self.doc.add_heading("", level=1); p.paragraph_format.page_break_before = True
        self._run(p, "Table of Contents", size=st["h1_pt"], bold=True, color=st["navy"])
        for b in blocks:
            if b["type"] == "heading" and b["level"] in (2, 3):
                p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(1 if b["level"] == 3 else 2)
                p.paragraph_format.space_before = Pt(0 if b["level"] == 3 else 4)
                if b["level"] == 3:
                    p.paragraph_format.left_indent = Pt(16)
                anchor = "#s_" + hld_md.slug(b["text"])[:36].replace("-", "_")
                h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), anchor[1:])
                r = OxmlElement("w:r"); rPr = OxmlElement("w:rPr"); rf = OxmlElement("w:rFonts")
                for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                    rf.set(qn(a), st["font"])
                rPr.append(rf)
                if b["level"] == 2:
                    rPr.append(OxmlElement("w:b"))
                c = OxmlElement("w:color"); c.set(qn("w:val"), st["navy"]); rPr.append(c)
                sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "20" if b["level"] == 2 else "19"); rPr.append(sz)
                r.append(rPr); t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = b["text"]; r.append(t)
                h.append(r); p._p.append(h)
        figs = hld_md.diagrams(blocks)
        if figs:
            p = self.doc.add_paragraph(); p.paragraph_format.space_before = Pt(12)
            self._run(p, "List of figures", size=10, bold=True, color=st["navy"])
            for d in figs:
                p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(1)
                self._run(p, "Figure %s - %s" % (d["id"], d["title"]), size=9.5, color=st["navy"])

    def build(self, blocks):
        self.cover(blocks)
        first = False
        for b in blocks:
            t = b["type"]
            if t == "heading":
                if b["level"] == 1:
                    continue
                self.heading(b["level"], b["text"])
            elif t == "para": self.para(b["text"])
            elif t == "list": self.list(b["items"])
            elif t == "table": self.table(b["header"], b["rows"])
            elif t == "code": self.code(b["text"])
            elif t == "diagram": self.diagram(b)
        return self.doc


def render(md_path, out_path, diagram_dir=None, style=None):
    st = dict(DEFAULT_STYLE); st.update(style or {})
    meta, blocks = hld_md.parse(open(md_path, encoding="utf-8").read())
    w = Writer(meta, st, diagram_dir)
    w.build(blocks).save(out_path)
    return len(blocks)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("md"); ap.add_argument("--out", required=True); ap.add_argument("--diagrams", default=None); ap.add_argument("--style")
    a = ap.parse_args()
    style = json.load(open(a.style, encoding="utf-8")) if a.style else None
    n = render(a.md, a.out, a.diagrams or os.path.join(os.path.dirname(os.path.abspath(a.md)), "diagrams"), style)
    print("wrote %s (%d blocks)" % (a.out, n))
