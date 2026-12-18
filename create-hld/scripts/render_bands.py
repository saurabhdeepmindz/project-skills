#!/usr/bin/env python3
"""render_bands.py - draw the HLD's band views and tier-column flows.

Two diagram types, both written as fenced blocks in the Markdown master after a
`<!-- diagram: ID | Title -->` line:

```bands                                   ```tierflow
title: 50,000-ft System View               tiers: Client | Interface | Compute | Async | Data
band: Access layer | blue | cols=3         node: u | User | tier=1 | icon=gen:user
tile: Web application | Next.js            node: api | API service | tier=3 | icon=Arch_Amazon-Elastic-Container-Service
chips: Actors: Initiator, Approver         edge: u -> api | 1 request
connector                                  caption: one line under the drawing
group: The product | note=one web app      ```
band: Modules | green | cols=4 | outer
tile: Auth | Login · OTP | badge=1
endgroup
legend: 1=Suggested; 2=Awaiting input; 3=Not in this phase
```

Usage:
  python render_bands.py HLD.md --out diagrams [--icons PATH_TO_ICON_PACK]     write one HTML page per diagram (+ PNG if a browser is found)
  python render_bands.py --shoot diagrams                                      only take the PNG pictures of pages already written

Pictures need Chrome, Chromium or Edge (set HLD_CHROME to its path if it is not found). Without a browser the
HTML pages are still written and the Word file shows a link instead of a picture.

Icons: `icon=NAME` looks for NAME in the icon pack given with --icons (for example the cloud vendor's official
architecture icon pack, used unchanged). `icon=gen:db` uses a plain built-in icon: gen:user, gen:browser,
gen:server, gen:db, gen:queue, gen:store, gen:shield, gen:mail, gen:key, gen:gear, gen:doc, gen:pipe, gen:net.
The skill ships no vendor icons; only the icons a document uses are embedded in that document's pages.
"""
import argparse, base64, html, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hld_md

PAL = {  # pastel band colours: background, border, text
    "blue": ("#E8F1FB", "#ABCAE9", "#2F62A6"), "purple": ("#ECEBFB", "#B9B0EC", "#4F46B5"),
    "green": ("#E3F5EC", "#A6DCC4", "#2F8A60"), "amber": ("#FBF0DF", "#E8C891", "#8A5A14"),
    "red": ("#FBEAE6", "#E5A99C", "#A63D2F"), "pink": ("#FBE8EF", "#E6A8BF", "#A6325C"),
    "teal": ("#E0F3F4", "#9FD3D6", "#1F6F74"), "grey": ("#F3F2EF", "#CFCBC4", "#55524C"),
    "white": ("#FFFFFF", "#D9D6D0", "#141413"),
}
BADGE = {"1": "#4F46B5", "2": "#B7791F", "3": "#A6325C", "4": "#2F8A60"}
PAGE_W = 760

