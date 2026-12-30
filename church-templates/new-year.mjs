// node new-year.mjs [hd]      -> output/private-newyear-feed.jpg and -status.jpg
import { createRequire } from 'module'; import { execSync } from 'child_process'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url)), hd = process.argv.includes('hd'), b = await pw.chromium.launch();
for (const z of ['feed', 'status']) { const h = z === 'status' ? 1920 : 1350, p = await b.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: hd ? 3 : 2 }); await p.goto(pathToFileURL(path.join(here, 'new-year.html')).href + '?size=' + z); await p.evaluate(() => window.ready);
  console.log(z, await p.evaluate(() => [...document.querySelectorAll('h1,.verse,.foot')].map(e => { const r = e.getBoundingClientRect(); return [e.className || 'h1', Math.round(r.top), Math.round(r.bottom), e.scrollWidth > e.clientWidth + 1 ? 'WIDE' : 'ok'].join(' '); })));
  await p.screenshot({ path: path.join(here, `output/private-newyear-${z}.jpg`), type: 'jpeg', quality: hd ? 96 : 93 }); await p.close(); }
await b.close();
