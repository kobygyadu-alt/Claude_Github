// Copy this file beside the pictures, then edit. y or b = distance from top or bottom; x or r = left or right.
export const out = 'output';
export const fonts = []; // client fonts: ['Name', 'path/to/font.ttf', '700', 'italic']. House fonts: Archivo, Manrope, Urbanist, InterTight, Anton, Bricolage
const big = (s, w, x = '') => `font-family:Archivo;font-stretch:120%;font-size:${s}px;font-weight:${w};line-height:1.03;letter-spacing:-.025em;${x}`;
const small = 'font-family:Archivo;font-stretch:112%;font-size:29px;font-weight:420;line-height:1.4;margin-top:20px';
const words = s => [['2027 is', big(s, 330)], ['still developing.', big(s, 760, 'color:#ffc9a6')], ['Happy New Year from Koy Lens.', small]];
export const posters = [{ name: 'koylens-new-year', ink: '#fff3ea',
  feed: { image: 'private-develop.jpg', text: [{ y: 84, w: 900, lines: words(80) }], logos: [{ src: 'private-lens-light.png', x: 74, b: 62, w: 150 }] },
  status: { image: 'private-develop-tall.jpg', text: [{ y: 300, w: 920, lines: words(92) }], logos: [{ src: 'private-lens-light.png', x: 74, b: 214, w: 158 }] } }];
