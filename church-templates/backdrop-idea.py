"""Two idea-led year backdrops, 19 x 10 feet.
Usage: python3 backdrop-idea.py <photo folder> <cutouts folder> people|roots [pixels per foot, default 200]
people: the word ALTAR is made of people on their knees, and the fire burns on the T, which is shaped like an altar table
roots:  the earth cut open: the altar and the city stand above, and roots of light join them to people praying far below"""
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
from PIL import ImageDraw, ImageFont
if which == 'people':
    o = np.zeros((H, W, 3), np.float32) + arr(.050, .030, .028); r = np.hypot((xx - 1900) / 1.25, yy - 620); o = scr(o, (.50 * np.exp(-(r / 420) ** 1.3) + .20 * np.exp(-r / 1000))[..., None] * arr(1, .36, .09))
    f = ImageFont.truetype(str(C / 'Outfit-Black.ttf'), round(1050 * q)); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); gap = [0, -26, -10, -58, 4]; adv = [f.getlength(c) / q for c in 'ALTAR']; total = sum(adv) + sum(gap); x = 1900 - total / 2; base = 1480
    for c, a, g in zip('ALTAR', adv, gap):
        x += g; d.text((x * q, base * q), c, font=f, fill=255, anchor='ls')
        if c == 'T': tx = x + a / 2
        x += a
    M = np.asarray(im).astype(np.float32) / 255; top = np.where(M[:, round(tx * q)] > .5)[0][0] / q; print('letters', [round(v / q) for v in im.getbbox()], 'T centre', round(tx), 'top', round(top))
    kw, kx, ky = 3650, 135, 580; k = place(get('bd_kneel', True), kx, ky, kw); P = tone(k, [0, .22, .5, .8, 1], [arr(.16, .045, .03), arr(.40, .15, .08), arr(.80, .48, .25), arr(.99, .84, .60), arr(1, .95, .82)], .34)
    face = np.zeros((H, W, 3), np.float32) + arr(.93, .60, .27); warm = np.exp(-np.hypot((xx - tx) / 1.3, yy - top) / 1150)[..., None]; face = face * (.62 + .50 * warm); rock = place(get('b73a7f15')[1440:1700, 480:1300], 0, 0, 2400)[round(12 * q):round(740 * q), round(12 * q):round(2380 * q)].mean(-1); rock = rock / np.maximum(blur(rock, 26), .04); rock = np.concatenate([rock, rock[:, ::-1]], 1); rock = np.concatenate([rock, rock[::-1]], 0); rock = np.tile(rock, (H // rock.shape[0] + 1, W // rock.shape[1] + 1))[:H, :W]; face = face * (1 + .30 * (np.clip(rock, .55, 1.5) - 1))[..., None]; edge = np.clip(blur(k[..., 3], 9) - k[..., 3], 0, 1)[..., None]; face = face * (1 - .55 * edge); inside = over(face, P * (.80 + .30 * warm), k[..., 3])
    below = (.17 + .15 * S((yy - 1470) / 60)) * k[..., 3] * (1 - S((yy - 1760) / 240)); o = over(o, P * arr(.75, .52, .44), below); o = o * (1 - .55 * np.clip(blur(M, 26) - M, 0, 1))[..., None]; lip = np.clip(M - np.roll(M, round(7 * q), 0), 0, 1)[..., None]; o = over(o, np.clip(inside, 0, 1), M); o = scr(o, lip * arr(.55, .36, .16))
    z = 1.84; a = place(get('bd_altar', True), tx - 998 * z, top - 441 * z, 2000 * z); fm = a[..., 3] * (1 - S((yy - top + 1) / 8)) * np.clip((a[..., 0] * 1.5 - .22), 0, 1) ** .5 * np.clip((152 * z - np.abs(xx - tx)) / 16, 0, 1); o = over(o, np.clip(a[..., :3] * arr(1.08, 1.0, .9), 0, 1), np.clip(fm, 0, 1)); o = scr(o, blur(fm[..., None] * a[..., :3], 70) * .55); o = sparks(o, tx, top - 420, 120, 360, 420)
if which == 'roots':
    G = 560; line = G + 9 * noise(120, 31) + 5 * noise(36, 32) + 2.2 * noise(11, 33); line = np.repeat(line[round(300 * q)][None], H, 0); below = np.clip((yy - line) / 2 + .5, 0, 1); dep = np.clip((yy - G) / (2000 - G), 0, 1)
    c = place(get('54a204d1'), -210, -700, 4150, cv2.BORDER_REPLICATE); up = c * arr(1.02, .93, .84); dk = S((2300 - xx) / 1900) * .74 + .10; up = up * (1 - dk[..., None]) + arr(.035, .085, .13) * dk[..., None]; up = up * (1 - .55 * S((yy - 400) / 180))[..., None]
    strata = np.zeros((H, W), np.float32); g = np.random.default_rng(41); warp = 26 * noise(420, 42) + 9 * noise(130, 43)
    for per, am in ((150, .10), (62, .07), (24, .045)): strata += am * np.sin((yy + warp * 1.6) / per * 2 * np.pi * .5 + per)
    soil = place(get('09a11dd5')[780:1095, 1215:1400], 0, 0, 760); sh_ = round(1270 * q), round(744 * q); e0 = round(12 * q); t = soil[e0:sh_[0], e0:sh_[1]].mean(-1); t = t / np.maximum(blur(t, 24), .03); t = np.concatenate([t, t[:, ::-1]], 1); t = np.concatenate([t, t[::-1]], 0); t = np.tile(t, (H // t.shape[0] + 1, W // t.shape[1] + 1))[:H, :W]
    e = arr(.43, .165, .085) * (1 - dep[..., None]) ** .9 + arr(.115, .034, .030) * dep[..., None] ** .8; e = e * (1 + strata + .75 * (np.clip(t, .6, 1.5) - 1) + .05 * noise(9, 44) + .07 * noise(40, 45))[..., None]; e = e * (.62 + .38 * S((yy - line) / 46))[..., None]
    pb = np.zeros((H, W), np.float32)      # a few buried stones
    o = over(up, np.clip(e, 0, 1), below); o = o * (1 - .45 * S((1700 - xx) / 1500) * below * .6)[..., None]
    ax, k_, kx, ky, kw = 2860, .74, 1930, 1452 - 197 * .935, 1870; r = np.hypot((xx - ax) / 1.3, yy - 520); o = scr(o, ((.50 * np.exp(-(r / 260) ** 1.4) + .20 * np.exp(-r / 620)) * (1 - .55 * below))[..., None] * arr(1, .55, .18))
    heads = [(282, 197), (388, 240), (496, 247), (630, 210), (718, 266), (852, 225), (940, 242), (1105, 202), (1215, 262), (1322, 272), (1407, 279), (1515, 291), (1640, 242), (1760, 275), (1880, 291)]; hk = kw / 2000; R = np.zeros((H, W), np.float32); fine = np.zeros((H, W), np.float32)
    def draw(buf, px, py, w, a):
        for i in range(len(px) - 1): cv2.line(buf, (round(px[i] * q * 8), round(py[i] * q * 8)), (round(px[i + 1] * q * 8), round(py[i + 1] * q * 8)), float(a[i]), max(1, round(w[i] * q)), cv2.LINE_AA, 3)
    def wander(n, amp, seed): g = np.random.default_rng(seed); b = np.cumsum(g.normal(0, 1, n)); b = np.convolve(np.pad(b, 8, 'edge'), np.ones(17) / 17, 'valid'); b = b - np.linspace(b[0], b[-1], n); return amp * b / max(np.abs(b).max(), .1)
    n = 120; t = np.linspace(0, 1, n); y0 = G + 30; trunk = wander(n, 16, 77)
    for i, (hx, hy) in enumerate(heads):      # every root starts in the one trunk, leaves it at its own depth, and thins as it nears a person
        X, Y = kx + hx * hk, ky + hy * hk - 30; far = abs(X - ax) / 950; leave = .30 - .20 * far; u = np.clip((t - leave) / (1 - leave), 0, 1); px = ax + (i - 7) * 3.2 * (1 - u) + trunk * (1 - u) + (X - ax) * (u ** 1.15 * (1 - u) + u * u * (3 - 2 * u) * u); py = y0 + (Y - y0) * (t ** (1 - .22 * far)); px = px + wander(n, 26, 100 + i) * np.minimum(1, u * 3); w = 15 * (1 - u) ** 1.2 + 4.5; draw(R, px, py, w, 1 - .45 * u)
        for m in range(3):
            g3 = np.random.default_rng(900 + i * 7 + m); b = int(g3.integers(40, 104)); L = g3.uniform(50, 150); sg = np.sign(X - ax + .1) * (1 if g3.random() < .7 else -1); k2 = np.linspace(0, 1, 30); draw(fine, px[b] + sg * L * k2 ** .8 + wander(30, 9, 300 + i * 9 + m), py[b] + L * .95 * k2 ** 1.25, 4.5 * (1 - k2) + 1.2, .9 - .6 * k2)
    for i, (X, Y, lv) in enumerate([(1500, 760, .05), (980, 985, .09), (420, 1420, .13), (1260, 1330, .19), (1480, 1690, .26), (3790, 800, .07), (3760, 1130, .15)]):      # wide side roots, passing quietly behind the words
        u = np.clip((t - lv) / (1 - lv), 0, 1); px = ax + trunk * (1 - u) + (X - ax) * u ** .92 + wander(n, 30, 500 + i) * np.minimum(1, u * 4) * .4; yb = y0 + lv * 900; py = np.where(u > 0, yb + (Y - yb) * u ** 1.5, y0 + (yb - y0) * t / max(lv, .01)) + wander(n, 34, 520 + i) * np.minimum(1, u * 4); draw(fine, px, py, 11 * (1 - u) ** .9 + 1.8, .95 - .55 * u)
        for m in range(5):
            b = 34 + 15 * m; L = 80 + 46 * ((i + m) % 3); sg = np.sign(X - ax); k2 = np.linspace(0, 1, 30); draw(fine, px[b] + sg * L * k2, py[b] + L * (.9 if m % 2 else -.10) * k2 ** 1.3 + wander(30, 8, 700 + i * 7 + m), 3.6 * (1 - k2) + 1, .6 - .4 * k2)
    R = np.maximum(R, fine * .62); R = R * below; fadeL = .28 + .72 * S((xx - 1500) / 800); R = R * fadeL; o = scr(o, blur(R, 34)[..., None] * arr(1.0, .40, .08) * .95); o = scr(o, blur(R, 9)[..., None] * arr(1, .58, .16) * .75); o = over(o, np.zeros_like(o) + arr(1, .86, .50), np.clip(blur(R, 1.1), 0, 1) * .92)
    p = place(get('bd_kneel', True), kx, ky, kw); im = tone(p, [0, .22, .55, 1], [arr(.10, .03, .02), arr(.33, .12, .07), arr(.78, .47, .27), arr(1, .88, .68)], .42); hl = S((ky + 420 * hk - yy) / 260)[..., None]; im = im * (.74 + .34 * hl); o = o * (1 - .45 * blur(p[..., 3], 30))[..., None]; o = over(o, np.clip(im, 0, 1), p[..., 3] * .97)
    a = place(get('bd_altar', True), ax - 998 * k_, G + 52 - 748 * k_, 2000 * k_); sunk = 1 - S((yy - line - 2 - 9 * np.abs(noise(16, 55))) / 9); o = o * (1 - .5 * np.exp(-(((xx - ax) / 260) ** 2 + ((yy - G - 14) / 26) ** 2)))[..., None]; o = over(o, np.clip(a[..., :3] * arr(1.16, 1.0, .86), 0, 1), a[..., 3] * sunk); o = scr(o, blur(a[..., :3] * a[..., 3:] * (yy < G + 52 - 330 * k_)[..., None], 46) * .55); o = sparks(o, ax, 170, 50, 160, 140)
    o = o * (1 - .30 * S((yy - 1850) / 150))[..., None]
v = np.clip(np.hypot((xx - 1900) / 2500, (yy - 1000) / 1600) - .60, 0, 1)[..., None]; o = np.clip(o * (1 - .5 * v) * (1 + .010 * np.random.default_rng(22).standard_normal((H, W)).astype(np.float32))[..., None], 0, 1)
Image.fromarray((o * 255).astype('uint8')).save(A / f'private-backdrop-{which}.jpg', quality=95, dpi=(F / 12, F / 12)); print(which, W, H)
