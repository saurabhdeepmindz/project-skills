#!/usr/bin/env python3
"""diff_contract.py - list breaking and non-breaking changes between two versions of an OpenAPI contract.

Usage:
    python -I diff_contract.py old.json new.json [--allow-breaking]

Breaking (see the rules paper):
  - an operation, path or method removed (an operation whose new x-status is removed counts as removed)
  - a parameter removed, or added as required, or an optional one made required
  - a request field removed, added as required, made required, or its type changed
  - a response status code removed
  - a response field removed or its type changed
  - an enum value removed from a request field
Not breaking: an operation added, an optional parameter or request field added, a response field added.
Exit code 1 when a breaking change exists (unless --allow-breaking). Prints RESULT: PASS or RESULT: FAIL.
Client-agnostic: no project names inside.
"""
import argparse
import json
import sys
from pathlib import Path

METHODS = ["get", "put", "post", "delete", "options", "head", "patch", "trace"]


def deref(doc, node):
    seen = 0
    while isinstance(node, dict) and "$ref" in node and seen < 20:
        cur = doc
        for part in node["$ref"].lstrip("#/").split("/"):
            cur = cur.get(part.replace("~1", "/").replace("~0", "~"), {}) if isinstance(cur, dict) else {}
        node, seen = cur, seen + 1
    return node


def flat(doc, schema, prefix="", seen=None, depth=0):
    """Map of field path -> (type, required, enum) for an object schema."""
    out = {}
    seen = seen or set()
    schema = deref(doc, schema)
    if not isinstance(schema, dict) or depth > 8:
        return out
    for key in ("allOf",):
        for sub in schema.get(key, []):
            out.update(flat(doc, sub, prefix, seen, depth + 1))
    if schema.get("type") == "array" and "items" in schema:
        out.update(flat(doc, schema["items"], prefix + "[]", seen, depth + 1))
    req = set(schema.get("required", []))
    for name, sub in (schema.get("properties") or {}).items():
        full = f"{prefix}.{name}" if prefix else name
        sd = deref(doc, sub)
        typ = sd.get("type") if isinstance(sd, dict) else None
        out[full] = (typ, name in req, tuple(sorted(map(str, sd.get("enum", [])))) if isinstance(sd, dict) else ())
        if isinstance(sd, dict) and (sd.get("properties") or sd.get("type") == "array" or sd.get("allOf")):
            out.update(flat(doc, sd, full, seen, depth + 1))
    return out


def body_schema(doc, content):
    c = deref(doc, content) or {}
    for mt in ("application/json",) + tuple((c.get("content") or {}).keys()):
        s = ((c.get("content") or {}).get(mt) or {}).get("schema")
        if s:
            return s
    return {}


def params(doc, op, item):
    out = {}
    for p in (item.get("parameters", []) or []) + (op.get("parameters", []) or []):
        p = deref(doc, p)
        if isinstance(p, dict) and "name" in p:
            out[(p["name"], p.get("in"))] = bool(p.get("required"))
    return out


def operations(doc):
    out = {}
    for path, item in (doc.get("paths") or {}).items():
        for m in METHODS:
            if m in (item or {}):
                out[(m, path)] = (item[m], item)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--allow-breaking", action="store_true")
    a = ap.parse_args()
    old = json.loads(Path(a.old).read_text(encoding="utf-8"))
    new = json.loads(Path(a.new).read_text(encoding="utf-8"))
    brk, ok = [], []
    o, n = operations(old), operations(new)
    for k in sorted(o):
        where = f"{k[0].upper()} {k[1]}"
        if k not in n or n[k][0].get("x-status") == "removed":
            brk.append(f"operation removed: {where}")
            continue
        (oop, oit), (nop, nit) = o[k], n[k]
        op_, np_ = params(old, oop, oit), params(new, nop, nit)
        for p in op_:
            if p not in np_:
                brk.append(f"{where}: parameter removed: {p[0]} ({p[1]})")
            elif np_[p] and not op_[p]:
                brk.append(f"{where}: parameter now required: {p[0]} ({p[1]})")
        for p in np_:
            if p not in op_:
                (brk if np_[p] else ok).append(f"{where}: parameter added{' as required' if np_[p] else ''}: {p[0]} ({p[1]})")
        orq = flat(old, body_schema(old, oop.get("requestBody", {})))
        nrq = flat(new, body_schema(new, nop.get("requestBody", {})))
        for f, (t, r, e) in orq.items():
            if f not in nrq:
                brk.append(f"{where}: request field removed: {f}")
            else:
                nt, nr, ne = nrq[f]
                if nt != t:
                    brk.append(f"{where}: request field type changed: {f} {t} -> {nt}")
                if nr and not r:
                    brk.append(f"{where}: request field now required: {f}")
                if set(e) - set(ne):
                    brk.append(f"{where}: request enum value removed: {f}")
        for f, (t, r, e) in nrq.items():
            if f not in orq:
                (brk if r else ok).append(f"{where}: request field added{' as required' if r else ''}: {f}")
        for code in oop.get("responses", {}):
            if code not in nop.get("responses", {}):
                brk.append(f"{where}: response {code} removed")
                continue
            ofl = flat(old, body_schema(old, oop["responses"][code]))
            nfl = flat(new, body_schema(new, nop["responses"][code]))
            for f, (t, r, e) in ofl.items():
                if f not in nfl:
                    brk.append(f"{where}: response {code} field removed: {f}")
                elif nfl[f][0] != t:
                    brk.append(f"{where}: response {code} field type changed: {f} {t} -> {nfl[f][0]}")
            for f in nfl:
                if f not in ofl:
                    ok.append(f"{where}: response {code} field added: {f}")
    for k in sorted(set(n) - set(o)):
        ok.append(f"operation added: {k[0].upper()} {k[1]}")

    for m in brk:
        print("BREAKING  ", m)
    for m in ok:
        print("compatible", m)
    print(f"Breaking: {len(brk)}; compatible: {len(ok)}")
    bad = bool(brk) and not a.allow_breaking
    print("RESULT:", "FAIL" if bad else "PASS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
