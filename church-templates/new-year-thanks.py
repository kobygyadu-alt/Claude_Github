"""Two thankful New Year pictures, both melting into white.
crown:  the white church, and the harvest wreath as the zero of 2027 (Psalm 65:11)
praise: the congregation waves white handkerchiefs and doves rise into the light (Psalm 100:4)
Usage: python3 new-year-thanks.py church.jpg people.jpg cutouts-folder font.ttf [wreath-4x.png]     Measurements fit these two 1600 x 2000 pictures."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
from pathlib import Path
A = Path(__file__).parent / 'assets'; church, people, C, font = sys.argv[1:5]; C = Path(C); Q = 1.5; W, H = 2400, 3000; WHITE = np.array([255, 253, 248], np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / Q; scr = lambda a, b: 1 - (1 - a) * (1 - np.clip(b, 0, 1))
def load(p): return np.array(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
def put(o, im, cx, cy, w, turn=0, flip=False, alpha=1, tint=None, part=None):
    if flip: im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    h = im.height * w / im.width; im = im.resize((round(w * Q), round(h * Q)), Image.LANCZOS).rotate(turn, expand=True, resample=Image.BICUBIC); a = np.array(im).astype(np.float32) / 255; m = a[..., 3:] * alpha; c = a[..., :3]
    if tint is not None: c = np.clip(c * tint, 0, 1)
    x, y = round(cx * Q - im.width / 2), round(cy * Q - im.height / 2); s = (slice(max(0, y), min(H, y + im.height)), slice(max(0, x), min(W, x + im.width))); t = (slice(s[0].start - y, s[0].stop - y), slice(s[1].start - x, s[1].stop - x))
    o[s] = o[s] * (1 - m[t]) + c[t] * m[t]; return o
def save(o, name, shots):
    for z, (s, top, end) in shots.items():      # scale (page px per unit), first unit shown, where the white is complete (page px)
        ph = 1920 if z == 'status' else 1350; R = 2.5; w, h = round(1600 * s * R), round(2000 * s * R); a = np.array(Image.fromarray((np.clip(o, 0, 1) * 255).astype('uint8')).resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
        PW, PH = round(1080 * R), round(ph * R); c = np.ones((PH, PW, 3), np.float32) * WHITE; x0 = (w - PW) // 2; y0 = round(top * s * R); n = min(PH, h - y0); c[:n] = a[y0:y0 + n, x0:x0 + PW]
        Y = (np.arange(PH) / R)[:, None, None]; f = np.clip((end - Y) / 230, 0, 1); f = f * f * (3 - 2 * f); c = c * f + WHITE * (1 - f); Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).save(A / f'private-ny-{name}-{z}.jpg', quality=95); print(name, z)

# ── 1. crown
o = load(church); l = o.mean(-1, keepdims=True); o = np.clip(l + (o - l) * (.82 - .35 * ((yy > 395) & (yy < 580) & (abs(xx - 780) < 260))[..., None]), 0, 1) ** .9 * np.array([1.035, 1.0, .955])
r = np.hypot(xx - 800, yy - 860); o = scr(o, (.46 * np.exp(-(r / 250) ** 1.5) + .18 * np.exp(-r / 520))[..., None] * np.array([1, .93, .78]))
save(o, 'crown', dict(feed=(.70, 350, 700), status=(.78, 130, 1000)))
# the harvest wreath, seen from above in the photo, turned to face us: it becomes the zero of the year
wr = Image.open(C / 'ny_wreath.png').convert('RGBA'); big = Image.open(sys.argv[5]).convert('RGB') if len(sys.argv) > 5 else wr.convert('RGB').resize((wr.width * 4, wr.height * 4), Image.LANCZOS)
al = np.array(wr.getchannel('A').resize(big.size, Image.LANCZOS)).astype(np.float32) / 255; rgb = np.array(big).astype(np.float32) / 255; hh, ww = al.shape; v, u = np.mgrid[0:hh, 0:ww].astype(np.float32); k0 = ww / 640
cx, cy = (800 - 480) * k0, (1628 - 1420) * k0; e = np.hypot((u - cx) / (158 * k0), (v - cy) / (72 * k0)); sat = rgb.max(-1) - rgb.min(-1); lu = rgb.mean(-1)
straw = np.clip((sat - .20) / .10, 0, 1); inside = np.clip((1.02 - e) / .06, 0, 1); core = np.clip((.70 - e) / .08, 0, 1); al = al * (1 - inside * (1 - straw)) * (1 - core)
edge = np.clip((np.hypot((u - cx) / (228 * k0), (v - 226 * k0) / (150 * k0)) - 1) / .05, 0, 1); al = al * (1 - edge * (1 - np.clip((sat - .13) / .08, 0, 1)))      # floor and shadow round the outside go, straw and leaves stay
rgb = np.clip((rgb ** .88) * np.array([1.13, 1.06, .94]), 0, 1); out = Image.fromarray((np.dstack([rgb, al]) * 255).clip(0, 255).astype('uint8'), 'RGBA'); out = out.resize((1500, round(1500 * hh / ww * 1.42)), Image.LANCZOS)
out.crop(out.getchannel('A').point(lambda q: 255 * (q > 40)).getbbox()).save(A / 'private-ny-wreath.png'); print('wreath', out.size)

# ── 2. praise
P = cv2.cvtColor(cv2.imread(people), cv2.COLOR_BGR2RGB); k = P.shape[1] / 1600; m = np.zeros(P.shape[:2], np.uint8)      # thin chains, earrings and bracelets come off
for pts, w in (([(1341, 1236), (1348, 1255), (1358, 1265), (1371, 1271), (1388, 1267), (1396, 1249)], 6), ([(1243, 1197), (1257, 1209), (1274, 1209), (1279, 1193)], 5), ([(1271, 1210), (1270, 1220)], 5), ([(1338, 1215), (1338, 1221)], 7), ([(1453, 1160), (1454, 1164)], 8), ([(1543, 1302), (1544, 1310)], 9), ([(1546, 1336), (1550, 1349)], 5), ([(60, 1334), (60, 1342)], 8), ([(47, 1374), (40, 1392), (20, 1402)], 5), ([(385, 1284), (387, 1298)], 6), ([(395, 1284), (397, 1296)], 6), ([(1078, 1171), (1100, 1168)], 6)): cv2.polylines(m, [np.int32(np.array(pts) * k)], False, 255, round(w * k))
P2 = cv2.inpaint(P, m, 5, cv2.INPAINT_TELEA); Image.fromarray(P2).save(C / 'people_clean.png'); o = load(C / 'people_clean.png'); l = o.mean(-1, keepdims=True); booth = np.exp(-(np.maximum(np.abs(xx - 780) - 200, 0) / 40) ** 2) * np.exp(-(np.maximum(np.abs(yy - 480) - 75, 0) / 30) ** 2); o = np.clip(l + (o - l) * (1 - .6 * booth)[..., None], 0, 1)
hz = np.clip((980 - yy) / 700, 0, 1)[..., None] * .42; o = o * (1 - hz) + hz * np.array([1, .985, .95]); r = np.hypot(xx - 800, yy - 820); o = scr(o, (.30 * np.exp(-(r / 230) ** 1.5))[..., None] * np.array([1, .92, .74]))
dv = {n: (lambda i: i.crop(i.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox()))(Image.open(C / f'{n}.png').convert('RGBA')) for n in ('dove', 'ny_dA', 'ny_dB', 'ny_dC', 'ny_dD')}
for n, x, y, w, turn, fl in (('ny_dA', 905, 250, 92, 4, True), ('ny_dD', 660, 285, 112, 0, False), ('ny_dC', 985, 430, 132, -4, True), ('ny_dC', 560, 570, 165, 3, False), ('ny_dB', 800, 640, 215, -3, True), ('ny_dA', 1180, 640, 128, 6, False), ('ny_dC', 395, 760, 150, 0, False)):
    f = np.zeros((H, W, 3), np.float32); f = put(f, dv[n], x, y, w, turn, fl, 1, np.array([9., 9, 9])).max(-1); o = scr(o, (blur(f, 14 * Q) * .30)[..., None]); o = o * (1 - (blur(np.roll(f, round(5 * Q), 0), 5 * Q) * .22)[..., None] * np.array([.6, .75, 1])); o = put(o, dv[n], x, y, w, turn, fl, 1, np.array([1.16, 1.16, 1.2]) if n == 'dove' else np.array([1.12, 1.13, 1.18]))
save(o, 'praise', dict(feed=(.70, 372, 950), status=(.78, 60, 1250)))
