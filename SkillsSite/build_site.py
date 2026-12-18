"""
Builds the skills site: one HTML page per skill (from its SKILL.md and the supporting documents) and a landing
page with a left menu that shows the chosen skill on the right.

Run:  python SkillsSite/build_site.py        (deploy.bat runs it first)

Rules
- LATEST ONLY: folders named archive / archive-* are skipped; of FRD-Template only the newest frd-from-transcript-vN is
  used; of the versioned reference documents (NAME-v0.4.md) only the highest version of each is used.
- Never copied: .env files, keys, scripts, samples, templates, zip files. Only Markdown is turned into pages.
- Safety stop: if a source file holds something that looks like a key, nothing is published.
Edit the skills in the repository, never the generated folder SkillsSite/skills/.
"""
import html
import json
import os
import re
import shutil
import sys

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "skills")
SECRET = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-[A-Za-z0-9]{32,}|AKIA[0-9A-Z]{16}|vcp_[A-Za-z0-9]{20,}")
SKIP_DIRS = {"archive", "samples", "examples", "templates", "scripts", "kit", "assets", "node_modules", "registry",
             "__pycache__", "default-system-guide", "_bak_v23", "vendor"}
SUPPORT_DIRS = {"references", "reference", "rules", "profiles"}
SUPPORT_FILES = ["README.md", "CHANGELOG.md", "examples.md"]

GROUPS = [
    ("Orchestration and project setup", ["create-pipeline", "master-skill-execution", "setup-project-docs", "create-project-wiring", "create-project-structure", "prompt-architect"]),
    ("Requirements and design", ["frd-from-transcript-v2", "estimation", "create-hld", "create-system-design", "screen-mockups", "create-high-fidelity-mockups", "check-hf-fidelity", "create-openapi-contract", "create-secure-coding-baseline", "create-coding-standard"]),
    ("Planning and breakdown", ["create-epics", "create-user-stories", "create-epic-lld", "create-subtasks", "plan-module-completion", "check-workflow-coverage", "maintain-rtm", "maintain-decision-register", "manage-change-requests"]),
    ("Build", ["prd-from-lld", "dev-from-lld", "create-ci-cd", "create-test-data"]),
    ("Testing and quality", ["create-test-cases-core", "create-test-cases-functional", "create-test-cases-workflow", "create-test-cases-security", "create-test-cases-owasp-web", "create-test-cases-performance", "run-tests", "merge-accepted-fixes", "analyse-defect-trends"]),
    ("Reporting and publishing", ["publish-releases-site", "create-status-report", "maintain-master-index", "create-runbook", "create-sdk"]),
]

CSS = """*{box-sizing:border-box}body{font:15px/1.6 system-ui,Segoe UI,Arial,sans-serif;color:#1b2a2f;background:#fff;margin:0}
main{max-width:980px;margin:0 auto;padding:28px 28px 64px}
h1{font-size:26px;color:#00646b;border-bottom:3px solid #00646b;padding-bottom:8px;margin-top:0}h2{font-size:20px;margin-top:32px;color:#00646b}h3{color:#1b4f55}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:14px;display:block;overflow:auto}th,td{border:1px solid #cfd8dc;padding:6px 10px;text-align:left;vertical-align:top}
th{background:#e6f1f2}code{background:#eef2f3;padding:1px 4px;border-radius:3px;font-size:13px}pre{background:#eef2f3;padding:12px;overflow:auto;border-radius:6px}pre code{background:none;padding:0}
li{margin:3px 0}a{color:#00646b}blockquote{border-left:4px solid #22b7bf;margin:12px 0;padding:2px 14px;background:#f1f9fa}
.meta{background:#f1f9fa;border:1px solid #cfe6e8;border-radius:8px;padding:12px 16px;margin:0 0 20px}.meta b{color:#00646b}
.tag{display:inline-block;background:#00646b;color:#fff;border-radius:10px;padding:1px 10px;font-size:12px;margin-right:6px}.tag.ph{background:#b26a00}
.sup{margin:0 0 22px}.sup a{display:inline-block;margin:2px 10px 2px 0}"""


