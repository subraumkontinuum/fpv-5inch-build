// ---- storage helpers and offline map, loaded before the main script
// Leaflet: after the first online visit a copy is kept in this browser, so the map also works offline at the field
if (typeof L === 'undefined') {
  try {
    const js = localStorage.getItem('lib:leaflet.js'), css = localStorage.getItem('lib:leaflet.css');
    if (js) { (0, eval)(js); if (css) { const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st); } }
  } catch (e) {}
} else {
  try {
    if (!localStorage.getItem('lib:leaflet.js'))
      Promise.all(['js', 'css'].map(x => fetch(`https://unpkg.com/leaflet@1.9.4/dist/leaflet.${x}`).then(r => r.ok ? r.text() : Promise.reject())))
        .then(([js, css]) => { localStorage.setItem('lib:leaflet.js', js); localStorage.setItem('lib:leaflet.css', css); }).catch(() => {});
  } catch (e) {}
}
// IndexedDB: map tiles and recorded sessions (works for file:// pages in Chrome and Edge too)
const IDB = (() => {
  let dbp = null;
  const db = () => dbp || (dbp = new Promise((ok, no) => {
    if (!window.indexedDB) return no(new Error('no IndexedDB'));
    const r = indexedDB.open('fpv-ground-station', 2);
    r.onupgradeneeded = () => { for (const n of ['tiles', 'sessions', 'models', 'analyses', 'flights']) if (!r.result.objectStoreNames.contains(n)) r.result.createObjectStore(n); };
    r.onsuccess = () => { r.result.onversionchange = () => { r.result.close(); dbp = null; }; ok(r.result); }; r.onerror = () => no(r.error);
  }));
  const run = (store, mode, fn) => db().then(d => new Promise((ok, no) => {
    const tx = d.transaction(store, mode), req = fn(tx.objectStore(store));
    tx.oncomplete = () => ok(req && req.result); tx.onerror = () => no(tx.error);
  }));
  return {
    get: (s, k) => run(s, 'readonly', o => o.get(k)),
    put: (s, k, v) => run(s, 'readwrite', o => o.put(v, k)),
    del: (s, k) => run(s, 'readwrite', o => o.delete(k)),
    keys: s => run(s, 'readonly', o => o.getAllKeys()),
    count: s => run(s, 'readonly', o => o.count()),
    clear: s => run(s, 'readwrite', o => o.clear()),
  };
})();
// tile layer that keeps every tile it loads; offline it shows the kept ones
if (typeof L !== 'undefined') window.CachedTiles = L.TileLayer.extend({
  createTile(coords, done) {
    const img = document.createElement('img'); img.alt = ''; img.setAttribute('role', 'presentation');
    const url = this.getTileUrl(coords), key = `${this.options.cacheName}/${coords.z}/${coords.x}/${coords.y}`;
    const show = b => { const u = URL.createObjectURL(b); img.onload = () => { URL.revokeObjectURL(u); done(null, img); }; img.onerror = e => done(e, img); img.src = u; };
    const plain = () => { img.onload = () => done(null, img); img.onerror = e => done(e, img); img.src = url; };
    IDB.get('tiles', key).then(b => b ? show(b) : fetch(url).then(r => r.ok ? r.blob() : Promise.reject()).then(b2 => { IDB.put('tiles', key, b2).catch(() => {}); show(b2); }))
      .catch(plain);
    return img;
  }
});
