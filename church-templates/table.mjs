// Every service in a week file, on the church's table.
// node table.mjs briefs/private-week.json [prayer|worship|study|communion|washing|week] [hd]
// Writes output/private-table-<service>.jpg (feed) and -status.jpg (WhatsApp). hd = 3240 px wide.
import { createRequire } from 'module';
import { execSync } from 'child_process';
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url)), args = process.argv.slice(2), hd = args.includes('hd'), a4 = args.includes('a4');
const tag = (args.find(a => a.startsWith('tag=')) || '').slice(4), file = path.resolve(args[0]), brief = JSON.parse(fs.readFileSync(file, 'utf8')), rel = path.relative(here, file);
if (rel.startsWith('..')) throw new Error('Keep the week file inside church-templates');
const pick = args.slice(1).filter(a => a !== 'hd' && a !== 'a4' && !a.startsWith('tag=')), todo = pick.length ? pick : [...Object.keys(brief.services), 'week'];
const types = { '.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const f = path.join(here, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!f.startsWith(here + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await pw.chromium.launch();
try {
  for (const s of todo) for (const size of a4 ? ['a4'] : ['feed', 'status']) {
    const page = await browser.newPage({ viewport: { width: 1080, height: size === 'status' ? 1920 : size === 'a4' ? 1527 : 1350 }, deviceScaleFactor: hd ? 3 : 2 });
    await page.goto(`http://127.0.0.1:${server.address().port}/table.html?service=${s}&size=${size}&brief=${encodeURIComponent(rel)}`);
    const tops = await page.evaluate(() => window.ready);
    const { text, bad } = await page.evaluate(() => {
      const norm = e => e.textContent, out = [], R = e => e.getBoundingClientRect(), hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
      const all = [...document.querySelectorAll('.name,h1,.sub,.verse,.facts,.facts p,.t,.row,.row > div,.end')];
      for (const e of all) { const r = R(e); if (r.left < 20 || r.right > 1070 || r.bottom > innerHeight - (innerHeight > 1800 ? 190 : 26) || e.scrollWidth > e.clientWidth + 2) out.push('edge: ' + norm(e).slice(0, 30)); }
      const st = document.querySelector('.strip'); if (st && (R(st).right > 1062 || R(st).left < 18)) out.push('name strip too close to the edge');
      const c = [...document.querySelector('.sheet').children]; c.forEach((e, i) => { if (i && R(e).top < R(c[i - 1]).bottom - 4 && c[i - 1].tagName !== 'H1') out.push('overlap: ' + norm(e).slice(0, 30)); });
      if (window.printLow) out.push('photo print runs into the words');
      return { text: document.body.innerText.replace(/\s+/g, ' '), bad: out };
    });
    const v = brief.services[s], want = v ? [...(v.picture || v.speakerStyle === 'hero' ? [] : ['a place for', 'you']), v.name, v.theme, v.sub, ...(v.speakers ? v.speakers.map(p => p.name) : [v.speaker]), v.scripture, v.venue, v.note, ...(size === 'status' && !v.speakers?.some(p => p.photo) ? [v.verse, v.verseRef] : []), v.big || v.time, v.dayText] : Object.values(brief.services).flatMap(x => [x.name, x.theme, x.time, x.short || x.venue]);
    const missing = want.filter(t => t && !text.replace(/\s/g, '').includes(t.replace(/\s/g, '')));
    const out = path.join(here, `output/private-table-${s}${tag ? '-' + tag : ''}${size === 'feed' ? '' : '-' + size}${hd ? '-hd' : ''}.jpg`);
    await page.screenshot({ path: out, type: 'jpeg', quality: hd ? 95 : 93 }); await page.close();
    console.log(path.basename(out), '| missing:', missing, '| problems:', bad, '| content ends at', tops);
  }
} finally { await browser.close(); server.close(); }
