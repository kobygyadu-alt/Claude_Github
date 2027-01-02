"""Year-theme backdrop, 19 x 10 feet, message first: photos sit quietly behind the words in one deep colour.
Usage: python3 backdrop-tone.py <photo folder> <cutouts folder> ember|dawn|emerald [pixels per foot, default 200]
ember: people kneel on the left towards the altar on the right   dawn: everyone walks back to the altar on the horizon   emerald: the Word and the home on either side, the altar fire behind
The middle is kept calm for the words; nothing important sits low in the centre, where the pulpit stands."""
import sys, numpy as np, cv2
from PIL import Image
from pathlib import Path
U, C, which = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; F = float(sys.argv[4]) if len(sys.argv) > 4 else 200; W, H = round(19 * F), round(10 * F); q = F / 200; A = Path(__file__).parent / 'assets'
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * q); scr = lambda a, b: 1 - (1 - a) * (1 - np.clip(b, 0, 1)); S = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); arr = lambda *v: np.array(v, np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / q; over = lambda o, im, a: o * (1 - a[..., None]) + im * a[..., None]
def get(n, cut=False): return np.asarray(Image.open(C / f'{n}.png').convert('RGBA') if cut else Image.open(U / f'{n}-image.jpg').convert('RGB')).astype(np.float32) / 255
def place(im, x, y, w, edge=cv2.BORDER_CONSTANT): k = w * q / im.shape[1]; return cv2.warpAffine(im, np.float32([[k, 0, x * q], [0, k, y * q]]), (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=edge)
def tone(im, stops, cols, keep):      # one colour world: brightness picks the colour, a little of the photo's own colour stays
    l = np.clip(im[..., :3].mean(-1), 0, 1); d = np.stack([np.interp(l, stops, [c[k] for c in cols]) for k in range(3)], -1).astype(np.float32); return d * (1 - keep) + im[..., :3] * keep
def noise(s, seed): return cv2.resize(np.random.default_rng(seed).standard_normal((int(2000 / s) + 3, int(3800 / s) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
def sparks(o, x0, y0, n, up, wide, seed=7):
    g = np.random.default_rng(seed); d = np.zeros((H, W), np.float32)
    for _ in range(n): t = g.random() ** .8; cv2.circle(d, (round((x0 + g.normal(0, 40 + wide * t)) * q), round((y0 - up * t) * q)), max(1, round(g.uniform(1.5, 4.6) * (1 - .5 * t) * q)), float(1 - .6 * t), -1, cv2.LINE_AA)
    return scr(scr(o, blur(d, 9)[..., None] * arr(1.6, .6, .15)), blur(d, 1)[..., None] * arr(1, .78, .42))
def altar(o, x, y, w, stops, cols, keep, strength=1, flame=1):      # stones take the colour; the fire keeps its own
    a = place(get('bd_altar', True), x, y, w); k = w / 2000; fire = (1 - S((yy - y - 437 * k) / (26 * k))) * np.clip((a[..., 0] - .30) / .3, 0, 1); t = tone(a, stops, cols, keep); c = t * (1 - fire[..., None]) + np.clip(a[..., :3] * arr(1.05, .93, .8), 0, 1) * fire[..., None]; m = a[..., 3] * (strength * (1 - fire) + flame * fire)
    cx, cy = x + 998 * k, y + 300 * k; r = np.hypot(xx - cx, yy - cy); o = scr(o, (.50 * np.exp(-(r / (330 * k)) ** 1.5) + .26 * np.exp(-r / (560 * k)))[..., None] * arr(1, .48, .14)); return over(o, c, m)
calm = lambda cx, cy, a, b: np.exp(-(((xx - cx) / a) ** 2 + ((yy - cy) / b) ** 2) ** 1.3)
if which == 'ember':
    deep, mid, lite = arr(.13, .016, .035), arr(.36, .045, .055), arr(.90, .56, .40); g = np.clip(1 - np.hypot((xx - 3250) / 2900, (yy - 900) / 1500), 0, 1)[..., None]; o = deep * (1 - g) + mid * 1.15 * g
    hill = place(get('b83657cd'), -950, 330, 5600, cv2.BORDER_REPLICATE); hl = tone(hill, [0, .35, .7, 1], [deep * .6, mid * .9, arr(.62, .16, .09), arr(.9, .45, .2)], .06); side = S((xx - 1500) / 1500); o = over(o, hl, .50 * (.25 + .75 * side) * (1 - .75 * calm(1900, 850, 1250, 700)))
    k = place(get('bd_kneel', True), -85, 900, 2620); ky = (yy - 900) / 1.31; kx = np.interp(ky, [0, 325, 345, 400, 520, 530, 588, 598, 660, 690, 760], [667, 667, 638, 652, 670, 684, 680, 664, 662, 655, 655]).astype(np.float32); fade = 1 - S(((xx + 85) / 1.31 - kx) / 3); im = tone(k, [0, .25, .6, 1], [deep * .5, arr(.34, .07, .055), arr(.72, .34, .20), arr(.88, .58, .38)], .46); rim = np.clip(blur(k[..., 3], 1) - np.roll(blur(k[..., 3], 1), round(-9 * q), 1), 0, 1); o = over(o, im, k[..., 3] * fade * .86); o = scr(o, (rim * fade * .30)[..., None] * arr(1, .55, .22))
    o = o * (1 - .6 * np.exp(-(((xx - 3395) / 430) ** 2 + ((yy - 1700) / 60) ** 2)))[..., None]; o = altar(o, 2200, 800, 2400, [0, .2, .5, 1], [deep * .4, arr(.25, .05, .05), arr(.62, .25, .17), arr(.95, .62, .42)], .28, .92, .96); o = sparks(o, 3398, 1060, 110, 860, 220)
    o = o * (1 - .42 * calm(1900, 800, 980, 560))[..., None]; end = deep * .75
if which == 'dawn':
    deep, mid = arr(.020, .070, .155), arr(.045, .19, .33); ww, ox, oy = 5000, -560, 452; w = place(get('09a11dd5'), ox, oy, ww, cv2.BORDER_REPLICATE); o = tone(w, [0, .3, .62, .85, 1], [deep * .55, arr(.05, .16, .25), arr(.20, .34, .42), arr(.50, .45, .36), arr(.62, .50, .34)], .20)
    hz = oy + 313 * 2.5; t = np.clip(yy / hz, 0, 1)[..., None]; sky = deep * (1 - t) ** .8 + mid * t * 1.1; r = np.hypot((xx - 1900) / 1.7, yy - hz + 40); sky = scr(sky, (.62 * np.exp(-(r / 300) ** 1.35) + .22 * np.exp(-r / 620))[..., None] * arr(1, .56, .20)); up = 1 - S((yy - hz + 40) / 150); br = S((w.mean(-1) - .42) / .2); o = over(o, sky, np.maximum(up, br * (1 - S((yy - hz - 60) / 120))))
    a = np.zeros((H, W, 3), np.float32); crowd = 1 - S((yy - 1290) / 34); b = altar(o.copy(), 1900 - 998 * .54, 946, 1080, [0, .2, .5, 1], [deep * .3, arr(.08, .09, .12), arr(.34, .26, .22), arr(.8, .6, .42)], .40, 1, 1); o = over(o, b, crowd); o = scr(o, (.34 * np.exp(-(np.hypot((xx - 1900) / 2.2, yy - 1290) / 190) ** 1.5))[..., None] * arr(1, .58, .22)); o = sparks(o, 1900, 1010, 60, 380, 170)
    sh = S((yy - 1250) / 500)[..., None]; o = o * (1 - .18 * sh); o = o * (1 - .30 * S((700 - yy) / 700))[..., None]; end = deep * .7
if which == 'emerald':
    deep, mid = arr(.006, .085, .062), arr(.012, .21, .145); g = np.clip(1 - np.hypot((xx - 1900) / 2300, (yy - 1000) / 1500), 0, 1)[..., None]; o = deep * (1 - g) + mid * g; P = ([0, .25, .6, 1], [deep * .45, arr(.02, .15, .10), arr(.22, .44, .30), arr(.62, .74, .50)], .20)
    e = place(get('c1f0d426'), -520, 330, 1900, cv2.BORDER_REPLICATE); o = over(o, tone(e, *P), .80 * (1 - S((xx - 640) / 560)) * S((yy - 330) / 420))
    f = place(get('b419fd3e'), 2370, 480, 1760, cv2.BORDER_REPLICATE); o = over(o, tone(f, *P), .80 * S((xx - 2560) / 520) * S((yy - 470) / 420))
    st = place(get('b83657cd'), -2660, -830, 9150, cv2.BORDER_REPLICATE); m = place(get('bd_altar', True), -2660, -830, 9150)[..., 3]; low = S((yy - 1120) / 260) * np.exp(-((xx - 1900) / 1150) ** 4); o = over(o, tone(st, [0, .2, .5, 1], [deep * .5, arr(.035, .16, .11), arr(.27, .43, .28), arr(.74, .78, .48)], .14), .92 * low * m)
    fl = place(get('bd_altar', True), 1900 - 998 * 2.1, 1200 - 437 * 2.1, 4200); fm = fl[..., 3] * np.clip((fl[..., 0] - .35) / .3, 0, 1) * (1 - S((yy - 1185) / 60)); o = over(o, tone(fl, [0, .4, .7, 1], [deep, arr(.20, .22, .05), arr(.50, .36, .07), arr(.72, .52, .14)], .18), .0 * fm); r = np.hypot((xx - 1900) / 1.5, yy - 1050); o = scr(o, (.30 * np.exp(-(r / 620) ** 1.4))[..., None] * arr(1, .70, .18)); o = sparks(o, 1900, 640, 120, 620, 420)
    o = o * (1 - .30 * calm(1900, 820, 1000, 520))[..., None]; end = deep * .8
low = S((yy - 1480) / 620)[..., None]; k_ = .42 if which == 'emerald' else .60; o = o * (1 - k_ * low) + end * k_ * low; v = np.clip(np.hypot((xx - 1900) / 2350, (yy - 950) / 1500) - .55, 0, 1)[..., None]; o = o * (1 - .55 * v)
o = np.clip(o * (1 + .014 * noise(2.2, 21) + .010 * np.random.default_rng(22).standard_normal((H, W)).astype(np.float32))[..., None], 0, 1)      # soft paper grain, good for matte print
Image.fromarray((o * 255).astype('uint8')).save(A / f'private-backdrop-{which}.jpg', quality=95, dpi=(F / 12, F / 12)); print(which, W, H)
