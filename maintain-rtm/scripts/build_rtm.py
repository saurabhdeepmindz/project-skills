#!/usr/bin/env python3
"""build_rtm.py - build the Requirements Traceability Matrix (RTM) of one epic from the project documents.

Usage:
    python -I build_rtm.py --module <repo>/docs/modules/<MODULE> --epic EPIC-ADM-01 [--out <module>/rtm]
                           [--frd <FRD master json>] [--src <source folder with tests>] [--check] [--require-security]

Reads only. Writes RTM-<EPIC>.md / .csv / .html into --out (the previous set goes to --out/archive).
--check prints the gaps, writes nothing, exits 1 when there is a gap.
--require-security (v1.1): a story with no OWASP codes and no 'sec_none' reason, or whose security tests are not named /
    not in the source, is a gap. Without the flag the security columns are shown but are not gaps (story sets before v1.3).

New in v1.1 (columns OWASP, Security test, Performance test, Open defects, CR-baseline):
  OWASP             the story's 'owasp' codes (stories.json v1.3); '-' when the story gives a 'sec_none' reason
  Security test     TC-<epic>-<no>-S<nn>, one per security criterion (AC-SEC-...), named in the sub-task document
  Performance test  PF-... ids found in test files that also carry the story's @story tag (informative, never a gap)
  Open defects      defects of the story in docs/defects/DEFECT-REGISTER.csv that are not Verified, Closed or Rejected
  CR-baseline       the story builds criteria marked CR-baseline (work built ahead of a change request): the story field
                    'cr_baseline' is true (all its security criteria), or a list of epic criterion IDs, or the words appear in a criterion
A story with an open S1 or S2 defect is not Done: its Status is 'Blocked by defect'.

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
        "OWASP", "LLD file", "LLD version", "Sub-task", "Test case", "Security test", "Workflow test", "Performance test",
        "Release", "Sprint", "Test result", "Open defects", "CR-baseline", "Status"]
STATUSES = ("Done", "Done - no workflow test", "In progress", "Not started", "Blocked by defect", "Gap")
CLOSED_DEFECT = {"verified", "closed", "rejected"}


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
        m = re.match(r"\|\s*(R\d+)\s*\|\s*(S\d+(?:\.\d+)?)\s*\|\s*([A-Z]+-[A-Z0-9]+-\d+)[^|]*\|\s*(.*)", line)
        if m:
            link = re.search(r"\]\(([^)]+)\)", m.group(4))
            res.setdefault(m.group(3), []).append((m.group(1), m.group(2), link.group(1) if link else ""))
    return res


def load_defects(docs: Path):
    """story -> list of dicts (id, severity, status, reopens) for defects of that story that are still open.
    The register is project-wide: <docs root>/docs/defects/DEFECT-REGISTER.csv; <docs> here is docs/modules/<MODULE>."""
    out = {}
    p = docs.resolve().parent.parent / "defects" / "DEFECT-REGISTER.csv"
    if not p.exists():
        return out
    with open(p, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if not (r.get("ID") or "").strip():
                continue
            if (r.get("Status") or "").strip().lower() in CLOSED_DEFECT:
                continue
            for sid in re.findall(r"US-[A-Z0-9]+-\d{3}", r.get("Story") or ""):
                out.setdefault(sid, []).append({"id": r["ID"].strip(), "sev": (r.get("Severity") or "").strip()[:2].upper(),
                                                "status": (r.get("Status") or "").strip(), "reopens": (r.get("Reopen count") or "0").strip()})
    return out


def tests_in_source(src):
    found, wf, perf = set(), set(), {}
    if not src:
        return found, wf, perf
    for p in Path(src).rglob("*"):
        if p.suffix in (".ts", ".tsx", ".py") and "node_modules" not in p.parts and "dist" not in p.parts and p.stat().st_size < 400000:
            t = read(p)
            found.update(re.findall(r"TC-[A-Z0-9]+-\d+-[A-Z]\d+", t))
            wf.update(re.findall(r"\b(?:WF|IT)-[A-Z0-9]+(?:-[A-Z0-9]+)*", t))
            pf = re.findall(r"\bPF-[A-Z0-9]+(?:-[A-Z0-9]+)*", t)
            if pf:
                for sid in set(re.findall(r"@story\s+(US-[A-Z0-9]+-\d{3})", t)):
                    perf.setdefault(sid, set()).update(pf)
    return found, wf, perf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True, help="the module folder, for example <repo>/docs/modules/<MODULE>")
    ap.add_argument("--epic", required=True)
    ap.add_argument("--out")
    ap.add_argument("--frd")
    ap.add_argument("--src")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--require-security", action="store_true")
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
    tc_src, wf_src, perf_src = tests_in_source(a.src)
    wf_src_all = sorted(wf_src)
    defects = load_defects(docs)

    rows, gaps, cr_items = [], [], []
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
        wf_none = str(wfid).lower().startswith("none")  # a platform story has no workflow; it needs no workflow test
        plan = index.get(sid, [])
        rel = ", ".join(sorted({p[0] for p in plan}))
        spr = ", ".join(sorted({p[1] for p in plan}))
        res = ", ".join(p[2] for p in plan if p[2])[:120]
        in_lld = bool(lld) and sid in lld_text
        acs = ", ".join(x[0] for x in s.get("ac", []))
        # --- v1.1 security, performance, defects, CR-baseline
        sec_acs = [x for x in s.get("ac", []) if str(x[1]).replace("{blue}", "").startswith("AC-SEC-")]
        ow = s.get("owasp") or {}
        codes_ow = sorted({c for v in ow.values() for c in (v if isinstance(v, list) else [v])})
        sec_text = ", ".join(codes_ow) if codes_ow else ("-" if s.get("sec_none") else "")
        sec_tcs = [f"TC-{short}-{num}-S{i:02d}" for i in range(1, len(sec_acs) + 1)]
        sec_named = [t for t in sec_tcs if t.rsplit("-", 1)[1] in st_text]
        if a.src:
            sec_cell = [t for t in sec_named if t in tc_src] + [f"{t} (no test file)" for t in sec_named if t not in tc_src]
        else:
            sec_cell = sec_named
        perf_cell = ", ".join(sorted(perf_src.get(sid, [])))
        dfs = defects.get(sid, [])
        def_cell = ", ".join(f"{d['id']} ({d['sev'] or '?'}, {d['status']}" + (f", reopened {d['reopens']}x" if d["reopens"] not in ("", "0") else "") + ")" for d in dfs)
        blocking = [d for d in dfs if d["sev"] in ("S1", "S2")]
        crf = s.get("cr_baseline")
        if isinstance(crf, list):
            cr_ids = [x for x in crf]
        elif crf is True:
            cr_ids = [x[1] for x in sec_acs]
        else:
            cr_ids = [x[1] for x in s.get("ac", []) if "CR-baseline" in str(x[2]) or "CR-baseline" in str(x[1])]
        cr = bool(cr_ids)
        if cr:
            cr_items.append((sid, s.get("name", ""), ", ".join(cr_ids), sec_text or "-", ", ".join(sub)))
        sec_gap = []
        if a.require_security and not s.get("test_pack"):
            if not sec_acs and not s.get("sec_none"):
                sec_gap.append("no security criterion (AC-SEC-...) and no 'sec_none' reason")
            if len(sec_named) < len(sec_tcs):
                sec_gap.append("security test(s) not named in the sub-task document: " + ", ".join(t for t in sec_tcs if t not in sec_named))
            if a.src:
                sec_gap += [f"security test {t} has no test file" for t in sec_named if t not in tc_src]
        frd_ids = s.get("frd") or [""]
        for f in frd_ids:
            seen_frd.add(f)
            txt = frd.get(f, "")
            bb = "Blue" if txt.lower().startswith("suggested") else ("Black" if txt else "")
            miss = [n for n, v in (("LLD", in_lld), ("sub-task", sub), ("test case", tcs or sec_cell), ("sprint", spr), ("result", res)) if not v]
            status = "Not started" if len(miss) >= 4 else "In progress" if miss else ("Done" if (wf_tests or wf_none) else "Done - no workflow test")
            if blocking and status.startswith("Done"):
                status = "Blocked by defect"
            rows.append({"FRD ID": f, "Requirement": txt[:90], "Black/Blue": bb, "Epic": epic, "IA workflow": wfid,
                         "Screen": ", ".join(s.get("screens", [])), "Story": sid, "Type": s.get("type", ""), "Acceptance criteria": acs,
                         "OWASP": sec_text, "LLD file": lld.name if in_lld else "", "LLD version": lld_ver if in_lld else "",
                         "Sub-task": ", ".join(sub), "Test case": ", ".join(tcs), "Security test": ", ".join(sec_cell),
                         "Workflow test": ", ".join(wf_tests), "Performance test": perf_cell, "Release": rel, "Sprint": spr,
                         "Test result": res, "Open defects": def_cell, "CR-baseline": ("CR-baseline: " + ", ".join(cr_ids)) if cr else "", "Status": status})
            if miss:
                gaps.append(f"{f} / {sid}: no {', '.join(miss)}")
        for g in sec_gap:
            gaps.append(f"{sid}: {g}")
        for d in blocking:
            gaps.append(f"{sid}: open {d['sev']} defect {d['id']} ({d['status']}) blocks Done")
        if not wf_tests and not wf_none:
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
            rows.append({**{c: "" for c in COLS}, "FRD ID": rid, "Requirement": frd[rid][:90], "Epic": epic, "Status": "Gap"})
    rows.sort(key=lambda r: (r["FRD ID"], r["Story"]))
    counts = {k: sum(1 for r in rows if r["Status"] == k) for k in STATUSES}
    head = f"{len(rows)} rows: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v)
    n_open = {k: sum(1 for v in defects.values() for d in v if d["sev"] == k) for k in ("S1", "S2", "S3", "S4")}
    if any(n_open.values()):
        head += " · open defects: " + ", ".join(f"{v} {k}" for k, v in n_open.items() if v)
    if cr_items:
        head += f" · {len(cr_items)} stories with CR-baseline work"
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
        w.writerows([[r[c] for c in COLS] for r in rows])
    md = [f"# RTM - {epic}", "", f"Built {stamp} by `build_rtm.py` v1.1 (skill maintain-rtm). Do not edit by hand: fix the source and run again.", "",
          "## Summary", "", f"**{head}.** LLD used: `{lld.name if lld else 'none'}`.", "",
          "## How to read", "", "One row per FRD requirement and story. Status: Done, Done - no workflow test, In progress, Not started, "
          "Blocked by defect (an open S1 or S2 defect of the story), Gap. OWASP is an internal tag of the secure coding baseline; "
          "'-' means the story gives a reason for having no security criterion. Open defects come from `docs/defects/DEFECT-REGISTER.csv`.", "",
          "## Matrix", "", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    md += ["| " + " | ".join(str(r[c]).replace("|", "/") for c in COLS) + " |" for r in rows]
    md += ["", "## Gaps", ""] + ([f"- {g}" for g in gaps] or ["None."])
    md += ["", "## CR-baseline items", "", "Work built ahead of a change request (secure coding baseline). Use this list to support the invoice once the change request is approved.", ""]
    if cr_items:
        md += ["| Story | Name | Security criteria | OWASP | Sub-tasks |", "|---|---|---|---|---|"]
        md += ["| " + " | ".join(str(c).replace("|", "/") for c in it) + " |" for it in cr_items]
    else:
        md += ["None."]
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
