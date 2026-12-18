#!/usr/bin/env python3
"""verify.py - check an HLD Markdown master before it is rendered or shared.

Usage:  python verify.py HLD-v1.md [--link-map https://site.example=path/to/local/site] [--docx HLD-v1.docx] [--html HLD-v1.html]

Prints one line per finding (ERROR stops sign-off, WARN is for the author to read) and ends with
"RESULT: PASS" or "RESULT: FAIL". The rules are the machine-checkable part of references/quality-checklist.md.
"""
import argparse, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hld_md, render_diagrams, render_bands

SECTIONS = ["Document Control", "Executive Summary", "50,000-ft System View", "Layered Technical View", "Detailed Component View",
            "Architecture Style & Patterns View", "Deployment View", "Architecture Style Decision", "Technology Stack",
            "Design Patterns Catalogue", "Auth & Security Design", "AI Layer Architecture", "Integration Architecture",
            "Multi-Tenancy & Data Isolation", "Non-Functional Requirements", "Requirements -> HLD Coverage Checklist",
            "Project Structure", "Workflow & Process Engine Design", "Data Architecture"]
REQUIRED_SUBS = {5: ["5.1", "5.2", "5.3", "5.4", "5.5", "5.6"], 6: ["6.1", "6.2", "6.3"],
                 7: ["7.1", "7.2", "7.3", "7.4", "7.5", "7.6", "7.7", "7.8", "7.9", "7.10", "7.11"],
                 9: ["9.1", "9.2"], 13: ["13.1", "13.2", "13.3", "13.4", "13.5", "13.6"], 15: ["15.1", "15.2"],
                 17: ["17.1", "17.2", "17.3", "17.4", "17.5"], 18: ["18.1"], 19: ["19.1"], 20: ["20.1", "20.2", "20.3"]}
DASH = "Dashboards and Analytics"   # section 20 (skill v2.3): required in new documents, a warning in older ones
TAIL = ["Gaps & Assumptions"]


