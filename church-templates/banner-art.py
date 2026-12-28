"""The giant plum ribbon and the hand-hatched gold band for the Sabbath banner layout -> assets/edition/{banner,hatch}.webp"""
import numpy as np, cv2
from PIL import Image, ImageDraw
from pathlib import Path
O = Path(__file__).parent / 'assets/edition'; rng = np.random.default_rng(7); G = lambda a, x, y: cv2.GaussianBlur(a.astype(np.float32), (0, 0), sigmaX=x, sigmaY=y); unit = lambda a: (a - a.mean()) / a.std()
w, h = 1680, 2080; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = x / w; v = y / h
rib = np.sin(2 * np.pi * (y / 9 + .10 * unit(G(rng.normal(size=(h, w)), 90, 14)))); thread = unit(G(rng.normal(size=(h, w)), 16, .8)); soft = unit(G(rng.normal(size=(h, w)), 160, 260))
shade = 1 + .045 * rib + .035 * thread + .05 * soft - .20 * np.exp(-u / .03) - .24 * np.exp(-(1 - u) / .035) + .09 * np.exp(-((u - .28) / .16) ** 2) - .07 * np.exp(-((u - .62) / .10) ** 2)
top, foot = np.array([92, 46, 84], np.float32), np.array([44, 26, 48], np.float32); c = (top * (1 - v[..., None]) + foot * v[..., None]) * shade[..., None]
glow = np.exp(-(((u - .72) / .42) ** 2 + ((v - .62) / .30) ** 2)); c += glow[..., None] * np.array([92, 52, 40], np.float32)
for e in (.022, .978):
    d = np.abs(x - e * w); dash = (y % 26) < 17
    c = np.where(((d >= 3.4) & (d < 6))[..., None], c * .8, c); c = np.where(((d < 3.4) & dash)[..., None], np.array([227, 182, 98], np.float32), c)
a = np.clip(h - 190 * (1 - np.abs(u - .5) * 2) - y, 0, 1); Image.fromarray(np.dstack([c.clip(0, 255), a * 255]).astype(np.uint8), 'RGBA').save(O / 'banner.webp', quality=88, alpha_quality=95)
W, H = 1700, 460; m = Image.new('L', (W * 2, H * 2)); d = ImageDraw.Draw(m); X = 40                                   # felt-pen hatching, back and forth
pts = []
while X < W * 2 - 330: pts += [(X + rng.normal(0, 9), H * 2 - 50 + rng.normal(0, 16)), (X + 285 + rng.normal(0, 10), 50 + rng.normal(0, 16))]; X += 21 + rng.normal(0, 2.5)
d.line(pts, fill=255, width=25, joint='curve'); m = m.resize((W, H), Image.LANCZOS); t = unit(G(rng.normal(size=(H, W)), 5, 1.2)); al = np.asarray(m).astype(np.float32) * np.clip(1.02 - .05 * np.abs(t), 0, 1)
Image.fromarray(np.dstack([np.full((H, W), 227), np.full((H, W), 182), np.full((H, W), 98), al]).astype(np.uint8), 'RGBA').save(O / 'hatch.webp', quality=90)
