#!/usr/bin/env python3
"""build_rtm.py - build the Requirements Traceability Matrix (RTM) of one epic from the project documents.

Usage:
    python -I build_rtm.py --module <repo>/docs/modules/<MODULE> --epic EPIC-ADM-01 [--out <module>/rtm]
                           [--frd <FRD master json>] [--src <source folder with tests>] [--check]

Reads only. Writes RTM-<EPIC>.md / .csv / .html into --out (the previous set goes to --out/archive).
--check prints the gaps, writes nothing, exits 1 when there is a gap.

Sources
  docs/modules/<MODULE>/stories/<EPIC>*/stories.json      story, type, FRD ids, workflow, screens, acceptance criteria
  docs/modules/<MODULE>/lld/<EPIC>/LLD-*.md               latest LLD file and version; the story must appear in it
  docs/modules/<MODULE>/subtasks/<EPIC>/SUBTASKS-<story>-v*.md   latest version; sub-task ids and test-case codes
  docs/modules/<MODULE>/test-results-index/INDEX.md       release, sprint and result link per story
  --frd  FRD master json                 requirement text and black / blue
  --src  source folder                   test files tagged @tc / @workflow (proves a test exists)
"""
import argparse
import csv
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

COLS = ["FRD ID", "Requirement", "Black/Blue", "Epic", "IA workflow", "Screen", "Story", "Type", "Acceptance criteria",
        "LLD file", "LLD version", "Sub-task", "Test case", "Workflow test", "Release", "Sprint", "Test result", "Status"]


def vkey(p: Path):
    m = re.search(r"v(\d+)\.(\d+)", p.name)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def latest(files):
    files = sorted(files, key=vkey)
    return files[-1] if files else None


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def load_frd(path):
    out = {}
    if not path:
        return out
    d = json.loads(read(Path(path)))
    for sec in d.get("sections", []):
        for r in sec.get("requirements", []) or []:
            out[r["id"]] = r.get("text", "")
    return out


def load_index(docs: Path, epic: str):
    """story -> list of (release, sprint, result link)."""
    res = {}
    p = docs / "test-results-index" / "INDEX.md"
    if not p.exists():
        return res
    for line in read(p).splitlines():
        m = re.match(r"\|\s*(R\d+)\s*\|\s*(S\d+)\s*\|\s*([A-Z]+-[A-Z0-9]+-\d+)[^|]*\|\s*(.*)", line)
        if m:
            link = re.search(r"\]\(([^)]+)\)", m.group(4))
            res.setdefault(m.group(3), []).append((m.group(1), m.group(2), link.group(1) if link else ""))
    return res


