// node backdrop.mjs [pixels per foot, default 200] [design…]     -> output/private-backdrop-<design>.jpg
import { createRequire } from 'module'; import { execSync } from 'child_process'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url)), F = +(process.argv[2] || 200), list = process.argv.length > 3 ? process.argv.slice(3) : ['stones', 'path', 'kneel'], b = await pw.chromium.launch();
await Promise.all(list.map(async d => { const p = await b.newPage({ viewport: { width: 3800, height: 2000 }, deviceScaleFactor: F / 200 }); await p.goto(pathToFileURL(path.join(here, ['people', 'roots'].includes(d) ? 'backdrop-idea.html' : ['ember', 'dawn', 'emerald'].includes(d) ? 'backdrop-tone.html' : 'backdrop.html')).href + '?design=' + d); console.log(d, (await p.evaluate(() => window.ready)).join(' | ')); await p.screenshot({ path: path.join(here, `output/private-backdrop-${d}.jpg`), type: 'jpeg', quality: 94 }); }));
await b.close();
