// "The first sunrise of the year is your plate."
// node build.mjs <brand-kit folder> <square overhead plate photo> [frames folder: also renders the moving version]
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const [kit,plate,frames]=process.argv.slice(2), here=path.dirname(fileURLToPath(import.meta.url));
const b=(f,m)=>`data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const F=n=>b(`${kit}/05-Fonts/desktop-ttf/${n}.ttf`,'font/ttf');
const logo=b(`${kit}/01-Logos/iries-logo-yellow-on-dark.png`,'image/png'), dish=b(plate,'image/jpeg');
const TURN=+(process.env.TURN??-48); // turns the food so its best side is on top
const S={
 feed:{w:1080,h:1350,top:72,lw:190,greet:[338,206],en:[458,34],cy:1292,r:430,rings:[500,590,700],ts:36},
 story:{w:1080,h:1920,top:216,lw:220,greet:[586,226],en:[720,40],cy:1720,r:480,rings:[560,660,784],ts:40},
};
const RC=['#FFD35A','#F07120','#C5542C'];
function html(c){
 const R=(c.rings[0]+c.rings[1])/2-c.ts*.36;
 return `<style>@font-face{font-family:C;src:url(${F('CormorantGaramond-BoldItalic')})}@font-face{font-family:M;font-weight:800;src:url(${F('Montserrat-ExtraBold')})}@font-face{font-family:M;font-weight:600;src:url(${F('Montserrat-SemiBold')})}
 @font-face{font-family:MX;font-weight:800;src:url(${b(here+'/fonts/montserrat-latin-ext-800-normal.woff2','font/woff2')})}
 body{margin:0}svg{display:block}.c{font-family:C;letter-spacing:-.02em}.m{font-family:M,MX;font-weight:800}.s{font-family:M;font-weight:600}</style>
 <svg xmlns="http://www.w3.org/2000/svg" width="${c.w}" height="${c.h}" viewBox="0 0 ${c.w} ${c.h}">
 <defs><clipPath id="p"><circle r="${c.r-8}"/></clipPath><path id="t" d="M${-R} 0A${R} ${R} 0 0 1 ${R} 0"/>
 <filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="16" flood-color="#5a2a00" flood-opacity=".45"/></filter></defs>
 <rect width="100%" height="100%" fill="#0B1C15"/>
 <g id="sun">${[2,1,0].map(i=>`<circle class="r" data-r="${c.rings[i]}" data-i="${i}" r="${c.rings[i]}" fill="${RC[i]}"/>`).join('')}
 <g id="arc"><text class="m" font-size="${c.ts}" letter-spacing="${c.ts*.2}" fill="#0B1C15"><textPath href="#t" startOffset="50%" text-anchor="middle">AFE NKƆ MMƐTO YƐN</textPath></text></g>
 <circle r="${c.r}" fill="#FFFDF6" filter="url(#s)"/><g id="food"><image href="${dish}" x="${-c.r}" y="${-c.r}" width="${2*c.r}" height="${2*c.r}" clip-path="url(#p)"/></g></g>
 <image href="${logo}" x="72" y="${c.top}" width="${c.lw}"/>
 <text class="s" x="1008" y="${c.top+c.lw*.25}" font-size="28" text-anchor="end" fill="#FBE7B1">WhatsApp 0504-733-626</text>
 <text id="g" class="c" x="540" y="${c.greet[0]}" font-size="${c.greet[1]}" text-anchor="middle" fill="#FFD35A">Afehyia pa!</text>
 <text id="en" class="s" x="540" y="${c.en[0]}" font-size="${c.en[1]}" text-anchor="middle" fill="#FBE7B1">Happy New Year 2027</text></svg>
 <script>const $=i=>document.getElementById(i),cl=v=>Math.max(0,Math.min(1,v)),ez=v=>1-Math.pow(1-cl(v),4),io=v=>{v=cl(v);return v*v*(3-2*v)};
 window.draw=T=>{const q=ez(T/3.4);
 $('sun').setAttribute('transform','translate(540 '+(${c.cy}+(1-q)*${c.r*.95})+')');
 $('food').setAttribute('transform','rotate('+(${TURN}-(1-q)*70)+')');
 document.querySelectorAll('.r').forEach(e=>{const i=+e.dataset.i,k=ez((T-.5-i*.35)/2.2);e.setAttribute('r',${c.r}+(e.dataset.r-${c.r})*k)});
 $('arc').setAttribute('transform','rotate('+(-95*(1-ez((T-1.6)/3.6)))+')');$('arc').setAttribute('opacity',io((T-1.8)/.8));
 $('en').setAttribute('opacity',io((T-1.8)/.9))}</script>`;
}
const br=await chromium.launch();
async function open(c,k){const g=await br.newPage({deviceScaleFactor:k,viewport:{width:c.w,height:c.h}});await g.setContent(html(c));await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(400);return g}
await Promise.all(Object.keys(S).map(async n=>{const g=await open(S[n],2);await g.evaluate(()=>draw(20));await g.screenshot({path:`${here}/iries-sunrise-${n}.png`})}));
if(frames)await Promise.all([0,1,2].map(async k=>{const g=await open(S.story,1);for(let i=k;i<300;i+=3){await g.evaluate(t=>draw(t),i/30);await g.screenshot({path:`${frames}/${String(i).padStart(4,'0')}.png`})}}));
await br.close();
