#!/usr/bin/env python3
"""init_startstop.py - set up StartStopScripts/ and site-manifest.json in a project from the skill's templates.

Usage:
  python -I init_startstop.py --project <root> --name <vercel project> --scope <vercel team scope> --site-dir <site folder, e.g. SOW-HTML>
                              --label "<site label>" [--folder StartStopScript] [--provider "Deepmindz presales"] [--delivery-dir Delivery] [--skills-dir <skills folder>] [--force]

Copies templates/StartStopScripts (start, pause, menu, README, build/rebuild_site.py and build/publish_sections.py, paused page) with the placeholders filled,
keeps CRLF line endings in the .bat files, writes site-menu.json (the left menu of the landing page, from templates/site-menu.default.json) and copies references/site-manifest.default.json to <root>/site-manifest.json when that
file is missing (edit the product name, client, output folder and the HLD link there). Never overwrites without --force.
The Vercel token is read at run time from .env; nothing secret is written here.
"""
import argparse, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)

def main():
    ap = argparse.ArgumentParser()
    for k in ("project", "name", "scope", "site-dir", "label"): ap.add_argument("--" + k, required=True)
    ap.add_argument("--delivery-dir", default="Delivery"); ap.add_argument("--folder", default="StartStopScript"); ap.add_argument("--provider", default="the solution provider"); ap.add_argument("--skills-dir", default=os.path.dirname(SKILL).replace("\\", "/"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    rep = {"{{PROJECT_NAME}}": a.name, "{{VERCEL_SCOPE}}": a.scope, "{{SITE_DIR}}": a.site_dir, "{{SITE_LABEL}}": a.label,
           "{{DELIVERY_DIR}}": a.delivery_dir, "{{PROVIDER}}": a.provider, "{{SKILLS_DIR}}": a.skills_dir}
    src = os.path.join(SKILL, "templates", "StartStopScripts"); dst = os.path.join(a.project, a.folder)
    for r, _, fs in os.walk(src):
        for f in fs:
            s = os.path.join(r, f); d = os.path.join(dst, os.path.relpath(s, src)); os.makedirs(os.path.dirname(d), exist_ok=True)
            if os.path.exists(d) and not a.force: print("kept", d); continue
            t = open(s, encoding="utf8", newline="").read().replace("\r\n", "\n")
            for k, v in rep.items(): t = t.replace(k, v)
            t = t.replace("StartStopScripts", a.folder)
            if f.endswith(".bat"): t = t.replace("\n", "\r\n")
            open(d, "w", encoding="utf8", newline="").write(t); print("wrote", d)
    os.makedirs(os.path.join(dst, "logs"), exist_ok=True)
    # the site folder itself: password gate, vercel.json, ignore files, landing page (never overwritten without --force)
    sd = os.path.join(a.project, a.site_dir); os.makedirs(sd, exist_ok=True)
    ssrc = os.path.join(SKILL, "templates", "site")
    for f in os.listdir(ssrc):
        d = os.path.join(sd, f)
        if os.path.exists(d) and not a.force: print("kept", d); continue
        t = open(os.path.join(ssrc, f), encoding="utf8").read()
        for k, v in rep.items(): t = t.replace(k, v)
        open(d, "w", encoding="utf8", newline="\n").write(t); print("wrote", d)
    menu = os.path.join(a.project, "site-menu.json")  # the left menu of the landing page and what each item shows (v1.4)
    if not os.path.exists(menu) or a.force:
        shutil.copy(os.path.join(SKILL, "templates", "site-menu.default.json"), menu); print("wrote", menu)
    man = os.path.join(a.project, "site-manifest.json")
    if not os.path.exists(man) or a.force:
        t = open(os.path.join(SKILL, "references", "site-manifest.default.json"), encoding="utf8").read()
        t = t.replace("<site folder>/Delivery", f"{a.site_dir}/{a.delivery_dir}").replace("<site folder>", a.site_dir)
        open(man, "w", encoding="utf8").write(t); print("wrote", man)
    print("Next: edit site-menu.json (title, subtitle, footer; ask the owner about every item marked internal) and site-manifest.json (names, HLD link), put VERCEL_TOKEN in .env, set SITE_PASSWORD in the Vercel project, run <folder>\\start-vercel.bat rebuild")

if __name__ == "__main__":
    main()
