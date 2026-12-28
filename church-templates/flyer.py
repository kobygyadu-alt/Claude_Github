#!/usr/bin/env python3
"""One command from a short brief to finished flyers.
  python3 flyer.py briefs/private-<name>.json      see briefs/example.json for the form
Makes the feed and status flyers in output/finished/, named <date>_<Event>_<Topic>_<Feed or Status>.jpg,
and a small output/private-<name>-preview.jpg, then prints a short report."""
import json, subprocess, sys, os, re, datetime, importlib.util as iu
from pathlib import Path
if len(sys.argv) < 2: sys.exit(__doc__)
src = Path(sys.argv[1]).resolve(); START = Path.cwd(); R = Path(__file__).resolve().parent; os.chdir(R)
need = {'numpy': 'numpy', 'PIL': 'pillow', 'cv2': 'opencv-python-headless>=4.8,<5', 'segno': 'segno>=1.6,<2', 'zxingcpp': 'zxing-cpp>=2.2,<4'}   # OpenCV 5 dropped the face finder
def pip(*p): subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', '--root-user-action=ignore', *p], check=True, stderr=subprocess.DEVNULL)
miss = [v for k, v in need.items() if not iu.find_spec(k)]
if not miss:
    import cv2
    if not hasattr(cv2, 'CascadeClassifier'): pip(need['cv2']); os.execv(sys.executable, [sys.executable, str(R / 'flyer.py'), str(src), *sys.argv[2:]])
if miss: pip(*miss)
import numpy as np, cv2, segno, zxingcpp
from PIL import Image, ImageFont, ImageOps
notes = []
b = json.loads(src.read_text()); slug = 'private-' + re.sub(r'^private-', '', src.stem)

def node(*names):
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    p = subprocess.run(['node', 'build.mjs', *names], capture_output=True, text=True, env=env)
    if p.returncode: sys.exit('BUILD FAILED\n' + p.stderr[-900:])
    notes.extend(l for l in p.stdout.splitlines() if '⚠' in l)
def write(name, c): (R / 'content' / f'{name}.json').write_text(json.dumps(c, ensure_ascii=False)); return name

