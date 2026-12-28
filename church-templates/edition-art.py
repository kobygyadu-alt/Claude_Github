"""Page and ribbon artwork for the Edition layout: a linen page with a spine fold, soft grey waves, and a stitched gold ribbon.
Usage: python edition-art.py  -> assets/edition/{page,ribbon}{,-status}.*"""
import numpy as np, cv2
from PIL import Image
from pathlib import Path
R = Path(__file__).parent; O = R / 'assets/edition'; O.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(4)
G = lambda a, x, y=None: cv2.GaussianBlur(a.astype(np.float32), (0, 0), sigmaX=x, sigmaY=y or x)
unit = lambda a: (a - a.mean()) / a.std()
for t, H, plain in ((t, H, p) for t, H in (('', 2700), ('-status', 3840)) for p in (False, True)):   # plain: no waves, for use under a faded photo
    rng = np.random.default_rng(4)
    W = 2160; n = lambda: rng.normal(size=(H, W))
    tex = unit(G(n(), 9, .9)) * 1.5 + unit(G(n(), .9, 7)) * .8 + unit(G(n(), 1.2)) * .8 + unit(G(n(), 160)) * 1.2
    page = np.array([240, 238, 232], np.float32) + tex[..., None]
    w = 255 - cv2.imread(str(R / f'assets/wash/waves{t}.jpg'), 0).astype(np.float32); w = G(w, 7) / 90
    if not plain: page -= np.clip(w, 0, 1)[..., None] * np.array([30, 25, 21], np.float32)
    x = np.arange(W)[None, :, None] / 2                                                    # the fold, in design pixels
    page += -20 * np.exp(-((x - 26) / 2.6) ** 2) + 9 * np.exp(-((x - 32) / 3) ** 2) - 9 * np.exp(-((x - 39) / 2.5) ** 2) - 7 * np.exp(-np.clip(x - 39, 0, None) / 16) * (x > 39) - 4 * (x < 24)
    Image.fromarray(page.clip(0, 255).astype(np.uint8)).save(O / f'page{"-plain" if plain else ""}{t}.jpg', quality=90)
for t, L, tag, base, stitch in [(t, L, *q) for t, L in (('', 1035), ('-status', 1500)) for q in (('', (222, 163, 42), (243, 197, 88)), ('-f3be50', (243, 190, 80), (255, 219, 134)), ('-ac4933', (172, 73, 51), (214, 124, 100)), ('-e3b662', (227, 182, 98), (247, 215, 150)))]:
    rng = np.random.default_rng(4)
    k = 2; w, h = 104 * k, L * k; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = x / w
    wob = G(rng.normal(size=(h, w)), 60, 14); wob = wob / wob.std()
    rib = np.sin(2 * np.pi * (y / 10.5 + .10 * wob)); thread = unit(G(rng.normal(size=(h, w)), 14, .8)); soft = unit(G(rng.normal(size=(h, w)), 30, 130))
    shade = 1 + .052 * rib + .03 * thread + .028 * soft - .10 * np.exp(-u / .05) - .13 * np.exp(-(1 - u) / .06) + .05 * np.exp(-((u - .32) / .2) ** 2)
    c = np.array(base, np.float32) * shade[..., None]
    for e in (.055, .945):                                                                  # stitches along both edges
        d = np.abs(x - e * w); dash = ((y % 17) < 11.5)
        c = np.where(((d < 2.6) & dash)[..., None], np.array(stitch, np.float32) * (1 - .10 * (x > e * w)[..., None]), c); c = np.where(((d >= 2.6) & (d < 4.4))[..., None], c * .86, c)
    cut = h - 63 * k * (1 - np.abs(u - .5) * 2); a = np.clip(cut - y, 0, 1)
    Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).astype(np.uint8), 'RGBA').save(O / f'ribbon{tag}{t}.webp', quality=90, alpha_quality=95)