def check_secret(path, text):
    if SECRET.search(text):
        sys.exit(f"STOP: {path} looks like it holds a key. Nothing was published.")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def front_matter(text):
    m = re.match(r"---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    fm = {}
    key = None
    for line in m.group(1).splitlines():
        k = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if k:
            key = k.group(1)
            fm[key] = k.group(2).strip().strip(">|").strip()
        elif key and line.strip():
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm, text[m.end():]


def md_to_html(text, rewrite_map=None):
    def fix(m):
        target = m.group(1)
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            return m.group(0)
        return "](" + target[:-3] + ".html" + (m.group(2) or "") + ")"
    text = re.sub(r"\]\(([^)#\s]+\.md)(#[^)]*)?\)", lambda m: fix(m), text)
    return markdown.markdown(text, extensions=["tables", "sane_lists", "fenced_code", "toc"])


def page(title, body, head_extra=""):
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex,nofollow"><title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>{head_extra}{body}</main></body></html>\n')


def version_of(desc, folder):
    m = re.search(r"[Vv]ersion\s+v?(\d+(?:\.\d+)+)", desc) or re.search(r"\bv(\d+(?:\.\d+)+)\b", desc)
    if m:
        return m.group(1)
    v = re.search(r"-v(\d+(?:\.\d+)*)$", folder)
    return v.group(1) if v else ""


def latest_frd_folder():
    base = os.path.join(REPO, "FRD-Template")
    cands = [d for d in os.listdir(base) if os.path.isfile(os.path.join(base, d, "SKILL.md"))]
    def key(d):
        m = re.search(r"v(\d+)$", d)
        return int(m.group(1)) if m else 1
    return os.path.join(base, max(cands, key=key))


def skill_sources():
    out = {}
    for d in sorted(os.listdir(REPO)):
        p = os.path.join(REPO, d)
        if not os.path.isdir(p) or d.startswith((".", "_")) or d in ("SkillsSite", "reference", "FRD-Template"):
            continue
        if os.path.isfile(os.path.join(p, "SKILL.md")):
            out[d] = p
    frd = latest_frd_folder()
    out[os.path.basename(frd)] = frd
    return out


def support_docs(folder):
    docs = []
    for n in SUPPORT_FILES:
        if os.path.isfile(os.path.join(folder, n)):
            docs.append(n)
    for sub in sorted(os.listdir(folder)):
        full = os.path.join(folder, sub)
        if sub in SUPPORT_DIRS and os.path.isdir(full):
            for d, dirs, names in os.walk(full):
                dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.lower().startswith("archive"))
                for n in sorted(names):
                    if n.lower().endswith(".md"):
                        docs.append(os.path.relpath(os.path.join(d, n), folder).replace(os.sep, "/"))
    return docs


def title_of_md(text, fallback):
    m = re.search(r"^\s*#\s+(.+)$", text, re.M)
    return m.group(1).strip()[:120] if m else fallback


