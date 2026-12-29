// node build.mjs <brand-kit folder> <square overhead plate photo> [frames folder] [colourway for the moving version]
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const [kit,plate,frames,motion='forest']=process.argv.slice(2), here=path.dirname(fileURLToPath(import.meta.url));
const b=(f,m)=>`data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const F=n=>b(`${kit}/05-Fonts/desktop-ttf/${n}.ttf`,'font/ttf');
const L={y:b(`${kit}/01-Logos/iries-logo-yellow-on-dark.png`,'image/png'),g:b(`${kit}/01-Logos/iries-logo-green-on-light.png`,'image/png')}, dish=b(plate,'image/jpeg');
const S={
 feed:{w:1080,h:1350,m:84,logo:[72,190],fs:430,b1:551,b2:945,cx:560,r:172,band:44,greet:[1090,112],en:[1176,29],tel:1272},
 story:{w:1080,h:1920,m:84,logo:[216,230],fs:520,b1:790,b2:1264,cx:658,r:210,band:50,greet:[1438,140],en:[1542,35],tel:1666},
};
// all brand tokens
const P={
 forest:{bg:'#184E22',num:'#FFD35A',band:'#F07120',ring:'#0B1C15',greet:'#FBE7B1',txt:'#FBE7B1',logo:'y',sh:.35},
 butter:{bg:'#FFD35A',num:'#184E22',band:'#C5542C',ring:'#FFFDF6',greet:'#0B1C15',txt:'#0B1C15',logo:'g',sh:.22},
 daylight:{bg:'#FAF5EF',num:'#184E22',band:'#FFD35A',ring:'#0B1C15',greet:'#C5542C',txt:'#0B1C15',logo:'g',sh:.18},
 night:{bg:'#0B1C15',num:'#FBE7B1',band:'#F07120',ring:'#0B1C15',greet:'#FFD35A',txt:'#FBE7B1',logo:'y',sh:.5},
};
function html(c,p){
 const cy=c.b1-c.fs*.35, R=c.r+c.band*.5-10, x=c.m-c.fs*.002, C=2*Math.PI*R-1;
 return `<style>@font-face{font-family:C;src:url(${F('CormorantGaramond-BoldItalic')})}@font-face{font-family:M;font-weight:800;src:url(${F('Montserrat-ExtraBold')})}@font-face{font-family:M;font-weight:600;src:url(${F('Montserrat-SemiBold')})}
 @font-face{font-family:MX;font-weight:800;src:url(${b(here+'/fonts/montserrat-latin-ext-800-normal.woff2','font/woff2')})}
 body{margin:0}svg{display:block}.c{font-family:C;letter-spacing:-.015em}.m{font-family:M,MX;font-weight:800}.s{font-family:M;font-weight:600}</style>
 <svg xmlns="http://www.w3.org/2000/svg" width="${c.w}" height="${c.h}" viewBox="0 0 ${c.w} ${c.h}">
 <defs><clipPath id="p"><circle r="${c.r-5}"/></clipPath><path id="t" d="M0 ${-R}A${R} ${R} 0 0 1 0 ${R}A${R} ${R} 0 0 1 0 ${-R}"/>
 <filter id="s" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#000" flood-opacity="${p.sh}"/></filter></defs>
 <rect width="100%" height="100%" fill="${p.bg}"/>
 <image href="${L[p.logo]}" x="${c.m}" y="${c.logo[0]}" width="${c.logo[1]}"/>
 <g class="m" font-size="${c.fs}" fill="${p.num}" letter-spacing="${-c.fs*.035}"><text x="${x}" y="${c.b1}">2</text><text x="${x}" y="${c.b2}">27</text></g>
 <g id="plate"><circle r="${c.r+c.band}" fill="${p.band}"/>
  <g id="ring" class="m" font-size="${c.band*.6}" fill="${p.ring}"><text><textPath href="#t" textLength="${C}">${'AFE NKƆ MMƐTO YƐN   •   '.repeat(2).replace(/ /g,'\u00a0')}</textPath></text></g>
  <circle r="${c.r}" fill="#FFFDF6" filter="url(#s)"/>
  <g id="food"><image href="${dish}" x="${-c.r}" y="${-c.r}" width="${2*c.r}" height="${2*c.r}" clip-path="url(#p)"/></g></g>
 <g id="g"><text class="c" x="${c.m-2}" y="${c.greet[0]}" font-size="${c.greet[1]}" fill="${p.greet}">Afehyia pa!</text></g>
 <text id="en" class="s" x="${c.m}" y="${c.en[0]}" font-size="${c.en[1]}" fill="${p.txt}">Happy New Year. May it come round to us again.</text>
 <text id="tel" class="m" x="${c.m}" y="${c.tel}" font-size="${c.en[1]}" fill="${p.txt}">WhatsApp 0504-733-626</text></svg>
 <script>const $=i=>document.getElementById(i),cl=v=>Math.max(0,Math.min(1,v)),ez=v=>1-Math.pow(1-cl(v),3),io=v=>{v=cl(v);return v*v*(3-2*v)};
 let off;window.draw=T=>{if(off===undefined){const x=$('ring').querySelector('text'),s=x.getStartPositionOfChar(0),e=x.getEndPositionOfChar(16),A=p=>Math.atan2(p.x,-p.y)*180/Math.PI;off=-(A(s)+A(e))/2}
 const dx=(1-ez((T-.1)/1.6))*760;
 $('plate').setAttribute('transform','translate('+(${c.cx}+dx)+' ${cy})');$('food').setAttribute('transform','rotate('+(dx/${c.r}*180/Math.PI)+')');
 $('ring').setAttribute('transform','rotate('+(off-180*(1-io((T-.4)/8.6)))+')');
 $('en').setAttribute('opacity',io((T-2)/.8));$('tel').setAttribute('opacity',io((T-2.8)/.8))}</script>`;
}
const br=await chromium.launch();
async function open(c,p,k){const g=await br.newPage({deviceScaleFactor:k,viewport:{width:c.w,height:c.h}});await g.setContent(html(c,p));await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(400);return g}
await Promise.all(Object.keys(P).flatMap(k=>Object.keys(S).map(async n=>{const g=await open(S[n],P[k],2);await g.evaluate(()=>draw(10));await g.screenshot({path:`${here}/iries-2027-${k}-${n}.png`});await g.close()})));
if(frames)await Promise.all([0,1,2].map(async k=>{const g=await open(S.story,P[motion],1);for(let i=k;i<=330;i+=3){await g.evaluate(t=>draw(t),i/30);await g.screenshot({path:`${frames}/${String(i).padStart(4,'0')}.png`})}}));
await br.close();
