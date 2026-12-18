"""
@file    check_test_data.py
@module  create-test-data
@description Checks datasets.json and the data-set index: every set has an id, purpose, owner and build kind; keys are unique;
             test passwords are marked test-only; the guard is set; every contract operation named exists; the index lists
             every set; the sample manifest matches the files; at least N separate units (tenants, companies) exist.
@usage   python check_test_data.py --data datasets.json [--index TEST-DATA-INDEX.md] [--samples <folder>] [--min-units 2] [--phase planning|ready]
"""
import argparse, json, os, re, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import testdata_lib as T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--index", default="")
    ap.add_argument("--samples", default="")
    ap.add_argument("--min-units", type=int, default=2)
    ap.add_argument("--phase", default="ready", choices=["planning", "ready"])
    a = ap.parse_args()
    errs, warns = [], []
    d = T.load(a.data)
    g = d.get("environmentGuard", {})
    if not g.get("variable") or not g.get("allowed") or any(x in ("prod", "production", "live") for x in g.get("allowed", [])):
        errs.append("D1 environmentGuard needs a variable and allowed values that do not include production")
    root = os.path.dirname(os.path.abspath(a.data))
    ops = T.operations(os.path.normpath(os.path.join(root, d["api"]["contract"]))) if d.get("api", {}).get("contract") else {}
    ids, keys, units = set(), set(), 0
    for s in d.get("sets", []):
        for f in ("id", "name", "purpose", "owner", "build"):
            if not s.get(f):
                errs.append(f"D2 set {s.get('id', '?')}: missing {f}")
        if s.get("id") in ids:
            errs.append(f"D3 duplicate set id {s.get('id')}")
        ids.add(s.get("id"))
        if not s.get("usedBy"):
            (warns if a.phase == "planning" else errs).append(f"D4 set {s.get('id')}: no test case uses it yet" + (" (allowed while planning)" if a.phase == "planning" else ""))
        for e in s.get("entities", []):
            if e["key"] in keys:
                errs.append(f"D5 duplicate key {e['key']}")
            keys.add(e["key"])
            if e.get("kind") in d.get("unitKinds", []):
                units += 1
            for ref in ("operation",):
                if e.get(ref) and ops and e[ref] not in ops:
                    errs.append(f"D6 {e['key']}: contract operation {e[ref]} not in the contract")
            for opk in ("find", "remove"):
                o = e.get(opk, {}).get("operation") if isinstance(e.get(opk), dict) else None
                if o and ops and o not in ops:
                    errs.append(f"D6 {e['key']}: {opk} operation {o} not in the contract")
            pw = e.get("password") or e.get("body", {}).get("password")
            if pw and not str(pw).startswith(d.get("testPasswordPrefix", "TEST-")):
                errs.append(f"D7 {e['key']}: a password must start with {d.get('testPasswordPrefix', 'TEST-')} so it cannot pass for a real one")
            blob = json.dumps(e).lower()
            if re.search(r"@(gmail|yahoo|outlook|hotmail)\.", blob):
                errs.append(f"D8 {e['key']}: looks like a real e-mail address; use the reserved domain example.test")
    if units < a.min_units:
        errs.append(f"D9 {units} unit(s) of kinds {d.get('unitKinds')}; at least {a.min_units} are needed to test separation")
    if a.index:
        txt = Path(a.index).read_text(encoding="utf-8")
        for i in ids:
            if not re.search(rf"\b{re.escape(i)}\b", txt):
                errs.append(f"D10 set {i} is not in the index")
    if a.samples:
        m = Path(a.samples) / "manifest.json"
        if not m.exists():
            warns.append("D11 no manifest.json in the samples folder (generate it with make_sample_pdfs.py)")
        else:
            for f in T.load(m)["files"]:
                if not (Path(a.samples) / f["file"]).exists():
                    errs.append(f"D11 sample {f['file']} is in the manifest but not on disk")
    print(f"Sets {len(ids)}; items {len(keys)}; units {units}; contract operations known {len(ops)}")
    for w in warns:
        print("WARN " + w)
    for e in errs:
        print("ERROR " + e, file=sys.stderr)
    print("RESULT: " + ("FAIL" if errs else "PASS"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
