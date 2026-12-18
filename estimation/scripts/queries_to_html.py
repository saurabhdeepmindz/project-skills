"""Builds a standalone "Open questions" web page from the queries tracker — the layout used for the online RTM page:
search box, multi-select filters (Module, Priority, Status, To be answered by), counts, "Technical:" line shown in grey, Excel download link.

Usage: python3 queries_to_html.py <queries.xlsx> <out.html> [--sheet "Open questions"] [--title "..."] [--xlsx-link file.xlsx]
                                  [--filters "Module,Priority,Status,To be answered by"]
Columns are copied as written (any header layout; the header row is the first row with "#" and "Question").
The filter state is kept in the page address (#q=...&Module=...), so a filtered view can be bookmarked or sent.
"""
import sys, json, html, argparse, os
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_queries import find_header

ap = argparse.ArgumentParser(); ap.add_argument('xlsx'); ap.add_argument('out'); ap.add_argument('--sheet', default=None)
ap.add_argument('--title', default='Open questions'); ap.add_argument('--xlsx-link', default=None)
ap.add_argument('--filters', default="Module,Priority,Status,To be answered by"); ap.add_argument('--sub', default='')
a = ap.parse_args()
wb = openpyxl.load_workbook(a.xlsx, data_only=True)
ws = wb[a.sheet] if a.sheet else next((w for w in wb if 'question' in w.title.lower() or 'quer' in w.title.lower()), wb.active)
hr, hdr = find_header(ws)
cols = [str(h) for h in hdr if h]
idx = [i for i, h in enumerate(hdr) if h]
rows = []
for r in range(hr + 1, ws.max_row + 1):
    v = [ws.cell(r, i + 1).value for i in idx]
    if any(x not in (None, '') for x in v): rows.append(['' if x is None else str(x) for x in v])