# ── headline: set it, close the lines up until just before they touch, and find the pocket for the gold tab
def headline(lines, mid, strict):
    f = ImageFont.truetype('fonts/InterTight.ttf', 200); f.set_variation_by_axes([800])
    tw = round((f.getlength(mid) - .03 * 200 * len(mid)) * 41 / 200) + 38 if mid else 0
    n = len(lines); tight = [.16] * max(n - 1, 1); high = 506
    for step in range(12):
        name = write(slug + '-ink', dict(template='headline-layer', lines=lines, gaps='/'.join(f'{g:.2f}' for g in tight), high=high, png=True)); node(name)
        a = np.asarray(Image.open(f'output/{name}.png').convert('RGB')); k = a.shape[1] / 1080
        m = [(255 - a[..., i]) for i in range(n)]; near = np.ones((9, 9), np.uint8); hit = False
        for i in range(n - 1):
            if (cv2.dilate(m[i], near) > 90)[m[i + 1] > 90].any(): tight[i] += .06; hit = True
        ink = np.max(m, 0); spot = None
        low = np.where((ink[:, :int((900 if strict else 570) * k)] > 90).any(1))[0][-1] / k   # tails such as p and y must clear the text below
        if low > 724: high -= max(6, low - 720); hit = True
        if mid and not hit:
            s = cv2.resize(ink, (1080, 1350), interpolation=cv2.INTER_AREA); I = cv2.integral((s > 60).astype(np.uint8)); i = n - 2 if n > 1 else 0
            foot = np.where((cv2.resize(m[i], (1080, 1350)) > 90).sum(1) > 40)[0].max(); th, pad = 62, 7; cand = []
            if n > 1:
                for y in range(foot - 60, foot + 60, 2):
                    for x in range(78, 854 - tw, 3):
                        x0, y0, x1, y1 = x - pad, y - pad, x + tw + pad, y + th + pad; over = I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]
                        if over <= 25: cand.append((abs(y - foot), -x, x, y))
            if cand: spot = min(cand, key=lambda c: (c[0] // 14, c[1])); spot = [spot[2], spot[3] - 212, tw]
            else: tight[i] += .06; hit = n > 1
        best = (ink, spot, k)
        if not hit: break
    ink, spot, k = best
    page = np.asarray(Image.open('assets/page/blank.jpg').convert('L').resize((ink.shape[1], ink.shape[0]), Image.LANCZOS)).astype(np.float32); grain = page / cv2.GaussianBlur(page, (0, 0), 25)
    ys = np.where((ink > 90).any(1))[0]; low = 718 - ys[-1] / k                      # a shallow headline sits lower, close to what follows
    drop = int(max(0, min(low, 70))); ink = np.roll(ink, int(drop * k), 0)
    rgb = np.array([58, 88, 128], np.float32) * np.clip(1 + (grain[..., None] - 1) * 1.7, .8, 1.2)
    out = np.dstack([rgb.clip(0, 255), ink]).astype(np.uint8)[:int(760 * k)]; p = f'photos/{slug}-headline.webp'
    Image.fromarray(out, 'RGBA').save(p, quality=92, alpha_quality=96)
    if mid and n > 1 and not spot: notes.append('⚠ no clean space for the tab: shorten it or change the line breaks')
    if spot: spot[1] += drop
    if low > 130: notes.append('⚠ headline is shallow: use shorter lines so it fills the space')
    return p, spot

# ── photo: cut out if needed, then measure the head so every face is the same size
def photo(path):
    p = next((q for q in (Path(path), R / path, R / 'photos' / path, START / path, src.parent / path) if q.is_file()), Path(path))
    if not p.is_file(): sys.exit(f'Photo not found: {path}')
    im = ImageOps.exif_transpose(Image.open(p)); im.thumbnail((2400, 2400))
    if im.mode != 'RGBA' or np.asarray(im.getchannel('A')).min() > 200:
        dst = R / 'photos' / (p.stem + '-cut.webp')
        if dst.exists() and dst.stat().st_mtime > p.stat().st_mtime: im = Image.open(dst).convert('RGBA')
        else:
            if not iu.find_spec('rembg'): pip('rembg[cpu]', need['cv2'])
            from rembg import remove, new_session
            im = remove(im.convert('RGB'), session=new_session('birefnet-portrait' if b.get('fineCutout') else 'isnet-general-use')); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 40)).getbbox()); im.save(dst, quality=93)
        p = dst
    a = np.asarray(im); W, H = im.size; al = a[..., 3] > 128; flat = (a[..., :3] * (a[..., 3:] / 255.) + 200 * (1 - a[..., 3:] / 255.)).astype(np.uint8)
    q = 700 / max(W, H); g = cv2.cvtColor(cv2.resize(flat, None, fx=q, fy=q), cv2.COLOR_RGB2GRAY)
    f = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml').detectMultiScale(cv2.equalizeHist(g), 1.05, 5, minSize=(60, 60))
    if not len(f): notes.append(f'⚠ no face found in {p.name}: check its size in the preview'); return str(p), [.5, .03, .40, H / W], 1.5
    x, y, w, h = [v / q for v in max(f, key=lambda r: r[2] * r[3])]; band = al[:int(y + h * .5), int(x + w * .3):int(x + w * .7)]
    top = np.where(band.any(1))[0]; top = top[0] if len(top) else y - h * .2; chin = y + h * 1.01
    row = np.where(al[int(y + h * .45)])[0]; cx = (row.min() + row.max()) / 2 if len(row) and row.max() - row.min() < w * 1.5 else x + w / 2
    hh = chin - top
    if hh * W / H and w < 220: notes.append(f'⚠ {p.name} is small: ask for the original photo')
    return os.path.relpath(p, R), [round(cx / W, 4), round(top / H, 4), round(hh / H, 4), round(H / W, 4)], (H - top) / hh

if isinstance(b['headline'], str): b['headline'] = [b['headline']]
if len(b['headline']) == 1 and ' ' in b['headline'][0]:                              # one long line is shallow: stack it
    w = b['headline'][0].split(); i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:])))); b['headline'] = [' '.join(w[:i]), ' '.join(w[i:])]
