"""
@file    make_sample_pdfs.py
@module  create-test-data
@description Builds a small set of synthetic PDF files for a document-processing product and a manifest.json
             (kind, pages, size, text characters, expected outcome; the files carry a random trailer id, so a hash is not stable). No real or personal data. Needs PyMuPDF (pymupdf).
@usage   python make_sample_pdfs.py --out <folder> [--large-pages 1000] [--with-eicar]
"""
import argparse, json, sys
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:
    try:
        import fitz
    except ImportError:
        sys.exit("RESULT: FAIL (PyMuPDF is needed: pip install pymupdf)")

FIXED_DATE = "D:20260101000000Z"
LOREM = ("This is synthetic sample text made for testing. It names no real person, company or account. "
         "Section %d describes a made-up process with a made-up amount of %d units.")


def new_doc():
    d = fitz.open()
    d.set_metadata({"title": "Synthetic sample", "author": "Test data generator", "creationDate": FIXED_DATE, "modDate": FIXED_DATE})
    return d


def text_page(doc, n, heading):
    page = doc.new_page()
    page.insert_text((72, 72), heading, fontsize=18)
    y = 110
    for i in range(1, 9):
        page.insert_text((72, y), LOREM % (n * 10 + i, n * 100 + i), fontsize=10)
        y += 22
    page.insert_text((72, 780), f"Page {n}", fontsize=9)
    return page


def native_text(pages=3):
    d = new_doc()
    for n in range(1, pages + 1):
        text_page(d, n, f"Native text sample, page {n}")
    return d


def table_heavy():
    d = new_doc()
    page = d.new_page()
    page.insert_text((72, 60), "Table sample", fontsize=16)
    x0, y0, cw, rh = 72, 90, 110, 24
    for r in range(8):
        for c in range(4):
            rect = fitz.Rect(x0 + c * cw, y0 + r * rh, x0 + (c + 1) * cw, y0 + (r + 1) * rh)
            page.draw_rect(rect, width=0.6)
            label = ["Item", "Units", "Rate", "Amount"][c] if r == 0 else f"{[f'Item {r}', r * 3, 10 + r, r * 3 * (10 + r)][c]}"
            page.insert_text((rect.x0 + 4, rect.y0 + 16), str(label), fontsize=9)
    return d


def form_doc():
    d = new_doc()
    page = d.new_page()
    page.insert_text((72, 60), "Form sample", fontsize=16)
    for i, (label, kind) in enumerate([("Name", fitz.PDF_WIDGET_TYPE_TEXT), ("City", fitz.PDF_WIDGET_TYPE_TEXT), ("Agree", fitz.PDF_WIDGET_TYPE_CHECKBOX)]):
        y = 100 + i * 40
        page.insert_text((72, y + 12), label, fontsize=10)
        w = fitz.Widget()
        w.field_name = label.lower()
        w.field_type = kind
        w.rect = fitz.Rect(160, y, 360, y + 18) if kind == fitz.PDF_WIDGET_TYPE_TEXT else fitz.Rect(160, y, 178, y + 18)
        page.add_widget(w)
    return d


def scanned(pages=2):
    src = native_text(pages)
    out = new_doc()
    for p in src:
        pix = p.get_pixmap(dpi=110, colorspace=fitz.csGRAY)
        page = out.new_page(width=p.rect.width, height=p.rect.height)
        page.insert_image(page.rect, pixmap=pix)
    return out


def text_chars(path):
    """Characters of extractable text on page 1 (0 for a scan, a corrupt file or a locked one)."""
    try:
        d = fitz.open(path)
        n = 0 if d.needs_pass or d.page_count == 0 else len(d[0].get_text().strip())
        d.close()
        return n
    except Exception:
        return 0


def save(doc, path, **kw):
    doc.save(path, garbage=3, deflate=True, **kw)
    doc.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--large-pages", type=int, default=0, help="also build one large file with this many pages (not for the repository)")
    ap.add_argument("--with-eicar", action="store_true", help="also write the standard anti-virus test string as a file (antivirus tools may remove it)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    items = []

    def add(name, kind, pages, outcome, note):
        f = out / name
        items.append({"file": name, "kind": kind, "pages": pages, "bytes": f.stat().st_size, "text_chars": text_chars(f), "expected": outcome, "note": note})

    save(native_text(3), out / "native-text-3p.pdf");          add("native-text-3p.pdf", "native_text", 3, "accepted", "text can be extracted without OCR")
    save(table_heavy(), out / "table-heavy-1p.pdf");           add("table-heavy-1p.pdf", "table", 1, "accepted", "one 8 by 4 table with ruled lines")
    save(form_doc(), out / "form-fields-1p.pdf");              add("form-fields-1p.pdf", "form", 1, "accepted", "two text fields and one checkbox")
    save(scanned(2), out / "scanned-image-2p.pdf");            add("scanned-image-2p.pdf", "scanned", 2, "accepted", "image only, needs OCR")
    save(native_text(1), out / "password-protected-1p.pdf", encryption=fitz.PDF_ENCRYPT_AES_256, user_pw="test-open", owner_pw="test-owner")
    add("password-protected-1p.pdf", "password", 1, "needs_password", "open password is test-open (test only)")
    good = (out / "native-text-3p.pdf").read_bytes()
    (out / "corrupt-truncated.pdf").write_bytes(good[: int(len(good) * 0.55)]); add("corrupt-truncated.pdf", "corrupt", 0, "rejected_or_repaired", "cut off at 55 percent")
    (out / "not-a-pdf.pdf").write_text("This file is plain text with a PDF name.\n", encoding="utf-8"); add("not-a-pdf.pdf", "wrong_type", 0, "rejected", "content is not a PDF")
    if a.large_pages:
        d = new_doc()
        for n in range(1, a.large_pages + 1):
            text_page(d, n, f"Large file, page {n}")
        save(d, out / f"large-{a.large_pages}p.pdf"); add(f"large-{a.large_pages}p.pdf", "large", a.large_pages, "depends_on_limit", "built on demand; keep out of the repository")
    if a.with_eicar:
        s = r"X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
        (out / "eicar-test.pdf").write_text(s, encoding="ascii"); add("eicar-test.pdf", "malware_marker", 0, "quarantined", "standard anti-virus test string; not a real threat")
    (out / "manifest.json").write_text(json.dumps({"generator": "make_sample_pdfs.py", "files": items}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(items)} files and manifest.json in {out}")
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
