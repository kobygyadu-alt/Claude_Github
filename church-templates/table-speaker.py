"""Clear the right-hand side of the table for a speaker's printed photo, using the empty table.
Usage: python3 table-speaker.py    Needs: numpy scipy pillow and the private table photos. Units: 1500 x 2000."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur
A = Path(__file__).parent / 'assets'; load = lambda n: np.array(Image.open(A / f'private-table-{n}.jpg').convert('RGB')).astype(float)
empty = load('empty'); h, w = empty.shape[:2]; u = w / 1500
clear = {   # areas returned to bare table
  'study': [[(822, 0), (1500, 0), (1500, 2000), (822, 2000)]],
  'prayer': [[(0, 560), (1500, 560), (1500, 1190), (590, 1190), (520, 1135), (0, 1135)]],
  'worship': [], 'washing': [[(905, 1150), (1500, 1150), (1500, 1900), (905, 1900)]] }
for n, polys in clear.items():
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([(x * u, y * u) for x, y in p], fill=255)
    m = blur(np.array(m).astype(float) / 255, 7 * u)[..., None]; Image.fromarray(np.clip(load(n) * (1 - m) + empty * m, 0, 255).astype('uint8')).save(A / f'private-table-{n}-speaker.jpg', quality=94); print('saved', n)
# Communion without the risen loaf: only the cups stay
src = load('communion-top'); m = Image.new('L', (w, h)); ImageDraw.Draw(m).polygon([(x * u, y * u) for x, y in [(0, 330), (560, 330), (668, 440), (690, 560), (735, 650), (880, 700), (880, 1200), (0, 1200)]], fill=255)
m = blur(np.array(m).astype(float) / 255, 9 * u)[..., None]; Image.fromarray(np.clip(src * (1 - m) + empty * m, 0, 255).astype('uint8')).save(A / 'private-table-communion-cups.jpg', quality=94); print('saved communion cups')