filters = [f.strip() for f in a.filters.split(',') if f.strip() in cols]
data = json.dumps({'cols': cols, 'rows': rows, 'filters': filters}, ensure_ascii=False).replace('</', '<\\/')
esc = html.escape
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(a.title)}</title><style>
:root{{--navy:#0B2A4A;--ink:#1d2733;--mute:#5b6878;--line:#d9e0e8;--bg:#f6f8fb}}
*{{box-sizing:border-box}} body{{margin:0;font:14px/1.45 "Segoe UI",Arial,sans-serif;color:var(--ink);background:#fff}}
main{{max-width:1500px;margin:0 auto;padding:20px 16px}} h1{{font-size:20px;color:var(--navy);margin:0 0 6px}} .sub{{color:var(--mute);margin:0 0 14px}}
.bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}} input[type=search]{{flex:1 1 240px;min-width:0;padding:8px 10px;border:1px solid var(--line);border-radius:6px;font:inherit}}
details.f{{position:relative}} details.f summary{{list-style:none;cursor:pointer;padding:7px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);white-space:nowrap}}
details.f[open] .menu{{display:block}} .menu{{display:none;position:absolute;z-index:5;top:110%;left:0;background:#fff;border:1px solid var(--line);border-radius:8px;padding:8px;max-height:320px;overflow:auto;min-width:260px;box-shadow:0 6px 18px rgba(0,0,0,.08)}}
.menu label{{display:flex;gap:6px;padding:3px 2px;white-space:normal}} .menu .act{{display:flex;gap:10px;margin-bottom:6px}} .menu button,.btn{{font:inherit;font-size:12px;border:1px solid var(--line);background:#fff;border-radius:5px;padding:4px 8px;cursor:pointer}}
.count{{color:var(--mute);margin:4px 0 10px}} .wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:13px}} th{{background:var(--navy);color:#fff;text-align:left;padding:8px;position:sticky;top:0}}
td{{border-top:1px solid var(--line);padding:8px;vertical-align:top;min-width:90px}} td.wide{{min-width:340px}} .tech{{display:block;color:var(--mute);font-size:12px;margin-top:4px}}
.pill{{display:inline-block;padding:2px 8px;border-radius:10px;background:#eef2f7;white-space:normal}} .pill.open{{background:#fde8e8}} .pill.ans{{background:#e6f4ea}}
a.dl{{color:var(--navy)}} #flt{{display:flex;flex-wrap:wrap;gap:8px}}
</style></head><body><main>
<h1>{esc(a.title)}</h1><p class="sub">{esc(a.sub)}{((' · ' if a.sub else '') + '<a class="dl" href="' + esc(a.xlsx_link) + '" download>Download the Excel tracker</a>') if a.xlsx_link else ''}</p>
<div class="bar"><input type="search" id="q" placeholder="Search questions…" aria-label="Search"><span id="flt"></span>
<button class="btn" id="clr">Clear filters</button><button class="btn" id="cp">Copy link to this view</button></div>
<div class="count" id="cnt"></div><div class="wrap"><table><thead id="th"></thead><tbody id="tb"></tbody></table></div>
<script id="data" type="application/json">{data}</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent),C=D.cols,ci=n=>C.indexOf(n);
const WIDE=['Question','Why it matters','Assumed until answered · needed by'];const sel={{}};
function esc(s){{return String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]))}}
function fromHash(){{const h=new URLSearchParams(location.hash.slice(1));document.getElementById('q').value=h.get('q')||'';
 D.filters.forEach(f=>{{sel[f]=h.has(f)?new Set(h.get(f).split('|')):null}});}}
function toHash(){{const h=new URLSearchParams();const q=document.getElementById('q').value;if(q)h.set('q',q);
 D.filters.forEach(f=>{{if(sel[f])h.set(f,[...sel[f]].join('|'))}});history.replaceState(null,'','#'+h.toString());}}
function build(){{const box=document.getElementById('flt');box.innerHTML='';
 D.filters.forEach(f=>{{const i=ci(f),vals=[...new Set(D.rows.map(r=>r[i]))].sort();const d=document.createElement('details');d.className='f';
  const n=sel[f]?sel[f].size:vals.length;d.innerHTML=`<summary>${{esc(f)}} (${{n}}/${{vals.length}})</summary><div class="menu"><div class="act"><button data-a="all">All</button><button data-a="none">None</button></div>`+
  vals.map(v=>`<label><input type="checkbox" value="${{esc(v)}}" ${{!sel[f]||sel[f].has(v)?'checked':''}}> ${{esc(v||'(blank)')}} <span style="color:#5b6878">(${{D.rows.filter(r=>r[i]===v).length}})</span></label>`).join('')+'</div>';
  d.querySelector('.menu').addEventListener('change',()=>{{const on=[...d.querySelectorAll('input:checked')].map(x=>x.value);sel[f]=on.length===vals.length?null:new Set(on);render();}});
  d.querySelectorAll('[data-a]').forEach(b=>b.onclick=e=>{{e.preventDefault();sel[f]=b.dataset.a==='all'?null:new Set();build();render();}});box.appendChild(d);}});}}
function cell(name,v){{if(name==='Question'||name==='Query'){{const k=v.indexOf('Technical:');return k<0?esc(v).replace(/\\n/g,'<br>'):esc(v.slice(0,k)).replace(/\\n/g,'<br>')+'<span class="tech">'+esc(v.slice(k))+'</span>';}}
 if(name==='Status'){{const l=v.toLowerCase();return `<span class="pill ${{l.startsWith('open')?'open':(l.startsWith('answ')?'ans':'')}}">${{esc(v)}}</span>`;}}return esc(v).replace(/\\n/g,'<br>');}}
function render(){{const q=document.getElementById('q').value.toLowerCase();
 const rs=D.rows.filter(r=>(!q||r.join(' ').toLowerCase().includes(q))&&D.filters.every(f=>!sel[f]||sel[f].has(r[ci(f)])));
 document.getElementById('th').innerHTML='<tr>'+C.map(c=>`<th>${{esc(c)}}</th>`).join('')+'</tr>';
 document.getElementById('tb').innerHTML=rs.map(r=>'<tr>'+r.map((v,i)=>`<td class="${{WIDE.includes(C[i])?'wide':''}}">${{cell(C[i],v)}}</td>`).join('')+'</tr>').join('');
 const si=ci('Status'),open=si<0?rs.length:rs.filter(r=>r[si].toLowerCase().startsWith('open')).length;
 document.getElementById('cnt').textContent=`${{rs.length}} of ${{D.rows.length}} questions shown · ${{open}} open`;
 document.querySelectorAll('details.f summary').forEach((s,k)=>{{const f=D.filters[k],n=[...new Set(D.rows.map(r=>r[ci(f)]))].length;s.textContent=`${{f}} (${{sel[f]?sel[f].size:n}}/${{n}})`}});toHash();}}
document.getElementById('q').oninput=render;document.getElementById('clr').onclick=()=>{{document.getElementById('q').value='';D.filters.forEach(f=>sel[f]=null);build();render();}};
document.getElementById('cp').onclick=()=>{{navigator.clipboard&&navigator.clipboard.writeText(location.href);}};
fromHash();build();render();
</script></main></body></html>'''
open(a.out, 'w', encoding='utf-8').write(page)
print('saved', a.out, '|', len(rows), 'questions |', 'filters', filters)
