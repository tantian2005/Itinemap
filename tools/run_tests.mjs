// Runs tests.html headless and exits non-zero on any failure.
//   node tools/run_tests.mjs            (needs the `playwright` package and a Chromium)
// Serves the repo root on a random local port, blocks map tiles and search services, prints failed items.
// Then opens the app on an emulated phone (pointer:coarse) and checks that every visible control can be hit:
// at least MIN_HIT px each way, counting a ::before that grows the hit area. TOUCH_KNOWN may only shrink.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };

const MIN_HIT = 40;
const TOUCH_KNOWN = new Set(['a', 'button.linkbtn', '#grab']);  // small before this check existed

const server = http.createServer((q, r) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(r);
});
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const base = `http://127.0.0.1:${server.address().port}/`;

const browser = await chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {});
const page = await browser.newPage();
await page.route(u => !u.href.startsWith(base) && !u.href.startsWith('data:') && !u.href.startsWith('blob:'), r => r.abort());
const t0 = Date.now();
await page.goto(base + 'tests.html');
let res = null;
try { await page.waitForFunction(() => window.__result, null, { timeout: 300000 }); res = await page.evaluate(() => window.__result); }
catch (e) { console.error('tests.html did not finish:', e.message); }
const failed = await page.$$eval('li.f', els => els.map(e => e.closest('details').querySelector('summary').textContent + ' :: ' + e.textContent));

// touch targets on a phone
const { devices } = require('playwright');
const phone = await browser.newContext({ ...devices['iPhone 13'] });
const pp = await phone.newPage();
await pp.route(u => !u.href.startsWith(base) && !u.href.startsWith('data:') && !u.href.startsWith('blob:'), r => r.abort());
await pp.goto(base + 'index.html?test');
await pp.waitForFunction(() => typeof SAMPLES !== 'undefined');
const small = async () => pp.evaluate(min => {
  const px = v => parseFloat(v) || 0, out = [];
  for (const el of document.querySelectorAll('button,a[href],[role=button],select,input:not([type=hidden]),textarea')) {
    if (el.closest('.leaflet-marker-pane,[hidden],[aria-hidden=true]')) continue;  // map markers: Leaflet's own hit rules
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!r.width || !r.height || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
    let w = r.width, h = r.height; const b = getComputedStyle(el, '::before');
    if (b.content !== 'none' && b.position === 'absolute') {
      if (b.left !== 'auto' && b.right !== 'auto') w = Math.max(w, w - px(b.left) - px(b.right));
      if (b.top !== 'auto' && b.bottom !== 'auto') h = Math.max(h, h - px(b.top) - px(b.bottom));
    }
    if (Math.min(w, h) < min) out.push({ key: el.id ? '#' + el.id : el.tagName.toLowerCase() + [...el.classList].map(c => '.' + c).join(''), size: `${Math.round(w)}×${Math.round(h)}` });
  }
  return out;
}, MIN_HIT);
const touchBad = [...await small()];
await pp.evaluate(() => importText(sampleText(SAMPLES[0]), 'demo'));
await pp.waitForTimeout(1200);
touchBad.push(...await small());
// rendered text uses only the five sizes (12/14/16/20/24px): catches what lint cannot see, like <small> or em sizes
const FS_OK = [12, 14, 16, 20, 24];
const fontBad = async pg => pg.evaluate(ok => {
  const out = new Set(), tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = tw.nextNode());) {
    if (!n.textContent.trim()) continue; const el = n.parentElement;
    if (el.closest('[hidden],svg,script,style,template,.leaflet-marker-pane,.leaflet-tooltip-pane,.pb-clk')) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const fs = Math.round(parseFloat(getComputedStyle(el).fontSize) * 10) / 10;
    if (!ok.includes(fs)) out.add(`${fs}px in ${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''}${[...el.classList].map(c => '.' + c).join('')}`);
  }
  return [...out];
}, FS_OK);
const fonts = new Set(await fontBad(pp));
const desk = await browser.newPage({ viewport: { width: 1280, height: 800 } });
await desk.route(u => !u.href.startsWith(base) && !u.href.startsWith('data:') && !u.href.startsWith('blob:'), r => r.abort());
await desk.goto(base + 'index.html');  // the home page with its gallery (hidden under ?test)
await desk.waitForFunction(() => typeof SAMPLES !== 'undefined');
(await fontBad(desk)).forEach(x => fonts.add(x));
await desk.goto(base + 'index.html?test');
await desk.waitForFunction(() => typeof SAMPLES !== 'undefined');
(await fontBad(desk)).forEach(x => fonts.add(x));
await desk.evaluate(() => importText(sampleText(SAMPLES[0]), 'demo'));
await desk.waitForTimeout(1200);
(await fontBad(desk)).forEach(x => fonts.add(x));
for (const x of fonts) console.log(`FAIL font size ${x}: use one of --fs-xs/s/m/l/xl (12/14/16/20/24px)`);
touchBad.push(...[...fonts].map(k => ({ key: 'font ' + k })));
const newBad = touchBad.filter(x => !TOUCH_KNOWN.has(x.key));
for (const x of newBad) if (x.size) console.log(`FAIL touch target ${x.key} is ${x.size} on a phone: grow its hit area to ${MIN_HIT}px (pointer:coarse block, ::before)`);
const gone = [...TOUCH_KNOWN].filter(k => !touchBad.some(x => x.key === k));
if (gone.length) console.log('note: no longer small, remove from TOUCH_KNOWN:', gone.join(' '));

await browser.close(); server.close();
if (!res) process.exit(2);
for (const f of failed) console.log('FAIL', f);
console.log(`${res.fail || newBad.length ? 'FAIL' : 'PASS'} ${res.pass} passed, ${res.fail} failed, ${newBad.length} touch targets too small or off-scale font sizes (${((Date.now() - t0) / 1000).toFixed(1)} s)`);
process.exit(res.fail || newBad.length ? 1 : 0);
