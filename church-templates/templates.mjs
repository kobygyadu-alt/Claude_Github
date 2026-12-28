// Layouts for Legon Seventh-day Adventist Church. Each function returns the layers of one 1080 x 1350 design.
import fs from 'fs';
import { infoBlock } from './info.mjs';
import { pen } from './pen.mjs';
import { world } from './world.mjs';
import { seventh } from './seventh.mjs';
const L = JSON.parse(fs.readFileSync(new URL('./assets/lettering.json', import.meta.url)));
// Any denim design can be recoloured with "colour": every blue moves to the new hue, while gold, white and the logo stay as they are
export const COLOURS = { amethyst: [271, 1.08, 1], nile: [186, 1.8, .74], miracle: [335, 1.24, .93] };
let active = null;
export const setColour = name => { active = COLOURS[name] || null; };
export const tint = hex => { if (!active) return hex;
  const [r, g, b] = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255), hi = Math.max(r, g, b), lo = Math.min(r, g, b), d = hi - lo, l0 = (hi + lo) / 2;
  if (!d) return hex; const h = 60 * (hi === r ? ((g - b) / d + 6) % 6 : hi === g ? (b - r) / d + 2 : (r - g) / d + 4); if (h < 190 || h > 230) return hex;
  const s = Math.min(1, d / (1 - Math.abs(2 * l0 - 1)) * active[1]) * (1 - Math.max(0, l0 - .38) * .85), l = l0 * (active[2] + (1 - active[2]) * l0), k = s * Math.min(l, 1 - l);
  return '#' + [0, 8, 4].map(n => { const q = (n + active[0] / 30) % 12; return Math.round(255 * (l - k * Math.max(-1, Math.min(q - 3, 9 - q, 1)))).toString(16).padStart(2, '0'); }).join('') + hex.slice(7); };
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br>');
const when = (v, html) => (v ? html : '');
const ARCH = 'M50 0C78 18 100 44 100 78V150H0V78C0 44 22 18 50 0Z'; // the church-window shape used across the set

// Official logo: white on dark colours, denim on white, black elsewhere. It sits above every effect and is never recoloured.
const TONE = { '#1c1250': 'black', '#0a4a30': 'denim', '#0b1f33': 'denim' };
const logo = (c, col) => `<img class="logo" src="assets/logo/legon-sda-primary--${TONE[col] || 'white'}.svg">`;
// *Stars* around words in a quote pick them out in the accent colour
const quote = (t, col) => esc(t).replace(/\*(.+?)\*/g, `<span style="color:${col}">$1</span>`);
// Sunlight through a church window: `wall` goes behind the lettering, `sun` lies gently across it
const wall = (col, tone, flip = '') => `<div class="full" style="background:${col} url(assets/window-${tone}.jpg) center/cover;background-blend-mode:multiply;${flip}"></div><div class="full" style="background:url(assets/window-glow.jpg) center/cover;mix-blend-mode:screen;opacity:.13;${flip}"></div>`;
const sun = (tone, flip = '') => `<div class="full light" style="background-image:url(assets/window-soft-${tone}.jpg);${flip}"></div>`;
const contact = (c, style = '') => { const j = a => a.filter(Boolean).map(esc).join('<s></s>');
  return `<div class="contact" style="${style}">${style.includes('column') ? `<div>${j([c.handle, c.phone])}</div><div>${j([c.credit])}</div>` : j([c.handle, c.phone, c.credit])}</div>`; };
const ghost = (t, col, style) => `<div class="ghost" style="color:${col};${style}">${t}</div>`;
const grain = (o = .32) => `<div class="grain" style="opacity:${o}"></div>`;
const dots = (col, style) => `<div class="dots" style="--d:${col};${style}"></div>`;
// Gradient map: turns any photo into shades running from `a` (shadows) through `b` to `c` (highlights)
const duo = (id, ...cols) => { const p = cols.map(tint).map(h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255).toFixed(3)));
  return `<svg width="0" height="0" style="position:absolute"><filter id="${id}" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/><feComponentTransfer>${['R', 'G', 'B'].map((k, i) => `<feFunc${k} type="table" tableValues="${p.map(x => x[i]).join(' ')}"/>`).join('')}</feComponentTransfer></filter></svg>`; };
const archPhoto = (c, id, bg, style, flt = '') => `<div class="arch" style="${style}">
  <svg viewBox="0 0 100 150" preserveAspectRatio="none"><path d="${ARCH}" fill="${bg}"/></svg>
  <div class="archclip"><img src="${c.photo}" style="${flt}"></div></div>`;

// One-colour poster in the church's denim blue (#2F557F, from the official logo pack), white and black
const denim = (c, a, b, hero) => `${duo('ink', '#05080d', '#3f4a57', '#aab5c1', '#ffffff')}${duo('shirt', '#132539', '#2F557F', '#6f94bb', '#a9c2dc')}
  <div class="full" style="background:#2F557F"></div>
  <div class="full" style="background:radial-gradient(60% 46% at 52% 56%,#4f7dafcc,transparent 100%),linear-gradient(transparent 60%,#1c3654 100%)"></div>
  ${dots('#16304d', 'inset:0;opacity:.55;background-size:15px 15px;mask:linear-gradient(transparent 12%,#000 34%)')}${grain(.3)}
  ${logo(c, '#fff')}<div class="tr noto" style="color:#fff">${esc(c.handle)}</div>
  <div class="noto kicker">${esc(c.kicker)}</div>
  ${hero.back || ''}
  <div class="oswald" style="top:${hero.t1}px;font-size:${hero.f1}px;--sy:${hero.s1}">${a}</div>
  <div class="oswald" style="top:${hero.t2}px;font-size:${hero.f2}px;--sy:${hero.s2}">${b}</div>
  ${hero.front}
  <div class="full" style="background:linear-gradient(transparent 80%,#1b3553 93%)"></div>
  <div class="round noto" style="${hero.badge};background:#d5e2ef;color:#1d3a5a;box-shadow:0 0 0 13px #3a648f">${esc(c.time)}</div>
  <div class="panel noto" style="top:${hero.panel}px"><small>${esc(c.themeLabel || 'Theme')}</small><div data-fit><h2 style="font-size:42px">${esc(c.theme)}</h2></div></div>
  <div class="trio noto" style="color:#fff;bottom:58px"><div><b>${esc(c.date)}</b><span>${esc(c.day)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div><div><b>${esc(c.speaker || c.phone)}</b><span>${esc(c.speaker ? c.speakerLabel || 'Leading' : 'For enquiries')}</span></div></div>
  ${grain(.13)}`;

// Shared pieces for the denim Bible Study layouts that carry a speaker
const ink = () => duo('ink', '#05080d', '#3f4a57', '#aab5c1', '#ffffff') + duo('shirt', '#132539', '#2F557F', '#6f94bb', '#a9c2dc');
const denimWall = `<div class="full" style="background:#2F557F"></div><div class="full" style="background:radial-gradient(60% 46% at 52% 56%,#4f7dafcc,transparent 100%),linear-gradient(transparent 60%,#1c3654 100%)"></div>${dots('#16304d', 'inset:0;opacity:.55;background-size:15px 15px;mask:linear-gradient(transparent 12%,#000 34%)')}${grain(.3)}`;
const panel = (label, text, style, size = 42) => `<div class="panel noto" style="${style}"><small>${esc(label)}</small><div data-fit><h2 style="font-size:${size}px">${esc(text)}</h2></div></div>`;
const badge = (c, style) => `<div class="round noto" style="${style};background:#d5e2ef;color:#1d3a5a">${esc(c.time)}</div>`;

