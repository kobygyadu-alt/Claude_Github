"""Draws the two page washes used behind the Bible Study designs: 'light' (falling streaks) and 'waves' (rippling bands).
Usage: python wash.py   -> assets/wash/{light,waves}{,-status}.jpg  (multiplied over the paper page)"""
import numpy as np, cv2
from pathlib import Path
out = Path(__file__).parent / 'assets/wash'; out.mkdir(parents=True, exist_ok=True)
TINT = np.array([122, 173, 236], np.float32)                      # full-strength wash colour (RGB)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def save(name, amt):
    img = 255*(1-amt[..., None]) + TINT*amt[..., None]
    cv2.imwrite(str(out/f'{name}.jpg'), img[..., ::-1].clip(0, 255).astype(np.uint8), [1, 91])
def light(W, H, rng):
    x = np.arange(W); col = np.zeros(W)
    for s, k in ((1.1, .30), (3.2, .42), (11, .55), (60, .8), (190, .75)):
        n = cv2.GaussianBlur(rng.normal(size=(1, W)), (0, 0), s)[0]; col += k*n/n.std()
    col /= col.std(); v = np.linspace(0, 1, H)[:, None]
    fine = cv2.GaussianBlur(rng.normal(size=(1, W)), (0, 0), 1.0)[0]; fine /= fine.std()
    start = .40 - .095*col[None]                                  # each streak begins at its own height
    a = sm(0, .62, v - start + .10) * (.62 + .10*col[None]) + .13*sm(0, .2, v - start + .16)*(1 - sm(.45, .95, v))*np.clip(fine, 0, 3)[None]*.55
    u = x[None]/W; calm = sm(.0, .07, u)*sm(.86, .78, u)*sm(.66, .80, (v*H - (H - 1.25*W))/(1.25*W)); a = a*(1 - .22*calm)
    g = cv2.GaussianBlur(rng.normal(size=(H, W)), (0, 0), .9); g /= g.std()
    return np.clip(a + g*.045*(a > .01)*np.sqrt(np.clip(a, 0, 1)), 0, .95)
def waves(W, H, rng):
    s = W; y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x/s, (y - (H - 1.25*W))/s      # same drawing in both sizes, anchored to the foot
    # main family: falls in an S from the top, then wraps round a point at lower left
    cy = .80; r = np.sqrt((u + .22)**2 + (.13*np.log1p(np.exp((v - cy)/.13)))**2)
    f1 = r + .30*sm(.62, -.15, v) - .17*np.exp(-((v - .40)/.27)**2)
    f2 = np.hypot((u - 1.32)*1.0, (v - .10)*.82)                                               # upper right family
    f3 = (v - .62*u)*.80 - .10*np.sin(u*3)                                                     # lower right family
    edge = .74; a1 = f1 < edge; low = v > .66 + .25*(u - .7)
    f = np.where(a1, f1, np.where(low, f3, f2)); per = .0245
    band = .5 + .5*np.cos(2*np.pi*f/per); band = sm(.36, .64, band)
    gap = np.where(a1, sm(edge, edge - .010, f1), sm(edge + .004, edge + .016, f1)); band *= gap
    calm = sm(.0, .07, u)*sm(.86, .78, u)*sm(.70, .78, v)                                        # quieter where the small text sits
    band = band*(1 - .72*calm) + .46*.72*calm
    depth = sm(.12, 1.15, v + .22*(1 - u) - .06)                                               # pale at the top, deeper at the foot
    blot = np.exp(-(((u - .04)/.42)**2 + ((v - .86)/.20)**2))                                  # soft cloud where the bands dissolve
    p = depth*(.24 + .60*band*(1 - .75*blot) + .34*blot)
    n = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.0); n = (n - n.mean())/n.std()*.24 + .5
    dots = sm(-.16, .16, p*1.05 - n + .02)                                                     # sprayed grain, denser where the wash is deeper
    return np.clip((.40*p + .52*cv2.GaussianBlur(dots, (0, 0), .7))*(1 - .28*calm), 0, .95)
def streaks(W, H, rng):
    # Prayer Meeting: clear beams of light rising from the foot, each to its own height, thinning out behind the small text
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x/W, (y - (H - 1.25*W))/(1.25*W); a = np.zeros((H, W), np.float32)
    for i in range(120):
        c, w, top, k = rng.uniform(-.02, 1.02), rng.choice([.0018, .004, .008, .016], p=[.35, .3, .25, .1])*rng.uniform(.8, 1.3), rng.uniform(.02, .70), rng.uniform(.2, .55)
        a += k*np.exp(-np.abs((u - c)/w)**2.6)*sm(top, top + .42, v)
    a = 1 - np.exp(-1.15*a); a = .80*a + .22*sm(.35, 1.05, v)
    calm = sm(.0, .06, u)*sm(.87, .79, u)*sm(.70, .77, v); a = a*(1 - .72*calm) + .10*calm
    g = cv2.GaussianBlur(rng.normal(size=(H, W)), (0, 0), .9); g /= g.std()
    return np.clip(a + g*.04*np.sqrt(np.clip(a, 0, 1)), 0, .95)
for name, (W, H) in {'': (2160, 2700), '-status': (2160, 3840)}.items():
    save('light'+name, light(W, H, np.random.default_rng(5))); save('waves'+name, waves(W, H, np.random.default_rng(7))); save('streaks'+name, streaks(W, H, np.random.default_rng(12)))
