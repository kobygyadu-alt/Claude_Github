"""Three more idea-led year backdrops, 19 x 10 feet.
Usage: python3 backdrop-more.py <photo folder> <cutouts folder> gap|inside|twelve [pixels per foot, default 200]
gap:    a wall of altar stones with one piece missing, shaped like a person on their knees; the light comes through it
inside: bright page; within one praying elder we see the mission
twelve: a working backdrop: twelve stones, one laid each month (stones=1..12 as a fifth argument sets how many are laid)"""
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
elder = lambda x, y, w: place(get('elder', True), x, y, w)
if which == 'gap':
    src = get('b73a7f15'); plain = [(462, 1478, 852, 1850), (932, 1478, 1344, 1850), (300, 915, 590, 1430), (1198, 930, 1500, 1430), (500, 560, 850, 800), (940, 560, 1290, 800)]      # only the blocks without carving
    g = np.random.default_rng(3); l = np.zeros((H, W), np.float32) + .035; wx, wy = noise(90, 65) * 9 + noise(28, 66) * 5 + noise(9, 67) * 2, noise(90, 68) * 9 + noise(28, 69) * 5 + noise(9, 70) * 2; y0 = -70; n = 0
    while y0 < 2000:
        hh = g.uniform(350, 430); x0 = -g.uniform(60, 420)
        while x0 < 3800:
            bw = g.uniform(520, 860); a, b, c, d = plain[n % 6 if n % 11 else (n + 2) % 6]; n += 1; cr = src[b:d, a:c].mean(-1); cr = cr[:, ::-1] if g.random() < .5 else cr; cr = cr[::-1] if g.random() < .25 else cr; cr = cr / np.maximum(cv2.GaussianBlur(cr, (0, 0), 90), .04); sx, sy = (bw + 60) / cr.shape[1], (hh + 60) / cr.shape[0]; t = cv2.warpAffine(cr, np.float32([[sx * q, 0, (x0 - 30) * q], [0, sy * q, (y0 - 30) * q]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            X, Y = xx + wx, yy + wy; dx, dy = np.abs(X - x0 - bw / 2) - bw / 2 + 8 + 34, np.abs(Y - y0 - hh / 2) - hh / 2 + 8 + 34; sd = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - 34; m_ = np.clip(.5 - sd / 2.5, 0, 1); bev = S(-sd / 34); top_ = np.clip((Y - y0) / hh, 0, 1); tone_ = g.uniform(.34, .46) * (1.12 - .24 * top_) * (.45 + .55 * bev); l = l * (1 - m_) + np.clip(t * tone_, 0, 1) * m_; x0 += bw
        y0 += hh
    ex, ey, ew = 2290, 150, 1100; e = elder(ex, ey, ew); m = np.clip((blur(e[..., 3], 3) - .35) / .3, 0, 1); cx, cy = ex + .52 * ew, ey + .42 * ew * 2912 / 1800
    o = np.stack([np.interp(l, [0, .2, .45, .8], v) for v in ([.02, .10, .27, .52], [.018, .075, .195, .40], [.022, .066, .160, .32])], -1).astype(np.float32); ang = np.arctan2(yy - cy, xx - cx); r = np.hypot(xx - cx, (yy - cy) * .92)
    near = np.exp(-(np.clip(r - 420, 0, None) / 560) ** 1.1); o = o * (.50 + 1.25 * near)[..., None] * (1 + near[..., None] * arr(.45, .10, -.25)); o = o * (1 - .46 * S((2150 - xx) / 1500))[..., None]
    wob = noise(40, 61) * 2.6 + noise(10, 62) * 1.3; rough = cv2.remap(m, ((xx + wob) * q).astype(np.float32), ((yy + np.roll(wob, 40, 0)) * q).astype(np.float32), cv2.INTER_LINEAR); thick = np.zeros_like(rough)
    for t in range(1, 15): thick = np.maximum(thick, np.roll(np.roll(rough, round(-t * 2.2 * q), 1), round(t * 1.5 * q), 0))
    lip = np.clip(thick - rough, 0, 1)[..., None]; lit = .55 + .45 * S((cy - yy) / 500 + .5); o = over(o, (arr(.95, .56, .22) * (.75 + .35 * (l[..., None] / .42)) * lit[..., None]), lip[..., 0] * .95)
    d = np.clip(r / 620, 0, 1)[..., None]; light = arr(1, .985, .90) * (1 - S(d * 1.1)) + arr(1, .80, .38) * S(d * 1.1); o = over(o, light, rough)
    rays = np.zeros((H, W), np.float32); B = cv2.resize(rough * 1.0, (W // 4, H // 4), interpolation=cv2.INTER_AREA); acc = np.zeros_like(B)
    for z in np.linspace(1, 1.75, 46): acc += cv2.warpAffine(B, np.float32([[z, 0, cx * q / 4 * (1 - z)], [0, z, cy * q / 4 * (1 - z)]]), (B.shape[1], B.shape[0])) * (1.85 - z)
    rays = cv2.resize(acc / 46, (W, H), interpolation=cv2.INTER_CUBIC); o = scr(o, (rays * .62 * (1 - .75 * rough))[..., None] * arr(1, .66, .26)); o = scr(o, (blur(rough, 60) * .55 * (1 - rough))[..., None] * arr(1, .58, .18)); o = scr(o, (S((r - 200) / -900 + 1) * .10)[..., None] * arr(1, .6, .2)); g = np.random.default_rng(64); dust = np.zeros((H, W), np.float32)
    for _ in range(170): a, rr = g.uniform(0, 6.28), 500 + 700 * g.random(); cv2.circle(dust, (round((cx + np.cos(a) * rr) * q), round((cy + np.sin(a) * rr * .9) * q)), max(1, round(g.uniform(1.2, 3.4) * q)), float(g.uniform(.15, .6)), -1, cv2.LINE_AA)
    o = scr(o, blur(dust, 1)[..., None] * arr(1, .8, .45)); o = o * (1 - .35 * S((yy - 1700) / 300))[..., None]
if which == 'inside':
    base = arr(.975, .955, .915); o = np.zeros((H, W, 3), np.float32) + base; o = o * (1 - .030 * np.clip(noise(300, 71), -1, 2) - .010 * noise(60, 72))[..., None]; r = np.hypot((xx - 2900) / 1.2, yy - 900); o = over(o, np.zeros_like(o) + arr(1, .985, .945), np.exp(-(r / 1000) ** 1.6))
    ex, ey, ew = 2250, 18, 1215; e = elder(ex, ey, ew); m = e[..., 3]; hh = ew * 2912 / 1800; city = place(get('54a204d1'), 1560, 250, 2500, cv2.BORDER_REFLECT_101); walk = place(get('09a11dd5'), 1700, 810, 2260, cv2.BORDER_REFLECT_101); mix = S((yy - 985) / 130); inner = over(city, walk, mix); inner = np.clip(inner * arr(1.10, 1.0, .90) * 1.06, 0, 1)
    g = e[..., :3].mean(-1); face = 1 - S((yy - ey - .205 * hh) / (.085 * hh)); K = ew / 350; X = (xx - ex) / K + 40; Y = (yy - ey) / K + 185; arm = np.maximum(S((X - 196) / 26) * S((Y - 432) / 12) * (1 - S((Y - 482) / 8)), S((X - 306) / 14) * S((Y - 396) / 12) * (1 - S((Y - 472) / 10))); c = e[..., :3]; sat = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), .02); skin = S((sat - .24) / .14); arm = arm * blur(skin, 2); feet = S((Y - 628) / 14) * (1 - S((X - 128) / 14)) * blur(skin, 2)
    keep = np.clip(np.maximum(face, np.maximum(arm * .96, feet * .9)), 0, 1); fold = np.clip(g / np.maximum(blur(g * m, 60) / np.maximum(blur(m, 60), .05), .05), .7, 1.25); inner = np.clip(inner * (1 + .55 * (fold - 1))[..., None], 0, 1); edge = np.clip(1 - blur(m, 16), 0, 1) * m; inner = scr(inner, (edge * .55)[..., None] * arr(1, .86, .62)); body = over(inner, np.clip(e[..., :3] * arr(1.06, 1.0, .94), 0, 1), keep)
    sh = np.roll(np.roll(blur(m, 46), round(26 * q), 0), round(-20 * q), 1); o = o * (1 - .13 * sh * (1 - m))[..., None]; gs = np.exp(-(((xx - ex - 560) / 620) ** 2 + ((yy - 1940) / 34) ** 2)); o = o * (1 - .22 * gs)[..., None]; o = over(o, body, m)
if which == 'twelve':
    laid = int(sys.argv[5]) if len(sys.argv) > 5 else 12; r = np.hypot((xx - 2750) / 1.35, yy - 760); o = np.zeros((H, W, 3), np.float32) + arr(.030, .075, .105); o = o + np.exp(-(r / 1150) ** 1.5)[..., None] * arr(.070, .120, .135); o = o * (1 + .05 * noise(260, 81) + .03 * noise(70, 82))[..., None]; fl = S((yy - 1745) / 40); o = o * (1 - .45 * fl)[..., None]
    k = 1900 / 2160; ox, oy = 1800, 1775 - 1450 * k; f = ImageFont.truetype(str(C / 'Outfit-Black.ttf'), round(64 * q)); names = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(); pos = [(262, 1257), (672, 1285), (1080, 1253), (1482, 1265), (1888, 1268), (468, 971), (880, 980), (1284, 960), (1688, 979), (676, 691), (1090, 680), (1500, 686)]; fx, fy = ox + 1090 * k, oy + 520 * k
    if laid == 12: o = scr(o, (.55 * np.exp(-(np.hypot((xx - fx) / 1.2, yy - fy + 130) / 330) ** 1.3) + .22 * np.exp(-np.hypot(xx - fx, yy - fy) / 900))[..., None] * arr(1, .52, .16))
    allm = np.zeros((H, W), np.float32)
    for i in range(12):
        st = np.asarray(Image.open(C / f'stone{i:02d}.png')).astype(np.float32) / 255; s_ = place(st, ox, oy, 1900); a = s_[..., 3]; ix, iy = ox + pos[i][0] * k, oy + pos[i][1] * k; t = Image.new('L', (W, H)); ImageDraw.Draw(t).text((ix * q, (iy + 6) * q), names[i], font=f, fill=255, anchor='mm'); t = np.asarray(t).astype(np.float32) / 255
        if i < laid:
            sh = np.clip(np.roll(blur(a, 20), round(18 * q), 0) * .5, 0, 1); o = o * (1 - sh * (1 - a))[..., None]; c = s_[..., :3]; gl = np.exp(-np.hypot(xx - fx, yy - fy) / 620) * (1.0 if laid == 12 else .25); c = np.clip(c * arr(1.02, .92, .80) * (.80 + .55 * gl)[..., None], 0, 1); calm_ = np.clip(blur(t, 20) * 2.2, 0, 1)[..., None] * .55; c = c * (1 - calm_ * .55); o = over(o, c, a); hi = np.clip(np.roll(t, round(3 * q), 0) - t, 0, 1)[..., None]; o = over(o, np.zeros_like(o) + arr(1, .86, .58), t * a * .96); o = o * (1 - .35 * hi)
        else:
            line = np.clip(blur(a, 2.2) * (1 - blur(a, 2.2)) * 4, 0, 1); o = scr(o, (line * .50)[..., None] * arr(.75, .88, .95)); o = scr(o, (t * .42)[..., None] * arr(.75, .88, .95))
    if laid == 12:
        z = 1.62; F_ = place(get('bd_altar', True), fx - 998 * z, fy - 437 * z + 6, 2000 * z); fm = F_[..., 3] * (1 - S((yy - fy - 4) / 16)) * np.clip(F_[..., 0] * 1.5 - .22, 0, 1) ** .5 * np.clip((150 * z - np.abs(xx - fx)) / 16, 0, 1); o = over(o, np.clip(F_[..., :3] * arr(1.06, 1, .9), 0, 1), np.clip(fm, 0, 1)); o = scr(o, blur(fm[..., None] * F_[..., :3], 60) * .5); o = sparks(o, fx, fy - 380, 90, 420, 240)
if which != 'inside': v = np.clip(np.hypot((xx - 1900) / 2500, (yy - 1000) / 1600) - .60, 0, 1)[..., None]; o = o * (1 - .5 * v)
o = np.clip(o * (1 + .009 * np.random.default_rng(22).standard_normal((H, W)).astype(np.float32))[..., None], 0, 1); tag = which + (f'-{laid}' if which == 'twelve' and laid < 12 else '')
Image.fromarray((o * 255).astype('uint8')).save(A / f'private-backdrop-{tag}.jpg', quality=95, dpi=(F / 12, F / 12)); print(tag, W, H)
