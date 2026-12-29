"""Prepare a speaker's portrait for the printed photo on the table: remove the background, find the face, and size every head the same.
Skin and features are never changed.
Usage: python3 speaker.py photo.jpg [name] [--head=x,top,chin]     x, top of hair and chin as fractions, only if the face is not found
Writes assets/private-speaker-<name>.webp      Setup once: pip install "rembg[cpu]" "opencv-python-headless<5" pillow numpy"""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
here = Path(__file__).parent; args = [a for a in sys.argv[1:] if not a.startswith('--')]
src = Path(args[0]); name = re.sub(r'[^a-z0-9]+', '-', (args[1] if len(args) > 1 else src.stem).lower()).strip('-')
manual = next((a.split('=')[1] for a in sys.argv if a.startswith('--head=')), None)
im = ImageOps.exif_transpose(Image.open(src)); im.thumbnail((2600, 2600)); before = np.asarray(im.convert('RGB'))
if im.mode != 'RGBA' or np.asarray(im.getchannel('A')).min() > 200:
    from rembg import new_session, remove
    im = remove(im.convert('RGB'), session=new_session('isnet-general-use'))
a = np.asarray(im); H, W = a.shape[:2]; solid = a[..., 3] > 128
if manual: cx, top, chin = (float(v) * n for v, n in zip(manual.split(','), (W, H, H)))
else:
    import cv2
    if not hasattr(cv2, 'CascadeClassifier'): sys.exit('Install "opencv-python-headless<5", or give --head=x,top,chin')
    flat = (a[..., :3] * (a[..., 3:] / 255.) + 200 * (1 - a[..., 3:] / 255.)).astype(np.uint8); q = 700 / max(W, H); f = []
    look = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    for picture in (before, flat):           # try the original first, then the cut-out, each plain and with contrast evened out for the detector only
        g = cv2.cvtColor(cv2.resize(picture, None, fx=q, fy=q), cv2.COLOR_RGB2GRAY)
        for v in (g, cv2.equalizeHist(g)):
            for near in (6, 4, 3): f = f if len(f) else look.detectMultiScale(v, 1.05, near, minSize=(70, 70))
    if not len(f): sys.exit('No face found. Give its place: --head=x,top,chin (fractions of the photo, e.g. --head=0.5,0.08,0.45)')
    x, y, w, h = (v / q for v in max(f, key=lambda r: r[2] * r[3])); cx, chin = x + w / 2, y + h * 1.01
    rows = np.where(solid[:int(y + h * .5), int(x + w * .3):int(x + w * .7)].any(1))[0]; top = rows[0] if len(rows) else y - h * .2
N = 1200; k = N * .52 / (chin - top); left, up = cx - N / 2 / k, top - N * .14 / k                 # head is 52% of the square, hair 14% down
out = im.transform((N, N), Image.AFFINE, (1 / k, 0, left, 0, 1 / k, up), Image.BICUBIC)
out.save(here / f'assets/private-speaker-{name}.webp', quality=95); print(f'Saved assets/private-speaker-{name}.webp')
FW, FH = 1900, 1900; k2 = FH * .235 / (chin - top); full = im.transform((FW, FH), Image.AFFINE, (1 / k2, 0, cx - FW / 2 / k2, 0, 1 / k2, top - FH * .02 / k2), Image.BICUBIC)      # head and upper body, for picture backgrounds
full.save(here / f'assets/private-speaker-{name}-full.webp', quality=94)
sharp = chin - top                                                    # head height in the photo, in pixels
print(f'Head is {sharp:.0f} px tall:', 'good for the large "hero" style' if sharp >= 380 else 'fair, usable large but better small' if sharp >= 260 else 'too soft to show large, use "speakerStyle": "small"')
al = np.asarray(out)[..., 3]
if al[-8:, N // 4:N * 3 // 4].mean() < 200: print('Warning: the photo stops above the shoulders. Ask for one showing the chest.')
if al[:, :6].max() < 128 and al[-1].min() < 10: print('Note: check the shoulders in the preview.')
