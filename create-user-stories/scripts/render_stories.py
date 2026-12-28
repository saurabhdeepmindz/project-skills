#!/usr/bin/env python3
"""render_stories.py - build the HTML page of a User Story set from stories.json.

Usage:
    python -I render_stories.py <stories.json> --out-dir <folder> [--brand-teal 0B5F5F] [--index-url ../index.html]

HTML only on purpose: stories change often while they are reviewed. The Word file is made later,
when the set is stable (not yet implemented in v1.0 - ask for it, see SKILL.md).

What the page contains (all built from stories.json - never edit the HTML by hand):
  1. Coverage summary    epic acceptance criteria -> stories, FRD requirements -> stories
  2. Size summary        points, share of the epic's workbook allowance, hours per story
  3. Interface contracts one register; each contract has ONE owner (a backend story) and its consumers
  4. The stories         one block each, lean template (see SKILL.md)
Colour rule: text starting with "{blue}" is a suggestion the client must still confirm.
"""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from sidemenu import add_side_menu  # left menu on every page (rule of the project skills)
import argparse
import html
import json
import re
from pathlib import Path

BLUE = "1F4FBF"
TYPE_NAME = {"FE": "Frontend", "BE": "Backend", "INT": "Integration"}
LAYERS = {
    "BE": [("J", "Jest unit (back end)", "unit-backend-jest"), ("P", "pytest API", "api-pytest")],
    "FE": [("J", "Vitest unit (front end)", "unit-frontend-vitest"), ("E", "Playwright end-to-end", "e2e-playwright")],
    "INT": [("P", "pytest API", "api-pytest"), ("E", "Playwright end-to-end", "e2e-playwright")],
}


def clean(t):
    return t[6:] if isinstance(t, str) and t.startswith("{blue}") else t


def is_blue(t):
    return isinstance(t, str) and t.startswith("{blue}")


def inline(t):
    b = is_blue(t)
    s = html.escape(str(clean(t)))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"(https?://[^\s<)]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)
    return f'<span class="blue">{s}</span>' if b else s


def ul(items, ordered=False):
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{tag}>" if items else "<p>None.</p>"


def table(headers, rows, cls=""):
    out = [f"<div style='overflow-x:auto'><table class='{cls}'><tr>" + "".join(f"<th>{inline(h)}</th>" for h in headers) + "</tr>"]
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</table></div>")
    return "".join(out)