// ───────────── BIBLE STUDY, SECOND EDITION: custom lettering, topic first, larger details ─────────────
const lockup = (style, col = '#fff', rib = '#c6dff6', m = L.block) => `<svg class="lock" viewBox="0 0 ${m.w} ${m.h}" style="${style}"><path d="${m.main}" fill="${col}"/><path d="${m.ribbon}" fill="${rib}"/></svg>`;
const topic = (c, style, size, col = '#fff', hook = '#c3daf0') => `<div class="topic" data-fit style="${style};color:${col}"><p class="hook" style="color:${hook}">${esc(c.hook)}${when(c.scripture && style.includes('960'), `<span>${esc(c.scripture)}</span>`)}</p><h2 style="font-size:${size}px">${esc(c.theme)}</h2>${when(c.scripture && !style.includes('960'), `<p class="ref" style="color:${hook}">${esc(c.scripture)}</p>`)}</div>`;
const qr = (c, style = '') => when(c.qr, `<div class="qr" style="${style}"><img src="${c.qr}"></div>`);
const facts = (c, style, side = true) => `<div class="facts" style="${style}"><div><b>${esc(c.day)}</b><span>${esc(c.date)}</span></div><div><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div class="last"><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div>${side ? qr(c) : ''}</div>`;
const floor = (from, to) => `<div class="full" style="background:linear-gradient(transparent ${from}%,#152c47 ${to}%)"></div>`;
const top = c => `${logo(c, '#fff')}<div class="tr noto" style="color:#fff">${esc(c.label)}</div>`;

// "event": "service" switches the lettering from PRAYER MEETING to PRAYER SERVICE
const praying = c => L[c.event] || L.prayer;
const sub = c => when(c.subtitle, `<p class="sub">${esc(c.subtitle)}</p>`);
const refs = c => [c.scripture, c.speaker && `${c.speakerLabel}: ${c.speaker}`].filter(Boolean).map(esc).join('<s></s>');
export const ICON = { facebook: 'M13.4 21v-7.6h2.6l.4-3h-3V8.5c0-.9.3-1.5 1.5-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.700v3h2.600V21z', tiktok: 'M12.600 3.500h2.800c.2 2.100 1.600 3.600 3.800 3.800v2.800c-1.400 0-2.700-.4-3.800-1.200v6.100c0 3.300-2.400 5.500-5.300 5.500S4.900 18.200 4.900 15.400c0-3.100 2.600-5.400 5.900-5v2.900c-1.700-.4-3 .6-3 2.100 0 1.300 1 2.300 2.300 2.300 1.500 0 2.500-1 2.500-2.700z' };
const social = (c, style = '') => when(c.social, `<div class="social noto" style="${style}"><svg viewBox="0 0 24 24"><path d="${ICON.facebook}" fill="currentColor"/></svg><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="4" width="16" height="16" rx="4.600"/><circle cx="12" cy="12" r="3.700"/><circle cx="16.400" cy="7.600" r=".5" fill="currentColor"/></svg><svg viewBox="0 0 24 24"><path d="${ICON.tiktok}" fill="currentColor"/></svg><b>${esc(c.social)}</b></div>`);
const status = (c, scene, look, rib, tint, size, mark = L.block) => `<style>body{height:1920px}</style>${scene}
  <div class="cut" style="left:0;top:176px;width:1080px;height:150px">${logo(c, '#fff')}${lockup('right:70px;top:12px;position:absolute;width:156px', '#fff', rib, mark)}</div>
  <div class="topic ${look} tallstatus" data-fit style="left:60px;top:400px;width:960px;height:700px"><p class="hook" style="color:${tint}">${esc(c.hook)}</p><h2 style="font-size:${size}px">${esc(c.theme)}</h2>${sub(c)}${when(c.scripture, `<p class="ref">${esc(c.scripture)}</p>`)}</div>
  <div class="statusfacts" style="--t:${tint}"><b>${esc(c.day)} ${esc(c.date)}</b><b class="t">${esc(c.time)} <i>${esc(c.timeNote)}</i></b><span>${esc(c.venue)} · ${esc(c.venueNote)}</span>${when(c.speaker, `<span>${esc(c.speakerLabel)}: ${esc(c.speaker)}</span>`)}${social(c, 'position:relative;bottom:auto;margin-top:22px')}</div>${grain(.08)}`;

const night = h => `<div class="full" style="background:linear-gradient(#10233a 0,#2F557F ${h > 1400 ? 46 : 40}%)"></div>${dots('#16304d', 'inset:0;opacity:.5;background-size:15px 15px;mask:linear-gradient(transparent 12%,#000 38%)')}${grain(.3)}`;

