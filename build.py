# Inline subset copies of Schibsted Grotesk and JetBrains Mono into each SVG,
# so GitHub renders the exact typography.
# Run: python build.py (requires fonttools + brotli). Reads src/*.svg, writes img/*.svg.
import base64
import glob
import io
import os
import re
from fontTools import subset
from fontTools.ttLib import TTFont

MEDIA = 'fonts'  # both fonts are SIL Open Font License
FONTS = {'SG': 'SchibstedGrotesk.woff2', 'JB': 'JetBrainsMono.woff2'}
os.makedirs('img', exist_ok=True)


def face(name, text):
    f = TTFont(os.path.join(MEDIA, FONTS[name]))
    s = subset.Subsetter(subset.Options(flavor='woff2', layout_features=['kern']))
    s.populate(text=text)
    s.subset(f)
    b = io.BytesIO()
    f.flavor = 'woff2'
    f.save(b)
    encoded = base64.b64encode(b.getvalue()).decode('ascii')
    return (
        "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) "
        "format('woff2');font-weight:100 900}" % (name, encoded)
    )


for src in sorted(glob.glob('src/*.svg')):
    with open(src, 'r', encoding='utf-8') as fh:
        svg = fh.read()
    body = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
    text = ''.join(re.findall(r'>([^<>]+)<', body)) + ' '
    text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#x27;', "'")
    used = [n for n in FONTS if f"'{n}'" in svg]
    svg = svg.replace('/*FONTS*/', ''.join(face(n, text) for n in used))
    out = os.path.join('img', os.path.basename(src))
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(svg)
    print(f'{out} {round(len(svg) / 1024)} KB')
