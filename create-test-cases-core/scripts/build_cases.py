#!/usr/bin/env python3
"""
build_cases.py - test-case document of ONE epic, with the acceptance-criteria-to-test-case trace.

In plain words: reads stories.json of an epic, scans the test files of the source repository for the tags
`@tc <ID>` and `@ac <ID>`, and writes
  TESTCASES-<EPIC>-vX.Y.md   (one section per story: AC table, cases, gaps)
  TRACE-<EPIC>-vX.Y.csv      (one row per AC and per test case)
A case that already has a test in the repository is "Automated"; a case that has none is "Proposed".
Nothing in the source repository is changed. Existing test-case IDs are never renamed.

Version 1.1 (11 Dec 2026): per-criterion cases use the story-plan IDs; extra letters V N W K.
Usage:
  python build_cases.py --stories <stories.json> --tests <dir> [--tests <dir>...] --out <folder> --version 0.1
         [--kinds functional,workflow,security,owasp-web] [--title "..."]
Generic: no client name is written by the script; the title comes from stories.json meta.
"""
import argparse, csv, io, json, re, sys
from pathlib import Path

# v1.1: per-criterion cases keep the story-plan IDs (J Jest/Vitest, P pytest, E Playwright, C contract, S security);
# extra cases proposed by this script use letters the story plan does not: V validation, N negative or error, W workflow journey, K keyboard
LAYERS = {"BE": "JP", "FE": "JE", "INT": "PE"}
TEST_EXT = {".py", ".ts", ".tsx", ".mjs", ".js"}
TC_RE = re.compile(r"@tc\s+(TC-[A-Z0-9]+-\d+-[A-Z]\d+)")
AC_RE = re.compile(r"@ac\s+(AC-[A-Za-z0-9-]+)")


def clean(t):
    return re.sub(r"\{/?(blue|black)\}", "", t or "").strip()


def scan_tests(dirs):
    """Return {tc_id: {"files": set, "acs": set}} from the tags in the test files."""
    found = {}
    for d in dirs:
        for p in Path(d).rglob("*"):
            if p.suffix not in TEST_EXT or "node_modules" in p.parts or "__pycache__" in p.parts:
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            marks = list(TC_RE.finditer(text))
            for i, m in enumerate(marks):
                end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
                window = text[m.start(): min(end, m.start() + 700)]
                e = found.setdefault(m.group(1), {"files": set(), "acs": set()})
                e["files"].add(p.name)
                e["acs"].update(AC_RE.findall(window))
    return found


