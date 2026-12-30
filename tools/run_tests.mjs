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
const TOUCH_KNOWN = new Set(['a', '#grab']);  // small before this check existed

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
const touchBad = [...await small()], twoBad = [];
await pp.evaluate(() => importText(sampleText(SAMPLES[0]), 'demo'));
await pp.waitForTimeout(1200);
touchBad.push(...await small());
// two real fingers on the planning sheet: only the first one moves anything
{
  const cdp = await phone.newCDPSession(pp);
  const send = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map(([id, x, y]) => ({ id, x, y })) });
  const at = () => pp.evaluate(() => ({ h: Math.round(side.getBoundingClientRect().height), list: Math.round(panel.scrollTop), map: map.getCenter().lng.toFixed(3) + map.getZoom() }));
  const spots = await pp.evaluate(() => { const y = e => { const r = e.getBoundingClientRect(); return r.top + r.height / 2; }, r = panel.getBoundingClientRect();
    return { head: [120, y(document.querySelector('#headInfo'))], list: [200, r.top + r.height * .3], map: [150, 230] }; });
  // finger 1 moves by d1 and stays down, then finger 2 moves by d2; returns the state before, between and after
  const two = async (a, d1, b, d2) => {
    await pp.evaluate(() => { setSheet('half'); panel.scrollTop = 0; }); await pp.waitForTimeout(500);
    const out = [await at()], [ax, ay] = spots[a], [bx, by] = spots[b];
    await send('touchStart', [[1, ax, ay]]);
    for (let i = 1; i <= 8; i++) { await send('touchMove', [[1, ax, ay + d1 * i / 8]]); await pp.waitForTimeout(16); }
    await pp.waitForTimeout(200); out.push(await at());
    await send('touchStart', [[1, ax, ay + d1], [2, bx, by]]);
    for (let i = 1; i <= 8; i++) { await send('touchMove', [[1, ax, ay + d1], [2, bx, by + d2 * i / 8]]); await pp.waitForTimeout(16); }
    await pp.waitForTimeout(200); out.push(await at());
    await send('touchEnd', []); await pp.waitForTimeout(1100); return out;
  };
  const check = (ok, what, v) => { if (!ok) twoBad.push(`${what}: ${JSON.stringify(v)}`); };
  let v = await two('list', -80, 'head', -90); check(v[1].list > 20 && v[2].h === v[0].h, 'list held, sheet pulled: the sheet must stay', v);
  v = await two('map', 60, 'head', -90); check(v[2].h === v[0].h, 'map held, sheet pulled: the sheet must stay', v);
  v = await two('head', -90, 'list', -80); check(v[1].h > v[0].h + 40 && v[2].h === v[1].h && v[2].list === v[1].list, 'sheet held, list pulled: the list must stay', v);
  v = await two('head', -90, 'map', 60); check(v[1].h > v[0].h + 40 && v[2].map === v[1].map, 'sheet held, map pulled: the map must stay', v);
  // and one finger still works afterwards
  v = await two('list', -80, 'list', 0); check(v[1].list > 20, 'one finger scrolls the list again', v);
  v = await two('head', -90, 'head', 0); check(v[1].h > v[0].h + 40, 'one finger pulls the sheet again', v);
  await pp.evaluate(() => { setSheet('half'); panel.scrollTop = 0; });

  // a held stop opens its menu, which takes only that visit off the day; a tap, a scroll and the drag handle work as before
  {
    const st = () => pp.evaluate(() => ({ n: T.days[0].stops.length, all: T.days.reduce((a, d) => a + d.stops.length, 0), second: T.days[0].stops[1].place, menu: !!menuEl, lift: document.querySelectorAll('.lift').length, open: selected || null, drag: !!dnd, hid: [...panel.querySelectorAll('.st-row')].filter(e => e.style.visibility).length, y: Math.round(panel.scrollTop) }));
    const pos = sel => pp.evaluate(s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, sel);
    const row = '#panel li.stop[data-di="0"][data-i="1"] ', rm = '.menu [data-m=rm]';
    // the row goes to the upper part of the list first: lower down, the toast of the last undo can lie over it (depends on the fonts)
    const aim = () => pp.evaluate(s => { panel.scrollTop += document.querySelector(s).getBoundingClientRect().top - panel.getBoundingClientRect().top - 120; }, row);
    const hold = async (sel, to, ms = 650) => { await aim(); await pp.waitForTimeout(100); const [x, y] = await pos(sel), y0 = await pp.evaluate(() => panel.scrollTop); await send('touchStart', [[1, x, y]]); await pp.waitForTimeout(ms); const mid = await st();
      if (to) { const [u, w] = await to(x, y); for (let i = 1; i <= 6; i++) { await send('touchMove', [[1, x + (u - x) * i / 6, y + (w - y) * i / 6]]); await pp.waitForTimeout(16); } }
      await send('touchEnd', []); await pp.waitForTimeout(500); const s = await st(); return { mid, ...s, y: s.y - Math.round(y0) }; };
    const tap = async p => { await pp.touchscreen.tap(...p); await pp.waitForTimeout(500); return st(); };
    await pp.evaluate(() => { setDay(0); setSheet('full'); }); await pp.waitForTimeout(700);
    const s0 = await st();
    v = await hold(row + '.place'); check(v.menu && v.lift === 1 && !v.open && v.n === s0.n, 'held stop: its menu stays open after the finger leaves', v);
    v = await tap([8, 300]); check(!v.menu && !v.lift && !v.hid && !v.open && v.n === s0.n, 'a tap beside the stop menu only closes it', v);
    await hold(row + '.place'); v = await tap(await pos(rm)); check(v.n === s0.n - 1 && v.all === s0.all - 1 && v.second !== s0.second && !v.menu && !v.lift && !v.open, 'the menu takes the stop off the day', v);
    await pp.evaluate(() => undo()); await pp.waitForTimeout(300); v = await st(); check(v.n === s0.n && v.second === s0.second, 'undo puts the stop back', v);
    v = await hold(row + '.place', () => pos(rm)); check(v.n === s0.n - 1 && !v.menu && !v.lift, 'sliding onto 移除 and letting go removes too', v);
    await pp.evaluate(() => undo()); await pp.waitForTimeout(300);
    v = await hold(row + '.grip'); check(v.mid.drag && !v.mid.menu && !v.menu && !v.drag && v.n === s0.n, 'the handle still drags and opens no menu', v);
    v = await hold(row + '.place', (x, y) => [x, y - 80], 60); check(!v.menu && !v.open && v.n === s0.n && v.y > 20, 'a scroll on a stop opens nothing', v);
    await aim(); await pp.waitForTimeout(300);
    v = await tap(await pos(row + '.place')); check(v.open === s0.second && !v.menu, 'a tap still opens the place', v);
    await pp.evaluate(() => { closePlace(); setDay(null); setSheet('half'); }); await pp.waitForTimeout(500);
  }

  // a lifted row stays under the finger, also with empty days above it, and lands in the box it covers.
  // Chromium's scroll anchoring would hide a list that grows during the drag; iPhones have none, so it is off here
  {
    await pp.evaluate(() => { panel.style.overflowAnchor = 'none'; window.__keep = JSON.stringify(T); const id = T.days[0].stops[0].place, used = T.days[0].stops[1].place;
const free = Object.keys(T.places).filter(k => k !== id && k !== used)[0], day = T.days[0];
      T.days = [[], [], [{ place: used, time: '', leg: '' }, { meal: 'lunch', place: '', time: '', here: 1 }, { place: free, time: '', leg: '' }]].map(stops => ({ ...day, stops })); T.backups = []; renderAll(); setDay(null); setSheet('full'); }); await pp.waitForTimeout(800);
    const mid = sel => pp.evaluate(s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, sel);
    for (const [what, sel] of [['a stop below empty days', '#panel li.stop[data-di="2"][data-i="0"] .grip'], ['a meal eaten at a stop', '#panel li.meal[data-di="2"] .grip'], ['an unplanned place', '#panel [data-drag=place] .grip']]) {
      await pp.evaluate(s => document.querySelector(s).scrollIntoView({ block: 'center' }), sel); await pp.waitForTimeout(150);
      const p = await mid(sel); await send('touchStart', [[1, ...p]]); await pp.waitForTimeout(650);
      const g = () => pp.evaluate(() => { const r = dnd.item.querySelector('.grip').getBoundingClientRect(); return r.top + r.height / 2; });
      const a = await g(); await send('touchMove', [[1, p[0], p[1] - 60]]); await pp.waitForTimeout(150); const b = await g();
      check(Math.abs(a - p[1]) < 3 && Math.abs(b - p[1] + 60) < 3, `${what} stays under the finger`, { finger: p[1], lifted: a, moved60: b });
      await pp.evaluate(() => dndEnd(false)); await send('touchEnd', []); await pp.waitForTimeout(500);
    }
    await pp.evaluate(() => { panel.scrollTop += document.querySelector('#panel li.stop[data-di="2"] .grip').getBoundingClientRect().top - 540; }); await pp.waitForTimeout(150);
    const from = await mid('#panel li.stop[data-di="2"] .grip'), id = await pp.evaluate(() => T.days[2].stops[0].place);
    await send('touchStart', [[1, ...from]]); await pp.waitForTimeout(650); const box = await mid('#panel ol[data-list="1"]');
    for (let i = 1; i <= 6; i++) { await send('touchMove', [[1, from[0], from[1] + (box[1] - from[1]) * i / 6]]); await pp.waitForTimeout(16); }
    if (process.env.SHOT) await pp.screenshot({ path: process.env.SHOT });
    await send('touchEnd', []); await pp.waitForTimeout(600);
    v = await pp.evaluate(() => T.days.map(d => d.stops.map(s => s.place))); check(v[1].length === 1 && v[1][0] === id, 'a stop let go over the box of an empty day goes into that day', v);
    await pp.evaluate(() => { panel.style.overflowAnchor = ''; T = JSON.parse(window.__keep); renderAll(); setDay(null); setSheet('half'); }); await pp.waitForTimeout(500);
  }

  // the list stands where it was after every change. Safari lays the list out as soon as a block is taken off it, and goes to the top
  // (or the end) of what is left; Chromium does not, so here the layout is forced at that moment
  {
    await pp.evaluate(() => { panel.removeChild = n => { Node.prototype.removeChild.call(panel, n); void panel.scrollTop; return n; }; window.__keep = JSON.stringify(T); });
    const ops = {
      'add a stop': d => { const s = panel.querySelector(`[data-add-stop="${d}"]`); s.value = [...s.options].find(o => o.value && o.value !== '__new').value; s.dispatchEvent(new Event('change', { bubbles: true })); },
      'change a time': d => commit(() => { T.days[d].stops[1].time = '19:35'; }),
      'undo': () => undo(), 'redo': () => redo(),
      'take a stop off': d => commit(() => { T.days[d].stops.pop(); }),
      'move a stop': d => moveStop({ di: d, i: T.days[d].stops.length - 1 }, d, 1),
      'move to another day': d => moveStop({ di: d, i: T.days[d].stops.length - 1 }, d - 1, 1),
      'transport': d => commit(() => { T.days[d].stops[1].leg = '地铁 2 号线 12 分钟'; T.days[d].stops[1].mode = 'subway'; }, '', true),
      'costs': d => commit(() => { T.days[d].spent = [{ amt: '3', cur: 'EUR', cat: 'food' }]; }),
      'a place and back': async d => { openPlace(T.days[d].stops[1].place, false, { di: d, i: 1 }); await new Promise(r => setTimeout(r, 60)); commit(() => { T.days[d].stops[1].note = '改'; }); closePlace(); },
      'add a place and back': async d => { commit(() => { T.places.zz = { ...T.places[T.days[d].stops[0].place], name: '新' }; curVisit = { di: d, i: insertStop(T.days[d], { place: 'zz', time: '', leg: '' }) }; }); openPlace('zz', true, curVisit); await new Promise(r => setTimeout(r, 60)); closePlace(); },
    };
    for (const n of [3, 14]) for (const all of [false, true]) for (const anchor of ['', 'none']) {
      await pp.evaluate(([n, all, a]) => { const D = JSON.parse(window.__keep).days; T = JSON.parse(window.__keep); T.days = Array.from({ length: n }, (_, i) => { const d = JSON.parse(JSON.stringify(D[i % D.length])); d.stops = d.stops.filter(s => s.place).slice(0, 5); d.notes = ''; return d; });
        undoStack.length = 0; panel.style.overflowAnchor = a; setDay(all ? null : n - 2); setSheet('half'); }, [n, all, anchor]); await pp.waitForTimeout(400);
      const got = await pp.evaluate(`(async () => { const ops = {${Object.entries(ops).map(([k, f]) => JSON.stringify(k) + ':' + f).join(',')}}, d = ${n - 2}, out = [], w = t => new Promise(r => setTimeout(r, t));
        const row = () => panel.querySelector('li.stop[data-di="' + d + '"][data-i="0"]').getBoundingClientRect().top - panel.getBoundingClientRect().top;
        for (const k of Object.keys(ops)) { for (let i = 0; i < 5; i++) { panel.scrollTop += row() + 60; await w(25); }
          const a = Math.round(row()); await ops[k](d); await w(60); const b = Math.round(row()); if (Math.abs(a - b) > 1) out.push([k, a, b]); } return out; })()`);
      check(!got.length, `the list stays after a change (${n} days, ${all ? 'all' : 'one day'}, anchor ${anchor || 'auto'}): op, before, after`, got);
    }
    // a real finger: the last stop of a day dragged up by one
    await pp.evaluate(() => { T = JSON.parse(window.__keep); undoStack.length = 0; setDay(1); setSheet('full'); }); await pp.waitForTimeout(700);
    const grip = await pp.evaluate(() => { panel.scrollTop = 1e5; const e = [...panel.querySelectorAll('li.stop .grip')].pop(), P = panel.getBoundingClientRect(); panel.scrollTop += e.getBoundingClientRect().top - P.top - P.height * .6; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
    const y0 = await pp.evaluate(() => panel.scrollTop), order = () => pp.evaluate(() => T.days[1].stops.map(s => s.place || s.meal).join()), o0 = await order();
    await send('touchStart', [[1, ...grip]]); await pp.waitForTimeout(650);
    for (let i = 1; i <= 8; i++) { await send('touchMove', [[1, grip[0], grip[1] - 20 * i]]); await pp.waitForTimeout(16); }
    const y1 = await pp.evaluate(() => panel.scrollTop); await send('touchEnd', []); await pp.waitForTimeout(500);
    v = { y0, y1, y2: await pp.evaluate(() => panel.scrollTop), moved: await order() !== o0 }; check(v.moved && v.y0 > 60 && Math.abs(v.y2 - v.y1) <= 2, 'the list stays when a dragged stop is let go', v);
    await pp.evaluate(() => { delete panel.removeChild; panel.style.overflowAnchor = ''; T = JSON.parse(window.__keep); undoStack.length = 0; renderAll(); setDay(null); setSheet('half'); }); await pp.waitForTimeout(500);
  }

  // the keyboard: every card with a field stays whole above it and comes back. shrink = innerHeight goes down with it (iOS 27.3, Android), else only the visual viewport does
  {
    const size = pp.viewportSize(), up = 380;
    const vh = h => pp.evaluate(h => { if (h) Object.defineProperty(visualViewport, 'height', { configurable: true, get: () => h }); else delete visualViewport.height; visualViewport.dispatchEvent(new Event('resize')); }, h);
    // on the way back the two heights may change one after the other
    const kb = async (on, shrink) => { if (shrink && !on) { await vh(size.height); await pp.waitForTimeout(50); await vh(0); }
      if (shrink) await pp.setViewportSize({ width: size.width, height: on ? up : size.height });
      else await vh(on ? up : 0);
      await pp.waitForTimeout(450); };
    const box = () => pp.evaluate(() => { const r = e => { const b = e.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.bottom)]; }; return { m: r(menuEl), f: r(document.activeElement), x: r(menuEl.querySelector('.tq-done')||menuEl) }; });
    const cards = {
      leg: () => { window._mc = metroCities; metroCities = () => []; /* typed, as where no lines are kept */ const S = T.days[0].stops[1]; window._was = [S.leg, S.mode]; S.leg = ''; S.mode = 'subway'; legCard(document.querySelectorAll('#panel [data-lm]')[1], 0, 1, 0); menuEl.querySelector('[data-lc-open]').click(); return '[data-lc=line]'; },
      // the list of lines and stations, as in a city with a file of its own
      pick: () => { metroCities = () => METRO.filter(c => c.id === 'sha'); const S = T.days[0].stops[1]; S.leg = '地铁 2 号线'; S.mode = 'subway'; legCard(document.querySelectorAll('#panel [data-lm]')[1], 0, 1, 0); menuEl.querySelector('[data-lc-open]').click(); menuEl.querySelector('[data-lc-pick=from]').click(); return '[data-lc-find]'; },
      fare: () => { delete T.days[0].passes; T.days[0].stops[1].legCost = '3'; legCard(document.querySelectorAll('#panel [data-lm]')[1], 0, 1, 0); return '[data-lc=legCost]'; },
      day: () => { dayCard(document.querySelector('#panel [data-day-menu]'), 0); return '[data-dc=notes]'; },
      pass: () => { T.days[0].passes = [{}]; passEdit(document.querySelector('#panel [data-day-menu]'), 0, 0); return '[data-p=cost]'; },
      expense: () => { T.days[0].spent = [{ amt: '3', cur: 'EUR', cat: 'food' }]; spentEdit(document.querySelector('#panel [data-day-menu]'), 0, 0); return '[data-e=amt]'; },
    };
    for (const shrink of [true, false]) for (const k of Object.keys(cards)) {
      await pp.evaluate(() => { setDay(0); setSheet('half'); }); await pp.waitForTimeout(500);
      const sel = await pp.evaluate(`(${cards[k]})()`); await pp.waitForTimeout(400);
      // low on the screen, where the keyboard comes up
      await pp.evaluate(() => { menuEl.style.top = innerHeight - menuEl.offsetHeight - 8 + 'px'; }); const a = await box();
      await pp.evaluate(s => menuEl.querySelector(s).focus(), sel); await kb(true, shrink); const b = await box();
      const n = `keyboard (${shrink ? 'page shrinks' : 'page stays'}), ${k} card`;
      check(b.m[0] >= 0 && b.m[1] <= up && b.f[0] >= b.m[0] && b.f[1] <= b.m[1] && b.x[0] >= b.m[0], n + ': whole above the keyboard, its field in view', b);
      if (process.env.SHOTS) await pp.screenshot({ path: `${process.env.SHOTS}/${k}-${shrink}.png` });
      await pp.evaluate(() => document.activeElement.blur()); await kb(false, shrink); const c = await box();
      check(Math.abs(c.m[0] - a.m[0]) <= 1 && Math.abs(c.m[1] - a.m[1]) <= 1, n + ': back in its place afterwards', { a, c });
      if (k === 'pick') check(await pp.evaluate(() => { const n = menuEl.querySelectorAll('.lc-sr').length; metroCities = window._mc; return n; }) > 20, n + ': the stations are listed');
      await pp.evaluate(() => closeMenu());
    }
    await pp.evaluate(() => { delete T.days[0].passes; delete T.days[0].spent; const S = T.days[0].stops[1]; delete S.legCost; [S.leg, S.mode] = window._was; setDay(null); setSheet('half'); }); await pp.waitForTimeout(500);
  }

  // My trips: a held card opens its menu, a short tap opens the trip, a scroll does neither
  await pp.evaluate(() => { const t = JSON.parse(JSON.stringify(T)); store.trips = ['一', '二', '三', '四', '五', '六'].map((n, i) => ({ id: 'hold' + i, updated: i + 1, trip: { ...t, title: n } })); showHome('gallery'); });
  await pp.waitForTimeout(700);
  const cards = () => pp.evaluate(() => ({ n: store.trips.length, home: !document.querySelector('#home').hidden, menu: !!menuEl, lift: document.querySelectorAll('.lift').length, y: Math.round(scrollY), hid: [...document.querySelectorAll('#trips .trip')].filter(e => e.style.visibility).length }));
  const mid = sel => pp.evaluate(s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, sel);
  const hold = async (to, ms = 650) => { const [x, y] = await mid('#trips .trip'); await send('touchStart', [[1, x, y]]); await pp.waitForTimeout(ms);
    if (to) { const [u, v] = await to(); for (let i = 1; i <= 6; i++) { await send('touchMove', [[1, x + (u - x) * i / 6, y + (v - y) * i / 6]]); await pp.waitForTimeout(16); } }
    await send('touchEnd', []); await pp.waitForTimeout(500); return cards(); };
  const item = () => mid('.menu [data-m=del]'), tap = async ([x, y]) => { await pp.touchscreen.tap(x, y); await pp.waitForTimeout(600); return cards(); };
  v = await pp.evaluate(() => [document.querySelector('.brandrow').offsetHeight, Math.round(document.querySelector('#paneGallery').getBoundingClientRect().top + scrollY)]); check(v[0] <= 1 && v[1] < 40, 'phone: no app name line above the tabs’ own titles', v);
  v = await hold(); check(v.menu && v.home && v.lift === 1 && v.n === 6, 'held card: its menu stays open after the finger leaves', v);
  v = await pp.evaluate(() => { const c = document.querySelector('.lift-c').getBoundingClientRect(), m = menuEl.getBoundingClientRect(); return { ok: c.top >= 0 && c.bottom <= innerHeight && m.top >= 0 && m.bottom <= innerHeight && (m.top >= c.bottom || m.bottom <= c.top), c, m }; });
  check(v.ok, 'held card: card and menu on the screen, side by side', v);
  v = await tap([8, 300]); check(!v.menu && v.home && !v.lift && !v.hid && v.n === 6, 'a tap beside it only closes the menu', v);
  await hold(); v = await tap(await item()); check(v.n === 5 && !v.menu && !v.lift && v.home, 'the menu deletes the trip', v);
  v = await hold(item); check(v.n === 4 && !v.menu && !v.lift && v.home, 'sliding onto the item and letting go deletes too', v);
  v = await hold(async () => { const [x, y] = await mid('#trips .trip'); return [x, y - 80]; }, 60); check(!v.menu && v.home && v.y > 20, 'a scroll opens nothing', v);
  // merging a backup: a page over the whole screen, and what is behind it does not move
  await pp.evaluate(() => { scrollTo(0, 40); const t = store.trips[0].trip, e = i => ({ id: store.trips[i].id, updated: 1, trip: { ...JSON.parse(JSON.stringify(t)), title: '备份 ' + i, days: t.days.map((d, k) => k ? d : { ...d, title: '改过' }) } }); restoreAll({ trips: [e(0), e(1)] }); scrollTo(0, 40); });
  await pp.waitForTimeout(500);
  const merge = () => pp.evaluate(() => { const r = document.querySelector('.cp-back:last-of-type .cp.sy').getBoundingClientRect(); return { full: r.left === 0 && r.top === 0 && r.width === innerWidth && r.height === innerHeight, y: Math.round(scrollY) }; });
  const y0 = (await merge()).y;
  v = await pp.evaluate(() => { const x = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; }, h = [...document.querySelectorAll('.sy-hd')].map(x);
    return { h, off: [...document.querySelectorAll('.sy-col')].map(x).filter((c, i) => c.some((n, j) => Math.abs(n - h[i % 2][j]) > 1)), wide: [...document.querySelectorAll('.sy-v')].filter(e => e.scrollWidth > e.clientWidth + 1).length }; });
  check(v.h.length === 2 && !v.off.length && !v.wide, 'merging a backup: both heads stand over their columns, and no value sticks out', v);
  for (const sel of ['.cp.sy .cp-h', '.cp.sy .cp-l', '.cp.sy .upd-f']) {
    const [x, y] = await mid(sel); await send('touchStart', [[1, x, y]]);
    for (let i = 1; i <= 8; i++) { await send('touchMove', [[1, x, y - 15 * i]]); await pp.waitForTimeout(16); }
    await send('touchEnd', []); await pp.waitForTimeout(400); v = await merge(); check(v.full && v.y === y0 && y0 > 20, 'merging a backup: full screen, nothing behind it scrolls (' + sel + ')', v);
  }
  await pp.evaluate(() => document.querySelector('.cp.sy [data-sy-x]').click()); await pp.waitForTimeout(400);
  v = await merge(); check(v.full, 'merging a backup: the next trip fills the screen too', v);
  await pp.evaluate(() => document.querySelector('.cp.sy [data-sy-x]').click()); await pp.waitForTimeout(400);
  await pp.evaluate(() => scrollTo(0, 0)); await pp.waitForTimeout(300);
  v = await tap(await mid('#trips .trip')); check(!v.home && !v.menu, 'a tap opens the trip', v);
}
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
// right-click on a stop: the same menu at the pointer; a click elsewhere only closes it
{
  const st = () => desk.evaluate(() => ({ n: T.days[0].stops.length, menu: !!menuEl, open: selected || null })), row = desk.locator('#panel li.stop[data-di="0"][data-i="1"] .place');
  const s0 = await st(), check = (ok, name, v) => { if (!ok) twoBad.push(`${name}: ${JSON.stringify(v)}`); };
  await row.click({ button: 'right' }); let v = await st(); check(v.menu && !v.open && v.n === s0.n, 'right-click on a stop opens its menu', v);
  await desk.locator('#panel li.stop[data-di="0"][data-i="2"] .place').click(); v = await st(); check(!v.menu && !v.open && v.n === s0.n, 'a click elsewhere only closes the stop menu', v);
  await row.click({ button: 'right' }); await desk.locator('.menu [data-m=rm]').click(); v = await st(); check(!v.menu && !v.open && v.n === s0.n - 1, 'right-click, 移除: the stop is off the day', v);
}
for (const x of twoBad) console.log('FAIL touch gesture, ' + x);
for (const x of fonts) console.log(`FAIL font size ${x}: use one of --fs-xs/s/m/l/xl (12/14/16/20/24px)`);
touchBad.push(...[...fonts].map(k => ({ key: 'font ' + k })));
const newBad = touchBad.filter(x => !TOUCH_KNOWN.has(x.key));
for (const x of newBad) if (x.size) console.log(`FAIL touch target ${x.key} is ${x.size} on a phone: grow its hit area to ${MIN_HIT}px (pointer:coarse block, ::before)`);
const gone = [...TOUCH_KNOWN].filter(k => !touchBad.some(x => x.key === k));
if (gone.length) console.log('note: no longer small, remove from TOUCH_KNOWN:', gone.join(' '));

await browser.close(); server.close();
if (!res) process.exit(2);
for (const f of failed) console.log('FAIL', f);
console.log(`${res.fail || newBad.length || twoBad.length ? 'FAIL' : 'PASS'} ${res.pass} passed, ${res.fail} failed, ${newBad.length} touch targets too small or off-scale font sizes, ${twoBad.length} touch gesture faults (${((Date.now() - t0) / 1000).toFixed(1)} s)`);
process.exit(res.fail || newBad.length || twoBad.length ? 1 : 0);
