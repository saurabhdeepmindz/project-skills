#!/usr/bin/env python3
"""
security_report.py - the security defect report after a release.

In plain words: reads the defect register (CSV) and writes SECURITY-DEFECT-REPORT-R<n>.md with every security-related defect:
whether the weakness is OWASP or Other, the OWASP class, why it was missed, and what is recommended; a summary by OWASP class and the count per release.

Usage:
  python security_report.py --register <DEFECT-REGISTER.csv> --upto R33 --out <folder> [--title "Project name"]
Columns used: ID, Title, Severity, Status, Found in release, Security class (OWASP / Other / Not security), OWASP class, Weakness, RCA category,
Escape point, Escaped from, Prevention recommendation, Artifacts to update, Prevention sprint and tasks, Prevention status. Generic.
"""
import argparse, collections, csv, re, sys
from pathlib import Path


def rel_no(s):
    m = re.match(r"R(\d+)", (s or "").strip())
    return int(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", required=True)
    ap.add_argument("--upto", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    upto = rel_no(a.upto)
    allrows = [r for r in csv.DictReader(open(a.register, encoding="utf-8-sig", newline="")) if (rel_no(r["Found in release"]) or 0) <= upto]
    rows = [r for r in allrows if r.get("Security class") in ("OWASP", "Other")]
    cls = collections.Counter(r["Security class"] for r in rows)
    ow = collections.Counter((r.get("OWASP class") or "").split(" (")[0] or "-" for r in rows if r["Security class"] == "OWASP")
    per = collections.defaultdict(collections.Counter)
    for r in rows:
        per[rel_no(r["Found in release"])][r["Security class"]] += 1
    L = [f"# Security defect report up to R{upto}" + (f" - {a.title}" if a.title else ""), "",
         f"Written by `security_report.py` from `{Path(a.register).name}`. Do not edit by hand. Every security-related defect is listed, whichever test, tool or person found it. **OWASP** means the weakness is one of the OWASP Top 10 classes (2021 codes are the spine, the 2025 name is in brackets); **Other** is a security matter outside the Top 10.", "",
         "## Summary", "", "| Item | Count |", "|---|---|",
         f"| Security-related defects | {len(rows)} (of {len(allrows)} in the register) |", f"| OWASP | {cls['OWASP']} |", f"| Other | {cls['Other']} |",
         f"| Open | {sum(1 for r in rows if r['Status'] not in ('Verified', 'Closed', 'Rejected'))} |", "",
         "### By OWASP class", "", "| OWASP class | Defects |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(ow.items())]
    L += ["", "### Found per release", "", "| Release | OWASP | Other |", "|---|---|---|"] + [f"| R{n} | {per[n]['OWASP']} | {per[n]['Other']} |" for n in sorted(per)]
    L += ["", "## The defects", "",
          "| Defect | Title | Severity | Status | OWASP or Other | OWASP class | Weakness | Root cause | Why it was missed (RCA) | Prevention recommendation | Artifacts to update | Sprint and tasks | Prevention status |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        why = (r.get("Escape point", "") + ": " + r.get("Escaped from", "")).strip(": ")
        cell = lambda k: (r.get(k, "") or "-").replace("|", "/").replace("\n", " ")
        L.append("| " + " | ".join([r["ID"], cell("Title"), r["Severity"], r["Status"], r["Security class"], cell("OWASP class"), cell("Weakness"), cell("RCA category"), why.replace("|", "/") or "-", cell("Prevention recommendation"), cell("Artifacts to update"), cell("Prevention sprint and tasks"), cell("Prevention status")]) + " |")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"SECURITY-DEFECT-REPORT-R{upto}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"SECURITY-DEFECT-REPORT-R{upto}.md: {len(rows)} security defects, OWASP {cls['OWASP']}, Other {cls['Other']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
