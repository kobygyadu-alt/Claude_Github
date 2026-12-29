// node build.mjs <brand-kit folder> <square plate photo> [out folder]
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path';
const require=createRequire(import.meta.url); const {chromium}=require('playwright');
const [kit,plate,out=path.dirname(new URL(import.meta.url).pathname)]=process.argv.slice(2);
const b=(f,m)=>`data:${m};base64,${fs.readFileSync(f).toString('base64')}`;
const F=n=>b(`${kit}/05-Fonts/desktop-ttf/${n}.ttf`,'font/ttf');
const logo=b(`${kit}/01-Logos/iries-logo-yellow-on-dark.png`,'image/png'), dish=b(plate,'image/jpeg');
const S={
 feed:{w:1080,h:1350,logo:[64,52,220],greet:[60,270,150],fs:540,x:66,b1:730,b2:1150,cx:764,cy:577,r:250,thanks:[712,1070],foot:1262},
 story:{w:1080,h:1920,logo:[64,176,264],greet:[60,464,196],fs:620,x:67,b1:1020,b2:1502,cx:746,cy:838,r:270,thanks:[744,1422],foot:1650},
};
const page=await (await chromium.launch()).newPage({deviceScaleFactor:2});
for(const [n,c] of Object.entries(S)){
 const R=c.r+22, R2=c.r+43;
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${c.w}" height="${c.h}" viewBox="0 0 ${c.w} ${c.h}">
 <defs><clipPath id="p"><circle cx="${c.cx}" cy="${c.cy}" r="${c.r}"/></clipPath>
 <path id="t" d="M${c.cx-R} ${c.cy}A${R} ${R} 0 0 1 ${c.cx+R} ${c.cy}"/>
 <path id="u" d="M${c.cx-R2} ${c.cy}A${R2} ${R2} 0 0 0 ${c.cx+R2} ${c.cy}"/>
 <filter id="s" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="16" stdDeviation="18" flood-color="#000" flood-opacity=".5"/></filter></defs>
 <rect width="100%" height="100%" fill="#0B1C15"/>
 <image href="${logo}" x="${c.logo[0]}" y="${c.logo[1]}" width="${c.logo[2]}"/>
 <text class="c" x="${c.greet[0]}" y="${c.greet[1]}" font-size="${c.greet[2]}" fill="#FBE7B1">Afehyia pa!</text>
 <g class="m" font-size="${c.fs}" fill="#FFD35A" letter-spacing="${-c.fs*.035}">
 <text x="${c.x}" y="${c.b1}">2</text><text x="${c.x}" y="${c.b2}">27</text></g>
 <circle cx="${c.cx}" cy="${c.cy}" r="${c.r+54}" fill="#0B1C15"/>
 <circle cx="${c.cx}" cy="${c.cy}" r="${c.r}" fill="#FFFDF6" filter="url(#s)"/>
 <image href="${dish}" x="${c.cx-c.r}" y="${c.cy-c.r}" width="${2*c.r}" height="${2*c.r}" clip-path="url(#p)"/>
 <g class="m" font-size="29" fill="#FBE7B1"><text letter-spacing="5"><textPath href="#t" startOffset="50%" text-anchor="middle">AFE NKƆ MMƐTO YƐN</textPath></text>
 <text class="s" font-size="28" letter-spacing=".6"><textPath href="#u" startOffset="50%" text-anchor="middle">May the year go round and meet us again</textPath></text></g>
 <text class="s" font-size="36" fill="#FBE7B1">${['Thank you','for every plate','in 2026.'].map((l,i)=>`<tspan x="${c.thanks[0]}" y="${c.thanks[1]+i*40}">${l}</tspan>`).join('')}</text>
 <g fill="#FBE7B1"><rect x="64" y="${c.foot-52}" width="952" height="1.5" opacity=".3"/>
 <text class="c" x="64" y="${c.foot+14}" font-size="40" fill="#FFD35A">Everything is alright, everything is Irie.</text>
 <text class="s" x="1016" y="${c.foot}" font-size="27" text-anchor="end">WhatsApp 0504-733-626</text>
 <text class="s" x="1016" y="${c.foot+38}" font-size="27" text-anchor="end">@iries.cuisine</text></g></svg>`;
 await page.setViewportSize({width:c.w,height:c.h});
 await page.setContent(`<style>@font-face{font-family:C;src:url(${F('CormorantGaramond-BoldItalic')})}@font-face{font-family:M;font-weight:800;src:url(${F('Montserrat-ExtraBold')})}@font-face{font-family:M;font-weight:600;src:url(${F('Montserrat-SemiBold')})}@font-face{font-family:MX;font-weight:800;src:url(${b(new URL('fonts/montserrat-latin-ext-800-normal.woff2',import.meta.url),'font/woff2')})}
 body{margin:0}svg{display:block}.c{font-family:C;letter-spacing:-.015em}.m{font-family:M,MX;font-weight:800}.s{font-family:M;font-weight:600}</style>${svg}`);
 await page.evaluate(()=>document.fonts.ready); await page.waitForTimeout(300);
 await page.screenshot({path:`${out}/iries-new-year-2027-${n}.png`});
}
process.exit();
