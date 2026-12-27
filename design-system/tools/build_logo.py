"""Build the Legon Seventh-day Adventist Church logo files.

The symbol, "Seventh-day" and "Adventist(R) Church" are the official outlines, moved
but never redrawn. Only "Legon" and ministry names are set, in Advent Sans.

Needs design-system/logos/official/ (from identity.adventist.org/downloads):
  adventist-en--denim.svg, adventist-en-centered--denim.svg,
  adventist-symbol--denim.svg, AdventSans-Logo.otf
Needs: pip install uharfbuzz fonttools svgpathtools cairosvg

Usage: python build_logo.py ["Extra ministry name" ...]
"""
import re, sys
from pathlib import Path
import cairosvg, uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from svgpathtools import parse_path

ROOT = Path(__file__).resolve().parent.parent / "logos"
SRC, OUT = ROOT / "official", ROOT / "legon"
COLORS = {"denim": "#2F557F", "white": "#FFFFFF", "black": "#000000"}
MINISTRIES = ["Youth Ministries", "Children’s Ministries", "Women’s Ministries",
              "Sabbath School", "Music Ministry", "Health Ministries"]

SIZE = 56                 # type size used in the official artwork
X = 0.536 * SIZE          # height of lowercase letters: the guideline's "x"
CLEAR = 2 * X             # clear space on every side
SMALL = 0.75 * X / 0.714  # ministry line: capitals are 0.75x high

FONT = SRC / "AdventSans-Logo.otf"
tt = TTFont(FONT); glyphs = tt.getGlyphSet(); order = tt.getGlyphOrder()
hbfont = hb.Font(hb.Face(hb.Blob.from_file_path(str(FONT))))


def shape(text):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(hbfont, buf)
    x, out = 0, []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((order[i.codepoint], x + p.x_offset)); x += p.x_advance
    return out, x


def outline(run, size, x0, base):
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.3f}".rstrip("0").rstrip(".")); k = size / 1000
    for name, x in run:
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x0 + x * k, base)))
    return pen.getCommands()


def paths(name):
    return re.findall(r'<path[^>]* d="([^"]+)"', (SRC / name).read_text())


def bounds(items):
    bs = [(p.bbox(), dx) for d, dx in items for p in parse_path(d).continuous_subpaths()]
    return (min(b[0] + dx for b, dx in bs), max(b[1] + dx for b, dx in bs),
            min(b[2] for b, _ in bs), max(b[3] for b, _ in bs))


def lockup(centered=False, ministry=None):
    """Return (items, bounds). Each item is (path data, x shift)."""
    if centered:
        church, day, symbol = paths("adventist-en-centered--denim.svg")
        origin, base1, base2, axis = 77.91, 208.94, 268.94, 233.57
    else:
        church, day, symbol = paths("adventist-en--denim.svg")
        origin, base1, base2, axis = 195.06, 92.94, 152.94, None
    run, adv = shape("Legon Seventh-day")
    before = run[6][1] * SIZE / 1000            # where the S of Seventh-day starts
    start = axis - adv * SIZE / 2000 if centered else origin
    items = [(symbol, 0), (outline(run[:6], SIZE, start, base1), 0),
             (day, start + before - origin), (church, 0)]
    if ministry:
        r, a = shape(ministry.upper())
        x0 = axis - a * SMALL / 2000 if centered else origin
        items.append((outline(r, SMALL, x0, base2 + 1.75 * X), 0))
    return items, bounds(items)


def svg(items, b, color, label):
    x, y = b[0] - CLEAR, b[2] - CLEAR; w, h = b[1] - b[0] + 2 * CLEAR, b[3] - b[2] + 2 * CLEAR
    body = "".join(f'<path d="{d}"' + (f' transform="translate({dx:.3f} 0)"' if dx else "") + "/>" for d, dx in items)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" role="img" '
            f'aria-label="{label}"><g fill="{color}" fill-rule="evenodd">{body}</g></svg>')


def save(stem, text, width=2400):
    stem.parent.mkdir(parents=True, exist_ok=True); raw = text.encode()
    Path(f"{stem}.svg").write_text(text)
    cairosvg.svg2png(raw, write_to=f"{stem}.png", output_width=width)
    cairosvg.svg2pdf(raw, write_to=f"{stem}.pdf")


def main():
    name = "Legon Seventh-day Adventist Church"
    for kind, c in (("primary", False), ("centered", True)):
        items, b = lockup(c)
        print(kind, "artwork", round(b[1] - b[0], 1), "x", round(b[3] - b[2], 1))
        for cn, hexv in COLORS.items():
            save(OUT / kind / f"legon-sda-{kind}--{cn}", svg(items, b, hexv, name))
    for m in MINISTRIES + sys.argv[1:]:
        items, b = lockup(False, m); slug = re.sub(r"[^a-z0-9]+", "-", m.lower().replace("’", "")).strip("-")
        for cn, hexv in COLORS.items():
            save(OUT / "ministries" / slug / f"legon-sda-{slug}--{cn}", svg(items, b, hexv, f"{name}, {m}"))
    sym = "".join(f'<path d="{d}"/>' for d in paths("adventist-symbol--denim.svg") if len(d) > 40)
    # Symbol sits inside the circle that WhatsApp and others crop to.
    av = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 360"><path fill="{COLORS["denim"]}" d="M0 0h360v360H0z"/>'
          f'<g fill="#FFFFFF" fill-rule="evenodd" transform="translate(24.5 20) scale(1.5)">{sym}</g></svg>')
    save(OUT / "profile-picture" / "legon-sda-profile", av, 1080)


if __name__ == "__main__":
    main()
