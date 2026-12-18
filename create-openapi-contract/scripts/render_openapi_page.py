#!/usr/bin/env python3
"""render_openapi_page.py - write one offline Swagger page for one or more OpenAPI files.

Usage:
    python -I render_openapi_page.py --folder docs/openapi --files platform-api.v1.json [more.json] --title "<product> API"
        [--note "Generated from the contract file. Production servers do not serve this page."] [--brand "#00646B"]

Writes <folder>/index.html (the files are embedded; a left menu switches between them when there are several) and copies the
Swagger scripts from assets/swagger-ui/ into <folder>/vendor/ (Apache-2.0, unchanged; LICENSE and NOTICE come along).
The page loads nothing from outside and sends nothing out. A {blue} marker in a description is shown as a bold [S]. Internal files must not be listed in --files.
Client-agnostic: no project names inside.
"""
import argparse
import html
import json
import shutil
import sys
from pathlib import Path

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="vendor/swagger-ui.css">
<style>
body{{margin:0;font-family:system-ui,sans-serif}}
#wrap{{display:flex;min-height:100vh}}
#menu{{width:240px;flex:none;background:{brand};color:#fff;padding:16px;position:sticky;top:0;align-self:flex-start;height:100vh;box-sizing:border-box}}
#menu h1{{font-size:16px;margin:0 0 12px}}
#menu button{{display:block;width:100%;text-align:left;margin:4px 0;padding:8px;border:0;border-radius:4px;background:rgba(255,255,255,.15);color:#fff;cursor:pointer}}
#menu button[aria-current="true"]{{background:rgba(255,255,255,.35)}}
#menu p{{font-size:12px;opacity:.85}}
#ui{{flex:1;min-width:0}}
@media (max-width:700px){{#wrap{{display:block}} #menu{{width:auto;height:auto;position:static}}}}
</style></head><body>
<div id="wrap"><nav id="menu"><h1>{title}</h1>{buttons}<p>{note}</p></nav><main id="ui"></main></div>
{data}
<script src="vendor/swagger-ui-bundle.js"></script>
<script>
var specs = {{}};
document.querySelectorAll('script[type="application/json"]').forEach(function (s) {{ specs[s.id.replace('spec-', '')] = JSON.parse(s.textContent); }});
function show(name) {{
  document.querySelectorAll('#menu button').forEach(function (b) {{ b.setAttribute('aria-current', String(b.dataset.api === name)); }});
  SwaggerUIBundle({{ spec: specs[name], dom_id: '#ui', deepLinking: false, supportedSubmitMethods: [] }});
}}
document.querySelectorAll('#menu button').forEach(function (b) {{ b.addEventListener('click', function () {{ show(b.dataset.api); }}); }});
show('{first}');
</script></body></html>
"""


def plain_blue(node):
    """The contract marks a suggestion as {blue}...{/blue}; the page shows it as a bold [S] (Suggested - to confirm)."""
    if isinstance(node, dict):
        return {k: plain_blue(v) for k, v in node.items()}
    if isinstance(node, list):
        return [plain_blue(v) for v in node]
    if isinstance(node, str):
        return node.replace("{blue}", "**[S]** ").replace("{/blue}", "")
    return node


def inline(spec):
    """JSON that cannot close its own script tag."""
    return json.dumps(plain_blue(spec)).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", required=True)
    ap.add_argument("--files", nargs="+", required=True)
    ap.add_argument("--title", default="API documentation")
    ap.add_argument("--note", default="Generated from the contract file. Production servers do not serve this page.")
    ap.add_argument("--brand", default="#0b2545")
    a = ap.parse_args()
    folder = Path(a.folder)
    assets = Path(__file__).resolve().parent.parent / "assets" / "swagger-ui"
    if not (assets / "swagger-ui-bundle.js").exists():
        print("ERROR: assets/swagger-ui is missing", file=sys.stderr)
        sys.exit(2)
    vendor = folder / "vendor"
    vendor.mkdir(parents=True, exist_ok=True)
    for f in assets.iterdir():
        shutil.copy2(f, vendor / f.name)
    buttons, data, first = [], [], None
    for name in a.files:
        spec = json.loads((folder / name).read_text(encoding="utf-8"))
        key = Path(name).stem.replace(".", "-")
        first = first or key
        label = html.escape(spec.get("info", {}).get("title", key))
        if len(a.files) > 1:
            buttons.append(f'<button type="button" data-api="{key}">{label}</button>')
        data.append(f'<script type="application/json" id="spec-{key}">{inline(spec)}</script>')
    page = PAGE.format(title=html.escape(a.title), brand=a.brand, buttons="".join(buttons), note=html.escape(a.note),
                       data="\n".join(data), first=first)
    (folder / "index.html").write_text(page, encoding="utf-8")
    print("WROTE", (folder / "index.html").as_posix(), f"({len(a.files)} file(s)); vendor copied")


if __name__ == "__main__":
    main()
