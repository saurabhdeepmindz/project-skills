#!/usr/bin/env python3
"""
check_structure.py - structure checker of a Python back end (profile nextjs-fastapi). Client-agnostic.

Usage:
    python -I scripts/check_structure.py <backend folder>

In plain words: reads the folders and the imports of `apps/` and `libs/` and fails when a rule of the structure document is broken
(a library without a public door or a layer, an import that goes the wrong way, a router that touches the database, a repository
in the wrong shape, a runtime library (model, PDF, OCR, LLM client ...) imported from outside its runtime library, os.environ read outside config/ ...).
Rules are data in `structure.config.json`; the numbers B2 .. B17, G4 and G5 are those of Section 0 of the structure document
(rules/nextjs-fastapi.md). A known finding that cannot be fixed now goes in `structure-allowlist.json` with an owner and a reason;
an entry that no longer matches is reported as stale and fails the check.
Prints "Structure check: PASS" or "Structure check: FAIL" and exits 0 or 1.
"""
import ast
import fnmatch
import json
import sys
from pathlib import Path

SKIP = {"__pycache__", ".venv", "venv", "node_modules", ".pytest_cache", ".mypy_cache", ".ruff_cache", "dist", "build", "migrations"}
TEST_FILE = ("test_", "conftest")


def is_test(p: Path) -> bool:
    n = p.name
    return n.startswith(TEST_FILE) or n.endswith(("_test.py", "_fakes.py")) or "tests" in p.parts


def names(d: Path):
    try:
        return sorted(n.name for n in d.iterdir() if n.name not in SKIP)
    except OSError:
        return []


def walk(d: Path):
    for n in names(d):
        p = d / n
        if p.is_dir():
            yield from walk(p)
        else:
            yield p


def walk_dirs(d: Path):
    for n in names(d):
        p = d / n
        if p.is_dir():
            yield p
            yield from walk_dirs(p)


