#!/usr/bin/env python3
"""docs_check.py - run the document checks of the skills over the whole project. Prints one line per check and RESULT: PASS or FAIL.

Usage: python -I docs_check.py --project <root> --skills <skills folder>

Runs (each only when its inputs exist): check_stories, check_subtasks (every story), check_owasp and check_pseudo (every epic with an LLD),
check_perf (docs/), build_rtm --check (every epic; the notes "no sprint, result" and "no workflow test" are expected before code exists and do not fail), trigger_check --check (module checklist). A check whose script is missing from the
skills folder is reported as SKIPPED, never as passed.
"""
import argparse, glob, json, os, subprocess, sys, collections

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--skills", required=True)
    a = ap.parse_args(); root = os.path.abspath(a.project).replace("\\", "/"); S = a.skills.replace("\\", "/").rstrip("/")
    res = collections.OrderedDict(); fails = []; notes = [0]
    def sk(name, rel): p = f"{S}/{rel}"; return p if os.path.exists(p) else None
    def run(label, cmd, by_exit=False):
        o = subprocess.run([sys.executable, "-I"] + cmd, capture_output=True, text=True, encoding="utf8", errors="replace", cwd=root)
        if label == "RTM":
            real = [l for l in o.stdout.splitlines() if l.startswith("GAP") and "no sprint, result" not in l and "no workflow test" not in l]
            ok = not real and "Traceback" not in o.stderr
            notes[0] += sum(1 for l in o.stdout.splitlines() if l.startswith("GAP")) - len(real)
        else:
            ok = (o.returncode == 0) if by_exit else ("RESULT: PASS" in o.stdout)
        res.setdefault(label, [0, 0]); res[label][0 if ok else 1] += 1
        if not ok: fails.append((label, [l for l in (o.stdout + o.stderr).splitlines() if l.strip()][-2:]))
    skip = []
    def need(label, rel):
        p = sk(label, rel)
        if not p: skip.append(label)
        return p
    stories = need("check_stories", "create-user-stories/scripts/check_stories.py")
    subt = need("check_subtasks", "create-subtasks/scripts/check_subtasks.py")
    owasp = need("check_owasp", "create-epic-lld/scripts/check_owasp.py")
    pseudo = need("check_pseudo", "create-epic-lld/scripts/check_pseudo.py")
    perf = need("check_perf", "create-test-cases-performance/scripts/check_perf.py")
    rtm = need("build_rtm", "maintain-rtm/scripts/build_rtm.py")
    trig = need("trigger_check", "plan-module-completion/scripts/trigger_check.py")
    for sj in sorted(glob.glob(root + "/docs/modules/*/stories/EPIC-*/stories.json")):
        sj = sj.replace("\\", "/"); parts = sj.split("/"); code = parts[-4]; d = json.load(open(sj, encoding="utf8")); eid = d["meta"]["epic_id"]
        base = f"{root}/docs/modules/{code}"; epic = f"{base}/epics/{os.path.basename(os.path.dirname(sj))}/epic.json"
        llds = glob.glob(f"{base}/lld/{eid}/LLD-*.md"); lld = llds[0] if llds else None
        if stories and os.path.exists(epic):
            run("stories", [stories, sj, epic, "--images-dir", os.path.dirname(sj), "--require-security"])
        if subt and lld:
            for s in d["stories"]:
                md = f"{base}/subtasks/{eid}/SUBTASKS-{s['id']}-v0.1.md"
                if os.path.exists(md):
                    cmd = [subt, "--subtasks", md, "--lld", lld, "--stories", sj, "--story", s["id"], "--require-owasp"]
                    if s.get("type") == "FE": cmd.append("--require-hf")
                    run("sub-tasks", cmd)
        pc = f"{base}/lld/{eid}/pseudo-code"
        if lld and os.path.isdir(pc):
            if owasp: run("security criteria (OWASP)", [owasp, "--lld", lld, "--stories", sj, "--pseudo", pc, "--require"])
            if pseudo: run("pseudo-code", [pseudo, "--root", root, "--lld-dir", os.path.dirname(lld), "--files", pc])
        if rtm: run("RTM", [rtm, "--module", base, "--epic", eid, "--check", "--require-security"], by_exit=True)
    if perf and glob.glob(root + "/docs/**/TESTCASES-PERFORMANCE-*.md", recursive=True): run("performance cases", [perf, "--root", root + "/docs", "--require-targets"])
    cl = root + "/docs/module-checklist/MODULE-CHECKLIST.md"
    if trig and os.path.exists(cl): run("completion plan", [trig, cl, "--check"], by_exit=True)
    for k, (p, f) in res.items(): print(f"{'PASS' if not f else 'FAIL'}  {k}: {p} passed, {f} failed")
    if notes[0]: print(f"NOTE  RTM: {notes[0]} expected notes (no sprint or result yet; workflow tests are read from code that does not exist yet)")
    for s in skip: print(f"SKIPPED  {s}: script not found in the skills folder")
    for lab, tail in fails[:10]: print("  -", lab, tail)
    ok = not fails and bool(res)
    print("RESULT: " + ("PASS" if ok else "FAIL")); sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
