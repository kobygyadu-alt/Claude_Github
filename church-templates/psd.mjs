// Rebuild a flyer from table.html as a layered Photoshop file: live text, colour layers, separate pictures.
// node psd.mjs briefs/private-week.json prayer feed out/Name.psd        (feed or status; 2160 px wide)
// Setup once, anywhere: npm i ag-psd pngjs, then set PSD_MODULES to that node_modules folder. Fonts: kit-fonts.py
import { createRequire } from 'module';
import { execSync } from 'child_process';
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
const need = createRequire(path.resolve(process.env.PSD_MODULES || 'node_modules', 'x.js')), require = createRequire(import.meta.url);
const { writePsdBuffer } = need('ag-psd'), { PNG } = need('pngjs');
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url)), [briefFile, kind, size, out] = process.argv.slice(2), rel = path.relative(here, path.resolve(briefFile)), Z = 2, W = 1080, H = size === 'status' ? 1920 : size === 'a4' ? 1527 : 1350;
const types = { '.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const f = path.join(here, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!f.startsWith(here + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await pw.chromium.launch(), page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: Z });
await page.goto(`http://127.0.0.1:${server.address().port}/table.html?service=${kind}&size=${size}&brief=${encodeURIComponent(rel)}`); await page.evaluate(() => window.ready);
await page.addStyleTag({ content: `.grain{display:none!important}
  .iso,.iso body{background:transparent!important}.iso body *{visibility:hidden!important}.iso body *:before{visibility:hidden!important}.iso .on,.iso .on.deep-on *{visibility:visible!important}
  .iso .on:not(.tx){color:transparent!important;-webkit-text-stroke-color:transparent!important}.iso .tone i{mix-blend-mode:normal!important}
  .m-mask{background:linear-gradient(#0000,#0000000f 25px,#00000038 55px,#0000007a 88px,#000000bd 120px,#000000e8 152px,#000000fa 185px,#000 220px)!important}
  .week .m-mask{background:linear-gradient(#0000,#0000000d 25px,#0003 55px,#0000007a 88px,#000000c7 118px,#000000f2 146px,#000 172px)!important}
  .m-glow{background:radial-gradient(1000px 420px at 24% 520px,#ffffff14,transparent 72%)!important}.m-shade{background:linear-gradient(#0000 220px,#0000001f)!important}
  .deep.m-mask{background:linear-gradient(90deg,#000000a8,#00000085 45%,#00000061)!important}` });
const texts = await page.evaluate(() => {      // one group per element that holds words of its own
  const seen = new Map(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), nodes = []; while (walk.nextNode()) if (walk.currentNode.data.trim() && !['SCRIPT', 'STYLE'].includes(walk.currentNode.parentElement.tagName)) nodes.push(walk.currentNode);
  for (const n of nodes) { const p = n.parentElement, s = document.createElement('x-tx'); if (!seen.has(p)) seen.set(p, []); n.replaceWith(s); s.className = 'tx'; s.append(n); seen.get(p).push(s); }
  return [...seen].map(([p, spans], g) => {
    const cs = getComputedStyle(p), lines = []; let box = null;
    for (const s of spans) { s.dataset.g = g; const t = s.firstChild; for (let i = 0; i < t.length; i++) { const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + 1); const b = r.getBoundingClientRect(); if (!b.width) continue;
      box = box ? { l: Math.min(box.l, b.left), t: Math.min(box.t, b.top), r: Math.max(box.r, b.right), b: Math.max(box.b, b.bottom) } : { l: b.left, t: b.top, r: b.right, b: b.bottom };
      const L = lines.at(-1); if (!L || b.top > L.top + b.height * .5 && !p.closest('.you')) lines.push({ top: b.top, l: b.left, r: b.right, s: t.data[i] }); else { L.s += t.data[i]; L.r = Math.max(L.r, b.right); } } }
    const mk = document.createElement('x-mark'); mk.style.cssText = 'display:inline-block;width:0;height:0'; spans[0].prepend(mk); const m = mk.getBoundingClientRect(); mk.remove();
    let turn = 0, zoom = 1; for (let e = p; e && e !== document.body; e = e.parentElement) { const c = getComputedStyle(e); if (c.rotate !== 'none') turn += parseFloat(c.rotate); if (c.scale !== 'none') zoom *= parseFloat(c.scale); if (c.transform !== 'none') zoom *= new DOMMatrix(c.transform).a; }
    const px = parseFloat(cs.fontSize), where = p.closest('.you') ? 'card' : p.closest('.small') ? 'small' : p.closest('.row') ? 'row' : p.closest('.end') ? 'end' : 'words';
    return { g, text: lines.map(l => l.s.trim().replace(/\u00a0/g, ' ')).join('\n'), x: m.left, y: m.bottom, right: cs.textAlign === 'right' ? Math.max(...lines.map(l => l.r)) : 0, box, turn, zoom, px, lead: lines.length > 1 ? lines[1].top - lines[0].top : px * 1.2,
      family: cs.fontFamily.split(',')[0].replace(/"/g, ''), weight: +cs.fontWeight, track: (parseFloat(cs.letterSpacing) || 0) / px * 1000, color: cs.color, stroke: parseFloat(cs.webkitTextStrokeWidth) > 0, where, tag: p.tagName + '.' + p.className };
  });
});
const rgb = s => { const v = s.match(/[\d.]+/g).map(Number); return [{ r: v[0], g: v[1], b: v[2] }, v[3] ?? 1]; };
async function shot(sel, { deep = false, cls = '', clip } = {}) {      // one part of the page alone, on a clear ground, trimmed
  await page.evaluate(([sel, deep, cls]) => { document.documentElement.classList.add('iso'); document.querySelectorAll(sel).forEach(e => { e.classList.add('on', ...(deep ? ['deep-on'] : []), ...(cls ? [cls] : [])); }); }, [sel, deep, cls]);
  const c = clip ? { x: Math.max(0, Math.floor(clip.l - 14)), y: Math.max(0, Math.floor(clip.t - 14)), width: 0, height: 0 } : { x: 0, y: 0, width: W, height: H };
  if (clip) { c.width = Math.min(W, Math.ceil(clip.r + 14)) - c.x; c.height = Math.min(H, Math.ceil(clip.b + 14)) - c.y; }
  const p = PNG.sync.read(await page.screenshot({ omitBackground: true, clip: c }));
  await page.evaluate(([sel, cls]) => { document.documentElement.classList.remove('iso'); document.querySelectorAll(sel).forEach(e => e.classList.remove('on', 'deep-on', ...(cls ? [cls] : []))); }, [sel, cls]);
  let a = p.width, b = p.height, d = -1, e = -1; for (let y = 0; y < p.height; y++) for (let x = 0; x < p.width; x++) if (p.data[(y * p.width + x) * 4 + 3]) { if (x < a) a = x; if (x > d) d = x; if (y < b) b = y; if (y > e) e = y; }
  if (d < 0) return null; const w = d - a + 1, h = e - b + 1, data = new Uint8ClampedArray(w * h * 4); for (let y = 0; y < h; y++) data.set(p.data.subarray(((b + y) * p.width + a) * 4, ((b + y) * p.width + a + w) * 4), y * w * 4);
  return { left: c.x * Z + a, top: c.y * Z + b, width: w, height: h, data };
}
const px = (name, s, more = {}) => s && ({ name, left: s.left, top: s.top, right: s.left + s.width, bottom: s.top + s.height, imageData: { width: s.width, height: s.height, data: s.data }, ...more });
const fill = (name, s, color, more = {}) => { if (!s) return null; const m = new Uint8ClampedArray(s.data.length); for (let i = 0; i < m.length; i += 4) { m[i] = m[i + 1] = m[i + 2] = s.data[i + 3]; m[i + 3] = 255; }      // a solid colour layer: double-click it to change the colour
  return { name, vectorFill: { type: 'color', color }, mask: { left: s.left, top: s.top, right: s.left + s.width, bottom: s.top + s.height, defaultColor: 0, imageData: { width: s.width, height: s.height, data: m } }, ...more }; };
const fontOf = t => t.family === 'Fraunces' ? 'FrauncesLegon-SemiBold' : t.family === 'Reenie' ? 'ReenieBeanie' : 'Outfit-' + ({ 400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold' }[t.weight] || 'Regular');
const label = t => ({ 'DIV.name': 'Service name', 'H1.': 'THEME', 'DIV.sub': 'Subtheme', 'DIV.read': 'Scripture', 'DIV.t': 'Time', 'DIV.day': 'Day', 'DIV.at': 'Time', 'DIV.n': 'Theme', 'CITE.': 'Verse reference', 'DIV.verse': 'Verse', 'DIV.you': 'you', 'DIV.you bare': 'you' }[t.tag] || (t.tag.includes('tag') ? 'Label' : t.text.replace(/\n/g, ' ').slice(0, 30)));
async function words(t) {
  const [c, a] = rgb(t.color), s = await shot(`[data-g="${t.g}"]`, { clip: t.box }), r = t.turn * Math.PI / 180, cos = Math.cos(r), sin = Math.sin(r), f = t.px * t.zoom * Z;
  return px(label(t), s, { opacity: a, text: { text: t.text, transform: [cos, sin, -sin, cos, (t.right || t.x) * Z, t.y * Z], antiAlias: 'smooth', shapeType: 'point',
    style: { font: { name: fontOf(t) }, fontSize: f, autoLeading: false, leading: t.lead * (t.turn ? t.zoom : 1) * Z, tracking: Math.round(t.track), fillColor: c, autoKerning: true, ligatures: true, fauxBold: t.stroke }, paragraphStyle: { justification: t.right ? 'right' : 'left' } } });
}
const group = (name, children, more = {}) => { children = children.filter(Boolean); return children.length ? { name, children, opened: true, ...more } : null; };
const [f, hero, week, rows, minis] = await page.evaluate(() => [getComputedStyle(document.documentElement).getPropertyValue('--f').trim(), !!document.querySelector('.hero'), document.documentElement.className.includes('week'), [...document.querySelectorAll('.row')].map(e => e.style.getPropertyValue('--b')), document.querySelectorAll('.small i').length]);
const [r0, g0, b0] = f.split(' ').map(Number), colour = { r: r0, g: g0, b: b0 }, hex = h => ({ r: parseInt(h.slice(1, 3), 16), g: parseInt(h.slice(3, 5), 16), b: parseInt(h.slice(5, 7), 16) });
await page.evaluate(() => { document.querySelector('#scene > img').classList.add('k-pic'); document.querySelectorAll('.row').forEach((e, i) => e.classList.add('k-row' + i)); document.querySelectorAll('.small i').forEach((e, i) => e.classList.add('k-ring' + i)); });
const T = {}; for (const t of texts) (T[t.where] ??= []).push(await words(t));
const layers = [];
layers.push(group('1  PICTURE  (change every week)', [px('Picture', await shot('.k-pic')), await group('Place card', [px('Paper card', await page.$('.place') ? await shot('.place, .you:not(.bare)') : null), ...(T.card || [])])]));
if (hero) {
  layers.push(group('2  COLOUR TONE over the picture', [fill('Tint  (service colour)', await shot('.tone .hue'), colour, { blendMode: 'color' }), fill('Veil  (service colour)', await shot('.tone .deep', { cls: 'm-mask' }), colour), px('Warm light', await shot('.tone .sun'), { blendMode: 'screen' })]));
  layers.push(group('3  SPEAKER  (large)', [px('Speaker cut-out', await shot('.hero img'))]));
}
layers.push(group(week ? '4  WHITE GROUND' : '4  SERVICE COLOUR', [fill(week ? 'White  (double-click to change)' : 'Service colour  (double-click to change)', await shot('.melt', { cls: 'm-mask' }), colour), ...(week ? [] : [px('Soft light', await shot('.melt', { cls: 'm-glow' })), px('Darker foot', await shot('.melt', { cls: 'm-shade' })), px('Glow at the foot', await page.$('.aura') ? await shot('.aura') : null)])]));
if (week) for (let i = 0; i < rows.length; i++) { const box = await page.$eval('.k-row' + i, e => { const b = e.getBoundingClientRect(); return { t: b.top, b: b.bottom }; }), s = await shot('.k-row' + i); await page.addStyleTag({ content: '.nosh{box-shadow:none!important}' });
  layers.push(group(`5  DAY ${i + 1}`, [px('Block shadow', s), fill('Block colour  (double-click to change)', await shot('.k-row' + i, { cls: 'nosh' }), hex(rows[i])), ...T.row.filter(l => l && l.top >= box.t * Z - 4 && l.bottom <= box.b * Z + 4)])); }
if (minis) { const parts = []; for (let i = 0; i < minis; i++) { await page.addStyleTag({ content: '.ringonly{background:none!important}.faceonly{border-color:transparent!important;background-origin:padding-box!important;background-clip:padding-box!important;background-color:transparent!important}.baseonly{background-image:none!important;border-color:transparent!important;background-clip:padding-box!important}' });
  parts.push(group(`Portrait ${i + 1}`, [px('Circle  (clip new photos to this)', await shot('.k-ring' + i, { cls: 'baseonly' })), px('Speaker photo', await shot('.k-ring' + i, { cls: 'faceonly' }), { clipping: true }), px('Gold ring', await shot('.k-ring' + i, { cls: 'ringonly' }))])); }
  layers.push(group('5  SPEAKER  (small)', [...parts, ...T.small])); }
layers.push(group('6  WORDS', [px('Line', await page.$('.facts') ? await shot('.facts') : null), px('Verse line', await page.$('.verse') ? await shot('.verse') : null), ...(T.words || [])]));
layers.push(group('7  CHURCH LOGO  (do not change)', [px('Legon SDA logo', await shot('.end img')), ...(T.end || [])]));
const full = PNG.sync.read(await page.screenshot()); await browser.close(); server.close();
const m = (size === 'status' ? 70 : 74) * Z, guides = [[m, 'vertical'], [W * Z - m, 'vertical'], ...(size === 'status' ? [[200 * Z, 'horizontal'], [(H - 190) * Z, 'horizontal']] : [[40 * Z, 'horizontal'], [(H - 40) * Z, 'horizontal']])].map(([location, direction]) => ({ location, direction }));
const ppi = { horizontalResolution: 72, horizontalResolutionUnit: 'PPI', widthUnit: 'Inches', verticalResolution: 72, verticalResolutionUnit: 'PPI', heightUnit: 'Inches' };
const buf = writePsdBuffer({ width: W * Z, height: H * Z, imageData: { width: full.width, height: full.height, data: new Uint8ClampedArray(full.data) }, children: layers.filter(Boolean), imageResources: { resolutionInfo: ppi, gridAndGuidesInformation: { guides } } }, { noBackground: true });
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true }); fs.writeFileSync(out, buf);
console.log(path.basename(out), (buf.length / 1e6).toFixed(1) + ' MB', texts.length, 'text layers');
