// THE PEN: one bold line of type, one real subject, and one handwritten mark that makes the point.
export const css = `@font-face{font-family:Hand;src:url(fonts/ReenieBeanie.ttf)}@font-face{font-family:Tight;src:url(fonts/InterTight.ttf);font-weight:100 900}
.p{font-family:Tight}.h{font-weight:800;letter-spacing:-.035em;line-height:.93;white-space:nowrap}
.p .big{font-weight:700;font-size:44px;line-height:1.14;letter-spacing:-.018em}.p .sm,.p.sm{font-weight:500;font-size:30px;line-height:1.32}
.hand{font-family:Hand;-webkit-text-stroke:.014em currentColor;white-space:nowrap;line-height:.72;word-spacing:-.25em}.ink{fill:none;stroke-linecap:round;stroke-linejoin:round}`;
export const pen = ({ esc, when, qr, social, grain, duo, lockup, L }) => {
  const mark = tone => `<img class="logo" src="assets/logo/legon-sda-primary--${tone}.svg">`;
  const foot = (c, col, sub) => `<div class="p" style="left:72px;right:72px;bottom:112px;color:${col};display:flex;gap:56px;align-items:flex-end"><div><div class="big">${esc(c.day)}, ${esc(c.time)}</div><div class="sm" style="color:${sub}">${esc(c.date)}</div></div><div><div class="big">${esc(c.venue)}</div><div class="sm" style="color:${sub}">${esc(c.venueNote)}</div></div>${qr(c, 'margin-left:auto;width:150px;height:150px;margin-bottom:-60px')}</div>${social(c, `left:64px;right:auto;bottom:40px;color:${col}`)}`;
  const inkSvg = (col, w, body) => `<svg class="cut ink" style="left:0;top:0;z-index:4" width="1080" height="1350" stroke="${col}" stroke-width="${w}">${body}</svg>`;
  return {
    // "Where does your year begin?" The answer is an arrow to the Bible
    'pen-study': c => `<style>${css}</style>${duo('ink', '#07101a', '#3f4a57', '#aab5c1', '#ffffff')}${duo('shirt', '#17324f', '#2F557F', '#7fa3c8', '#c4d6e8')}
  <div class="full" style="background:#f3f1ec"></div>${grain(.12)}
  <img class="cut" src="assets/stock/bible-body.png" style="left:150px;top:482px;width:1010px;filter:url(#shirt);mask:linear-gradient(transparent 21%,#000 36%)">
  <img class="cut" src="assets/stock/bible-hands.png" style="left:150px;top:482px;width:1010px;filter:url(#ink) drop-shadow(-8px 14px 20px #0c1c2e66)">
  <div class="cut" style="left:0;right:0;bottom:0;height:252px;background:#2F557F"></div>
  ${mark('denim')}${lockup('right:72px;top:54px;width:128px', '#2F557F', '#e0541f')}
  <div class="p h" style="left:68px;top:200px;font-size:124px;color:#16304d">Where does<br>your year begin?</div>
  ${inkSvg('#e0541f', 9, '<path d="M250 676C276 722 330 748 420 748"/><path d="M420 748L386 722M420 748L388 776"/>')}
  <div class="hand" style="left:86px;top:524px;font-size:236px;color:#e0541f;transform:rotate(-6deg);z-index:4">here</div>
  <div class="p sm" style="left:72px;top:850px;width:230px;color:#16304d;z-index:4"><b style="font-weight:800;font-size:38px;line-height:1.1;display:block;margin-bottom:6px">${esc(c.theme)}</b>${esc(c.scripture)}</div>
  ${foot(c, '#fff', '#c9dbed')}${grain(.08)}`,

    // "God is far away" struck out by hand: "with us"
    'pen-emmanuel': c => `<style>${css}</style>${duo('ink', '#150624', '#5d4a70', '#c3b4d2', '#ffffff')}
  <div class="full" style="background:#4b2380"></div><div class="full" style="background:radial-gradient(620px 520px at 700px 900px,#8450bd,transparent)"></div>${grain(.3)}
  <img class="cut" src="assets/stock/praying-hands.png" style="left:470px;top:760px;width:760px;filter:url(#ink) contrast(1.05) drop-shadow(-12px 14px 26px #1d083a99)">
  <div class="full" style="background:linear-gradient(transparent 70%,#32135c 84%)"></div>
  ${mark('white')}${lockup('right:72px;top:52px;width:138px', '#fff', '#ffcf5a', L.service)}
  <div class="p h" style="left:66px;top:204px;font-size:196px;color:#fff">God is</div>
  <div class="p h" style="left:66px;top:392px;font-size:196px;color:#8d63ba">far away</div>
  ${inkSvg('#ffcf5a', 15, '<path d="M52 502C210 474 420 492 610 478 700 470 768 470 806 462"/><path d="M806 462C620 520 330 512 74 548"/>')}
  <div class="hand" style="left:70px;top:634px;font-size:345px;color:#ffcf5a;transform:rotate(-5deg);z-index:4">with us</div>
  <div class="p" style="left:72px;top:924px;color:#fff"><div class="big">${esc(c.theme)}</div><div class="sm" style="color:#dccbf0">${esc(c.scripture)}</div>${when(c.speaker, `<div class="sm" style="margin-top:22px;color:#dccbf0">${esc(c.speakerLabel)}</div><div class="big">${esc(c.speaker)}</div>`)}</div>
  ${foot(c, '#fff', '#dccbf0')}${grain(.08)}`,

    // The week as a to-do list: six ticked off, the seventh circled
    'pen-sabbath': c => { const D = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], y = i => 232 + i * 82;
      return `<style>${css}</style>${duo('ink', '#05080d', '#3f4a57', '#98a4b1', '#e9edf2')}
  <div class="full" style="background:#2F557F"></div><div class="full" style="background:radial-gradient(560px 620px at 780px 760px,#5583b3,transparent)"></div>${grain(.3)}
  <img class="cut" src="${c.photo}" style="left:800px;transform:translateX(-50%);bottom:-40px;height:745px;filter:url(#ink) drop-shadow(-14px 14px 26px #0c1c2e99)">
  <div class="full" style="background:linear-gradient(transparent 76%,#1b3553 91%)"></div>
  ${mark('white')}
  <div class="p h" style="left:70px;top:0;font-size:84px;color:#c4d8ea">${D.map((d, i) => `<div style="position:absolute;top:${y(i)}px">${d}</div>`).join('')}</div>
  ${inkSvg('#ffc93f', 9, D.map((d, i) => { const x = 512 + (i % 3) * 7, t = y(i) + 50 - (i % 2) * 5; return `<path d="M${x} ${t}C${x + 8} ${t + 8} ${x + 14} ${t + 18} ${x + 20} ${t + 28}C${x + 32} ${t - 2} ${x + 48} ${t - 22} ${x + 72} ${t - 38}"/>`; }).join('') + '<path d="M210 746C74 744 30 800 44 854 64 926 262 940 430 920 590 900 640 838 588 782 528 726 318 722 150 762M592 772C634 744 652 690 648 622M648 622L624 652M648 622L672 648"/>')}
  <div class="p h" style="left:88px;top:772px;font-size:128px;color:#fff;z-index:4">Sabbath</div>
  <div class="hand" style="left:640px;top:352px;font-size:290px;color:#ffc93f;transform:rotate(-7deg);z-index:4">rest</div>
  <div class="p" style="left:72px;top:968px;color:#fff"><div class="sm" style="color:#cfe0f0">${esc(c.speakerLabel)}</div><div class="big">${esc(c.speaker).replace(/^(\S+ \S+) /, '$1<br>')}</div></div>
  ${foot(c, '#fff', '#cfe0f0')}${grain(.08)}`; },

    // A tangle that becomes one calm line
    'pen-still': c => { let d = '', px, py; const n = 6200;
      for (let i = 0; i <= n; i++) { const t = i / n, r = 225 * Math.pow(1 - t, .7), a = i * .0252; px = 350 + Math.cos(a) * r * (1 + .3 * Math.sin(i * .0061)) + 60 * Math.sin(i * .0027) * (1 - t); py = 440 + Math.sin(a * 1.07) * r * .8 * (1 + .26 * Math.cos(i * .0092)) + t * 200; d += `${i ? 'L' : 'M'}${px.toFixed(1)} ${py.toFixed(1)}`; }
      d += `C${px + 40} ${py + 6} ${px + 70} 752 ${px + 190} 756S880 760 1100 758`;
      return `<style>${css}</style><div class="full" style="background:#f3f1ec"></div>
  <svg class="cut ink" style="left:0;top:0" width="1080" height="1350" stroke="#2F557F" stroke-width="5"><path d="${d}"/></svg>
  ${mark('denim')}
  <div class="p h" style="left:64px;top:812px;font-size:228px;color:#16304d">Be still,</div>
  <div class="p" style="left:74px;top:1056px;color:#16304d"><div class="big" style="font-size:62px;letter-spacing:-.03em">${esc(c.quote)}</div><div class="sm" style="margin-top:12px;color:#c2460f;font-weight:700">${esc(c.speaker)}</div></div>
  ${social(c, 'left:64px;right:auto;bottom:44px;color:#2F557F')}${grain(.12)}`; },
  };
};