def build_skill(name, folder):
    text = read(os.path.join(folder, "SKILL.md"))
    check_secret(folder, text)
    fm, body = front_matter(text)
    desc = fm.get("description", "")
    ver = version_of(desc, name)
    cl = os.path.join(folder, "CHANGELOG.md")
    if os.path.isfile(cl):  # the newest change-log heading is the latest version
        m = re.search(r"(?m)^#+\s*\[?v?(\d+\.\d+(?:\.\d+)?)", read(cl))
        if m:
            ver = m.group(1)
    if not ver or ver.isdigit():  # try the first lines of the skill, then the change log
        for src in (body[:4000], read(os.path.join(folder, "CHANGELOG.md"))[:3000] if os.path.isfile(os.path.join(folder, "CHANGELOG.md")) else ""):
            m = re.search(r"(?i)\b(?:version\s*|v)(\d+\.\d+(?:\.\d+)?)", src) or re.search(r"(?m)^#+\s*\[?(\d+\.\d+(?:\.\d+)?)", src)
            if m:
                ver = m.group(1)
                break
    placeholder = desc.lower().startswith("placeholder")
    dst = os.path.join(OUT, name)
    os.makedirs(dst, exist_ok=True)
    docs = support_docs(folder)
    links = []
    for rel in docs:
        src = os.path.join(folder, rel)
        t = read(src)
        check_secret(src, t)
        out_rel = rel[:-3] + ".html"
        os.makedirs(os.path.dirname(os.path.join(dst, out_rel)), exist_ok=True)
        _, b = front_matter(t)
        up = "../" * rel.count("/")
        back = f'<p><a href="{up}index.html">&larr; Back to {html.escape(name)}</a></p>'
        with open(os.path.join(dst, out_rel), "w", encoding="utf-8") as f:
            f.write(page(f"{name}: {rel}", md_to_html(b), back))
        links.append((out_rel, title_of_md(b, rel)))
    tags = f'<span class="tag">{html.escape(name)}</span>' + (f'<span class="tag">v{html.escape(ver)}</span>' if ver else "") + ('<span class="tag ph">placeholder</span>' if placeholder else "")
    meta = f'<div class="meta">{tags}<p style="margin:8px 0 0"><b>Description.</b> {html.escape(desc)}</p></div>'
    if links:
        meta += '<div class="sup"><b>Supporting documents:</b> ' + " ".join(f'<a href="{h}">{html.escape(t)}</a>' for h, t in links) + "</div>"
    with open(os.path.join(dst, "index.html"), "w", encoding="utf-8") as f:
        f.write(page(name, md_to_html(body), meta))
    return {"id": name, "title": name, "version": ver, "placeholder": placeholder, "desc": desc, "href": f"skills/{name}/index.html", "docs": len(links)}


VER = re.compile(r"^(?P<fam>.+)-v(?P<v>\d+(?:\.\d+)*)\.md$")


def build_reference():
    base = os.path.join(REPO, "reference")
    best = {}
    for n in os.listdir(base):
        m = VER.match(n)
        if m and os.path.isfile(os.path.join(base, n)):
            v = tuple(int(x) for x in m.group("v").split("."))
            if m.group("fam") not in best or v > best[m.group("fam")][0]:
                best[m.group("fam")] = (v, n, m.group("v"))
    dst = os.path.join(OUT, "reference")
    os.makedirs(dst, exist_ok=True)
    items = []
    for fam in sorted(best):
        _, n, v = best[fam]
        t = read(os.path.join(base, n))
        check_secret(n, t)
        out = f"{fam}-v{v}.html"
        with open(os.path.join(dst, out), "w", encoding="utf-8") as f:
            f.write(page(n, md_to_html(t)))
        items.append((f"skills/reference/{out}", title_of_md(t, fam), v))
    return items


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    srcs = skill_sources()
    built = {n: build_skill(n, p) for n, p in srcs.items()}
    grouped = []
    used = set()
    for g, names in GROUPS:
        items = [built[n] for n in names if n in built]
        used.update(n for n in names if n in built)
        grouped.append({"group": g, "items": items})
    rest = [built[n] for n in sorted(built) if n not in used]
    if rest:
        grouped.append({"group": "Other", "items": rest})
    refs = build_reference()
    if refs:
        grouped.append({"group": "Shared reference documents (latest versions)", "items": [
            {"id": h, "title": t, "version": v, "placeholder": False, "desc": "", "href": h, "docs": 0} for h, t, v in refs]})
    with open(os.path.join(REPO, "README.md"), encoding="utf-8") as f:
        readme = f.read()
    with open(os.path.join(OUT, "overview.html"), "w", encoding="utf-8") as f:
        f.write(page("Project Skills: overview", md_to_html(readme)))
    page_html = LANDING.replace("__MENU__", json.dumps(grouped, ensure_ascii=False).replace("</", "<\\/"))
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_html)
    print(f"{len(built)} skills, {len(refs)} reference documents -> {OUT}")


