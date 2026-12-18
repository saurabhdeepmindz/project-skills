#!/usr/bin/env python3
"""render_diagrams.py - draw the HLD's Mermaid diagrams as SVG and PNG with Graphviz.

Usage:  python render_diagrams.py HLD-v1.md --out diagrams [--style style.json] [--dpi 170]

Why Graphviz: the Word file needs pictures, and Graphviz (the `dot` command) is small and
runs offline. The Markdown keeps the Mermaid text, so the diagrams also show on GitHub.

Mermaid subset understood (this is what references/section-spec.md allows):
  graph TD|TB|LR / flowchart TD|LR
  subgraph ID [Title] ... end          (may be nested)
  A[Box]  A(Rounded)  A([Pill])  A[(Store)]  A{Decision}  A((Circle))
  A --> B   A --- B   A -.-> B (dashed; does not pull the layout)   A ==> B   A -->|label| B   A -- label --> B   A --> B --> C
  A ~~~ B                              invisible link: only places B after A (use it to stack boxes)
  A & B --> C
  class A,B ext        classes: ext (outside system), store, actor, accent, suggest, muted
  %% comment
"""
import argparse, json, os, re, subprocess, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hld_md

DEFAULT_STYLE = {"font": "Arial", "navy": "1B3A5C", "mid": "2E6DA4", "blue": "1565C0", "grey": "555555",
                 "band": "F5F7FA", "band2": "E3ECF7", "line": "9AA7B5"}

NODE_RE = re.compile(r"^([A-Za-z0-9_]+)\s*(\(\[.*?\]\)|\[\(.*?\)\]|\(\(.*?\)\)|\[.*?\]|\(.*?\)|\{.*?\})?$")
EDGE_SPLIT = re.compile(r"\s*(~~~|-\.->|-\.-|==>|-->|---|--\s[^>|]*?\s-->|--\s[^>|]*?\s---)\s*(?:\|([^|]*)\|)?\s*")


def wrap(label, width=20):
    label = re.sub(r"<br\s*/?>", "\n", label)
    out = []
    for part in label.split("\n"):
        out.extend(textwrap.wrap(part, width) or [""])
    return "\\n".join(x.replace('"', "'") for x in out)


class Graph:
    def __init__(self):
        self.dir = "TB"; self.nodes = {}; self.edges = []; self.root = {"id": None, "title": None, "nodes": [], "subs": []}
        self.classes = {}

    def node(self, token, scope):
        token = token.strip()
        m = NODE_RE.match(token)
        if not m:
            raise ValueError("cannot read node: %r" % token)
        nid, shape = m.group(1), m.group(2)
        if nid not in self.nodes:
            self.nodes[nid] = {"label": nid, "shape": "box", "scope": None}
        n = self.nodes[nid]
        if shape:
            if shape.startswith("(["): n["shape"], n["label"] = "pill", shape[2:-2]
            elif shape.startswith("[("): n["shape"], n["label"] = "store", shape[2:-2]
            elif shape.startswith("(("): n["shape"], n["label"] = "circle", shape[2:-2]
            elif shape.startswith("["): n["shape"], n["label"] = "box", shape[1:-1]
            elif shape.startswith("("): n["shape"], n["label"] = "round", shape[1:-1]
            elif shape.startswith("{"): n["shape"], n["label"] = "diamond", shape[1:-1]
            n["label"] = n["label"].strip().strip('"')
        if n["scope"] is None or shape:
            if n["scope"] is not None and n["scope"] is not scope:
                n["scope"]["nodes"].remove(nid)
                n["scope"] = None
            if n["scope"] is None:
                n["scope"] = scope; scope["nodes"].append(nid)
        return nid


