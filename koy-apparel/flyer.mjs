// KOY Apparel New Year flyer: lays the type over the rendered shirt.  node flyer.mjs shirtDir outDir
import { createRequire } from 'module'; import path from 'path'; import { fileURLToPath } from 'url'; import fs from 'fs'
const { chromium } = createRequire('/')('playwright')
const here = path.dirname(fileURLToPath(import.meta.url)), [,, src, out] = process.argv
const M = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
const uri = (f, t) => `data:${t};base64,` + fs.readFileSync(f).toString('base64')
const S = { 'new-year-post': { h: 1350, t: 0, logo: 92, head: 520, foot: 1266 }, 'new-year-status': { h: 1920, t: 180, logo: 440, head: 860, foot: 1674 } }
const b = await chromium.launch()
await Promise.all(Object.entries(S).map(async ([n, s]) => {
  const y1 = 150 + s.t, yn = s.h - 85 - s.t * .9
  const p = await b.newPage({ viewport: { width: 1080, height: s.h }, deviceScaleFactor: 2 })
  await p.setContent(`<style>
  @font-face{font-family:IT;src:url(${uri(here + '/../church-templates/fonts/InterTight.ttf', 'font/ttf')});font-weight:100 900}
  *{margin:0;box-sizing:border-box}body{width:1080px;height:${s.h}px;position:relative;overflow:hidden;font-family:IT;color:#17120f}
  .bg{position:absolute;inset:0;width:1080px;height:${s.h}px}.a{position:absolute;left:80px;white-space:nowrap}
  h1{font-weight:750;font-size:119px;line-height:.93;letter-spacing:-.038em;word-spacing:.05em;margin-left:-4px}
  .sub{font-weight:500;font-size:42px;letter-spacing:-.015em;line-height:1.15;margin-top:34px}
  .foot{font-weight:750;font-size:58px;letter-spacing:-.025em;word-spacing:.04em;line-height:1;transform:translateY(-100%)}
  .m{position:absolute;left:926px;font-size:28px;font-weight:550;transform:translateY(-50%)}
  </style>
  <img class=bg src="${uri(`${src}/${n}.png`, 'image/png')}">
  ${M.map((m, i) => `<div class=m style="top:${y1 + (yn - y1) * i / 11}px${i ? '' : ';font-weight:850;font-size:32px'}">${m}</div>`).join('')}
  <img class=a style="top:${s.logo}px;width:248px" src="${uri(here + '/logo.png', 'image/png')}">
  <div class=a style="top:${s.head}px"><h1>Get the<br>first button<br>right.</h1><p class=sub>The other eleven will follow.</p></div>
  <div class="a foot" style="top:${s.foot + 27}px">Happy New Year 2027</div>`)
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300)
  await p.screenshot({ path: `${out}/${n}.png` })
}))
await b.close()
