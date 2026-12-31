// Service worker of the ground station: keeps the page and the map library for use without internet.
// Live data (/data.json) and map tiles are not handled here (tiles are kept by the page itself).
const CACHE = 'fpv-gs-v1';
const SHELL = ['ground-station.html', 'manifest.webmanifest', 'gs-icon-192.png', 'gs-icon-512.png',
  'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js', 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => Promise.allSettled(SHELL.map(u => c.add(u))))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || /\/(data\.json|cmd|stream|dji\/.*|models\/.*|visdrone\.onnx|example-traffic\.mp4)$/.test(u.pathname)) return;     // streams never end: keeping a copy would fill the memory
  if (u.hostname === 'unpkg.com')            // library: from the cache first
    e.respondWith(caches.match(e.request).then(r => r || fetch(e.request).then(n => { caches.open(CACHE).then(c => c.put(e.request, n.clone())); return n; })));
  else if (u.origin === location.origin)    // the page: newest from the network, the kept copy when offline
    e.respondWith(fetch(e.request).then(n => { if (n.ok) { const k = n.clone(); caches.open(CACHE).then(c => c.put(e.request, k)); } return n; })
      .catch(() => caches.match(e.request).then(r => r || caches.match('ground-station.html'))));
});
