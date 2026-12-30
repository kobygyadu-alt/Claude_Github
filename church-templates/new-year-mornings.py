"""Sky for "365 mornings": a dark sunrise photo turned into a bright, airy morning, keeping its real clouds, hills and sun.
Usage: python3 new-year-mornings.py sunrise.jpg [cutouts-folder]     Writes assets/private-mornings-sky.jpg and -tex.jpg (and -thanks.png), and prints where the sun is."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
from pathlib import Path
A = Path(__file__).parent / 'assets'; im = Image.open(sys.argv[1]).convert('RGB'); W = 2700; H = round(im.height * W / im.width); a = np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
l = a.mean(-1); b = blur(l, 40); y0 = int(H * .6); sy, sx = np.unravel_index(np.argmax(b[y0:, W // 4:3 * W // 4]), b[y0:, W // 4:3 * W // 4].shape); sy += y0; sx += W // 4; print('size', W, H, 'sun', sx, sy)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot(xx - sx, (yy - sy) * 1.15)
t = np.clip(blur(l, 1.2) / .62, 0, 1) ** .62; t = np.clip(t + .30 * np.exp(-(r / 900) ** 1.3), 0, 1)
P = [0, .22, .45, .68, .86, 1]; C = np.array([[190, 214, 240], [210, 226, 243], [243, 230, 226], [255, 230, 196], [255, 241, 212], [255, 254, 246]]) / 255; o = np.stack([np.interp(t, P, C[:, k]) for k in range(3)], -1)
glow = (.75 * np.exp(-(r / 230) ** 1.4) + .35 * np.exp(-r / 620))[..., None] * np.array([1, .90, .62]); o = 1 - (1 - o) * (1 - np.clip(glow, 0, 1))
Image.fromarray((np.clip(o, 0, 1) * 255).astype('uint8')).save(A / 'private-mornings-sky.jpg', quality=94)
# small sunrises: the same real photo, close in on the sun, in twelve colours of dawn (January cool, December warm) and one gold for Sabbaths
N = 260; TOP = [[30, 92, 158], [52, 112, 176], [84, 126, 184], [128, 120, 178], [196, 108, 136], [226, 98, 66]]; LOW = [[150, 200, 236], [180, 208, 236], [226, 198, 206], [250, 186, 160], [255, 176, 112], [255, 172, 78]]
ramp = lambda c, f: [np.interp(f * 5, range(6), [q[k] for q in c]) for k in range(3)]; strip = Image.new('RGB', (N * 13, N * 3))
for v, (half, up, fl) in enumerate(((330, .64, 0), (430, .70, 1), (250, .60, 0))):
    x0, y0_ = sx - half, round(sy - half * 2 * up); c = a[max(0, y0_):y0_ + half * 2, x0:x0 + half * 2].mean(-1); c = np.array(Image.fromarray(c).resize((N, N), Image.LANCZOS)); c = c[:, ::-1] if fl else c; c = np.clip((c - np.percentile(c, 2)) / (np.percentile(c, 97.5) - np.percentile(c, 2)), 0, 1); c = np.interp(c, [0, .35, .75, 1], [.10, .34, .56, .74])
    vv, uu = np.mgrid[0:N, 0:N] / N; g = np.hypot(uu - .5, vv - up); c = np.clip(c + .62 * np.exp(-(g / .135) ** 2.4) + .20 * np.exp(-(g / .30) ** 2), 0, 1); c = c * (1 - .50 * np.clip((vv - up - .03) / .05, 0, 1) * (1 - .55 * np.exp(-(np.abs(uu - .5) / .10) ** 2)))
    for m in range(13):
        d, w = (ramp(TOP, m / 11), ramp(LOW, m / 11)) if m < 12 else ([226, 134, 8], [255, 206, 70]); tile = np.stack([np.interp(c, [.05, .55, .84, .98], [d[k], w[k], [255, 246, 214][k], 255]) for k in range(3)], -1); strip.paste(Image.fromarray(tile.clip(0, 255).astype('uint8')), (m * N, v * N))
strip.save(A / 'private-mornings-tex.jpg', quality=95)
# the woman giving thanks: body and handkerchief were cut separately, joined here (positions fit this one picture)
if len(sys.argv) > 2:
    C = Path(sys.argv[2]); body = np.array(Image.open(C / 'crowd.png').convert('RGBA')).astype(np.float32); hk = np.array(Image.open(C / 'cloth2.png').convert('RGBA')).astype(np.float32)[..., 3]; al = body[..., 3].copy()
    from PIL import ImageDraw
    al[30:125, 760:860] = 0; cut = Image.new('L', (al.shape[1], al.shape[0]), 0); g = ImageDraw.Draw(cut); g.polygon([(805, 492), (862, 520), (850, 560), (838, 610), (836, 670), (800, 670)], fill=255); g.polygon([(1086, 462), (1122, 456), (1135, 470), (1133, 516), (1120, 503), (1100, 494)], fill=255); al *= 1 - blur(np.array(cut).astype(np.float32) / 255, 1.2)
    part = np.zeros_like(al); h = hk[:270, :372].copy(); h[145:172, 128:150] *= (np.add.outer(np.arange(145, 172), -np.arange(128, 150) * -.62) > 251); part[60:330, 330:702] = h; al = np.maximum(al, part); al = np.clip((blur(al / 255, .9) - .22) / .62, 0, 1)
    rgb = body[..., :3] / 255; rgb = np.clip(rgb, 0, 1); yy, xx = np.mgrid[0:al.shape[0], 0:al.shape[1]].astype(np.float32); d = np.hypot(xx - 640, yy - 150); cloth = np.clip((part / 255) * (rgb.min(-1) > .62), 0, 1); cloth = blur(cloth, 2)
    warm = (.34 * np.exp(-(d / 210) ** 1.6))[..., None] * np.array([1, .86, .5]) * cloth[..., None]; rgb = 1 - (1 - rgb) * (1 - warm)      # sunlight through the cloth only
    y1, y2, x1, x2 = 90, al.shape[0], 420, 1240; Image.fromarray((np.dstack([rgb, al])[y1:y2, x1:x2] * 255).clip(0, 255).astype('uint8'), 'RGBA').save(A / 'private-mornings-thanks.png'); print('thanks', x2 - x1, y2 - y1)
