"""Build design-system/legon-design-system.html from src/guide.html.

Usage: python build_guide.py FONT_DIR
FONT_DIR holds the unpacked npm packages @fontsource-variable/noto-sans and
@fontsource/noto-serif. Run build_logo.py first. Needs: pip install fonttools brotli
"""
import base64, io, json, re, sys, tempfile
from pathlib import Path
from fontTools import subset

D = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D / "tools"))
import build_logo as logo
import build_pattern as pattern

b64 = lambda p: base64.b64encode(Path(p).read_bytes()).decode()
tokens = json.loads((D / "tokens.json").read_text())["color"]
use = lambda word: [(n, t["$value"]) for n, t in tokens.items() if word in t["$description"]]
rgb = lambda h: " ".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def fonts(src):
    keep = "20-7E,A0-FF,14A,14B,186,189,190-194,254,256,25B,263,2013,2014,2018,2019,201C,201D"
    css = ""
    for fam, name, weight in (("Noto Sans", "noto-sans-{}-wght-normal", "100 900"), ("Noto Serif", "noto-serif-{}-400-normal", "400")):
        for sub, rng in (("latin", "U+20-FF,U+2013-201D"), ("latin-ext", "U+100-2AF")):
            f = next(Path(src).rglob(name.format(sub) + ".woff2"))
            with tempfile.NamedTemporaryFile(suffix=".woff2") as o:
                subset.main([str(f), f"--unicodes={keep}", "--flavor=woff2", f"--output-file={o.name}"])
                css += (f'@font-face{{font-family:"{fam}";font-weight:{weight};unicode-range:{rng};'
                        f'src:url(data:font/woff2;base64,{b64(o.name)})}}')
    return css


def construction():
    items, b = logo.lockup(False, "Ministry name"); X = logo.X; c = 2 * X
    l, r, t, m = b[0] - c, b[1] + c, b[2] - c, b[3] + c
    art = "".join(f'<path d="{d}" transform="translate({dx} 0)"/>' for d, dx in items)
    line = lambda x1, y1, x2, y2: f'<path d="M{x1} {y1}L{x2} {y2}"/>'
    guides = "".join(line(l, y, r + 90, y) for y in (92.94 - X, 92.94, 152.94 - X, 152.94, 152.94 + X, 152.94 + 1.75 * X)) + line(195.06, t, 195.06, m)
    lab = "".join(f'<text x="{r + 50}" y="{y + 6}">{s}</text>' for y, s in ((92.94 - X / 2, "x"), (92.94 + X / 2, "x"), (152.94 - X / 2, "x"), (152.94 + X / 2, "x"), (152.94 + 1.375 * X, "0.75x")))
    zone = "".join(f'<text x="{x}" y="{y + 6}" text-anchor="middle">2x</text>' for x in (b[0] - X, b[1] + X) for y in (b[2] - X, b[3] + X))
    return (f'<svg viewBox="{l - 14} {t - 14} {r - l + 128} {m - t + 28}" role="img" aria-label="Logo construction: lines of text and gaps are x high, ministry capitals 0.75x, clear space 2x">'
            f'<path fill="#e8eef1" fill-rule="evenodd" d="M{l} {t}H{r}V{m}H{l}zM{b[0]} {b[2]}V{b[3]}H{b[1]}V{b[2]}z"/>'
            f'<g fill="#2F557F" fill-rule="evenodd">{art}</g><g stroke="#CD4900" stroke-width="1" fill="none">{guides}</g>'
            f'<g fill="#1F2326" font-family="Noto Sans" font-size="17">{lab}{zone}</g></svg>')


def kente():
    o = io.BytesIO(); pattern.strip().save(o, "PNG")
    return "data:image/png;base64," + base64.b64encode(o.getvalue()).decode()


def main():
    h = (D / "src/guide.html").read_text()
    lead = use("Leads") + use("everyday")
    pal = "".join(f'<div class="sw{" main" if n == "denim" else ""}" style="background:{v};color:#fff"><b>{n.title()}</b>{v}<br>RGB {rgb(v)}</div>' for n, v in lead)
    rest = "".join(f'<div style="background:{v}"><b>{n.title()}</b><br>{v}</div>' for n, v in use("Occasional"))
    for mark, text in (("/*TOKENS*/", (D / "tokens.css").read_text()), ("/*COMPONENTS*/", (D / "components.css").read_text()),
                       ("/*FONTS*/", fonts(sys.argv[1])), ("/*KENTE*/", kente()), ("<!--PAL-->", pal), ("<!--REST-->", rest), ("<!--CON-->", construction())):
        assert mark in h, mark
        h = h.replace(mark, text)
    h = re.sub(r"\{\{([\w/-]+)\}\}", lambda m: "data:image/svg+xml;base64," + b64(D / f"logos/{m[1]}.svg"), h)
    (D / "legon-design-system.html").write_text(h)


if __name__ == "__main__":
    main()
