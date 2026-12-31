// Sets real type and real logos over finished pictures.
// Usage: NODE_PATH=$(npm root -g) node compose.mjs posters.mjs [name ...]
// s.html holds layers placed under the text and logos, such as depth type and cut-outs; DPR=1 gives a quick preview, dpr: 4 a 4320 px file.
// posters.mjs exports { fonts, posters }. See example.mjs. Positions are in px on a 1080-wide canvas.
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { pathToFileURL } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
const file = path.resolve(process.argv[2] ?? ''), dir = path.dirname(file), only = process.argv.slice(3), { fonts, posters, out = 'output' } = await import(pathToFileURL(file));
const studio = path.resolve(import.meta.dirname, '../../../../church-templates/fonts'), house = { Archivo: 'Archivo.ttf', Manrope: 'pairs/Manrope.woff2', Urbanist: 'pairs/Urbanist.woff2', InterTight: 'InterTight.ttf', Anton: 'Anton.ttf', Bricolage: 'Bricolage.ttf' };
const url = p => pathToFileURL(path.resolve(dir, p)).href, need = p => { if (!fs.existsSync(path.resolve(dir, p))) throw Error('File not found: ' + p); return p; };
const face = [...Object.entries(house).map(([n, f]) => [n, path.join(studio, f), '100 900']), ...(fonts ?? []).map(([n, f, w, s]) => [n, path.resolve(dir, need(f)), w ?? '400', s])].map(([n, f, w, s = 'normal']) => `@font-face{font-family:"${n}";src:url("${pathToFileURL(f)}");font-weight:${w};font-stretch:62% 125%;font-style:${s}}`).join('');
fs.mkdirSync(path.join(dir, out), { recursive: true });
const place = o => `${o.b != null ? `bottom:${o.b}px` : `top:${o.y}px`};${o.r != null ? `right:${o.r}px` : `left:${o.x ?? 80}px`};width:${o.w}px;`;
const browser = await chromium.launch(); let faults = 0;
for (const p of posters) { if (only.length && !only.includes(p.name)) continue;
  for (const [kind, H] of [['feed', 1350], ['status', 1920]]) { const s = p[kind]; if (!s) continue;
    const text = (s.text ?? []).map(t => `<div class="t k" style="${place({ w: 1000 - (t.x ?? 80), ...t })};color:${t.color ?? p.ink};text-align:${t.align ?? 'left'}">${t.lines.map(([h, st]) => `<div style="${st}">${h}</div>`).join('')}</div>`).join('');
    const logo = (s.logos ?? []).map(l => `<img class=k src="${url(need(l.src))}" style="position:absolute;${place(l)}">`).join(''), shape = (s.shapes ?? []).map(x => `<i style="position:absolute;${place(x)}height:${x.h}px;background:${x.fill}"></i>`).join('');
    const tmp = path.join(dir, `.tmp-${p.name}-${kind}.html`), page = await browser.newPage({ viewport: { width: 1080, height: H }, deviceScaleFactor: +(process.env.DPR ?? p.dpr ?? 2) });
    fs.writeFileSync(tmp, `<!doctype html><meta charset=utf-8><style>${face}*{box-sizing:border-box;margin:0}body{width:1080px;height:${H}px;overflow:hidden;position:relative}#pic,#tone{position:absolute;inset:0}${s.image ? `#pic{background:url("${url(need(s.image))}") ${s.focus ?? '50% 50%'}/cover}` : ''}#tone{background:${s.tone ?? 'none'}}.t{position:absolute;font-synthesis:none}b{font-weight:var(--b,800)}</style>${s.image ? '<div id=pic></div>' : ''}${s.html ?? ''}<div id=tone></div>${shape}${text}${logo}`);
    await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())]).then(() => 0));
    const hide = v => page.evaluate(v => document.querySelectorAll('.k').forEach(e => e.style.visibility = v), v);
    await hide('hidden'); const clean = (await page.screenshot({ scale: 'css' })).toString('base64'); await hide('');
    const warn = await page.evaluate(async ({ clean, H }) => { const out = [], im = new Image(); im.src = 'data:image/png;base64,' + clean; await im.decode();
      const c = document.createElement('canvas'); c.width = 1080; c.height = H; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 1080, H);
      const L = q => q.slice(0, 3).reduce((s, v, i) => (v /= 255, s + [.2126, .7152, .0722][i] * (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)), 0);
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), box = [];
      for (let n; n = w.nextNode();) { if (!n.textContent.trim() || !n.parentElement.closest('.t')) continue; const cs = getComputedStyle(n.parentElement), f = parseFloat(cs.fontSize), ink = L(cs.color.match(/[\d.]+/g).map(Number)), r = document.createRange(); r.selectNodeContents(n); const say = `"${n.textContent.trim().slice(0, 26)}"`;
        if (f < 24) out.push(say + ' is under 24 px'); if (!document.fonts.check(`${cs.fontStyle} ${cs.fontWeight} 20px ${cs.fontFamily}`)) out.push('font missing for ' + say);
        for (const q of r.getClientRects()) { box.push([say, n.parentElement.closest('.t'), q]); if (q.left < 60 || q.right > 1020 || q.top < 40 || q.bottom > H - (H > 1500 ? 200 : 40) || H > 1500 && q.top < 200) out.push(say + ' is outside the safe area');
          const d = g.getImageData(q.left, q.top + q.height * .15, q.width, q.height * .7).data, k = []; for (let i = 0; i < d.length; i += 44) { const l = L([d[i], d[i + 1], d[i + 2]]); k.push((Math.max(l, ink) + .05) / (Math.min(l, ink) + .05)); }
          k.sort((a, z) => a - z); const worst = k[Math.floor(k.length * .08)], min = f >= 40 ? 3 : 4.5; if (worst < min) out.push(`${say} contrast ${worst.toFixed(1)}:1, needs ${min}:1`); } }
      const logos = [...document.querySelectorAll('img.k')].map(e => ['logo', e, e.getBoundingClientRect()]); for (const [, , q] of logos) if (q.left < 50 || q.right > 1030 || q.top < 40 || q.bottom > H - 40) out.push('logo is outside the safe area');
      const all = [...box, ...logos]; all.forEach(([a, e, p], i) => all.slice(i + 1).forEach(([z, f, q]) => { if (e !== f && p.left < q.right && q.left < p.right && p.top < q.bottom && q.top < p.bottom) out.push(`${a} touches ${z}`); }));
      return [...new Set(out)]; }, { clean, H });
    const jpg = path.join(dir, out, `${p.name}-${kind}.jpg`); await page.screenshot({ path: jpg, type: 'jpeg', quality: +(process.env.Q ?? 92) }); fs.unlinkSync(tmp); await page.close(); faults += warn.length;
    console.log(path.basename(jpg), warn.length ? '\n  CHECK ' + warn.join('\n  CHECK ') : 'ok'); } }
await browser.close(); console.log(faults ? `${faults} to check` : 'All clear');
