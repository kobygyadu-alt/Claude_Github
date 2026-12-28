// THE DETAILS SECTION, shared by every current design.
// Row 1: date | time | venue (with its QR code beside it). Each has a small label, a bold line and a light line.
// Row 2: social handles on the left; the link or scripture on the right.
// kind: 'rule' (hairline dividers), 'pill' (labels in capsules), 'floating' (a card)
export const infoCss = `
.info{position:absolute;font-family:Tight;z-index:6;color:var(--c)}
.info .row{display:grid;column-gap:var(--p);height:150px}
.info .cell{display:flex;flex-direction:column;min-width:0;overflow:hidden}
.info .cell+.cell{border-left:2px solid var(--l);padding-left:var(--p)}
.info .cell em{font-style:normal;font-weight:600;font-size:26px;line-height:1;letter-spacing:0;color:var(--a);margin:2px 0 var(--m,34px)}
.info .cell b{display:block;font-weight:800;font-size:var(--f);line-height:1.08;letter-spacing:-.025em;white-space:nowrap}
.info .wraps b{white-space:normal;text-wrap:balance}.info .wraps{--m:9px}
.info .cell span{display:block;font-weight:500;font-size:var(--g);line-height:1.2;color:var(--s);margin-top:5px;text-wrap:balance}
.info .code{width:150px;height:150px;background:#fff;border-radius:14px;padding:10px;box-sizing:border-box}
.info .code img{display:block;width:100%;height:100%}
.info .base{display:flex;align-items:center;justify-content:space-between;margin-top:26px;padding-top:22px;border-top:2px solid var(--l);height:36px;box-sizing:content-box;font-weight:600;font-size:27px;letter-spacing:0}
.info .base.alone{margin-top:0}
.info .base .social{position:static;color:inherit;gap:3px;justify-content:flex-start;margin-left:-11px}
.info .base .social svg{width:36px;height:36px}.info .base .social svg:first-child{margin-right:-6px}.info .base .social svg:nth-child(2){margin-right:-3px}.info .base .social b{font:700 29px/1 Tight;letter-spacing:-.015em;margin-left:6px}
.info .base .right{color:var(--s)}
.info.pill .cell em{align-self:flex-start;color:var(--c);border:2px solid var(--l);border-radius:99px;padding:6px 17px 8px;font-size:25px;margin:0 0 var(--m,22px)}
.info.pill .cell+.cell{border-left:0;padding-left:var(--p)}
.info.floating .row{background:var(--b);border-radius:30px;padding:28px 34px;margin:0 -34px;height:206px}
.info.floating .base{border-top:0;margin-top:0;padding-top:24px}`;

export const infoBlock = ({ esc, when, social }) => (c, o) => {
  const { kind = 'rule', x = 72, w = 936, bottom = 62, col = '#ffffff', sub = '#cfe0f0', acc = '#ffd98a', line = '#ffffff40', bg = 'transparent', only = false } = o;
  const cell = (label, a, b) => `<div class="cell"><em>${label}</em><b>${esc(a)}</b>${when(b, `<span>${esc(b)}</span>`)}</div>`;
  const cols = c.qr ? 'auto auto minmax(0,1fr) auto' : 'minmax(max-content,1fr) minmax(max-content,.8fr) minmax(0,1.3fr)';
  return `<style>${infoCss}</style><div class="info ${kind}" style="left:${x}px;width:${w}px;bottom:${bottom}px;--c:${col};--s:${sub};--a:${acc};--l:${line};--b:${bg};--f:${w < 800 ? 35 : 40}px;--g:${w < 800 ? 26 : 28}px;--p:${w < 800 ? 20 : kind === 'pill' ? 22 : 30}px">
  ${only ? '' : `<div class="row" style="grid-template-columns:${cols}">${cell('Date', c.day, c.date)}${cell('Time', c.time, c.timeNote)}${cell('Venue', c.venue, c.venueNote)}${when(c.qr, `<div class="code"><img src="${c.qr}"></div>`)}</div>`}
  <div class="base ${only ? 'alone' : ''}">${social(c)}<span class="right">${esc(c.link || o.right || '')}</span></div></div>`;
};
