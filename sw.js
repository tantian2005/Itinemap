/* Offline first: every start opens from the cache at once, whatever the network is doing, so a slow or flaky
   connection never leaves a white screen. The page (index.html, manifest) is refreshed in the background; when it
   changed, open pages are told so they can offer a reload. Files with fixed content (lib/, fonts/, icons/) come
   straight from the cache. Map tiles that have been looked at are kept (TILES, newest 3000, about 100 MB) so a map seen at home
   still shows with no signal on the trip; nothing is downloaded ahead. Search is not cached. */
/* Where the app's files are. Normally this folder. The old address /Itinera/ runs this same file with APP_BASE set
   (tools/old-address): it answers from the new address, so an icon made there keeps working where its trips are. */
var HERE = new URL('./', location.href).href, HOME = new URL(self.APP_BASE || './', location.href).href;
/* cache names keep the app's first name: renaming them would drop downloaded offline maps */
var CACHE = 'itinera-v67';
var TILES = 'itinera-tiles', TILE_MAX = 3000, TILE_FRESH = 7 * 864e5;
var TILE_HOST = /(^|\.)tile\.openstreetmap\.(org|fr)$|^server\.arcgisonline\.com$|^webrd0[1-4]\.is\.autonavi\.com$/;
/* the QR libraries too: codes between devices must work offline, also the first time */
var ASSETS = ['./', 'index.html', 'manifest.webmanifest', 'icons/favicon-32.png', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png',
  'lib/qrcode-generator-2.0.4.js', 'lib/jsqr-1.4.0.js',
  'lib/leaflet-1.9.4.js', 'lib/leaflet-1.9.4.css', 'lib/maplibre-gl-5.24.2.js', 'lib/leaflet-maplibre-gl-0.1.4.js', 'lib/t2s-1.js', 'fonts/itinemap-sans-400.woff2', 'fonts/itinemap-sans-600.woff2', 'fonts/itinemap-sans-700.woff2'];
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(ASSETS.map(function (u) { return new Request(new URL(u, HOME).href, { cache: 'reload' }); })); }).then(function () { return self.skipWaiting(); }));
});
/* only this app's own page caches of older versions: other sites under the same address (user.github.io/…) share this cache
   storage, and the map tiles (itinera-tiles) and downloaded offline maps (itinera-vec) stay from one version to the next */
