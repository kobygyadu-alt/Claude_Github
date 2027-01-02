"""Year-theme backdrop pictures, 19 x 10 feet: stones | path | kneel.
Usage: python3 backdrop.py <folder with the source photos> <cutouts folder> <design> [pixels per foot, default 200]
stones: church life set into the stones of a great altar: prayer, the Word and the home at the bottom, mission at the top
path:   one dawn from the altar on the left, through the people, to the city on the right
kneel:  the people kneel towards the altar. Measurements fit the 2027 pictures."""
import sys, numpy as np, cv2
from PIL import Image
from pathlib import Path
U, C, which = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; F = float(sys.argv[4]) if len(sys.argv) > 4 else 200; W, H = round(19 * F), round(10 * F); q = F / 200; A = Path(__file__).parent / 'assets'
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * q); scr = lambda a, b: 1 - (1 - a) * (1 - np.clip(b, 0, 1)); S = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / q
load = lambda n: np.asarray(Image.open(U / f'{n}-image.jpg').convert('RGB')).astype(np.float32) / 255
def place(im, x, y, w, edge=cv2.BORDER_CONSTANT):      # put a picture (or cut-out) on the full canvas: left, top, width in 200-per-foot units
    k = w * q / im.shape[1]; M = np.float32([[k, 0, x * q], [0, k, y * q]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=edge)
cut = lambda n: np.asarray(Image.open(C / f'{n}.png').convert('RGBA')).astype(np.float32) / 255
def over(o, im, a): return o * (1 - a[..., None]) + im * a[..., None]
rng = np.random.default_rng(7)
def noise(s, seed): g = np.random.default_rng(seed).standard_normal((int(2000 / s) + 3, int(3800 / s) + 3)).astype(np.float32); return cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
def sparks(o, x0, y0, n, up, wide):
    d = np.zeros((H, W), np.float32)
    for _ in range(n):
        t = rng.random() ** .8; x, y, r = x0 + rng.normal(0, 40 + wide * t), y0 - up * t, rng.uniform(1.4, 4.2) * (1 - .5 * t); cv2.circle(d, (round(x * q), round(y * q)), max(1, round(r * q)), float(1 - .6 * t), -1, cv2.LINE_AA)
    return scr(scr(o, blur(d, 9)[..., None] * np.array([1.6, .6, .15], np.float32)), blur(d, 1)[..., None] * np.array([1, .78, .42], np.float32))
if which == 'stones':      # the real altar photo, very large; church life is set into the faces of its own stones (outlines in units of a 2000-wide photo)
    Z, ox, oy = 2.80, -70, -186; alt = place(load('b83657cd'), ox, oy, 2000 * Z, cv2.BORDER_REPLICATE); g = alt.mean(-1); o = alt.copy()
    faces = [      # outline, photo, and the part of the photo to show (left, top, right, bottom as fractions)
        ([(820, 474), (900, 482), (962, 465), (1120, 462), (1152, 474), (1150, 500), (1118, 514), (1000, 519), (900, 526), (838, 515), (818, 495)], '09a11dd5', .245, .40, .90, .66),
        ([(1160, 474), (1195, 456), (1288, 442), (1304, 460), (1290, 488), (1230, 496), (1162, 490)], '54a204d1', .46, .40, .94, .66),
        ([(816, 534), (880, 531), (970, 531), (986, 545), (989, 572), (975, 594), (905, 604), (850, 595), (814, 576)], 'a80f15db', .235, .225, .80, .64),
        ([(1126, 522), (1190, 516), (1262, 502), (1277, 535), (1258, 560), (1180, 574), (1126, 584)], '438bfa56', .10, .17, .92, .62),
        ([(782, 642), (850, 612), (980, 611), (1000, 650), (1008, 682), (996, 728), (932, 746), (850, 735), (790, 712), (778, 675)], 'b419fd3e', .18, .13, .86, .62),
        ([(1020, 652), (1064, 598), (1110, 592), (1172, 594), (1207, 650), (1204, 700), (1150, 732), (1092, 744), (1052, 700)], 'c1f0d426', .08, .17, .80, .86),
        ([(1196, 606), (1250, 568), (1290, 588), (1306, 650), (1290, 677), (1252, 683), (1212, 652)], '19c0a209', .22, .36, .62, .84)]
    from PIL import ImageDraw
    fire = np.exp(-(np.hypot(xx - (998 * Z + ox), (yy - (430 * Z + oy)) * 1.1) / 900) ** 1.2)
    for pts, n, a, b, c, d in faces:
        P = np.array(pts, np.float32); m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([((x * Z + ox) * q, (y * Z + oy) * q) for x, y in pts], fill=255); m = np.array(m).astype(np.float32) / 255; m = np.clip((blur(m, 13) - .30) / .62, 0, 1); m = S(m)
        im = np.asarray(Image.open(U / f'{n}-image.jpg').convert('RGB')).copy(); z = im.shape[1]; mk = np.zeros(im.shape[:2], np.uint8)
        for X, Y, R in {'b419fd3e': [(867, 557, 13)]}.get(n, []): cv2.circle(mk, (round(X * z / 1932), round(Y * z / 1932)), round(R * z / 1932), 255, -1)
        im = (cv2.inpaint(im, mk, 7, cv2.INPAINT_TELEA) if mk.any() else im).astype(np.float32) / 255
        x0, y0 = P.min(0) * Z + (ox, oy); x1, y1 = P.max(0) * Z + (ox, oy); h, w = im.shape[:2]; k = max((x1 - x0) / ((c - a) * w), (y1 - y0) / ((d - b) * h)); M = np.float32([[k * q, 0, ((x0 + x1) / 2 - (a + c) / 2 * w * k) * q], [0, k * q, (y0 - b * h * k) * q]]); pic = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        grain = np.clip(blur(g, 1.2) / np.maximum(blur(g, 16), .03), .6, 1.5); form = np.clip(blur(g, 30) / max(float((blur(g, 30) * m).sum() / m.sum()), .05), .72, 1.3); lum = pic.mean(-1, keepdims=True); pic = lum + (pic - lum) * .80;
        pic = np.where(pic > .5, .5 + (pic - .5) * .42, pic) * np.array([1.04, .95, .82], np.float32) * (1 + .38 * (grain - 1) + .55 * (form - 1))[..., None] * (.98 + .16 * fire)[..., None]; o = over(o, np.clip(pic, 0, 1), m * .93)
    o = scr(o, (.20 * fire)[..., None] * np.array([1, .55, .18], np.float32)); dark = S((2150 - xx) / 1900) * (1 - S((yy - 1120) / 500)); dark = np.maximum(dark, .55 * S((620 - yy) / 620) * S((2600 - xx) / 900)); navy = np.array([.045, .085, .19], np.float32); o = o * (1 - .80 * dark[..., None]) + navy * .80 * dark[..., None]
    left = S((1750 - xx) / 1000) * S((yy - 900) / 500); o = o * (1 - .35 * left)[..., None]; o = sparks(o, 1000 * Z + ox, 300, 90, 330, 260); gl = o.mean(-1, keepdims=True); o = np.clip(gl + (o - gl) * 1.05, 0, 1)
if which == 'path':
    walk, alt, city = load('09a11dd5'), load('b83657cd'), load('54a204d1'); wx, wy, ww = 560, 500, 3700; o = place(walk, wx, wy, ww, cv2.BORDER_REPLICATE); e0 = round(wx * q) + 2; per = round(330 * q); col = np.arange(e0)[::-1]; col = np.abs((col + per) % (2 * per) - per); o[:, :e0] = o[:, e0 + per - col]; hz = wy + .365 * ww / 2.333
    ax, ay, aw = -985, hz - .432 * 2950 / 2.333, 2950; al = place(alt, ax, ay, aw, cv2.BORDER_REFLECT_101); cx, cw = 1180, 3000; cy = hz + 26 - .507 * cw / 2.333; ci = place(city, cx, cy, cw)
    ci = ci * np.array([1.06, .98, .90], np.float32); far = S((xx - 2440) / 420) * S((yy - hz + 250) / 130) * S((hz + 235 - yy) / 120); o = over(o, ci, far * .96)
    up = 1 - S((yy - hz + 250) / 240); t = np.clip(yy / (hz - 40), 0, 1); skyc = np.stack([np.interp(t, [0, .45, .72, .84, .93, 1], v) for v in ([.05, .10, .25, .60, .95, 1.0], [.10, .17, .25, .43, .70, .84], [.24, .34, .40, .40, .44, .58])], -1); bright = S((o.mean(-1) - .34) / .22); o = over(o, skyc.astype(np.float32), up * np.maximum(bright, 1 - S((yy - 560) / 200)))
    px, py = ax + .4355 * aw, ay + .168 * aw; d = np.hypot(xx - px, (yy - py) * 1.25); patch = np.repeat(al[:, round(1290 * q):round(1440 * q)].mean(1, keepdims=True), W, 1); keep = 1 - np.clip(blur(place(cut('bd_altar'), ax, ay, aw)[..., 3], 2), 0, 1); al = over(al, patch, (1 - S((d - 70) / 150)) * keep)
    gr = S((yy - 1600) / 130) * (1 - S((xx - 470) / 420)); soft = blur(o, 34); tex = 1 + .050 * noise(3, 11) + .045 * noise(9, 12) + .05 * cv2.resize(np.random.default_rng(13).standard_normal((int(2000 / 9), int(3800 / 90))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); o = over(o, np.clip(soft * tex[..., None], 0, 1), gr)
    left = 1 - S((xx - 800 - 26 * noise(260, 3)) / 190); al = al * np.array([1.10, 1.0, .94], np.float32); sk = 1 - S((yy - hz + 250) / 240); al = over(al, skyc.astype(np.float32), sk * (1 - np.clip(place(cut('bd_altar'), ax, ay, aw)[..., 3], 0, 1))); o = over(o, al, left * (1 - S((yy - 1610) / 150)))
    sun = (wx + .617 * ww, wy + .17 * ww / 2.333 + 40); r = np.hypot(xx - sun[0], (yy - sun[1]) * 1.1); o = scr(o, ((.55 * np.exp(-(r / 300) ** 1.4) + .30 * np.exp(-r / 900)) * (.06 + .94 * S((yy - 830) / 190)))[..., None] * np.array([1, .84, .52], np.float32))
    fx, fy = ax + .506 * aw, ay + .44 * aw / 2.333; r = np.hypot(xx - fx, yy - fy); o = scr(o, (.34 * np.exp(-r / 300))[..., None] * np.array([1, .6, .22], np.float32)); o = sparks(o, fx, fy - 200, 70, 420, 120)
    g = o.mean(-1, keepdims=True); o = np.clip(g + (o - g) * 1.06, 0, 1) * np.array([1.03, .995, .955], np.float32); v = S((yy - 1620) / 420)[..., None]; o = o * (1 - .45 * v)
if which == 'kneel':
    base = np.array([1, .985, .955], np.float32); r = np.hypot((xx - 3270) / 1.15, yy - 1180); o = np.zeros((H, W, 3), np.float32) + base; warm = (.95 * np.exp(-(r / 620) ** 1.4) + .42 * np.exp(-r / 1300))[..., None]; o = o * (1 - warm * np.array([.0, .16, .50], np.float32)); cloudy = blur(noise(420, 2) + .5 * noise(200, 4), 40); o = o * (1 - np.clip(cloudy, 0, 2)[..., None] * np.array([.004, .010, .026], np.float32)); fl = S((yy - 1500) / 300)[..., None]; o = o * (1 - fl * np.array([.030, .052, .105], np.float32))
    kx, ky, kw = -20, 820, 2880; im = place(load('cf926c52'), kx, ky, kw); k = place(cut('bd_kneel'), kx, ky, kw); inb = S((kx + kw - 20 - xx) / 160) * S((yy - 1480) / 160) * S((ky + kw / 2.333 - 10 - yy) / 90); sh = np.clip(im.mean(-1) / .865, .55, 1); sh = 1 - (1 - sh) * 1.5 * inb * (1 - k[..., 3]); o = o * sh[..., None] ** np.array([1, 1.05, 1.15], np.float32)
    lit = np.exp(-(np.clip(3200 - xx, 0, None) / 1500) ** 1.2)[..., None]; o = over(o, np.clip(k[..., :3] * (1 + lit * np.array([.07, .015, -.07], np.float32)), 0, 1), k[..., 3])
    a = place(cut('bd_altar'), 1690, 672, 3150); con = blur(a[..., 3] * np.clip((yy - 1500) / 200, 0, 1), 26); con = np.roll(con, round(34 * q), 0); el = np.exp(-(((xx - 3262) / 580) ** 2 + ((yy - 1852) / 62) ** 2)); o = o * (1 - np.clip(con * .35 + el * .55, 0, .8)[..., None] * np.array([.8, .9, 1], np.float32)); st = S((yy - 1335) / 40)[..., None]; fl2 = (1 - st) * np.clip((a[..., :1] - .45) / .25, 0, 1); a[..., :3] = a[..., :3] * (1 - fl2) + np.clip(a[..., :3] * np.array([1.02, .86, .46], np.float32), 0, 1) * fl2; c = a[..., :3] * (1 - st) + np.clip(a[..., :3] * 1.42 + .035, 0, 1) * st; o = over(o, np.clip(c, 0, 1), a[..., 3]); o = sparks(o, 3280, 1050, 60, 480, 150)
o = np.clip(o + (np.random.default_rng(1).standard_normal((H, W, 1)) * .008), 0, 1); Image.fromarray((o * 255).astype('uint8')).save(A / f'private-backdrop-{which}.jpg', quality=95, dpi=(F / 12, F / 12)); print(which, W, H)