def tree_libraries(text):
    """v2.4: names of the libraries listed under 'libs/' in the section 17.1 folder tree (None when there is no such tree)."""
    for m in re.finditer(r"```text\n(.*?)```", text, re.S):
        lines = m.group(1).split("\n")
        for i, ln in enumerate(lines):
            if re.match(r"^[\W_]*libs/\s*$", ln):
                names = []
                for nxt in lines[i + 1:]:
                    body = re.sub(r"^[\s\u2502\u251c\u2514\u2500|`+\-]+", "", nxt)
                    if not nxt.startswith("│"):
                        break
                    names += re.findall(r"\b([a-z][a-z0-9_]*)/", re.split(r"\s{2,}", body)[0])
                return names
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md"); ap.add_argument("--link-map", action="append", default=[]); ap.add_argument("--docx"); ap.add_argument("--html")
    a = ap.parse_args()
    text = open(a.md, encoding="utf-8").read()
    meta, blocks = hld_md.parse(text)
    err, warn = [], []
    # 1 sections
    secs = [s for s in hld_md.sections(blocks) if s[0] is not None]
    for n, title in enumerate(SECTIONS, 1):
        got = [s for s in secs if s[0] == n]
        if not got:
            err.append("section %d '%s' is missing" % (n, title))
        elif got[0][1].strip() != title:
            err.append("section %d title is '%s', expected '%s'" % (n, got[0][1], title))
    got20 = [s for s in secs if s[0] == 20]
    if not got20:
        warn.append("section 20 '%s' is missing (skill v2.3): add it, or write 'Not applicable - ' with a reason" % DASH)
    elif got20[0][1].strip() != DASH:
        err.append("section 20 title is '%s', expected '%s'" % (got20[0][1], DASH))
    nums = [s[0] for s in secs]
    if nums != sorted(nums):
        err.append("numbered sections are not in order: %s" % nums)
    heads = [b["text"] for b in blocks if b["type"] == "heading"]
    for t in TAIL:
        if not any(h.lower().startswith(t.lower()) for h in heads):
            err.append("closing section '%s' is missing" % t)
    sub_nums = set(m.group(1) for h in heads for m in [re.match(r"^(\d+\.\d+)\b", h)] if m)
    for sec, subs in REQUIRED_SUBS.items():
        if sec == 20 and not got20:
            continue
        for s in subs:
            if s not in sub_nums:
                err.append("sub-section %s is missing (section %d)" % (s, sec))
    # 2 leftovers
    for pat, label in ((r"\{\{.*?\}\}", "template placeholder"), (r"\bTBD\b", "TBD"), (r"\bTODO\b", "TODO"), (r"lorem ipsum", "filler text")):
        for m in re.finditer(pat, text, re.I if "lorem" in pat else 0):
            err.append("%s left in the document: %s" % (label, m.group(0)[:40]))
    for w in [x.strip() for x in meta.get("avoid_words", "").split(",") if x.strip()]:
        hits = len(re.findall(r"\b%s\b" % re.escape(w), text.split("\n---", 1)[-1], re.I))
        if hits:
            err.append("word to avoid '%s' appears %d time(s)" % (w, hits))
    # 3 status wording
    for b in blocks:
        if b["type"] == "para":
            t = hld_md.strip_tag(b["text"])[0]
            if re.match(r"^\**(Not applicable|Deferred|Not required)\**\s*$", t):
                err.append("status without a reason: '%s'" % t)
    # 3b library count (v2.4): a stated number of libraries must equal the libraries in the 17.1 tree
    libs = tree_libraries(text)
    if libs:
        for m in re.finditer(r"(?<![\d.\w])(\d+)\s+(?:[A-Za-z]+\s+)?librar(?:y|ies)\b", text):
            if int(m.group(1)) != len(libs):
                err.append("library count: the text says %s libraries but the 17.1 tree lists %d (%s)" % (m.group(1), len(libs), m.group(0)))
    # 4 section references
    # "SOW §7" or "FRD §23" point into other documents; only bare §n must exist here
    others = [x.strip() for x in meta.get("external_refs", "SOW, FRD, PRD, BRD, RFP, contract, Contract").split(",")]
    for m in re.finditer(r"§\s?(\d+)", text):
        before = text[max(0, m.start() - 12):m.start()].rstrip()
        if any(before.endswith(o) for o in others):
            continue
        if not 1 <= int(m.group(1)) <= len(SECTIONS) + 1:
            err.append("reference to a section that does not exist: §%s" % m.group(1))
    # 5 diagrams
    figs = hld_md.diagrams(blocks); ids = [d["id"] for d in figs]
    if len(figs) < 5:
        err.append("only %d diagram(s); at least 5 are expected (system, layers, components, style, deployment)" % len(figs))
    for i in set(ids):
        if ids.count(i) > 1:
            err.append("diagram id used twice: %s" % i)
    nbands = 0
    for d in figs:
        if d.get("kind", "mermaid") != "mermaid":
            nbands += 1
            try:
                render_bands.fragment(d, render_bands.Icons(None))
            except Exception as e:
                err.append("diagram %s cannot be read: %s" % (d["id"], e))
            continue
        try:
            g, _ = render_diagrams.parse_mermaid(d["src"])
            if not g.nodes:
                err.append("diagram %s has no nodes" % d["id"])
            for nid, n in g.nodes.items():
                if len(n["label"].split()) > 7:
                    warn.append("diagram %s: long label '%s'" % (d["id"], n["label"][:40]))
            used = set(x for e in g.edges for x in e[:2])
            lone = [n for n in g.nodes if n not in used]
            if g.edges and len(lone) > len(g.nodes) * 0.6 and not any(x in _ for e in g.edges for x in e[:2]):
                warn.append("diagram %s: %d of %d boxes have no arrow" % (d["id"], len(lone), len(g.nodes)))
        except Exception as e:
            err.append("diagram %s cannot be read: %s" % (d["id"], e))
    for m in re.finditer(r"Figure ([A-Z]+\d+)", text):
        if m.group(1) not in ids:
            err.append("text refers to Figure %s, which does not exist" % m.group(1))
    # 6 tables
    ntab = 0
    for b in blocks:
        if b["type"] == "table":
            ntab += 1
            if not b["rows"]:
                err.append("table with header '%s' has no rows" % " | ".join(b["header"])[:60])
            empty = sum(1 for r in b["rows"] for c in r if not c.strip())
            if empty:
                warn.append("table '%s...' has %d empty cell(s)" % (" | ".join(b["header"])[:40], empty))
    # 7 contract mode
    if meta.get("contract"):
        if not any("differences from the contract" in h.lower() or "differences from the sow" in h.lower() for h in heads):
            err.append("contract mode: the 'Differences from the contract' list is missing")
    if meta.get("engagement", "").strip().lower() == "discovery":
        for need in ("differences from existing team work", "confirmations needed from the client"):
            if not any(need in h.lower() for h in heads):
                err.append("discovery mode: the '%s' list is missing" % need)
    # 8 links
    urls = sorted(set(re.findall(r"\]\((https?://[^)\s]+)\)", text)) | set(re.findall(r"(?<![\(\[\w])(https?://[^\s)|<>`\]]+)", text)))
    maps = [x.split("=", 1) for x in a.link_map]
    checked = broken = 0
    for u in urls:
        for prefix, local in maps:
            if u.startswith(prefix):
                rel = u[len(prefix):].split("#")[0].split("?")[0].lstrip("/")
                p = os.path.join(local, rel.replace("/", os.sep)) if rel else os.path.join(local, "index.html")
                checked += 1
                if not os.path.exists(p):
                    broken += 1; err.append("link target not found locally: %s" % u)
    anchors = set("s-" + hld_md.slug(h) for h in heads)
    for m in re.finditer(r"\]\(#([^)]+)\)", text):
        if m.group(1) not in anchors:
            err.append("internal link to a heading that does not exist: #%s" % m.group(1))
    # 9 rendered files: no source markers may leak
    for path, kind in ((a.docx, "docx"), (a.html, "html")):
        if path and os.path.exists(path):
            raw = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "replace") if kind == "docx" else open(path, encoding="utf-8").read()
            raw = re.sub(r"<[^>]+>", "", raw)
            for tag in hld_md.SUGGEST_TAGS:
                c = raw.count(tag)
                if c:
                    err.append("%s: source marker %s is visible %d time(s)" % (kind, tag, c))
        elif path:
            err.append("%s file not found: %s" % (kind, path))
    sug = sum(text.count(t) for t in hld_md.SUGGEST_TAGS)
    for w in warn: print("WARN  " + w)
    for e in err: print("ERROR " + e)
    print("sections %d/%d | sub-sections %d | tables %d | diagrams %d (of which band / tier-flow %d) | suggested items %d | links %d (checked locally %d, broken %d)"
          % (len([n for n in nums if n and n <= len(SECTIONS) + 1]), len(SECTIONS) + 1, len(sub_nums), ntab, len(figs), nbands, sug, len(urls), checked, broken))
    print("RESULT: %s (%d error(s), %d warning(s))" % ("FAIL" if err else "PASS", len(err), len(warn)))
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
