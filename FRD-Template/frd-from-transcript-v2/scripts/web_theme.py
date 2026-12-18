"""
web_theme.py - the look of the web pages (v1.13).

Two themes, chosen per project in the master (`meta.web_theme`, default "warm"; set it with
`render_site.py --theme warm|classic`, which saves it in the master):

    warm     warm paper background, Inter for text, Source Serif 4 for headings, JetBrains Mono for
             file names and references, a terracotta accent, white rounded cards, small spaced capital
             labels. The FRD html keeps its navy / blue / teal colour convention (it must read like the
             Word file) - only its fonts and top bar change.
    classic  the v1.12 look (navy, Arial / Inter), no font files.

The fonts are bundled with the skill (assets/fonts, SIL Open Font License 1.1 - free to embed and
redistribute; the licence files travel with them) and copied next to the pages into a `fonts/`
folder, so the pages need no internet connection. Every renderer calls `copy_fonts(out_dir)` and
puts `head_css(m, prefix)` into its <style>.
"""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_SRC = os.path.normpath(os.path.join(HERE, '..', 'assets', 'fonts'))

LATIN = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,'
         'U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
LATIN_EXT = ('U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,'
             'U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF')

SERIF = '"Source Serif 4",Georgia,"Times New Roman",serif'
SANS = 'Inter,"Segoe UI",system-ui,-apple-system,Arial,sans-serif'
MONO = '"JetBrains Mono",Consolas,"Courier New",monospace'

# colour tokens of the warm theme
WARM = {'ink': '#191919', 'ink2': '#33322E', 'paper': '#FAF9F5', 'paper2': '#F0EEE6', 'paper3': '#E8E6DC',
        'surface': '#FFFFFF', 'accent': '#D97757', 'accent_deep': '#B85F3E', 'accent_soft': '#FBEDE7',
        'accent_ink': '#A04E2F', 'border': '#E4E1D8', 'border_strong': '#CFCBBD', 'muted': '#6E6C64', 'muted2': '#98958B'}

ROOT = (':root{--ink:#191919;--ink-2:#33322E;--paper:#FAF9F5;--paper-2:#F0EEE6;--paper-3:#E8E6DC;--surface:#fff;'
        '--accent:#D97757;--accent-deep:#B85F3E;--accent-soft:#FBEDE7;--accent-ink:#A04E2F;--border:#E4E1D8;'
        '--border-strong:#CFCBBD;--muted:#6E6C64;--muted-2:#98958B}')


def theme(m):
    return ((m.meta.get('web_theme') if m else None) or 'warm').lower()


def font_faces(prefix='fonts/'):
    p = prefix if prefix.endswith('/') or not prefix else prefix + '/'
    out = []
    for fam, stem, styles in (('Inter', 'inter', ('normal', 'italic')), ('Source Serif 4', 'source-serif-4', ('normal', 'italic'))):
        for style in styles:
            for sub, rng in (('latin', LATIN), ('latin-ext', LATIN_EXT)):
                out.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-display:swap;font-weight:200 900;"
                           f"src:url({p}{stem}-{sub}-wght-{style}.woff2) format('woff2');unicode-range:{rng}}}")
    out.append(f"@font-face{{font-family:'JetBrains Mono';font-style:normal;font-display:swap;font-weight:400;"
               f"src:url({p}jetbrains-mono-latin-400-normal.woff2) format('woff2');unicode-range:{LATIN}}}")
    return ''.join(out)


def copy_fonts(out_dir):
    """Copy the bundled fonts (and their licences) into <out_dir>/fonts. Returns the folder, or None."""
    if not os.path.isdir(FONT_SRC): return None
    dst = os.path.join(out_dir, 'fonts')
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(FONT_SRC):
        s, d = os.path.join(FONT_SRC, f), os.path.join(dst, f)
        if not os.path.exists(d) or os.path.getsize(d) != os.path.getsize(s): shutil.copyfile(s, d)
    return dst


