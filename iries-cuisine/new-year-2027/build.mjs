// node build.mjs <brand-kit folder> <square overhead plate photo> [frames folder: also renders the moving version]
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const [kit,plate,frames]=process.argv.slice(2), here=path.dirname(fileURLToPath(import.meta.url));
const b=(f,m)=>`data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const F=n=>b(`${kit}/05-Fonts/desktop-ttf/${n}.ttf`,'font/ttf');
const logo=b(`${kit}/01-Logos/iries-logo-yellow-on-dark.png`,'image/png'), dish=b(plate,'image/jpeg');
const S={
 feed:{w:1080,h:1350,logo:[64,48,212],greet:[258,128],hny:[1016,196,40,'end'],fs:530,b1:716,b2:1137,cx:706,r:246,note:[694,900],foot:1286},
 story:{w:1080,h:1920,logo:[64,170,260],greet:[432,176],hny:[64,537,44,'start'],fs:600,b1:1012,b2:1482,cx:718,r:252,note:[752,1232],foot:1650},
};
function html(c){
 const cy=c.b1-c.fs*.35, R=c.r+24, [nx,ny]=c.note, x=64-c.fs*-.003;
 return `<style>@font-face{font-family:C;src:url(${F('CormorantGaramond-BoldItalic')})}@font-face{font-family:M;font-weight:800;src:url(${F('Montserrat-ExtraBold')})}@font-face{font-family:M;font-weight:600;src:url(${F('Montserrat-SemiBold')})}
 @font-face{font-family:MX;font-weight:800;src:url(${b(here+'/fonts/montserrat-latin-ext-800-normal.woff2','font/woff2')})}
 body{margin:0}svg{display:block}.c{font-family:C;letter-spacing:-.015em}.m{font-family:M,MX;font-weight:800}.s{font-family:M;font-weight:600}</style>
 <svg xmlns="http://www.w3.org/2000/svg" width="${c.w}" height="${c.h}" viewBox="0 0 ${c.w} ${c.h}">
 <defs><clipPath id="p"><circle r="${c.r-5}"/></clipPath><path id="t" d="M0 ${-R}A${R} ${R} 0 0 1 0 ${R}A${R} ${R} 0 0 1 0 ${-R}"/>
 <filter id="s" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000" flood-opacity=".5"/></filter>
</defs>
 <rect width="100%" height="100%" fill="#0B1C15"/>
 <image href="${logo}" x="${c.logo[0]}" y="${c.logo[1]}" width="${c.logo[2]}"/>
 <text class="s" x="1016" y="${c.logo[1]+c.logo[2]*.28}" font-size="27" text-anchor="end" fill="#FBE7B1">@iries.cuisine</text>
 <text class="c" x="62" y="${c.greet[0]}" font-size="${c.greet[1]}" fill="#FBE7B1">Afehyia pa!</text>
 <text class="s" x="${c.hny[0]}" y="${c.hny[1]}" font-size="${c.hny[2]}" text-anchor="${c.hny[3]}" fill="#FBE7B1">Happy New Year</text>
 <g class="m" font-size="${c.fs}" fill="#FFD35A" letter-spacing="${-c.fs*.035}"><text id="d1" x="${x}" y="${c.b1}">2</text><text id="d2" x="${x}" y="${c.b2}">27</text></g>
 <g id="plate"><circle r="${c.r+54}" fill="#0B1C15"/><circle r="${c.r}" fill="#FFFDF6" filter="url(#s)"/>
  <g id="food"><image href="${dish}" x="${-c.r}" y="${-c.r}" width="${2*c.r}" height="${2*c.r}" clip-path="url(#p)"/></g>
  <g id="ring" class="m" font-size="32" fill="#FBE7B1"><text textLength="${2*Math.PI*R-1}"><textPath href="#t" textLength="${2*Math.PI*R-1}">${'AFE NKƆ MMƐTO YƐN • '.repeat(3).replace(/ /g,'\u00a0')}</textPath></text></g></g>
 <g id="note"><text class="c" font-size="54" fill="#FFD35A">${['May the year','come round','to us again.'].map((l,i)=>`<tspan x="${nx}" y="${ny+i*52}">${l}</tspan>`).join('')}</text>
 <text class="s" font-size="28" fill="#FBE7B1">${['Thank you','for every plate','in 2026.'].map((l,i)=>`<tspan x="${nx}" y="${c.b2-72+i*36}">${l}</tspan>`).join('')}</text></g>
 <g id="foot"><rect x="64" y="${c.foot-100}" width="952" height="1.5" fill="#FBE7B1" opacity=".3"/>
 <text class="s" x="64" y="${c.foot-46}" font-size="28" fill="#FBE7B1">Order your first plate of 2027</text>
 <text class="m" x="64" y="${c.foot}" font-size="40" fill="#FFD35A">WhatsApp 0504-733-626</text>
 <text class="c" font-size="38" fill="#FBE7B1" text-anchor="end"><tspan x="1016" y="${c.foot-40}">Everything is alright,</tspan><tspan x="1016" y="${c.foot}">everything is Irie.</tspan></text></g></svg>
 <script>const $=i=>document.getElementById(i),cl=v=>Math.max(0,Math.min(1,v)),ez=v=>1-Math.pow(1-cl(v),3),io=v=>{v=cl(v);return v*v*(3-2*v)};
 const END=10;let off; window.draw=t=>{ if(off===undefined){const x=$('ring').querySelector('text');const a=n=>{const p=x.getStartPositionOfChar(n);return Math.atan2(p.x,-p.y)*180/Math.PI};const e=x.getEndPositionOfChar(16);off=-(a(0)+Math.atan2(e.x,-e.y)*180/Math.PI)/2}
 const still=t===null; const T=still?END:t, q=ez((T-.1)/1.5), dx=(1-q)*760;
 $('plate').setAttribute('transform','translate('+(${c.cx}+dx)+' ${cy})');
 $('food').setAttribute('transform','rotate('+(dx/${c.r}*180/Math.PI)+')');
 // three-fold ring: ends exactly where the still version sits
 $('ring').setAttribute('transform','rotate('+(off-120*(1-io((T-1.2)/(END-2.2))))+')');$('ring').setAttribute('opacity',io((T-1.3)/.7));
 $('note').setAttribute('opacity',io((T-2.1)/.8));$('foot').setAttribute('opacity',io((T-2.8)/.8));}</script>`;
}
const br=await chromium.launch();
async function open(c,k){const p=await br.newPage({deviceScaleFactor:k,viewport:{width:c.w,height:c.h}});await p.setContent(html(c));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);return p}
for(const n in S){const p=await open(S[n],2);await p.evaluate(()=>draw(null));await p.screenshot({path:`${here}/iries-new-year-2027-${n}.png`})}
if(frames)await Promise.all([0,1,2].map(async k=>{const p=await open(S.story,1);for(let i=k;i<=330;i+=3){await p.evaluate(t=>draw(t),Math.min(i/30,10));await p.screenshot({path:`${frames}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}}));
await br.close();
