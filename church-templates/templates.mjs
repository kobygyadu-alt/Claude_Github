// Layouts for Legon Seventh-day Adventist Church. Each function returns the layers of one 1080 x 1350 design.
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br>');
const when = (v, html) => (v ? html : '');
const ARCH = 'M50 0C78 18 100 44 100 78V150H0V78C0 44 22 18 50 0Z'; // the church-window shape used across the set

const logo = (c, col) => `<div class="logo" style="color:${col}">
  ${c.logo ? `<img src="${c.logo}">` : `<i>LOGO</i>`}
  <span><b>Legon</b><br>Seventh-day<br>Adventist Church</span></div>`;
const contact = (c, style = '') => `<div class="contact" style="${style}">${[c.handle, c.phone].filter(Boolean).map(esc).join('<s></s>')}</div>`;
const ghost = (t, col, style) => `<div class="ghost" style="color:${col};${style}">${t}</div>`;
const grain = (o = .32) => `<div class="grain" style="opacity:${o}"></div>`;
const dots = (col, style) => `<div class="dots" style="--d:${col};${style}"></div>`;
// Gradient map: turns any photo into shades running from `a` (shadows) through `b` to `c` (highlights)
const duo = (id, ...cols) => { const p = cols.map(h => [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255).toFixed(3)));
  return `<svg width="0" height="0" style="position:absolute"><filter id="${id}" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/><feComponentTransfer>${['R', 'G', 'B'].map((k, i) => `<feFunc${k} type="table" tableValues="${p.map(x => x[i]).join(' ')}"/>`).join('')}</feComponentTransfer></filter></svg>`; };
const archPhoto = (c, id, bg, style, flt = '') => `<div class="arch" style="${style}">
  <svg viewBox="0 0 100 150" preserveAspectRatio="none"><path d="${ARCH}" fill="${bg}"/></svg>
  <div class="archclip"><img src="${c.photo}" style="${flt}"></div></div>`;

