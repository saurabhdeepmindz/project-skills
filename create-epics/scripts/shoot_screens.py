#!/usr/bin/env python3
"""shoot_screens.py - take PNG screenshots of HTML screens (wireframes / high-fidelity pages)
with headless Chrome or Edge, so they can be placed in an EPIC.

Usage:
    python -I shoot_screens.py shots.json
shots.json:
    {
      "base_dir": "D:/path/to/HighFidelityMockups",      # folder holding the HTML files
      "out_dir":  "D:/path/to/epic/images",
      "width": 1440, "height": 1000,                    # default window size
      "shots": [
        {"id": "adm01-list", "file": "02-Admin/HF-ADM-01-user-management.html", "hash": "list"},
        {"id": "adm01-add",  "file": "02-Admin/HF-ADM-01-user-management.html", "hash": "new", "height": 1700}
      ]
    }
Output: <out_dir>/<id>.png

Notes:
  * Pages that switch states with a URL hash (#new, #view/10002 ...) are captured per hash.
  * Re-run after any screen change - the pictures are a snapshot, the live page is the master.
"""
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
]


def find_browser():
    for p in BROWSERS:
        if os.path.exists(p):
            return p
    sys.exit("No Chrome or Edge found. Install one, or run this step where a browser exists.")


def main(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    browser = find_browser()
    base = Path(cfg["base_dir"])
    out = Path(cfg["out_dir"])
    out.mkdir(parents=True, exist_ok=True)
    ok = fail = 0
    for s in cfg["shots"]:
        page = (base / s["file"]).resolve()
        if not page.exists():
            print("MISSING", page)
            fail += 1
            continue
        url = "file:///" + quote(page.as_posix(), safe="/:")
        if s.get("hash"):
            url += "#" + s["hash"]
        png = out / (s["id"] + ".png")
        w = s.get("width", cfg.get("width", 1440))
        h = s.get("height", cfg.get("height", 1000))
        cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
               f"--window-size={w},{h}", "--virtual-time-budget=4000",
               f"--screenshot={png}", url]
        subprocess.run(cmd, capture_output=True, timeout=120)
        if png.exists() and png.stat().st_size > 5000:
            print("OK  ", png.name, png.stat().st_size)
            ok += 1
        else:
            print("FAIL", s["id"])
            fail += 1
    print(f"RESULT: {ok} captured, {fail} failed")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
