"""Eleven stones and a pair of hands: a clock face with the last stone being placed at twelve.
Usage: python3 clock.py stones.jpg stones-cutout.png hands.jpg feed|status "word,word,..."   (11 words, from one o'clock)
Both photos are turned by the same angle, with their own real shadows, so the light agrees.
Writes assets/private-clock-<size>.jpg      Needs: numpy scipy pillow opencv-python-headless"""
import sys
import cv2
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import label, find_objects, gaussian_filter as blur, binary_dilation, binary_opening, binary_closing, binary_erosion
here = Path(__file__).parent
size = sys.argv[4]; words = sys.argv[5].split(','); assert len(words) == 11, len(words)
H, cy, R, stone, hand = dict(feed=(1350, 590, 380, 1.06, .30), status=(1920, 716, 408, 1.14, .41))[size]
D = 2; W = 1080; TURN = 38
TABLE = np.array([205, 201, 192.])
yy, xx = np.mgrid[0:H * D, 0:W * D].astype(float)
light = 1.045 - .085 * (xx / (W * D)) - .03 * (yy / (H * D))
scene = TABLE * light[..., None]
def ratio(im, keep):
    """photo divided by its own bare table, fitted as a smooth surface; leaves objects and shadows"""
    a = np.array(im.convert('RGB')).astype(float); h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]; y = y / h; x = x / w
    F = np.stack([np.ones_like(x), x, y, x * y, x * x, y * y], -1); s = keep & (np.random.default_rng(1).random((h, w)) < .03)
    c, *_ = np.linalg.lstsq(F[s], a[s], rcond=None); return a / np.clip(F @ c, 60, 255)