def parse_mermaid(src):
    g = Graph(); stack = [g.root]; sub_ids = {}
    for raw in src.split("\n"):
        line = raw.split("%%")[0].strip().rstrip(";")
        if not line:
            continue
        m = re.match(r"^(graph|flowchart)\s+(TD|TB|LR|RL|BT)\b", line)
        if m:
            g.dir = {"TD": "TB"}.get(m.group(2), m.group(2)); continue
        if line.startswith("subgraph"):
            rest = line[len("subgraph"):].strip()
            mm = re.match(r'^([A-Za-z0-9_]+)\s*\[\s*"?(.*?)"?\s*\]$', rest)
            sid, title = (mm.group(1), mm.group(2)) if mm else (re.sub(r"\W+", "_", rest), rest)
            sub = {"id": sid, "title": title, "nodes": [], "subs": []}
            stack[-1]["subs"].append(sub); stack.append(sub); sub_ids[sid] = sub; continue
        if line == "end":
            if len(stack) > 1: stack.pop()
            continue
        if line.startswith("direction") or line.startswith("classDef") or line.startswith("style ") or line.startswith("linkStyle"):
            continue
        m = re.match(r"^class\s+([A-Za-z0-9_,\s]+?)\s+([A-Za-z0-9_]+)$", line)
        if m:
            for nid in m.group(1).split(","):
                g.classes[nid.strip()] = m.group(2)
            continue
        parts = EDGE_SPLIT.split(line)
        if len(parts) == 1:
            g.node(parts[0], stack[-1]); continue
        # parts = node, op, label, node, op, label, node ...
        prev = [g.node(t, stack[-1]) if t.strip() not in sub_ids else t.strip() for t in parts[0].split("&")]
        k = 1
        while k + 2 < len(parts) + 1 and k + 2 <= len(parts):
            op, lab, tgt = parts[k], parts[k + 1], parts[k + 2]
            mm = re.match(r"^--\s(.*?)\s(-->|---)$", op)
            if mm:
                lab, op = mm.group(1), mm.group(2)
            cur = [g.node(t, stack[-1]) if t.strip() not in sub_ids else t.strip() for t in tgt.split("&")]
            for a in prev:
                for b in cur:
                    g.edges.append((a, b, op, (lab or "").strip()))
            prev = cur; k += 3
    return g, sub_ids


def to_dot(g, sub_ids, st, title=None):
    F = st["font"]
    L = ['digraph G {', '  rankdir=%s; compound=true; newrank=true; nodesep=0.28; ranksep=0.45; pad=0.15; bgcolor="white";' % g.dir,
         '  fontname="%s"; fontsize=10;' % F,
         '  node [fontname="%s", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="white", color="#%s", fontcolor="#111111", penwidth=1.1, margin="0.10,0.06"];' % (F, st["navy"]),
         '  edge [fontname="%s", fontsize=8.5, color="#%s", fontcolor="#%s", arrowsize=0.7, penwidth=1.0];' % (F, st["line"], st["grey"])]

    def emit_node(nid, ind):
        n = g.nodes[nid]; cls = g.classes.get(nid, "")
        a = ['label="%s"' % wrap(n["label"])]
        shp = n["shape"]
        if shp == "store" or cls == "store":
            a += ['shape=cylinder', 'style="filled"', 'fillcolor="#%s"' % st["band2"]]
        elif shp == "diamond":
            a += ['shape=diamond', 'style="filled"', 'fillcolor="white"', 'margin="0.02,0.02"']
        elif shp == "circle":
            a += ['shape=ellipse', 'style="filled"']
        elif shp == "pill":
            a += ['style="rounded,filled"', 'fillcolor="#%s"' % st["navy"], 'fontcolor="white"']
        if cls == "ext":
            a += ['style="rounded,filled,dashed"', 'fillcolor="#F2F2F2"', 'color="#%s"' % st["grey"]]
        elif cls == "actor":
            a += ['style="rounded,filled"', 'fillcolor="#%s"' % st["navy"], 'fontcolor="white"']
        elif cls == "accent":
            a += ['fillcolor="#%s"' % st["band2"], 'color="#%s"' % st["mid"], 'penwidth=1.6']
        elif cls == "suggest":
            a += ['color="#%s"' % st["blue"], 'fontcolor="#%s"' % st["blue"], 'style="rounded,filled,dashed"']
        elif cls == "muted":
            a += ['color="#AAAAAA"', 'fontcolor="#777777"', 'style="rounded,filled,dashed"']
        L.append('%s%s [%s];' % (ind, nid, ", ".join(a)))

    def emit_scope(sc, depth):
        ind = "  " * (depth + 1)
        for nid in sc["nodes"]:
            emit_node(nid, ind)
        for sub in sc["subs"]:
            L.append('%ssubgraph cluster_%s {' % (ind, sub["id"]))
            L.append('%s  label="%s"; labeljust="l"; fontname="%s"; fontsize=10; fontcolor="#%s"; style="rounded,filled"; color="#%s"; fillcolor="#%s"; margin=10;'
                     % (ind, sub["title"].replace('"', "'"), F + " Bold", st["navy"], st["line"], st["band"] if depth % 2 == 0 else "FFFFFF"))
            if not sub["nodes"] and not sub["subs"]:
                L.append('%s  %s_anchor [label="", shape=point, style=invis, width=0];' % (ind, sub["id"]))
            emit_scope(sub, depth + 1)
            L.append('%s}' % ind)

    emit_scope(g.root, 0)

    def anchor(x):
        if x in sub_ids:
            sc = sub_ids[x]
            while not sc["nodes"] and sc["subs"]:
                sc = sc["subs"][0]
            return (sc["nodes"][0] if sc["nodes"] else sub_ids[x]["id"] + "_anchor"), "cluster_" + x
        return x, None

    def leaves(x):
        sc = sub_ids[x]; out = list(sc["nodes"]); todo = list(sc["subs"])
        while todo:
            t = todo.pop(); out += t["nodes"]; todo += t["subs"]
        return out

    for a, b, op, lab in g.edges:
        an, ac = anchor(a); bn, bc = anchor(b)
        if op == "~~~":
            L.append('  %s -> %s [style=invis];' % (an, bn)); continue
        at = []
        if lab: at.append('label=" %s "' % wrap(lab, 22))
        if op.startswith("-.-"): at.append('style=dashed, constraint=false')
        if op == "==>": at.append('penwidth=2.0, color="#%s"' % st["navy"])
        if op.endswith("---") or op == "-.-": at.append('arrowhead=none')
        if ac: at.append('ltail="%s"' % ac)
        if bc: at.append('lhead="%s"' % bc)
        L.append('  %s -> %s [%s];' % (an, bn, ", ".join(at)))
        # keep every box of a group on the right side of an arrow drawn to or from the group
        if op.startswith("-.-"):
            continue
        if ac and bc:
            la, lb = set(leaves(a)), set(leaves(b))
            sinks = [n for n in la if not any(e[0] == n and e[1] in la for e in g.edges)]
            sources = [n for n in lb if not any(e[1] == n and e[0] in lb for e in g.edges)]
            for n in sinks:
                for m2 in sources:
                    if (n, m2) != (an, bn): L.append('  %s -> %s [style=invis];' % (n, m2))
        elif ac:
            for n in leaves(a):
                if n != an: L.append('  %s -> %s [style=invis];' % (n, bn))
        elif bc:
            for n in leaves(b):
                if n != bn: L.append('  %s -> %s [style=invis];' % (an, n))
    L.append('}')
    return "\n".join(L)