if len(b['headline']) > 3: sys.exit('Use one to three headline lines.')
CLASSIC = b.get('layout') in ('behind', 'tucked', 'byline', 'prints')                    # these layouts keep the earlier style
if CLASSIC: n_people = len(b.get('speakers', [])); letters, spot = headline(b['headline'], b.get('tab', ''), n_people > 1 or (n_people == 1 and b.get('layout', 'behind') in ('behind', 'panel')))
else: letters, spot = '', None
EDITION = b.get('layout') != 'simple'; AIR = b.get('layout') != 'edition' and 'topic' not in b   # AIR: the standard format with the topic grouped and open space around it
d = datetime.date.fromisoformat(b['date'])
if d < datetime.date.today(): notes.append('⚠ the date has already passed')
link = b.get('link', ''); qr = ''
if link: qr = f'photos/{slug}-qr.svg'; segno.make(link if '://' in link else 'https://' + link, error='m').save(qr, border=2, dark='#000', scale=10)
verse = b.get('verse', ''); first = verse.split('\n')[0].rstrip(',;:. ')
c = dict(lines=b['headline'], letters=letters, tab='assets/page/tab.webp', mid=b.get('tab', ''), wash=b.get('background', 'waves'), qr=qr, link=re.sub(r'^https?://', '', link),
         scripture=b['scripture'], opening=verse, study=b.get('study', b['scripture']), snippet=b.get('snippet', first + '…' if first else ''), partner=b.get('partner', ''),
         day=d.strftime('%A'), date=f'{d.day} {d.strftime("%B %Y")}', time=b['time'], timeNote=b.get('timeNote', 'Ghana time'), venue=b['venue'], venueNote=b.get('venueNote', ''), social=b.get('social', '@LegonSDA'))
topic = b.get('title') or ' '.join(w for w in [*b['headline'][:-1], b.get('tab', ''), b['headline'][-1]] if w)
c.update(title=topic, subtitle=b.get('subtitle', ''))
if spot: c['tabAt'] = spot
people = b.get('speakers', []); layout = b.get('layout')
for s in people:
    if s.get('photo'): s['photo'], s['head'], s['body'] = photo(s['photo'])
    else: s['photo'] = 'assets/speaker-placeholder.svg'; s['body'] = 9; notes.append(f'⚠ no photo for {s["name"]}')
    s.setdefault('role', 'Speaker')
if len(people) > 3: sys.exit('Three speakers at most. Make one main flyer and a separate post for each person.')
if not CLASSIC:
    layout = 'simple' if not EDITION else 'standard' if AIR else 'edition'
    for s in people:
        if s['photo'].endswith('placeholder.svg'): s['photo'] = ''
        elif s['body'] < 1.45 and len(people) == 1: notes.append('⚠ photo is cropped very close: ask for one showing the shoulders')
    event = b.get('event', 'study'); pal = b.get('palette', {'prayer': 'olive', 'service': 'olive'}.get(event, 'standard'))
    if event not in ('study', 'prayer', 'service'): notes.append(f'⚠ there is no "{event}" mark yet, so it says Bible Study')
    if b.get('backdrop') and pal == 'midnight': notes.append('⚠ a faded picture does not show on the midnight page, so it was left out')
    elif b.get('backdrop'):                                                      # fade a picture into the paper
        pic = next((q for q in (Path(b['backdrop']), R / b['backdrop'], R / 'photos' / b['backdrop'], START / b['backdrop'], src.parent / b['backdrop']) if q.is_file()), None)
        if not pic: sys.exit(f'Picture not found: {b["backdrop"]}')
        if not iu.find_spec('rembg'): pip('rembg[cpu]', need['cv2'])
        c['backdrop'] = f'assets/{slug}-fade.jpg'; tint = {'olive': '7d9a80', 'clay': 'c39a82', 'plum': 'a58ba0'}.get(pal, '8fa3ba')
        q = subprocess.run([sys.executable, 'fade.py', str(pic.resolve()), c['backdrop'], '--tint', tint, *(['--corner', '.37'] if people else ['--y', '.7'])], capture_output=True, text=True)
        if q.returncode: sys.exit('FADE FAILED\n' + q.stderr[-600:])
        c['waves'] = bool(people)
    c.update(event=event, lock=b.get('topic', '' if AIR else 'auto'), air=AIR, scale=4, accentWord=b.get('accentWord', ''), **({} if AIR else {'track': -.05}))
    c.update(speakers=people, out=slug, palette=pal, lines=b['headline']); name = write(slug, c)
    env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
    p = subprocess.run(['node', 'edition.mjs', f'content/{name}.json', b.get('fonts', 'one' if AIR else 'manrope')] if EDITION else ['node', 'simple.mjs', f'content/{name}.json'], capture_output=True, text=True, env=env, timeout=180)
    if p.returncode: sys.exit('BUILD FAILED\n' + p.stderr[-900:])
    notes.extend(l for l in p.stdout.splitlines() if '⚠' in l)