def tests_in_source(src):
    found, wf = set(), set()
    if not src:
        return found, wf
    for p in Path(src).rglob("*"):
        if p.suffix in (".ts", ".tsx", ".py") and "node_modules" not in p.parts and "dist" not in p.parts and p.stat().st_size < 400000:
            t = read(p)
            found.update(re.findall(r"TC-[A-Z0-9]+-\d+-[A-Z]\d+", t))
            wf.update(re.findall(r"\b(?:WF|IT)-[A-Z0-9]+(?:-[A-Z0-9]+)*", t))
    return found, wf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True, help="the module folder, for example <repo>/docs/modules/<MODULE>")
    ap.add_argument("--epic", required=True)
    ap.add_argument("--out")
    ap.add_argument("--frd")
    ap.add_argument("--src")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--render-md", help="path of render_md.py (skill create-epic-lld); gives the html a left menu")
    a = ap.parse_args()
    docs, epic = Path(a.module), a.epic

    sj = next(iter(sorted(docs.glob(f"stories/{epic}*/stories.json"))), None)
    if not sj:
        sys.exit(f"no stories.json for {epic}")
    stories = json.loads(read(sj))["stories"]
    lld = latest(list((docs / "lld" / epic).glob("LLD-*.md")))
    lld_text = read(lld) if lld else ""
    lld_ver = (re.search(r"-(v[\d.]+)\.md$", lld.name).group(1) if lld else "")
    frd = load_frd(a.frd)
    index = load_index(docs, epic)
    tc_src, wf_src = tests_in_source(a.src)
    wf_src_all = sorted(wf_src)

    rows, gaps = [], []
    seen_frd = set()
    for s in stories:
        sid = s["id"]
        short = re.sub(r"^US-", "", sid).replace("-", "")[:5]  # ADM01
        num = sid.split("-")[-1]
        st = latest(list((docs / "subtasks" / epic).glob(f"SUBTASKS-{sid}-v*.md")))
        st_text = read(st) if st else ""
        sub = sorted(set(re.findall(r"ST-[A-Z0-9]+-\d+-[A-Z]+-\d+", st_text)))
        codes = sorted(set(re.findall(r"\b([CPEVU]\d{2})\b", st_text)))
        tcs = [f"TC-{short}-{num}-{c}" for c in codes]
        if a.src:
            tcs = [t for t in tcs if t in tc_src] + [f"{t} (no test file)" for t in tcs if t not in tc_src]
        wfid = s.get("workflow") or ""
        wf_tests = [w for w in wf_src_all if wfid and wfid in w]
        plan = index.get(sid, [])
        rel = ", ".join(sorted({p[0] for p in plan}))
        spr = ", ".join(sorted({p[1] for p in plan}))
        res = ", ".join(p[2] for p in plan if p[2])[:120]
        in_lld = bool(lld) and sid in lld_text
        acs = ", ".join(x[0] for x in s.get("ac", []))
        frd_ids = s.get("frd") or [""]
        for f in frd_ids:
            seen_frd.add(f)
            txt = frd.get(f, "")
            bb = "Blue" if txt.lower().startswith("suggested") else ("Black" if txt else "")
            miss = [n for n, v in (("LLD", in_lld), ("sub-task", sub), ("test case", tcs), ("sprint", spr), ("result", res)) if not v]
            status = "Not started" if len(miss) >= 4 else "In progress" if miss else ("Done" if wf_tests else "Done - no workflow test")
            rows.append([f, txt[:90], bb, epic, wfid, ", ".join(s.get("screens", [])), sid, s.get("type", ""), acs,
                         lld.name if in_lld else "", lld_ver if in_lld else "", ", ".join(sub), ", ".join(tcs),
                         ", ".join(wf_tests), rel, spr, res, status])
            if miss:
                gaps.append(f"{f} / {sid}: no {', '.join(miss)}")
        if not wf_tests:
            gaps.append(f"{sid}: no workflow test (WF-/IT- tag) for workflow {wfid or '-'}")
    # Scope of the gap check: the requirements the epic itself lists (a feature can be split over several epics);
    # without an epic file, every requirement of the features the stories touch.
    ej = latest(list((docs / "epics").glob(f"{epic}*/epic-v*.json")))
    scope = set()
    if ej:
        blocks = json.loads(read(ej)).get("blocks", [])
        for i, b in enumerate(blocks):
            if b.get("t") == "h5" and b.get("text") == "Requirements covered" and i + 1 < len(blocks):
                scope = {r[0] for r in blocks[i + 1].get("rows", []) if re.fullmatch(r"FR-\d{3}\.\d+", str(r[0]))}
    feats = {f.split(".")[0] for f in seen_frd if f}
    for rid in sorted(frd):
        in_scope = (rid in scope) if scope else (rid.split(".")[0] in feats)
        if in_scope and rid not in seen_frd:
            gaps.insert(0, f"{rid}: requirement has no story")
            rows.append([rid, frd[rid][:90], "", epic, "", "", "", "", "", "", "", "", "", "", "", "", "", "Gap"])
    rows.sort(key=lambda r: (r[0], r[6]))
    counts = {k: sum(1 for r in rows if r[-1] == k) for k in ("Done", "Done - no workflow test", "In progress", "Not started", "Gap")}
    head = f"{len(rows)} rows: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v)
    print(head)
    for g in gaps:
        print("GAP", g)
    if a.check:
        sys.exit(1 if gaps else 0)

    out = Path(a.out or docs / "rtm")
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    arch = out / "archive"
    for ext in ("md", "csv", "html"):
        old = out / f"RTM-{epic}.{ext}"
        if old.exists():
            arch.mkdir(exist_ok=True)
            shutil.move(str(old), str(arch / f"RTM-{epic}_{stamp}_{datetime.datetime.now().strftime('%H%M%S')}.{ext}"))
    with open(out / f"RTM-{epic}.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    md = [f"# RTM - {epic}", "", f"Built {stamp} by `build_rtm.py` (skill maintain-rtm). Do not edit by hand: fix the source and run again.", "",
          "## Summary", "", f"**{head}.** LLD used: `{lld.name if lld else 'none'}`.", "",
          "## How to read", "", "One row per FRD requirement and story. Status: Done, Done - no workflow test, In progress, Not started, Gap.", "",
          "## Matrix", "", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    md += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    md += ["", "## Gaps", ""] + ([f"- {g}" for g in gaps] or ["None."])
    (out / f"RTM-{epic}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    if a.render_md:
        import subprocess
        subprocess.run([sys.executable, "-I", a.render_md, str(out / f"RTM-{epic}.md"), "--out", str(out / f"RTM-{epic}.html"),
                        "--title", f"RTM {epic}", "--subtitle", "Requirements Traceability Matrix"], check=True)
    else:
        try:
            import markdown
            body = markdown.markdown(chr(10).join(md), extensions=["tables"])
            (out / f"RTM-{epic}.html").write_text(
                "<!doctype html><meta charset=utf-8><title>RTM " + epic + "</title><style>body{font:13px Segoe UI,Arial;margin:20px}"
                "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:3px 6px;vertical-align:top}th{background:#0B5F5F;color:#fff}</style>"
                + body, encoding="utf-8")
        except ImportError:
            print("markdown not installed: html not written")
    print("written", out)


if __name__ == "__main__":
    main()