def story_key(sid):
    """US-LGN01-001 -> LGN01-001 ; US-ADM01-001 -> ADM01-001."""
    return sid.replace("US-", "", 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", required=True)
    ap.add_argument("--tests", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--version", default="0.1")
    ap.add_argument("--kinds", default="functional,workflow")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    kinds = set(a.kinds.split(","))
    data = json.loads(Path(a.stories).read_text(encoding="utf-8"))
    meta, stories = data["meta"], data["stories"]
    epic = meta["epic_id"]
    found = scan_tests(a.tests)
    by_story = {}
    for tc, e in found.items():
        by_story.setdefault(tc.split("-")[1] + "-" + tc.split("-")[2], []).append(tc)

    rows = []  # trace rows
    out = []
    totals = dict(ac=0, ac_covered=0, tc_auto=0, tc_prop=0)
    for s in stories:
        sid = s["id"]
        key = story_key(sid)
        have = set(by_story.get(key, []))
        used = {tc: found[tc] for tc in have}
        acs = [(clean(x[0]), clean(x[2]), str(clean(x[1])).startswith("AC-SEC-")) for x in s.get("ac", [])]
        plain_i = sec_i = 0
        out.append(f"## {sid} - {clean(s['name'])}\n")
        out.append(f"Type {s.get('type','')} | workflow {s.get('workflow') or '-'} | screens {', '.join(s.get('screens') or []) or '-'}\n")
        out.append("### Acceptance criteria to test cases\n")
        out.append("| AC | Criterion | Test cases | State |\n|---|---|---|---|")
        gaps = []
        for acid, text, is_sec in acs:
            if is_sec:
                sec_i += 1; planned = [f"TC-{key}-S{sec_i:02d}"]
            else:
                plain_i += 1; planned = [f"TC-{key}-{l}{plain_i:02d}" for l in LAYERS.get(s.get("type"), "JP")]
            tcs = sorted(tc for tc, e in used.items() if acid in e["acs"])
            totals["ac"] += 1
            cells = []
            for tc in tcs:
                cells.append(f"{tc} (automated)")
                rows.append([epic, sid, acid, tc, "Automated", ";".join(sorted(used[tc]["files"]))])
            for tc in planned:
                if tc in tcs:
                    continue
                cells.append(f"{tc} (proposed)")
                rows.append([epic, sid, acid, tc, "Proposed", ""])
                totals["tc_prop"] += 1
            if tcs:
                totals["ac_covered"] += 1
            else:
                gaps.append((acid, text))
            out.append(f"| {acid} | {text} | {', '.join(cells)} | {'Automated' if tcs else 'Proposed'} |")
        # cases not tied to any listed AC (extra automated cases)
        tied = {tc for _, _, _, tc, st, _ in rows if st == "Automated"}
        extra = sorted(tc for tc in used if tc not in tied)
        if extra:
            out.append("\n### Automated cases with no listed AC\n")
            out.append("| Test case | Files |\n|---|---|")
            for tc in extra:
                out.append(f"| {tc} | {', '.join(sorted(used[tc]['files']))} |")
                rows.append([epic, sid, "", tc, "Automated (no AC tag)", ";".join(sorted(used[tc]["files"]))])
        # proposed negative, validation, workflow cases from the story text
        prop = []
        n = {"N": 0, "V": 0, "W": 0}
        taken = {tc for tc in have}
        def nxt(letter):
            n[letter] += 1
            while f"TC-{key}-{letter}{n[letter]:02d}" in taken:
                n[letter] += 1
            tc = f"TC-{key}-{letter}{n[letter]:02d}"
            taken.add(tc)
            return tc
        have_letters = {tc.rsplit("-", 1)[-1][0] for tc in have}
        n_e = sum(1 for tc in have if tc.rsplit("-", 1)[-1][0] == "N")
        n_v = sum(1 for tc in have if tc.rsplit("-", 1)[-1][0] == "V")
        alts, vals = (s.get("alt") or []), (s.get("vals") or [])
        # a story that already has as many automated error (or validation) cases as alternative flows (or field rules) is taken as covered
        if n_e < len(alts):
            for alt in alts:
                prop.append((nxt("N"), "negative or error", clean(alt)))
        if n_v < len(vals):
            for v in vals:
                prop.append((nxt("V"), "validation", f"{clean(v[0])}: {clean(v[1])} -> {clean(v[2])}"))
        if "workflow" in kinds and s.get("workflow") and s.get("wf_steps") is not None and not any(tc.rsplit("-", 1)[-1][0] == "W" for tc in have):
            prop.append((nxt("W"), "workflow", f"Journey {s['workflow']}: the steps of the workflow that touch this story ({', '.join(map(str, s['wf_steps'])) if isinstance(s['wf_steps'], list) else s['wf_steps']})"))
        if prop:
            out.append("\n### Proposed negative, validation and workflow cases (from the story text)\n")
            out.append("Only a case whose text is not already covered by an automated case is built; the tester removes a row that is covered.\n")
            out.append("| Test case | Kind | Case | State |\n|---|---|---|---|")
            for tc, kind, text in prop:
                out.append(f"| {tc} | {kind} | {text} | Proposed |")
                rows.append([epic, sid, "", tc, "Proposed", ""])
                totals["tc_prop"] += 1
        cids = list(s.get("owns", [])) + list(s.get("uses", []))
        if cids:
            out.append("\n### Contract cases (from the story contracts)\n")
            out.append("| Test case | Contract | Layer | State |\n|---|---|---|---|")
            for cid in cids:
                tc = f"TC-{key}-C{cid[-2:]}"
                lay = "pytest" if cid in s.get("owns", []) else "Playwright"
                st_ = "Automated" if tc in have else "Proposed"
                out.append(f"| {tc} | {cid} | {lay} | {st_} |")
                rows.append([epic, sid, "", tc, st_, ""])
                if st_ == "Proposed": totals["tc_prop"] += 1
        totals["tc_auto"] += len(used)
        out.append("")

    ver = a.version
    stem = f"TESTCASES-{epic}-v{ver}"
    folder = Path(a.out)
    folder.mkdir(parents=True, exist_ok=True)
    head = [f"# {a.title or 'Test cases'} - {epic} (v{ver})", "",
            f"Built by `build_cases.py` from `{Path(a.stories).name}` and the tags `@tc` and `@ac` in the test files. Do not edit by hand: change the story or the test and run again.", "",
            "## Summary", "", "| Item | Count |", "|---|---|",
            f"| Stories | {len(stories)} |",
            f"| Acceptance criteria | {totals['ac']} |",
            f"| Criteria with an automated test case | {totals['ac_covered']} |",
            f"| Criteria without one (gap) | {totals['ac'] - totals['ac_covered']} |",
            f"| Automated test cases found for these stories | {totals['tc_auto']} |",
            f"| Proposed cases (no test yet) | {totals['tc_prop']} |", "",
            "Letters (v1.1): per criterion J Jest or Vitest, P pytest, E Playwright (same IDs as the story test plan), S security, C contract; extra cases V validation, N negative or error, W workflow journey, K keyboard.", ""]
    (folder / f"{stem}.md").write_text("\n".join(head + out) + "\n", encoding="utf-8")
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(["Epic", "Story", "AC", "Test case", "State", "Files"])
    w.writerows(rows)
    (folder / f"TRACE-{epic}-v{ver}.csv").write_text(buf.getvalue(), encoding="utf-8-sig", newline="")
    print(f"{epic}: ACs {totals['ac']}, covered {totals['ac_covered']}, gaps {totals['ac']-totals['ac_covered']}, automated TCs {totals['tc_auto']}, proposed {totals['tc_prop']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
