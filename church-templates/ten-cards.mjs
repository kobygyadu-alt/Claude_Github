// node ten-cards.mjs [hd] [day ...]      quote and prayer point cards in both sizes -> output/private-ten-<kind>-<day>[-status].jpg
import { createRequire } from 'module'; import { execSync } from 'child_process'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url)), a = process.argv.slice(2), hd = a.includes('hd'), days = a.filter(x => /^\d+$/.test(x)).map(Number), all = JSON.parse(fs.readFileSync(path.join(here, 'briefs/private-ten-cards.json'), 'utf8'));
const types = { '.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const s = http.createServer((q, r) => { const f = path.join(here, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(here + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0, '127.0.0.1');
await new Promise(r => s.once('listening', r)); const b = await pw.chromium.launch();
for (const d of days.length ? days : Object.keys(all).map(Number)) for (const kind of ['quote', 'points']) for (const size of ['feed', 'status']) {
  const p = await b.newPage({ viewport: { width: 1080, height: size === 'status' ? 1920 : 1350 }, deviceScaleFactor: hd ? 3 : 2 }); await p.goto(`http://127.0.0.1:${s.address().port}/ten-card.html?day=${d}&kind=${kind}&size=${size}`);
  const v = await p.evaluate(() => window.ready), flat = v.text.replace(/[\s\u00a0]+/g, ' '), miss = (kind === 'quote' ? [all[d].quote, all[d].by] : [all[d].theme, ...all[d].points.flat()]).filter(t => !flat.includes(t));
  await p.screenshot({ path: path.join(here, `output/private-ten-${kind}-${d}${size === 'status' ? '-status' : ''}.jpg`), type: 'jpeg', quality: 93 }); await p.close(); console.log(d, kind, size, v.bad || miss.length ? 'PROBLEM ' + miss : 'ok', v.size);
}
await b.close(); s.close();
