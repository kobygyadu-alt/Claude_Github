"""Carve the standing stone (the numeral 1) with a word cut into it. Writes assets/stone-one.png
Usage: python3 stone.py EBENEZER          the numeral 1
       python3 stone.py EBENEZER plain    a plain standing stone, assets/stone-plain.png
     Needs: numpy scipy pillow"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt as edt, map_coordinates
here = Path(__file__).parent
word = sys.argv[1] if len(sys.argv) > 1 else 'EBENEZER'
plain = 'plain' in sys.argv[2:]
size, foot, mid = (102, 640, 192) if plain else (88, 600, 226)   # lettering: size, lower end, centre line
S, W, H, P = 2, 380, 960, 20
w, h = W * S, H * S
rng = np.random.default_rng(712)
def noise(scale): n = blur(rng.standard_normal((h, w)), scale * S, mode='wrap'); return n / n.std()
# outline of the 1, then roughened like broken rock
pts = [(160, 14), (300, 0), (330, 44), (326, 420), (342, 920), (112, 920), (124, 520), (120, 268), (22, 322), (0, 206), (92, 128)]
if plain: pts = [(58, 236), (104, 150), (120, 96), (214, 44), (292, 2), (326, 30), (318, 190), (336, 430), (326, 640), (346, 920), (34, 920), (58, 600), (40, 380)]
m = Image.new('L', (w, h)); ImageDraw.Draw(m).polygon([((x + P) * S, (y + P) * S) for x, y in pts], fill=255)
yy, xx = np.mgrid[0:h, 0:w].astype(float)
d = lambda: (noise(26) * 5 + noise(8) * 1.7 + noise(2.5) * .8) * S
sd = blur(np.array(m, float), 5 * S)
mask = map_coordinates(sd, [yy + d(), xx + d()], order=1) / 255
alpha = np.clip((mask - .5) * 14 + .5, 0, 1)
# height map: rounded broken edges, big facets, pits and grain
dist = edt(mask > .5) / S
height = 26 * (1 - np.exp(-dist / 13)) + noise(34) * 4.2 + np.abs(noise(13)) * 2.2 + noise(4) * .75 + noise(1.3) * .34 + noise(.5) * .16
pits = noise(2.2); height -= np.clip(pits - 1.9, 0, 2) * 2.6
# carved word, reading upwards along the stem
font = ImageFont.truetype(str(here / 'fonts/InterTight.ttf'), size * S)
try: font.set_variation_by_axes([800])
except OSError: pass
t = Image.new('L', (h, w)); dr = ImageDraw.Draw(t)
box = dr.textbbox((0, 0), word, font=font); tw = box[2] - box[0]
dr.text((h - (foot + P) * S - box[0], (mid + P) * S - (box[1] + box[3]) / 2), word, font=font, fill=255)
print('word length', tw / S, 'px')
cut = blur(np.array(t.rotate(90, expand=True).transpose(Image.Transpose.ROTATE_180).transpose(Image.Transpose.ROTATE_180), float)[:h, :w] / 255, .9 * S)
height -= cut * 7
gy, gx = np.gradient(height, 1 / S)
n = np.sqrt(gx**2 + gy**2 + 1)
light = np.array([-.62, -.52, .6]); light /= np.linalg.norm(light)
lit = np.clip((-gx * light[0] - gy * light[1] + light[2]) / n, 0, 1)
shade = .30 + .86 * lit
shade *= 1 - .42 * blur(cut, .4 * S)                     # darker inside the letters
shade *= 1 - .20 * np.clip((yy / h - .45) / .55, 0, 1)   # falls into shadow near the ground
stain = np.clip(.5 + noise(30) * .22, 0, 1)[..., None]
col = np.array([236, 222, 196.]) * (1 - stain) + np.array([214, 190, 150.]) * stain
rgb = np.clip(col * shade[..., None], 0, 255)
out = np.dstack([rgb, alpha * 255]).astype('uint8')
Image.fromarray(out, 'RGBA').save(here / f"assets/stone-{'plain' if plain else 'one'}.png")
