"""Draw the kente-inspired strip for the Sabbath column. Usage: python build_pattern.py OUT.png

Woven blocks alternate: weft stripes, then a stepped motif. The shapes are plain
geometry in Legon's palette and carry no named kente or Adinkra meaning.
"""
import json, sys
from pathlib import Path
from PIL import Image

C = {k: v["$value"] for k, v in json.loads((Path(__file__).resolve().parent.parent / "tokens.json").read_text())["color"].items()}
N, CELL = 12, 40
A, B = "campfire", "grapevine"


def stripes(x, y):
    return (A, A, "denim", "forest", "forest", "denim", "denim", "forest", "forest", "denim", A, A)[y]


def stepped(ground, motif):
    def f(x, y):
        d = abs(x - 5.5) + abs(y - 5.5)
        return motif if d <= 3 else "denim" if d <= 5 else ground
    return f


blocks = [stripes, stepped(B, A), stripes, stepped("ming", "white")]


def strip(count=4):
    """Return the pattern, one pixel per thread, with this many blocks."""
    img = Image.new("RGB", (N, N * count))
    for y in range(img.height):
        for x in range(N):
            img.putpixel((x, y), tuple(int(C[blocks[y // N % 4](x, y % N)][i:i + 2], 16) for i in (1, 3, 5)))
    return img


if __name__ == "__main__":
    img = strip(16)
    img.resize((img.width * CELL, img.height * CELL), Image.NEAREST).save(sys.argv[1])