def _dot(dot, fmt, extra=()):
    p = subprocess.run(["dot", "-T" + fmt] + list(extra), input=dot.encode("utf-8"), capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace")[:300])
    return p.stdout


def _size_in(dot):
    """Natural size in inches (width, height) as laid out by Graphviz."""
    plain = _dot(dot, "plain").decode("utf-8", "replace").split("\n")[0].split()
    return float(plain[2]), float(plain[3])


def render(md_path, out_dir, style=None, dpi=170, quiet=False, auto=True, page=(7.0, 7.6)):
    """Draw every diagram. With auto=True each diagram is laid out top-down and left-right,
    and the direction that needs the least shrinking to fit the page (inches) is kept."""
    st = dict(DEFAULT_STYLE); st.update(style or {})
    meta, blocks = hld_md.parse(open(md_path, encoding="utf-8").read())
    os.makedirs(out_dir, exist_ok=True)
    result, errors = [], []
    for d in hld_md.diagrams(blocks, "mermaid"):
        base = "%s-%s" % (d["id"].lower(), hld_md.slug(d["title"]))
        try:
            g, subs = parse_mermaid(d["src"])
            asked = g.dir
            best = None
            for direction in ([asked] + ([("LR" if asked == "TB" else "TB")] if auto else [])):
                g.dir = direction
                dot = to_dot(g, subs, st)
                w, h = _size_in(dot)
                scale = min(page[0] / w, page[1] / h, 1.0)
                if best is None or scale > best[0] + 0.08:
                    best = (scale, direction, dot, w, h)
            scale, direction, dot, w, h = best
            open(os.path.join(out_dir, base + ".svg"), "wb").write(_dot(dot, "svg"))
            open(os.path.join(out_dir, base + ".png"), "wb").write(_dot(dot, "png", ["-Gdpi=%d" % dpi]))
            result.append({"id": d["id"], "title": d["title"], "base": base, "nodes": len(g.nodes), "edges": len(g.edges),
                           "dir": direction, "scale": round(scale, 2), "dpi": dpi})
            if not quiet:
                print("  %-5s %-44s %2d nodes %2d edges  %s  %.1f x %.1f in  scale %.2f%s" % (d["id"], d["title"][:44], len(g.nodes), len(g.edges), direction, w, h, scale, "  <- small text, consider splitting" if scale < 0.6 else ""))
        except Exception as e:  # report every bad diagram, do not stop at the first
            errors.append("%s: %s" % (d["id"], e))
    json.dump(result, open(os.path.join(out_dir, "diagrams.json"), "w"), indent=1)
    return result, errors


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("md"); ap.add_argument("--out", default="diagrams"); ap.add_argument("--style"); ap.add_argument("--dpi", type=int, default=170); ap.add_argument("--no-auto", action="store_true", help="keep the direction written in the Mermaid text")
    a = ap.parse_args()
    style = json.load(open(a.style, encoding="utf-8")) if a.style else None
    res, errs = render(a.md, a.out, style, a.dpi, auto=not a.no_auto)
    print("%d diagram(s) drawn in %s" % (len(res), a.out))
    for e in errs:
        print("ERROR", e)
    sys.exit(1 if errs else 0)
