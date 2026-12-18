#!/usr/bin/env python3
"""
defect_trend.py - the defect trend report after a release.

In plain words: reads the defect register (CSV) and writes DEFECT-TREND-R<n>.md: defects found per release, by severity and by root cause,
how many escaped which check, whether each prevention action works (no defect of its category found after it was built), and one verdict line.

Usage:
  python defect_trend.py --register <DEFECT-REGISTER.csv> --upto R31 --out <folder> [--title "Project name"]
Columns used (names from the register): ID, Title, Severity, Found in release, RCA category, Escape point, Prevention action ID,
Prevention status, Prevention sprint and tasks, Status. Generic: no client name is written by the script.
"""
import argparse, collections, csv, re, sys
from pathlib import Path


def rel_no(s):
    m = re.match(r"R(\d+)", (s or "").strip())
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", required=True)
    ap.add_argument("--upto", required=True, help="release, for example R31: defects found in this release or earlier")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    upto = rel_no(a.upto)
    rows = [r for r in csv.DictReader(open(a.register, encoding="utf-8-sig", newline="")) if (rel_no(r["Found in release"]) or 0) <= upto]
    rels = sorted({rel_no(r["Found in release"]) for r in rows if rel_no(r["Found in release"])} | {upto})  # the release of the report is always a row, also with 0 defects
    sev = collections.defaultdict(collections.Counter)
    for r in rows:
        sev[rel_no(r["Found in release"])][r["Severity"]] += 1
    L = [f"# Defect trend up to R{upto}" + (f" - {a.title}" if a.title else ""), "",
         f"Written by `defect_trend.py` from `{Path(a.register).name}`. Do not edit by hand.", "",
         "## Found per release", "", "| Release | S1 | S2 | S3 | S4 | Total |", "|---|---|---|---|---|---|"]
    cum = 0
    for n in rels:
        c = sev[n]
        t = sum(c.values()); cum += t
        L.append(f"| R{n} | {c['S1']} | {c['S2']} | {c['S3']} | {c['S4']} | {t} |")
    L += ["", f"Total up to R{upto}: **{cum}**. Open now: **{sum(1 for r in rows if r['Status'] not in ('Verified', 'Closed', 'Rejected'))}**.", ""]
    cats = collections.Counter(r.get("RCA category", "") or "(not set)" for r in rows)
    L += ["## By root cause category", "", "| Category | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in cats.most_common()]
    esc = collections.Counter(r.get("Escape point", "") or "(not set)" for r in rows)
    L += ["", "## By escape point (the check that should have caught it)", "", "| Escape point | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in esc.most_common()]
    # prevention
    pas = collections.defaultdict(list)
    for r in rows:
        if r.get("Prevention action ID"):
            pas[r["Prevention action ID"]].append(r)
    L += ["", "## Prevention actions and whether they work", "",
          "A prevention action (PA) works when no defect of its root cause category has been found in a release **after** the release in which the PA was built. A PA that is not built yet is not measured.", "",
          "| PA | Defects it covers | Category | Status | Built in | Defects of the category since | Result |", "|---|---|---|---|---|---|---|"]
    for pa in sorted(pas):
        d = pas[pa]
        cat = d[0].get("RCA category", "")
        status = d[0].get("Prevention status", "")
        built = None
        if status in ("Built", "Working"):
            m = re.findall(r"R(\d+)", d[0].get("Prevention sprint and tasks", ""))
            built = int(m[0]) if m else None
        since = ""
        result = "not built yet: not measured"
        if built is not None:
            n = sum(1 for r in rows if r.get("RCA category") == cat and (rel_no(r["Found in release"]) or 0) > built)
            since = str(n)
            result = "working" if n == 0 else "**not working: a defect of this category was found after it**"
        L.append(f"| {pa} | {', '.join(x['ID'] for x in d)} | {cat} | {status} | {('R'+str(built)) if built else '-'} | {since or '-'} | {result} |")
    # verdict
    last = rels[-2:] if len(rels) >= 2 else rels
    tot = [sum(sev[n].values()) for n in last]
    if len(tot) == 2:
        verdict = "up" if tot[1] > tot[0] else "down" if tot[1] < tot[0] else "flat"
        L += ["", "## Verdict", "", f"Defects found in R{last[1]}: {tot[1]}; in R{last[0]}: {tot[0]}. The trend is **{verdict}**. " + ("Read the prevention table for the reason." if verdict != "down" else "Check that the fall comes from built prevention actions, not from fewer tests.")]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"DEFECT-TREND-R{upto}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"DEFECT-TREND-R{upto}.md: {cum} defects, {len(pas)} prevention actions")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
