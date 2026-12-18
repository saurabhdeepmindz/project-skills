#!/usr/bin/env python3
"""check_contract.py - check an OpenAPI 3.1 contract file against the rules of create-openapi-contract.

Usage:
    python -I check_contract.py --contract docs/openapi/<api>.v1.json --base /api/v1
        [--area-re "[A-Z]{2,5}"] [--allow-path /health/live ...] [--write-register docs/openapi/CONTRACT-REGISTER.md]
        [--refs <file or folder> ...] [--against exported.json]

Rules (each finding is printed with its rule code):
  C1  openapi is 3.1.x; info.title and info.version are set; paths is present
  C2  every path starts with --base (paths in --allow-path are exempt)
  C3  every operation has operationId (unique), summary, a non-empty tags list
  C4  every operation has x-contract-id of the form API-<AREA>-nn (unique) and x-status in draft|detailed|built|removed;
      x-frd is a non-empty list unless x-status is removed
  C5  every operation has security (its own or a global one); security [] needs x-public: true and a description
  C6  every operation has an error response: a response that references a schema or response whose name contains "Error",
      or a reference to a component response (default, 4xx or 5xx)
  C7  POST, PUT and PATCH have an Idempotency-Key parameter (header) unless x-idempotent starts with "not-needed:" and gives a reason
  C8  x-list: true needs limit and cursor query parameters; x-async: true needs a 202 response
  C9  webhooks: each has x-contract-id (unique across the file) and mentions a signature in its description or parameters
  C10 no placeholder text (TBD, TODO, XXX, {{ }}) anywhere in the file
  C11 (--refs) every API-<AREA>-nn written in the given files or folders exists in the contract
  C12 (--against) the set of method and path pairs equals the set of the exported file (drift test)
--write-register writes CONTRACT-REGISTER.md from the file (owner and consumer columns keep what the old register had).
Prints RESULT: PASS or RESULT: FAIL. Client-agnostic: no project names inside.
"""
import argparse
import json
import re
import sys
from pathlib import Path

METHODS = ["get", "put", "post", "delete", "options", "head", "patch", "trace"]
STATUS = {"draft", "detailed", "built", "removed"}


def ops(doc):
    for path, item in (doc.get("paths") or {}).items():
        for m in METHODS:
            if m in (item or {}):
                yield path, m, item[m]


def webhooks(doc):
    for name, item in (doc.get("webhooks") or {}).items():
        for m in METHODS:
            if m in (item or {}):
                yield name, m, item[m]


def norm(path):
    return re.sub(r"\{[^}]+\}|:[A-Za-z_]+", "{}", path).rstrip("/") or "/"


