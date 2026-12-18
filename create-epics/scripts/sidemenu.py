"""sidemenu.py - adds a left-hand navigation menu to a finished HTML page of an epic or a story set.

Rule of the project skills: every HTML page that a skill writes has a left menu (sticky on a wide screen, a Menu button on a phone).

Usage (inside a renderer, after the page text is built):
    from sidemenu import add_side_menu
    page = add_side_menu(page)

The page must have the renderer's usual shape:  ...</header><div class='wrap'> ... </div></body></html>
Menu entries: every <h2>; every <h4> that starts with "Section " (epics); every <h3> as a second level.
Headings that have no id get one. If the page has fewer than 4 entries nothing is changed.
"""
import html
import re

CSS = """
.layout{display:grid;grid-template-columns:300px minmax(0,1fr);align-items:start}
nav.side{position:sticky;top:0;max-height:100vh;overflow:auto;background:#fff;border-right:1px solid #cfdede;padding:14px 10px 40px;font-size:13px}
nav.side ul{list-style:none;margin:0;padding:0}nav.side ul ul{margin:2px 0 6px 12px;border-left:2px solid #cfdede}
nav.side a{display:block;color:#1c2b2b;text-decoration:none;padding:3px 8px;border-radius:4px}nav.side a:hover{background:#eef6f6}
nav.side a.on{background:var(--teal);color:#fff}nav.side .t{font-weight:700;color:var(--teal);padding:2px 8px 8px}
.layout nav.toc{display:none}.menubtn{display:none}
@media(max-width:900px){.layout{display:block}nav.side{display:none;position:fixed;inset:0 25% 0 0;z-index:20;box-shadow:4px 0 16px #0004}
nav.side.open{display:block}.menubtn{display:block;position:fixed;right:12px;bottom:12px;z-index:30;background:var(--teal);color:#fff;border:0;border-radius:20px;padding:10px 16px}}
@media print{nav.side,.menubtn{display:none}.layout{display:block}}
"""

JS = """<button class='menubtn' onclick="document.querySelector('nav.side').classList.toggle('open')">Menu</button>
<script>(function(){var nav=document.querySelector('nav.side');if(!nav)return;var links=[].slice.call(nav.querySelectorAll('a'));
var heads=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1));});
function spy(){var y=window.scrollY+80,cur=0;heads.forEach(function(h,i){if(h&&h.getBoundingClientRect().top+window.scrollY<=y)cur=i;});
links.forEach(function(a,i){a.classList.toggle('on',i===cur);});var on=links[cur];if(on){var r=on.getBoundingClientRect(),n=nav.getBoundingClientRect();if(r.top<n.top||r.bottom>n.bottom)nav.scrollTop+=r.top-n.top-60;}}
window.addEventListener('scroll',spy,{passive:true});spy();links.forEach(function(a){a.addEventListener('click',function(){nav.classList.remove('open');});});})();</script>"""

HEAD = re.compile(r"<(h[234])([^>]*)>(.*?)</\1>", re.S)


def add_side_menu(page: str) -> str:
    if "<nav class='side'" in page or "</header><div class='wrap'>" not in page:
        return page
    entries = []  # (level, id, text)
    counter = [0]

    def fix(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        top = tag == "h2" or (tag == "h4" and text.startswith("Section "))
        sub = tag == "h3"
        if not (top or sub):
            return m.group(0)
        idm = re.search(r"id=['\"]([^'\"]+)['\"]", attrs)
        if idm:
            hid = idm.group(1)
        else:
            counter[0] += 1
            hid = f"m{counter[0]}"
            attrs = attrs + f" id='{hid}'"
        entries.append((1 if top else 2, hid, text))
        return f"<{tag}{attrs}>{inner}</{tag}>"

    body_start = page.index("</header><div class='wrap'>")
    head, body = page[:body_start], page[body_start:]
    body = HEAD.sub(fix, body)
    if len(entries) < 4:
        return page
    menu = "<nav class='side'><div class='t'>Contents</div><ul>"
    open_sub = False
    for level, hid, text in entries:
        if level == 1:
            if open_sub:
                menu += "</ul>"
                open_sub = False
            menu = menu + ("</li>" if menu.endswith("</a>") or menu.endswith("</ul>") else "") + f"<li><a href='#{html.escape(hid)}'>{html.escape(text)}</a>"
        else:
            if not open_sub:
                menu += "<ul>"
                open_sub = True
            menu += f"<li><a href='#{html.escape(hid)}'>{html.escape(text)}</a></li>"
    if open_sub:
        menu += "</ul>"
    menu += "</li></ul></nav>"
    body = body.replace("</header><div class='wrap'>", "</header><div class='layout'>" + menu + "<div class='wrap'>", 1)
    tail = "</div></body></html>"
    i = body.rindex(tail)
    body = body[:i] + "</div></div>" + JS + "</body></html>"
    head = head.replace("</style>", CSS + "</style>", 1)
    return head + body
