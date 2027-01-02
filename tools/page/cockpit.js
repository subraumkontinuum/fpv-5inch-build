// ---- the cockpit: every page has its fixed display; the front window gets all the room the screen has left
const DECK = window.DECK = (() => {
  const main = document.querySelector('main'), body = document.body.classList, store = $('pages'), pages = {}, now = {}, slots = {left: $('d_left'), mid: $('d_mid'), right: $('d_right')};
  for (const p of [...store.children]) pages[p.dataset.p] = p;
  const HOME = {mid: ['map', 'gyro', 'path', 'speed', 'trend', 'bat'], right: ['stk', 'mn', 'det', 'cam', 'rec', 'con']}, LEFT = ['sim', 'bat', 'stk'], ALL = ['sim', 'bat', 'map', 'gyro', 'path', 'speed', 'trend', 'stk', 'mn', 'det', 'cam', 'rec', 'con'];
  let want = {mid: 'map', right: 'stk', one: 'bat'}, key = '';
  try { Object.assign(want, JSON.parse(localStorage.getItem('deck') || '{}')); } catch (e) {}
  const wide = () => innerWidth >= 1320, tall = () => wide() && innerHeight >= 1050, there = p => p === 'sim' ? body.contains('game') : p === 'bat' ? !body.contains('novolt') : p === 'mn' ? !body.contains('sim') : true;
  const slotOf = p => Object.keys(slots).find(k => slots[k].contains(pages[p]));
  function show(p, keep) {
    const k = slotOf(p); if (!k) return; now[k] = p; const box = slots[k];
    for (const q of box.querySelectorAll('.pg')) q.hidden = q !== pages[p];
    for (const b of box.querySelectorAll('.keys button')) { b.classList.toggle('on', b.dataset.p === p); b.setAttribute('aria-pressed', b.dataset.p === p); }
    if (keep) { want[k === 'mid' && !wide() ? 'one' : k] = p; try { localStorage.setItem('deck', JSON.stringify(want)); } catch (e) {} }
    if (p === 'map') redraw();
  }
  const redraw = () => { if (typeof map !== 'undefined' && map) setTimeout(() => map.invalidateSize(), 40); };
  function arrange() {
    const w = wide(), k = [w, tall(), ...['game', 'sim', 'novolt'].map(c => body.contains(c))].join(); if (k === key) return; const game = body.contains('game') && !/^\w+,\w+,true/.test(key); key = k;
    let left = w ? LEFT.filter(there).slice(0, 1) : []; if (tall() && left[0] === 'bat') left.push('trend');            // a high screen: battery and curves together
    const plan = w ? {left, mid: HOME.mid, right: HOME.right} : {left, mid: ALL, right: []};
    for (const p in pages) store.append(pages[p]);
    for (const s in slots) {
      const list = plan[s].filter(p => there(p) && (s === 'left' || !left.includes(p))), box = slots[s], keys = box.querySelector('.keys'); box.hidden = !list.length;
      box.querySelector('.scr').append(...list.map(p => pages[p]));
      if (s === 'left') { keys.replaceChildren(Object.assign(document.createElement('span'), {textContent: list.map(p => pages[p].dataset.t || pages[p].dataset.n).join(', ').replace(', T', ', t')})); for (const p of list) pages[p].hidden = false; continue; }
      keys.replaceChildren(...list.map(p => { const b = document.createElement('button'); b.textContent = pages[p].dataset.n; b.dataset.p = p; b.onclick = () => show(p, true); return b; }));
      const first = want[s === 'mid' && !w ? 'one' : s]; if (list.length) show(!w && game && list.includes('sim') ? 'sim' : list.includes(first) ? first : list[0]);
    }
    fit();
  }
  // the picture's own shape decides: no black bands, and the displays share what is left
  function fit() {
    const v = $('vid'), game = body.contains('game'), ar = !game && $('vidcard').classList.contains('on') && v.videoWidth ? v.videoWidth / v.videoHeight : 16 / 9, set = (n, x) => { if (main.style.getPropertyValue(n) !== x) main.style.setProperty(n, x); };
    set('--ar', ar.toFixed(3)); redraw(); if (innerWidth < 900) return;
    const G = 10, W = document.documentElement.clientWidth - 2 * G, H = innerHeight - document.querySelector('header').offsetHeight - 2 * G, big = main.classList.contains('big'), w = wide() && !big, F = 16;
    const rest = $('coaming').offsetHeight + (game ? $('gamebar').offsetHeight : 0) + F, low = big ? 0 : Math.max(236, Math.min(330, H * 0.3)) + G, room = Math.max(280, H - low - rest);
    const most = W - (w ? 2 * (300 + G) : 320 + G) - F, pw = w ? Math.min(room * ar, most) : most, ph = Math.min(room, pw / ar);
    const top = big ? H : Math.max(ph + rest, Math.min(570, H - low)), under = Math.max(240, H - top - G);
    set('--pw', Math.round(pw + F) + 'px'); set('--top', Math.round(top) + 'px'); set('--low', Math.round(under) + 'px'); set('--pfd', Math.round(Math.min(2 * (under - 14) + 14, W * 0.42)) + 'px');
  }
  addEventListener('resize', () => { arrange(); fit(); });
  new MutationObserver(arrange).observe(document.body, {attributes: true, attributeFilter: ['class']});
  for (const e of ['loadedmetadata', 'resize']) $('vid').addEventListener(e, fit);
  if (window.ResizeObserver) { const r = new ResizeObserver(() => fit()); r.observe($('coaming')); r.observe($('gamebar')); r.observe(document.querySelector('header')); }
  arrange(); { const e = $('aitune'); let k = null; try { k = localStorage.getItem('aitune'); } catch (x) {} e.open = k == null ? tall() : k === '1'; e.addEventListener('toggle', () => { try { localStorage.setItem('aitune', e.open ? '1' : '0'); } catch (x) {} }); } return {show, fit};
})();
