"""
@file    reset_test_data.py
@module  create-test-data
@description Removes what seed_test_data.py built, in reverse order, using the delete operation named on each
             entity ("remove": contract ID with pathParams). Same environment guard as the seed script.
@usage   python reset_test_data.py --data datasets.json [--dry-run]
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import testdata_lib as T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    data = T.load(a.data)
    if not a.dry_run:
        T.guard(data)
    root = os.path.dirname(os.path.abspath(a.data))
    ops = T.operations(os.path.normpath(os.path.join(root, data["api"]["contract"])))
    base = os.environ.get(data["api"]["baseUrlVariable"], "")
    problems, n = [], 0
    for s, e in reversed(list(T.entities(data))):
        rm = e.get("remove")
        if not rm:
            continue
        if rm["operation"] not in ops:
            problems.append(f"{e['key']}: contract operation {rm['operation']} does not exist")
            continue
        method, path = ops[rm["operation"]]
        header = T.header_for(data, e)
        if a.dry_run:
            print(f"  {e['kind']:14} {e['key']:28} {rm['operation']} {method} {path}")
            n += 1
            continue
        f = e.get("find")
        if not f:
            problems.append(f"{e['key']}: a remove needs a find, to learn the id")
            continue
        fm, fp = ops[f["operation"]]
        st, resp = T.call(base, fm, fp, header, query=f.get("query"))
        rows = resp.get("data", []) if isinstance(resp, dict) else []
        hit = next((r for r in rows if isinstance(r, dict) and r.get(f.get("match", "name")) == e["body"].get(f.get("match", "name"))), None)
        if hit:
            st, _ = T.call(base, method, path.replace("{" + rm.get("idParam", "id") + "}", str(hit["id"])), header)
            if st >= 300:
                problems.append(f"{e['key']}: {method} answered {st}")
            else:
                n += 1
                print(f"  removed  {e['kind']} {e['key']}")
    print(f"Removed or planned: {n}")
    for p in problems:
        print("PROBLEM " + p, file=sys.stderr)
    print("RESULT: " + ("FAIL" if problems else "PASS"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