def imports(path: Path):
    """[(module, lineno)] of every import in a Python file (absolute names only)."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return []
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out += [(a.name, node.lineno) for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            out.append((node.module, node.lineno))
    return out


def check_structure(root: Path, config: dict, allowlist: list):
    R = root.resolve()
    rel = lambda p: p.resolve().relative_to(R).as_posix()
    found = []

    def add(rule, key, message):
        if not any(f["rule"] == rule and f["key"] == key for f in found):
            found.append({"rule": rule, "key": key, "message": message})

    layer_of = {n: i for i, names_ in enumerate(config["layers"]) for n in names_}
    libs_dir, apps_dir = R / "libs", R / "apps"
    libs = [n for n in names(libs_dir) if (libs_dir / n).is_dir()]

    # B2 / B3: every library has a public door (__init__.py) and a layer
    for lib in libs:
        if not (libs_dir / lib / "__init__.py").exists():
            add("B2", f"libs/{lib}", "the library has no __init__.py (its public door)")
        if lib not in layer_of:
            add("B3", f"libs/{lib}", "the library is not in a layer of structure.config.json (a new module gets a new library and a layer)")

    # B3 / B17 / B16 / B12 / B4 / B5: imports
    edges = {}
    # v1.5: any number of runtime libraries, each with the modules only it may import. The v1.4 keys still work.
    runtimes = list(config.get("runtimes", []))
    if "inferenceImports" in config or "inferenceLib" in config:
        runtimes.append({"lib": config.get("inferenceLib", "ml_runtime"), "imports": config.get("inferenceImports", ["onnxruntime", "cv2"])})
    owner_of_mod = {m: rt["lib"] for rt in runtimes for m in rt.get("imports", [])}
    db_mods = set(config.get("dbImports", ["sqlalchemy", "asyncpg", "psycopg", "psycopg2", "pgvector"]))
    for file in [*walk(libs_dir), *walk(apps_dir)]:
        if file.suffix != ".py":
            continue
        r = rel(file)
        parts = r.split("/")
        top, owner = parts[0], parts[1] if len(parts) > 1 else ""
        testf = is_test(file)
        for mod, _ in imports(file):
            head = mod.split(".")
            # B3: lib -> app, lib -> higher layer; B17: only the door of another library
            if head[0] == "libs" and len(head) > 1:
                to = head[1]
                if top == "libs" and to != owner:
                    if not testf:
                        edges.setdefault(owner, set()).add(to)
                        if owner in layer_of and to in layer_of and layer_of[to] > layer_of[owner]:
                            add("B3", f"{owner}>{to}", f"{owner} imports {to}, which is in a higher layer ({r})")
                if to != owner and len(head) > 2 and not testf:
                    add("B17", r, f"import {mod}: reach another library only through its door (libs.{to}), not through a file inside it")
            if head[0] == "apps" and top == "libs" and not testf:
                add("B3", r, "a library must not import an app")
            if head[0] == "apps" and top == "apps" and len(head) > 1 and head[1] != owner and not testf:
                add("B3", r, f"an app must not import another app ({head[1]}): share the code through a library")
            # B16: a runtime (model, image, PDF/OCR, LLM client ...) only inside its runtime library
            if head[0] in owner_of_mod and not testf and not (top == "libs" and owner == owner_of_mod[head[0]]):
                add("B16", r, f"{head[0]} is imported only inside libs/{owner_of_mod[head[0]]} (put a port in front of it)")
            # B5: the database tools only in repositories/<entity>/database.py, the database library, models
            if head[0] in db_mods and not testf:
                ok = (top == "libs" and (owner == config.get("databaseLib", "database") or "/models/" in "/" + r
                                         or ("/repositories/" in r and parts[-1] == "database.py")))
                if not ok:
                    add("B5", r, f"{head[0]} is used only in libs/database, in models/ and in repositories/<entity>/database.py")
            # B4: routers are thin
            if top == "apps" and "/routers/" in r and parts[-1].endswith("_router.py") and not testf:
                if ".repositories" in mod or head[0] in db_mods:
                    add("B4", r, "a router imports a repository or a database tool: call a service")
        # B12: settings from config/
        if not testf and "config" not in parts[:-1]:
            try:
                tree = ast.parse(file.read_text(encoding="utf-8"))
            except (SyntaxError, UnicodeDecodeError):
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os" and node.attr in ("environ", "getenv"):
                    add("B12", r, "read settings through config/ (typed settings), not os.environ")
                    break

    # B3: cycles between libraries
    seen = set()

    def visit(start, node, path):
        for nxt in edges.get(node, ()):
            if nxt == start:
                key = ",".join(sorted(path))
                if key not in seen:
                    seen.add(key)
                    add("B3-cycle", key, "libraries import each other: " + " > ".join([*path, start]))
            elif nxt not in path:
                visit(start, nxt, [*path, nxt])

    for lib in list(edges):
        visit(lib, lib, [lib])

    # B9: role suffix of the files in the named folders
    for file in [*walk(apps_dir), *walk(libs_dir)]:
        if file.suffix != ".py" or file.name == "__init__.py" or is_test(file):
            continue
        parts = rel(file).split("/")
        for folder, suffix in config["suffixes"].items():
            at = parts.index(folder) if folder in parts[2:-1] else -1
            if at >= 2 and not file.name.endswith(suffix):
                add("B9", rel(file), f"a file in {folder}/ must end with {suffix}")
                break

    # B15: routers grouped by module
    for app in names(apps_dir):
        rd = apps_dir / app / "routers"
        if not rd.is_dir():
            continue
        loose = [n for n in names(rd) if n.endswith("_router.py")]
        has_modules = any((rd / n).is_dir() for n in names(rd))
        if has_modules or len(loose) > 3:
            for n in loose:
                add("B15", rel(rd / n), "group the routers of an app that serves several modules in routers/<module>/")

    # B5: repository folders hold contract.py, database.py and __init__.py; no loose repository file
    for d in walk_dirs(libs_dir):
        if d.name != "repositories":
            continue
        for n in names(d):
            p = d / n
            if p.is_dir():
                miss = [f for f in ("contract.py", "database.py", "__init__.py") if not (p / f).exists()]
                if miss:
                    add("B5", rel(p), f"a repository folder holds contract.py, database.py and __init__.py (missing: {', '.join(miss)})")
            elif n.endswith(".py") and n != "__init__.py" and not is_test(p):
                add("B5", rel(p), "a repository sits in its own folder: repositories/<entity>/")

    # B8: schemas are in schemas/<area>/, not directly in schemas/
    for app in names(apps_dir):
        sd = apps_dir / app / "schemas"
        for n in names(sd):
            if n.endswith("_schema.py") and not (sd / n).is_dir():
                add("B8", rel(sd / n), "put the schema in schemas/<area>/")

    # G5: .gitkeep only in an empty folder
    for top in ("apps", "libs", "config"):
        for file in walk(R / top):
            if file.name == ".gitkeep" and any(n != ".gitkeep" for n in names(file.parent)):
                add("G5", rel(file.parent), ".gitkeep in a folder that has files: delete it")

    # G4: the ignore files cover the machine-made folders
    ignored = set()
    for ig in config.get("ignoreFiles", [".gitignore"]):
        p = R / ig
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip().lstrip("/").rstrip("/*")
                if line:
                    ignored.add(line)
    for pat in config.get("g4", []):
        covered = pat in ignored or (pat == ".env" and any(x.startswith(".env") for x in ignored)) or \
            any(fnmatch.fnmatch(pat, x) for x in ignored)
        if not covered:
            add("G4", pat, f"the ignore files do not list {pat}")

    used, violations, allowed = set(), [], []
    for v in found:
        hit = next((i for i, a in enumerate(allowlist) if a["rule"] == v["rule"] and a["key"] == v["key"]), -1)
        if hit >= 0:
            used.add(hit)
            allowed.append({**v, "owner": allowlist[hit].get("owner", ""), "reason": allowlist[hit].get("reason", "")})
        else:
            violations.append(v)
    stale = [a for i, a in enumerate(allowlist) if i not in used]
    return {"violations": violations, "allowed": allowed, "stale": stale}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    config = json.loads((root / "structure.config.json").read_text(encoding="utf-8"))
    ap = root / "structure-allowlist.json"
    allow = json.loads(ap.read_text(encoding="utf-8")) if ap.exists() else []
    res = check_structure(root, config, allow)
    for v in res["violations"]:
        print(f"  {v['rule']}  {v['key']}\n        {v['message']}", file=sys.stderr)
    for a in res["stale"]:
        print(f"  stale allow-list entry (nothing matches it any more): {a['rule']} {a['key']}", file=sys.stderr)
    print(f"Structure check: {len(res['violations'])} violation(s), {len(res['allowed'])} listed in the allow-list")
    for a in res["allowed"]:
        print(f"  listed: {a['rule']} {a['key']} ({a['owner']}: {a['reason']})")
    if res["violations"] or res["stale"]:
        print("Structure check: FAIL", file=sys.stderr)
        return 1
    print("Structure check: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