LANDING = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Project Skills</title><meta name="robots" content="noindex,nofollow">
<style>
*{box-sizing:border-box}html,body{height:100%}body{margin:0;background:#F5F5F5;color:#171717;font:15px/1.5 system-ui,sans-serif;display:flex;flex-direction:column}
header{background:#00646B;color:#fff;padding:14px 24px}header h1{margin:0;font-size:21px}header div{opacity:.9;font-size:13px}.s{height:6px;background:linear-gradient(90deg,#F2B705 0 33%,#22B7BF 33% 66%,#04939A 66%)}
.layout{display:flex;flex:1;min-height:0}
nav{width:310px;flex:none;background:#fff;border-right:1px solid #D9D9D9;overflow:auto;padding-bottom:20px}
nav input{width:calc(100% - 24px);margin:12px;padding:8px 10px;border:1px solid #bbb;border-radius:6px;font:inherit}
nav .h{padding:14px 18px 4px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#555}
nav a{display:block;padding:7px 18px;color:#171717;text-decoration:none;border-left:4px solid transparent;font-size:14px}
nav a:hover{background:#eef6f6}nav a.on{background:#e3f2f3;border-left-color:#00646B;color:#00646B;font-weight:700}
nav .v{float:right;color:#777;font-size:12px}nav .ph{color:#b26a00;font-style:italic}
iframe{flex:1;border:0;background:#fff;min-width:0}
@media(max-width:760px){.layout{flex-direction:column}nav{width:auto;max-height:40vh;border-right:0;border-bottom:1px solid #D9D9D9}}
</style></head><body>
<header><h1>Project Skills</h1><div>Skills for taking a project from requirements to release. Latest versions only.</div></header><div class="s"></div>
<div class="layout"><nav id="nav" aria-label="Skills"></nav><iframe id="view" title="Skill document"></iframe></div>
<script>
var MENU=__MENU__;
var nav=document.getElementById('nav'),view=document.getElementById('view');
var q=document.createElement('input');q.type='search';q.placeholder='Filter skills';q.setAttribute('aria-label','Filter skills');nav.appendChild(q);
var links=[];
function add(href,label,ver,ph,id){var a=document.createElement('a');a.href='#'+id;a.dataset.id=id;a.dataset.href=href;a.dataset.key=(label+' '+ver).toLowerCase();
  a.appendChild(document.createTextNode(label));if(ver){var v=document.createElement('span');v.className='v';v.textContent='v'+ver;a.appendChild(v)}
  if(ph)a.className='ph';a.onclick=function(e){e.preventDefault();location.hash=id;show(id)};nav.appendChild(a);links.push(a);return a}
var ov=add('skills/overview.html','Overview','',false,'overview');
var heads=[];
MENU.forEach(function(g){var h=document.createElement('div');h.className='h';h.textContent=g.group;nav.appendChild(h);heads.push(h);h.items=[];
  g.items.forEach(function(it){var a=add(it.href,it.title,it.version,it.placeholder,it.id);h.items.push(a)})});
function show(id){var t=links.filter(function(a){return a.dataset.id===id})[0]||ov;
  links.forEach(function(a){a.classList.toggle('on',a===t)});view.src=t.dataset.href;document.title=t.textContent+' - Project Skills'}
q.oninput=function(){var s=q.value.toLowerCase();links.forEach(function(a){a.style.display=a.dataset.key.indexOf(s)>-1||a===ov&&!s?'':'none'});
  heads.forEach(function(h){h.style.display=h.items.some(function(a){return a.style.display!=='none'})?'':'none'})};
show(decodeURIComponent(location.hash.slice(1))||'overview');
window.onhashchange=function(){show(decodeURIComponent(location.hash.slice(1)))};
</script></body></html>
"""

if __name__ == "__main__":
    main()
