"""Draws the custom BIBLE STUDY and PRAYER MEETING lettering from Oswald Bold outlines -> assets/lettering.json
Needs: pip install fonttools shapely"""
import json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, box
from shapely.affinity import scale, translate
from shapely.ops import unary_union

here = Path(__file__).parent
font = instantiateVariableFont(TTFont(here / "fonts/Oswald.ttf"), {"wght": 700})
glyphs, cmap = font.getGlyphSet(), font.getBestCmap()

def outline(ch):
    pen = DecomposingRecordingPen(glyphs); glyphs[cmap[ord(ch)]].draw(pen)
    rings, cur = [], []
    for op, a in pen.value:
        if op == "moveTo": cur = [a[0]]
        elif op == "lineTo": cur.append(a[0])
        elif op == "qCurveTo":
            pts = [cur[-1], *a]; p0 = pts[0]
            for i in range(1, len(pts) - 1):
                c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i+1][0]) / 2, (c[1] + pts[i+1][1]) / 2)
                cur += [((1-t)**2*p0[0]+2*t*(1-t)*c[0]+t*t*e[0], (1-t)**2*p0[1]+2*t*(1-t)*c[1]+t*t*e[1]) for t in [k/14 for k in range(1, 15)]]; p0 = e
        elif op in ("closePath", "endPath"): rings.append(Polygon(cur))
    shape = Polygon()
    for r in sorted(rings, key=lambda r: -r.area): shape = shape.symmetric_difference(r.buffer(0))
    b = shape.bounds
    return translate(shape, -b[0], 0)          # left edge at 0, baseline at 0

cap = outline("I").bounds[3]
def cut(shape, corner, dx, dy):
    """Slice a corner off at an angle: corner is 'tr', 'br', 'tl' or 'bl'."""
    x0, y0, x1, y1 = shape.bounds
    X, Y = (x1 if "r" in corner else x0), (y1 if "t" in corner else y0)
    sx, sy = (-1 if "r" in corner else 1), (-1 if "t" in corner else 1)
    return shape.difference(Polygon([(X - sx, Y - sy), (X + sx * dx, Y - sy), (X - sx, Y + sy * dy)]))

def letter(ch):
    g = outline(ch)
    if ch == "I":                              # a bookmark ribbon with a swallow-tail end
        w = g.bounds[2]; g = Polygon([(0, cap), (w, cap), (w, -98), (w / 2, -28), (0, -98)])
    if ch == "E": g = cut(cut(g, "tr", 46, 150), "br", 46, 150)
    if ch == "L": g = cut(g, "br", 46, 150)
    if ch == "T": g = cut(g, "tr", 46, 150)
    return g

def line(word, gap, joins=()):
    out, x = [], 0
    for i, ch in enumerate(word):
        g = letter(ch) if word[i:i+2] not in joins else outline(ch)
        out.append(translate(g, x, 0)); nx = x + g.bounds[2] + gap
        if word[i:i+2] == "LE" and joins: out.append(box(x + g.bounds[2] - 5, 0, nx + 5, 121))   # shared foot
        x = nx
    return out

def fit(shapes, w, h, x=0, y=0, only=None):
    """Scale capitals to w x h with the top-left corner at x, y (y points down)."""
    ref = unary_union(only or shapes).bounds; sx, sy = w / (ref[2] - ref[0]), h / cap
    return [translate(scale(s, sx, -sy, origin=(0, 0)), x - ref[0] * sx, y + h) for s in shapes]

def path(shape):
    d = ""
    for p in getattr(shape, "geoms", [shape]):
        for r in [p.exterior, *p.interiors]: d += "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in r.coords[:-1]) + "Z"
    return d

def pack(b, s, **k): return dict(k, ribbon=path(b[1]), main=path(unary_union([g for i, g in enumerate(b) if i != 1] + s)))
H, G = 410, 62
block = pack(fit(line("BIBLE", 44, ("LE",)), 1000, H), fit(line("STUDY", 30), 1000, H, y=H + G), w=1000, h=2 * H + G)
# Split version: the L|E gap and the D|Y gap share one vertical line
b, s = line("BIBLE", 44), line("STUDY", 30); half = 22
b2 = fit(b, 760, H, only=b[:4]); s2 = fit(s, 760, H, y=H + G, only=s[:4])
left = pack(b2[:4], s2[:4]); right = path(unary_union([b2[4], s2[4]]))
seam = [(b2[3].bounds[2] + b2[4].bounds[0]) / 2, (s2[3].bounds[2] + s2[4].bounds[0]) / 2]
# PRAYER MEETING: the I in MEETING is a lit candle
def candle():
    w = outline("I").bounds[2]; stick = box(0, 0, w, cap * .47)
    # teardrop: round at the base, drawn up to a point
    import math
    ring = [math.pi * q / 40 for q in range(81)]
    side = [(w * (.5 + .62 * math.sin(a) * math.sin(a / 2) ** 1.5), cap * (.52 + .54 * (1 + math.cos(a)) / 2)) for a in ring]
    return stick, Polygon(side).buffer(0)
stick, flame = candle()
def meeting(word):
    out, x, lit = [], 0, None
    for ch in word:
        g = stick if ch == "I" else letter(ch)
        if ch == "I": lit = translate(flame, x, 0)
        out.append(translate(g, x, 0)); x += (outline("I").bounds[2] + 16 if ch == "I" else g.bounds[2] + (16 if ch == "T" else 0)) + 34
    return out + [lit]
pr, me = fit(line("PRAYER", 24), 1000, H), meeting("MEETING")
me = fit(me, 1000, H, y=H + G, only=me[:-1])
prayer = dict(ribbon=path(me[-1]), main=path(unary_union(pr + me[:-1])), w=1000, h=2 * H + G)
sv = meeting("SERVICE"); sv = fit(sv, 1000, H, y=H + G, only=sv[:-1])
service = dict(ribbon=path(sv[-1]), main=path(unary_union(pr + sv[:-1])), w=1000, h=2 * H + G)
# SABBATH SERVICE: two words of seven letters; the seventh column is gold
def spaced(word, gap):
    out, x = [], 0
    for g in (outline(ch) if ch == "I" else letter(ch) for ch in word): out.append(translate(g, x, 0)); x += g.bounds[2] + gap
    return out
sa, se = fit(spaced("SABBATH", 20), 1000, H), fit(spaced("SERVICE", 34), 1000, H, y=H + G)
sabbath = dict(ribbon=path(unary_union([sa[6], se[6]])), main=path(unary_union(sa[:6] + se[:6])), w=1000, h=2 * H + G)
json.dump(dict(sabbath=sabbath, service=service, prayer=prayer, block=block, split=dict(left, right=right, w=max(b2[4].bounds[2], s2[4].bounds[2]), h=2 * H + G, seam=seam[1])), open(here / "assets/lettering.json", "w"))
print("seams", seam, "clearance", b2[4].bounds[0] - b2[3].bounds[2], s2[4].bounds[0] - s2[3].bounds[2], "w", b2[4].bounds[2], s2[4].bounds[2])