def put(r, m, cx, cyy, k, turn):
    """multiply a patch onto the table; m fades its outer edge"""
    global scene
    h, w = m.shape; n = (max(1, round(w * k)), max(1, round(h * k)))
    ch = [np.array(Image.fromarray(c.astype('float32')).resize(n, Image.LANCZOS).rotate(turn, expand=True, resample=Image.BICUBIC)) for c in [m] + [((r[..., i] - 1) * m) for i in range(3)]]
    h, w = ch[0].shape; x0, y0 = round(cx - w / 2), round(cyy - h / 2)
    ys, xs = slice(max(0, y0), min(H * D, y0 + h)), slice(max(0, x0), min(W * D, x0 + w))
    p = np.stack(ch[1:], -1)[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    scene[ys, xs] = scene[ys, xs] * (1 + p)
# --- eleven stones, each with its own shadow
photo = Image.open(sys.argv[1]).convert('RGB'); A = np.array(Image.open(sys.argv[2]))[..., 3] > 128
lum = np.array(photo.convert('L')).astype(float); wide = binary_dilation(A[::4, ::4], iterations=34)
wide = np.kron(wide, np.ones((4, 4), bool))[:A.shape[0], :A.shape[1]]
rs = ratio(photo, ~wide); lab, _ = label(A)
bx = sorted([s for s in find_objects(lab) if s[0].stop - s[0].start > 60], key=lambda s: (round((s[0].start + s[0].stop) / 960), s[1].start)); assert len(bx) == 12
order = [2, 0, 4, 11, 5, 8, 3, 6, 9, 7, 1]      # which photo stone sits at 1, 2, 3 ... 11 o'clock
rng = np.random.default_rng(31); spots = []
for i, o in enumerate(order):
    s = bx[o]; t = np.radians((i + 1) * 30); wob = rng.uniform(-7, 7)
    x, y = 540 + R * np.sin(t), cy - R * np.cos(t)
    mx, my = (s[1].start + s[1].stop) // 2, (s[0].start + s[0].stop) // 2; hw = 226
    box = (slice(max(0, my - hw), my + hw), slice(mx - hw, mx + hw)); r = rs[box]; h, w = r.shape[:2]
    q = np.minimum.reduce([*np.mgrid[0:h, 0:w], h - 1 - np.mgrid[0:h, 0:w][0], w - 1 - np.mgrid[0:h, 0:w][1]]) / 46.
    m = np.clip(q, 0, 1); m = m * m * (3 - 2 * m)
    left = s[1].start - (mx - hw); m = m * np.clip((np.arange(w) - left + 34) / 26, 0, 1)[None]      # leave out the next stone's shadow
    near = blur((lab[box] == lab[my, mx]).astype(float), 3)
    clean = np.clip(np.abs(r - 1).max(-1) / .035, 0, 1); m = m * np.maximum(near, blur(clean, 2))    # drop faint table noise
    put(r, m, x * D, y * D, stone * .98, TURN + wob)
    solid = np.array(Image.fromarray(((lab[box] == lab[my, mx]) * 255).astype('uint8')).resize((round(w * stone * .98), round(h * stone * .98))).rotate(TURN + wob, expand=True)) > 128
    gy, gx = np.where(solid); my2, mx2 = gy.mean(), gx.mean(); run = np.where(solid[int(my2) - 14:int(my2) + 14].all(0))[0]      # widest level line through its middle
    spots.append((x + ((run[0] + run[-1]) / 2 - solid.shape[1] / 2) / D, y + (my2 - solid.shape[0] / 2) / D, (run[-1] - run[0]) / D))
# --- the hands and the last stone at twelve
photo = Image.open(sys.argv[3]).convert('RGB'); u = photo.width / 2000; a = np.array(photo).astype(float); h, w = a.shape[:2]
y, x = np.mgrid[0:h, 0:w] / u
bare = ((x < 380) | (y > 1290) | ((x < 450) & (y > 900)))
r = ratio(photo, bare & (a.min(-1) > 120))
edge = lambda v, n: np.clip(v / n, 0, 1)
# matte: skin and stone are warm even in shadow, the table is neutral
warm = blur(a[..., 0], 1.5 * u) / np.clip(blur(a[..., 2], 1.5 * u), 8, 255) > 1.24
lab2, nn = label(binary_opening(warm, iterations=round(3 * u))); big = lab2 == (np.argmax(np.bincount(lab2.ravel())[1:]) + 1)
big = binary_closing(np.pad(big, 20, mode='edge'), iterations=round(4 * u))[20:-20, 20:-20]
holes, nh = label(~big); sizes = np.bincount(holes.ravel()); big |= (sizes < 7000 * u * u)[holes] & (holes > 0)
# the deep shadow beside the right hand is warm too: mark it by hand, then let GrabCut find the true edge
hint = Image.new('L', (w, h)); ImageDraw.Draw(hint).polygon([(px * u, py * u) for px, py in
    [(2010, 500), (1935, 610), (1905, 800), (1835, 920), (1725, 1060), (1590, 1172), (1440, 1215), (2010, 1320)]], fill=255)
hint = np.array(hint) > 0; big &= ~hint
f = 2; sm = np.array(photo.resize((w // f, h // f), Image.LANCZOS))[..., ::-1].copy(); bs = big[::f, ::f][:h // f, :w // f]
gc = np.where(bs, 3, 2).astype('uint8'); gc[binary_erosion(bs, iterations=16, border_value=1)] = 1; gc[~binary_dilation(bs, iterations=16)] = 0
ratio_s = warm[::f, ::f][:h // f, :w // f]; gc[(gc == 3) & ratio_s & ~binary_dilation(hint[::f, ::f][:h // f, :w // f], iterations=22)] = 1
cv2.grabCut(sm, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
big = np.array(Image.fromarray((((gc == 1) | (gc == 3)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) > 127
lab2, nn = label(big); big = lab2 == (np.argmax(np.bincount(lab2.ravel())[1:]) + 1); holes, nh = label(~big); sizes = np.bincount(holes.ravel()); big |= (sizes < 1500 * u * u)[holes] & (holes > 0)
matte = np.clip((blur(binary_erosion(big, iterations=1, border_value=1).astype(float), 1.3 * u) - .35) / .5, 0, 1)
soft = edge(x, 260) * edge(1500 - y, 240) * edge(y, 260) * edge(2000 - x, 330); soft = soft * soft * (3 - 2 * soft)
k = hand * D / u; tx, ty = 835 - 1000, 900 - 750                                # the held stone, from the photo's centre
c, sn = np.cos(np.radians(TURN)), np.sin(np.radians(TURN)); rx, ry = tx * c + ty * sn, -tx * sn + ty * c
hx, hy = 540 * D - rx * hand * D, (cy - R) * D - ry * hand * D
near = np.clip(blur((matte > .5).astype(float), 42 * u) * 2.15, 0, 1)[..., None]        # beside the hands keep the photo's own shadow
shade = np.clip(near * a / (TABLE * 1.0) + (1 - near) * r, 0, 1)
put(shade, np.maximum(soft, near[..., 0] * edge(1500 - y, 240)), hx, hy, k, TURN)
n = (round(w * k), round(h * k)); rgba = np.dstack([a, matte * 255]).astype('uint8')
im = Image.fromarray(rgba, 'RGBA').resize(n, Image.LANCZOS).rotate(TURN, expand=True, resample=Image.BICUBIC)
base = Image.fromarray(np.clip(scene, 0, 255).astype('uint8')); base.paste(im, (round(hx - im.width / 2), round(hy - im.height / 2)), im)
scene = np.array(base).astype(float)
# --- words in white paint pen, level so they can be read
font = here / 'fonts/ReenieBeanie.ttf'; paint = Image.new('L', (W * D, H * D)); dr = ImageDraw.Draw(paint)
for (x, y, room), wd in zip(spots, words):
    px = 68 * D * stone
    f = ImageFont.truetype(str(font), round(px)); wide = dr.textlength(wd, font=f)
    f = ImageFont.truetype(str(font), round(px * min(1, room * .84 * D / wide)))
    dr.text((x * D, y * D), wd, font=f, fill=255, anchor='mm', stroke_width=round(1.1 * D), stroke_fill=255)
g = blur(rng.standard_normal((H * D, W * D)), 1.2); g /= g.std()
p = np.clip(blur(np.array(paint).astype(float) / 255, .7) * (1.0 + .07 * g), 0, 1)[..., None] * .95
scene = scene * (1 - .35 * blur(p[..., 0], 5)[..., None]) * (1 - p) + np.array([250, 247, 238.]) * p
Image.fromarray(np.clip(scene, 0, 255).astype('uint8')).save(here / f'assets/private-clock-{size}.jpg', quality=94); print('saved', size)
if '--matte' in sys.argv: Image.fromarray((matte * 255).astype('uint8')).resize((800, 600)).save(sys.argv[-1])