export const templates = {
  // Option A. Panel: white page, angled denim panel, the speaker stepping out of it
  'prayer-panel': c => `${ink()}${duo('pale', '#5f87b3', '#a9c2dc', '#dfe9f3', '#ffffff')}
  <div class="full" style="background:#fff url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  <img class="cut" src="assets/stock/prayer-crowd.jpg" style="left:330px;top:-50px;width:840px;filter:url(#pale);mask:radial-gradient(56% 60% at 58% 42%,#000 30%,transparent 98%)">
  <svg class="cut" style="left:0;top:0" width="1080" height="1350"><defs><linearGradient id="pg" x1="0" y1="0" x2=".25" y2="1"><stop offset="0" stop-color="#4a7bb0"/><stop offset=".5" stop-color="#2F557F"/><stop offset="1" stop-color="#132a44"/></linearGradient></defs>
    <path d="M132 222L950 340Q1020 352 1020 424V1010Q1020 1066 962 1058L122 946Q60 936 60 872V288Q60 212 132 222Z" fill="url(#pg)"/></svg>
  ${logo(c, '#0a4a30')}${lockup('right:60px;top:52px;width:150px', '#1d3a5a', '#d08a1c', praying(c))}
  <div class="topic panelled" data-fit style="left:112px;top:326px;width:660px;height:386px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:150px">${esc(c.theme)}</h2>${sub(c)}${when(c.scripture, `<p class="ref">${esc(c.scripture)}</p>`)}</div>
  <img class="cut" src="${c.photo}" style="left:790px;transform:translateX(-50%);top:560px;height:800px;filter:url(#ink) drop-shadow(-12px 16px 26px #0c1c2e88)">
  <div class="box noto" data-fit style="left:112px;top:742px;width:390px;height:150px;color:#fff"><small style="color:#c3daf0">${esc(c.speakerLabel)}</small><h2 style="font-size:42px">${esc(c.speaker)}</h2></div>
  <div class="stack noto tall" style="left:60px;top:990px;width:480px;color:#1d3a5a"><b style="font-size:60px">${esc(c.day)}</b><b style="font-size:60px;color:#2F557F">${esc(c.time)} <i style="font-style:normal;font-size:.42em;letter-spacing:0">${esc(c.timeNote)}</i></b><span>${esc(c.date)}</span></div>
  <div class="whitecard noto"><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span>${social(c, 'position:absolute;right:34px;left:auto;bottom:36px;color:#2F557F')}</div>${qr(c, 'position:absolute;right:76px;bottom:52px')}${grain(.12)}`,

  // Option B. Surrender: one face, light from above
  'prayer-surrender': c => { const wide = !/\s/.test(c.theme.trim()); return `${ink()}${night(1350)}
  <div class="full" style="background:radial-gradient(70% 52% at 78% 22%,#a9cbecbb 0,#6f9cc866 40%,transparent 78%)"></div>
  <img class="cut" src="assets/stock/prayer-woman.png" style="left:${wide ? -40 : -70}px;top:${wide ? 396 : 176}px;width:${wide ? 740 : 860}px;filter:url(#ink) contrast(1.08) brightness(1.12) drop-shadow(14px 8px 40px #10233a88)">
  <div class="full" style="background:linear-gradient(transparent 64%,#152c4766 74%,#152c47e6 84%,#152c47 88%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:150px', '#fff', '#ffe2a0', praying(c))}
  ${wide ? `<div class="topic column" data-fit style="left:60px;top:182px;width:980px;height:360px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:284px">${esc(c.theme)}</h2></div>
  <div class="aside noto" style="left:620px;top:592px;width:410px">${sub(c)}<b>${esc(c.scripture)}</b>${when(c.speaker, `<span>${esc(c.speakerLabel)}</span><b>${esc(c.speaker)}</b>`)}</div>` : `<div class="topic column" data-fit style="left:590px;top:226px;width:440px;height:530px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:172px">${esc(c.theme)}</h2>${sub(c)}${when(c.scripture, `<p class="ref">${esc(c.scripture)}</p>`)}</div>`}
  ${facts(c, 'left:60px;right:60px;bottom:calc(44px + var(--lift,0px))')}${social(c)}${grain(.16)}`; },

  // Option C. Quiet: a full photograph with few words
  'prayer-quiet': c => `${duo('dn', '#081626', '#1e3f63', '#6f9cc8', '#eaf3fc')}
  <div class="full" style="background:#081626"></div>
  <img class="cut" src="assets/stock/prayer-man.jpg" style="left:0;top:-196px;width:1080px;filter:url(#dn) contrast(1.12) brightness(1.25)">
  <div class="full" style="background:linear-gradient(#081626cc 0,transparent 20%),linear-gradient(transparent 58%,#081626aa 72%,#081626 87%)"></div>${grain(.42)}
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:150px', '#fff', '#ffe2a0', praying(c))}
  <div class="topic column" data-fit style="left:60px;top:926px;width:960px;height:236px"><p class="hook">${esc(c.hook)}<span>${refs(c)}</span></p><div class="pair"><h2 style="font-size:158px">${esc(c.theme)}</h2>${sub(c)}</div></div>
  ${facts(c, 'left:60px;right:60px;bottom:calc(44px + var(--lift,0px))')}${social(c)}${grain(.08)}`,

  // Option D. At the cross: our praying hands before a cross in soft light
  'prayer-cross': c => `${ink()}${night(1350)}
  <div class="full" style="background:radial-gradient(58% 44% at 36% 58%,#fff 0,#d9ebfbdd 20%,#8fb8de88 50%,transparent 80%)"></div>
  <svg class="cut" style="left:0;top:0;filter:blur(11px)" width="1080" height="1350"><path d="M298 560h64v130h140v62H362v470h-64V752H158v-62h140z" fill="#2F557F" opacity=".78"/></svg>
  <img class="cut" src="assets/stock/praying-hands.png" style="left:310px;top:580px;width:800px;filter:url(#ink) contrast(1.06) drop-shadow(-10px 6px 34px #ffffff55)">
  <div class="full" style="background:linear-gradient(transparent 70%,#152c4755 77%,#152c47e6 85%,#152c47 89%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:150px', '#fff', '#ffe2a0', praying(c))}
  <div class="topic huge" data-fit style="left:50px;top:186px;width:980px;height:370px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:156px">${esc(c.theme)}</h2>${sub(c)}</div>
  <div class="noto refbar" style="text-align:left;line-height:1.35">${refs(c).replace(/<s><\/s>/g, '<br>')}</div>
  ${facts(c, 'left:60px;right:60px;bottom:calc(44px + var(--lift,0px))')}${social(c)}${grain(.08)}`,
  // ───────────── PRAYER MEETING, denim system ─────────────
  'prayer-theme': c => `${ink()}${night(1350)}
  <div class="full" style="background:radial-gradient(50% 36% at 50% 66%,#fff 0,#d9ebfbcc 16%,#8fb8de77 46%,transparent 76%)"></div><div class="full rays" style="--y:64%;opacity:.8"></div>
  <img class="cut" src="assets/stock/praying-hands.png" style="left:190px;top:640px;width:700px;filter:url(#ink) contrast(1.06) drop-shadow(0 0 26px #ffffff66)">
  <div class="full" style="background:linear-gradient(transparent 70%,#152c4755 76%,#152c47e6 84%,#152c47 88%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:150px', '#fff', '#ffe2a0', L.prayer)}
  <div class="topic huge" data-fit style="left:50px;top:190px;width:980px;height:470px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:182px">${esc(c.theme)}</h2></div>
  <div class="noto refbar">${esc(c.scripture)}</div>
  ${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.08)}`,

  'prayer-theme-speaker': c => `${ink()}${night(1350)}
  <div class="full" style="background:radial-gradient(52% 40% at 70% 66%,#e8f3fd 0,#a9cbecaa 30%,transparent 76%)"></div><div class="full rays" style="--y:64%;opacity:.45;left:200px"></div>
  <img class="cut" src="assets/stock/praying-hands.png" style="left:-170px;top:610px;width:760px;filter:url(#shirt) contrast(1.1);opacity:.85">
  <img class="cut" src="${c.photo}" style="left:730px;transform:translateX(-50%);top:612px;height:780px;filter:url(#ink) drop-shadow(-10px 14px 26px #0c1c2e99)">
  <div class="full" style="background:linear-gradient(transparent 70%,#152c4755 76%,#152c47e6 85%,#152c47 89%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:150px', '#fff', '#ffe2a0', L.prayer)}
  <div class="topic huge" data-fit style="left:50px;top:190px;width:980px;height:440px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:170px">${esc(c.theme)}</h2></div>
  ${panel(c.speakerLabel, c.speaker, 'top:938px;left:60px;max-width:440px', 38).replace('panel noto', 'panel noto dark')}
  <div class="noto refbar" style="text-align:left;bottom:186px">${esc(c.scripture)}</div>
  ${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.08)}`,

  'status-prayer-surrender': c => status(c, `${ink()}${night(1920)}
  <div class="full" style="background:radial-gradient(70% 40% at 74% 40%,#a9cbecbb 0,#6f9cc866 40%,transparent 78%)"></div>
  <img class="cut" src="assets/stock/prayer-woman.png" style="left:60px;top:800px;width:900px;filter:url(#ink) contrast(1.08) brightness(1.12) drop-shadow(14px 8px 40px #10233a88)">
  <div class="full" style="background:linear-gradient(transparent 60%,#152c4766 67%,#152c47f2 74%,#152c47 77%)"></div>`, 'huge up', '#ffe2a0', '#c3daf0', 250, praying(c)),
  'status-prayer-theme': c => status(c, `${ink()}${night(1920)}
  <div class="full" style="background:radial-gradient(60% 30% at 50% 63%,#fff 0,#d9ebfbcc 16%,#8fb8de77 46%,transparent 76%)"></div><div class="full rays" style="--y:62%;opacity:.8"></div>
  <img class="cut" src="assets/stock/praying-hands.png" style="left:180px;top:930px;width:720px;filter:url(#ink) contrast(1.06) drop-shadow(0 0 26px #ffffff66)">
  <div class="full" style="background:linear-gradient(transparent 62%,#152c4755 67%,#152c47e6 73%,#152c47 77%)"></div>`, 'huge up', '#ffe2a0', '#c3daf0', 214, praying(c)),
  // ── WhatsApp and Instagram status, 1080 x 1920. Key content stays clear of the app's buttons at top and bottom ──
  'status-study-dawn': c => status(c, `${duo('bk', '#1a0a1c', '#7D2248', '#F0B323', '#fffbea')}
  <div class="full" style="background:linear-gradient(#04182b 0,#003B5C 22%,#4a2b7c 41%,#7D2248 53%,#D86018 62%,#F0B323 68%)"></div>
  <div class="full" style="background:radial-gradient(74% 27% at 50% 66.5%,#fff6d8 0,#F0B323cc 24%,#D8601866 55%,transparent 80%)"></div>
  <div class="full rays" style="background-position:0 0;--y:68%;opacity:.75"></div>
  <div class="full" style="background:radial-gradient(38% 10% at 50% 66.3%,#fffdf2 0,#fff1c4 34%,#ffdf8a88 62%,transparent)"></div>${grain(.42)}
  <img class="cut" src="assets/bible-open-front.png" style="left:-90px;top:1226px;width:1260px;filter:url(#bk) contrast(1.1) brightness(.92)">
  <div class="full" style="background:radial-gradient(40% 7% at 50% 66%,#fff8dcdd,transparent)"></div>
  <div class="full" style="background:linear-gradient(transparent 65%,#1a0a1c55 69%,#1a0a1ce6 74%,#1a0a1c 78%)"></div>`, 'dawn', '#F0B323', '#ffd57a', 236),
  'status-study-denim': c => status(c, `${duo('bk', '#10233a', '#2F557F', '#c3daf0', '#ffffff')}
  <div class="full" style="background:linear-gradient(#10233a 0,#2F557F 46%)"></div>
  ${dots('#16304d', 'inset:0;opacity:.5;background-size:15px 15px;mask:linear-gradient(transparent 14%,#000 40%)')}${grain(.3)}
  <div class="full rays" style="--y:68%"></div>
  <div class="full" style="background:radial-gradient(56% 24% at 50% 68%,#fff 0,#d9ebfbdd 22%,#8fb8de77 52%,transparent 78%)"></div>
  <img class="cut" src="assets/bible-open-front.png" style="left:-90px;top:1226px;width:1260px;filter:grayscale(1) contrast(1.12) brightness(1.12)">
  <div class="full" style="background:radial-gradient(40% 11% at 50% 65.5%,#fff 10%,#ffffff99 45%,transparent)"></div>
  <div class="full" style="background:linear-gradient(transparent 64%,#152c4755 69%,#152c47e6 74%,#152c47 78%)"></div>`, 'huge', '#c6dff6', '#c3daf0', 290),
  // Same poster, any palette and typeface: for comparing colours and fonts fairly
  'study-topic-x': c => { const p = c.pal, f = c.face; return `${duo('bk', p.deep, p.bg, p.glow, '#ffffff')}
  <div class="full" style="background:${p.bg}"></div><div class="full" style="background:linear-gradient(${p.deep} 0,transparent 40%)"></div>
  ${dots(p.deep, 'inset:0;opacity:.35;background-size:15px 15px;mask:linear-gradient(transparent 12%,#000 34%)')}${grain(.3)}
  <div class="full rays"></div><div class="full" style="background:radial-gradient(46% 30% at 50% 74%,#fff 0,${p.glow} 24%,${p.glow}66 50%,transparent 76%)"></div>
  <img class="cut" src="assets/bible-open-front.png" style="left:-40px;top:872px;width:1160px;filter:url(#bk) contrast(1.05)">
  <div class="full" style="background:radial-gradient(34% 15% at 50% 68%,#fff 10%,#ffffff99 45%,transparent 100%)"></div>
  <div class="full" style="background:linear-gradient(transparent 62%,${p.deep}26 68%,${p.deep}80 74%,${p.deep}e0 80%,${p.deep} 86%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:138px', '#fff', p.glow)}
  <div class="topic huge" data-fit style="left:50px;top:206px;width:980px;height:640px"><p class="hook" style="color:${p.glow}">${esc(c.hook)}</p><h2 style="${f}">${esc(c.theme)}</h2></div>
  <div class="noto refbar">${esc(c.scripture)}</div>${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.07)}`; },

  // Challenger 1. First Light: the new year dawns over the Bible
  'study-dawn': c => `${duo('bk', '#1a0a1c', '#7D2248', '#F0B323', '#fffbea')}
  <div class="full" style="background:linear-gradient(#04182b 0,#003B5C 20%,#4a2b7c 40%,#7D2248 53%,#D86018 63%,#F0B323 70%)"></div>
  <div class="full" style="background:radial-gradient(62% 34% at 50% 69.5%,#fff6d8 0,#F0B323cc 24%,#D8601866 55%,transparent 80%)"></div>
  <div class="full rays dawnrays"></div><div class="full" style="background:radial-gradient(34% 13% at 50% 69%,#fffdf2 0,#fff1c4 34%,#ffdf8a88 62%,transparent)"></div>${grain(.42)}
  <img class="cut" src="assets/bible-open-front.png" style="left:-60px;top:884px;width:1200px;filter:url(#bk) contrast(1.1) brightness(.92)">
  <div class="full" style="background:radial-gradient(36% 9% at 50% 68.5%,#fff8dcdd,transparent)"></div>
  <div class="full" style="background:linear-gradient(transparent 68%,#1a0a1c55 74%,#1a0a1ce6 82%,#1a0a1c 87%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:138px', '#fff', '#F0B323')}
  <div class="topic dawn" data-fit style="left:60px;top:196px;width:960px;height:560px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:236px">${esc(c.theme)}</h2></div>
  <div class="noto refbar">${esc(c.scripture)}</div>${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.1)}`,

  // Challenger 2. Underlined: the verse itself, marked by hand
  'study-marked': c => `
  <div class="full" style="background:#F0B323"></div><div class="full" style="background:radial-gradient(70% 50% at 30% 16%,#ffd057,transparent)"></div>${grain(.26)}
  <div class="sheet"><div class="sheettext"><i>1</i>${esc(c.verse).replace(/\*(.+?)\*/g, '<mark>$1</mark>')}</div></div>
  <div class="full" style="background:linear-gradient(#fbf6e900 66%,#fbf6e9 79.9%,#0a2136 80%)"></div>
  <img class="logo" src="assets/logo/legon-sda-primary--black.svg">${lockup('right:60px;top:52px;width:138px', '#0a2136', '#a3261c')}
  <div class="topic marked" data-fit style="left:60px;top:186px;width:990px;height:470px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:206px">${esc(c.theme)}</h2></div>
  <div class="reftag noto">${esc(c.scripture)}</div>${facts(c, 'left:60px;right:60px;bottom:58px')}${grain(.1)}`,

  // Challenger 3. Spark: bold and energetic, for young adults
  'study-spark': c => `${duo('ink', '#0d0705', '#4a3a33', '#b9a89e', '#ffffff')}${duo('sh', '#7c2c05', '#b84a0e', '#D86018', '#ee8a4a')}
  <div class="full" style="background:#D86018"></div><div class="full" style="background:radial-gradient(60% 44% at 62% 58%,#f58a45,transparent)"></div>
  ${dots('#8f370a', 'inset:0;opacity:.4;background-size:15px 15px;mask:linear-gradient(transparent 12%,#000 40%)')}${grain(.34)}
  <img class="cut" src="assets/stock/bible-body.png" style="left:120px;top:452px;width:1047px;filter:url(#sh);opacity:.9;mask:linear-gradient(transparent 14%,#000 46%)">
  <div class="topic spark" data-fit style="left:56px;top:178px;width:968px;height:514px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:152px">${esc(c.theme)}</h2></div>
  <img class="cut" src="assets/stock/bible-hands.png" style="left:120px;top:452px;width:1047px;filter:url(#ink) drop-shadow(-8px 14px 22px #5a1f0099)">
  <div class="full" style="background:linear-gradient(transparent 72%,#1d0c05cc 82%,#1d0c05 87%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:138px', '#fff', '#ffd9a0')}
  <div class="noto refbar" style="text-align:left">${esc(c.scripture)}</div>${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.1)}`,

  // Challenger 4. Woven: strip-cloth rhythm in the church palette
  'study-woven': c => { const C = ['#F0B323', '#7D2248', '#4A7729', '#D86018', '#003B5C', '#f7ead0']; let w = '';
    for (let y = 0, r = 0; y < 1350; r++) { const h = [54, 18, 54, 30][r % 4]; for (let i = 0; i < 6; i++) { const a = C[(r * 2 + i * 3) % 5], b = C[(r * 2 + i * 3 + 2) % 6]; w += h < 40 ? `<rect x="${i * 25}" y="${y}" width="25" height="${h}" fill="${(i + r) % 2 ? a : b}"/>` : `<rect x="${i * 25}" y="${y}" width="25" height="${h}" fill="${a}"/>` + ((i + r) % 2 ? `<path d="M${i * 25} ${y + h}l12.5-${h}l12.5 ${h}z" fill="${b}"/>` : `<path d="M${i * 25 + 5} ${y}h5v${h}h-5zM${i * 25 + 15} ${y}h5v${h}h-5z" fill="${b}"/>`); } y += h; }
    return `${duo('bk', '#1b060d', '#6d2a2a', '#e0a93f', '#fff6dc')}
  <div class="full" style="background:radial-gradient(70% 55% at 68% 62%,#a03560,#7D2248 45%,#3c0d20 100%)"></div>${grain(.34)}
  <svg class="cut" style="left:0;top:0" width="150" height="1350" viewBox="0 0 150 1350">${w}</svg>
  <div class="cut threads" style="left:0;top:0;width:150px;height:1350px"></div>
  <img class="cut" src="assets/bible-closed.png" style="left:600px;top:650px;height:560px;filter:contrast(1.08) brightness(1.2) saturate(1.2) drop-shadow(-6px 10px 9px #1b060dcc) drop-shadow(-30px 46px 44px #1b060dbb)">
  <img class="logo" style="left:174px" src="assets/logo/legon-sda-primary--white.svg">${lockup('right:60px;top:52px;width:138px', '#fff', '#F0B323')}
  <div class="topic woven" data-fit style="left:200px;top:196px;width:830px;height:530px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:192px">${esc(c.theme)}</h2></div>
  <div class="stack noto big tall" style="left:200px;top:772px;width:400px;color:#fff"><b style="color:#F0B323">${esc(c.day)}, ${esc(c.time)}</b><span>${esc(c.date)}</span><span>${esc(c.timeNote)}</span><span style="margin-top:18px"><strong>${esc(c.venue)}</strong></span><span>${esc(c.venueNote)}</span><span>${esc(c.scripture)}</span></div>
  ${qr(c, 'position:absolute;left:200px;top:1152px')}${grain(.1)}`; },
  'study': c => `${ink()}${denimWall}${top(c)}
  <img class="cut" src="assets/stock/bible-body.png" style="left:83px;top:398px;width:1047px;filter:url(#shirt);opacity:.8;mask:linear-gradient(transparent 12%,#000 48%)">
  ${lockup('left:170px;top:170px;width:740px')}
  <img class="cut" src="assets/stock/bible-hands.png" style="left:83px;top:398px;width:1047px;filter:url(#ink) drop-shadow(-8px 14px 20px #0c1c2ebb)">
  ${floor(66, 82)}
  ${topic(c, 'left:60px;top:990px;width:960px;height:176px', 112)}
  ${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.13)}`,

  'study-a': c => `${ink()}${denimWall}${top(c)}
  ${lockup('left:185px;top:160px;width:710px')}
  <img class="cut" src="assets/bible-open-front.png" style="left:-70px;top:796px;width:1220px;filter:url(#shirt) drop-shadow(0 -6px 30px #0c1c2e77) contrast(1.15)">
  <img class="cut" src="${c.photo}" style="left:50%;transform:translateX(-50%);top:606px;height:700px;filter:url(#ink) drop-shadow(-8px 14px 22px #0c1c2ebb)">
  ${floor(78, 93)}
  <div class="card noto" style="left:60px;right:60px;top:942px">${topic(c, 'position:relative;width:560px;height:176px', 74, '#12263c', '#2F557F')}<div class="who" data-fit><small>${esc(c.speakerLabel)}</small><h2 style="font-size:36px">${esc(c.speaker)}</h2></div></div>
  ${facts(c, 'left:60px;right:60px;bottom:32px')}${grain(.13)}`,

  'study-b': c => `${ink()}${denimWall}${top(c)}
  <img class="cut" src="assets/stock/bible-body.png" style="left:-110px;top:420px;width:900px;filter:url(#shirt);opacity:.8;mask:linear-gradient(transparent 12%,#000 48%)">
  ${lockup('left:60px;top:180px;width:560px')}
  <img class="cut" src="assets/stock/bible-hands.png" style="left:-110px;top:420px;width:900px;filter:url(#ink) drop-shadow(-8px 14px 20px #0c1c2ebb)">
  ${floor(64, 80)}
  <div class="frame" style="right:60px;top:226px;width:372px;height:540px"><img src="${c.photo}" style="height:580px;filter:url(#ink)"></div>
  ${panel(c.speakerLabel, c.speaker, 'top:724px;left:auto;right:36px;width:420px;max-width:none', 37).replace('panel noto', 'panel noto dark')}
  ${topic(c, 'left:60px;top:980px;width:960px;height:186px', 112)}
  ${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.13)}`,

  'study-c': c => { const k = 700 / L.split.w, seam = 60 + L.split.seam * k, cut = `clip-path:inset(0 0 0 ${seam}px)`, bible = `left:${seam - 640}px;top:176px;width:1280px;mask:linear-gradient(#000 48%,transparent 64%)`;
    return `${ink()}
  <div class="full" style="background:#fff url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  <div class="full" style="${cut}">${denimWall}</div>
  <div class="full" style="clip-path:inset(0 ${1080 - seam}px 0 0)"><img src="assets/bible-open-flat.png" style="${bible};filter:grayscale(1) contrast(1.15);opacity:.34"></div>
  <div class="full" style="${cut}"><img src="assets/bible-open-flat.png" style="${bible};filter:url(#shirt) brightness(.82);opacity:.6"></div>
  <svg class="lock" viewBox="0 0 ${L.split.w} ${L.split.h}" style="left:60px;top:186px;width:700px"><path d="${L.split.main}" fill="#2F557F"/><path d="${L.split.ribbon}" fill="#6f9cc8"/><path d="${L.split.right}" fill="#fff"/></svg>
  <img class="cut" src="${c.photo}" style="left:856px;transform:translateX(-50%);bottom:-10px;height:720px;filter:url(#ink) drop-shadow(-10px 14px 24px #0c1c2e99)">
  ${logo(c, '#0a4a30')}<div class="tr noto" style="color:#fff">${esc(c.label)}</div>
  ${topic(c, 'left:60px;top:856px;width:480px;height:262px', 100, '#1d3a5a', '#2F557F')}
  <div class="stack noto big" style="left:60px;top:1146px;width:${c.qr ? 342 : 480}px;color:#1d3a5a"><b>${esc(c.day)}, ${esc(c.time)}</b><span>${esc(c.date)}</span><span>${esc(c.venue)}</span><span>${esc(c.venueNote)}</span></div>
  ${qr(c, 'position:absolute;left:418px;top:1156px;border:2px solid #2F557F55')}
  ${panel(c.speakerLabel, c.speaker, 'top:1128px;left:auto;right:44px;max-width:420px', 37).replace('panel noto', 'panel noto dark')}
  ${grain(.12)}`; },

  // Topic first: the week's topic is the headline, rising in light from the open Bible
  'study-topic': c => `${ink()}${denimWall}
  <div class="full" style="background:linear-gradient(#10233a 0,#10233a00 34%)"></div>
  <div class="full rays"></div><div class="full" style="background:radial-gradient(46% 30% at 50% 74%,#fff 0,#d9ebfbdd 22%,#8fb8de77 52%,transparent 76%)"></div>
  <img class="cut" src="assets/bible-open-front.png" style="left:-40px;top:872px;width:1160px;filter:grayscale(1) contrast(1.12) brightness(1.12) drop-shadow(0 24px 30px #0c1c2e)">
  <div class="full" style="background:radial-gradient(34% 15% at 50% 68%,#fff 10%,#ffffff99 45%,transparent 100%)"></div>
  <div class="full" style="background:linear-gradient(#152c4700 62%,#152c4726 68%,#152c4780 74%,#152c47e0 80%,#152c47 86%)"></div>
  ${logo(c, '#fff')}${lockup('right:60px;top:52px;width:138px')}
  <div class="topic huge" data-fit style="left:50px;top:206px;width:980px;height:640px"><p class="hook">${esc(c.hook)}</p><h2 style="font-size:228px">${esc(c.theme)}</h2></div>
  <div class="noto refbar">${[c.scripture, c.speaker && `${c.speakerLabel}: ${c.speaker}`].filter(Boolean).map(esc).join('<s></s>')}</div>
  ${facts(c, 'left:60px;right:60px;bottom:44px')}${grain(.07)}`,
  // A: the speaker stands in front of the headline
  'denim-bible-study-speaker-a': c => `${ink()}${denimWall}
  ${logo(c, '#fff')}<div class="tr noto" style="color:#fff">${esc(c.handle)}</div>
  <div class="noto kicker">${esc(c.kicker)}</div>
  <div class="oswald" style="top:196px;font-size:300px;--sy:1.16">BIBLE</div>
  <div class="oswald" style="top:500px;font-size:300px;--sy:1.16">STUDY</div>
  <img class="cut" src="assets/bible-open-front.png" style="left:-70px;top:836px;width:1220px;filter:url(#shirt) drop-shadow(0 -6px 30px #0c1c2e77) contrast(1.15)">
  <img class="cut" src="${c.photo}" style="left:50%;transform:translateX(-50%);top:690px;height:740px;filter:url(#ink) drop-shadow(-8px 14px 22px #0c1c2ebb)">
  <div class="full" style="background:linear-gradient(transparent 76%,#1b3553 92%)"></div>
  ${badge(c, 'left:856px;top:440px;box-shadow:0 0 0 13px #3a648f')}
  ${panel(c.themeLabel, c.theme, 'top:1022px')}
  ${panel(c.speakerLabel, c.speaker, 'top:1022px;left:auto;right:60px;max-width:420px', 34).replace('panel noto', 'panel noto dark')}
  <div class="trio noto one" style="color:#fff;bottom:58px"><div><b>${esc(c.date)}</b><span>${esc(c.day)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div><div><b>${esc(c.phone)}</b><span>For enquiries</span></div></div>
  ${grain(.13)}`,

  // B: the hands and Bible stay, and the speaker has a frame
  'denim-bible-study-speaker-b': c => `${ink()}${denimWall}
  ${logo(c, '#fff')}<div class="tr noto" style="color:#fff">${esc(c.handle)}</div>
  <img class="cut" src="assets/stock/bible-body.png" style="left:-96px;top:560px;width:900px;filter:url(#shirt);opacity:.8;mask:linear-gradient(transparent 12%,#000 48%,#000 82%,transparent 99%)">
  <div class="oswald left" style="left:60px;top:196px;font-size:222px;--sy:1.52">BIBLE</div>
  <div class="oswald left" style="left:60px;top:494px;font-size:222px;--sy:1.52">STUDY</div>
  <img class="cut" src="assets/stock/bible-hands.png" style="left:-96px;top:560px;width:900px;filter:url(#ink) drop-shadow(-8px 14px 20px #0c1c2ebb)">
  <div class="full" style="background:linear-gradient(transparent 80%,#1b3553 93%)"></div>
  <div class="frame" style="right:60px;top:246px;width:346px;height:470px"><img src="${c.photo}" style="height:510px;filter:url(#ink)"></div>
  ${panel(c.speakerLabel, c.speaker, 'top:664px;left:auto;right:36px;width:394px', 34).replace('panel noto', 'panel noto dark')}
  <div class="box noto" data-fit style="right:60px;top:862px;width:346px;height:230px;color:#fff"><small style="color:#bcd2e8">${esc(c.themeLabel)}</small><h2 style="font-size:46px">${esc(c.theme)}</h2></div>
  <div class="trio noto" style="color:#fff;bottom:58px"><div><b>${esc(c.date)}</b><span>${esc(c.day)}</span></div><div><b>${esc(c.time).replace('<br>', ' ')}</b><span>${esc(c.kicker)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${grain(.13)}`,

  // C: white and denim halves; the headline changes colour where they meet
  'denim-bible-study-speaker-c': c => { const bible = 'left:-20px;top:176px;width:1280px;mask:linear-gradient(#000 50%,transparent 66%)'; const words = col => `<div class="oswald left" style="left:60px;top:186px;font-size:306px;--sy:1.1;color:${col}">BIBLE</div><div class="oswald left" style="left:60px;top:484px;font-size:306px;--sy:1.1;color:${col}">STUDY</div>`;
    return `${ink()}
  <div class="full" style="background:#fff url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  <div class="full" style="clip-path:inset(0 0 0 620px)">${denimWall}</div>
  <div class="full" style="clip-path:inset(0 460px 0 0)"><img src="assets/bible-open-flat.png" style="${bible};filter:grayscale(1) contrast(1.15);opacity:.36"></div>
  <div class="full" style="clip-path:inset(0 0 0 620px)"><img src="assets/bible-open-flat.png" style="${bible};filter:url(#shirt) brightness(.82);opacity:.6"></div>
  <div class="full words">${words('#2F557F')}</div><div class="full words" style="clip-path:inset(0 0 0 620px)">${words('#fff')}</div>
  <img class="cut" src="${c.photo}" style="left:862px;transform:translateX(-50%);bottom:-10px;height:700px;filter:url(#ink) drop-shadow(-10px 14px 24px #0c1c2e99)">
  ${logo(c, '#0a4a30')}<div class="tr noto" style="color:#fff">${esc(c.handle)}</div>
  <div class="box noto" data-fit style="left:60px;top:868px;width:440px;height:196px;color:#1d3a5a"><small style="color:#2F557F">${esc(c.themeLabel)}</small><h2 style="font-size:52px">${esc(c.theme)}</h2></div>
  <div class="stack noto" style="left:60px;top:1100px;width:460px;color:#1d3a5a"><b>${esc(c.day)}, ${esc(c.time).replace('<br>', ' ')}</b><span>${esc(c.date)}</span><span>${esc(c.venue)}, ${esc(c.venueNote)}</span><span>${esc(c.phone)}</span></div>
  ${panel(c.speakerLabel, c.speaker, 'top:1132px;left:auto;right:60px;max-width:420px', 34).replace('panel noto', 'panel noto dark')}
  ${grain(.12)}`; },
  'denim-bible-study': c => denim(c, 'BIBLE', 'STUDY', { t1: 196, f1: 300, s1: 1.16, t2: 500, f2: 300, s2: 1.16, panel: 1022, badge: 'left:856px;top:440px',
    back: `<img class="cut" src="assets/stock/bible-body.png" style="left:83px;top:462px;width:1047px;filter:url(#shirt);opacity:.8;mask:linear-gradient(transparent 12%,#000 48%)">`,
    front: `<img class="cut" src="assets/stock/bible-hands.png" style="left:83px;top:462px;width:1047px;filter:url(#ink) drop-shadow(-8px 14px 20px #0c1c2ebb)">` }),
  'denim-prayer': c => denim(c, 'PRAYER', 'MEETING', { t1: 196, f1: 300, s1: 1.16, t2: 506, f2: 250, s2: 1.1, panel: 1022, badge: 'left:842px;top:792px',
    front: `<img class="cut" src="assets/stock/praying-hands.png" style="left:170px;top:640px;width:760px;filter:url(#ink) drop-shadow(-8px 16px 22px #0c1c2ecc)">` }),

  // ───────────── SABBATH SERVICE ─────────────
  'sabbath-speaker': c => `${duo('m', '#120a33', '#6d5f86', '#fff6e2')}
  <div class="full" style="background:radial-gradient(90% 70% at 72% 40%,#ffd95a 0,#ffb910 45%,#f58a00 100%)"></div>
  ${ghost('SAB<br>BATH', '#e97c00', 'font-size:640px;left:-70px;top:330px;transform:rotate(-14deg) scaleY(1.25);opacity:.30')}
  ${dots('#b95000', 'inset:0;opacity:.20;mask:linear-gradient(200deg,transparent 35%,#000)')}
  ${logo(c, '#1c1250')}<div class="tr" style="color:#1c1250">${esc(c.welcome)}</div>
  <div class="anton" data-w="960" style="left:60px;top:190px;color:#1c1250;--sy:1.32">SABBATH</div>
  <div class="anton" data-w="500" style="left:60px;top:602px;color:#1c1250;--sy:1.18">SERVICE</div>
  <img class="cut fade" src="${c.photo}" style="right:-95px;bottom:-60px;height:1010px;filter:url(#m) drop-shadow(-5px 6px 7px #6b2c0077) drop-shadow(-34px 26px 46px #8f420077)">
  <div class="full" style="background:linear-gradient(transparent 74%,#d56a00cc 100%)"></div>
  <div class="box" data-fit style="left:60px;top:826px;width:440px;height:196px;color:#1c1250"><small>Theme</small><h2 style="font-size:58px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="tape" style="right:44px;bottom:256px;--t:#fff8e8;color:#1c1250"><em>with</em> <b>${esc(c.speaker)}</b></div>
  <div class="bar" style="left:60px;right:60px;bottom:104px;background:#1c1250;color:#fff"><div><b>${esc(c.date)}</b><span>Saturday</span></div><div style="color:#ffc52e"><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div class="grow"><b class="sm">${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:48px;color:#1c1250')}${grain(.18)}`,

  'sabbath-name': c => `
  ${wall('#2b66ff', 'cool')}${grain(.34)}
  <div class="anton" data-w="960" style="left:60px;top:186px;color:#fff;--sy:1.32">SABBATH</div>
  <div class="anton" data-w="960" style="left:60px;top:602px;color:#fff;--sy:.9">SERVICE</div>
  ${sun('cool')}
  ${logo(c, '#fff')}<div class="tr" style="color:#fff">${esc(c.welcome)}</div>
  <div class="box" data-fit style="left:60px;top:924px;width:600px;height:176px;color:#fff"><small>Theme</small><h2 style="font-size:62px">${esc(c.theme)}</h2></div>
  <div class="box" data-fit style="left:700px;top:924px;width:320px;height:176px;color:#fff"><small>Speaker</small><h2 style="font-size:42px">${esc(c.speaker)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="trio big" style="color:#ffd04d;bottom:104px"><div><b>${esc(c.date)}</b><span>Saturday</span></div><div><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:46px;color:#fff;justify-content:flex-start')}${grain(.12)}`,

  // ───────────── BIBLE STUDY ─────────────
  'bible-study-name': c => `
  <div class="full" style="background:radial-gradient(75% 60% at 70% 74%,#14986a 0,#07673f 50%,#034029 100%)"></div>
  ${dots('#bdf5d6', 'inset:0;opacity:.13')}${grain(.36)}
  ${logo(c, '#d9f7e4')}<div class="tr" style="color:#d9f7e4">${esc(c.invite)}</div>
  <div class="shoulders" data-w="960" style="left:60px;top:176px;color:#bdf0cf;--sy:.86">BIBLE</div>
  <div class="shoulders" data-w="960" style="left:60px;top:528px;color:#fff;--sy:.86">STUDY</div>
  <img class="cut" src="assets/bible-closed.png" style="left:560px;top:762px;height:610px;filter:drop-shadow(-6px 10px 9px #00180fbb) drop-shadow(-30px 46px 44px #00180fcc) contrast(1.08) brightness(1.18)">
  <div class="box" data-fit style="left:60px;top:900px;width:480px;height:206px;color:#fff"><small style="color:#ffd36b">${esc(c.themeLabel || 'Topic')}</small><h2 style="font-size:56px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="stack" style="left:60px;top:1130px;width:500px;color:#fff"><b style="color:#ffd36b">${esc(c.day)}, ${esc(c.time)}</b><span>${esc(c.date)} · ${esc(c.venue)}</span><span>${esc(c.speakerLabel || 'Led by')} ${esc(c.speaker)}</span></div>
  ${contact(c, 'left:60px;bottom:46px;color:#a9dcbf')}${grain(.12)}`,

  'bible-study-speaker': c => `${duo('m', '#04261a', '#5d7a6b', '#f4fff5')}
  <div class="full" style="background:#e9ecea url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  ${logo(c, '#0a4a30')}
  <div class="shoulders" data-w="560" style="left:60px;top:196px;color:#0a4a30;--sy:1.26">BIBLE</div>
  <div class="shoulders" data-w="560" style="left:60px;top:508px;color:#e2502b;--sy:1.26">STUDY</div>
  ${archPhoto(c, 'm', '#0c7a4d', 'right:60px;top:92px;width:366px;height:700px', 'height:570px;filter:url(#m)')}
  <div class="tape" style="right:34px;top:738px;--t:#ffd36b;color:#04261a;transform:rotate(-3deg);font-size:31px;padding:14px 26px 16px"><b>${esc(c.speaker)}</b></div>
  <img class="cut" src="assets/bible-open.png" style="left:-40px;top:752px;width:660px;filter:drop-shadow(-3px 6px 6px #04261a77) drop-shadow(-14px 44px 40px #04261a77) contrast(1.1)">
  <div class="box" data-fit style="right:60px;top:850px;width:350px;height:250px;color:#0a4a30"><small style="color:#b93512">${esc(c.themeLabel || 'Topic')}</small><h2 style="font-size:50px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="bar" style="left:60px;right:60px;bottom:96px;background:#0a4a30;color:#fff"><div><b>${esc(c.date)}</b><span>${esc(c.repeat)} ${esc(c.day)}</span></div><div style="color:#ffd36b"><b>${esc(c.time)}</b><span>${esc(c.invite)}</span></div><div class="grow"><b class="sm">${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:42px;color:#0a4a30;justify-content:flex-end')}${grain(.18)}`,

  // ───────────── PRAYER MEETING ─────────────
  'prayer-name': c => `${duo('m', '#12062b', '#7a3a6d', '#ffb59a', '#fff1df')}
  <div class="full" style="background:radial-gradient(60% 48% at 74% 52%,#d94a35 0,#a02a60 38%,#451365 72%,#1c0a41 100%)"></div>
  ${logo(c, '#ffe3d3')}<div class="tr" style="color:#ffe3d3">${esc(c.invite)}</div>
  <div class="brush" data-w="930" style="left:66px;top:178px;color:#fff1df;--sy:1.32;transform:rotate(-3deg) scaleY(1.32)">Prayer</div>
  <img class="cut" src="assets/praying-woman.png" style="left:-10px;top:462px;height:1130px;filter:url(#m) drop-shadow(20px 10px 40px #12062b99)">
  <div class="full" style="background:linear-gradient(transparent 62%,#1c0a41ee 88%)"></div>
  <div class="spaced" style="right:62px;top:520px;color:#fff1df">MEETING</div>
  <div class="box right" data-fit style="right:60px;top:640px;width:400px;height:250px;color:#fff"><small style="color:#fff1df">Theme</small><h2 style="font-size:52px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="tape" style="right:44px;top:938px;--t:#fff1df;color:#451365;transform:rotate(3deg)"><em>with</em> <b>${esc(c.speaker)}</b></div>
  <div class="trio" style="color:#fff"><div><b>${esc(c.date)}</b><span>${esc(c.repeat)} ${esc(c.day)}</span></div><div><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:48px;color:#ffc7a3')}${grain(.24)}`,

  'prayer-speaker': c => `${duo('m', '#1a0838', '#8a5f7c', '#fff3e4')}
  ${wall('#7d2f8f', 'cool', 'transform:scaleX(-1);')}
  <div class="full" style="background:radial-gradient(55% 45% at 28% 72%,#ff7a4a88,transparent 75%),linear-gradient(200deg,transparent 45%,#1a0838cc)"></div>${grain(.28)}
  ${logo(c, '#ffe3d3')}<div class="tr" style="color:#ffe3d3">${esc(c.invite)}</div>
  ${archPhoto(c, 'm', '#ff8a5c', 'left:60px;bottom:0;width:500px;height:870px', 'height:800px;filter:url(#m) drop-shadow(0 10px 30px #5a1a4088)')}
  <div class="brush" data-w="930" style="left:70px;top:176px;color:#fff1df;transform:rotate(-3deg) scaleY(1.12)">Prayer</div>
  <div class="spaced" style="right:60px;top:560px;color:#fff1df">MEETING</div>
  <div class="box" data-fit style="left:612px;top:676px;width:410px;height:220px;color:#fff"><small style="color:#ffc7a3">Theme</small><h2 style="font-size:54px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="box" data-fit style="left:612px;top:920px;width:410px;height:122px;color:#fff"><small style="color:#ffc7a3">${esc(c.speakerLabel || 'With')}</small><h2 style="font-size:40px">${esc(c.speaker)}</h2></div>
  <div class="stack" style="left:612px;top:1070px;width:410px;color:#fff"><b style="color:#ffc7a3">${esc(c.day)}, ${esc(c.time)}</b><span>${esc(c.date)}</span><span>${esc(c.venue)}</span></div>
  ${contact(c, 'left:612px;bottom:44px;color:#ffc7a3;flex-direction:column;align-items:flex-start')}${grain(.12)}`,

  // ───────────── SERMON QUOTES ─────────────
  'quote-speaker': c => `${duo('m', '#0b1f33', '#71808c', '#ffffff')}
  <div class="full" style="background:#f1f1ef url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  ${ghost('“', '#dcdedc', 'font-family:QuoteSerif;font-size:1500px;line-height:1;left:380px;top:-60px')}
  ${logo(c, '#0b1f33')}<div class="tr" style="color:#0b1f33">${esc(c.label)}</div>
  <div class="quote" data-fit style="left:60px;top:236px;width:960px;height:480px;color:#0b1f33"><p style="font-size:180px">${quote(c.quote, '#c9480f')}</p></div>
  ${archPhoto(c, 'm', '#ff9d1c', 'right:60px;bottom:0;width:430px;height:600px', 'height:660px;filter:url(#m)')}
  <div class="box" data-fit style="left:60px;top:946px;width:480px;height:220px;color:#0b1f33"><h2 style="font-size:50px">${esc(c.speaker)}</h2><p style="font-size:27px">${esc(c.theme)}</p>${when(c.date, `<p style="opacity:.7">${esc(c.date)}</p>`)}</div>
  ${contact(c, 'left:60px;width:470px;bottom:52px;color:#0b1f33;flex-direction:column;align-items:flex-start')}${grain(.18)}`,

  'quote-name': c => `
  ${wall('#e25a30', 'warm', 'transform:scaleX(-1);')}${grain(.34)}
  <div class="quote" data-fit style="left:60px;top:220px;width:960px;height:800px;color:#fff"><p style="font-size:236px">${quote(c.quote, '#ffe59a')}</p></div>
  ${sun('warm', 'transform:scaleX(-1)')}
  ${logo(c, '#fff')}<div class="tr" style="color:#fff">${esc(c.label)}</div>
  <div class="box" data-fit style="left:60px;top:1070px;width:860px;height:140px;color:#fff"><h2 style="font-size:52px">${esc(c.speaker)}</h2><p style="font-size:28px">${esc(c.theme)}${when(c.date, ` &nbsp;·&nbsp; ${esc(c.date)}`)}</p></div>
  ${contact(c, 'left:60px;right:60px;bottom:56px;color:#fff;justify-content:flex-start')}${grain(.12)}`,
};

const info = infoBlock({ esc, when, social });
Object.assign(templates, seventh({ info, esc, when, qr, social, lockup, grain, duo, L }));
Object.assign(templates, pen({ info, esc, when, qr, social, grain, duo, lockup, L }));
Object.assign(templates, world({ info, esc, when, qr, social, grain, lockup, L }));
