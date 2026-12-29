// node brand-guide.mjs        writes output/private-brand-guide.pdf and reports anything that runs off a page
import { createRequire } from 'module'; import { execSync } from 'child_process'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const require = createRequire(import.meta.url); let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url)), b = await pw.chromium.launch(), p = await b.newPage({ viewport: { width: 1600, height: 900 } });
await p.goto(pathToFileURL(path.join(here, 'brand-guide.html')).href); await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); });
console.log('off the page:', await p.evaluate(() => [...document.querySelectorAll('section')].flatMap((s, n) => { const r = s.getBoundingClientRect(); return [...s.querySelectorAll('p,li,td,small,h2,h3,.fly')].filter(e => { const q = e.getBoundingClientRect(); return q.height && (q.bottom > r.bottom - 24 || q.right > r.right - 40); }).map(e => `${n + 1}: ${e.textContent.slice(0, 40) || e.src?.split('/').pop()}`); })));
await p.pdf({ path: path.join(here, 'output/private-brand-guide.pdf'), width: '1600px', height: '900px', printBackground: true }); await b.close();
