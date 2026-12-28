"""merge_contracts.py - join several OpenAPI files (one per base path) into one file for tools that read a single contract.

    python merge_contracts.py <out.json> <a.json> <b.json> ...

Used by the test-data seed script (create-test-data) which reads one contract. Paths are prefixed with each file's first
`servers[].url` path so the merged paths are the real URLs; the operation IDs (x-contract-id or operationId) are unchanged;
shared components are merged, and a clash with different content stops the run.
"""
import json, sys
from urllib.parse import urlparse

out, files = sys.argv[1], sys.argv[2:]
m = {"openapi": "3.0.3", "info": {"title": "Merged contract", "version": "merged"}, "paths": {}, "components": {}}
for f in files:
    d = json.load(open(f, encoding="utf-8"))
    base = urlparse((d.get("servers") or [{"url": ""}])[0]["url"]).path.rstrip("/")
    for p, item in d.get("paths", {}).items():
        key = p if p.startswith(base + "/") or (item.get("x-absolute") is True) else base + p
        if key in m["paths"]:
            sys.exit(f"path clash: {key}")
        m["paths"][key] = item
    for kind, items in d.get("components", {}).items():
        tgt = m["components"].setdefault(kind, {})
        for k, v in items.items():
            if k in tgt and tgt[k] != v:
                sys.exit(f"component clash: {kind}/{k}")
            tgt[k] = v
json.dump(m, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"merged {len(files)} files, {len(m['paths'])} paths -> {out}")
