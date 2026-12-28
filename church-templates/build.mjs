// Usage: node build.mjs            renders every file in content/
//        node build.mjs my-week    renders content/my-week.json only
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
import { templates, setColour, tint } from './templates.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = import.meta.dirname, only = process.argv.slice(2);
const files = only.length ? only.map(n => n + '.json') : fs.readdirSync(path.join(root, 'content')).filter(f => f.endsWith('.json'));
const browser = await chromium.launch();
await Promise.all(files.map(async f => {
  const c = JSON.parse(fs.readFileSync(path.join(root, 'content', f)));
  const name = f.slice(0, -5); c.photo ||= 'assets/speaker-placeholder.svg';
  setColour(c.colour); const shade = t => t.replace(/#[0-9a-f]{6}(?:[0-9a-f]{2})?\b/gi, tint), css = shade(fs.readFileSync(path.join(root, 'style.css'), 'utf8')), html = shade(templates[c.template](c));
  const tmp = path.join(root, `.tmp-${name}.html`);
  fs.writeFileSync(tmp, `<!doctype html><meta charset="utf-8"><style>${css}</style><body${c.social && !c.template.startsWith('status') ? ' style="--lift:62px"' : ''}>${html}`);
  const page = await browser.newPage({ viewport: { width: 1080, height: c.template.startsWith('status-') ? 1920 : 1350 }, deviceScaleFactor: 2 });
  await page.goto(pathToFileURL(tmp).href); 
  await page.evaluate(({ photo, photoX = 0, photoY = 0, photoZoom = 1, photoTone }) => document.querySelectorAll(`img[src="${photo}"]`).forEach(i => { i.style.translate = `${photoX}px ${photoY}px`; i.style.scale = photoZoom; if (photoTone === 'natural') i.style.filter = i.style.filter.replace(/url\([^)]*\)/, 'contrast(1.07) saturate(1.06)'); i.style.transformOrigin = '50% 100%'; }), c);
  const warn = await page.evaluate(async () => {
    await document.fonts.ready; const out = [];
    for (const e of document.querySelectorAll('[data-w]')) { const r = document.createRange(); r.selectNodeContents(e); e.style.fontSize = 200 * e.dataset.w / e.offsetWidth + 'px'; }
    // headline blocks: every line is set to the same measure and aligned by its ink, not its box
    const cv = document.createElement('canvas').getContext('2d');
    for (const b of document.querySelectorAll('[data-block]')) { const [w0, h0, g0, t0 = -.035, s0 = 0, ...pairs] = b.dataset.block.split(','), [W, H, track, ws] = [w0, h0, t0, s0].map(Number), F = 200;
      // g0 can list a gap per line break (.24/.15); pairs like rd:.036 open one letter pair only
      const gaps = g0.split('/').map(Number), gapAt = i => (gaps[i - 1] ?? gaps.at(-1)) * 200, kern = Object.fromEntries(pairs.map(p => p.split(':'))); [...b.children].forEach(e => { e.style.letterSpacing = track + 'em'; e.style.wordSpacing = ws + 'em'; const wide = e.getBoundingClientRect().width; for (const [p, v] of Object.entries(kern)) { if (e.textContent.includes(p)) { e.innerHTML = e.innerHTML.replaceAll(p, `<span style="letter-spacing:${track + +v}em">${p[0]}</span>${p[1]}`); } } e.dataset.extra = (e.getBoundingClientRect().width - wide) / F; });
      const m = [...b.children].map(e => { cv.font = `800 ${F}px Tight`; cv.letterSpacing = track * F + 'px'; cv.wordSpacing = ws * F + 'px'; const t = cv.measureText(e.textContent); return { e, l: -t.actualBoundingBoxLeft, w: t.actualBoundingBoxRight + t.actualBoundingBoxLeft + e.dataset.extra * F, a: t.actualBoundingBoxAscent, base: 0 }; });
      const k = m.map(x => W / x.w), sizes = k.slice().sort((a, b) => a - b), cap = sizes[0] * 2.1; let s = k.map(v => Math.min(v, cap));
      const tall = () => m.reduce((h, x, i) => h + x.a * s[i] + (i ? gapAt(i) : 0), 0); const g = m.slice(1).reduce((q, _, i) => q + gapAt(i + 1), 0), r = Math.min(1, (H - g) / (tall() - g)); s = s.map(v => v * r);
      let y = 0; m.forEach((x, i) => { y += (i ? gapAt(i) : 0) + x.a * s[i]; const fs = F * s[i]; x.e.style.fontSize = fs + 'px'; const box = x.e.getBoundingClientRect(), par = b.getBoundingClientRect(); const span = document.createElement('i'); span.style.cssText = 'display:inline-block;width:0;height:0'; x.e.append(span); const baseline = span.getBoundingClientRect().bottom - box.top; span.remove(); x.e.style.transform = `translate(${-x.l * s[i]}px,${y - baseline}px)`; }); }
    // single-line names shrink to their column
    for (const e of document.querySelectorAll('[data-one]')) { let f = parseFloat(getComputedStyle(e).fontSize); while (e.scrollWidth > e.clientWidth + 1 && f > 18) e.style.fontSize = (f -= .5) + 'px'; if (e.scrollWidth > e.clientWidth + 1) out.push('name too long: ' + e.innerText); }
    // shrink wording until it fits its box, so long themes and names still work
    for (const e of document.querySelectorAll('[data-fit]')) { const k = [...e.querySelectorAll('h2,p:not(.sub)')]; let n = 0;
      while ((e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1) && n++ < 60) k.forEach(x => { const small = e.matches('.topic') && x.tagName === 'P'; x.style.fontSize = Math.max(small ? 25 : 18, parseFloat(getComputedStyle(x).fontSize) * (small ? .955 : .975)) + 'px'; });
      if (n >= 60) out.push('text too long: ' + e.innerText.slice(0, 40)); }
    const shrink = (e, bad) => { const k = [...e.querySelectorAll('b,span')]; let n = 0; while (bad() && n++ < 24) k.forEach(x => x.style.fontSize = Math.max(17, parseFloat(getComputedStyle(x).fontSize) * .97) + 'px'); if (bad()) out.push('details too long: ' + e.innerText.slice(0, 40)); };
    // details section: shrink a cell's wording until it fits its column
    for (const box of document.querySelectorAll('.info')) { const row = box.querySelector('.row'); if (!row) continue; const k = [...row.querySelectorAll('.cell')], f = parseFloat(getComputedStyle(box).getPropertyValue('--f')), g = parseFloat(getComputedStyle(box).getPropertyValue('--g'));
      const over = () => row.scrollWidth > row.clientWidth + 1 || k.some(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 2), fit = lo => { let z = 1; while (over() && z > lo) { z -= .02; box.style.setProperty('--f', f * z + 'px'); box.style.setProperty('--g', Math.max(22, g * z) + 'px'); } };
      fit(.8); if (over()) { k.forEach(e => e.classList.add('wraps')); row.style.gridTemplateColumns = row.style.gridTemplateColumns.replaceAll('max-content', '0'); fit(.58); } if (over()) out.push('details too long'); }
    for (const e of document.querySelectorAll('.facts')) shrink(e, () => e.scrollWidth > e.clientWidth + 1);
    for (const e of document.querySelectorAll('.statusfacts')) { let z = 1; while (e.scrollWidth > e.clientWidth + 1 && z > .5) e.style.setProperty('--z', z -= .03); }
    for (const e of document.querySelectorAll('.refbar')) { let z = 33; while (e.scrollWidth > e.clientWidth + 1 && z > 22) e.style.fontSize = --z + 'px'; }
    for (const e of document.querySelectorAll('.bar')) shrink(e, () => e.lastElementChild.getBoundingClientRect().right > e.getBoundingClientRect().right - 32);
    for (const e of document.querySelectorAll('.trio')) shrink(e, () => e.scrollWidth > e.clientWidth + 1 || e.offsetHeight > 112);
    for (const e of document.querySelectorAll('.stack')) shrink(e, () => e.scrollWidth > e.clientWidth + 1 || e.offsetHeight > (e.matches('.tall') ? 370 : e.offsetWidth > 450 ? 142 : 200));
    for (const e of document.querySelectorAll('.tape')) shrink(e, () => e.offsetHeight > 124);
    for (const i of document.images) if (!i.naturalWidth) out.push('missing image: ' + i.src);
    return out; });
  await page.screenshot(c.png ? { path: path.join(root, 'output', name + '.png') } : { path: path.join(root, 'output', name + '.jpg'), type: 'jpeg', quality: 93 });
  fs.unlinkSync(tmp); await page.close(); console.log(name, warn.length ? '⚠ ' + warn.join('; ') : 'ok');
}));
await browser.close();
