"""Eleven stones and a pair of hands: a clock face with the last stone being placed at twelve.
Usage: python3 clock.py stones.jpg stones-cutout.png hands.jpg feed|status "word,word,..."   (11 words, from one o'clock)
Both photos are turned by the same angle, with their own real shadows, so the light agrees.
Add --night for a sky of star trails turning round the clock instead of the pale table.
Or --ground=photo.jpg --name=sand to use a real surface; --ring=finger (a groove in sand) or --ring=chalk or charcoal joins the stones.
--light=1 (less on pale ground) puts a soft light on the blank stone and the ground round it, never on the hands. --final=1 takes 12 words, sets the twelfth stone in place without the hands, and lights the ring from its centre. --tight=1 makes a smaller clock with more room for the details.
Writes assets/private-clock-[night-|name-]<size>.jpg      Needs: numpy scipy pillow opencv-python-headless"""
import sys
import cv2
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import label, find_objects, gaussian_filter as blur, binary_dilation, binary_opening, binary_closing, binary_erosion
here = Path(__file__).parent
size = sys.argv[4]; words = sys.argv[5].split(','); final = '--final=1' in sys.argv; assert len(words) == 11 + final, len(words)
H, cy, R, stone, hand = dict(feed=(1350, 590, 380, 1.06, .30), status=(1920, 716, 408, 1.14, .41))[size]
if '--tight=1' in sys.argv: H, cy, R, stone, hand = dict(feed=(1350, 566, 358, 1.0, .295), status=(1920, 690, 392, 1.1, .40))[size]
if final: H, cy, R, stone, hand = dict(feed=(1350, 548, 366, 1.06, 0), status=(1920, 752, 400, 1.14, 0))[size]
D = 2; W = 1080; TURN = 38
TABLE = np.array([205, 201, 192.])
yy, xx = np.mgrid[0:H * D, 0:W * D].astype(float)
light = 1.045 - .085 * (xx / (W * D)) - .03 * (yy / (H * D))
scene = TABLE * light[..., None]
opt = dict(v[2:].split('=', 1) for v in sys.argv[6:] if v.startswith('--') and '=' in v)
night = '--night' in sys.argv; ground = opt.get('ground'); real = night or bool(ground)
if ground:
    gim = Image.open(ground).convert('RGB'); k0 = max(W * D / gim.width, H * D / gim.height); gim = gim.resize((round(gim.width * k0) + 1, round(gim.height * k0) + 1), Image.LANCZOS)
    ox, oy = (gim.width - W * D) // 2, (gim.height - H * D) // 2; scene = np.array(gim.crop((ox, oy, ox + W * D, oy + H * D))).astype(float); scene = np.clip(scene * float(opt.get('lift', 1)), 0, 250)
    g = np.random.default_rng(12); th = np.arctan2(yy / D - cy, xx / D - 540); dist = np.hypot(xx / D - 540, yy / D - cy)
    wob = sum(a * np.sin(n * th + p) for n, a, p in ((1, 3.0, .4), (2, 3.4, 1.9), (3, 2.0, 4.1), (5, 1.3, .8), (9, .7, 2.2)))
    e = dist - R - 104 - wob * .8          # the rim of the clock, just outside the stones
    if opt.get('ring') == 'finger':        # a groove with pushed-up edges, lit like the stones, from the lower left
        rough = blur(g.standard_normal((H * D, W * D)), 5); rough /= rough.std(); e = e + rough * 1.5
        hgt = -9 * np.exp(-(e / 9.5) ** 2) + 3.4 * np.exp(-((np.abs(e) - 17) / 6.5) ** 2) + rough * .5 * np.exp(-(e / 24) ** 2)
        gy, gx = np.gradient(hgt, 1 / D); scene *= (1 + np.clip(gx * .78 * -.34 - gy * -.62 * .34 * -1, -.42, .22) - .10 * np.exp(-(e / 9) ** 2))[..., None]
    if opt.get('ring') in ('chalk', 'charcoal'):         # broken, dusty line that catches on the slate's grain
        grain = scene.mean(-1) - blur(scene.mean(-1), 6); grain /= grain.std(); n2 = blur(g.standard_normal((H * D, W * D)), 1.1); n2 /= n2.std()
        press = .62 + .2 * np.sin(2 * th + 1) + .12 * np.sin(5 * th)
        line = np.exp(-(np.abs(e) / 3.6) ** 3) * np.clip(.5 + .33 * grain + .33 * n2, 0, 1) * press + .10 * np.exp(-(e / 17) ** 2)
        scene = scene * (1 - line[..., None]) + np.array([238, 236, 228.] if opt['ring'] == 'chalk' else [30, 29, 28.]) * line[..., None]