CSS = """
.hb-card{font-family:Inter,Segoe UI,Arial,sans-serif;color:#141413;background:#fff;border:1px solid #E5E2DD;border-radius:10px;padding:14px;width:%dpx;box-sizing:border-box}
.hb-card *{box-sizing:border-box}
.hb-title{font-size:15px;font-weight:600;margin:0 0 8px}
.hb-intro{font-size:11.5px;color:#3D3D3A;margin:0 0 10px;line-height:1.4}
.hb-band{margin:0 0 4px}
.hb-band.outer{border:1px solid #888780;border-radius:12px;padding:10px 12px 12px}
.hb-band.dashed{border:1px dashed #888780;border-radius:12px;padding:10px 12px 12px}
.hb-band.shade{background:#F8FAFC;border:1px solid #E5E2DD;border-radius:8px;padding:10px}
.hb-band-title{font-size:12.5px;font-weight:600;margin:0 0 7px}
.hb-band-title span{font-weight:400;color:#3D3D3A;font-size:11px}
.hb-grid{display:grid;gap:7px}
.hb-tile{position:relative;border:1px solid;border-radius:6px;padding:7px 9px;text-align:center}
.hb-tile.wide{grid-column:1/-1}
.hb-name{font-size:12.5px;font-weight:500;line-height:1.25}
.hb-sub{font-size:10.5px;line-height:1.25;margin-top:2px}
.hb-tile.ico{display:flex;align-items:center;gap:8px;text-align:left;background:#fff;border-color:#E5E2DD;color:#141413}
.hb-tile.ico img{width:30px;height:30px;flex:none;border-radius:4px}
.hb-tile.ico .hb-sub{color:#6B6963}
.hb-badge{position:absolute;top:-6px;right:-6px;width:16px;height:16px;border-radius:50%%;font-size:9.5px;font-weight:600;color:#fff;display:flex;align-items:center;justify-content:center}
.hb-chips{font-size:11px;margin:7px 0 0;display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.hb-chip{border:1px solid;border-radius:999px;padding:1px 9px}
.hb-conn{width:0;height:14px;margin:3px auto;border-left:1px dashed #888780}
.hb-group{border:1px solid #888780;border-radius:12px;padding:10px 12px 8px;margin:0 0 4px}
.hb-group-title{font-size:13px;font-weight:600;margin:0 0 8px}
.hb-group-title span{font-weight:400;color:#3D3D3A;font-size:11px}
.hb-legend{display:flex;flex-wrap:wrap;gap:14px;font-size:11px;color:#3D3D3A;border-top:1px solid #E5E2DD;margin-top:10px;padding-top:8px}
.hb-legend i{display:inline-flex;width:16px;height:16px;border-radius:50%%;color:#fff;font-style:normal;font-size:9.5px;font-weight:600;align-items:center;justify-content:center;margin-right:5px}
.hb-caption{font-size:11px;color:#6B6963;margin:8px 0 0}
.hb-card svg text{font-family:Inter,Segoe UI,Arial,sans-serif}
""" % PAGE_W

_G = {  # plain built-in icons (48 x 48), drawn for this skill
    "user": '<circle cx="24" cy="18" r="7"/><path d="M10 39c2-9 26-9 28 0"/>',
    "browser": '<rect x="8" y="11" width="32" height="26" rx="3"/><path d="M8 18h32"/>',
    "server": '<rect x="10" y="10" width="28" height="11" rx="2"/><rect x="10" y="26" width="28" height="11" rx="2"/><path d="M15 15.5h4M15 31.5h4"/>',
    "db": '<ellipse cx="24" cy="13" rx="13" ry="5"/><path d="M11 13v22c0 3 6 5 13 5s13-2 13-5V13M11 24c0 3 6 5 13 5s13-2 13-5"/>',
    "queue": '<rect x="8" y="16" width="8" height="16" rx="1.5"/><rect x="20" y="16" width="8" height="16" rx="1.5"/><rect x="32" y="16" width="8" height="16" rx="1.5"/>',
    "store": '<path d="M11 14h26l-3 24H14z"/><path d="M11 14c0-3 26-3 26 0"/>',
    "shield": '<path d="M24 8l13 5v10c0 9-6 14-13 17-7-3-13-8-13-17V13z"/><path d="M18 24l4 4 8-9"/>',
    "mail": '<rect x="8" y="13" width="32" height="22" rx="3"/><path d="M9 15l15 12 15-12"/>',
    "key": '<circle cx="17" cy="24" r="7"/><path d="M24 24h16M34 24v6M39 24v4"/>',
    "gear": '<circle cx="24" cy="24" r="6"/><path d="M24 8v6M24 34v6M8 24h6M34 24h6M13 13l4 4M31 31l4 4M35 13l-4 4M17 31l-4 4"/>',
    "doc": '<path d="M14 8h14l8 8v24H14z"/><path d="M28 8v8h8M19 24h12M19 30h12"/>',
    "pipe": '<circle cx="12" cy="24" r="4"/><circle cx="36" cy="24" r="4"/><path d="M16 24h16M27 19l5 5-5 5"/>',
    "net": '<circle cx="24" cy="24" r="15"/><path d="M9 24h30M24 9c-8 8-8 22 0 30M24 9c8 8 8 22 0 30"/>',
    "box": '<rect x="11" y="11" width="26" height="26" rx="3"/>',
}


def generic_icon(name):
    g = _G.get(name, _G["box"])
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="6" fill="#64748B"/>'
           '<g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>' % g)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


