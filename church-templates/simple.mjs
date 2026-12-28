// THE SIMPLE STYLE (standard since December 2026): one font (Urbanist), one left edge, three groups with even space, one gold ribbon.
// flyer.py runs this for every flyer. Usage: NODE_PATH=$(npm root -g) node simple.mjs content/<name>.json [scale]
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { PALETTES } from './edition.mjs';
const { chromium } = createRequire(import.meta.url)('playwright'), root = path.dirname(new URL(import.meta.url).pathname);
const LT = JSON.parse(fs.readFileSync(path.join(root, 'assets/lettering.json'))), esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;');
const logo = col => 'data:image/svg+xml;base64,' + Buffer.from(fs.readFileSync(path.join(root, 'assets/logo/legon-sda-primary--denim.svg'), 'utf8').replace(/#2f557f/gi, col)).toString('base64');

// break the topic where it reads naturally: even lines, never ending on a small linking word
export function breakTopic(t) { const w = t.split(/\s+/), small = /^(the|a|an|of|with|in|to|and|for|on|by|from|is|his|our|my|your|without)$/i; let best = [t], score = 1e9;
  const go = (at, lines) => { if (at === w.length) { const long = Math.max(...lines.map(l => l.length)), v = long + lines.slice(0, -1).filter(l => small.test(l.split(' ').at(-1))).length * 9 + Math.max(0, lines.length - 2) * (t.length > 34 ? 2 : 14); if (v < score) { score = v; best = lines; } return; }
    if (lines.length < 3) for (let k = at + 1; k <= w.length; k++) go(k, [...lines, w.slice(at, k).join(' ')]); };
  if (w.length > 1) { go(0, []); } return best; }

export const page = (c, tall) => { const K = PALETTES[c.palette || 'standard'], M = LT[{ prayer: 'prayer', service: 'service' }[c.event] || 'block'], H = tall ? 1920 : 1350, top = tall ? 142 : 44;
  const S = c.speakers || [], shown = S.some(s => s.photo), night = c.palette === 'midnight';
  const face = (s, w, h, i) => { const [hx, ht, hh, hr] = s.head || [.5, .053, .422, 1.22], size = h * .56, ih = size / hh, iw = ih / hr; return `<div class="face" style="width:${w}px;height:${h}px;background:${K.tints[i]}">${s.photo ? `<img src="${s.photo}" style="width:${iw}px;height:${ih}px;left:${w / 2 - hx * iw}px;top:${h * .1 - ht * ih}px">` : ''}</div>`; };
  const who = !S.length ? `<div class="verse">${esc(c.opening).replace(/\n/g, '<br>')}</div><div style="margin-top:14px">${esc(c.study)}</div>`
    : S.length === 1 ? `<div class="row"><div><div>${esc(S[0].role)}</div><b data-w="${shown ? 520 : 817}">${esc(S[0].name)}</b><div>${esc(c.scripture)}</div></div>${shown ? face(S[0], 250, 270, 1) : ''}</div>`
    : `<div class="cards">${S.map((s, i) => `<div>${shown ? face(s, S.length > 2 ? 253 : 394, 210, i) : ''}<div style="margin-top:${shown ? 12 : 0}px">${esc(s.role)}</div><b data-w="${S.length > 2 ? 253 : 390}" style="font-size:34px">${esc(s.name)}</b></div>`).join('')}</div><div style="margin-top:10px">${esc(c.scripture)}</div>`;
  const place = [c.venue, String(c.venueNote || '').replace('ID:', 'ID')].filter(Boolean).join(', ');
  return `<!doctype html><meta charset="utf-8"><base href="file://${root}/"><style>@font-face{font-family:U;src:url(fonts/pairs/Urbanist.woff2);font-weight:100 900}
*{margin:0;box-sizing:border-box}body{width:1080px;height:${H}px;position:relative;overflow:hidden;background:${K.bg || '#f0eee8'};color:${K.head};font:500 ${tall ? 32.5 : 30}px/1.45 U;letter-spacing:-.01em;-webkit-font-smoothing:antialiased;font-variant-numeric:lining-nums}body>*{position:absolute}
b{display:block;width:max-content;font-weight:750;font-size:${tall ? 45 : 42}px;line-height:1.25;letter-spacing:-.02em}h1{font-weight:750;line-height:1.04;letter-spacing:-.035em;white-space:nowrap;width:max-content}
#col{left:78px;width:817px;top:${tall ? 440 : 240}px;height:${tall ? 1167 : 1050}px;display:flex;flex-direction:column;justify-content:space-between}#col>div{white-space:nowrap}.row{display:flex;justify-content:space-between;align-items:center}.verse{font-size:${tall ? 45 : 42}px;line-height:1.3;letter-spacing:-.02em;width:max-content}
.cards{display:flex;gap:29px}.face{position:relative;overflow:hidden;border-radius:10px}.face img{position:absolute}</style>
<img src="assets/edition/page-plain${tall ? '-status' : ''}.jpg" style="left:0;top:0;width:1080px;height:${H}px;${K.bg ? night ? 'mix-blend-mode:screen;filter:grayscale(1) brightness(1.055) invert(1) brightness(1.15)' : 'mix-blend-mode:multiply;filter:grayscale(1) brightness(1.075)' : ''}">${c.backdrop ? `<img src="${c.backdrop.replace(/\.jpg$/, (tall ? '-status' : '') + '.jpg')}" style="left:0;top:0;width:1080px;height:${H}px;mix-blend-mode:multiply;opacity:${c.fade || .44}">` : ''}
<img src="${logo(K.head)}" style="left:52px;top:${top - 2}px;height:112px"><svg viewBox="0 0 ${M.w} ${M.h}" style="left:778px;top:${top}px;width:117px"><path d="${M.main}" fill="${K.head}"/><path d="${M.ribbon || ''}" fill="${K.accent}"/></svg>
<div id="col"><div><h1>${breakTopic(c.title).map(l => `<span>${esc(l)}</span>`).join('<br>')}</h1>${c.subtitle ? `<div class="verse" style="margin-top:18px">${esc(c.subtitle)}</div>` : ''}</div>
<div>${who}</div>
<div class="row" style="align-items:flex-start"><div><b data-w="${c.qr && !tall ? 625 : 817}">${esc(c.day)}, ${esc(c.date)}</b><b>${esc(c.time)}${c.timeNote ? ', ' + esc(c.timeNote) : ''}</b><div class="fit" data-w="${c.qr && !tall ? 625 : 817}" style="width:max-content">${esc(place)}</div>${tall && c.link ? `<div>${esc(c.link)}</div>` : ''}</div>
${c.qr && !tall ? `<div style="width:160px;text-align:center;font-size:24px"><div style="height:160px;background:#fff;border-radius:8px;padding:11px;margin-bottom:6px"><img src="${c.qr}" style="width:100%;display:block"></div>Scan to join</div>` : ''}</div>
<div class="row"><span>${esc(c.social)}</span><span>${c.partner ? 'Jointly with ' + esc(c.partner) : ''}</span></div></div>
<img src="assets/edition/ribbon${K.ribbon}${tall ? '-status' : ''}.webp" style="left:953px;top:0;width:98px;height:${tall ? 1413 : 976}px;filter:drop-shadow(-4px 5px 5px #3b2d1040)">
<script>window.go=async()=>{await Promise.all([...document.fonts].map(f=>f.load()));const notes=[],h=document.querySelector('h1'),col=document.getElementById('col');
for(const e of document.querySelectorAll('b[data-w],.fit,.verse')){const w=+(e.dataset.w||817);let s=parseFloat(getComputedStyle(e).fontSize);while(e.offsetWidth>w&&s>24)e.style.fontSize=(s-=.5)+'px';if(e.offsetWidth>w){e.style.whiteSpace='normal';e.style.width=w+'px';}}
const names=[...document.querySelectorAll('.cards b')],least=Math.min(...names.map(e=>parseFloat(getComputedStyle(e).fontSize)));names.forEach(e=>e.style.fontSize=least+'px');
let z=${tall ? 176 : 168};const g=document.createElement('canvas').getContext('2d');h.style.fontSize=z+'px';while(h.offsetWidth>817)h.style.fontSize=(z-=.5)+'px';
const gap=()=>(col.clientHeight-[...col.children].reduce((n,e)=>n+e.offsetHeight,0))/3;while(gap()<${tall ? 84 : 70}&&z>84)h.style.fontSize=(z-=1)+'px';
g.font='750 '+z+'px U';h.style.marginLeft=g.measureText(h.innerText[0]).actualBoundingBoxLeft+'px';
if(gap()<44)notes.push('too much text: shorten the verse or the topic');return{notes,topic:z,gap:Math.round(gap())};}</script>`; };

if (process.argv[1] === new URL(import.meta.url).pathname) {
  const file = process.argv[2], c = JSON.parse(fs.readFileSync(file)), name = path.basename(file, '.json'), b = await chromium.launch();
  await Promise.all([false, true].map(async tall => { const p = await b.newPage({ viewport: { width: 1080, height: tall ? 1920 : 1350 }, deviceScaleFactor: +(process.argv[3] || 4) }), t = path.join(root, `.tmp-${name}-simple${tall}.html`);
    fs.writeFileSync(t, page(c, tall)); await p.goto('file://' + t); const r = await p.evaluate(() => window.go()); await p.waitForLoadState('networkidle');
    await p.screenshot({ path: path.join(root, 'output', `${c.out || name}-${tall ? 'status' : 'feed'}.jpg`), type: 'jpeg', quality: 95 }); fs.unlinkSync(t); console.log(tall ? 'status' : 'feed', JSON.stringify(r)); for (const m of r.notes) console.log('⚠ ' + m); await p.close(); }));
  await b.close(); }
