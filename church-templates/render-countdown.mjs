// node render-countdown.mjs          countdown.html        -> output/private-countdown-green.jpg
// node render-countdown.mjs bright   countdown-bright.html -> output/private-countdown-bright.jpg
// blue, clay, plum or midnight use the bright layout in church palette colours
// add "status" for the 1080x1920 WhatsApp size, e.g. node render-countdown.mjs plum status
import { createRequire } from 'module';
import { execSync } from 'child_process';
import http from 'http'; import fs from 'fs'; import path from 'path';
import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url));
const name = process.argv[2] || 'green';
if (!['green', 'bright', 'blue', 'clay', 'plum', 'midnight', 'coral', 'moss', 'ice', 'orange', 'stone', 'altar', 'altar-hands', 'altar-clock', 'altar-night', 'altar-slate', 'altar-paper', 'altar-sand', 'altar-kraft', 'altar-concrete', 'altar-tomorrow', 'altar-tomorrow-sand', 'altar-tomorrow-concrete', 'altar-tonight'].includes(name)) throw new Error('Unknown version: ' + name);
const bright = name !== 'green', status = process.argv.includes('status');
const hd = process.argv.includes('hd');      // 3240 px wide, for the final files
const post = (process.argv.find(a => a.startsWith('post=')) || '').slice(5); // post=2026-12-30 overrides postDate
if ((status || post) && !bright) throw new Error('The status size and post= are not available for green');
const types = { '.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const server = http.createServer((q, r) => {
  const f = path.join(here, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!f.startsWith(here + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) return r.writeHead(404).end();
  r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const browser = await pw.chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: status ? 1920 : 1350 }, deviceScaleFactor: hd ? 3 : 2 });
  await page.goto(`http://127.0.0.1:${server.address().port}/${['altar-hands', 'altar-tonight'].includes(name) ? name : name.startsWith('altar-tomorrow') ? 'altar-tomorrow' : name.startsWith('altar-') ? 'altar-clock' : name === 'altar' ? 'back-to-the-altar' : name === 'stone' ? 'countdown-stone' : bright ? 'countdown-bright' : 'countdown'}.html?colour=${name}${status ? '&size=status' : ''}${post ? '&post=' + post : ''}`);
  await page.evaluate(() => window.ready);
  const b = JSON.parse(fs.readFileSync(path.join(here, `briefs/private-${name.startsWith('altar') ? 'altar' : 'countdown'}.json`), 'utf8'));
  const { text, bad } = await page.evaluate(() => ({ text: document.body.textContent,
    bad: [...document.querySelectorAll('.card,.num,.togo,.theme,.badge div,.foot,.say,.name,.theme h1,.theme p,.facts,h1,.sub,.foot > div')].filter(e => { const r = e.getBoundingClientRect(); return e.scrollWidth > e.clientWidth + 1 || r.left < 0 || r.right > 1080 || r.bottom > innerHeight - 10; }).map(e => e.textContent.trim()) }));
  if (name === 'stone') b.badge = [b.badge.join(' ')];
  const missing = (name.startsWith('altar-') ? [...(/^altar-to(morrow|night)/.test(name) ? '' : name !== 'altar-hands' ? b.askRound : b.ask).split('\n'), b.title.replace(/\n/g, ' '), b.event, ...b.time.split(' '), b.venue] : name === 'altar' ? [...b.title.split('\n'), ...b.sub.split('\n'), b.event, ...b.time.split(' '), b.venue, b.verse, b.verseRef] : [...b.badge, ...b.venue, b.theme, b.time, b.phone, b.website, b.whatsapp]).filter(t => t && !text.includes(t));
  console.log('Missing words:', missing, '| Does not fit:', bad);
  const out = path.join(here, `output/private-${name.startsWith('altar') ? '' : 'countdown-'}${post ? post + '-' : ''}${name === 'plum' ? 'plum-new' : name}${status ? '-status' : ''}${hd ? '-hd' : ''}.jpg`);
  await page.screenshot({ path: out, type: 'jpeg', quality: hd ? 96 : 93 }); console.log(out);
} finally { await browser.close(); server.close(); }