class Icons:
    def __init__(self, root):
        self.root, self.index, self.cache, self.missing, self.used = root, None, {}, [], set()

    def _build(self):
        self.index = {}
        if self.root and os.path.isdir(self.root):
            for dp, dn, fn in os.walk(self.root):
                if "__MACOSX" in dp:
                    continue
                for f in fn:
                    if f.lower().endswith(".svg") and not f.startswith("."):
                        self.index.setdefault(f[:-4], os.path.join(dp, f))

    def get(self, name):
        if not name:
            return None
        if name in self.cache:
            return self.cache[name]
        if name.startswith("gen:"):
            uri = generic_icon(name[4:])
        else:
            if self.index is None:
                self._build()
            path = None
            for cand in (name, name + "_48", name + "_32", name + "_64"):
                if cand in self.index:
                    path = self.index[cand]; break
            if path is None:
                hits = sorted(k for k in self.index if name.lower() in k.lower() and k.endswith("_48"))
                path = self.index[hits[0]] if hits else None
            if path:
                uri = "data:image/svg+xml;base64," + base64.b64encode(open(path, "rb").read()).decode()
                self.used.add(os.path.basename(path))
            else:
                self.missing.append(name); uri = generic_icon("box")
        self.cache[name] = uri
        return uri


def esc(s):
    return html.escape(s, quote=True)


def _opts(parts):
    o = {}
    for p in parts:
        p = p.strip()
        if "=" in p:
            k, v = p.split("=", 1); o[k.strip()] = v.strip()
        elif p:
            o[p] = True
    return o


def bands_html(src, icons):
    """Return the inner HTML of one band view."""
    H, band_open, grid_open, group_open = [], False, False, False

    def close_band():
        nonlocal band_open, grid_open
        if grid_open: H.append("</div>"); grid_open = False
        if band_open: H.append("</div>"); band_open = False

    colour = "blue"
    for raw in src.split("\n"):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        key, _, rest = ln.partition(":")
        key = key.strip().lower(); rest = rest.strip()
        parts = [p.strip() for p in rest.split("|")]
        if ln == "connector":
            close_band(); H.append('<div class="hb-conn"></div>')
        elif ln == "endgroup":
            close_band()
            if group_open: H.append("</div>"); group_open = False
        elif key == "title":
            H.append('<div class="hb-title">%s</div>' % esc(rest))
        elif key == "intro":
            H.append('<div class="hb-intro">%s</div>' % esc(rest))
        elif key == "group":
            close_band(); o = _opts(parts[1:])
            H.append('<div class="hb-group"><div class="hb-group-title">%s%s</div>' % (esc(parts[0]), ' <span>- %s</span>' % esc(o["note"]) if o.get("note") else ""))
            group_open = True
        elif key == "band":
            close_band(); o = _opts(parts[2:])
            colour = parts[1] if len(parts) > 1 and parts[1] in PAL else "blue"
            cls = "hb-band" + (" outer" if o.get("outer") else "") + (" dashed" if o.get("dashed") else "") + (" shade" if o.get("shade") else "")
            H.append('<div class="%s"><div class="hb-band-title">%s%s</div>' % (cls, esc(parts[0]), ' <span>- %s</span>' % esc(o["note"]) if o.get("note") else ""))
            H.append('<div class="hb-grid" style="grid-template-columns:repeat(%s,minmax(0,1fr))">' % o.get("cols", "3"))
            band_open = grid_open = True
        elif key == "tile":
            o = _opts(parts[2:]); c = PAL.get(o.get("colour", colour), PAL["blue"])
            sub = parts[1] if len(parts) > 1 else ""
            badge = '<span class="hb-badge" style="background:%s">%s</span>' % (BADGE.get(str(o["badge"]), "#55524C"), esc(str(o["badge"]))) if o.get("badge") else ""
            wide = " wide" if o.get("wide") else ""
            if o.get("icon"):
                H.append('<div class="hb-tile ico%s"><img alt="" src="%s"><div><div class="hb-name">%s</div>%s</div>%s</div>'
                         % (wide, icons.get(o["icon"]), esc(parts[0]), '<div class="hb-sub">%s</div>' % esc(sub) if sub else "", badge))
            else:
                H.append('<div class="hb-tile%s" style="background:%s;border-color:%s;color:%s"><div class="hb-name">%s</div>%s%s</div>'
                         % (wide, c[0], c[1], c[2], esc(parts[0]), '<div class="hb-sub">%s</div>' % esc(sub) if sub else "", badge))
        elif key == "chips":
            if grid_open: H.append("</div>"); grid_open = False
            label, _, items = rest.partition(":")
            c = PAL.get(colour, PAL["blue"])
            H.append('<div class="hb-chips"><span>%s:</span>%s</div>' % (esc(label.strip()), "".join(
                '<span class="hb-chip" style="background:%s;border-color:%s;color:%s">%s</span>' % (c[0], c[1], c[2], esc(x.strip())) for x in items.split(",") if x.strip())))
        elif key == "legend":
            close_band()
            if group_open: H.append("</div>"); group_open = False
            items = []
            for it in rest.split(";"):
                k, _, v = it.partition("=")
                if v:
                    items.append('<span><i style="background:%s">%s</i>%s</span>' % (BADGE.get(k.strip(), "#55524C"), esc(k.strip()), esc(v.strip())))
            H.append('<div class="hb-legend">%s</div>' % "".join(items))
        elif key == "caption":
            close_band(); H.append('<div class="hb-caption">%s</div>' % esc(rest))
        else:
            raise ValueError("cannot read line: %r" % ln)
    close_band()
    if group_open: H.append("</div>")
    return "\n".join(H)


