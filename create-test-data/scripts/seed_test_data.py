"""
@file    seed_test_data.py
@module  create-test-data
@description Builds the data sets of datasets.json through the API of the project, in order, creating each item
             only when it is not there yet (repeatable). --dry-run prints the plan and checks every contract
             operation exists, and needs no server. Refuses to run unless the environment variable of the guard
             names an allowed environment.
@usage   python seed_test_data.py --data datasets.json [--sets T1,T2] [--dry-run]
         environment: the guard variable (for example APP_ENV=test), the base-URL variable, TEST_ADMIN_TOKEN
"""
import argparse, json, os, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import testdata_lib as T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--sets", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    data = T.load(a.data)
    if not a.dry_run:
        T.guard(data)
    root = os.path.dirname(os.path.abspath(a.data))
    contract = os.path.normpath(os.path.join(root, data["api"]["contract"]))
    ops = T.operations(contract)
    wanted = {x for x in a.sets.split(",") if x}
    base = os.environ.get(data["api"]["baseUrlVariable"], "")
    refs, counts, problems = {}, Counter(), []
    for s, e in T.entities(data):
        if wanted and s["id"] not in wanted:
            continue
        if s.get("build") != "seed" or s.get("onRequestOnly") and not wanted:
            continue
        for key in ("operation", "find"):
            cid = e.get(key, {}).get("operation") if key == "find" else e.get(key)
            if cid and cid not in ops:
                problems.append(f"{s['id']} {e['key']}: contract operation {cid} does not exist")
        if e.get("operation") not in ops:
            continue
        header = T.header_for(data, e)
        method, path = ops[e["operation"]]
        path = T.fill_path(path, e.get("pathParams"), refs) if not a.dry_run else path
        if a.dry_run:
            print(f"  {s['id']:4} {e['kind']:14} {e['key']:28} {e['operation']} {method} {path}" + (f"  as {e['as']}" if e.get("as") else ""))
            for af in e.get("after", []):
                if af["operation"] not in ops:
                    problems.append(f"{s['id']} {e['key']}: after-operation {af['operation']} does not exist")
                else:
                    print(f"       then  {af['operation']} {ops[af['operation']][0]} {ops[af['operation']][1]}")
            refs[e["key"]] = "dry"
            counts[e["kind"]] += 1
            continue
        found = None
        f = e.get("find")
        if f:
            fm, fp = ops[f["operation"]]
            st, resp = T.call(base, fm, T.fill_path(fp, f.get("pathParams"), refs), header, query=f.get("query"))
            rows = resp.get("data", []) if isinstance(resp, dict) else []
            found = next((r for r in rows if isinstance(r, dict) and r.get(f.get("match", "name")) == e["body"].get(f.get("match", "name"))), None)
        if found:
            refs[e["key"]] = found.get("id")
            print(f"  kept     {e['kind']} {e['key']}")
        else:
            st, resp = T.call(base, method, path, header, body=T.resolve(e.get("body", {}), refs))
            if st >= 300:
                problems.append(f"{s['id']} {e['key']}: {method} {path} answered {st}")
                continue
            refs[e["key"]] = T.item_id(resp)
            print(f"  created  {e['kind']} {e['key']}")
            for af in e.get("after", []):
                am, ap_ = ops[af["operation"]]
                st, _ = T.call(base, am, T.fill_path(ap_, af.get("pathParams"), refs), header, body=T.resolve(af.get("body"), refs) if af.get("body") else None)
                if st >= 300:
                    problems.append(f"{s['id']} {e['key']}: after {af['operation']} answered {st}")
        counts[e["kind"]] += 1
    print("Counts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for p in problems:
        print("PROBLEM " + p, file=sys.stderr)
    print("RESULT: " + ("FAIL" if problems else "PASS"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
