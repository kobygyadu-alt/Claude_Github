// THE SEVENTH COLUMN: a layout system on the Adventist "Creation Grid".
// The page is seven equal columns. Words live in the first six. The seventh is Sabbath: always different, never any text.
// In each design the seventh column carries the idea: a ribbon, a light, a rest, a stillness.
export const COL = 1080 / 7, SEVEN = COL * 6;
export const css = `@font-face{font-family:Tight;src:url(fonts/InterTight.ttf);font-weight:100 900}
@font-face{font-family:Hand;src:url(fonts/ReenieBeanie.ttf)}
.s7{font-family:Tight;letter-spacing:-.012em}
.block{position:absolute}.block>div{position:absolute;left:0;top:0;white-space:nowrap;font:800 200px/1 Tight;letter-spacing:-.035em}
.s7 .big,.s7.big{white-space:nowrap;font-weight:700;font-size:46px;line-height:1.12;letter-spacing:-.018em}
.s7 .sm,.s7.sm{font-weight:500;font-size:30px;line-height:1.3;letter-spacing:0}
.verse{font:500 45px/1.3 Garamond;letter-spacing:-.005em}.verse b{font-weight:800}
.verse span{white-space:nowrap}.verse sup{font:700 24px/0 Tight;margin-right:7px;vertical-align:17px}
.tallinfo{left:72px;top:1266px;width:782px;font-family:Tight;display:grid;grid-template-columns:1.12fr 1fr;gap:24px 36px;color:#16304d}
.tallinfo em{display:block;font-style:normal;font-weight:600;font-size:32px;color:#8a5600;margin-bottom:6px}.tallinfo b{display:block;font-weight:800;font-size:54px;line-height:1.08;letter-spacing:-.03em}.tallinfo span{font-weight:500;font-size:36px;color:#3d5b7a}
.hand{font-family:Hand;white-space:nowrap;line-height:.8}`;
const block = (lines, x, y, w, h, col, gap = .13, extra = '', track = -.035) => `<div class="block" data-block="${w},${h},${gap},${track}" style="left:${x}px;top:${y}px;color:${col};${extra}">${lines.map(l => `<div>${l}</div>`).join('')}</div>`;

