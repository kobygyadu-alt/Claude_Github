"""Turns a photo into a faded backdrop for the Edition page: the subject is drawn in a soft tint, the page stays paper, and light rays stay faint.
Usage: python fade.py photo out.jpg [--y 0..1] [--x 0..1] [--tint 9fb39a]   -> out.jpg and out-status.jpg"""
import argparse, cv2, numpy as np
from pathlib import Path
p = argparse.ArgumentParser(); p.add_argument('photo'); p.add_argument('out'); p.add_argument('--y', type=float, default=.5); p.add_argument('--x', type=float, default=.7); p.add_argument('--mask', help='your own cut-out mask, when the automatic one picks up the wrong thing'); p.add_argument('--tint', default='9fb39a'); a = p.parse_args()
im = cv2.imread(a.photo); mf = Path(a.mask) if a.mask else Path(a.out).with_name('private-mask-' + Path(a.photo).stem + '.png')
if not mf.exists():
    from rembg import remove, new_session
    from PIL import Image
    remove(Image.fromarray(im[..., ::-1]), session=new_session('isnet-general-use'), only_mask=True).save(mf)
mask = cv2.imread(str(mf), 0).astype(np.float32)
mask = cv2.GaussianBlur(mask, (0, 0), 1.5).astype(np.uint8); tint = np.array([int(a.tint[i:i+2], 16) for i in (4, 2, 0)], np.float32)
for tag, W, H in (('', 2160, 2700), ('-status', 2160, 3840)):
    k = max(W / im.shape[1], H / im.shape[0]); b = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); y, x = int((b.shape[0] - H) * a.y), int((b.shape[1] - W) * a.x); b = b[y:y+H, x:x+W]
    m = cv2.resize(mask, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)[y:y+H, x:x+W].astype(np.float32) / 255
    raw = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY); g = cv2.createCLAHE(2.5, (6, 8)).apply(raw).astype(np.float32) / 255
    lo, hi = np.percentile(g[m > .5], (2, 98)); sub = np.clip((g - lo) / (hi - lo), 0, 1) ** .85
    bg = cv2.GaussianBlur(raw.astype(np.float32), (0, 0), 5); bg = np.clip((bg - np.percentile(bg, 5)) / (np.percentile(bg, 96) - np.percentile(bg, 5)), 0, 1) ** .7
    amt = m * (.12 + .88 * (1 - sub)) + (1 - m) * .20 * (1 - bg)                     # subject in full tone, surroundings barely there
    cv2.imwrite(a.out.replace('.jpg', tag + '.jpg'), (255 - (255 - tint) * amt[..., None]).astype(np.uint8), [1, 90])