def _wrap(text, n):
    out, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    return out[:3]


TIER_COL = ["blue", "purple", "green", "amber", "teal", "pink", "grey"]


def tierflow_html(src, icons):
    """Return the inner HTML (title + SVG) of one flow drawn in tier columns."""
    tiers, nodes, edges, title, caption = [], {}, [], "", ""
    for raw in src.split("\n"):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        key, _, rest = ln.partition(":")
        key = key.strip().lower(); parts = [p.strip() for p in rest.split("|")]
        if key == "tiers": tiers = parts
        elif key == "title": title = rest.strip()
        elif key == "caption": caption = rest.strip()
        elif key == "node":
            o = _opts(parts[2:]); nodes[parts[0]] = {"label": parts[1], "tier": int(o.get("tier", 1)), "icon": o.get("icon"), "row": int(o["row"]) if o.get("row") else None}
        elif key == "edge":
            m = re.match(r"^(\w+)\s*->\s*(\w+)$", parts[0])
            if not m: raise ValueError("cannot read edge: %r" % ln)
            edges.append((m.group(1), m.group(2), parts[1] if len(parts) > 1 else ""))
        else:
            raise ValueError("cannot read line: %r" % ln)
    if not tiers or not nodes:
        raise ValueError("a tierflow needs 'tiers:' and at least one 'node:'")
    for a, b, _ in edges:
        if a not in nodes or b not in nodes:
            raise ValueError("edge uses a node that is not defined: %s -> %s" % (a, b))
    W = PAGE_W - 30; n = len(tiers); cw = W / n; nw = min(cw - 42, 140); nh = 48; rowh = 74; top = 44
    used = {}
    for nid, nd in nodes.items():
        t = nd["tier"]
        if nd["row"] is None:
            nd["row"] = max(used.get(t, [0])) + 1
        used.setdefault(t, []).append(nd["row"])
        nd["x"] = (t - 1) * cw + cw / 2; nd["y"] = top + 14 + (nd["row"] - 1) * rowh + nh / 2
    rows = max(nd["row"] for nd in nodes.values())
    Hh = top + 14 + rows * rowh + 4
    S = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, Hh, W, Hh),
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#6B7280"/></marker></defs>']
    for i, t in enumerate(tiers):
        c = PAL[TIER_COL[i % len(TIER_COL)]]
        S.append('<rect x="%.1f" y="0" width="%.1f" height="%d" rx="8" fill="%s" opacity=".45"/>' % (i * cw + 4, cw - 8, Hh, c[0]))
        S.append('<rect x="%.1f" y="6" width="%.1f" height="24" rx="12" fill="%s" stroke="%s"/>' % (i * cw + 12, cw - 24, c[0], c[1]))
        S.append('<text x="%.1f" y="22" text-anchor="middle" font-size="11.5" font-weight="600" fill="%s">%s</text>' % (i * cw + cw / 2, c[2], esc(t)))
    E, LB = [], []   # edges go under the boxes, their labels on top
    def poly(pts):
        """Path through the points with small rounded corners."""
        d = "M%.1f %.1f" % pts[0]; r = 7
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            def toward(xa, ya, xb, yb):
                L = max(((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5, 0.01); t = min(r, L / 2) / L
                return xa + (xb - xa) * t, ya + (yb - ya) * t
            ax, ay = toward(x1, y1, x0, y0); bx, by = toward(x1, y1, x2, y2)
            d += " L%.1f %.1f Q%.1f %.1f %.1f %.1f" % (ax, ay, x1, y1, bx, by)
        return d + " L%.1f %.1f" % pts[-1]

    lanes = {}
    for k, (a, b, lab) in enumerate(edges):
        A, B = nodes[a], nodes[b]
        span = B["tier"] - A["tier"]
        if span == 0:                                   # same column: straight up or down
            down = B["y"] > A["y"]
            x1, y1, x2, y2 = A["x"], A["y"] + (nh / 2 if down else -nh / 2), B["x"], B["y"] - (nh / 2 if down else -nh / 2)
            d = "M%.1f %.1f L%.1f %.1f" % (x1, y1, x2, y2); lx, ly = x1 + 4 + len(lab) * 2.7, (y1 + y2) / 2 + 4
        else:
            sgn = 1 if span > 0 else -1
            x1, x2 = A["x"] + sgn * nw / 2, B["x"] - sgn * nw / 2
            y1 = A["y"] + (0 if sgn > 0 else 12); y2 = B["y"] + (0 if sgn > 0 else 12)
            if abs(span) == 1:                          # next column: gentle curve
                d = "M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f" % (x1, y1, (x1 + x2) / 2, y1, (x1 + x2) / 2, y2, x2, y2)
                lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 5
            else:                                       # further away: run along the gap between two rows
                if A["row"] == B["row"]:
                    lane = A["y"] + (-rowh / 2 if sgn > 0 else rowh / 2)
                else:
                    lane = A["y"] + (rowh / 2 if B["y"] > A["y"] else -rowh / 2)
                n_in = lanes.get(round(lane), 0); lanes[round(lane)] = n_in + 1
                lane += (n_in % 3 - 1) * 6 if n_in else 0
                g = 9
                d = poly([(x1, y1), (x1 + sgn * g, y1), (x1 + sgn * g, lane), (x2 - sgn * g, lane), (x2 - sgn * g, y2), (x2, y2)])
                lx, ly = (x1 + x2) / 2, lane - 4
        E.append('<path d="%s" fill="none" stroke="#6B7280" stroke-width="1.3" marker-end="url(#ar)"/>' % d)
        if lab:
            tw = len(lab) * 5.4 + 8
            LB.append('<rect x="%.1f" y="%.1f" width="%.1f" height="14" rx="3" fill="#fff" opacity=".92"/>' % (lx - tw / 2, ly - 10, tw))
            LB.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="10" fill="#374151">%s</text>' % (lx, ly, esc(lab)))
    S += E
    for nid, nd in nodes.items():
        c = PAL[TIER_COL[(nd["tier"] - 1) % len(TIER_COL)]]
        x, y = nd["x"] - nw / 2, nd["y"] - nh / 2
        S.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" rx="7" fill="#fff" stroke="%s" stroke-width="1.2"/>' % (x, y, nw, nh, c[1]))
        tx = nd["x"]; maxc = int(nw / 6.2)
        if nd["icon"]:
            S.append('<image x="%.1f" y="%.1f" width="26" height="26" href="%s"/>' % (x + 7, nd["y"] - 13, icons.get(nd["icon"])))
            tx = x + 38 + (nw - 44) / 2; maxc = int((nw - 44) / 5.9)
        lines = _wrap(nd["label"], maxc)
        for j, tline in enumerate(lines):
            S.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="10.5" font-weight="500" fill="#141413">%s</text>' % (tx, nd["y"] + 3.5 + (j - (len(lines) - 1) / 2) * 12, esc(tline)))
    S += LB
    S.append("</svg>")
    return ('<div class="hb-title">%s</div>' % esc(title) if title else "") + "\n".join(S) + ('<div class="hb-caption">%s</div>' % esc(caption) if caption else "")


def fragment(block, icons):
    inner = bands_html(block["src"], icons) if block.get("kind") == "bands" else tierflow_html(block["src"], icons)
    return '<div class="hb-card">%s</div>' % inner


def page(block, icons):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s %s</title><style>html,body{margin:0;background:#fff}body{padding:14px}%s</style></head><body>%s</body></html>'
            % (esc(block["id"]), esc(block["title"]), CSS, fragment(block, icons)))


def find_browser():
    cands = [os.environ.get("HLD_CHROME"), "google-chrome", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge",
             r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for c in cands:
        if c and (os.path.exists(c) or shutil.which(c)):
            return c if os.path.exists(c) else shutil.which(c)
    return None


def shoot(html_path, png_path, browser, scale=2):
    """Take a picture of one page and trim the white space round it. Returns (width, height) in CSS pixels."""
    from PIL import Image, ImageChops
    tmp = png_path + ".tmp.png"
    subprocess.run([browser, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=%d" % scale,
                    "--window-size=%d,4200" % (PAGE_W + 28), "--screenshot=" + os.path.abspath(tmp), __import__("pathlib").Path(os.path.abspath(html_path)).as_uri()],
                   capture_output=True, timeout=120)
    im = Image.open(tmp).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    if box:
        pad = 6 * scale
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    im.save(png_path); os.remove(tmp)
    return im.width // scale, im.height // scale


def shoot_all(out_dir, quiet=False):
    p = os.path.join(out_dir, "bands.json")
    items = json.load(open(p, encoding="utf-8"))
    browser = find_browser()
    if not browser:
        print("no browser found (Chrome, Chromium or Edge): pictures not taken; the Word file will show links")
        return items
    for it in items:
        w, h = shoot(os.path.join(out_dir, it["base"] + ".html"), os.path.join(out_dir, it["base"] + ".png"), browser)
        it.update({"png": True, "w": w, "h": h, "px_per_css": 2})
        if not quiet:
            print("  %-5s picture %d x %d" % (it["id"], w, h))
    json.dump(items, open(p, "w", encoding="utf-8"), indent=1)
    return items


def render(md_path, out_dir, icon_dir=None, take_pictures=True, quiet=False):
    meta, blocks = hld_md.parse(open(md_path, encoding="utf-8").read())
    os.makedirs(out_dir, exist_ok=True)
    icons = Icons(icon_dir or meta.get("icons"))
    result, errors = [], []
    old = {}
    if os.path.exists(os.path.join(out_dir, "bands.json")):
        old = {e["id"]: e for e in json.load(open(os.path.join(out_dir, "bands.json"), encoding="utf-8"))}
    for d in hld_md.diagrams(blocks):
        if d.get("kind") not in ("bands", "tierflow"):
            continue
        base = "%s-%s" % (d["id"].lower(), hld_md.slug(d["title"]))
        try:
            new_html = page(d, icons); hp = os.path.join(out_dir, base + ".html")
            same = os.path.exists(hp) and open(hp, encoding="utf-8").read() == new_html
            open(hp, "w", encoding="utf-8").write(new_html)
            entry = {"id": d["id"], "title": d["title"], "base": base, "kind": d["kind"], "png": False}
            if same and old.get(d["id"], {}).get("png") and os.path.exists(os.path.join(out_dir, base + ".png")):
                entry = old[d["id"]]          # page unchanged: keep the picture already taken
            result.append(entry)
            if not quiet:
                print("  %-5s %-8s %s" % (d["id"], d["kind"], d["title"][:60]))
        except Exception as e:
            errors.append("%s: %s" % (d["id"], e))
    json.dump(result, open(os.path.join(out_dir, "bands.json"), "w", encoding="utf-8"), indent=1)
    for m in sorted(set(icons.missing)):
        errors.append("icon not found in the icon pack: %s" % m)
    if icons.used and not quiet:
        print("  icons used from the pack: %d (%s)" % (len(icons.used), ", ".join(sorted(icons.used))[:300]))
    if take_pictures and result and find_browser():
        shoot_all(out_dir, quiet)
    elif take_pictures and any(not e.get("png") for e in result) and not quiet:
        print("no browser found (Chrome, Chromium or Edge): %d picture(s) not taken; the Word file shows a link for those" % sum(1 for e in result if not e.get("png")))
    return result, errors


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("md", nargs="?"); ap.add_argument("--out", default="diagrams"); ap.add_argument("--icons")
    ap.add_argument("--no-pictures", action="store_true"); ap.add_argument("--shoot", metavar="DIR")
    a = ap.parse_args()
    if a.shoot:
        shoot_all(a.shoot); sys.exit(0)
    res, errs = render(a.md, a.out, a.icons, not a.no_pictures)
    print("%d band / tier-flow diagram(s) written in %s" % (len(res), a.out))
    for e in errs:
        print("ERROR", e)
    sys.exit(1 if errs else 0)
