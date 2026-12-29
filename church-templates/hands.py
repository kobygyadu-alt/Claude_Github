"""Carve a year into the stone in the hands photo. Only the stone is touched.
Usage: python3 hands.py hands.jpg 2026      Writes assets/private-hands.jpg"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
here = Path(__file__).parent
im = Image.open(sys.argv[1]).convert('RGB'); s = im.width / 2000; c = np.array(im).astype(float)
font = ImageFont.truetype(str(here / 'fonts/InterTight.ttf'), round(142 * s)); font.set_variation_by_axes([800])
q = 420; t = Image.new('L', (round(q * s), round(q * s))); n = t.width
ImageDraw.Draw(t).text((n / 2, n / 2), sys.argv[2], font=font, fill=255, anchor='mm')
t = t.rotate(-7, resample=Image.BICUBIC).transform(t.size, Image.AFFINE, (1, .10, -.05 * n, 0, 1, 0), Image.BICUBIC)
x, y = round((845 - q / 2) * s), round((838 - q / 2) * s)
box = (slice(y, y + n), slice(x, x + n)); a = c[box]
# worn, slightly uneven edges
rng = np.random.default_rng(7); wear = blur(rng.standard_normal((n, n)), 3 * s); wear /= wear.std()
t = np.clip((blur(np.array(t).astype(float) / 255, 1.6 * s) - .5 + wear * .05) * 3.5 + .5, 0, 1)
inner = np.clip(t - np.roll(t, (round(5 * s), round(4 * s)), (0, 1)), 0, 1)       # light comes from the upper left
lip = np.clip(np.roll(t, (round(3 * s), round(3 * s)), (0, 1)) - t, 0, 1)
halo = np.clip(blur(t, 12 * s) * 1.6, 0, 1)[..., None] * .4
a = a * (1 - halo) + blur(a, (10 * s, 10 * s, 0)) * 1.08 * halo
a = a * (1 - .66 * t - .2 * blur(inner, 1.2))[..., None] + 70 * blur(lip, .8 * s)[..., None]
c[box] = a
Image.fromarray(np.clip(c, 0, 255).astype('uint8')).save(here / 'assets/private-hands.jpg', quality=95)
b = c[-60:]; print('table colour at the bottom', [int(v) for v in b.mean((0, 1))], [[int(v) for v in b[:, i:i + 300].mean((0, 1))] for i in range(200, 2000, 600)])
