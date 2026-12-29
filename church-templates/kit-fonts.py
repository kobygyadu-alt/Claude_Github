"""Make installable fonts for Photoshop from the web fonts: python3 kit-fonts.py out-folder latin-ext-folder
Needs: fonttools brotli"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
here = Path(__file__).parent; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
def make(src, axes, family, style, weight):
    f = TTFont(src); have = {a.axisTag for a in f['fvar'].axes}; f = instantiateVariableFont(f, {k: v for k, v in axes.items() if k in have}); f.flavor = None
    ps = f'{family.replace(" ", "")}-{style}'; n = f['name']; ribbi = style in ('Regular', 'Bold')
    for i in (16, 17, 21, 22, 25): n.removeNames(nameID=i)
    for i, v in {1: family if ribbi else f'{family} {style}', 2: style if ribbi else 'Regular', 3: ps, 4: f'{family} {style}', 6: ps, **({} if ribbi else {16: family, 17: style})}.items(): n.setName(v, i, 3, 1, 0x409); n.setName(v, i, 1, 0, 0)
    o = f['OS/2']; o.usWeightClass = weight; o.fsSelection = (o.fsSelection & ~0x61) | (0x20 if style == 'Bold' else 0x40); f['head'].macStyle = 1 if style == 'Bold' else 0
    if 'STAT' in f: del f['STAT']
    f.save(out / f'{ps}.ttf'); c = f.getBestCmap(); print(ps, len(c), 'characters; missing', [x for x in 'ƐɛƆɔŊŋ–—’“”@&' if ord(x) not in c])
make(here / 'fonts/pairs/FrauncesFull.woff2', dict(opsz=144, wght=650, SOFT=0, WONK=0), 'Fraunces Legon', 'SemiBold', 600)
for s, w in dict(Regular=400, Medium=500, SemiBold=600, Bold=700).items(): make(here / 'fonts/pairs/Outfit.woff2', dict(wght=w), 'Outfit', s, w)
r = TTFont(here / 'fonts/ReenieBeanie.ttf'); print(r['name'].getDebugName(6)); r.save(out / 'ReenieBeanie.ttf')
