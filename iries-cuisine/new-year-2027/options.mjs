// The three-post New Year series, feed and story sizes. node options.mjs <brand-kit folder> <photo folder> [frames folder: only renders the moving order slip]
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const [kit,ph,frames]=process.argv.slice(2), here=path.dirname(fileURLToPath(import.meta.url));
const b=(f,m)=>`data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const F=n=>b(`${kit}/05-Fonts/desktop-ttf/${n}.ttf`,'font/ttf'), P=n=>b(`${ph}/${n}.jpg`,'image/jpeg');
const Y=b(`${kit}/01-Logos/iries-logo-yellow-on-dark.png`,'image/png'), G=b(`${kit}/01-Logos/iries-logo-green-on-light.png`,'image/png');
const css=`@font-face{font-family:C;src:url(${F('CormorantGaramond-BoldItalic')})}@font-face{font-family:M;font-weight:800;src:url(${F('Montserrat-ExtraBold')})}@font-face{font-family:M;font-weight:600;src:url(${F('Montserrat-SemiBold')})}
*{box-sizing:border-box;margin:0}body{position:relative;overflow:hidden;font:600 30px/1.3 M}.c{font-family:C;letter-spacing:-.015em;line-height:.92}.x{font-weight:800}.a{position:absolute}`;
const TEL='WhatsApp 0504-733-626';
// photo placed so that photo point (px,py) in 1500x2000 units lands on (x,y)
const at=(n,k,px,py,x,y)=>`<img class="a" src="${P(n)}" style="width:${1500*k}px;left:${x-px*k}px;top:${y-py*k}px">`;
const n=24, zig='0 0,100% 0,100% calc(100% - 13px)'+Array.from({length:n*2+1},(_,j)=>{const i=n*2-j;return `,${i/(n*2)*100}% ${i%2?'100%':'calc(100% - 13px)'}`}).join('');
const noise=(f,o)=>`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='600' height='600'><filter id='f'><feTurbulence type='fractalNoise' baseFrequency='${f}' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .3 0 0 0 0 .22 0 0 0 0 .12 0 0 0 ${o} -${o*.42}'/></filter><rect width='600' height='600' filter='url(#f)'/></svg>`)}")`;
const row=(q,u,w)=>`<div data-s style="display:grid;grid-template-columns:138px 1fr;align-items:center;margin-top:24px"><span class="x" style="font-size:60px;letter-spacing:-.045em;color:#184E22">${q}</span><span style="font-size:31px;line-height:1.18">${u}<br><span class="x">${w}</span></span></div>`;
const D={feed:{h:1350},story:{h:1920}};
const O={
receipt(s){const t=s?330:92,H=1152;return `<body style="background:#1d120b"><div id="bg" class="a" style="inset:0;transform-origin:850px 900px">${s?at('jollof',1.4,960,1130,850,900):at('jollof',1.24,960,1130,872,650)}</div>
 <div class="a" style="inset:0;background:linear-gradient(90deg,#0b1c1577,#0b1c1500 70%)"></div>
 <div id="sh" class="a" style="left:78px;top:${t+H-60}px;width:500px;height:46px;background:#000;filter:blur(24px);opacity:.75"></div>
 <div class="a" style="left:72px;top:${t}px;width:540px;filter:drop-shadow(0 2px 2px #0007) drop-shadow(12px 18px 22px #0009)">
 <div id="slip" style="height:${H}px;clip-path:polygon(${zig});padding:54px 52px;color:#0B1C15;position:relative;background:linear-gradient(180deg,#fffdf600 0,#fffdf600 596px,#8a745026 604px,#ffffff99 608px,#fff0 650px,#fff0 calc(100% - 115px),#ffffffb0 calc(100% - 58px),#8a745045 100%),linear-gradient(96deg,#eadfcb,#fbf6ec 14%,#fffdf6 40%,#f8f1e4 78%,#e9dcc6)">
 <div class="a" style="inset:0;background:${noise(.9,.9)};opacity:.22;mix-blend-mode:multiply"></div>
 <img src="${G}" style="width:196px;display:block;position:relative">
 <div style="filter:url(#ink);position:relative">
 <div class="c" style="font-size:96px;color:#184E22;margin-top:50px">Order<br>for 2027</div>
 <div style="border-top:3px dotted #184E2277;margin:40px 0 0" data-s></div>
 ${row(12,'months of','good health')}${row(52,'weeks of','asomdwe')}${row(365,'days to','chop well')}
 <div style="border-top:3px dotted #184E2277;margin:34px 0 28px"></div>
 <div data-s class="x" style="font-size:31px">Total</div>
 <div class="c" style="font-size:54px;line-height:1;color:#C5542C;margin-top:12px;white-space:nowrap"><span data-s>everything is alright,</span><br><span data-s>everything is Irie.</span></div>
 <div id="sign" style="font-size:28px;line-height:1.4;margin-top:44px">Afehyia pa!<br><span class="x">${TEL}</span></div></div></div></div>
 <svg width="0" height="0"><filter id="ink" x="-5%" width="110%"><feTurbulence type="fractalNoise" baseFrequency=".35" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.1" result="d"/><feColorMatrix in="n" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -1.5 1.78" result="m"/><feComposite in="d" in2="m" operator="in"/></filter></svg>`},
photo(s){const y=s?1500:1128,f=s?1668:1262;return `<body style="background:#0B1C15;color:#FBE7B1">${s?at('tilapia2',.9,750,510,540,236):at('tilapia2',.735,750,510,540,44)}
 <div class="a" style="inset:0;background:radial-gradient(circle at 52% ${s?40:34}%,#ffb35a30,#0B1C1500 45%),linear-gradient(180deg,${s?'#0B1C15 0,#0B1C15 7%,#0B1C1500 19%,#0B1C1500 60%,#0B1C15dd 69%,#0B1C15 74%':'#0B1C1500 60%,#0B1C15cc 70%,#0B1C15 76%'})"></div>
 <div class="a c" style="left:0;right:0;text-align:center;top:${y-124}px;font-size:146px;line-height:1;color:#FFD35A;white-space:nowrap">Chop well in 2027.</div>
 <img class="a" src="${Y}" style="left:72px;top:${f-52}px;width:200px"><div class="a" style="right:72px;top:${f-36}px">${TEL}</div>`},
grid(s){const h=s?530:400,w=(t,bg,fg)=>`<div style="height:${h}px;background:${bg};color:${fg};display:flex;align-items:flex-end;padding:0 0 48px 60px"><span class="x" style="font-size:134px;letter-spacing:-.055em;line-height:.9">${t}</span></div>`,
 im=(...a)=>`<div style="height:${h}px;position:relative;overflow:hidden">${at(...a,270,h/2)}</div>`,k=s?1.2:1;
 return `<body style="background:#FAF5EF;color:#0B1C15"><div style="display:grid;grid-template-columns:540px 540px">
 ${w('Happy','#FFD35A','#184E22')}${im('jollof',.68*k,850,1130)}${im('okro',.62*k,745,1130)}${w('New','#184E22','#FFD35A')}${w('Year','#C5542C','#FFFDF6')}${im('curry',.72*k,850,1190)}</div>
 <img class="a" src="${G}" style="left:60px;top:${h*3+(s?70:42)}px;width:${s?240:200}px"><div class="a" style="right:60px;top:${h*3+(s?90:56)}px">${TEL}</div>`},
};
const br=await chromium.launch();
if(frames){ // paper feeds down one line at a time; the last frame is the still
 const N=331; // hold the last frame when encoding
 await Promise.all([0,1,2,3].map(async k=>{const g=await br.newPage({viewport:{width:1080,height:1920}});
 await g.setContent(`<!doctype html><style>${css}body{width:1080px;height:1920px}</style>${O.receipt(true)}`);
 await g.evaluate(async()=>{await Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())]);
  const slip=document.getElementById('slip'),sh=document.getElementById('sh'),bg=document.getElementById('bg'),top=slip.getBoundingClientRect().top,full=slip.offsetHeight;
  const els=[...document.querySelectorAll('[data-s]')],stops=els.map(e=>e.getBoundingClientRect().bottom-top+44);stops.push(full);els.push(document.getElementById('sign'));
  // header, 12, 52, 365, Total, alright, Irie, sign-off
  const at=[0,1.1,2.4,3.7,5.1,6.3,7.4,8.7],ease=v=>{v=Math.max(0,Math.min(1,v));return 1-Math.pow(1-v,3)};
  window.draw=t=>{let h=stops[0];for(let i=1;i<at.length;i++){h+=(stops[i]-stops[i-1])*ease((t-at[i])/.42);els[i].style.visibility=t>at[i]?'visible':'hidden'}
   slip.style.height=h+'px';sh.style.top=(top+h-60)+'px';const z=1+.05*Math.pow(1-Math.min(1,t/11),2);bg.style.transform='scale('+z+')'}});
 for(let i=k;i<N;i+=4){await g.evaluate(t=>draw(t),i/30);await g.screenshot({path:`${frames}/${String(i).padStart(4,'0')}.png`})}}));
 await br.close();process.exit();
}
await Promise.all(Object.entries(O).flatMap(([k,f])=>Object.entries(D).map(async([z,d])=>{const g=await br.newPage({deviceScaleFactor:2,viewport:{width:1080,height:d.h}});await g.setContent(`<!doctype html><style>${css}body{width:1080px;height:${d.h}px}</style>${f(z==='story')}`);await g.evaluate(()=>Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())]));await g.waitForTimeout(300);await g.screenshot({path:`${here}/iries-${k}-${z}.png`})})));
await br.close();
