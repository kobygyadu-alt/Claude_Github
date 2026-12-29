"""Build an altar of twelve stones, one per month, from cut-out stone photos, and lift a flame off its candle.
Usage: python3 altar.py stones.png candle.jpg      Needs: numpy scipy pillow
stones.png: 12 stones on a transparent background, 4 x 3, lit from the left.
Writes assets/private-altar.png and assets/private-flame.png (private: made from the client's photos)."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import label, find_objects, gaussian_filter as blur, binary_closing, binary_fill_holes, binary_dilation, binary_erosion
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
here = Path('/home/user/Claude_Github/church-templates')
src = Image.open(sys.argv[1]).convert('RGBA')
lab, _ = label(np.array(src)[..., 3] > 128)
boxes = [(s[1].start - 6, s[0].start - 6, s[1].stop + 6, s[0].stop + 6) for s in find_objects(lab) if s[0].stop - s[0].start > 60]
boxes.sort(key=lambda b: (round(b[1] / 480), b[0])); assert len(boxes) == 12, len(boxes)
W, H, GROUND = 2160, 1500, 1450
LIGHT = (1500, 170)          # where the fire is, in altar pixels
# photo numbers (0-11, left to right, top to bottom) in month order; January is laid first, bottom left
order = [4, 11, 3, 1, 8,   7, 6, 9, 0,   10, 2, 5]      # courses of five, four and three
widths = [440, 450, 425, 440, 440,   450, 430, 440, 430,   450, 450, 470]
centres = [262, 672, 1080, 1482, 1888,   468, 880, 1284, 1688,   676, 1090, 1500]
tilt = [0, 1, -2, 2,   -3, 4, -2, 3,   2, -4, 3, 0]
months = [''] * 12
font = ImageFont.truetype(str(here / 'fonts/InterTight.ttf'), 98); font.set_variation_by_axes([800])
rgb = np.zeros((H, W, 3)); alpha = np.zeros((H, W)); top = np.full(W, GROUND, float)
yy, xx = np.mgrid[0:H, 0:W].astype(float)
for i in range(12):
    if i in (0, 5, 9): base = top.copy()
    st = src.crop(boxes[order[i]]).rotate(-90, expand=True)             # light from the left now falls from above
    st = st.resize((widths[i], round(st.height * widths[i] / st.width * 1.16)), Image.LANCZOS).rotate(tilt[i], expand=True, resample=Image.BICUBIC)
    a = np.array(st).astype(float); m = a[..., 3] / 255; h, w = m.shape; x0 = round(centres[i] - w / 2)
    solid = m > .5; cols = np.where(solid.any(0))[0]
    bottom = h - np.argmax(solid[::-1], 0)
    y0 = int(np.percentile(base[x0 + cols] - bottom[cols], 25)) + (0 if i < 5 else 22)   # settle on the course below
    y0 = max(y0, 4); ys, xs = slice(y0, min(y0 + h, H)), slice(x0, x0 + w); k = ys.stop - y0
    # carve the month near the middle of the stone's face
    cy, cx = (np.average(np.arange(h), weights=m.sum(1)), np.average(np.arange(w), weights=m.sum(0)))
    t = Image.new('L', (w, h)); ImageDraw.Draw(t).text((cx, cy + 4), months[i], font=font, fill=255, anchor='mm')
    t = blur(np.array(t.rotate(tilt[i] * .7, center=(cx, cy), resample=Image.BICUBIC)).astype(float) / 255, .9)
    inner = np.clip(t - np.roll(t, 9, 0), 0, 1); lip = np.clip(np.roll(t, 5, 0) - t, 0, 1)
    c = a[..., :3]; c = np.clip(c * np.clip(118 / c[solid].mean(), .85, 1.75), 0, 255)   # even out light and dark stones
    # calm the rock behind the lettering so every month can be read
    halo = np.clip(blur(t, 16) * 1.9, 0, 1)[..., None] * .62; calm = blur(c, (15, 15, 0)); mean = c[solid].mean(0)
    c = c * (1 - halo) + (calm * .45 + mean * .55) * (.36 if months[i] == 'DEC' else 1.18) * halo
    if months[i] == 'DEC':
        c = c * (1 - .92 * t[..., None]) + np.array([255, 214, 120.]) * (.92 * t * (1 - .35 * blur(inner, 1.5)))[..., None]
    else:
        c = c * (1 - t[..., None]) + mean * .17 * t[..., None]
    c = c + 135 * blur(lip, 1)[..., None]
    # shadow this stone throws on those already laid
    full = np.zeros((H, W)); full[ys, xs] = m[:k]
    sh = blur(np.roll(full, 30, 0), 20) * .62 + blur(full, 9) * .4
    rgb *= (1 - np.clip(sh, 0, .85))[..., None]
    mm = m[:k, :, None]; rgb[ys, xs] = rgb[ys, xs] * (1 - mm) + c[:k] * mm; alpha[ys, xs] = np.maximum(alpha[ys, xs], m[:k])
    tp = np.where(solid.any(0), y0 + np.argmax(solid, 0), H); top[xs] = np.minimum(top[xs], tp)
# dark core so no sky shows between the stones
core = binary_fill_holes(binary_closing(np.pad(alpha > .5, 90), iterations=46))[90:-90, 90:-90]
core = blur(binary_erosion(core, iterations=26).astype(float), 13); full = np.maximum(alpha, core * .98)
rgb = rgb * alpha[..., None] + np.array([13, 20, 34.]) * (1 - alpha[..., None])
# firelight: warm and strong near the flame, cool night far away
rgb *= np.array([1.2, 1.08, 1.02])
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), full * 255]).astype('uint8'), 'RGBA').save('/tmp/claude-0/s/798602394073/scratchpad/ten/cut/pile.png')
print('December stone centre x', centres[-1], 'pile top', int(top.min()), 'December top', int(top[1420:1580].min()))

