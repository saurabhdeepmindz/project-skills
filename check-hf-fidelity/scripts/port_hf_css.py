#!/usr/bin/env python3
"""port_hf_css.py - turn the high-fidelity (HF) mock-up stylesheets into one isolated stylesheet for the real application.

Why: the HF screens were drawn with their own CSS. If the application re-draws them with another component library the result drifts
(spacing, sizes, colours). Reusing the same rules gives the same pixels. To stop the rules from leaking into the rest of the
application (and the application's own library from leaking into the screen), this script

  * puts every rule under one scope class (default `hf-scope`): `:root`, `html`, `body` and `body.<class>` become the scope itself;
  * prefixes every class name (default `hf-`), so `.btn` becomes `.hf-btn`; markup written for the port uses the same prefix;
  * keeps @font-face, @keyframes and @import as they are, and rewrites rules inside @media and @supports.

Usage:
    python port_hf_css.py --out <app>/src/styles/hf-auth.css --css <HF assets>/ams-tokens.css <HF assets>/ams-ui.css <HF assets>/ams-auth.css
                          [--scope hf-scope] [--prefix hf-] [--inline-from <HF page.html> ...] [--drop-selector ".proto" --drop-selector ".demo"]

--drop-selector removes mock-up-only rules (the review strip, the demo-accounts button): a selector list that contains the text is dropped.
Prints the number of rules written. Never edit the output by hand; run the script again.
"""
import argparse
import re
import sys
from pathlib import Path

ROOTS = {":root", "html", "body"}


def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def blocks(css: str):
    """yield (prelude, body) for each top-level block, or (statement, None) for a statement such as @import"""
    i, n = 0, len(css)
    while i < n:
        while i < n and css[i].isspace():
            i += 1
        if i >= n:
            break
        j = i
        while j < n and css[j] not in "{;":
            j += 1
        if j >= n:
            break
        if css[j] == ";":
            yield css[i:j].strip(), None
            i = j + 1
            continue
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        yield css[i:j].strip(), css[j + 1:k - 1]
        i = k


def split_top(sel: str):
    out, depth, cur = [], 0, ""
    for ch in sel:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def prefix_classes(sel: str, prefix: str) -> str:
    # `.name` -> `.<prefix>name`, but not inside attribute selectors or numbers (a selector never holds a decimal number)
    return re.sub(r"\.(?=[A-Za-z_-])", "." + prefix, sel)


def map_selector(sel: str, scope: str, prefix: str) -> str:
    s = sel.strip()
    m = re.match(r"^(:root|html|body)((?:\.[\w-]+)*)(.*)$", s)
    if m:
        # `body`, `html` and `:root` stand for the page itself: the scope element is that page.
        # A class on body (`body.auth-body`, `body.nav-open`) stays as a class of the scope element, so a rule that applies only
        # in one state of the page (a menu open, a page type) does not apply to every page.
        classes = prefix_classes(m.group(2), prefix) if m.group(2) else ""
        rest = prefix_classes(m.group(3), prefix)
        return f".{scope}{classes}{rest}"
    if s == "*" or s.startswith("*,"):
        return f".{scope} *"
    return f".{scope} {prefix_classes(s, prefix)}"


def convert(css: str, scope: str, prefix: str, drops, depth=0):
    out, n = [], 0
    for prelude, body in blocks(css):
        if body is None:
            if prelude.startswith(("@import", "@charset")):
                out.append(prelude + ";")
            continue
        low = prelude.lower()
        if low.startswith(("@font-face", "@keyframes", "@-webkit-keyframes", "@property")):
            out.append(f"{prelude}{{{body}}}")
            n += 1
        elif low.startswith(("@media", "@supports", "@container")):
            inner, c = convert(body, scope, prefix, drops, depth + 1)
            if inner.strip():
                out.append(f"{prelude}{{{inner}}}")
            n += c
        else:
            sels = split_top(prelude)
            sels = [s for s in sels if not any(d in s for d in drops)]
            if not sels:
                continue
            mapped = ",".join(map_selector(s, scope, prefix) for s in sels)
            out.append(f"{mapped}{{{body.strip()}}}")
            n += 1
    return "\n".join(out), n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--css", nargs="+", required=True)
    ap.add_argument("--inline-from", nargs="*", default=[], help="HF pages whose <style> blocks are added (page-specific rules such as .role-ico)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--scope", default="hf-scope")
    ap.add_argument("--prefix", default="hf-")
    ap.add_argument("--drop-selector", action="append", default=[])
    a = ap.parse_args()
    parts, total = [], 0
    for f in a.css:
        text = strip_comments(Path(f).read_text(encoding="utf-8"))
        css, n = convert(text, a.scope, a.prefix, a.drop_selector)
        parts.append(f"/* from {Path(f).name} */\n{css}")
        total += n
    for f in a.inline_from:
        html = Path(f).read_text(encoding="utf-8")
        blocks_ = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
        if blocks_:
            css, n = convert(strip_comments("\n".join(blocks_)), a.scope, a.prefix, a.drop_selector)
            parts.append(f"/* from the <style> of {Path(f).name} */\n{css}")
            total += n
    head = ("/* GENERATED by check-hf-fidelity/scripts/port_hf_css.py from the high-fidelity mock-up stylesheets. Do not edit by hand: run the script again.\n"
            f"   Scope class .{a.scope}; every class carries the prefix {a.prefix}. */\n")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(head + "\n".join(parts) + "\n", encoding="utf-8", newline="\n")
    print(f"WROTE {a.out}: {total} rules from {len(a.css)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
