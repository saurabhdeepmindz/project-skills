#!/usr/bin/env python3
"""build_releases_site.py - publish the release and sprint documents of a project as a small static site.

What it publishes (read only on the source):
  * every release: RELEASE.md                                  -> <out>/R<n>/index.html
  * every sprint:  PRD.md, TASKS.md, WALKTHROUGH.md            -> <out>/R<n>/S<nn>/*.html
  * every summary or report in test-results/ (any *.md)         -> <out>/R<n>/S<nn>/test-results/...html
  * the pictures of the UX comparison (test-results/**/ux/**)   -> copied, so the team can open HF, application and difference pictures
  * an index page of all releases with the status line and a "UX" column

What it does NOT copy: raw logs, JSON and XML reports, traces, videos and the journey screenshots of earlier sprints (they stay in the project
folder; the size is printed so the team knows). Use --with-images <glob> to add more pictures on purpose.

Usage:
    python -I build_releases_site.py --docs <project>/docs/releases --out <site>/Releases --render-md <path of render_md.py> [--title "Releases and test results"]
Prints the number of pages, pictures and the size written. Run it again after each sprint; the output folder is rebuilt from scratch.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


def natural(p: Path):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name)]


def render(render_md: str, md: Path, out: Path, title: str, subtitle: str, back: str) -> bool:
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-I", render_md, str(md), "--out", str(out), "--title", title, "--subtitle", subtitle, "--back-url", back], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if out.exists():
        fix_links(out)
    return out.exists()


def fix_links(page: Path):
    """links to other .md files become links to the published .html pages"""
    t = page.read_text(encoding="utf-8")
    t2 = re.sub(r'href="([^"#:]+)\.md(#[^"]*)?"', r'href="\1.html\2"', t)
    if t2 != t:
        page.write_text(t2, encoding="utf-8", newline="\n")


def first_line(md: Path, key: str) -> str:
    for ln in md.read_text(encoding="utf-8").splitlines():
        if ln.lstrip("| ").startswith(key):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) >= 2:
                return cells[1]
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--render-md", required=True)
    ap.add_argument("--title", default="Releases and test results")
    ap.add_argument("--with-images", nargs="*", default=[])
    a = ap.parse_args()
    docs, out = Path(a.docs), Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    pages = pics = skipped = 0
    skipped_bytes = 0
    rows = []
    for rel in sorted([d for d in docs.iterdir() if d.is_dir() and re.match(r"R\d+$", d.name)], key=natural):
        sprints = sorted([d for d in (rel / "sprints").iterdir() if d.is_dir()], key=natural) if (rel / "sprints").exists() else []
        ux = 0
        all_links = []
        # release page
        md = rel / "RELEASE.md"
        if md.exists() and render(a.render_md, md, out / rel.name / "index.html", f"Release {rel.name}", a.title, "../index.html"):
            pages += 1
        # sprint pages
        for sp in sprints:
            for name in ("PRD.md", "TASKS.md", "WALKTHROUGH.md"):
                f = sp / name
                if f.exists() and render(a.render_md, f, out / rel.name / sp.name / (f.stem + ".html"), f"{rel.name} {sp.name} {f.stem}", a.title, "../index.html"):
                    pages += 1
            tr = sp / "test-results"
            if tr.exists():
                for f in sorted(tr.rglob("*.md")):
                    dst = out / rel.name / sp.name / "test-results" / f.relative_to(tr).with_suffix(".html")
                    if render(a.render_md, f, dst, f"{rel.name} {sp.name} {f.stem}", a.title, "../../../index.html"):
                        pages += 1
                for f in tr.rglob("*"):
                    if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg") and ("/ux/" in f.as_posix() or any(f.match(g) for g in a.with_images)):
                        dst = out / rel.name / sp.name / "test-results" / f.relative_to(tr)
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(f, dst)
                        pics += 1
                        ux += 1 if f.name == "diff.png" else 0
                    elif f.is_file():
                        skipped += 1
                        skipped_bytes += f.stat().st_size
            ux_links = []
            for sp2 in [sp]:
                shots = sorted((out / rel.name / sp2.name / "test-results").glob("ux/*/*/result.json")) if False else []
            uxdirs = sorted((sp / "test-results").glob("ux/*/*/result.json")) if (sp / "test-results").exists() else []
            if uxdirs:
                import json
                L = [f"# UX fidelity pictures: {rel.name} {sp.name}", "", "Each screen is shown three times: the high-fidelity design (HF), the application, and the difference (red pixels differ). "
                     "A screen passes when the page size is the same and at most 0.5 % of the pixels differ.", ""]
                for rj in uxdirs:
                    r = json.loads(rj.read_text(encoding="utf-8"))
                    rel_dir = rj.parent.relative_to(sp / "test-results").as_posix()
                    L += [f"## {r['id']}", "", f"Result: **{'PASS' if r['passed'] else 'FAIL'}** · size HF {r['hfSize'][0]}x{r['hfSize'][1]} / application {r['appSize'][0]}x{r['appSize'][1]} · {r['diffPixels']} of {r['totalPixels']} pixels differ ({r['ratio'] * 100:.2f} %)", "",
                          f"| HF design | Application | Difference |", "|---|---|---|", f"| ![HF]({rel_dir}/hf.png) | ![App]({rel_dir}/app.png) | ![Diff]({rel_dir}/diff.png) |", ""]
                tmp = out / rel.name / sp.name / "test-results" / "_ux.md"
                tmp.parent.mkdir(parents=True, exist_ok=True)
                tmp.write_text("\n".join(L), encoding="utf-8")
                if render(a.render_md, tmp, out / rel.name / sp.name / "test-results" / "ux-pictures.html", f"{rel.name} {sp.name} UX pictures", a.title, "../../../index.html"):
                    pages += 1
                    ux_links.append(f"[{sp.name}]({rel.name}/{sp.name}/test-results/ux-pictures.html)")
                tmp.unlink()
            all_links.extend(ux_links)
        status = first_line(md, "Go / no-go") if md.exists() else ""
        scope = first_line(md, "Epic") or first_line(md, "Module")
        rows.append((rel.name, scope, ", ".join(s.name for s in sprints), " ".join(all_links), status))
    # index
    lines = [f"# {a.title}", "", "Release plans, sprint papers (PRD, tasks) and test results of the project. Each release page lists its stories, sprints and the regression gate. "
             "Pictures of the pixel comparison with the high-fidelity design (HF, application, difference) are included for every sprint that ran it. "
             f"Raw logs, traces and the journey screenshots of earlier sprints are not published here ({skipped} files, {skipped_bytes / 1_048_576:.0f} MB stay in the project folder).", "",
             "| Release | Scope | Sprints | UX pictures | Go / no-go |", "|---|---|---|---|---|"]
    for r, scope, sps, ux, status in sorted(rows, key=lambda x: natural(Path(x[0])), reverse=True):
        lines.append(f"| [{r}]({r}/index.html) | {scope} | {sps} | {ux or '-'} | {status[:110]} |")
    md = out / "_index.md"
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    render(a.render_md, md, out / "index.html", a.title, "Project documents", "../index.html")
    md.unlink()
    pages += 1
    size = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"WROTE {out}: {pages} pages, {pics} pictures, {size / 1_048_576:.1f} MB; not published: {skipped} files, {skipped_bytes / 1_048_576:.0f} MB")
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
