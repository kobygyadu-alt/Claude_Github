// Countdown flyer.  node countdown.mjs briefs/private-countdown.json
// Writes a 1080x1350 feed image and a 1080x1920 status to output/private-*.
// The number of days is worked out from "date" and "postDate".
import { createRequire } from 'module';
import { execSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }

const here = path.dirname(fileURLToPath(import.meta.url));
const b = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const uri = (f, m) => `data:${m};base64,${fs.readFileSync(path.join(here, f)).toString('base64')}`;
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

const event = new Date(b.date + 'T00:00:00Z');
const days = Math.round((event - new Date(b.postDate + 'T00:00:00Z')) / 864e5);
if (!(days >= 1 && days <= 99)) throw new Error("postDate must be 1 to 99 days before date");
const n = event.getUTCDate();
const ord = n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th';
const part = o => event.toLocaleDateString('en-GB', { timeZone: 'UTC', ...o });
const big = String(days).padStart(2, '0');
const under = days === 1 ? 'Day to go' : 'Days to go';

// Plum & brass, from the church colour guide
const C = { ivory: '#F8F4EA', plum: '#502C49', brass: '#E3B662', heather: '#E5D7E1', ink: '#302136' };
const logo = fs.readFileSync(path.join(here, 'assets/logo/legon-sda-primary--white.svg'), 'utf8').replace(/#FFFFFF/gi, C.plum);
const photo = uri(b.photo, 'image/png'), grain = uri('assets/grain.png', 'image/png');
const font = uri('fonts/sofia/sofia-sans-extra-condensed-latin-wght-normal.woff2', 'font/woff2');

const icon = {
  cal: `<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"><rect x="5" y="9" width="38" height="34" rx="5"/><path d="M5 19h38M15 4v9M33 4v9"/><path d="M14 27h4M22 27h4M30 27h4M14 35h4M22 35h4" stroke-width="4.6" stroke-linecap="butt"/></svg>`,
  pin: `<svg viewBox="0 0 48 48" fill="currentColor"><path fill-rule="evenodd" d="M24 2C15 2 8 9 8 18c0 11 16 25 16 25s16-14 16-25c0-9-7-16-16-16zm0 22a6.5 6.5 0 1 1 0-13 6.5 6.5 0 0 1 0 13z"/></svg>`,
  tel: `<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 10.800a15 15 0 0 0 6.6 6.600l2.2-2.200a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.500a1 1 0 0 1 1 1c0 1.250.2 2.450.57 3.570a1 1 0 0 1-.25 1z"/></svg>`,
};

// Vertical positions for each size; the centrepiece is one 1080x620 block.
const sizes = {
  feed:   { h: 1350, logo: 30,  photo: 140, piece: 376, theme: 978,  cards: 1086, foot: 1264, fade: [36, 70] },
  status: { h: 1920, logo: 210, photo: 390, piece: 660, theme: 1240, cards: 1385, foot: 1600, fade: [40, 67] },
};
const html = s => `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:Sofia;src:url(${font});font-weight:1 1000}
*{box-sizing:border-box;margin:0}
body{width:1080px;height:${s.h}px;position:relative;overflow:hidden;font-family:Sofia;color:${C.ivory};
 background:linear-gradient(${C.ivory} ${s.fade[0]}%,#8d7489 ${(s.fade[0] + s.fade[1]) / 2 + 3}%,${C.ink} ${s.fade[1]}%)}
body>*{position:absolute}
.wedge{inset:0;background:${C.plum}}
.grain{inset:0;background:url(${grain});mix-blend-mode:overlay;opacity:.35}
.logo{top:${s.logo}px;left:370px;width:340px}.logo svg{display:block;width:100%}
.photo{top:${s.photo}px;left:0;width:1080px;-webkit-mask:linear-gradient(#000 62%,transparent 98%)}
.photo img{display:block;width:100%;filter:grayscale(1) contrast(1.02)}
.photo:after{content:"";position:absolute;inset:0;background:${C.plum};mix-blend-mode:screen;opacity:.3;-webkit-mask:url(${photo}) 0 0/100% 100%}
.piece{top:${s.piece}px;left:0;width:1080px;height:560px}
.piece>*{position:absolute}
.shape{inset:0;width:100%;height:100%;overflow:visible;filter:drop-shadow(0 14px 22px #30213655)}
.num{left:225px;width:470px;top:74px;text-align:center;font-weight:900;font-size:380px;line-height:.8;letter-spacing:-.03em;color:${C.brass}}
.togo{left:225px;width:470px;top:384px;text-align:center;font-weight:900;font-size:114px;line-height:.8;letter-spacing:-.025em;text-transform:uppercase;white-space:nowrap}
.badge{left:690px;top:268px;width:300px;text-transform:uppercase;font-weight:900;line-height:1;letter-spacing:-.02em;filter:drop-shadow(0 8px 14px #30213666)}
.badge div{border-radius:10px;width:max-content;padding:6px 22px 10px}
.badge div:nth-child(1){background:${C.ivory};color:${C.plum};font-size:80px;transform:rotate(-5deg)}
.badge div:nth-child(2){background:${C.brass};color:${C.ink};font-size:80px;margin:-8px 0 0 14px;transform:rotate(-2deg);position:relative}
.badge div:nth-child(3){background:${C.ivory};color:${C.plum};font-size:56px;margin:-6px 0 0 6px;transform:rotate(3deg);letter-spacing:.02em}
.theme{top:${s.theme}px;left:0;width:1080px;text-align:center;text-transform:uppercase;font-weight:900;font-size:92px;line-height:.9;letter-spacing:.01em}
.theme b{font-weight:800;font-size:46px;letter-spacing:.06em;color:${C.brass};margin-right:20px;vertical-align:.32em}
.cards{top:${s.cards}px;left:90px;width:900px;display:grid;grid-template-columns:404px 476px;gap:20px}
.card{height:150px;border-radius:14px;display:flex;align-items:center;gap:22px;padding:0 26px;text-transform:uppercase;font-weight:900;font-size:47px;line-height:.94;white-space:nowrap}
.card svg{width:66px;flex:none}.card small{display:block;font-size:35px;font-weight:700;letter-spacing:.03em;margin-top:12px;line-height:1}
.a{background:${C.plum};box-shadow:inset 0 0 0 2px #7b5072}.a svg{color:${C.brass}}.b{background:${C.heather};color:${C.ink}}.b svg{width:56px}
.foot{top:${s.foot}px;left:0;width:1080px;display:flex;justify-content:center;align-items:center;gap:14px;font-weight:700;font-size:48px;letter-spacing:.04em;line-height:1}
.foot svg{width:38px;color:${C.brass}}
</style>
<div class="wedge" style="clip-path:polygon(0 0,27% 0,0 ${s.h * .085}px)"></div>
<div class="wedge" style="clip-path:polygon(84% 0,100% 0,100% ${s.h * .24}px)"></div>
<div class="grain"></div>
<div class="photo"><img src="${photo}"></div>
<svg style="left:0;bottom:0" width="1080" height="330" viewBox="0 0 1080 330" fill="${C.plum}" stroke="${C.plum}" stroke-width="46" stroke-linejoin="round" opacity=".5"><path d="M-40 150 70 96 118 200 60 380-40 380z"/><path d="M150 290 290 262 350 380 130 380z"/><path d="M1120 90 1010 120 968 236 1030 380 1120 380z"/><path d="M900 300 800 268 730 380 930 380z"/></svg>
<div class="logo">${logo}</div>
<div class="piece">
<svg class="shape" viewBox="0 0 1080 560"><path fill="${C.heather}" d="M345 8 832 -22 842 505 205 566 156 190 218 150 290 66z"/><path fill="${C.plum}" d="M218 72 288 66 752 -2 806 380 640 524 226 540z"/></svg>
<div class="num">${big}</div><div class="togo">${under}</div>
<div class="badge">${b.badge.map(t => `<div>${esc(t)}</div>`).join('')}</div></div>
<div class="theme"><b>Theme:</b>${esc(b.theme)}</div>
<div class="cards"><div class="card a">${icon.cal}<div>${n}${ord} ${part({ month: 'long' })}<small>${part({ weekday: 'long' })}, ${esc(b.time)}</small></div></div>
<div class="card b">${icon.pin}<div>${esc(b.venue[0])}<small>${esc(b.venue[1] || '')}</small></div></div></div>
<div class="foot">${icon.tel}<span>${esc(b.phone)}</span></div>`;

const browser = await pw.chromium.launch();
await Promise.all(Object.entries(sizes).map(async ([name, s]) => {
  const page = await browser.newPage({ viewport: { width: 1080, height: s.h }, deviceScaleFactor: 2 });
  await page.setContent(html(s)); await page.evaluate(() => document.fonts.ready);
  const over = await page.evaluate(() => [...document.querySelectorAll('.card,.togo,.num,.theme')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.innerText));
  if (over.length) console.warn(name, 'text too wide:', over);
  const out = path.join(here, `output/private-countdown-${big}-${name}.jpg`);
  await page.screenshot({ path: out, type: 'jpeg', quality: 93 }); console.log(out);
}));
await browser.close();