export const templates = {
  // ───────────── SABBATH SERVICE ─────────────
  'sabbath-speaker': c => `${duo('m', '#120a33', '#6d5f86', '#fff6e2')}
  <div class="full" style="background:radial-gradient(90% 70% at 72% 40%,#ffd95a 0,#ffb910 45%,#f58a00 100%)"></div>
  ${ghost('SAB<br>BATH', '#e97c00', 'font-size:640px;left:-70px;top:330px;transform:rotate(-14deg) scaleY(1.25);opacity:.30')}
  ${dots('#b95000', 'inset:0;opacity:.20;mask:linear-gradient(200deg,transparent 35%,#000)')}
  ${logo(c, '#1c1250')}<div class="tr" style="color:#1c1250">${esc(c.welcome)}</div>
  <div class="anton" data-w="960" style="left:60px;top:190px;color:#1c1250;--sy:1.32">SABBATH</div>
  <div class="anton" data-w="500" style="left:60px;top:602px;color:#fff;--sy:1.18">SERVICE</div>
  <img class="cut fade" src="${c.photo}" style="right:-95px;bottom:-60px;height:1010px;filter:url(#m) drop-shadow(-22px 18px 34px #7a350088)">
  <div class="full" style="background:linear-gradient(transparent 74%,#d56a00cc 100%)"></div>
  <div class="box" data-fit style="left:60px;top:826px;width:440px;height:196px;color:#1c1250"><small>Theme</small><h2 style="font-size:58px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="tape" style="right:44px;top:1010px;--t:#fff8e8;color:#1c1250"><em>with</em> <b>${esc(c.speaker)}</b></div>
  <div class="bar" style="left:60px;right:60px;bottom:104px;background:#1c1250;color:#fff"><div><b>${esc(c.date)}</b><span>Saturday</span></div><div style="color:#ffc52e"><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div class="grow"><b class="sm">${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:48px;color:#1c1250')}${grain(.34)}`,

  'sabbath-name': c => `
  <div class="full" style="background:#2457e6"></div>
  <div class="anton" data-w="960" style="left:60px;top:186px;color:#fff;--sy:1.32">SABBATH</div>
  <div class="anton" data-w="960" style="left:60px;top:602px;color:#fff;--sy:.9">SERVICE</div>
  <div class="full light" style="background-image:url(assets/window-light-cool.jpg)"></div>
  ${logo(c, '#fff')}<div class="tr" style="color:#fff">${esc(c.welcome)}</div>
  <div class="box" data-fit style="left:60px;top:918px;width:600px;height:172px;color:#fff"><small>Theme</small><h2 style="font-size:60px">${esc(c.theme)}</h2></div>
  <div class="box" data-fit style="left:700px;top:918px;width:320px;height:172px;color:#fff"><small>Speaker</small><h2 style="font-size:42px">${esc(c.speaker)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="bar" style="left:60px;right:60px;bottom:104px;background:#ffc52e;color:#0c1f6e"><div><b>${esc(c.date)}</b><span>Saturday</span></div><div><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div class="grow"><b class="sm">${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:48px;color:#fff')}${grain(.36)}`,

  // ───────────── BIBLE STUDY ─────────────
  'bible-study-name': c => `
  <div class="full" style="background:radial-gradient(75% 60% at 55% 58%,#12915f 0,#07673f 50%,#034029 100%)"></div>
  ${dots('#bdf5d6', 'inset:0;opacity:.13')}
  ${logo(c, '#d9f7e4')}<div class="tr" style="color:#d9f7e4">${esc(c.invite)}</div>
  <div class="shoulders" data-w="850" style="left:150px;top:186px;color:#bdf0cf;--sy:1.18">BIBLE</div>
  <div class="shoulders" data-w="850" style="left:150px;top:618px;color:#fff;--sy:1.0">STUDY</div>
  <div class="side" style="left:62px;top:204px;height:716px;color:#fff"><i>${esc(c.repeat)}</i>&nbsp;<b>${esc(c.day)}</b></div>
  <img class="cut" src="assets/bible-closed.png" style="left:330px;top:612px;height:660px;filter:drop-shadow(-26px 44px 38px #00180fcc) contrast(1.08) brightness(1.12)">
  <div class="round" style="right:52px;top:606px;background:#ffd36b;color:#034029;box-shadow:0 0 0 14px #07633d">${esc(c.time)}</div>
  <div class="full" style="background:linear-gradient(transparent 76%,#034029 89%)"></div>
  <div class="box glass" data-fit style="left:60px;top:930px;width:530px;height:208px"><small>${esc(c.themeLabel || 'Topic')}</small><h2 style="font-size:50px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="trio" style="color:#fff"><div><b>${esc(c.date)}</b><span>${esc(c.repeat)} ${esc(c.day)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div><div><b>${esc(c.speaker)}</b><span>${esc(c.speakerLabel || 'Leading the study')}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:44px;color:#a9dcbf')}${grain(.36)}`,

  'bible-study-speaker': c => `${duo('m', '#04261a', '#5d7a6b', '#f4fff5')}
  <div class="full" style="background:#e9ecea url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  ${ghost('WORD', '#cfd8d2', 'font-size:640px;left:-60px;top:560px;transform:rotate(-9deg) scaleY(1.3);opacity:.75')}
  ${logo(c, '#0a4a30')}
  <div class="shoulders" data-w="560" style="left:60px;top:196px;color:#0a4a30;--sy:1.26">BIBLE</div>
  <div class="shoulders" data-w="560" style="left:60px;top:508px;color:#e2502b;--sy:1.26">STUDY</div>
  ${archPhoto(c, 'm', '#0c7a4d', 'right:60px;top:92px;width:366px;height:700px', 'height:570px;filter:url(#m)')}
  <div class="tape" style="right:36px;top:730px;--t:#ffd36b;color:#04261a;transform:rotate(-3deg)"><b>${esc(c.speaker)}</b></div>
  <img class="cut" src="assets/bible-open.png" style="left:-40px;top:752px;width:660px;filter:drop-shadow(-10px 40px 30px #04261a88) contrast(1.1)">
  <div class="box" data-fit style="right:60px;top:850px;width:350px;height:250px;color:#0a4a30"><small style="color:#e2502b">${esc(c.themeLabel || 'Topic')}</small><h2 style="font-size:50px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="bar" style="left:60px;right:60px;bottom:96px;background:#0a4a30;color:#fff"><div><b>${esc(c.date)}</b><span>${esc(c.repeat)} ${esc(c.day)}</span></div><div style="color:#ffd36b"><b>${esc(c.time)}</b><span>${esc(c.invite)}</span></div><div class="grow"><b class="sm">${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:42px;color:#0a4a30;justify-content:flex-end')}${grain(.34)}`,

  // ───────────── PRAYER MEETING ─────────────
  'prayer-name': c => `${duo('m', '#12062b', '#7a3a6d', '#ffb59a', '#fff1df')}
  <div class="full" style="background:radial-gradient(60% 48% at 74% 52%,#f0643e 0,#a72c63 38%,#451365 72%,#1c0a41 100%)"></div>
  ${logo(c, '#ffe3d3')}<div class="tr" style="color:#ffe3d3">${esc(c.invite)}</div>
  <div class="brush" data-w="930" style="left:66px;top:178px;color:#fff1df;--sy:1.32;transform:rotate(-3deg) scaleY(1.32)">Prayer</div>
  <img class="cut" src="assets/praying-woman.png" style="left:-10px;top:462px;height:1130px;filter:url(#m) drop-shadow(20px 10px 40px #12062b99)">
  <div class="full" style="background:linear-gradient(transparent 62%,#1c0a41ee 88%)"></div>
  <div class="spaced" style="right:62px;top:520px;color:#fff1df">MEETING</div>
  <div class="box right" data-fit style="right:60px;top:640px;width:350px;height:250px;color:#fff"><small style="color:#ffc7a3">Theme</small><h2 style="font-size:52px">${esc(c.theme)}</h2>${when(c.scripture, `<p>${esc(c.scripture)}</p>`)}</div>
  <div class="tape" style="right:44px;top:938px;--t:#fff1df;color:#451365;transform:rotate(3deg)"><em>with</em> <b>${esc(c.speaker)}</b></div>
  <div class="trio" style="color:#fff"><div><b>${esc(c.date)}</b><span>${esc(c.repeat)} ${esc(c.day)}</span></div><div><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:48px;color:#ffc7a3')}${grain(.42)}`,

  'prayer-speaker': c => `${duo('bg', '#1a0838', '#4a1668', '#a13a78', '#f08a63')}${duo('m', '#1a0838', '#8a6a80', '#fff6ea')}
  <div class="full" style="background:#2a0d52"></div>
  <img class="cut" src="assets/praying-woman.png" style="left:-270px;top:30px;height:1560px;filter:url(#bg);opacity:.62">
  <div class="full" style="background:radial-gradient(70% 55% at 82% 30%,#e8593a99,transparent 70%),linear-gradient(transparent 45%,#1a0838 82%)"></div>
  ${logo(c, '#ffe3d3')}
  ${archPhoto(c, 'm', '#ff8a5c', 'right:60px;top:92px;width:400px;height:760px', 'height:620px;filter:url(#m)')}
  <div class="brush" data-w="700" style="left:50px;top:560px;color:#fff1df;transform:rotate(-4deg) scaleY(1.3)">Prayer</div>
  <div class="spaced" style="left:70px;top:856px;color:#ffb48f">MEETING</div>
  <div class="box right" data-fit style="right:60px;top:876px;width:400px;height:110px;color:#fff"><small style="color:#ffb48f">${esc(c.speakerLabel || 'With')}</small><h2 style="font-size:42px">${esc(c.speaker)}</h2></div>
  <div class="box" data-fit style="left:70px;top:962px;width:560px;height:160px;color:#fff"><small style="color:#ffb48f">Theme</small><h2 style="font-size:50px">${esc(c.theme)}</h2></div>
  <div class="trio" style="color:#fff"><div><b>${esc(c.date)}</b><span>${esc(c.repeat)} ${esc(c.day)}</span></div><div><b>${esc(c.time)}</b><span>${esc(c.timeNote)}</span></div><div><b>${esc(c.venue)}</b><span>${esc(c.venueNote)}</span></div></div>
  ${contact(c, 'left:60px;right:60px;bottom:48px;color:#ffc7a3')}${grain(.42)}`,

  // ───────────── SERMON QUOTES ─────────────
  'quote-speaker': c => `${duo('m', '#0b1f33', '#71808c', '#ffffff')}
  <div class="full" style="background:#f1f1ef url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  ${ghost('“', '#dcdedc', 'font-family:QuoteSerif;font-size:1500px;line-height:1;left:380px;top:-60px')}
  ${logo(c, '#0b1f33')}<div class="tr" style="color:#0b1f33">${esc(c.label)}</div>
  <div class="quote" data-fit style="left:60px;top:236px;width:960px;height:480px;color:#0b1f33"><p style="font-size:150px">${esc(c.quote)}</p></div>
  ${archPhoto(c, 'm', '#ff9d1c', 'right:60px;bottom:0;width:430px;height:600px', 'height:660px;filter:url(#m)')}
  <div class="box" data-fit style="left:60px;top:946px;width:480px;height:220px;color:#0b1f33"><h2 style="font-size:50px">${esc(c.speaker)}</h2><p style="font-size:27px">${esc(c.theme)}</p>${when(c.date, `<p style="opacity:.7">${esc(c.date)}</p>`)}</div>
  ${contact(c, 'left:60px;width:470px;bottom:60px;color:#0b1f33;justify-content:flex-start')}${grain(.3)}`,

  'quote-name': c => `
  <div class="full" style="background:#d8502c"></div>
  <div class="quote" data-fit style="left:60px;top:250px;width:940px;height:740px;color:#fff"><p style="font-size:172px">${esc(c.quote)}</p></div>
  <div class="full light" style="background-image:url(assets/window-light-warm.jpg);transform:scaleX(-1)"></div>
  ${logo(c, '#fff')}<div class="tr" style="color:#fff">${esc(c.label)}</div>
  <div class="box" data-fit style="left:60px;top:1050px;width:800px;height:150px;color:#fff"><h2 style="font-size:50px">${esc(c.speaker)}</h2><p style="font-size:27px">${esc(c.theme)}${when(c.date, ` &nbsp;·&nbsp; ${esc(c.date)}`)}</p></div>
  ${contact(c, 'left:60px;right:60px;bottom:60px;color:#fff;justify-content:flex-start')}${grain(.36)}`,
};