if night:
    # one long exposure: every star draws an arc round the centre of the clock, warmer as it nears twelve
    g = np.random.default_rng(2026); z = 3; sky = Image.new('RGB', (W * z, H * z)); dr = ImageDraw.Draw(sky); far = np.hypot(560, max(cy, H - cy)) + 20
    for _ in range(620):
        rad = np.sqrt(g.uniform(150 ** 2, far ** 2)); a0 = g.uniform(0, 360); span = g.uniform(16, 30); mag = min(1, g.pareto(2.2) * .34 + .10)
        if rad < 285: mag *= .35                                             # quiet behind the question
        tint = np.array([[170, 198, 240], [235, 238, 245], [250, 226, 180]][g.choice(3, p=[.5, .34, .16])], float); steps = 14
        for q in range(steps):
            a1 = a0 + span * q / steps; up = np.exp(-(((a1 + 90 + 180) % 360 - 180) / 34) ** 2)          # 0 at the sides, 1 at twelve
            c = np.clip((tint * (1 - up) + np.array([243, 190, 80.]) * up) * mag * (.25 + .75 * np.sin(np.pi * (q + .5) / steps)) * (1 + .5 * up), 0, 255)
            dr.arc([(540 - rad) * z, (cy - rad) * z, (540 + rad) * z, (cy + rad) * z], a1, a1 + span / steps + .15, fill=tuple(int(v) for v in c), width=round(z * (1.0 + 1.5 * mag)))
    sky = np.array(sky.resize((W * D, H * D), Image.LANCZOS)).astype(float); sky = blur(sky, (.9, .9, 0)) * 1.12; sky += blur(sky, (5, 5, 0)) * .7
    dist = np.hypot(xx / D - 540, yy / D - cy); t = np.clip(dist / 900, 0, 1)[..., None]
    base = np.array([30, 58, 90.]) * (1 - t) + np.array([9, 18, 32.]) * t
    glow = np.exp(-((np.hypot((xx / D - 540) * .9, yy / D - (cy - R)) / 250) ** 2))[..., None]
    calm = 1 - .84 * np.clip((yy / D - (cy + R + 95)) / 60, 0, 1)[..., None]                  # quieter behind the details
    glow = glow * .72; scene = base * (1 - glow) + np.array([122, 74, 30.]) * glow + sky * calm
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
order = [2, 0, 4, 11, 5, 8, 3, 6, 9, 7, 1] + [10] * final      # which photo stone sits at 1, 2, 3 ... 11 o'clock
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
    put(np.clip(r, 0, 1) if real else r, m, x * D, y * D, stone * .98, TURN + wob)
    if real:
        al = np.array(Image.open(sys.argv[2]))[box][..., 3] * (binary_dilation(lab[box] == lab[my, mx], iterations=5)); q2 = np.dstack([np.array(photo)[box], al.astype('uint8')])
        im = Image.fromarray(q2.astype('uint8'), 'RGBA').resize((round(w * stone * .98), round(h * stone * .98)), Image.LANCZOS).rotate(TURN + wob, expand=True, resample=Image.BICUBIC)
        bs = Image.fromarray(np.clip(scene, 0, 255).astype('uint8')); bs.paste(im, (round(x * D - im.width / 2), round(y * D - im.height / 2)), im); scene = np.array(bs).astype(float)
    solid = np.array(Image.fromarray(((lab[box] == lab[my, mx]) * 255).astype('uint8')).resize((round(w * stone * .98), round(h * stone * .98))).rotate(TURN + wob, expand=True)) > 128
    gy, gx = np.where(solid); my2, mx2 = gy.mean(), gx.mean(); run = np.where(solid[int(my2) - 14:int(my2) + 14].all(0))[0]      # widest level line through its middle
    spots.append((x + ((run[0] + run[-1]) / 2 - solid.shape[1] / 2) / D, y + (my2 - solid.shape[0] / 2) / D, (run[-1] - run[0]) / D))
