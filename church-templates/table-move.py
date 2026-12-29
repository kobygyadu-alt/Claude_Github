"""Bring the one object set apart (the cup, the white towel) up into the picture area, with its own shadow.
Usage: python3 table-move.py    Needs: numpy scipy pillow and the private table photos. Units: 1500 x 2000."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
A = Path(__file__).parent / 'assets'; load = lambda n: np.array(Image.open(A / f'private-table-{n}.jpg').convert('RGB')).astype(float)
empty = load('empty'); u = empty.shape[1] / 1500; R = lambda v: round(v * u)
for name, (x0, y0, x1, y1), up, left in (('communion', (900, 1290, 1190, 1600), 440, -20), ('washing', (890, 1240, 1400, 1760), 470, 0)):
    p = load(name); box = (slice(R(y0), R(y1)), slice(R(x0), R(x1))); h, w = p[box].shape[:2]
    y, x = np.mgrid[0:h, 0:w]; e = np.clip(np.minimum.reduce([x, y, w - 1 - x, h - 1 - y]) / (34 * u), 0, 1); m = (e * e * (3 - 2 * e))[..., None]
    ratio = blur(p[box], (.6, .6, 0)) / np.clip(blur(empty[box], (7, 7, 0)), 12, 255)
    t = (slice(R(y0 - up), R(y0 - up) + h), slice(R(x0 - left), R(x0 - left) + w)); under = blur(p[t], (7, 7, 0))
    diff = np.clip(np.abs(p[box] - empty[box]).max(-1) / 34 - .35, 0, 1); k = np.clip(blur(diff, 7 * u) * 2.2, 0, 1)[..., None] * m      # only where the object or its shadow is
    solid = np.clip(blur((p[box].min(-1) > 120).astype(float) if name == 'washing' else (p[box][..., 0] - p[box][..., 1] * 2.2 > 14).astype(float), 5 * u) * 2, 0, 1)[..., None]
    new = under * np.clip(ratio, 0, 1.25) * (1 - solid) + p[box] * solid; p[t] = p[t] * (1 - k) + new * k
    Image.fromarray(np.clip(p, 0, 255).astype('uint8')).save(A / f'private-table-{name}-top.jpg', quality=94); print('saved', name)