export const seventh = ({ info, esc, when, qr, social, lockup, grain, duo, L }) => {
  const lines = c => (c.lines || [c.theme]).map(esc);
  const mark = (tone, style = '') => `<img class="logo" style="${style}" src="assets/logo/legon-sda-primary--${tone}.svg">`;
  const badge = c => c.event === 'prayer' ? L.prayer : undefined;      // the event lettering, top right
  const nb = t => esc(t).replace(/ /g, '&nbsp;');
  const details = (c, tall) => `${tall ? `<div class="tallinfo">${[['Date', c.day, c.date], ['Time', c.time, c.timeNote], ['Venue', c.venue, c.venueNote], ...(c.scene ? (c.speaker ? [[c.speakerLabel, c.speaker, '']] : []) : [['Text', c.scripture, c.speaker]])].map(([l, a, b]) => `<div ${c.scene && l === 'Venue' && !c.speaker ? 'style="grid-column:1/-1"' : ''}><em>${l}</em><b ${c.scene ? 'data-one style="white-space:nowrap"' : ''}>${esc(a)}</b><span>${esc(b)}</span></div>`).join('')}</div>${info(c, { only: true, w: SEVEN - 144, bottom: 254, col: '#2F557F', sub: '#2F557F', line: '#2F557F33' }).replace(esc(c.link || '~'), '')}` : info(c, { w: SEVEN - 144, col: '#16304d', sub: '#3d5b7a', acc: '#8a5600', line: '#2F557F33', right: c.scripture })}`;
  const study = (c, H) => { if (c.scene) return ink2(c, paperPage(c, H)); const tall = H > 1400; return `<style>${css}${tall ? 'body{height:1920px}' : ''}</style>
  <div class="full" style="background:#f4f1ea url(assets/paper.jpg) center/cover;background-blend-mode:multiply"></div>
  <svg class="cut" style="left:0;top:0;filter:drop-shadow(-14px 12px 16px #4a350066)" width="1080" height="${H}"><defs><linearGradient id="rb" x1="0" x2="1"><stop offset="0" stop-color="#d79a1a"/><stop offset=".18" stop-color="#f3bb35"/><stop offset=".62" stop-color="#eeb02a"/><stop offset="1" stop-color="#c98c12"/></linearGradient></defs>
    <path d="M${SEVEN} -10H1090V${H - 230}L${SEVEN + 82} ${H - 320}L${SEVEN} ${H - 230}Z" fill="url(#rb)"/></svg>
  ${mark('denim', tall ? 'top:172px' : '')}${lockup(`left:${SEVEN - 72 - 128}px;top:${tall ? 194 : 54}px;width:128px`, '#2F557F', '#eeb02a')}
  ${block(lines(c), 72, tall ? 440 : 226, SEVEN - 144, tall ? 790 : 760, '#2F557F', .24)}
  ${details(c, tall)}${grain(.16)}`; };
  // The printed page, made in layers: page-scene.py lights it as real paper with a woven ribbon
  const pageBox = tall => tall ? { y: 486, h: 760, foot: 1190 } : { y: 272, h: 742, foot: 1022 };
  // "Begin with the Word": the two big words lock together and the small words sit in the pocket beside the g's tail
  // the gold tab: `tabAt` = [x, y below the headline's top, width], worked out by flyer.py for each headline
  const tab = (c, y, z = 3) => { if (!c.mid) return ''; const [x, dy, w] = c.tabAt || [609, 246, 179];
    return `<div class="cut" style="left:${x}px;top:${y + dy}px;width:${w}px;height:62px;filter:drop-shadow(-4px 5px 4px #5a4a2a66);z-index:${z}"><img src="${c.tab}" style="width:${w}px;height:62px;display:block"><b style="position:absolute;left:22px;top:0;font:800 41px/60px Tight;letter-spacing:-.03em;color:#16304d;white-space:nowrap">${esc(c.mid)}</b></div>`; };
  // place a cut-out by its head: centre x, top of head y, head height. `head` = [centre x, top, height, photo height / width], as fractions
  const place = (c, cx, top, hh, flt, mask = '') => { const [hx, ht, h, ratio] = c.head || [.5, .053, .422, 1100 / 900], ih = hh / h, iw = ih / ratio, y = top - ht * ih, m = v => (v - y).toFixed(0) + 'px';
    return `<img src="${c.photo}" style="position:absolute;left:${cx - hx * iw}px;top:${y}px;width:${iw}px;height:${ih}px;${flt ? `filter:${flt};` : ''}${mask ? `mask:linear-gradient(${mask.replace(/@(\d+)/g, (_, v) => m(+v))});` : ''}">`; };
  const lockedY = tall => tall ? 430 : 212;
  const LOW = 510;                              // headline position when the speaker stands behind it
  const lockedHead = (c, tall) => { const y = lockedY(tall), v = y + (tall ? 550 : 544);
    return `${c.midStyle !== 'italic' ? tab(c, y)
      : `<div class="cut" style="left:606px;top:${y + 243}px;font:400 66px/1 QuoteItalic;letter-spacing:-.018em;color:#a05c08;mix-blend-mode:multiply;white-space:nowrap">${esc(c.mid)}</div>`}
  <div class="cut" data-fit style="left:72px;top:${v}px;width:790px;height:${tall ? 250 : 236}px;color:#16304d"><p style="font:500 ${tall ? 56 : 53}px/1.16 Garamond;letter-spacing:-.014em">${esc(c.opening)}</p><div style="margin-top:${tall ? 17 : 18}px;font:600 ${tall ? 34 : 29}px/1 Tight;color:#8a5600">${esc(c.study)}</div></div>`; };
  const speakerCss = `.nm{font:800 52px/1.04 Tight;letter-spacing:-.035em;color:#16304d}.lb{font:600 28px/1 Tight;color:#8a5600;margin-bottom:12px}.vs{font:500 44px/1.16 Garamond;letter-spacing:-.014em;color:#16304d}.rf{font:600 27px/1.25 Tight;color:#8a5600}.cr{font:500 19px/1 Tight;color:#5d6b7b;white-space:nowrap}`;
  const ribbonTop = (c, H) => `<img class="cut" src="${c.ribbon}" style="left:0;top:0;width:1080px;height:${H}px;${c.event === 'prayer' ? '' : 'filter:drop-shadow(-7px 7px 6px #3a2c1077);'}z-index:4">`;
  // Four ways to show the speaker on the lit page
  const speakPage = (c, tall) => { const soft = c.fade === 'early'; const NAT = c.photoTone === 'original' ? 'opacity(1)' : 'contrast(1.06) saturate(1.05)'; const L4 = { 
    behind: `${when(c.wash, place(c, 541, 162, 245, 'brightness(0) invert(.935) sepia(.14)', soft ? '#000 @560,transparent @735' : '#000 @563,transparent @812'))}${place(c, 541, 162, 245, NAT, soft ? '#000 @515,#0009 @600,transparent @725' : '#000 @505,#000b @596,transparent @779')}
      <img class="cut" src="${c.letters}" style="left:0;top:${LOW - 212}px;width:1080px"><div class="cut" style="left:72px;top:${c.credit ? 250 : 268}px;width:346px;white-space:nowrap"><div class="lb">${esc(c.speakerLabel)}</div><div class="nm" data-one style="font-size:49px">${halves(c.speaker)}</div><div class="rf" style="margin-top:20px">${esc(c.scripture)}</div></div>${tab(c, LOW)}${when(c.credit, `<div class="cut cr" style="left:72px;top:462px">${esc(c.credit)}</div>`)}`,
    tucked: `${tab(c, 212)}<div class="cut" style="left:592px;top:738px;width:384px;height:276px;background:#fdfcf8;transform:rotate(-3.2deg);box-shadow:-10px 14px 22px #3a2c1055,0 0 2px #0003;z-index:2"><div style="position:absolute;left:14px;top:14px;width:356px;height:222px;overflow:hidden;background:linear-gradient(120deg,#9db4cc,#d5dfe8)">${place(c, 124, 19, 159, NAT)}</div>${when(c.credit, `<span class="cr" style="position:absolute;left:16px;bottom:12px">${esc(c.credit)}</span>`)}</div>
      <div class="cut" style="left:72px;top:744px;width:490px"><div class="lb">${esc(c.speakerLabel)}</div><div class="nm" data-one style="font-size:58px;white-space:nowrap">${halves(c.speaker)}</div><div class="rf" style="margin-top:24px">${esc(c.scripture)}</div><div class="vs" data-one style="margin-top:7px;font-size:36px;white-space:nowrap">${esc(c.snippet)}</div></div>`,
    panel: `<div class="cut" style="left:72px;top:738px;width:782px;height:280px;background:#385782 url(assets/paper.jpg) center/1080px;background-blend-mode:multiply;border-radius:4px"></div>${tab(c, 212)}
      <div class="cut" style="left:72px;top:600px;width:782px;height:418px;overflow:hidden;z-index:2">${place(c, 526 + (c.panelShift?.[0] || 0), 114 + (c.panelShift?.[1] || 0), 167, NAT + ' drop-shadow(-10px 8px 14px #0c1c2e88)')}</div>
      <div class="cut" style="left:108px;top:${c.credit ? 768 : 784}px;width:430px;z-index:2"><div class="lb" style="color:#ffd98a">${esc(c.speakerLabel)}</div><div class="nm" data-one style="color:#fff;white-space:nowrap;width:372px">${halves(c.speaker)}</div><div class="rf" style="margin-top:22px;color:#fff">${esc(c.scripture)}</div></div>${when(c.credit, `<div class="cut cr" style="left:108px;top:984px;color:#d5e2ef;z-index:2">${esc(c.credit)}</div>`)}`,
    byline: `${tab(c, 212)}<div class="cut" data-fit style="left:72px;top:730px;width:790px;height:174px"><p class="vs" style="font-size:39px;line-height:1.13">${esc(c.opening)}</p><div class="rf" style="margin-top:5px">${esc(c.study)}</div></div>
      <div class="cut" style="left:72px;top:920px;width:782px;display:flex;align-items:center;gap:22px"><div style="width:112px;height:112px;border-radius:50%;overflow:hidden;background:#eeb02a;position:relative;flex:none">${place(c, 56, 12, 66, NAT)}</div><div style="width:640px"><div class="lb" style="margin-bottom:8px">${esc(c.speakerLabel)}</div><div class="nm" data-one style="font-size:42px;white-space:nowrap">${esc(c.speaker)}</div></div></div>${when(c.credit, `<div class="cut cr" style="right:226px;top:944px">${esc(c.credit)}</div>`)}` };
    const H = tall ? 1920 : 1350;
    return `<style>${css}${speakerCss}.lay>*{position:absolute}${tall ? 'body{height:1920px}' : ''}</style><img class="cut" src="${c.scene}" style="left:0;top:0;width:1080px;height:${H}px">${wash(c, H)}
  ${mark('denim', tall ? 'top:172px' : '')}${lockup(`left:${SEVEN - 72 - 128}px;top:${tall ? 194 : 54}px;width:128px`, '#2F557F', '#dd9a17', badge(c))}<div class="lay" style="left:0;top:${tall ? 190 : 0}px;width:1080px">${(tall || c.wash) && c.layout !== 'behind' ? `<img class="cut" src="${c.letters}" style="left:0;top:0;width:1080px">` : ''}${L4[c.layout]}</div>${c.layout === 'byline' && !c.wash ? '' : ribbonTop(c, H)}${details(tall ? { ...c, speaker: '' } : c, tall)}`; };
  // Two or three speakers. `head` = [centre x, top, height] of the head as fractions of the photo, so every face comes out the same size
  const face = (p, W, headH, gap, extra = '') => { const [cx, top, h, ratio] = p.head || [.5, .053, .422, 1100 / 900], ih = headH / h, iw = ih / ratio;
    return `<img src="${p.photo || 'assets/speaker-placeholder.svg'}" style="position:absolute;width:${iw}px;height:${ih}px;left:${W / 2 - cx * iw}px;top:${gap - top * ih}px;${extra}">`; };
  // break a name into two lines of near-equal length; short names on wide cards stay on one line
  const halves = n => { const w = n.split(' '); let best = 1, d = 1e9; for (let k = 1; k < w.length; k++) { const v = Math.abs(w.slice(0, k).join(' ').length - w.slice(k).join(' ').length); if (v < d) { d = v; best = k; } } return w.length < 2 ? esc(n) : esc(w.slice(0, best).join(' ')) + '<br>' + esc(w.slice(best).join(' ')); };
  const wraps = (c, max) => c.speakers.some(p => p.name.length > max);
  const group = { 
    prints: c => { const n = c.speakers.length, three = n > 2, W = three ? 294 : 448, H = 256, split = three || wraps(c, 26), cap = split ? 98 : 74, step = three ? 303 : 456, tilt = [-1.5, 1.1, -1.7];
      return c.speakers.map((p, i) => `<div class="cut" style="left:${62 + i * step}px;top:${726 + (i % 2) * 3}px;width:${W}px;height:${H}px;background:#fdfcf8;transform:rotate(${tilt[i]}deg);box-shadow:-8px 11px 18px #3a2c104d,0 0 2px #0003;z-index:${n - i + 1}"><div style="position:absolute;left:12px;top:12px;width:${W - 24}px;height:${H - cap - 12}px;overflow:hidden;background:${['linear-gradient(120deg,#9db4cc,#d5dfe8)', 'linear-gradient(120deg,#e9c46a,#f6e3b4)', 'linear-gradient(120deg,#8fa9c4,#c9d6e2)'][i]}">${face(p, W - 24 - (i === n - 1 ? 24 : 0), split ? 110 : 124, 13, 'filter:contrast(1.05) saturate(1.04);')}</div>
      <div style="position:absolute;left:16px;right:${i === n - 1 ? 40 : 14}px;top:${H - cap + 9}px;color:#16304d"><div style="font:600 22px/1 Tight;color:#8a5600;margin-bottom:5px">${esc(p.role)}</div><div data-one style="font:800 ${split ? 27 : 31}px/1.06 Tight;letter-spacing:-.03em;white-space:nowrap">${split ? halves(p.name) : esc(p.name)}</div></div></div>`).join(''); },
    cards: c => { const n = c.speakers.length, three = n > 2, g = 12, W = (782 - g * (n - 1)) / n, H = 256, split = three || wraps(c, 25), cap = split ? 106 : 80, bg = ['#eeb02a', '#9fbad6', '#d9cdb4'];
      return c.speakers.map((p, i) => `<div class="cut" style="left:${72 + i * (W + g)}px;top:728px;width:${W}px;height:${H}px;border-radius:6px;overflow:hidden;background:${bg[i]};z-index:2">${face(p, W, split ? 114 : 130, split ? 14 : 18, 'filter:url(#ink) contrast(1.05);')}<div style="position:absolute;left:0;right:0;bottom:0;height:${cap}px;background:#24466f;color:#fff;box-sizing:border-box;padding:12px 16px 0"><div style="font:600 22px/1 Tight;color:#ffd98a;margin-bottom:6px">${esc(p.role)}</div><div data-one style="font:800 ${split ? 28 : 31}px/1.08 Tight;letter-spacing:-.03em;white-space:nowrap">${split ? halves(p.name) : esc(p.name)}</div></div></div>`).join(''); } };
  const panelPage = (c0, tall) => { const c = { ...c0, partner: c0.partner || '' }, H = tall ? 1920 : 1350;
    return `<style>${css}.lay>*{position:absolute}${tall ? 'body{height:1920px}' : ''}</style>${duo('ink', '#0b1a2b', '#4a5a6b', '#b3bcc4', '#fffdf6')}<img class="cut" src="${c.scene}" style="left:0;top:0;width:1080px;height:${H}px">${wash(c, H)}
  ${mark('denim', tall ? 'top:172px' : '')}${lockup(`left:${SEVEN - 72 - 128}px;top:${tall ? 194 : 54}px;width:128px`, '#2F557F', '#dd9a17', badge(c))}${when(c.partner, `<div class="cut" style="left:462px;top:${(tall ? 203 : 63) - (c.partner?.length > 18 ? 8 : 0)}px;border-left:2px solid #2F557F55;padding-left:20px;color:#2F557F;font:500 23px/1.16 Tight;width:214px"><span style="color:#8a5600;font-weight:600;font-size:21px">Jointly with</span><div data-one style="white-space:nowrap">${c.partner.length > 18 ? halves(c.partner) : esc(c.partner)}</div></div>`)}
  <div class="lay" style="left:0;top:${tall ? 190 : 0}px;width:1080px"><img class="cut" src="${c.letters}" style="left:0;top:0;width:1080px">${tab(c, 212)}${group[c.layout](c)}<div style="left:72px;top:${c.layout === 'prints' ? 1001 : 999}px;font:600 28px/1 Tight;color:#8a5600;white-space:nowrap">${esc(c.scripture)}</div></div>${ribbonTop(c, H)}${details(c, tall)}`; };
  // small text is darkened when it sits on a wash, to keep it easy to read
  const ink2 = (c, html) => c.wash ? html.replaceAll('#8a5600', '#6b4200').replaceAll('#3d5b7a', '#2b4765').replaceAll('#2F557F33', '#2F557F66') : html;
  // a soft texture over the paper: 'light' or 'waves' (drawn by wash.py). It sits under the ribbon, photo and lettering
  const wash = (c, H) => when(c.wash, `<img class="cut" src="assets/wash/${c.wash}${H > 1400 ? '-status' : ''}.jpg" style="left:0;top:0;width:1080px;height:${H}px;mix-blend-mode:multiply;opacity:${c.washStrength || .25}">`);
  const inkLayer = (c, tall) => `<style>${css}${tall ? 'body{height:1920px}' : ''}</style><div class="full" style="background:#fff"></div>${block(lines(c), 72, c.mid ? (c.low ? LOW : lockedY(tall)) : pageBox(tall).y, SEVEN - 144, pageBox(tall).h, '#000', c.mid ? .16 : '.30/.17', '', '-.024,-.035,rd:.012')}`;
  const textLayer = (c, tall) => { const b = pageBox(tall), top = tall ? 452 : 250; return `<style>${css}${tall ? 'body{height:1920px}' : ''}</style><div class="full" style="background:#fff"></div>
  <div class="cut" lang="en" style="left:72px;top:${top}px;width:${SEVEN - 144}px;height:${b.foot - top}px;overflow:hidden;column-count:2;column-gap:44px;column-rule:2px solid #000;column-fill:auto;font:500 25.5px/1.29 Garamond;color:#000;text-align:justify;hyphens:auto">${c.passage}</div>`; };
  const paperPage = (c, H) => { const tall = H > 1400; return `<style>${css}${tall ? 'body{height:1920px}' : ''}</style>
  <img class="cut" src="${c.scene}" style="left:0;top:0;width:1080px;height:${H}px">${wash(c, H)}${when(c.wash, `<img class="cut" src="${c.letters}" style="left:0;top:${tall ? 218 : 0}px;width:1080px">${ribbonTop(c, H)}`)}
  ${mark('denim', tall ? 'top:172px' : '')}${lockup(`left:${SEVEN - 72 - 128}px;top:${tall ? 194 : 54}px;width:128px`, '#2F557F', '#dd9a17', badge(c))}
  ${c.mid || (c.wash && c.letters) ? lockedHead(c, tall) : `<div class="cut" style="left:72px;top:${tall ? 386 : 194}px;width:${SEVEN - 144}px;display:flex;align-items:baseline;justify-content:space-between;font:500 47px/1 Garamond;letter-spacing:-.012em;color:#16304d;white-space:nowrap"><span>${esc(c.opening)}</span><span style="font:600 28px/1 Tight;letter-spacing:0;color:#8a5600">${esc(c.scripture)}</span></div>`}
  ${details(c, tall)}`; };
  return {
    // A dark photograph fills the page: headline to the right of the light, speaker lower left, the picture's subject lower right
    'night-page': c => `<style>${css}</style><img class="cut" src="${c.scene}" style="left:0;top:0;width:1080px;height:1350px">
  <div class="full" style="background:linear-gradient(#0b0705a8,#0b070566 150px,transparent 250px),linear-gradient(transparent 930px,#0d0806d9 1050px,#0d0806f2 1200px)"></div>
  <div class="full" style="background:radial-gradient(560px 420px at 690px 430px,#0d080699,transparent)"></div>
  ${mark('white')}${lockup('left:880px;top:54px;width:128px', '#fff', '#f3b83a', badge(c))}
  ${block(lines(c), 330, 218, 678, 480, '#fdf5e6', '.16', '', '-.024,-.035,rd:.012,ra:.022')}${tab(c, 218)}
  <div class="cut" style="left:0;top:560px;width:560px;height:500px">${place({ ...c }, 178, 104, 136, '', '#000 @330,transparent @478')}</div>
  <div class="cut" style="left:372px;top:716px;width:300px;color:#fff"><div style="font:600 27px/1 Tight;color:#ffd98a;margin-bottom:11px">${esc(c.speakerLabel)}</div><div style="font:800 43px/1.05 Tight;letter-spacing:-.03em;white-space:nowrap">${halves(c.speaker)}</div><div style="font:600 26px/1 Tight;color:#ffd98a;margin-top:17px">${esc(c.scripture)}</div></div>
  ${info(c, { w: 936, col: '#fff', sub: '#eadfce', acc: '#ffd98a', line: '#ffffff4d', right: c.scripture })}`,
    'panel-page': c => ink2(c, panelPage(c)), 'status-panel-page': c => ink2(c, panelPage(c, true)),
    'headline-layer': c => `<style>${css}.block>div{mix-blend-mode:multiply}.block>div:nth-child(1){color:#0ff}.block>div:nth-child(2){color:#f0f}.block>div:nth-child(3){color:#ff0}</style><div class="full" style="background:#fff"></div>${block(lines(c), 72, 212, SEVEN - 144, c.high || 506, '#000', c.gaps, '', '-.024,-.035,rd:.012,ra:.022')}`,
    'speaker-page': c => ink2(c, speakPage(c)), 'status-speaker-page': c => ink2(c, speakPage(c, true)),
    'layer-ink': c => inkLayer(c), 'layer-text': c => textLayer(c), 'status-layer-ink': c => inkLayer(c, true), 'status-layer-text': c => textLayer(c, true),
    // Bible Study: the poster is a page of Scripture; the details are its verses; the seventh column is the marker ribbon
    'seven-study': c => study(c, 1350),
    'status-seven-study': c => study(c, 1920),

    // Prayer: Emmanu-el. In Hebrew "immanu" is "with us" and "El" is "God"; the l is the candle that lights the page
    'seven-emmanuel': c => `<style>${css}</style>
  <div class="full" style="background:#2b1144"></div>
  <div class="full" style="background:radial-gradient(520px 620px at 505px 640px,#c98a4a 0,#8a4a86aa 26%,#58308366 55%,transparent 78%)"></div>
  <div class="full" style="left:${SEVEN}px;background:#6d3f97"></div>
  <div class="full" style="left:${SEVEN}px;background:radial-gradient(260px 560px at 0 610px,#fff0c0 0,#ffd98a 30%,#d9905fcc 58%,transparent)"></div>${grain(.34)}
  ${mark('white')}${lockup(`left:${SEVEN - 72 - 138}px;top:52px;width:138px`, '#fff', '#ffd98a', L.service)}
  ${block(['Emmanu'], 72, 252, SEVEN - 144, 240, '#fff')}
  ${block(['e'], 72, 652, 345, 420, '#ffd98a')}
  <div class="cut" style="left:446px;top:628px;width:136px;height:384px;border-radius:14px 14px 4px 4px;background:linear-gradient(#fff6da 0,#ffe3a3 12%,#ffd98a 45%,#eebf66 100%)"></div>
  <div class="cut" style="left:446px;top:614px;width:136px;height:32px;border-radius:50%;background:radial-gradient(#fffdf2,#ffe9b4)"></div>
  <div class="cut" style="left:374px;top:402px;width:280px;height:340px;background:radial-gradient(#ffcf6b88,transparent 66%)"></div>
  <svg class="cut" style="left:454px;top:480px" width="120" height="160" viewBox="0 0 120 160"><defs><radialGradient id="fl" cx=".5" cy=".72" r=".7"><stop offset="0" stop-color="#fffef4"/><stop offset=".42" stop-color="#ffe58c"/><stop offset=".8" stop-color="#ffae35"/><stop offset="1" stop-color="#f28a1c"/></radialGradient></defs><path d="M60 128V152" stroke="#4a2a12" stroke-width="6" stroke-linecap="round"/><path d="M64 4C74 40 96 62 94 94 92 122 78 134 60 134S28 122 28 96C28 66 58 50 64 4Z" fill="url(#fl)"/></svg>
  <svg class="cut" style="left:0;top:0" width="1080" height="1350" fill="none" stroke="#ffd98a" stroke-width="5" stroke-linecap="round"><path d="M80 446C230 458 420 455 640 449 730 446 800 445 858 439"/><path d="M790 470C788 498 780 520 764 540M764 540l22-7M764 540l3-23"/><path d="M662 782C644 768 628 762 606 764M606 764l21-13M606 764l17 16"/></svg>
  <div class="hand" style="left:634px;top:560px;font-size:112px;word-spacing:-.32em;color:#ffd98a">with us</div>
  <div class="hand" style="left:674px;top:746px;font-size:116px;color:#ffd98a">God</div>
  ${when(c.speaker, `<div class="s7" style="left:634px;top:882px;width:236px;color:#fff"><div class="sm" style="color:#ffd98a">${esc(c.speakerLabel)}</div><div class="big" style="white-space:normal;font-size:42px">${esc(c.speaker)}</div></div>`)}
  ${info(c, { w: SEVEN - 144, sub: '#e0cff0', line: '#ffffff33', right: c.scripture })}${grain(.08)}`,

    // Sabbath: six working days stand as pillars; the seventh is left open, full of light
    'seven-sabbath': c => `<style>${css}</style>${duo('ink', '#05080d', '#3f4a57', '#98a4b1', '#e3e8ee')}
  <div class="full" style="background:#dfe8f1"></div>
  ${[0, 1, 2, 3, 4, 5].map(i => `<div class="cut" style="left:${i * COL}px;top:0;width:${COL + 1}px;height:1350px;background:linear-gradient(90deg,#ffffff1f,transparent 14%,transparent 84%,#0c1c2e55),linear-gradient(${['#1d3a5a', '#234569', '#2a4f77', '#2f5782', '#355f8c', '#3b6795'][i]},${['#0f2238', '#142b46', '#193453', '#1f3e61', '#26496f', '#2e557f'][i]})"></div>`).join('')}
  <div class="full" style="left:${SEVEN}px;background:linear-gradient(#fff,#ffe9b0 42%,#f3bb35)"></div>
  <div class="full" style="background:radial-gradient(560px 900px at ${SEVEN + 40}px 620px,#ffe6a455,transparent)"></div>${grain(.3)}
  ${mark('white')}
  ${block(lines(c), 72, 208, SEVEN - 144, 400, '#fff')}
  <div class="s7" style="left:74px;top:640px;width:400px;color:#fff"><div class="big">${esc(c.hook)}</div><div class="sm" style="color:#cfdeec">${esc(c.scripture)}</div></div>
  <div class="cut" style="left:0;top:0;width:${SEVEN}px;height:1026px;overflow:hidden"><img class="cut" src="${c.photo}" style="position:absolute;left:716px;transform:translateX(-50%);bottom:-354px;height:740px;filter:url(#ink) drop-shadow(-16px 14px 26px #081626aa)"></div>
  <div class="cut" style="left:0;top:1026px;width:${SEVEN}px;height:324px;background:#10253d"></div>
  <div class="s7" data-fit style="left:74px;top:796px;width:330px;height:172px;color:#fff"><div class="sm" style="color:#f3c34c">${esc(c.speakerLabel)}</div><h2 style="font-weight:700;font-size:46px;line-height:1.12;letter-spacing:-.018em;text-wrap:balance">${esc(c.speaker)}</h2></div>
  ${info(c, { w: SEVEN - 144, line: '#ffffff33', acc: '#f3c34c', right: 'Everyone is welcome' })}${grain(.1)}`,

    // Quote: the waves settle until, in the seventh column, they are still
    'seven-still': c => { let p = ''; const N = 46;
      for (let i = 0; i < N; i++) { const y0 = -10 + i * 30.5; let d = '';
        for (let x = -10; x <= 1090; x += 10) { const t = Math.max(0, 1 - x / SEVEN), a = Math.pow(t, 1.25) * 104; d += `${d ? 'L' : 'M'}${x} ${(y0 + a * (Math.sin(x / 92 + i * .33) * .62 + Math.sin(x / 41 - i * .21) * .3 + Math.sin(x / 210 + i * .11) * .5)).toFixed(1)}`; }
        p += `<path d="${d}"/>`; }
      return `<style>${css}</style>
  <div class="full" style="background:#2F557F"></div><div class="full" style="background:radial-gradient(70% 60% at 30% 45%,#1c3a5c,transparent)"></div>
  <svg class="cut" style="left:0;top:0;mask:linear-gradient(#000,#000),radial-gradient(340px 130px at 240px 100px,#000 70%,transparent),radial-gradient(330px 60px at 210px 1286px,#000 65%,transparent),radial-gradient(560px 105px at 460px 1082px,#000 72%,transparent),radial-gradient(500px 190px at 463px 446px,#000 72%,transparent);mask-composite:exclude,add,add,add" width="1080" height="1350" fill="none" stroke="#a9c8e6" stroke-opacity=".5" stroke-width="2.4">${p}</svg>
  <div class="full" style="left:${SEVEN}px;background:#f4f1ea"></div>
  <svg class="cut" style="left:0;top:0;clip-path:inset(0 0 0 ${SEVEN}px)" width="1080" height="1350" fill="none" stroke="#2F557F" stroke-opacity=".5" stroke-width="2.4">${p}</svg>${grain(.26)}
  ${mark('white')}
  ${block(lines(c), 72, 330, SEVEN - 144, 640, '#fff', .13)}
  <div class="s7" style="left:74px;top:1000px;width:790px;color:#fff"><div class="big" style="font-size:71px;letter-spacing:-.035em">${esc(c.quote)}</div><div class="sm" style="margin-top:20px;color:#ffd98a;font-weight:700">${esc(c.speaker)}</div></div>
  ${info(c, { only: true, w: SEVEN - 144, line: '#ffffff40' })}${grain(.08)}`; },
  };
};
