// Three directions. node options.mjs <brand-kit folder> <photo folder>
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const [kit,ph]=process.argv.slice(2), here=path.dirname(fileURLToPath(import.meta.url));
const b=(f,m)=>`data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const F=n=>b(`${kit}/05-Fonts/desktop-ttf/${n}.ttf`,'font/ttf'), P=n=>b(`${ph}/${n}.jpg`,'image/jpeg');
const Y=b(`${kit}/01-Logos/iries-logo-yellow-on-dark.png`,'image/png'), G=b(`${kit}/01-Logos/iries-logo-green-on-light.png`,'image/png');
const css=`@font-face{font-family:C;src:url(${F('CormorantGaramond-BoldItalic')})}@font-face{font-family:M;font-weight:800;src:url(${F('Montserrat-ExtraBold')})}@font-face{font-family:M;font-weight:600;src:url(${F('Montserrat-SemiBold')})}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;font:600 28px/1.35 M}.c{font-family:C;letter-spacing:-.015em;line-height:.92}.x{font-weight:800}.a{position:absolute}`;
// square close-up: centre (cx,cy) and side s, in 1500x2000 photo units
const crop=(n,cx,cy,s,px)=>`<div style="width:${px}px;height:${px}px;overflow:hidden;position:relative"><img src="${P(n)}" style="position:absolute;width:${1500*px/s}px;left:${-(cx-s/2)*px/s}px;top:${-(cy-s/2)*px/s}px"></div>`;
const word=(t,bg,fg)=>`<div style="width:360px;height:360px;background:${bg};color:${fg};display:flex;align-items:flex-end;padding:0 0 44px 44px"><span class="x" style="font-size:82px;letter-spacing:-.045em;line-height:.9">${t}</span></div>`;
const zig=(()=>{let p='0 0,100% 0,100% calc(100% - 14px)';const n=26;for(let i=n*2;i>=0;i--)p+=`,${i/(n*2)*100}% ${i%2?'100%':'calc(100% - 14px)'}`;return p})();
const row=(n,u,w)=>`<div style="display:grid;grid-template-columns:124px 1fr;align-items:baseline;margin-top:24px"><span class="x" style="font-size:50px;letter-spacing:-.03em;color:#184E22">${n}</span><span style="font-size:29px;line-height:1.25">${u}<br><span class="x">${w}</span></span></div>`;
const O={
receipt:`<body style="background:#1d120b">
 <img class="a" src="${P('yam')}" style="width:1460px;left:${925-749*.9733}px;top:${700-1025*.9733}px">
 <!-- wood continued to the left by stretching the photo's own edge along the grain -->
 <div class="a" style="left:0;top:0;width:198px;height:1350px;overflow:hidden"><img src="${P('yam')}" style="position:absolute;left:0;top:${700-1025*.9733}px;width:${1460*198/56}px;height:${2000*.9733}px"></div>
 <div class="a" style="inset:0;background:linear-gradient(90deg,#0B1C1588,#0B1C1500 75%)"></div>
 <div class="a" style="left:84px;top:84px;width:520px;filter:drop-shadow(0 3px 3px #0007) drop-shadow(14px 26px 30px #000a)">
 <div style="height:1182px;clip-path:polygon(${zig});background:linear-gradient(100deg,#f3ebdd,#fffdf6 22%,#faf5ef 60%,#efe6d6);padding:56px 48px;color:#0B1C15;position:relative">
 <img src="${G}" style="width:196px;display:block">
 <div class="c" style="font-size:92px;color:#184E22;margin-top:60px">Order<br>for 2027</div>
 <div style="border-top:3px dotted #184E2266;margin:38px 0 12px"></div>
 ${row(12,'months of','good health')}${row(52,'weeks of','asomdwe')}${row(365,'days to','chop well')}
 <div style="border-top:3px dotted #184E2266;margin:44px 0 40px"></div>
 <div class="c" style="font-size:64px;color:#C5542C">Afehyia pa!</div>
 <div style="font-size:28px;margin-top:26px">Thank you for 2026.</div>
 <div class="x a" style="left:48px;bottom:60px;font-size:28px">WhatsApp 0504-733-626</div></div></div>`,
photo:`<body style="background:#0B1C15;color:#FBE7B1">
 <img class="a" src="${P('tilapia')}" style="width:1230px;left:-78px;top:-496px">
 <div class="a" style="inset:0;background:linear-gradient(180deg,#0B1C1500 56%,#0B1C15cc 70%,#0B1C15 79%)"></div>
 <div class="a c" style="left:68px;top:948px;font-size:158px;color:#FFD35A;line-height:.86">Chop well<br>in 2027.</div>
 <img class="a" src="${Y}" style="right:72px;top:1040px;width:196px">
 <div class="a" style="left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between"><span>Afehyia pa!</span><span>WhatsApp 0504-733-626</span></div>`,
grid:`<body style="background:#FAF5EF;color:#0B1C15"><div style="display:grid;grid-template-columns:repeat(3,360px)">
 ${word('Happy','#FFD35A','#184E22')}${crop('jollof',960,1060,640,360)}${crop('okro',760,1130,760,360)}
 ${crop('curry',820,1190,640,360)}${word('New','#184E22','#FFD35A')}${crop('tilapia',880,1090,700,360)}
 ${crop('yam',820,900,760,360)}${crop('palava',900,1080,680,360)}${word('Year','#C5542C','#FFFDF6')}</div>
 <img class="a" src="${G}" style="left:64px;bottom:88px;width:230px"><div class="a" style="right:64px;bottom:78px;text-align:right"><div class="c" style="font-size:68px;color:#184E22">Afehyia pa!</div><div style="margin-top:16px;font-size:27px">WhatsApp 0504-733-626</div></div>`,
};
const br=await chromium.launch();
await Promise.all(Object.entries(O).map(async([n,h])=>{const g=await br.newPage({deviceScaleFactor:2,viewport:{width:1080,height:1350}});await g.setContent(`<!doctype html><style>${css}</style>${h}`);await g.evaluate(()=>Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())]));await g.waitForTimeout(300);await g.screenshot({path:`${here}/option-${n}.png`})}));
await br.close();
