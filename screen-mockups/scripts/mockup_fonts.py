"""mockup_fonts.py - the web fonts bundled with the skill (SIL OFL, licences beside them), copied next to the pages
so they work offline."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_SRC = os.path.normpath(os.path.join(HERE, '..', 'assets', 'fonts'))

LATIN = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,'
         'U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
LATIN_EXT = ('U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,'
             'U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF')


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


