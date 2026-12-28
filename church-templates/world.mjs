// SMALL WORLD: miniature scenes, tiny figures, plenty of space. Scenes are rendered by mini-scenes.py.
import { css } from './pen.mjs';
export const world = ({ esc, when, qr, social, grain, lockup, L }) => {
  const scene = (n, style = '', flt = '') => `<style>${css}</style><img class="cut" src="assets/mini/${n}.jpg" style="left:0;top:0;width:1080px;${style};filter:${flt || 'none'}">`;
  const head = (c, size, y = 176) => `<div class="p h" style="left:${70 - size * .03}px;top:${y}px;font-size:${size}px;color:#fff">${c.lines.map(esc).join('<br>')}</div>`;
  const foot = (c, sub) => `<div class="p" style="left:72px;right:72px;bottom:112px;color:#fff;display:flex;gap:60px;align-items:flex-end"><div><div class="big">${esc(c.day)}, ${esc(c.time)}</div><div class="sm" style="color:${sub}">${esc(c.date)}</div></div><div><div class="big">${esc(c.venue)}</div><div class="sm" style="color:${sub}">${esc(c.venueNote)}</div></div>${qr(c, 'margin-left:auto;width:150px;height:150px;margin-bottom:-60px')}</div>${social(c, 'left:64px;right:auto;bottom:40px')}`;
  const mark = '<img class="logo" src="assets/logo/legon-sda-primary--white.svg">';
  return {
    // The Bible is a door, and it is open
    'world-study': c => `<div class="full" style="background:#2b5180"></div>${scene('door', 'top:-84px;mask:linear-gradient(#000 88%,transparent 99%)', 'brightness(1.16) saturate(1.08)')}
  <div class="full" style="background:linear-gradient(transparent 82%,#1b355599 92%)"></div>${mark}${lockup('right:72px;top:54px;width:128px', '#fff', '#ffcf5a')}${head(c, 122, 184)}
  <div class="p big" style="left:72px;top:424px;font-size:36px;color:#ffe09a">${esc(c.scripture)}</div>${foot(c, '#cfe0f0')}${grain(.14)}`,
    // A small, close group held in one light from above
    'world-emmanuel': c => `${scene('group', '', 'brightness(1.1)')}
  <div class="full" style="background:linear-gradient(transparent 80%,#22083faa 93%)"></div>${mark}${lockup('right:72px;top:52px;width:138px', '#fff', '#ffcf5a', L.service)}${head(c, 172, 188)}
  <div class="p" style="left:72px;top:374px;color:#fff"><div class="big" style="color:#ffd98a">${esc(c.theme)}, ${esc(c.scripture)}</div>${when(c.speaker, `<div class="sm" style="color:#e2d2f4">${esc(c.speakerLabel)}: ${esc(c.speaker)}</div>`)}</div>${foot(c, '#e2d2f4')}${grain(.14)}`,
    // Six equal days; the seventh is different, and it is a place to sit
    'world-sabbath': c => `<div class="full" style="background:#35537b"></div>${scene('days', 'top:104px;mask:linear-gradient(transparent,#000 22%)', 'brightness(1.12) saturate(1.1)')}
  <div class="full" style="background:linear-gradient(#1f3a5acc,transparent 58%),linear-gradient(transparent 80%,#1b355599 94%)"></div>${mark}${head(c, 158, 184)}
  <div class="p" style="left:72px;top:520px;width:520px;color:#fff"><div class="big">${esc(c.hook)}</div><div class="sm" style="color:#fff">${esc(c.scripture)}</div>${when(c.speaker, `<div class="sm" style="margin-top:26px;color:#ffe6ad">${esc(c.speakerLabel)}</div><div class="big">${esc(c.speaker).replace(/^(\S+ \S+) /, '$1<br>')}</div>`)}</div>${foot(c, '#e3eef8')}${grain(.14)}`,
    // Psalm 46: the mountains may move, the boat is still
    'world-still': c => `${scene('boat', '', 'brightness(1.04)')}<div class="full" style="background:linear-gradient(#1f3f64bb,transparent 46%)"></div>${mark}${head(c, 236, 176)}
  <div class="p" style="left:74px;top:424px;color:#fff"><div class="big" style="font-size:62px;letter-spacing:-.03em">${esc(c.quote)}</div><div class="sm" style="margin-top:8px;color:#fff3d0;font-weight:700">${esc(c.speaker)}</div></div>
  ${social(c, 'left:64px;right:auto;bottom:40px')}${grain(.14)}`,
  };
};