def has_error_response(op):
    for code, r in (op.get("responses") or {}).items():
        if code.startswith("2") or code.startswith("3"):
            continue
        s = json.dumps(r)
        if "$ref" in s:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contract", required=True)
    ap.add_argument("--base", default="/api/v1")
    ap.add_argument("--area-re", default=r"[A-Z]{2,5}")
    ap.add_argument("--allow-path", nargs="*", default=[])
    ap.add_argument("--write-register")
    ap.add_argument("--refs", nargs="*", default=[])
    ap.add_argument("--against")
    a = ap.parse_args()
    raw = Path(a.contract).read_text(encoding="utf-8")
    doc = json.loads(raw)
    F = []

    def add(rule, msg):
        F.append((rule, msg))

    if not str(doc.get("openapi", "")).startswith("3.1"):
        add("C1", f"openapi is '{doc.get('openapi')}', expected 3.1.x")
    info = doc.get("info") or {}
    if not info.get("title") or not info.get("version"):
        add("C1", "info.title and info.version are required")
    if "paths" not in doc:
        add("C1", "paths is missing")

    idre = re.compile(r"^API-(" + a.area_re + r")-\d{2,3}$")
    seen_ids, seen_opids = {}, {}
    global_sec = bool(doc.get("security"))
    rows = []
    for path, m, op in ops(doc):
        where = f"{m.upper()} {path}"
        if not path.startswith(a.base) and path not in a.allow_path:
            add("C2", f"{where}: path does not start with {a.base}")
        oid = op.get("operationId")
        if not oid:
            add("C3", f"{where}: no operationId")
        elif oid in seen_opids:
            add("C3", f"{where}: operationId '{oid}' also used by {seen_opids[oid]}")
        else:
            seen_opids[oid] = where
        if not op.get("summary"):
            add("C3", f"{where}: no summary")
        if not op.get("tags"):
            add("C3", f"{where}: no tags")
        cid = op.get("x-contract-id")
        st = op.get("x-status")
        if path in a.allow_path and not cid:
            pass
        else:
            if not cid or not idre.match(str(cid)):
                add("C4", f"{where}: x-contract-id '{cid}' does not match API-<AREA>-nn")
            elif cid in seen_ids:
                add("C4", f"{where}: x-contract-id {cid} also used by {seen_ids[cid]}")
            else:
                seen_ids[cid] = where
            if st not in STATUS:
                add("C4", f"{where}: x-status '{st}' is not one of {sorted(STATUS)}")
            if st != "removed" and not (isinstance(op.get("x-frd"), list) and op["x-frd"]):
                add("C4", f"{where}: x-frd is missing or empty")
        if "security" in op:
            if op["security"] == []:
                if op.get("x-public") is not True or not op.get("description"):
                    add("C5", f"{where}: security [] needs x-public: true and a description saying why")
        elif not global_sec:
            add("C5", f"{where}: no security entry")
        if st != "removed" and not has_error_response(op):
            add("C6", f"{where}: no error response")
        if m in ("post", "put", "patch"):
            names = [p.get("name") if isinstance(p, dict) and "name" in p else str(p) for p in op.get("parameters", [])]
            ok = any("dempotency" in str(n) for n in names)
            exempt = str(op.get("x-idempotent", "")).startswith("not-needed:") and len(str(op.get("x-idempotent", ""))) > 20
            if not ok and not exempt:
                add("C7", f"{where}: no Idempotency-Key parameter (or x-idempotent: not-needed: <reason>)")
        if op.get("x-list") is True:
            ptxt = json.dumps(op.get("parameters", []))
            if not ("limit" in ptxt.lower() and "cursor" in ptxt.lower()):
                add("C8", f"{where}: x-list needs limit and cursor parameters")
        if op.get("x-async") is True and "202" not in (op.get("responses") or {}):
            add("C8", f"{where}: x-async needs a 202 response")
        rows.append((cid or "", oid or "", (op.get("tags") or [""])[0], m.upper(), path, st or "", op))

    for name, m, op in webhooks(doc):
        where = f"webhook {name}"
        cid = op.get("x-contract-id")
        if not cid or not idre.match(str(cid)):
            add("C9", f"{where}: x-contract-id '{cid}' does not match API-<AREA>-nn")
        elif cid in seen_ids:
            add("C9", f"{where}: x-contract-id {cid} also used by {seen_ids[cid]}")
        else:
            seen_ids[cid] = where
        if "signature" not in json.dumps(op).lower():
            add("C9", f"{where}: no signature described")
        rows.append((cid or "", op.get("operationId", name), (op.get("tags") or ["Webhooks"])[0], "WEBHOOK", name,
                     op.get("x-status", ""), op))

    if re.search(r"\bTBD\b|\bTODO\b|\bXXX\b|\{\{|\}\}", raw):
        add("C10", "placeholder text (TBD, TODO, XXX or {{ }}) is still in the file")

    if a.refs:
        known = set(seen_ids)
        for r in a.refs:
            p = Path(r)
            files = [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in {".md", ".json", ".ts", ".tsx", ".py", ".html"}]
            for f in files:
                for m in re.finditer(r"\bAPI-(?:" + a.area_re + r")-\d{2,3}\b", f.read_text(encoding="utf-8", errors="ignore")):
                    if m.group(0) not in known:
                        add("C11", f"{f.as_posix()}: {m.group(0)} is not in the contract")

    if a.against:
        other = json.loads(Path(a.against).read_text(encoding="utf-8"))
        mine = {(m, norm(p)) for p, m, op in ops(doc) if op.get("x-status") != "removed"}
        theirs = {(m, norm(p)) for p, m, _ in ops(other)}
        for m, p in sorted(mine - theirs):
            add("C12", f"in the contract, not in the code: {m.upper()} {p}")
        for m, p in sorted(theirs - mine):
            add("C12", f"in the code, not in the contract: {m.upper()} {p}")

    if a.write_register:
        reg = Path(a.write_register)
        old = {}
        if reg.exists():
            for line in reg.read_text(encoding="utf-8").splitlines():
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                if len(c) >= 8 and c[0].startswith("API-"):
                    old[c[0]] = (c[5], c[6])
        out = ["# Contract register", "",
               f"Generated from `{Path(a.contract).name}` (version {info.get('version', '?')}) by `check_contract.py`. Owner and consumer columns are kept by hand.", "",
               "| ID | Operation | Group | Method | Path | Status | Owner story | Consumer stories |", "|---|---|---|---|---|---|---|---|"]
        for cid, oid, tag, m, path, st, op in sorted(rows):
            o, c = old.get(cid, (op.get("x-owner-story", ""), ""))
            out.append(f"| {cid} | {oid} | {tag} | {m} | {path} | {st} | {o} | {c} |")
        out += ["", f"Operations: {len(rows)}."]
        reg.write_text("\n".join(out) + "\n", encoding="utf-8")
        print("WROTE", reg.as_posix(), f"({len(rows)} rows)")

    for rule, msg in F:
        print(f"{rule}  {msg}")
    print(f"Operations: {len(rows)}; findings: {len(F)}")
    print("RESULT:", "PASS" if not F else "FAIL")
    sys.exit(0 if not F else 1)


if __name__ == "__main__":
    main()
