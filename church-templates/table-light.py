"""Read the sunlight off the empty table, so paper and painted letters can sit in the same light.
Usage: python3 table-light.py   (uses assets/private-table-empty.jpg)   Needs: numpy scipy pillow"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
A = Path(__file__).parent / 'assets'
g = np.array(Image.open(A / 'private-table-empty.jpg').convert('L').resize((1500, 2000))).astype(float)
soft = blur(g, 16); lo, hi = np.percentile(soft[300:1700, 300:1200], [6, 96]); t = np.clip((soft - lo) / (hi - lo), 0, 1)
warm = np.array([.74, .66, .56]) * (1 - t[..., None]) + np.array([1, .985, .94]) * t[..., None]
Image.fromarray((warm * 255).astype('uint8')).save(A / 'private-table-light.jpg', quality=92)      # for paper
grain = g / np.clip(blur(g, 5), 8, 255)
Image.fromarray((np.clip((.84 + .16 * t) * np.clip(1 + (grain - 1) * .8, .72, 1.08), 0, 1) * 255).astype('uint8')).save(A / 'private-table-paint.jpg', quality=92)      # for letters
