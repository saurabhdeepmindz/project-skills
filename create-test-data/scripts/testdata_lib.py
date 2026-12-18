"""
@file    testdata_lib.py
@module  create-test-data
@description Shared code of seed_test_data.py and reset_test_data.py: reads datasets.json and the project's
             OpenAPI contract, refuses to run outside the allowed environments, finds each entity's operation
             by its contract ID (x-contract-id), and calls the API with the standard library only.
"""
import json, os, sys, urllib.request, urllib.error
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def guard(data):
    g = data["environmentGuard"]
    env = os.environ.get(g["variable"], "")
    if env not in g["allowed"]:
        sys.exit(f"RESULT: FAIL (refused: {g['variable']} is '{env}'; allowed: {', '.join(g['allowed'])})")
    return env


def operations(contract_path):
    """contract ID -> (method, path)"""
    spec = load(contract_path)
    ops = {}
    for p, item in spec["paths"].items():
        for m, op in item.items():
            if isinstance(op, dict) and "x-contract-id" in op:
                ops[op["x-contract-id"]] = (m.upper(), p)
    return ops


def entities(data):
    """Entities in run order: datasets.json 'runOrder' (a list of set ids) first, then the others in file order."""
    order = data.get("runOrder", [])
    sets = sorted(data["sets"], key=lambda s: order.index(s["id"]) if s["id"] in order else len(order))
    for s in sets:
        for e in s.get("entities", []):
            yield s, e


def header_for(data, entity):
    """Token header; an entity can name its own token variable with 'as' (for example a tenant administrator)."""
    api = data["api"]
    var = entity.get("as") or api.get("tokenVariable", "TEST_ADMIN_TOKEN")
    return {api.get("tokenHeader", "Authorization"): api.get("tokenPrefix", "Bearer ") + os.environ.get(var, "")}


def resolve(value, refs):
    """'ref:name' -> the id created for that name earlier in the run"""
    if isinstance(value, str) and value.startswith("ref:"):
        name = value[4:]
        if name not in refs:
            raise KeyError(f"reference {name} is not built yet; put it earlier in the list")
        return refs[name]
    if isinstance(value, dict):
        return {k: resolve(v, refs) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, refs) for v in value]
    return value


def fill_path(path, params, refs):
    for k, v in (params or {}).items():
        path = path.replace("{" + k + "}", str(resolve(v, refs)))
    return path


def call(base, method, path, token_header, body=None, query=None):
    url = base.rstrip("/") + path
    if query:
        url += "?" + "&".join(f"{k}={v}" for k, v in query.items())
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode("utf-8"))
    req.add_header("Content-Type", "application/json")
    for k, v in token_header.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8")
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, {"raw": raw[:200]}


def item_id(response):
    data = response.get("data", response) if isinstance(response, dict) else {}
    if isinstance(data, list):
        return data
    return data.get("id") if isinstance(data, dict) else None