function own(k) { return /^itinera-v\d+$/.test(k); }
function stale(k) { return own(k) && k !== CACHE; }
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    /* the PDF files and the cities' metro lines (versioned names) are fetched only when needed: carry them over, or tickets
       and lines would not open offline after an update. Those kept under the app's other address come along too */
    return Promise.all(keys.filter(own).map(function (k) {
      return Promise.all([caches.open(k), caches.open(CACHE)]).then(function (c) {
        return c[0].keys().then(function (rs) { return Promise.all(rs.filter(function (q) { return /\/lib\/(pdf[.-]|metro\/)/.test(q.url); }).map(function (q) {
          var to = HOME + q.url.slice(q.url.lastIndexOf('/lib/') + 1);
          if (k === CACHE && to === q.url) return;
          return c[0].match(q).then(function (res) { return res && c[1].put(to, res); }); })); });
      }).catch(function () {});
    })).then(function () { return keys; });
  }).then(function (keys) {
    return Promise.all(keys.filter(stale).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
/* the app has one page: every navigation is the cached folder address (index.html as a fallback) */
function cached(req, key, mine) {
  /* looked up in this version's cache only, never in another app's */
  return caches.open(CACHE).then(function (c) {
    return c.match(key, { ignoreSearch: mine }).then(function (hit) {
      return hit || (req.mode === 'navigate' ? c.match(HOME + 'index.html') : undefined);
    });
  }).catch(function () {}); /* cache storage out of order: the network answers */
}
/* another site under the same address may have emptied the cache storage: fetch what is missing, so the next start works offline */
function heal() {
  return caches.open(CACHE).then(function (c) {
    return Promise.all(ASSETS.map(function (a) {
      a = new URL(a, HOME).href;
      return c.match(a).then(function (hit) {
        if (!hit) return fetch(a, { cache: 'no-cache' }).then(function (res) { if (res && res.ok) return c.put(a, res); });
      }).catch(function () {});
    }));
  });
}
/* a tile: the cached one at once, however old (over a week: a new one is fetched behind it for next time, so a weak
   network never holds up a tile that is here); otherwise from the network, and kept. Tiles are fetched with CORS so the cache stores real sizes
   (an opaque response counts as megabytes against the quota); a server that refuses CORS is used directly, uncached. */
var noCors = {}, puts = 0;
function trimTiles(c) {
  if (++puts % 50) return Promise.resolve();
  return c.keys().then(function (ks) { return Promise.all(ks.slice(0, Math.max(0, ks.length - TILE_MAX)).map(function (k) { return c.delete(k); })); });
}
function tile(e, req, host) {
  if (noCors[host]) return fetch(req);
  return caches.open(TILES).then(function (c) {
    return c.match(req.url).then(function (hit) {
      if (hit && Date.now() - (+hit.headers.get('x-at') || 0) < TILE_FRESH) return hit;
      var net = fetch(req.url, { mode: 'cors', credentials: 'omit' }).then(function (res) {
        if (!res.ok) return res;
        return res.blob().then(function (b) {
          var h = new Headers(); h.set('content-type', res.headers.get('content-type') || 'image/png'); h.set('x-at', String(Date.now())); h.set('x-n', String(b.size));
          var keep = new Response(b, { status: 200, headers: h });
          e.waitUntil(c.put(req.url, keep.clone()).then(function () { return trimTiles(c); }).catch(function () {}));
          return keep;
        });
      }, function () {
        if (hit) return hit;
        /* no CORS from this server (or no network): the plain request still shows the tile when online */
        return fetch(req).then(function (res) { if (res.type === 'opaque') noCors[host] = true; return res; });
      });
      if (!hit) return net;
      e.waitUntil(net.catch(function () {}));
      return hit;
    });
  });
}
self.addEventListener('fetch', function (e) {
  var req = e.request, u = new URL(req.url);
  if (req.method === 'GET' && TILE_HOST.test(u.hostname)) { e.respondWith(tile(e, req, u.hostname)); return; }
  /* own files (Leaflet and the fonts are served from this site); cdnjs is kept for pages cached by older versions */
  var mine = u.origin === location.origin, lib = u.hostname === 'cdnjs.cloudflare.com';
  if (req.method !== 'GET' || !(mine || lib)) return;
  /* on the old address: the same file at the new one */
  if (HOME !== HERE && u.href.indexOf(HERE) === 0 && req.mode !== 'navigate') req = new Request(HOME + u.href.slice(HERE.length), { credentials: 'same-origin' });
  if (lib || /\/(lib|fonts|icons)\//.test(u.pathname)) {
    e.respondWith(cached(req, req, mine).then(function (hit) {
      return hit || fetch(req).then(function (res) {
        if (res && (res.ok || res.type === 'opaque')) { var copy = res.clone(); e.waitUntil(caches.open(CACHE).then(function (c) { return c.put(req, copy); })); }
        return res;
      });
    }));
    return;
  }
  /* another page of this folder (tests.html) is not the app: it must not be answered with it, nor stored in its place */
  if (req.mode === 'navigate' && !/\/(index\.html)?$/.test(u.pathname)) return;
  /* the page: the cached copy right away, a fresh one fetched behind it for the next start */
  var nav = req.mode === 'navigate', key = nav ? HOME : req;
  var net = fetch(nav && HOME !== HERE ? HOME : req, { cache: 'no-cache' }).then(function (res) {
    if (!res || !res.ok || res.redirected) return res;
    var copy = res.clone();
    return caches.open(CACHE).then(function (c) {
      return c.match(key, { ignoreSearch: true }).then(function (old) {
        return Promise.all([old ? old.text() : '', copy.clone().text()]).then(function (t) {
          /* not the app (the signpost left at the old address): the app stays, so it opens offline while its new worker is still loading */
          if (nav && t[1].indexOf('id="app"') < 0) return;
          return c.put(key, copy).then(function () {
            if (nav && old && t[0] !== t[1])
              return self.clients.matchAll({ type: 'window' }).then(function (cs) { cs.forEach(function (w) { w.postMessage('itinera-update'); }); });
          });
        });
      });
    }).then(function () { return res; });
  });
  e.waitUntil(net.then(function () { if (nav) return heal(); }).catch(function () {}));
  e.respondWith(cached(req, key, mine).then(function (hit) { return hit || net; }));
});
