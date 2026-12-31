// Sets real type and a real logo over a finished image. Usage: node compose.mjs brief.json
// type: wide | clean | tight | tall | friendly   place / logoPlace: "top left", "bottom centre", ...   *word* = accent and heavy
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
const file = path.resolve(process.argv[2] ?? ''), dir = path.dirname(file), b = JSON.parse(fs.readFileSync(file)), name = path.basename(file, '.json');
const fonts = path.resolve(import.meta.dirname, '../../../../church-templates/fonts');
const T = { wide: ['Archivo.ttf', 330, 760, 'font-stretch:122%', -.02], clean: ['pairs/Urbanist.woff2', 400, 800, '', -.02], tight: ['InterTight.ttf', 450, 800, '', -.035], tall: ['Anton.ttf', 400, 400, 'text-transform:uppercase', 0], friendly: ['Bricolage.ttf', 500, 800, '', -.03] }[b.type ?? 'wide'];
if (!T) throw Error('type must be wide, clean, tight, tall or friendly');
const url = p => pathToFileURL(path.resolve(dir, p)).href, esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt()};`);
const mark = s => esc(s).replace(/\*(.+?)\*/g, '<b>$1</b>');
for (const p of [b.image, b.imageStatus, b.logo]) if (p && !fs.existsSync(path.resolve(dir, p))) throw Error('File not found: ' + p);
const at = (p, m, top, bot) => { const [v, h = 'left'] = p.split(' '); return `${v === 'top' ? `top:${top}px` : v === 'bottom' ? `bottom:${bot}px` : 'top:50%;translate:0 -50%'};` + (h === 'left' ? `left:${m}px;text-align:left` : h === 'right' ? `right:${m}px;text-align:right` : `left:${m}px;right:${m}px;text-align:center`); };
const browser = await chromium.launch();
for (const [kind, H] of [['feed', 1350], ['status', 1920]]) {
  const m = 92, top = H > 1500 ? 270 : m, bot = H > 1500 ? 390 : m, size = (b.size ?? 74) * (H > 1500 ? 1.08 : 1);
  const page = await browser.newPage({ viewport: { width: 1080, height: H }, deviceScaleFactor: 2 }), tmp = path.join(dir, `.tmp-${name}-${kind}.html`);
  const dv = (b.place ?? 'top left').split(' ')[0] === 'bottom' ? 'top' : 'bottom';
  fs.writeFileSync(tmp, `<!doctype html><meta charset=utf-8><style>@font-face{font-family:P;src:url("${pathToFileURL(path.join(fonts, T[0]))}");font-weight:100 900;font-stretch:62% 125%}
*{box-sizing:border-box;margin:0}body{width:1080px;height:${H}px;overflow:hidden;position:relative;background:${b.field};color:${b.ink};font-family:P}
#pic{position:absolute;inset:0;background:url("${url(kind === 'status' && b.imageStatus || b.image)}") ${b.focus ?? '50% 50%'}/cover}
.t{position:absolute}h1{font-size:${size}px;line-height:1.04;font-weight:${T[1]};letter-spacing:${T[4]}em;${T[3]};text-wrap:balance}h1 span{display:block}b{font-weight:${T[2]};color:${b.accent}}
.sub{font-size:33px;line-height:1.35;margin-top:26px;${T[3].includes('stretch') ? T[3] : ''}}.d{font-size:28px;line-height:1.45}.l{line-height:0}.l img{height:${b.logoHeight ?? 84}px;max-width:360px;object-fit:contain}</style>
<div id=pic></div><div class=t style="max-width:${1080 - 2 * m}px;${at(b.place ?? 'top left', m, top, bot)}"><h1 class=x>${b.headline.map(l => `<span>${mark(l)}</span>`).join('')}</h1>${b.sub ? `<p class="sub x">${mark(b.sub)}</p>` : ''}</div>
${b.details ? `<p class="t d x" style="max-width:560px;${at(b.detailsPlace ?? dv + ' left', m, top, bot)}">${mark(b.details).replace(/\n/g, '<br>')}</p>` : ''}${b.logo ? `<div class="t l" style="${at(b.logoPlace ?? dv + ' right', m, top, bot)}"><img src="${url(b.logo)}"></div>` : ''}`);
  await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => document.fonts.ready.then(() => 0));
  const hide = v => page.evaluate(v => document.querySelectorAll('.t').forEach(e => e.style.visibility = v), v);
  await hide('hidden'); const clean = (await page.screenshot()).toString('base64'); await hide('');
  const warn = await page.evaluate(async ({ clean, H, src }) => {
    const out = [], im = new Image(); im.src = 'data:image/png;base64,' + clean; await im.decode();
    const c = document.createElement('canvas'); c.width = 1080; c.height = H; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 1080, H);
    const L = p => p.slice(0, 3).reduce((s, v, i) => (v /= 255, s + [.2126, .7152, .0722][i] * (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)), 0);
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n; n = w.nextNode();) { if (!n.textContent.trim()) continue; const cs = getComputedStyle(n.parentElement), f = parseFloat(cs.fontSize), ink = L(cs.color.match(/[\d.]+/g).map(Number)), r = document.createRange(); r.selectNodeContents(n);
      for (const q of r.getClientRects()) { const say = `"${n.textContent.trim().slice(0, 24)}"`;
        if (q.left < 60 || q.right > 1020 || q.top < 40 || q.bottom > H - 40) { out.push(say + ' runs outside the margin'); continue; }
        if (f < 27) out.push(say + ' is under 27 px');
        const d = g.getImageData(q.left, q.top, q.width, q.height).data, k = []; for (let i = 0; i < d.length; i += 44) { const l = L([d[i], d[i + 1], d[i + 2]]); k.push((Math.max(l, ink) + .05) / (Math.min(l, ink) + .05)); }
        k.sort((a, z) => a - z); const worst = k[Math.floor(k.length * .1)], need = f >= 40 ? 3 : 4.5; if (worst < need) out.push(`${say} contrast ${worst.toFixed(1)}:1, needs ${need}:1`); } }
    const bx = [...document.querySelectorAll('.t')].map(e => e.getBoundingClientRect()); bx.forEach((p, i) => bx.slice(i + 1).forEach(q => { if (p.left < q.right && q.left < p.right && p.top < q.bottom && q.top < p.bottom) out.push('two text or logo blocks overlap'); }));
    const s = new Image(); s.src = src; await s.decode(); if (s.naturalWidth < 1080) out.push(`image is only ${s.naturalWidth} px wide; use 1080 or more`);
    return [...new Set(out)]; }, { clean, H, src: url(kind === 'status' && b.imageStatus || b.image) });
  if (kind === 'status' && !b.imageStatus) warn.push('status is a crop of the feed image; generate a 9:16 version for the final');
  const jpg = path.join(dir, `${name}-${kind}.jpg`); await page.screenshot({ path: jpg, type: 'jpeg', quality: 93 });
  if (kind === 'feed') { await page.setViewportSize({ width: 160, height: 200 }); await page.setContent(`<body style="margin:0"><img style="width:160px;display:block" src="data:image/jpeg;base64,${fs.readFileSync(jpg).toString('base64')}">`); await page.waitForTimeout(200); await page.screenshot({ path: path.join(dir, `${name}-thumb.png`) }); }
  fs.unlinkSync(tmp); await page.close(); console.log(path.basename(jpg), warn.length ? '\n  CHECK ' + warn.join('\n  CHECK ') : 'ok');
}
await browser.close();