def short(story_id):  # US-ADM01-003 -> ADM01-003
    return story_id[3:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stories_json")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--brand-teal", default="0B5F5F")
    ap.add_argument("--index-url", default="")
    ap.add_argument("--index-label", default="All stories")
    a = ap.parse_args()
    src = Path(a.stories_json)
    d = json.load(open(src, encoding="utf-8"))
    m = d["meta"]
    stories = d["stories"]
    contracts = {c["id"]: c for c in d["contracts"]}
    byid = {s["id"]: s for s in stories}
    sz = d["sizing"]
    pts = sz["points"]
    total_pts = sum(pts[s["size"]] for s in stories if s.get("size"))
    epic_hours = sz["screens"] * (sz["fe_hours_per_screen"] + sz["be_hours_per_screen"])

    def story_pts(s):
        return pts[s["size"]] if s.get("size") else 0

    def story_hours(s):
        return round(epic_hours * story_pts(s) / total_pts, 1) if total_pts else 0

    # counterpart stories through contracts
    def counterparts(s):
        out = set()
        for c in s.get("owns", []):
            out.update(x["id"] for x in stories if c in x.get("uses", []))
        for c in s.get("uses", []):
            out.add(contracts[c]["owner"])
        out.discard(s["id"])
        return sorted(out)

    H = []
    ap_ = H.append
    teal = a.brand_teal
    ap_("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>")
    ap_(f"<title>{html.escape(m['title'])}</title><style>")
    ap_(f""":root{{--teal:#{teal};--bg:#f6f8f8;--ink:#1c2b2b;--blue:#{BLUE};--line:#cfdede}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.55 'Segoe UI',Calibri,Arial,sans-serif;color:var(--ink);background:var(--bg)}}
header.top{{background:var(--teal);color:#fff;padding:22px 24px}}header.top h1{{margin:0 0 4px;font-size:26px}}header.top p{{margin:0;opacity:.9}}
.wrap{{max-width:1150px;margin:0 auto;padding:18px 16px 60px}}
nav.toc{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:14px 0;font-size:13px}}
nav.toc a{{display:inline-block;margin:2px 10px 2px 0;color:var(--teal);text-decoration:none}}
h2{{color:var(--teal);border-bottom:2px solid var(--teal);padding-bottom:4px;margin-top:36px}}
h3{{color:var(--teal);margin:30px 0 4px}}h4{{margin:16px 0 4px;color:var(--teal);font-size:15px}}
table{{border-collapse:collapse;width:100%;background:#fff;margin:8px 0;font-size:13.5px}}
th{{background:var(--teal);color:#fff;text-align:left;padding:6px 8px}}td{{border:1px solid var(--line);padding:5px 8px;vertical-align:top}}
.blue{{color:var(--blue)}}code{{background:#eef3f3;padding:1px 4px;border-radius:3px;font-size:12.5px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 16px 14px;margin:14px 0}}
.tag{{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;font-weight:600;margin-right:6px;background:#e6f2f2;color:var(--teal)}}
.tag.fe{{background:#e8eefc;color:#1F4FBF}}.tag.be{{background:#e7f5e7;color:#2a6b2a}}.tag.int{{background:#fdf0dc;color:#8a5a00}}.tag.warn{{background:#fff1c9;color:#7a5a00}}
.join{{background:#fff8e1;border:1px solid #ecd58a;border-radius:6px;padding:8px 12px;margin:8px 0;font-size:13.5px}}
figure{{margin:10px 0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px;text-align:center}}figure img{{max-width:100%;max-height:520px;border:1px solid var(--line)}}
figcaption{{font-size:12.5px;color:#445;margin-top:4px;text-align:left}}.note{{color:#445;font-size:13px}}
.btn{{display:inline-block;background:#fff;color:var(--teal);padding:6px 12px;border-radius:6px;text-decoration:none;font-weight:600;margin-right:8px;margin-top:10px}}
.ok{{color:#2a6b2a;font-weight:600}}
</style></head><body>""")
    ap_(f"<header class='top'><div class='wrap' style='padding:0 16px'><h1>{html.escape(m['title'])}</h1><p>{html.escape(m['subtitle'])}</p>")
    if a.index_url:
        ap_(f"<a class='btn' href='{html.escape(a.index_url)}'>{html.escape(a.index_label)}</a>")
    ap_("</div></header><div class='wrap'>")
    ap_(f"<p class='note'>{html.escape(m.get('colour_note',''))}</p>")
    ap_("<nav class='toc'><b>Contents:</b> <a href='#cov'>Coverage</a><a href='#size'>Size</a><a href='#join'>Frontend–backend join</a><a href='#contracts'>Interface contracts</a>"
        + "".join(f"<a href='#{s['id']}'>{short(s['id'])}</a>" for s in stories) + "</nav>")

    # ---------------- coverage
    ap_("<h2 id='cov'>1. Coverage summary</h2>")
    epic_ac = {}
    for s in stories:
        for ac in s["ac"]:
            epic_ac.setdefault(ac[1], []).append(s["id"])
    ap_(f"<p>Epic <b>{html.escape(m['epic_id'])}</b> · {len(stories)} stories · {len(epic_ac)} epic acceptance criteria covered · "
        f"{sum(1 for s in stories if s['type']=='FE')} Frontend, {sum(1 for s in stories if s['type']=='BE')} Backend, {sum(1 for s in stories if s['type']=='INT')} Integration.</p>")
    ap_("<h4>Epic acceptance criteria → stories</h4>")
    ap_(table(["Epic criterion", "Stories"], [[k, ", ".join(f"<a href='#{x}'>{short(x)}</a>" if False else short(x) for x in v)] for k, v in sorted(epic_ac.items())]))
    fr = {}
    for s in stories:
        for f in s["frd"]:
            fr.setdefault(clean(f), []).append(s["id"])
    ap_("<h4>FRD requirements → stories</h4>")
    ap_(table(["FRD requirement", "Stories"], [[k, ", ".join(short(x) for x in v)] for k, v in sorted(fr.items())]))

    # ---------------- size
    ap_("<h2 id='size'>2. Size</h2>")
    ap_("<ul>"
        f"<li>Relative size per story: Low = {pts['Low']} point, Medium = {pts['Medium']}, High = {pts['High']}.</li>"
        + (f"<li>Hours are the epic's allowance from the estimation workbook ({html.escape(sz['baseline'])}: {sz['screens']} screens × "
        f"(front end {sz['fe_hours_per_screen']} h + back end {sz['be_hours_per_screen']} h) = <b>{epic_hours:.1f} h</b>), shared out by points.</li>"
        if sz.get('mode', 'workbook') == 'workbook' else
        f"<li><b>No estimation has been done yet.</b> Hours use a placeholder rate ({html.escape(sz['baseline'])}: {sz['screens']} screens × "
        f"(front end {sz['fe_hours_per_screen']} h + back end {sz['be_hours_per_screen']} h) = {epic_hours:.1f} h) only to show the relative weight; they are replaced by the workbook's allowance when the estimate exists.</li>")
        + "<li>Hours are indicative until the sprint plan is agreed.</li></ul>")
    ap_(table(["Scenario", "Front end h / screen", "Back end h / screen", f"Epic total ({sz['screens']} screens)"], sz["reference"]))
    if sz.get("observation"):
        ap_(f"<p class='note'><b>Observation:</b> {inline(sz['observation'])}</p>")
    rows = []
    for s in stories:
        rows.append([short(s["id"]), TYPE_NAME[s["type"]], s["name"], s.get("size") or "—", story_pts(s) or "—", story_hours(s) or "— (Testing line)"])
    rows.append(["", "", "**Total**", "", f"**{total_pts}**", f"**{epic_hours:.1f}**"])
    ap_(table(["Story", "Type", "Name", "Size", "Points", "Allowance (h)"], rows))

    # ---------------- join rule
    ap_("<h2 id='join'>3. Frontend–backend join (who is responsible for what)</h2>")
    ap_("<div class='join'><b>One contract, one owner.</b> Every call between a screen and the server has one entry in the contract register below. "
        "The <b>backend story owns</b> the contract (path, parameters, response, errors). The <b>frontend story uses</b> it by ID and never copies it. "
        "<ul><li><b>Frontend</b> sends exactly the parameters in the contract and shows every error code in it. It checks input for the user's comfort only.</li>"
        "<li><b>Backend</b> always checks every parameter again; the screen never decides.</li>"
        "<li>If the contract has to change, the owner changes the contract first and tells every consumer story; a changed contract is a new line in its history.</li>"
        "<li><b>Contract test:</b> each contract has a pytest API test (backend) and a Playwright check through the screen (frontend). "
        "Both stories are done only when their contract tests pass. A failing contract test is a defect of the contract owner until proven otherwise.</li></ul></div>")

    # ---------------- contracts
    ap_("<h2 id='contracts'>4. Interface contract register</h2>")
    ap_(f"<p class='note'>{inline(d.get('contract_note',''))}</p>")
    for c in d["contracts"]:
        ap_(f"<div class='card' id='{c['id']}'><h4>{c['id']} · <code>{html.escape(c['method'])} {html.escape(c['path'])}</code> — {inline(c['purpose'])}</h4>")
        ap_(f"<p><b>Owner:</b> {short(c['owner'])} ({TYPE_NAME[byid[c['owner']]['type']]}) · <b>Used by:</b> "
            + (", ".join(short(x["id"]) for x in stories if c["id"] in x.get("uses", [])) or "none yet") + "</p>")
        ap_(table(["Parameter", "Type", "Required", "Rule"], c["request"]))
        ap_(f"<p><b>Response:</b> {inline(c['response'])}</p>")
        ap_(table(["Error", "When"], c["errors"]))
        if c.get("notes"):
            ap_(f"<p class='note'>{inline(c['notes'])}</p>")
        ap_("</div>")

    # ---------------- stories
    ap_("<h2>5. User stories</h2>")
    for s in stories:
        t = s["type"]
        tagc = {"FE": "fe", "BE": "be", "INT": "int"}[t]
        ap_(f"<div class='card' id='{s['id']}'><h3>{s['id']} — {inline(s['name'])}</h3>")
        ap_(f"<span class='tag {tagc}'>{TYPE_NAME[t]}</span><span class='tag'>{s['status']}</span><span class='tag'>Basis: {s['basis']}</span>"
            f"<span class='tag'>Size: {s.get('size') or '—'} ({story_pts(s) or '—'} pts · {story_hours(s) or 'Testing line'} h)</span><span class='tag'>Sprint: TBD</span>"
            + (f"<span class='tag warn'>Security: {html.escape(', '.join(sorted({c for v in s['owasp'].values() for c in v})))}</span>" if s.get("owasp") else ""))
        ap_("<h4>1. Goal</h4>" + f"<p>{inline(s['goal'])}</p>")
        ap_("<h4>2. References</h4>" + table(["Item", "Value"], [
            ["Epic · module", f"{m['epic_id']} · {m['module']}"],
            ["FRD requirements", ", ".join(s["frd"])],
            ["IA workflow", s["workflow"]],
            *([["Workflow steps covered", s["wf_steps"]]] if s.get("wf_steps") else []),
            ["Screens", ", ".join(s["screens"]) or "none (no screen)"],
            *([["Phase", s["phase"]]] if s.get("phase") else []),
            *([["Contracts of other epics", ", ".join(s["uses_external"])]] if s.get("uses_external") else []),
            *([["High-fidelity pages", "; ".join(f"{h['file']} ({', '.join(h.get('states', []))})" for h in s["hf"])]] if s.get("hf") else []),
            ["Epic acceptance criteria", ", ".join(sorted({x[1] for x in s['ac']}))],
            *([["Security (OWASP)", "; ".join(f"{k}: {', '.join(v)}" for k, v in sorted(s["owasp"].items()))]] if s.get("owasp") else []),
            *([["Security criteria", "none: " + s["sec_none"]]] if s.get("sec_none") else []),
        ]))
        for sc in s.get("pictures", []):
            sdef = d["screens"][sc]
            ap_(f"<figure><a href='{sdef['image']}' target='_blank'><img src='{sdef['image']}' alt='{html.escape(sdef['name'])}'></a>"
                f"<figcaption>{html.escape(sc)} · {html.escape(sdef['name'])}. <a href='{sdef['link']}' target='_blank' rel='noopener'>Open the live page</a></figcaption></figure>")
        ap_("<h4>3. Actor and trigger</h4>" + f"<p><b>Actor:</b> {inline(s['actor'])}<br><b>Trigger:</b> {inline(s['trigger'])}</p>")
        ap_("<h4>4. Primary flow</h4>" + ul(s["flow"], True))
        ap_("<h4>5. Alternate and exception flows</h4>" + ul(s["alt"]))
        ap_("<h4>6. State chart</h4>" + f"<p>{inline(s['states'])}</p>")
        ap_("<h4>7. Fields</h4>" + (table(["Field", "Type", "Source"], s["fields"]) if s.get("fields") else "<p>No fields (no screen or data shown).</p>"))
        ap_("<h4>8. Frontend–backend join</h4>")
        owns = [f"<a href='#{c}'>{c}</a>" for c in s.get("owns", [])]
        uses = [f"<a href='#{c}'>{c}</a>" for c in s.get("uses", [])]
        cp = counterparts(s)
        ap_(f"<div class='join'>Owns contracts: {', '.join(owns) or 'none'} · Uses contracts: {', '.join(uses) or 'none'} · "
            f"Counterpart stories: {', '.join(short(x) for x in cp) or 'none'}." + (f" {inline(s['join_note'])}" if s.get("join_note") else "") + "</div>")
        ap_("<h4>9. Database entities</h4>" + ul(s["entities"]))
        ap_("<h4>10. Business rules</h4>" + ul([("{blue}" if is_blue(x) else "") + f"**BR-{short(s['id'])}-{i+1:02d}:** {clean(x)}" for i, x in enumerate(s["rules"])]))
        ap_("<h4>11. Validations</h4>" + (table(["Field", "Rule", "Message / outcome"], s["vals"]) if s.get("vals") else "<p>None.</p>"))
        ap_("<h4>12. Integrations</h4>" + ul(s["integ"]))
        ap_("<h4>13. Algorithm outline (plain English; the LLD turns it into methods)</h4>" + (ul(s["algo"], True) if s.get("algo") else "<p>N/A — UI-only story; the flow in section 4 is the outline.</p>"))
        ap_("<h4>14. Error handling</h4>" + (table(["Error", "Condition", "Behaviour"], s["errors"]) if s.get("errors") else "<p>None beyond the contract errors.</p>"))
        ow = s.get("owasp", {})
        ac_rows = [[a[0], a[1] + (f" (OWASP {', '.join(ow[a[1]])})" if a[1] in ow else ""), a[2]] for a in s["ac"]]
        ap_("<h4>15. Acceptance criteria</h4>" + table(["Story criterion", "Epic criterion", "Given / When / Then"], ac_rows))
        # tests
        trows = []
        n = {k[0]: 0 for k in LAYERS[t]}
        n["S"] = 0
        for ac in s["ac"]:
            if str(clean(ac[1])).startswith("AC-SEC-"):
                # security criterion: one security test (API for Backend / Integration, browser for Frontend), run by the security suite
                n["S"] += 1
                label = "Security test (Playwright)" if t == "FE" else "Security test (pytest API)"
                codes = ", ".join(ow.get(ac[1], [])) or "OWASP code missing"
                trows.append([clean(ac[0]), f"{label} · OWASP {codes}", f"TC-{short(s['id'])}-S{n['S']:02d}", "planned", "docs/releases/R<n>/sprints/S<nn>/test-results/security/"])
                continue
            for code, label, folder in LAYERS[t]:
                n[code] += 1
                trows.append([clean(ac[0]), label, f"TC-{short(s['id'])}-{code}{n[code]:02d}", "planned", f"docs/releases/R<n>/sprints/S<nn>/test-results/{folder}/"])
        for cid in s.get("owns", []) + s.get("uses", []):
            code = "P" if cid in s.get("owns", []) else "E"
            label = "pytest contract test" if code == "P" else "Playwright contract check"
            trows.append([cid, label, f"TC-{short(s['id'])}-C{cid[-2:]}", "planned", f"docs/releases/R<n>/sprints/S<nn>/test-results/{'api-pytest' if code=='P' else 'e2e-playwright'}/"])
        ap_("<h4>16. Test plan (test first — TDD)</h4>" + table(["Criterion / contract", "Layer", "Test case ID", "Status", "Result folder"], trows))
        ap_("<h4>17. Trace block (RTM)</h4>" + table(["FRD", "Epic", "Story", "Workflow", "Screen", "Acceptance criteria", "LLD file", "Sub-task", "Test result"], [[
            ", ".join(s["frd"]), m["epic_id"], s["id"], s["workflow"], ", ".join(s["screens"]) or "—",
            ", ".join(clean(x[0]) for x in s["ac"]), "(LLD step)", "(sub-task step)", "(after test run)"]]))
        ap_("<h4>18. Indicative class or component (from the epic, section 9c; the LLD fixes the final name)</h4>" + f"<p>{inline(s['cls'])}</p>")
        ap_("<h4>19. Revision history</h4><p>" + html.escape(m.get('revision', 'v0.1 — first draft')) + "</p></div>")

    ap_("</div></body></html>")
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    f = out / (m["file_stem"] + ".html")
    f.write_text(add_side_menu("\n".join(H)), encoding="utf-8")
    print("WROTE", f)


if __name__ == "__main__":
    main()
