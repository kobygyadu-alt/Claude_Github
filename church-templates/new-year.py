"""Happy New Year: the church doors stand open and the first light writes the year down the aisle.
Usage: python3 new-year.py photo.jpg 2027 font.ttf      Writes assets/private-newyear-feed.jpg and -status.jpg
The photo: from the centre aisle, low, doors open. Measurements below are for a 1600 x 2000 frame."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as blur
from pathlib import Path
A = Path(__file__).parent / 'assets'; im = Image.open(sys.argv[1]).convert('RGB'); year = sys.argv[2]
Q = 1.4; W, H = int(1600 * Q), int(2000 * Q); src = np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / Q; VX, VY = 800, 985              # where the floor lines meet
def poly(pts, soft):
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(x * Q, y * Q) for x, y in pts], fill=255); return blur(np.array(m).astype(np.float32) / 255, soft * Q)
door = poly([(640, 632), (962, 632), (968, 1122), (634, 1122)], 5); opening = poly([(716, 645), (883, 645), (883, 1118), (716, 1118)], 4)
def build(k, size):
    a = src ** 1.08; lum = a.mean(-1, keepdims=True)
    # night in the room: cool and dark, so the doorway is the only light
    far = np.hypot((xx - 800) / 1.05, (yy - 900) / 1.0); near = np.exp(-(far / 520) ** 2)[..., None]
    night = (a * .55 + lum * .45) * np.array([.43, .49, .68], np.float32); a2 = night * (1 - near) + a * (near * .86 + .0)
    up = np.clip((640 - yy) / 150, 0, 1)[..., None]; a2 = a2 * (1 - up) + np.minimum(night * .80, .20 + night * .12) * up
    d = door[..., None]; a2 = a2 * (1 - d) + np.clip(src * np.array([1.06, 1.0, .92]), 0, 1) * d
    # the aisle: keep the terrazzo's own texture, relight it
    aisle = poly([(642, 1128), (958, 1128), (1036, 1190), (1196, 1330), (1392, 1500), (1640, 1760), (1640, 2040), (-40, 2040), (-40, 1760), (208, 1500), (404, 1330), (566, 1190)], 12)[..., None]
    low = np.stack([blur(src[..., c], 26 * Q) for c in range(3)], -1); tex = np.clip(src / np.maximum(low, .02), .55, 1.6); tex = 1 + (tex.mean(-1, keepdims=True) - 1) * .8
    dy = np.maximum(yy - VY, 1); fall = np.exp(-((yy - 1120) / 400).clip(0) ** 1.1)[..., None]; side = np.exp(-(((xx - VX) / dy) / .62) ** 2)[..., None]
    floor = tex * (np.array([.105, .088, .098]) + np.array([.62, .42, .20]) * fall * side * 1.05 + np.array([.52, .38, .20]) * (np.exp(-((yy - 1120).clip(0) / 120) ** 2) + .30 * np.exp(-((yy - 1120).clip(0) / 330) ** 2))[..., None] * side)
    # the year, laid flat on the floor
    f = ImageFont.truetype(sys.argv[3], 1000); t = Image.new('L', (2600, 1200)); g = ImageDraw.Draw(t); [g.text((330 + i * 645, 600), c, font=f, fill=255, anchor='mm') for i, c in enumerate(year)]; b = t.getbbox(); t = np.array(t.crop(b)); h, w = t.shape
    y0, y1 = 1275, 1639; kt = k * 1.26; pts = np.float32([[VX - kt * (y0 - VY), y0], [VX + kt * (y0 - VY), y0],      # slightly wider at the top than strict perspective, so it reads easily
        [VX + k * (y1 - VY) + 52, y1], [VX - k * (y1 - VY) + 52, y1]]) * Q
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), pts); m = cv2.warpPerspective(t, M, (W, H), flags=cv2.INTER_AREA).astype(np.float32) / 255
    soft = np.clip((yy - y0) / (y1 - y0), 0, 1); m = m * (1 - soft) + blur(m, 1.6 * Q) * soft                           # sunlight softens as it travels
    heat = np.clip((yy - y0) / (y1 - y0), 0, 1)[..., None]; sun = np.array([1.05, .93, .70]) * (1 - heat) + np.array([1.0, .74, .36]) * heat
    g1 = src.mean(-1); cast = np.clip(blur(g1, 5 * Q) / np.maximum(blur(g1, 75 * Q), .04), .5, 1.12); cast = 1 + (cast - 1) * np.clip((640 - xx) / 200, 0, 1) * .75      # the real shadows of the chairs and door still cross the light
    lit = np.clip(tex ** 1.15 * sun * cast[..., None], 0, 1); mm = m[..., None] * .97; floor = floor * (1 - .35 * blur(m, 20 * Q)[..., None] * (1 - mm)) ; floor = floor * (1 - mm) + lit * mm
    o = a2 * (1 - aisle) + floor * aisle
    add = blur(m, 13 * Q)[..., None] * np.array([.12, .07, .022]) * (1 - mm * .7) + blur(m, 60 * Q)[..., None] * np.array([.20, .11, .04]); o = 1 - (1 - np.clip(o, 0, 1)) * (1 - np.clip(add, 0, 1))
    # glow and shafts from the doorway
    ang = np.arctan2(xx - 800, yy - 760); r = np.hypot(xx - 800, yy - 830); shaft = (.5 + .5 * np.sin(ang * 17 + 1.2) * np.sin(ang * 7.3 + .4)) * np.exp(-(ang / .95) ** 2) * np.exp(-r / 620) * np.clip((yy - 700) / 300, 0, 1)
    glow = .34 * np.exp(-(r / 230) ** 1.6) + .13 * np.exp(-r / 420) + .16 * shaft * (1 - m); o = 1 - (1 - o) * (1 - np.clip(glow, 0, 1)[..., None] * np.array([1, .74, .42]))
    rng = np.random.default_rng(2027); dust = np.zeros((H, W), np.float32)
    for _ in range(230):
        x, y = rng.normal(800, 230), rng.uniform(700, 1500); s = rng.uniform(.5, 1.7) * Q; X, Y, R = int(x * Q), int(y * Q), int(4 * s) + 2
        if R < X < W - R and R < Y < H - R: v, u = np.mgrid[-R:R + 1, -R:R + 1]; dust[Y - R:Y + R + 1, X - R:X + R + 1] += np.exp(-(u * u + v * v) / (2 * s * s)) * rng.uniform(.08, .42)
    o = 1 - (1 - o) * (1 - np.clip(dust, 0, 1)[..., None] * np.array([1, .84, .58])); return np.clip(o, 0, 1)
base = np.array([9, 13, 24]) / 255
for name, k, ph, s, oy, top, end in (('feed', .93, 1350, .675, -62, 0, 1288), ('status', .83, 1920, .87, 40, 1, 1780)):
    a = build(k, name); w = round(1600 * s * 2.6); h = round(2000 * s * 2.6); a = np.array(Image.fromarray((a * 255).astype('uint8')).resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    PW, PH = round(1080 * 2.6), round(ph * 2.6); c = np.ones((PH, PW, 3), np.float32) * base; x0 = (w - PW) // 2; y = round(oy * 2.6); ya, yb = max(0, y), min(PH, y + h); c[ya:yb] = a[ya - y:yb - y, x0:x0 + PW]
    Y = (np.arange(PH) / 2.6)[:, None, None]; fade = np.clip((end - 4 - Y) / 175, 0, 1); fade = fade * fade * (3 - 2 * fade)
    if top: f2 = np.clip((Y - oy - 2) / 190, 0, 1); fade = fade * f2 * f2 * (3 - 2 * f2)
    c = c * fade + base * (1 - fade); Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).save(A / f'private-newyear-{name}.jpg', quality=95); print(name, PW, PH)
