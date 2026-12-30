// node new-year-thanks.mjs [hd]      -> output/private-ny-<design>-<size>.jpg
import { createRequire } from 'module'; import { execSync } from 'child_process'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const brand = (process.argv.find(a => a.startsWith('brand=')) || '').slice(6), only = (process.argv.find(a => a.startsWith('only=')) || '').slice(5);      // brand=sign|top|band, only=crown|praise
const here = path.dirname(fileURLToPath(import.meta.url)), hd = process.argv.includes('hd'), b = await pw.chromium.launch();
for (const k of ['crown', 'praise'].filter(k => !only || k === only)) for (const z of ['feed', 'status']) { const h = z === 'status' ? 1920 : 1350, p = await b.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: hd ? 3 : 2 }); await p.goto(pathToFileURL(path.join(here, 'new-year-thanks.html')).href + `?design=${k}&size=${z}&brand=${brand}`); await p.evaluate(() => window.ready);
  console.log(k, z, await p.evaluate(() => [...document.querySelectorAll('.eye,h1,p,.foot')].map(e => { const r = e.getBoundingClientRect(); return [e.className || 'h1', Math.round(r.top), Math.round(r.bottom), e.scrollWidth > e.clientWidth + 1 ? 'WIDE' : 'ok'].join(' '); })));
  await p.screenshot({ path: path.join(here, `output/private-ny-${k}-${z}${brand && '-' + brand}.jpg`), type: 'jpeg', quality: hd ? 96 : 93 }); await p.close(); }
await b.close();