elif len(people) > 1: layout = layout if layout in ('prints', 'cards') else 'cards'; c.update(layout=layout, speakers=people); t = 'panel-page'
elif people:
    s = people[0]; layout = layout or 'behind'
    if layout == 'behind' and s['body'] < 2.45 or layout == 'panel' and s['body'] < 1.85: notes.append(f'· photo is cropped too close for "{layout}", used "tucked"'); layout = 'tucked'
    c.update(layout=layout, speaker=s['name'], speakerLabel=s['role'], photo=s['photo'], credit=b.get('credit', '')); t = 'speaker-page'
    if s.get('head'): c['head'] = s['head']
else: layout = 'none'; t = 'seven-study'
if CLASSIC:
  for z, pre in (('', ''), ('-status', 'status-')): write(slug + (z or '-feed'), dict(c, template=pre + t, scene=f'assets/page/blank{z}.jpg', ribbon=f'assets/page/ribbon{z}.webp'))
  node(slug + '-feed', slug + '-status')
feed, stat = Image.open(f'output/{slug}-feed.jpg'), Image.open(f'output/{slug}-status.jpg')
pv = Image.new('RGB', (1130, 860), '#888'); pv.paste(feed.resize((640, 800), Image.LANCZOS), (0, 0)); pv.paste(stat.resize((480, 853), Image.LANCZOS), (650, 0)); pv.save(f'output/{slug}-preview.jpg', quality=88)
if link:
    ok = all(any(r.text.endswith(re.sub(r'^https?://', '', link)) for r in zxingcpp.read_barcodes(cv2.resize(cv2.cvtColor(np.asarray(feed), cv2.COLOR_RGB2BGR), (w, w * 5 // 4), interpolation=cv2.INTER_AREA))) for w in (2160, 1080, 800))
    if not ok: notes.append('⚠ QR code did not scan')
for x in ('-ink.png',): Path(f'output/{slug}{x}').unlink(missing_ok=True)
# ── finished files are named so they sort by date and say what they are: 2027-01-03_Bible-Study_Begin-with-the-Word_Feed.jpg
part = lambda s: '-'.join(re.findall(r'\w+', re.sub(r"['’]", '', s)))
kind = {'prayer': 'Prayer-Meeting', 'service': 'Prayer-Service'}.get(b.get('event'), 'Bible-Study')
Path('output/finished').mkdir(exist_ok=True); final = [f'output/finished/{d:%Y-%m-%d}_{kind}_{part(topic)}_{size}.jpg' for size in ('Feed', 'Status')]
for size, dst in zip(('feed', 'status'), final): os.replace(f'output/{slug}-{size}.jpg', dst)
print(f'{c["day"]} {c["date"]}, {c["time"]} · layout: {layout} · QR {"scans" if link and "⚠ QR code did not scan" not in notes else "none" if not link else "FAILED"}')
print('\n'.join(notes) if notes else 'No warnings'); print(f'preview: church-templates/output/{slug}-preview.jpg\nfinal:   church-templates/{final[0]}\n         church-templates/{final[1]}')