# ---------------------------------------------------------------- per page type (appended after the classic CSS)
SITE = """body{font-family:%(sans)s;background:var(--paper);color:var(--ink)}
aside{width:330px;background:var(--surface);border-right:1px solid var(--border);font-size:14px}
aside .brand{padding:22px 20px 18px;border-bottom:1px solid var(--border)}
aside .brand .org{display:flex;align-items:center;gap:10px;margin-bottom:14px}
aside .brand .logo{width:34px;height:34px;border-radius:7px;background:var(--accent);color:#fff;display:flex;align-items:center;
  justify-content:center;font:700 18px %(serif)s;flex:none}
aside .brand .org b{display:block;font-size:15px;color:var(--ink)}aside .brand .org small{color:var(--muted);font-size:12.5px}
aside .brand a{font:600 21px/1.2 %(serif)s;color:var(--ink);margin-bottom:6px}
aside .brand span{color:var(--muted);font-size:13px}
.grp{border-bottom:0}
.grp>button{padding:22px 16px 8px 20px;font-size:13px;letter-spacing:.14em;color:var(--ink-2);font-weight:700}
.grp>button::after{width:9px;height:9px;border-width:0 2.4px 2.4px 0;color:var(--ink-2)}
li .tw{color:var(--ink-2);opacity:1}li .tw:hover{background:var(--paper-2)}
li>div{align-items:center}
li a{padding:7px 14px 7px 20px;color:var(--ink);border-left:3px solid transparent;font-size:14.5px;font-weight:500}
li a .s{display:block;font:400 11.5px/1.5 %(mono)s;color:var(--muted);margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
li a:hover{background:var(--paper)}
li a.on{background:var(--accent-soft);border-left-color:var(--accent);color:var(--accent-ink);font-weight:600}
li a.on .s{color:var(--accent-deep)}
li ul a{padding-left:34px;font-size:14px;font-weight:400;color:var(--ink-2)}
li .tw{color:var(--muted-2)}
.top{background:var(--surface);border-bottom:1px solid var(--border)}.top b,.top button{color:var(--ink)}
iframe{background:var(--paper)}"""

HOME = """body{font-family:%(sans)s;background:var(--paper);color:var(--ink);line-height:1.55}
.wrap{padding:44px 56px 64px;max-width:1240px}
.kicker{display:flex;align-items:center;gap:16px;font-size:12.5px;letter-spacing:.18em;color:var(--accent-ink);font-weight:600}
.kicker::before{content:'';width:56px;height:1px;background:var(--accent)}
h1{font:600 42px/1.15 %(serif)s;color:var(--ink);margin:18px 0 14px;max-width:900px}
p.lead{font-size:16px;color:var(--ink-2);max-width:980px}
h2{font:600 24px/1.25 %(serif)s;color:var(--ink);margin:40px 0 6px}
.open{display:flex;align-items:center;justify-content:space-between;gap:20px;background:var(--surface);border:1px solid var(--border);
  border-radius:14px;padding:20px 24px;margin:18px 0}
.open code{font:500 14px %(mono)s;color:var(--accent-ink)}.open p{margin:6px 0 0;color:var(--muted);font-size:14px}
.btn{display:inline-flex;align-items:center;gap:12px;background:var(--accent);color:#fff!important;border-radius:10px;padding:12px 22px;
  font-weight:600;font-size:15px;text-decoration:none;box-shadow:0 0 0 6px var(--accent-soft);white-space:nowrap}.btn:hover{background:var(--accent-deep)}
a.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:14px}
a.card:hover{border-color:var(--accent);box-shadow:0 2px 10px rgba(185,95,62,.12)}
.thumb{background:var(--paper);border:1px solid var(--border)}
a.card b{color:var(--ink);font-weight:600}a.card span{font:400 12px %(mono)s;color:var(--muted)}
a{color:var(--accent-ink)}ul.cols li{margin:4px 0}
@media (max-width:640px){.wrap{padding:20px 16px}h1{font-size:30px}.open{flex-direction:column;align-items:flex-start}}"""