if not final:
    # --- the hands and the last stone at twelve
    photo = Image.open(sys.argv[3]).convert('RGB'); u = photo.width / 2000; a = np.array(photo).astype(float); h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w] / u
    bare = ((x < 380) | (y > 1290) | ((x < 450) & (y > 900)))
    r = ratio(photo, bare & (a.min(-1) > 120))
    edge = lambda v, n: np.clip(v / n, 0, 1)
    cache = here / 'assets/private-hands-matte.png'
    if cache.exists(): matte = np.array(Image.open(cache)).astype(float) / 255
    else:
        # matte: skin and stone are warm even in shadow, the table is neutral
        warm = blur(a[..., 0], 1.5 * u) / np.clip(blur(a[..., 2], 1.5 * u), 8, 255) > 1.24
        lab2, nn = label(binary_opening(warm, iterations=round(3 * u))); big = lab2 == (np.argmax(np.bincount(lab2.ravel())[1:]) + 1)
        big = binary_closing(np.pad(big, 20, mode='edge'), iterations=round(4 * u))[20:-20, 20:-20]
        holes, nh = label(~big); sizes = np.bincount(holes.ravel()); big |= (sizes < 7000 * u * u)[holes] & (holes > 0)
        # the deep shadow beside the right hand is warm too: mark it by hand, then let GrabCut find the true edge
        hint = Image.new('L', (w, h)); dh = ImageDraw.Draw(hint)
        for poly in ([(2010, 430), (1975, 440), (1950, 462), (1925, 495), (1912, 520), (1895, 570), (1880, 620), (1865, 665), (1855, 700), (1842, 745), (1828, 790), (1815, 835), (1800, 868), (1780, 895), (1750, 925), (1722, 960), (1690, 1000), (1660, 1045), (1640, 1075), (1600, 1100), (1572, 1125), (1550, 1148), (1515, 1159), (1450, 1157), (1400, 1164), (1330, 1173), (1290, 1179), (1200, 1182), (1100, 1180), (1050, 1230), (2010, 1330)],
                     [(1382, 600), (1412, 588), (1425, 610), (1445, 630), (1465, 638), (1497, 653), (1475, 665), (1455, 690), (1430, 725), (1410, 750), (1370, 775), (1330, 800), (1295, 835), (1285, 857), (1250, 870), (1200, 893), (1191, 890), (1185, 850), (1170, 820), (1135, 768), (1150, 758), (1200, 740), (1250, 712), (1270, 690), (1300, 672), (1340, 640)],
                     [(1232, -5), (1200, 50), (1160, 110), (1145, 170), (1130, 210), (1095, 260), (1050, 330), (1000, 380), (935, 423), (915, 500), (900, 560), (880, 610), (905, 622), (950, 640), (990, 670), (1008, 692), (1050, 660), (1100, 640), (1130, 610), (1160, 570), (1200, 530), (1250, 480), (1300, 430), (1340, 385), (1400, 350), (1450, 310), (1500, 275), (1600, 235), (1700, 180), (1760, 145), (1830, 90), (1880, 40), (1930, -5)],
                     [(760, 1182), (800, 1174), (850, 1160), (900, 1141), (950, 1122), (1000, 1106), (1008, 1130), (1025, 1160), (1060, 1177), (1110, 1182), (1050, 1250), (760, 1250)]):
            dh.polygon([(px * u, py * u) for px, py in poly], fill=255)
        hint = np.array(hint) > 0
        gap = (x > 660) & (x < 740) & (y > 498) & (y < 618) & (a[..., 0] / np.clip(a[..., 2], 8, 255) < 1.22) & (a.max(-1) > 95)   # sliver of table between the fingers
        hint |= binary_dilation(gap, iterations=2); big &= ~hint
        f = 2; sm = np.array(photo.resize((w // f, h // f), Image.LANCZOS))[..., ::-1].copy(); bs = big[::f, ::f][:h // f, :w // f]
        gc = np.where(bs, 3, 2).astype('uint8'); gc[binary_erosion(bs, iterations=16, border_value=1)] = 1; gc[~binary_dilation(bs, iterations=16)] = 0
        ratio_s = warm[::f, ::f][:h // f, :w // f]; gc[(gc == 3) & ratio_s & ~binary_dilation(hint[::f, ::f][:h // f, :w // f], iterations=22)] = 1
        gc[binary_erosion(hint[::f, ::f][:h // f, :w // f], iterations=5, border_value=1)] = 0
        cv2.grabCut(sm, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
        big = np.array(Image.fromarray((((gc == 1) | (gc == 3)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) > 127
        lab2, nn = label(big); big = lab2 == (np.argmax(np.bincount(lab2.ravel())[1:]) + 1); holes, nh = label(~big); sizes = np.bincount(holes.ravel()); big |= (sizes < 1500 * u * u)[holes] & (holes > 0) & ~hint
        matte = np.clip((blur(binary_erosion(big, iterations=1, border_value=1).astype(float), 1.3 * u) - .35) / .5, 0, 1)
        Image.fromarray((matte * 255).astype('uint8')).save(cache)
    soft = edge(x, 260) * edge(1500 - y, 240) * edge(y, 260) * edge(2000 - x, 330); soft = soft * soft * (3 - 2 * soft)
    k = hand * D / u; tx, ty = 835 - 1000, 900 - 750                                # the held stone, from the photo's centre
    c, sn = np.cos(np.radians(TURN)), np.sin(np.radians(TURN)); rx, ry = tx * c + ty * sn, -tx * sn + ty * c
    hx, hy = 540 * D - rx * hand * D, (cy - R) * D - ry * hand * D
    near = np.clip(blur((matte > .5).astype(float), 42 * u) * 2.15, 0, 1)[..., None]        # beside the hands keep the photo's own shadow
    shade = np.clip(near * a / (TABLE * 1.0) + (1 - near) * r, 0, 1)
    if night: shade = shade * (1 - .25 * near)
    put(shade, np.maximum(soft, near[..., 0] * edge(1500 - y, 240)), hx, hy, k, TURN)
    if opt.get('light'):
        far = np.hypot(xx / D - 540, (yy / D - (cy - R)) * .82); fall = np.exp(-(far / 300) ** 2)[..., None]; rest = np.clip((far - 240) / 900, 0, 1)[..., None]
        lt = float(opt['light']); scene = scene * (1 + lt * (np.array([.46, .27, .12]) * fall - .42 * rest))
        blank = Image.new('L', (w, h)); ImageDraw.Draw(blank).polygon([(px * u, py * u) for px, py in [(492, 930), (525, 800), (605, 690), (715, 655), (745, 690), (830, 700), (885, 648), (955, 655),
            (1005, 710), (1055, 780), (1150, 790), (1180, 860), (1165, 905), (1050, 960), (975, 1030), (975, 1085), (900, 1135), (760, 1160), (650, 1095), (585, 1025), (495, 960)]], fill=255)
        a = np.clip(a * (1 + np.array([.25, .19, .10]) * (blur(np.array(blank).astype(float) / 255, 9 * u))[..., None]), 0, 255)
    n = (round(w * k), round(h * k)); rgba = np.dstack([a, matte * 255]).astype('uint8')
    im = Image.fromarray(rgba, 'RGBA').resize(n, Image.LANCZOS).rotate(TURN, expand=True, resample=Image.BICUBIC)
    base = Image.fromarray(np.clip(scene, 0, 255).astype('uint8')); base.paste(im, (round(hx - im.width / 2), round(hy - im.height / 2)), im)
    scene = np.array(base).astype(float)
if final:      # firelight from the middle of the circle, night at the edges
    far = np.hypot(xx / D - 540, yy / D - cy); fall = np.exp(-(far / (R * .98)) ** 2)[..., None]; rest = np.clip((far - R * .9) / 620, 0, 1)[..., None]
    dark = np.exp(-(((xx / D - 548) / 150) ** 2 + ((yy / D - cy) / 255) ** 2))[..., None]      # deep ground behind the flame, so the fire stays solid
    scene = scene * (.70 + np.array([.80, .42, .10]) * fall - .42 * rest) * (1 - .80 * dark)
# --- words in white paint pen, level so they can be read
font = here / 'fonts/ReenieBeanie.ttf'; paint = Image.new('L', (W * D, H * D)); dr = ImageDraw.Draw(paint); last = Image.new('L', (W * D, H * D)); dl = ImageDraw.Draw(last)
for (x, y, room), wd in zip(spots, words):
    px = 68 * D * stone * (1.75 if wd is words[-1] and final else 1); pen = dl if wd is words[-1] and final else dr
    f = ImageFont.truetype(str(font), round(px)); wide = dr.textlength(wd, font=f)
    f = ImageFont.truetype(str(font), round(px * min(1, room * .84 * D / wide)))
    pen.text((x * D, y * D), wd, font=f, fill=255, anchor='mm', stroke_width=round(1.1 * D), stroke_fill=255)
g = blur(rng.standard_normal((H * D, W * D)), 1.2); g /= g.std()
p = np.clip(blur(np.array(paint).astype(float) / 255, .7) * (1.0 + .07 * g), 0, 1)[..., None] * .95
scene = scene * (1 - .35 * blur(p[..., 0], 5)[..., None]) * (1 - p) + np.array([250, 247, 238.]) * p
if final:      # the last word glows
    p = np.clip(blur(np.array(last).astype(float) / 255, .7), 0, 1)[..., None]; halo = blur(p[..., 0], 11)[..., None]
    scene = scene * (1 - .62 * np.clip(blur(p[..., 0], 12) * 1.5, 0, 1)[..., None]) * (1 - p) + np.array([255, 212, 110.]) * p + np.array([120, 74, 20.]) * halo * (1 - p)
Image.fromarray(np.clip(scene, 0, 255).astype('uint8')).save(here / f"assets/private-clock-{'night-' if night else opt['name'] + '-' if ground else ''}{size}.jpg", quality=94); print('saved', size)
if '--matte' in sys.argv: Image.fromarray((matte * 255).astype('uint8')).resize((800, 600)).save(sys.argv[-1])
