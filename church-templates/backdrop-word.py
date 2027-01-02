"""Backdrops where Scripture shapes the lettering, 19 x 10 feet.
Usage: python3 backdrop-word.py <photo folder> <cutouts folder> repaired|place [pixels per foot, default 200]
repaired: 1 Kings 18:30. The title is carved in a broken stone; every crack is mended with gold
place:    Genesis 13:4. A hand-cut alphabet, drawn here, where the words of the theme are the stones of the altar (writes assets/private-place-*.png and place.svg)"""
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
if which == 'repaired':
    big = ImageFont.truetype(str(C / 'Cinzel-900.ttf'), round(956 * q)); mid = ImageFont.truetype(str(C / 'Cinzel-900.ttf'), round(262 * q)); sm = ImageFont.truetype(str(C / 'Cinzel-900.ttf'), round(139 * q)); T = Image.new('L', (W, H)); d = ImageDraw.Draw(T); T2 = Image.new('L', (W, H)); d2 = ImageDraw.Draw(T2)
    def line(dr, s, f, cx, base, track, kern={}):
        w = sum(f.getlength(c) for c in s) + track * q * (len(s) - 1) + sum(kern.values()) * q; x = cx * q - w / 2
        for i, c in enumerate(s): x += kern.get(i, 0) * q; dr.text((x, base * q), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + track * q
    line(d, 'BACK TO THE', mid, 1900, 566, 30); line(d, 'ALTAR', big, 1900, 1298, 6, {1: -16, 3: -72, 4: -10}); line(d2, 'BUILDING SPIRITUAL', sm, 1900, 1480, 9); line(d2, 'FOUNDATION FOR MISSION', sm, 1900, 1646, 9); M = np.asarray(T).astype(np.float32) / 255; M2 = np.asarray(T2).astype(np.float32) / 255; print('title', [round(v / q) for v in T.getbbox()], 'line 2', [round(v / q) for v in T2.getbbox()])
    g = np.random.default_rng(12); cx, cy = 1850, 900; sites = []
    for ring, n in ((150, 4), (460, 7), (880, 9), (1400, 11), (2000, 12), (2650, 13)):
        a0 = g.uniform(0, 6.28)
        for i in range(n): a = a0 + (i + g.uniform(-.28, .28)) / n * 2 * np.pi; rr = ring * g.uniform(.84, 1.16); sites.append((cx + rr * np.cos(a) * 1.15, cy + rr * np.sin(a) * .80))
    P = np.array([p for p in sites if -500 < p[0] < 4300 and -450 < p[1] < 2450], np.float32); wx = xx + 17 * noise(120, 91) + 6 * noise(44, 92) + 1.1 * noise(14, 93); wy = yy + 17 * noise(120, 94) + 6 * noise(44, 95) + 1.1 * noise(14, 96); D1 = np.full((H, W), 1e9, np.float32); D2 = D1.copy(); I1 = np.zeros((H, W), np.int32); I2 = I1.copy()
    for i, (px, py) in enumerate(P):
        dd = np.hypot(wx - px, wy - py); a = dd < D1; b = (~a) & (dd < D2); D2 = np.where(a, D1, np.where(b, dd, D2)); I2 = np.where(a, I1, np.where(b, i, I2)); D1 = np.where(a, dd, D1); I1 = np.where(a, i, I1)
    gap = np.hypot(P[I1, 0] - P[I2, 0], P[I1, 1] - P[I2, 1]); ed = (D2 ** 2 - D1 ** 2) / np.maximum(2 * gap, 1); rc = np.hypot((xx - cx) / 1.15, (yy - cy) / .8)
    n_ = len(P); far = np.clip(np.hypot(P[:, 0] - cx, P[:, 1] - cy) / 900, .25, 1); sx, sy, rot = g.normal(0, 1, n_) * 11 * far, g.normal(0, 1, n_) * 9 * far, g.normal(0, 1, n_) * .0052; lit = 1 + g.normal(0, .020, n_)
    X = xx + sx[I1] + rot[I1] * (yy - P[I1, 1]); Y = yy + sy[I1] - rot[I1] * (xx - P[I1, 0]); warp = lambda im: cv2.remap(im, (X * q).astype(np.float32), (Y * q).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    L = warp(M); calm_ = S((yy - 1340) / 50) * (1 - S((yy - 1850) / 60)); badge = np.exp(-(((xx - 1900) / 560) ** 6 + ((yy - 165) / 190) ** 6)); L2 = M2      # the small lines stay whole so they can be read
    vein = np.abs(noise(520, 31) + .55 * noise(230, 32) + .28 * noise(95, 33) + .12 * noise(40, 34)); vein = np.exp(-(vein / .05) ** 1.0) * np.clip(.4 + .5 * noise(400, 35), 0, 1); rough = .5 * noise(3, 36) + .6 * noise(8, 37) + .6 * noise(26, 38); cloud = noise(600, 39) + .5 * noise(240, 40)
    stone = arr(.945, .915, .860) * (1 + .020 * cloud + .013 * rough)[..., None]; stone = stone * (1 - vein[..., None] * arr(.05, .062, .078)); k = place(get('bd_kneel', True), -40, 800, 3880); km = warp(k[..., 3] * 1.0); kl = warp(k[..., :3].mean(-1)); rel = blur(km, 7) * 15 + blur(kl * km, 2.6) * 30; gy, gx = np.gradient(rel); rel = np.clip((-gx * .6 - gy * .8) * q, -1, 1); stone = stone * (1 - .050 * km[..., None] * (1 - kl[..., None])) * (1 + .15 * rel[..., None])      # the praying church, in low relief in the stone itself
    light = 1.045 - .16 * np.clip(np.hypot((xx - 1500) / 2500, (yy - 500) / 1700), 0, 1) ** 1.6; stone = stone * (light * lit[I1].astype(np.float32))[..., None]
    for LL, dep, col in ((L, 11, arr(.335, .030, .062)), (L2, 4, arr(.335, .030, .062))):      # carved and filled with deep wine
        sh = np.clip(LL - np.roll(np.roll(LL, round(dep * q), 0), round(dep * .7 * q), 1), 0, 1); hi = np.clip(np.roll(np.roll(LL, round(4 * q), 0), round(3 * q), 1) - LL, 0, 1); ink = col * (1 + .05 * rough + .05 * cloud)[..., None] * (1 - .52 * blur(sh, 2.5))[..., None] * (1.10 - .22 * (yy[..., None] / 2000)); stone = over(stone, ink, LL); stone = scr(stone, hi[..., None] * .35)
    o = stone; quiet = 1 - np.maximum(.86 * calm_ * np.exp(-((xx - 1900) / 1440) ** 6), badge); wid = (3.6 + 12.5 * np.exp(-rc / 700) + 2.4 * np.clip(noise(170, 97), -1, 2)) * quiet; hair = (hash_ := ((I1 * 7 + I2 * 7 + np.abs(I1 - I2)) % 5 == 0) & (rc > 700)); wid = np.clip(wid, 0, 30); wid = np.where(quiet < .1, 0, np.where(quiet < .5, np.minimum(wid, 2.0), wid)); hair = hair & (quiet > .1); wid = np.where(hair, 1.3, wid); near = np.exp(-np.clip(ed - wid, 0, None) / 9) * (ed > wid) * np.clip(quiet * 1.3 - .25, 0, 1); o = o * (1 - .30 * near)[..., None]
    u = np.clip(ed / np.maximum(wid, .01), 0, 1); gm = np.clip((wid - ed) / 1.3 + .5, 0, 1) * (wid > .5); ht = np.sqrt(np.clip(1 - u * u, 0, 1)) * wid * .85 + .5 * noise(18, 98); ht = blur(ht, 1.2); gy, gx = np.gradient(ht); gx, gy = gx * q, gy * q; nz = 1 / np.sqrt(1 + gx * gx + gy * gy); dif = np.clip((-gx * .5 - gy * .7 + .75) * nz, 0, 1.4); spec = np.clip((-gx * .42 - gy * .62 + .9) * nz / 1.18, 0, 1) ** 16
    gold = np.stack([np.interp(dif, [0, .35, .75, 1.15, 1.4], v) for v in ([.34, .66, .90, .99, 1], [.17, .41, .655, .83, .95], [.035, .10, .215, .42, .70])], -1); gold = scr(gold, (spec * .55)[..., None] * arr(1, .95, .78)); gold = np.where(hair[..., None], arr(.50, .42, .34), gold); o = over(o, gold.astype(np.float32), gm); o = scr(o, (blur(gm * (rc < 900), 22) * .10)[..., None] * arr(1, .72, .25))
    o = np.clip(o * (1 + .006 * np.random.default_rng(22).standard_normal((H, W)).astype(np.float32))[..., None], 0, 1); Image.fromarray((o * 255).astype('uint8')).save(A / 'private-backdrop-repaired.jpg', quality=95, dpi=(F / 12, F / 12)); print('repaired', W, H, 'pieces', len(P))
if which == 'place':
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    def cutout(w, h, *cuts): p = box(0, 0, w, h); return p.difference(unary_union(cuts)) if cuts else p
    tri = lambda *p: Polygon(p)
    def corner(x, y, r, kx, ky):      # a quarter round taken off a corner; kx, ky point inwards
        t = np.linspace(0, np.pi / 2, 20); return Polygon([(x, y)] + [(x + kx * r * (1 - np.sin(a)), y + ky * r * (1 - np.cos(a))) for a in t])
    def glyph(c, w, h, s):
        r = min(.42 * w, .30 * h); R = [corner(w, 0, r, -1, 1), corner(w, h, r, -1, -1)]; L_ = [corner(0, 0, r, 1, 1), corner(0, h, r, 1, -1)]; m = w / 2
        if c == 'A': return cutout(w, h, tri((-1, -1), (.27 * w, -1), (-1, .80 * h)), tri((w + 1, -1), (.73 * w, -1), (w + 1, .80 * h)), tri((m, .24 * h), (m + s * .95, .56 * h), (m - s * .95, .56 * h)), box(m - s * .62, .76 * h, m + s * .62, h + 1))
        if c == 'B': return cutout(w, h, *R, box(.36 * w, .28 * h - s / 2, .66 * w, .28 * h + s / 2), box(.36 * w, .72 * h - s / 2, .68 * w, .72 * h + s / 2), tri((w + 1, .5 * h - s * 1.1), (.80 * w, .5 * h), (w + 1, .5 * h + s * 1.1)))
        if c == 'C': return cutout(w, h, *L_, corner(w, 0, r * .6, -1, 1), corner(w, h, r * .6, -1, -1), box(.42 * w, .5 * h - s * .9, w + 1, .5 * h + s * .9), box(.42 * w, .30 * h, .42 * w + s, .70 * h))
        if c == 'D': return cutout(w, h, *R, box(m - s / 2, .25 * h, m + s / 2, .75 * h))
        if c == 'E': return cutout(w, h, box(.42 * w, .335 * h - s / 2, w + 1, .335 * h + s / 2), box(.42 * w, .665 * h - s / 2, w + 1, .665 * h + s / 2))
        if c == 'F': return cutout(w, h, box(.44 * w, .31 * h - s / 2, w + 1, .31 * h + s / 2), box(.50 * w, .66 * h, w + 1, h + 1))
        if c == 'G': return cutout(w, h, *L_, corner(w, 0, r * .6, -1, 1), box(.42 * w, .36 * h - s / 2, w + 1, .36 * h + s / 2), box(.42 * w, .36 * h, .42 * w + s, .70 * h), box(.42 * w, .70 * h - s, .68 * w, .70 * h))
        if c == 'H': return cutout(w, h, box(m - s * .62, -1, m + s * .62, .36 * h), box(m - s * .62, .64 * h, m + s * .62, h + 1))
        if c == 'I': return cutout(w, h)
        if c == 'K': return cutout(w, h, tri((.44 * w, -1), (.60 * w, -1), (.44 * w, .40 * h)), tri((.44 * w, h + 1), (.60 * w, h + 1), (.44 * w, .60 * h)), tri((w + 1, .20 * h), (.74 * w, .5 * h), (w + 1, .80 * h)))
        if c == 'L': return cutout(w, h, box(.50 * w, -1, w + 1, .64 * h))
        if c == 'M': return cutout(w, h, tri((m - s * 1.25, -1), (m + s * 1.25, -1), (m, .44 * h)), box(.29 * w - s / 2, .38 * h, .29 * w + s / 2, h + 1), box(.71 * w - s / 2, .38 * h, .71 * w + s / 2, h + 1))
        if c == 'N': return cutout(w, h, tri((.64 * w - s * .9, -1), (.64 * w + s * .5, -1), (.64 * w + s * .5, .62 * h)), tri((.36 * w + s * .9, h + 1), (.36 * w - s * .5, h + 1), (.36 * w - s * .5, .38 * h)))
        if c == 'O': return cutout(w, h, *R, *L_, box(m - s / 2, .27 * h, m + s / 2, .73 * h))
        if c == 'P': return cutout(w, h, corner(w, 0, r, -1, 1), box(.38 * w, .32 * h - s / 2, .66 * w, .32 * h + s / 2), box(.50 * w, .66 * h, w + 1, h + 1))
        if c == 'R': return cutout(w, h, corner(w, 0, r, -1, 1), box(.37 * w, .29 * h - s / 2, .66 * w, .29 * h + s / 2), box(m - s * .5, .70 * h, m + s * .5, h + 1), tri((w + 1, .56 * h - s * 1.0), (.82 * w, .56 * h), (w + 1, .56 * h + s * 1.0)))
        if c == 'S': return cutout(w, h, corner(0, 0, r, 1, 1), corner(w, h, r, -1, -1), corner(w, 0, r * .5, -1, 1), corner(0, h, r * .5, 1, -1), box(.40 * w, .335 * h - s / 2, w + 1, .335 * h + s / 2), box(-1, .665 * h - s / 2, .60 * w, .665 * h + s / 2))
        if c == 'T': return cutout(w, h, box(-1, .36 * h, .255 * w, h + 1), box(.745 * w, .36 * h, w + 1, h + 1))
        if c == 'U': return cutout(w, h, corner(0, h, r, 1, -1), corner(w, h, r, -1, -1), box(m - s * .6, -1, m + s * .6, .66 * h))
        raise KeyError(c)
    wide = dict(I=.50, M=1.42, L=.86, T=1.0, E=.90, F=.90, A=1.14, O=1.08, G=1.06, N=1.08, H=1.06, B=1.02, D=1.04)
    def course(text, x0, x1, y0, y1, s, gap, word):      # letters share the row so that it is exactly as wide as the stone should be
        un = sum(wide.get(c, 1) for c in text if c != ' '); fixed = sum(word if c == ' ' else 0 for c in text) + gap * sum(1 for a, b in zip(text, text[1:]) if a != ' ' and b != ' '); k = (x1 - x0 - fixed) / un; x = x0; out = []
        for i, c in enumerate(text):
            if c == ' ': x += word; continue
            w = wide.get(c, 1) * k; p = glyph(c, w, y1 - y0, s); rr = min(7, s * .22); p = p.buffer(-rr).buffer(2 * rr).buffer(-rr); polys = p.geoms if hasattr(p, 'geoms') else [p]; path = ''
            for pg in polys:
                for ring in [pg.exterior, *pg.interiors]: path += 'M' + 'L'.join(f'{a + x:.1f} {b + y0:.1f}' for a, b in ring.coords) + 'Z'
            out.append(path); x += w + (gap if i + 1 < len(text) and text[i + 1] != ' ' else 0)
        return out
    rows = [('slab', course('BACK TO THE', 930, 2870, 500, 760, 34, 13, 66)), ('body', course('ALTAR', 1080, 2720, 790, 1400, 58, 20, 0)), ('base', course('BUILDING SPIRITUAL', 930, 2870, 1430, 1604, 21, 9, 50)), ('base', course('FOUNDATION FOR MISSION', 760, 3040, 1634, 1808, 21, 9, 50))]
    (A / 'place.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3800 2000">' + ''.join(f'<g class="{c}">' + ''.join(f'<path fill-rule="evenodd" d="{p}"/>' for p in ps) + '</g>' for c, ps in rows) + '</svg>')
    k = get('bd_kneel', True); k = k[:, :, :]; hh, ww = k.shape[:2]; l = cv2.bilateralFilter(k[..., :3].mean(-1), 9, .10, 7); l = cv2.GaussianBlur(l, (0, 0), 1.2)
    for side, x in (('left', -130), ('right', 2905)):      # printed like a linocut, in flat inks: elders on the left, the young on the right, all facing the altar
        v = 1.45 * 2000 * q / ww; M_ = np.float32([[v, 0, x * q], [0, v, 728 * q]]); fl = (lambda a: a) if side == 'left' else (lambda a: a[:, ::-1]); al = cv2.warpAffine(fl(k[..., 3]).copy(), M_, (W, H), flags=cv2.INTER_CUBIC); lm = blur(cv2.warpAffine(fl(l).copy(), M_, (W, H), flags=cv2.INTER_CUBIC), 1.5) + .012 * noise(4, 5)
        if side == 'left': ky = (yy - 728) / 1.45; kx = np.interp(ky, [0, 325, 345, 400, 520, 530, 588, 598, 660, 690, 760], [667, 667, 638, 652, 670, 684, 680, 664, 662, 655, 655]).astype(np.float32); al = al * (1 - S(((xx - x) / 1.45 - kx) / 3))
        st = lambda t, e=.012: np.clip((lm - t) / e + .5, 0, 1)[..., None]; col = arr(.20, .035, .090) * (1 - st(.19)) + arr(.56, .13, .10) * st(.19) * (1 - st(.37)) + arr(.86, .33, .14) * st(.37) * (1 - st(.60)) + arr(.985, .80, .52) * st(.60) * (1 - st(.745)) + arr(1, .955, .86) * st(.745); a_ = np.clip((blur(al, 1.5) - .42) / .16, 0, 1); rgba = np.dstack([col, a_]); Image.fromarray((np.clip(rgba, 0, 1) * 255).astype('uint8'), 'RGBA').save(A / f'private-place-{side}.png')
    print('place', W, H)