PAGES = """body{font-family:%(sans)s;background:var(--paper);color:var(--ink)}
header{background:var(--surface);border-bottom:1px solid var(--border)}
h1{font:600 30px/1.2 %(serif)s;color:var(--ink)}h2{font:600 21px/1.3 %(serif)s;color:var(--ink)}
.sub{color:var(--ink-2)}.meta td:first-child{color:var(--muted);font-size:12px;letter-spacing:.12em;text-transform:uppercase}
button{background:var(--surface);border:1px solid var(--border-strong);color:var(--ink);border-radius:9px}
button:hover{border-color:var(--accent);color:var(--accent-ink)}
.view{border:1px solid var(--border);border-radius:14px}
.full{border:1px solid var(--accent);color:#fff;background:var(--accent);border-radius:9px;box-shadow:0 0 0 4px var(--accent-soft)}
.full:hover{background:var(--accent-deep);border-color:var(--accent-deep)}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px}.card .thumb{background:var(--paper)}
.card b{color:var(--ink)}a{color:var(--accent-ink)}"""

WORKFLOWS = """body{font-family:%(sans)s;background:var(--paper);color:var(--ink);font-size:10.5pt}
nav{background:var(--surface);border-right:1px solid var(--border);font-size:9.5pt}
nav .brand{font:600 15px %(serif)s;color:var(--ink)}nav .sub{color:var(--muted)}
nav a{color:var(--ink)}nav a:hover{color:var(--accent-ink)}nav .grp{color:var(--muted);letter-spacing:.16em}
.kicker{color:var(--accent-ink);letter-spacing:.18em}
h1{font:600 30px/1.2 %(serif)s;color:var(--ink)}h2{font:600 20px/1.3 %(serif)s;color:var(--ink);border-top:1px solid var(--border)}
h3{font:600 15px %(serif)s;color:var(--ink)}
.ind{background:var(--surface);border-left:3px solid var(--accent)}
th{background:var(--ink-2);border:1px solid var(--border-strong)}td{border:1px solid var(--border-strong);background:var(--surface)}
.card{border:1px solid var(--border);border-radius:14px}.grid4 div,.map .col{background:var(--paper-2)}
.svgwrap{border:1px solid var(--border);border-radius:12px}
.full{border:1px solid var(--accent);color:#fff;background:var(--accent);box-shadow:0 0 0 4px var(--accent-soft)}
.full:hover{background:var(--accent-deep)}a{color:var(--accent-ink)}.foot{border-top:1px solid var(--border)}"""

FRD = """body{font-family:%(sans)s;font-size:12pt;line-height:1.55}
.bar{background:#fff;border-bottom:1px solid #E4E1D8;font-size:11pt;padding:10px 28px}.bar b{font:600 12.5pt %(serif)s}
.wrap{max-width:1360px}main{max-width:900px}
.cover .t,h1,h2,h3{font-family:%(serif)s}.cover .t{font-weight:600;font-size:32pt}.cover .s{font-size:21pt}.cover .m{font-size:12.5pt}
h1{font-size:20pt}h2{font-size:15.5pt}h3{font-size:13pt}
nav.toc{font-size:11pt;width:310px}nav.toc a{padding:4px 0}
table{font-size:10.5pt}th,td{padding:6px 8px}p.ex,p.trail{font-size:11pt}p.src,figcaption{font-size:10.5pt}p.fr .rev{font-size:10pt}
.embedded main{max-width:980px}"""


def head_css(m, kind, font_prefix='fonts/'):
    """Extra CSS for one page type ('site', 'home', 'pages', 'workflows', 'frd'); empty for the classic theme."""
    if theme(m) != 'warm': return ''
    body = {'site': SITE, 'home': HOME, 'pages': PAGES, 'workflows': WORKFLOWS, 'frd': FRD}[kind] % {'sans': SANS, 'serif': SERIF, 'mono': MONO}
    root = '' if kind == 'frd' else ROOT
    return font_faces(font_prefix) + root + body
