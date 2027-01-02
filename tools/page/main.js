const $ = id => document.getElementById(id);
const TPWR = [0, 10, 25, 100, 500, 1000, 2000, 250, 50];   // ELRS power index -> mW
const HIST = 600;
const cellsOf = d => d.link === 'liftoff' || d.link === 'game' || !window.PROF ? (d.cells || 6) : (PROF.cells || d.cells || 6);                                          // 2 min at 5 Hz
const hist = {volt: [], amp: [], rqly: [], alt: []};
let armedSince = null, armedTotal = 0, home = null, minCell = null, maxAlt = null, maxSpd = null, lastFrames = -1;

let simNow = null;                                         // set while a recorded flight is replayed
const nowMs = () => simNow ?? Date.now();
// drawings outside the visible part of the page are skipped until they are scrolled into view
const HIDDEN = new WeakSet(), eye = window.IntersectionObserver ? new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? HIDDEN.delete(e.target) : HIDDEN.add(e.target)), {rootMargin: '80px'}) : null;
document.querySelectorAll('canvas').forEach(c => eye && eye.observe(c));
const inView = c => !HIDDEN.has(c);
// how often every display is really drawn, and how old the sticks on it are: shown under Connection
const RATE = window.RATE = {n: {}, hz: {}, age: null, period: 16.7, t: performance.now(), hit(k) { RATE.n[k] = (RATE.n[k] || 0) + 1; },
  // tight: this machine does not keep up with its screen. Then the instruments are drawn less often, because reading the quad and the radio comes first
  tight: false, gap: 16.7, last: 0, beat(t) { const d = t - RATE.last; RATE.last = t; if (d > 0 && d < 1000) RATE.gap += (d - RATE.gap) * 0.05; RATE.tight = RATE.gap > 1.4 * RATE.period; },
  old(ms) { if (ms >= 0 && ms < 2000) RATE.age = RATE.age == null ? ms : RATE.age + (ms - RATE.age) * 0.1; } };
setInterval(() => { const t = performance.now(), s = (t - RATE.t) / 1000; if (s < 0.9) return; RATE.hz = {}; for (const k in RATE.n) RATE.hz[k] = RATE.n[k] / s; RATE.n = {}; RATE.t = t;
  const e = $('rates'); if (!e || !e.clientWidth) return; const z = RATE.hz, per = v => v == null ? '–' : `${Math.round(v)} /s`, radio = z.lines != null;
  const rows = [['screen', per(1000 / RATE.period)], ['simulator', per(z.game)], ['camera picture', per(z.pic)], ['sticks', per(z.gr)], ['horizon', per(z.hz)], ['gyro', per(z.gyro)], ['AI looks', per(z.ai)], ['stick lines from the radio', per(z.lines)], ['sticks on screen after', radio && RATE.age != null ? `${Math.round(RATE.age)} ms` : '–']];
  if (!e.children.length) for (const [n] of rows) { const d = document.createElement('div'); d.className = 'row'; d.append(n, ' ', document.createElement('b')); e.append(d); } rows.forEach(([, v], i) => { const b = e.children[i].lastChild; if (b.textContent !== v) b.textContent = v; }); }, 1000);
// the refresh rate of this screen, measured once while the page has nothing to do yet
{ const l = []; let p = 0; const k = t => { if (p) l.push(t - p); p = t; if (l.length < 40) requestAnimationFrame(k); else RATE.period = Math.max(4, Math.min(34, l.sort((a, b) => a - b)[14])); }; requestAnimationFrame(k); }
const fmt = (v, d) => v == null ? '–' : Number(v).toFixed(d);
const cls = (el, c) => { el.classList.remove('ok', 'warn', 'bad'); if (c) el.classList.add(c); };
const pill = (el, text, c) => { el.textContent = text; el.className = 'pill' + (c ? ' ' + c : ''); };

// Map
// The map library comes from the internet; a copy kept in this browser (script gs-store) covers offline use
const HAS_MAP = typeof L !== 'undefined';
const map = HAS_MAP ? L.map('map', {zoomControl: true}).setView([50.0, 10.0], 15) : null;
const LAYERS = {};
// OpenStreetMap's own tile servers refuse pages opened as a file (no referrer), so use providers that allow it
if (HAS_MAP) {
  const TL = (u, o) => window.CachedTiles ? new CachedTiles(u, o) : L.tileLayer(u, o);
  const sat = TL('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    {maxZoom: 19, cacheName: 'sat', attribution: 'Imagery © Esri, Maxar, Earthstar Geographics'});
  const street = TL('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png',
    {maxZoom: 19, subdomains: 'abcd', cacheName: 'map', attribution: '© OpenStreetMap contributors © CARTO'});
  const pick = (() => { try { return localStorage.getItem('maplayer'); } catch (e) { return null; } })();
  Object.assign(LAYERS, {Satellite: sat, Map: street});
  (pick === 'Map' ? street : sat).addTo(map);
  L.control.layers({Satellite: sat, Map: street}, null, {position: 'topright'}).addTo(map);
  map.on('baselayerchange', e => { try { localStorage.setItem('maplayer', e.name); } catch (er) {} });
}
else $('map').innerHTML = '<p class="mute" style="padding:12px">Map needs internet (offline). Distance to home still works.</p>';
const track = HAS_MAP ? L.polyline([], {color: '#4aa8ff', weight: 3}).addTo(map) : null;
let quad = null, homeMk = null, centred = false;

function haversine(a, b) {
  const R = 6371000, r = Math.PI / 180, dLat = (b[0] - a[0]) * r, dLon = (b[1] - a[1]) * r;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

// Artificial horizon
function horizon(pitch, roll, hdg, d = {}) {
  const c = $('hz'); if (!inView(c)) return; RATE.hit('hz'); const x = c.getContext('2d'), w = c.width, h = c.height, cx = w / 2, cy = h / 2 - 14;
  const MONO = 'ui-monospace,"JetBrains Mono",Consolas,monospace';
  x.save(); x.clearRect(0, 0, w, h);
  // sky and ground
  x.save(); x.translate(cx, cy); x.rotate(-(roll || 0) * Math.PI / 180);
  const ppd = h / 70, off = (pitch || 0) * ppd;
  let gs = x.createLinearGradient(0, off - h, 0, off); gs.addColorStop(0, '#0b2649'); gs.addColorStop(1, '#3b8bd0');
  x.fillStyle = gs; x.fillRect(-w * 1.5, -3 * h + off, 3 * w, 3 * h);
  let gg = x.createLinearGradient(0, off, 0, off + h); gg.addColorStop(0, '#714c29'); gg.addColorStop(1, '#2a1c10');
  x.fillStyle = gg; x.fillRect(-w * 1.5, off, 3 * w, 3 * h);
  x.strokeStyle = '#fff'; x.lineWidth = 2.5; x.beginPath(); x.moveTo(-w * 1.5, off); x.lineTo(w * 1.5, off); x.stroke();
  // pitch ladder, clipped to the centre
  x.save(); x.beginPath(); x.rect(-w * 0.2, -h * 0.26, w * 0.4, h * 0.52); x.clip();
  x.strokeStyle = '#ffffffd8'; x.fillStyle = '#ffffffe0'; x.lineWidth = 2; x.font = `600 15px ${MONO}`;
  for (let p = -40; p <= 40; p += 5) {
    if (!p) continue;
    const y = off - p * ppd, l = p % 10 ? 30 : 64;
    x.beginPath(); x.moveTo(-l, y); x.lineTo(l, y); x.stroke();
    if (!(p % 10)) { x.textAlign = 'left'; x.fillText(p, l + 8, y + 5); x.textAlign = 'right'; x.fillText(p, -l - 8, y + 5); }
  }
  x.restore();
  // predicted flight line, drawn in the same angles as the pitch ladder (azimuth/elevation seen from the quad)
  if (PRED.last) drawPathLine(x, PRED.last, (az, el) => [az * ppd, off - el * ppd], w * 0.36, h * 0.40, 1);
  x.restore();
  // roll scale
  x.save(); x.translate(cx, cy); const R = h * 0.36; x.strokeStyle = '#ffffffc0'; x.lineWidth = 2;
  x.beginPath(); x.arc(0, 0, R, (-90 - 60) * Math.PI / 180, (-90 + 60) * Math.PI / 180); x.stroke();
  [-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60].forEach(a => { const t = (a - 90) * Math.PI / 180, k = a % 30 ? 10 : 18;
    x.beginPath(); x.moveTo(Math.cos(t) * R, Math.sin(t) * R); x.lineTo(Math.cos(t) * (R + k), Math.sin(t) * (R + k)); x.stroke(); });
  x.rotate(-(roll || 0) * Math.PI / 180); x.fillStyle = '#ffb340';
  x.beginPath(); x.moveTo(0, -R + 2); x.lineTo(-9, -R + 18); x.lineTo(9, -R + 18); x.closePath(); x.fill(); x.restore();
  // aircraft symbol
  x.save(); x.translate(cx, cy); x.strokeStyle = '#ffb340'; x.lineWidth = 6; x.lineCap = 'round'; x.lineJoin = 'round'; x.shadowColor = '#000a'; x.shadowBlur = 8;
  x.beginPath(); x.moveTo(-120, 0); x.lineTo(-44, 0); x.lineTo(-24, 18); x.moveTo(120, 0); x.lineTo(44, 0); x.lineTo(24, 18); x.stroke();
  x.fillStyle = '#ffb340'; x.beginPath(); x.arc(0, 0, 6, 0, 7); x.fill(); x.restore();
  // vertical tapes: speed (left) and height (right)
  const tape = (left, val, unit, step, labelEvery, fmtv, vs, trend) => {
    const tw = 104, th = h * 0.66, tx = left ? 26 : w - 26 - tw, ty = cy - th / 2, ppu = th / (step * 10);
    x.save(); x.fillStyle = 'rgba(6,10,16,.55)'; x.strokeStyle = '#ffffff30'; x.lineWidth = 1;
    x.beginPath(); x.roundRect ? x.roundRect(tx, ty, tw, th, 12) : x.rect(tx, ty, tw, th); x.fill(); x.stroke();
    x.beginPath(); x.rect(tx, ty, tw, th); x.clip();
    if (val != null) {
      const v0 = Math.floor((val - step * 6) / step) * step;
      x.strokeStyle = '#ffffffb0'; x.fillStyle = '#e9edf2'; x.font = `600 15px ${MONO}`;
      for (let v = v0; v <= val + step * 6; v += step) {
        const y = cy - (v - val) * ppu, major = Math.abs(v / labelEvery - Math.round(v / labelEvery)) < 1e-6;
        x.beginPath(); x.moveTo(left ? tx + tw - (major ? 16 : 9) : tx, y); x.lineTo(left ? tx + tw : tx + (major ? 16 : 9), y); x.stroke();
        if (major && (unit !== 'km/h' || v >= 0)) { x.textAlign = left ? 'right' : 'left'; x.fillText(fmtv(v), left ? tx + tw - 22 : tx + 22, y + 5); }
      }
    }
    // trend arrow: where the value will be in 4 s (magenta, like an airliner's speed trend)
    if (val != null && trend != null && Math.abs(trend - val) > step * 0.3) {
      const ty2 = cy - Math.max(-th / 2 + 4, Math.min(th / 2 - 4, (trend - val) * ppu)), ax = left ? tx + tw - 6 : tx + 6;
      x.strokeStyle = '#ff5cf0'; x.fillStyle = '#ff5cf0'; x.lineWidth = 3; x.beginPath(); x.moveTo(ax, cy); x.lineTo(ax, ty2); x.stroke();
      const dir = ty2 < cy ? 1 : -1; x.beginPath(); x.moveTo(ax, ty2); x.lineTo(ax - 6, ty2 + 9 * dir); x.lineTo(ax + 6, ty2 + 9 * dir); x.closePath(); x.fill();
    }
    x.restore();
    // value box
    const bw = tw + 14, bh = 40, bx = left ? tx - 4 : tx - 10, by = cy - bh / 2;
    x.save(); x.fillStyle = '#05080c'; x.strokeStyle = '#3fb4ff'; x.lineWidth = 2;
    x.beginPath(); if (left) { x.moveTo(bx, by); x.lineTo(bx + bw - 12, by); x.lineTo(bx + bw, cy); x.lineTo(bx + bw - 12, by + bh); x.lineTo(bx, by + bh); }
    else { x.moveTo(bx + bw, by); x.lineTo(bx + 12, by); x.lineTo(bx, cy); x.lineTo(bx + 12, by + bh); x.lineTo(bx + bw, by + bh); }
    x.closePath(); x.fill(); x.stroke();
    x.fillStyle = '#fff'; x.font = `700 22px ${MONO}`; x.textAlign = 'center'; x.fillText(val == null ? '–' : fmtv(val, true), bx + bw / 2 + (left ? -5 : 5), cy + 8);
    x.fillStyle = '#8793a3'; x.font = `600 12px ${MONO}`; x.fillText(unit, tx + tw / 2, ty - 8);
    x.restore();
    if (vs != null && !left) {   // vertical speed bar next to the height tape
      const vx = tx + tw + 8, vy = Math.max(-5, Math.min(5, vs)) / 5 * th / 2;
      x.save(); x.fillStyle = 'rgba(6,10,16,.55)'; x.fillRect(vx, ty, 10, th); x.fillStyle = vs >= 0 ? '#35d49a' : '#ffb340';
      x.fillRect(vx, Math.min(cy, cy - vy), 10, Math.abs(vy)); x.strokeStyle = '#ffffff40'; x.strokeRect(vx, ty, 10, th);
      x.fillStyle = '#e9edf2'; x.font = `600 12px ${MONO}`; x.textAlign = 'center'; x.fillText((vs >= 0 ? '▲' : '▼') + Math.abs(vs).toFixed(1), tx + tw / 2, ty + th + 18); x.restore();
    }
  };
  const P = PRED.last;
  tape(true, d.gspd_kmh, 'km/h', 1, 5, (v, big) => big ? v.toFixed(0) : String(Math.round(v)), null, P ? P.spdEnd * 3.6 : null);
  tape(false, d.alt, 'm', 0.5, 1, (v, big) => big ? v.toFixed(1) : String(Math.round(v)), d.vspd, P ? P.altEnd : null);
  // flight path vector: where the quad is actually going (drift sideways, climb or sink angle)
  if (P && P.speed > 1) {
    const fx = cx + Math.max(-w * 0.18, Math.min(w * 0.18, P.drift * ppd)), fy = cy - Math.max(-h * 0.25, Math.min(h * 0.25, (P.gamma - (pitch || 0)) * ppd));
    x.save(); x.strokeStyle = '#4dff9a'; x.lineWidth = 3; x.shadowColor = '#000'; x.shadowBlur = 6;
    x.beginPath(); x.arc(fx, fy, 11, 0, 7); x.moveTo(fx - 11, fy); x.lineTo(fx - 30, fy); x.moveTo(fx + 11, fy); x.lineTo(fx + 30, fy); x.moveTo(fx, fy - 11); x.lineTo(fx, fy - 22); x.stroke();
    x.restore();
  }
  // heading tape at the bottom
  const hw = w * 0.5, hh = 38, hx = cx - hw / 2, hy = h - hh - 6, ppdeg = hw / 90;
  x.save(); x.fillStyle = 'rgba(6,10,16,.6)'; x.strokeStyle = '#ffffff30';
  x.beginPath(); x.roundRect ? x.roundRect(hx, hy, hw, hh, 10) : x.rect(hx, hy, hw, hh); x.fill(); x.stroke(); x.beginPath(); x.rect(hx, hy, hw, hh); x.clip();
  if (hdg != null) {
    const H0 = ((hdg % 360) + 360) % 360; x.strokeStyle = '#ffffffb0'; x.fillStyle = '#e9edf2'; x.font = `600 13px ${MONO}`; x.textAlign = 'center';
    for (let a = Math.floor((H0 - 50) / 5) * 5; a <= H0 + 50; a += 5) {
      const px = cx + (a - H0) * ppdeg, n = ((a % 360) + 360) % 360, major = n % 10 === 0;
      x.beginPath(); x.moveTo(px, hy); x.lineTo(px, hy + (major ? 12 : 7)); x.stroke();
      if (n % 30 === 0) x.fillText({0: 'N', 90: 'E', 180: 'S', 270: 'W'}[n] || String(n / 10).padStart(2, '0'), px, hy + 30);
    }
  }
  x.restore();
  x.save(); x.fillStyle = '#05080c'; x.strokeStyle = '#3fb4ff'; x.lineWidth = 2; x.beginPath(); x.roundRect ? x.roundRect(cx - 34, hy - 30, 68, 28, 8) : x.rect(cx - 34, hy - 30, 68, 28); x.fill(); x.stroke();
  x.fillStyle = '#fff'; x.font = `700 17px ${MONO}`; x.textAlign = 'center'; x.fillText(hdg == null ? '–' : String(Math.round(((hdg % 360) + 360) % 360)).padStart(3, '0') + '°', cx, hy - 10); x.restore();
  // top line: mode, armed, attitude numbers
  x.save(); x.font = `700 15px ${MONO}`; x.textAlign = 'center';
  const top = [(d.mode || '–').replace('*', ''), d.mode && !String(d.mode).endsWith('*') && d.mode !== 'WAIT' ? 'ARMED' : 'DISARMED'];
  const pane = (px, py, pw) => { x.fillStyle = 'rgba(6,10,16,.62)'; x.beginPath(); x.roundRect ? x.roundRect(px, py, pw, 28, 9) : x.rect(px, py, pw, 28); x.fill(); };
  pane(12, 10, 168); x.textAlign = 'left'; x.fillStyle = '#e9edf2'; x.fillText(top[0], 24, 29);
  x.fillStyle = top[1] === 'ARMED' ? '#ff7a7a' : '#35d49a'; x.fillText(top[1], 84, 29);
  pane(w - 180, 10, 168); x.fillStyle = '#c9d3df'; x.font = `600 14px ${MONO}`; x.fillText(`P ${fmt(pitch, 0)}°  R ${fmt(roll, 0)}°`, w - 168, 29);
  x.restore();
  if (window.GSX) GSX.pfdPanes(x, w, h, hdg, d);
  x.restore();
}

// Sparkline
function chart(id, data, color, min, max) {
  const c = $(id), w = c.clientWidth, h = c.clientHeight; if (!w || !inView(c) || !window.fitCanvas) return;
  const x = fitCanvas(c);
  const v = data.filter(d => d != null);
  if (v.length < 2) return;
  let lo = min ?? Math.min(...v), hi = max ?? Math.max(...v);
  if (hi - lo < 1e-6) { hi += 1; lo -= 1; }
  x.strokeStyle = '#ffffff0d'; x.lineWidth = 1;
  for (const f of [0, .5, 1]) { x.beginPath(); x.moveTo(0, 2 + f * (h - 4)); x.lineTo(w, 2 + f * (h - 4)); x.stroke(); }
  const pts = [];
  data.forEach((d, i) => { if (d != null) pts.push([(HIST - data.length + i) / (HIST - 1) * w, h - 2 - (d - lo) / (hi - lo) * (h - 4)]); });
  const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, color + '55'); g.addColorStop(1, color + '00');
  x.beginPath(); pts.forEach(([px, py], i) => i ? x.lineTo(px, py) : x.moveTo(px, py));
  x.lineTo(pts[pts.length - 1][0], h); x.lineTo(pts[0][0], h); x.closePath(); x.fillStyle = g; x.fill();
  x.strokeStyle = color; x.lineWidth = 2; x.lineJoin = 'round'; x.beginPath(); pts.forEach(([px, py], i) => i ? x.lineTo(px, py) : x.moveTo(px, py)); x.stroke();
  const [lx, ly] = pts[pts.length - 1]; x.fillStyle = color; x.beginPath(); x.arc(lx - 2, ly, 3, 0, 7); x.fill();
  x.fillStyle = '#8793a3'; x.font = '11px ui-monospace,monospace';
  x.fillText(fmt(hi, 1), 4, 12); x.fillText(fmt(lo, 1), 4, h - 4);
}

// stick gimbals (mode 2: left = yaw/throttle, right = roll/pitch)
const SWN = {sa: ['SA', {'-1': 'safe', '1': 'ARMED'}], sb: ['SB', {'-1': 'off', '0': 'record', '1': 'mnvr'}], sc: ['SC', {'-1': '–', '0': 'turtle', '1': 'beeper'}], sd: ['SD', {'-1': '–', '1': 'rescue'}]};
function gimbal(id, x, y, txt) {
  const c = $(id); if (!inView(c)) return; RATE.hit(id); const key = [x, y, txt].join(); if (c._k === key) return; c._k = key; const g = c.getContext('2d'), W = c.width, H = c.height, m = 12;
  g.clearRect(0, 0, W, H);
  g.fillStyle = '#090c10'; g.strokeStyle = '#2e3743'; g.lineWidth = 1.5;
  g.beginPath(); g.roundRect ? g.roundRect(1, 1, W - 2, H - 2, 18) : g.rect(1, 1, W - 2, H - 2); g.fill(); g.stroke();
  g.strokeStyle = '#ffffff14'; g.beginPath(); g.moveTo(W / 2, m); g.lineTo(W / 2, H - m); g.moveTo(m, H / 2); g.lineTo(W - m, H / 2); g.stroke();
  g.strokeStyle = '#ffffff10'; g.strokeRect(W / 2 - (W / 2 - m) * 0.1, H / 2 - (H / 2 - m) * 0.1, (W - 2 * m) * 0.1, (H - 2 * m) * 0.1);
  if (x == null || y == null) return;
  const px = W / 2 + Math.max(-100, Math.min(100, x)) / 100 * (W / 2 - m), py = H / 2 - Math.max(-100, Math.min(100, y)) / 100 * (H / 2 - m);
  g.strokeStyle = '#3fb4ff55'; g.lineWidth = 2; g.beginPath(); g.moveTo(W / 2, H / 2); g.lineTo(px, py); g.stroke();
  const gr = g.createRadialGradient(px - 3, py - 3, 1, px, py, 11); gr.addColorStop(0, '#bfe8ff'); gr.addColorStop(1, '#3fb4ff');
  g.fillStyle = gr; g.shadowColor = '#3fb4ff'; g.shadowBlur = 12; g.beginPath(); g.arc(px, py, 9, 0, 7); g.fill(); g.shadowBlur = 0;
  g.fillStyle = '#8793a3'; g.font = '10px ui-monospace,monospace'; g.textAlign = 'center'; g.fillText(txt || `${x | 0} / ${y | 0}`, W / 2, H - 4);
}
function sticksUpdate(k) {
  const fresh = k && (nowMs() / 1000 - k.t) < 2;
  gimbal('gl', fresh ? k.rud : null, fresh ? k.thr : null, fresh ? `${k.rud} / thr ${Math.round((k.thr + 100) / 2)} %` : ''); gimbal('gr', fresh ? k.ail : null, fresh ? k.ele : null);
  const sk = fresh ? [k.sa, k.sb, k.sc, k.sd].join() : ''; if ($('sws')._k !== sk) { $('sws')._k = sk; $('sws').innerHTML = Object.entries(SWN).map(([key, [lab, names]]) => { const v = fresh ? k[key] : null;
    const txt = v == null ? '–' : key === 'sb' && v === 0 && (window.GAME && GAME.on || +(window.PROF || {}).cells === 1) ? 'Acro' : (names[String(v)] || (v > 0 ? 'down' : v < 0 ? 'up' : 'mid'));
    return `<div class="sw ${v == null ? '' : key === 'sa' && v > 0 ? 'arm' : v > 0 || (key === 'sc' && v === 0) ? 'on' : ''}">${lab}<small>${txt}</small></div>`; }).join(''); }
  const dk = fresh ? String(k.dial) : ''; if ($('dialv')._k !== dk) { $('dialv')._k = dk; $('dialv').textContent = fresh && k.dial != null ? k.dial + ' %' : '–'; $('dialbar').style.width = (fresh ? Math.max(0, Math.min(100, k.dial)) : 0) + '%'; $('stkmsg').style.display = fresh ? 'none' : ''; }
  if (fresh && k !== RATE.seen) { RATE.seen = k; if (k.at) RATE.old(performance.now() - k.at); }
}

// ---- flight path prediction: simple physics, updated with every telemetry sample
// A quad in Angle mode accelerates in the direction it tilts: a = g * tan(tilt), and air drag slows it: -k * v.
// The tilt comes from the attitude telemetry and, with USB-VCP = LUA, from the sticks (target tilt = stick % * angle limit),
// so the predicted path bends as soon as a stick moves, before the quad has fully tilted.
const PRED = {k: 0.25, angleLimit: 55, tau: 0.15, horizon: 4, last: null, prev: null};
const D2R = Math.PI / 180;
// how good is the prediction? remember where it said the quad would be in 2 s, compare when the time has come
PRED.checks = []; PRED.errs = [];
function predCheck(pts, d) {
  if (!d.track || !d.track.length || (d.gspd_kmh || 0) < 4) return;
  const [lat, lon] = d.track[d.track.length - 1], now = nowMs(), mLon = 111320 * Math.cos(lat * D2R);
  PRED.checks = PRED.checks.filter(c => {
    if (now < c.due) return true;
    if (now - c.due < 600) PRED.errs.push(Math.hypot((lat - c.lat) * 111320, (lon - c.lon) * mLon));
    if (PRED.errs.length > 40) PRED.errs.shift();
    return false;
  });
  if (!PRED.checks.length || now - PRED.checks[PRED.checks.length - 1].made > 250) {
    const [e, n] = pts[20] || pts[pts.length - 1];
    PRED.checks.push({made: now, due: now + 2000, lat: lat + n / 111320, lon: lon + e / mLon});
  }
}
// one prediction from a telemetry sample: params {k, angleLimit, tau}, wind [east, north] m/s, steps of 0.1 s
// drag pulls the velocity towards the wind (air velocity -> 0), tilt pushes: a = g * tan(tilt)
function simulate(d, prm, wind, steps, useSticks) {
  const yaw = (d.yaw ?? d.hdg ?? 0) * D2R, course = (d.hdg ?? d.yaw ?? 0) * D2R, v = d.gspd_kmh / 3.6;
  let vn = v * Math.cos(course), ve = v * Math.sin(course); const vz = d.vspd || 0, we = wind ? wind[0] : 0, wn = wind ? wind[1] : 0;
  const k = useSticks ? d.sticks : null;
  let pit = d.pitch, rol = d.roll;
  const tPit = k ? -k.ele / 100 * prm.angleLimit : pit, tRol = k ? k.ail / 100 * prm.angleLimit : rol;
  const yawRate = k ? k.rud / 100 * 200 : 0, dt = 0.1, f = Math.min(1, dt / prm.tau);
  const pts = [[0, 0, 0]]; let x = 0, y = 0, z = 0, hd = yaw;
  for (let i = 1; i <= steps; i++) {
    pit += (tPit - pit) * f; rol += (tRol - rol) * f; hd += yawRate * D2R * dt;
    const af = 9.81 * Math.tan(-pit * D2R), ar = 9.81 * Math.tan(rol * D2R);   // forward (nose down) and right
    const an = af * Math.cos(hd) - ar * Math.sin(hd), ae = af * Math.sin(hd) + ar * Math.cos(hd);
    vn += (an - prm.k * (vn - wn)) * dt; ve += (ae - prm.k * (ve - we)) * dt; x += ve * dt; y += vn * dt; z += vz * dt;
    pts.push([x, y, z]);
  }
  return {pts, vn, ve, yaw, course, v, vz};
}
function predict(d, check = true) {
  if (d.gspd_kmh == null || d.pitch == null || d.roll == null) return null;
  // stick -> tilt only holds in Angle mode; in Acro and in the simulator (flown in Acro) the attitude alone is used
  const angleMode = /^(ANGL|HOR|STAB|ALTH|POSH)/.test(d.mode || '');
  const useSticks = angleMode && d.sticks && (nowMs() / 1000 - d.sticks.t) < 2;
  const wind = window.GSX && GSX.wind();
  const S = simulate(d, PRED, wind, Math.round(PRED.horizon / 0.1), useSticks), pts = S.pts;
  const drift = S.v > 1 ? ((((S.course - S.yaw) / D2R) + 540) % 360) - 180 : 0;
  if (check) predCheck(pts, d);
  return {pts, alt0: d.alt || 0, speed: S.v, spdEnd: Math.hypot(S.vn, S.ve), altEnd: (d.alt || 0) + S.vz * PRED.horizon, drift,
    gamma: Math.atan2(S.vz, Math.max(S.v, 0.1)) / D2R, yaw: S.yaw, byStick: !!useSticks, wind: !!wind};
}
// predicted points -> azimuth/elevation (degrees) relative to the nose and the horizon
function pathAngles(P, dz = 0) {
  const out = [];
  P.pts.forEach(([e, n, u0], i) => {
    const u = u0 + dz;
    const f = n * Math.cos(P.yaw) + e * Math.sin(P.yaw), rt = e * Math.cos(P.yaw) - n * Math.sin(P.yaw), dist = Math.hypot(f, rt, u);
    if (i && f > 0.5 && dist > 1.5) out.push({t: i * 0.1, az: Math.atan2(rt, f) / D2R, el: Math.atan2(u, Math.hypot(f, rt)) / D2R, dist});
  });
  return out;
}
// draw the flight line: glowing magenta curve, dots at 1-4 s that shrink with distance
function drawPathLine(g, P, proj, maxX, maxY, scale) {
  // points steeper than 40 deg below the horizon are left out: right under the quad perspective has no useful shape
  const mk = dz => pathAngles(P, dz).filter(q => q.el > -40 && Math.abs(q.az) < 75).map(q => Object.assign(q, {xy: proj(q.az, q.el)}))
    .filter(q => q.xy && isFinite(q.xy[0]) && isFinite(q.xy[1]) && Math.abs(q.xy[0]) < maxX * 3 && Math.abs(q.xy[1]) < maxY * 4);
  const a = mk(0);
  g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
  // shadow of the path on the ground (height above ground = telemetry height): shows the curve in perspective
  if (P.alt0 > 1) {
    const sh = mk(-P.alt0);
    if (sh.length > 8) { g.setLineDash([6 * scale, 7 * scale]); g.strokeStyle = '#ff5cf080'; g.lineWidth = 2.5 * scale; g.beginPath(); sh.forEach((q, i) => i ? g.lineTo(...q.xy) : g.moveTo(...q.xy)); g.stroke(); g.setLineDash([]);
      }
  }
  if (a.length < 2) { g.restore(); return; }
  [[10 * scale, '#ff5cf033'], [4 * scale, '#ff5cf0']].forEach(([lw, col]) => {
    g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); a.forEach((q, i) => i ? g.lineTo(...q.xy) : g.moveTo(...q.xy)); g.stroke(); });
  // 1-4 s marks; one that would sit on the last drawn mark is left out (slow, or flying straight at the camera axis)
  let last = null;
  const marks = a.filter(q => Math.abs(q.t - Math.round(q.t)) < 0.05 && q.t >= 1);
  marks.forEach(q => {
    const rr = Math.max(3, Math.min(10, 60 / q.dist)) * scale;
    if (last && Math.hypot(q.xy[0] - last[0], q.xy[1] - last[1]) < 26 * scale) return;
    last = q.xy;
    g.fillStyle = '#ff5cf0'; g.strokeStyle = '#fff'; g.lineWidth = 1.5 * scale; g.beginPath(); g.arc(q.xy[0], q.xy[1], rr, 0, 7); g.fill(); g.stroke();
    g.font = `700 ${Math.round(12 * scale)}px ui-monospace,monospace`; g.textAlign = 'left';
    g.lineWidth = 3 * scale; g.strokeStyle = '#000a'; g.strokeText(Math.round(q.t) + 's', q.xy[0] + rr + 4, q.xy[1] + 4);   // readable on bright ground
    g.fillStyle = '#fff'; g.fillText(Math.round(q.t) + 's', q.xy[0] + rr + 4, q.xy[1] + 4);
  });
  g.restore();
}
// same line over the FPV video: camera looks forward with an uptilt, picture is the camera's field of view
const CAM = {tilt: 25, fov: 120};
function videoOverlay(d) {
  const v = $('vid'), c = $('vov'); if (!c || !v || !$('vidcard').classList.contains('on') || !inView(c) || !window.fitCanvas) return;
  const W = c.clientWidth, H = c.clientHeight, g = fitCanvas(c); if (!g) return;
  if (!PRED.last || !$('vovon').checked) return;
  // the visible picture inside the element (object-fit: contain)
  const vr = window.GAME && GAME.on ? 16 / 9 : (v.videoWidth || 4) / (v.videoHeight || 3), pw = Math.min(W, H * vr), ph = pw / vr, ox = (W - pw) / 2, oy = (H - ph) / 2;
  const fpx = (pw / 2) / Math.tan(CAM.fov / 2 * D2R), pitch = d.pitch || 0, roll = d.roll || 0;
  g.save(); g.beginPath(); g.rect(ox, oy, pw, ph); g.clip(); g.translate(ox + pw / 2, oy + ph / 2); g.rotate(-roll * D2R);
  drawPathLine(g, PRED.last, (az, el) => { const ev = el - pitch - CAM.tilt; return Math.abs(ev) > 80 ? null : [fpx * Math.tan(az * D2R), -fpx * Math.tan(ev * D2R)]; }, pw / 2, ph / 2, Math.max(0.7, pw / 700));
  g.restore();
}

function pathCard(P, d) {
  const c = $('fpath'); if (!c || !inView(c)) return; const g = c.getContext('2d'), W = c.width, H = c.height, cx = W / 2, cy = H * 0.72;
  g.clearRect(0, 0, W, H);
  const range = 40, ppm = (H * 0.66) / range;                       // heading-up view, 40 m ahead
  g.strokeStyle = '#ffffff14'; g.fillStyle = '#8793a3'; g.font = '10px ui-monospace,monospace'; g.textAlign = 'left';
  [10, 20, 30, 40].forEach(m => { g.beginPath(); g.arc(cx, cy, m * ppm, Math.PI, 2 * Math.PI); g.stroke(); g.fillText(m + ' m', cx + 3, cy - m * ppm + 11); });
  g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx, cy - range * ppm); g.stroke();
  if (P) {
    const rot = P.yaw;    // world (east, north) -> heading-up (right, ahead)
    g.strokeStyle = '#ff5cf0'; g.lineWidth = 3; g.setLineDash([7, 6]); g.beginPath();
    P.pts.forEach(([px, py], i) => { const X = px * Math.cos(rot) - py * Math.sin(rot), Y = px * Math.sin(rot) + py * Math.cos(rot);
      const sx = cx + X * ppm, sy = cy - Y * ppm; i ? g.lineTo(sx, sy) : g.moveTo(sx, sy); });
    g.stroke(); g.setLineDash([]);
    [1, 2, 3, 4].forEach(sec => { const [px, py] = P.pts[Math.round(sec / 0.1)] || P.pts[P.pts.length - 1];
      const X = px * Math.cos(rot) - py * Math.sin(rot), Y = px * Math.sin(rot) + py * Math.cos(rot);
      g.fillStyle = '#ff5cf0'; g.beginPath(); g.arc(cx + X * ppm, cy - Y * ppm, 3.5, 0, 7); g.fill(); g.fillStyle = '#e9edf2'; g.fillText(sec + 's', cx + X * ppm + 6, cy - Y * ppm + 3); });
  }
  g.fillStyle = '#3fb4ff'; g.beginPath(); g.moveTo(cx, cy - 12); g.lineTo(cx - 8, cy + 8); g.lineTo(cx, cy + 3); g.lineTo(cx + 8, cy + 8); g.closePath(); g.fill();
  $('fpinfo').textContent = !P ? 'needs speed and attitude telemetry' :
    `in ${PRED.horizon} s: ${(P.spdEnd * 3.6).toFixed(0)} km/h, ${Math.hypot(...P.pts[P.pts.length - 1].slice(0, 2)).toFixed(0)} m away, height ${P.altEnd.toFixed(1)} m` + (P.byStick ? ' · sticks included' : ' · attitude only')
    + (PRED.errs.length >= 5 ? ` · 2 s prediction off by ${[...PRED.errs].sort((a, b) => a - b)[PRED.errs.length >> 1].toFixed(1)} m (median)` : '');
}
const predLine = HAS_MAP ? L.polyline([], {color: '#ff5cf0', weight: 3, dashArray: '6 6'}).addTo(map) : null;
function predOnMap(P, d) {
  if (!predLine || !P || !d.track || !d.track.length) return;
  const [lat, lon] = d.track[d.track.length - 1], mLat = 111320, mLon = 111320 * Math.cos(lat * D2R);
  predLine.setLatLngs(P.pts.map(([e, n]) => [lat + n / mLat, lon + e / mLon]));
}

// annunciator strip (like a cockpit caution panel) and ring gauges
function annunciators(d) {
  const live = d.age != null && d.age < 2, cells = cellsOf(d), cell = d.volt ? d.volt / cells : null;
  const st = (v, warn, bad, lowIsBad = true) => v == null ? '' : lowIsBad ? (v < bad ? 'bad' : v < warn ? 'warn' : 'ok') : (v > bad ? 'bad' : v > warn ? 'warn' : 'ok');
  const sim = d.link === 'liftoff' || d.link === 'game', big = (v, u) => [v, u];
  const items = [
    ['Speed', d.gspd_kmh == null ? null : big(Math.round(d.gspd_kmh), 'km/h'), ''],
    ['Height', d.alt == null ? null : big(d.alt.toFixed(1), 'm'), ''],
    ['Climb', d.vspd == null ? null : big((d.vspd > 0.05 ? '+' : '') + d.vspd.toFixed(1), 'm/s'), ''],
    ['Per cell', cell == null ? null : big(cell.toFixed(2), 'V'), live ? st(cell, 3.6, 3.5) : ''],
    ['Time left', window.GSX && !sim ? big(($('tleft').textContent.match(/\d+:\d+/) || ['–'])[0], 'min') : null, ''],
    ['Link', d.rqly == null || sim ? null : big(d.rqly, '%'), live ? st(d.rqly, 70, 50) : ''],
    ['Gates', d.gates ? big(d.gates.taken, d.gates.touched || d.gates.missed ? `${d.gates.touched} touched, ${d.gates.missed} missed` : 'none touched') : null, d.gates && (d.gates.touched || d.gates.missed) ? 'warn' : 'ok'],
    ['Lap', d.gates && d.gates.last ? big(d.gates.last.toFixed(1), 's') : null, ''],
    ['Manoeuvre', d.mnvr ? big(d.mnvr.state === 'run' ? 'running' : d.mnvr.sb === 1 ? 'ready' : 'off', '') : null, d.mnvr && d.mnvr.state === 'run' ? 'warn' : ''],
  ];
  if (window.GSX) items.push(...GSX.annItems(d).map(([k, v, c]) => [k === 'ZONE' ? 'Limit used' : k, big(v, ''), c]));
  // each read-out keeps its element; only what changed is written
  const box = $('annun'), names = items.map(i => i[0]); for (const e of box.children) if (!names.includes(e.firstChild.textContent)) { e.hidden = true; e._k = null; }
  for (const [name, v, c] of items) {
    let e = box['_' + name]; if (!e) { if (!v || v[0] === '–' || v[0] === '') continue; e = box['_' + name] = document.createElement('div'); e.innerHTML = '<span></span><b><i style="font-style:normal"></i><small></small></b>'; e.firstChild.textContent = name; box.append(e); }
    const k = v ? v[0] + v[1] + c : ''; if (e._k === k) continue; e._k = k; e.hidden = !v || v[0] === '–' || v[0] === ''; if (e.hidden) continue; e.className = 'ann ' + c; const b = e.lastChild; b.firstChild.textContent = v[0]; b.lastChild.textContent = v[1]; }
}
function ring(id, frac, color, label) {
  const c = $(id), k = [frac && frac.toFixed(3), color].join(); if (!c || c._k === k) return; c._k = k; const g = c.getContext('2d'), W = c.width, r = W / 2 - 8;
  g.clearRect(0, 0, W, W); g.lineCap = 'round'; g.lineWidth = 9;
  const a0 = Math.PI * 0.75, a1 = Math.PI * 2.25;
  g.strokeStyle = '#ffffff12'; g.beginPath(); g.arc(W / 2, W / 2, r, a0, a1); g.stroke();
  if (frac != null) { g.strokeStyle = color; g.shadowColor = color; g.shadowBlur = 10; g.beginPath(); g.arc(W / 2, W / 2, r, a0, a0 + (a1 - a0) * Math.max(0, Math.min(1, frac))); g.stroke(); g.shadowBlur = 0; }
  g.fillStyle = '#e9edf2'; g.font = '700 17px ui-monospace,Consolas,monospace'; g.textAlign = 'center'; g.fillText(frac == null ? '–' : Math.round(frac * 100) + '%', W / 2, W / 2 + 4);
  g.fillStyle = '#8793a3'; g.font = '600 10px ui-monospace,Consolas,monospace'; g.fillText(label, W / 2, W / 2 + 20);
}
function rings(d) {
  const cells = cellsOf(d), cell = d.volt ? d.volt / cells : null, f = cell == null ? null : (cell - 3.3) / (4.2 - 3.3);
  ring('batring', f, f == null ? '#35d49a' : cell < 3.5 ? '#ff5d5d' : cell < 3.6 ? '#ffb340' : '#35d49a', 'charge');
  ring('lqring', d.rqly == null ? null : d.rqly / 100, d.rqly < 50 ? '#ff5d5d' : d.rqly < 70 ? '#ffb340' : '#3fb4ff', 'link');
}

const charts = {t: 0};
function update(d) {
  if (d.link === 'liftoff' && !MON.sim) { MON.sim = true; slog('Data: Liftoff simulator (live_telemetry.py --liftoff). Press Game window for the picture.', 'ok'); }
  const fast = performance.now() - FAST.t < 400;             // the fast lane draws attitude, sticks and overlays already
  if (!fast) sticksUpdate(d.sticks);
  const live = d.age != null && d.age < 2;
  if (live) MON.had = true; pill($('p_link'), live ? 'LIVE' : MON.had ? 'NO DATA' : 'NOT CONNECTED', live ? 'ok' : MON.had ? 'bad' : '');
  $('nodata').style.display = live || d.frames === 0 ? 'none' : 'block';

  const simulated = d.link === 'liftoff' || d.link === 'game'; document.body.classList.toggle('sim', simulated); document.body.classList.toggle('novolt', simulated && d.volt == null);
  // armed: Betaflight appends "*" to the mode text while disarmed
  const mode = d.mode || '';
  const armed = mode && !mode.endsWith('*') && !['WAIT', '!ERR', '!FS!'].includes(mode);
  pill($('p_arm'), mode ? (armed ? 'ARMED' : 'DISARMED') : '–', mode ? (armed ? 'bad' : 'ok') : '');
  pill($('p_mode'), mode ? mode.replace('*', '') : '–', mode === '!FS!' ? 'bad' : '');
  const now = nowMs();
  if (armed && live && armedSince == null) armedSince = now;
  if ((!armed || !live) && armedSince != null) { armedTotal += now - armedSince; armedSince = null; }
  const t = Math.floor((armedTotal + (armedSince ? now - armedSince : 0)) / 1000);
  $('timer').textContent = String(Math.floor(t / 60)).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0');

  // battery
  const cells = cellsOf(d), cell = d.volt != null ? d.volt / cells : null;
  $('volt').textContent = fmt(d.volt, 1);
  $('cell').textContent = cell == null ? '–' : fmt(cell, 2) + ' V';
  const cc = cell == null ? '' : cell < 3.5 ? 'bad' : cell < 3.7 ? 'warn' : 'ok';
  cls($('volt'), cc); cls($('cell'), cc);
  if (cell != null && d.amp != null && d.amp > 1) minCell = minCell == null ? cell : Math.min(minCell, cell);
  $('mincell').textContent = minCell == null ? '–' : fmt(minCell, 2) + ' V';
  const pct = cell == null ? 0 : Math.max(0, Math.min(100, (cell - 3.3) / (4.2 - 3.3) * 100));
  $('batbar').style.width = pct + '%'; $('batbar').style.background = `var(--${cc || 'ok'})`;
  $('amp').textContent = d.amp == null ? '–' : fmt(d.amp, 1) + ' A';
  $('mah').textContent = d.mah == null ? '–' : d.mah + ' mAh';

  // link
  $('rqly').textContent = d.rqly ?? '–';
  const lc = d.rqly == null ? '' : d.rqly < 50 ? 'bad' : d.rqly < 70 ? 'warn' : 'ok';
  cls($('rqly'), lc);
  $('lqbar').style.width = (d.rqly || 0) + '%'; $('lqbar').style.background = `var(--${lc || 'ok'})`;
  $('rssi').textContent = d.rssi1 == null ? '–' : d.rssi1 + (d.rssi2 == null ? '' : ' / ' + d.rssi2) + ' dBm';
  $('rsnr').textContent = d.rsnr == null ? '–' : d.rsnr + ' dB';
  $('tpwr').textContent = d.tpwr_mw != null ? d.tpwr_mw + ' mW' : d.tpwr_idx == null ? '–' : (TPWR[d.tpwr_idx] ?? '?') + ' mW';
  $('tqly').textContent = d.tqly == null ? '–' : d.tqly + ' %';

  // height
  $('alt').textContent = fmt(d.alt, 1);
  if (d.alt != null) maxAlt = maxAlt == null ? d.alt : Math.max(maxAlt, d.alt);
  $('maxalt').textContent = maxAlt == null ? '–' : fmt(maxAlt, 1) + ' m';
  $('vspd').textContent = d.vspd == null ? '–' : (d.vspd > 0.1 ? '▲ ' : d.vspd < -0.1 ? '▼ ' : '') + fmt(Math.abs(d.vspd), 1) + ' m/s';

  // GPS
  const sats = d.sats;
  pill($('p_gps'), 'GPS ' + (sats ?? '–'), sats == null ? '' : sats < 6 ? 'bad' : sats < 8 ? 'warn' : 'ok');
  $('gspd').textContent = d.gspd_kmh == null ? '–' : fmt(d.gspd_kmh, 0) + ' km/h';
  if (d.gspd_kmh != null) maxSpd = maxSpd == null ? d.gspd_kmh : Math.max(maxSpd, d.gspd_kmh);
  $('maxspd').textContent = maxSpd == null ? '–' : fmt(maxSpd, 0) + ' km/h';
  $('spdbig').textContent = fmt(d.gspd_kmh, 0); $('spdms').textContent = d.gspd_kmh == null ? '–' : fmt(d.gspd_kmh / 3.6, 1) + ' m/s';
  $('spdmax').textContent = $('maxspd').textContent;
  if (d.track && d.track.length) {
    const p = d.track[d.track.length - 1];
    if (!home && sats >= 6) { home = d.track[0]; if (HAS_MAP) homeMk = L.circleMarker(home, {radius: 7, color: '#fff', weight: 2, fillColor: '#35d49a', fillOpacity: 1}).bindTooltip('home').addTo(map); }
    if (HAS_MAP) {
      if (d.track.length !== TRK.drawn || TRK.reset) { if (d.track.length > TRK.drawn && !TRK.reset && d.track === TRK.pts) for (let i = TRK.drawn; i < d.track.length; i++) track.addLatLng(d.track[i]); else track.setLatLngs(d.track); TRK.drawn = d.track.length; TRK.reset = d.track.length >= 2000; }
      if (!quad) quad = L.circleMarker(p, {radius: 8, color: '#f5a623', fillOpacity: .9}).addTo(map); else quad.setLatLng(p);
      if (!centred) { map.setView(p, 17); centred = true; }
      else if (!map.getBounds().pad(-0.15).contains(p)) map.panTo(p);   // keep the quad in view
    }
    if (home) $('dist').textContent = fmt(haversine(home, p), 0) + ' m';
  }

  PRED.last = predict(d);
  if (!fast) { horizon(d.pitch, d.roll, d.yaw ?? d.hdg, d); videoOverlay(d); }
  annunciators(d); rings(d); pathCard(PRED.last, d); predOnMap(PRED.last, d);

  // history, one sample per new update
  if (d.frames !== lastFrames) {
    lastFrames = d.frames;
    for (const k in hist) { hist[k].push(d[k]); if (hist[k].length > HIST) hist[k].shift(); }
  }
  if (now - (charts.t || 0) > 900 || now < charts.t) { charts.t = now;          // the 2-minute curves: once a second
  chart('ch_volt', hist.volt, '#35d49a'); chart('ch_amp', hist.amp, '#ffb340');
  chart('ch_rqly', hist.rqly, '#3fb4ff', 0, 100); chart('ch_alt', hist.alt, '#b58cff'); }
  $('c_volt').textContent = d.volt == null ? '–' : fmt(d.volt, 1) + ' V';
  $('c_amp').textContent = d.amp == null ? '–' : fmt(d.amp, 1) + ' A';
  $('c_rqly').textContent = d.rqly == null ? '–' : d.rqly + ' %';
  $('c_alt').textContent = d.alt == null ? '–' : fmt(d.alt, 1) + ' m';

  manoeuvres(d.mnvr);
  if (window.GSX) GSX.update(d);
  $('foot').textContent = `${d.link ? ({lua: 'radio script (LUA)', liftoff: 'Liftoff simulator', game: 'built-in simulator', replay: 'replay'}[d.link] || 'telemetry mirror (CRSF)') + ' · ' : ''}frames ${d.frames} · CRC errors ${d.bad_crc} · log ${d.log} · ${cells}S`;
}

// Manoeuvres: commands go to live_telemetry.py, which writes them to the radio script over USB
const mnNames = ['', 'STEP', 'SQUARE', 'SPIN', 'CIRCLE', 'EIGHT', 'MACRO', 'TRI', 'PENTA', 'STAR', 'NOSESQ', 'SLALOM', 'ZIGZAG',
  'PENDUL', 'SWEEP', 'BRAKE', 'YAWSTEP', 'DRIFT', 'WAVE', 'YES', 'NO', 'MACRO-R',
  'DOUBLET', '3-2-1-1', 'PRBS', 'MULTISTEP', 'RAMP', 'SNAP', 'FF TEST', 'CROSS', 'YAW SWEEP', 'WINDROSE'];
// Demo mode: opened from the docs website (or with ?demo), the page simulates a quad instead of asking live_telemetry.py
// Three ways to get data:
//  1. served by live_telemetry.py on localhost -> fetch /data.json (unchanged)
//  2. any other way (file opened by double-click, docs website) + Chrome/Edge -> "Connect radio" talks to the Pocket over Web Serial
//  3. until then (or in browsers without Web Serial) -> demo with a simulated quad
const SERVED = !new URLSearchParams(location.search).has('demo') && /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname)
  && location.protocol.startsWith('http');
let DEMO = new URLSearchParams(location.search).has('demo') || (!SERVED && !(location.protocol === 'file:' && 'serial' in navigator));
const DEMO_TOTAL = [0, 1750, 1550, 750, 1010, 1810, 0, 1110, 1500, 1500, 2070, 800, 800, 950, 2150, 610, 950, 1150, 330, 330, 330, 0,
  870, 970, 1870, 1350, 1850, 750, 1750, 1950, 1350, 2350];
const demo = {t0: Date.now(), frames: 0, mah: 0, track: [], m: {state: 'idle', sel: 1, size: 20, elapsed: 0, total: 0, sb: 1, msg: 'demo: simulated quad', t: 0}, start: 0};
function demoNow() {
  const s = (Date.now() - demo.t0) / 1000, w = demo.m.state === 'run' ? Math.sin((Date.now() - demo.start) / 250) * demo.m.size * 0.6 : 0, t = Date.now() / 1000;
  return {pitch: +(-4 + w + 2 * Math.sin(s / 2)).toFixed(1), roll: +(2 + w / 2 + 3 * Math.sin(s / 3)).toFixed(1), yaw: +((s * 9) % 360).toFixed(1),
    sticks: {ail: Math.round(18 * Math.sin(t * 1.1)), ele: Math.round(14 * Math.sin(t * 0.7 + 1)), thr: Math.round(-26 + 6 * Math.sin(t * 0.5)), rud: Math.round(10 * Math.sin(t * 0.4)), dial: 50, sa: 1, sb: 1, sc: -1, sd: -1, t}};
}
function demoData() {
  const s = (Date.now() - demo.t0) / 1000, run = demo.m.state === 'run';
  if (run) {
    demo.m.elapsed = Math.round((Date.now() - demo.start) / 10);
    if (demo.m.elapsed >= demo.m.total) Object.assign(demo.m, {state: 'idle', elapsed: 0, msg: 'done'});
  }
  const amp = 9 + 3 * Math.sin(s / 3) + (run ? 4 : 0);
  demo.mah += amp * 0.2 / 3.6; demo.frames += 7;
  const a = s / 40, r = 0.00025 + 0.00004 * Math.sin(s / 7);
  const p = [50.0 + r * Math.sin(a), 10.0 + r * 1.6 * Math.cos(a)];
  demo.track.push(p); if (demo.track.length > 2000) demo.track.shift();
  return {age: 0.1, frames: demo.frames, bad_crc: 0, cells: 6, link: 'lua', log: 'demo (nothing saved)',
    volt: +(25.0 - s / 90 - amp / 25).toFixed(1), amp: +amp.toFixed(1), mah: Math.round(demo.mah), rqly: 97 + Math.round(Math.sin(s) * 2),
    rssi1: -52 - Math.round(3 * Math.sin(s / 5)), rssi2: -56, rsnr: 9, tpwr_mw: 25, tqly: 100, sats: 12,
    alt: +(5 + Math.sin(s / 6)).toFixed(1), vspd: +(Math.cos(s / 6) / 6).toFixed(2), gspd_kmh: +(10 + 4 * Math.sin(s / 4)).toFixed(0),
    mode: 'ANGL', track: demo.track, mnvr: Object.assign({}, demo.m, {t: Date.now() / 1000}), ...demoNow()};
}

// ---- status log: what the connection is doing, in plain words
const SLOG = [];
function slog(msg, cls = '') {
  const t = new Date().toTimeString().slice(0, 8);
  SLOG.push(`${t} ${msg}`); if (SLOG.length > 300) SLOG.shift();
  const box = $('slog'); if (!box) return;
  const d = document.createElement('div'); d.className = cls; d.innerHTML = `<span class="t">${t}</span> ` + msg.replace(/</g, '&lt;');
  box.appendChild(d); while (box.childNodes.length > 300) box.removeChild(box.firstChild);
  box.scrollTop = box.scrollHeight;
}
const MON = {first: null, crsf: false, lua: false, quad: false, nobattWarned: false, stall: false, sb: null, mstate: null, crc: 0, opened: 0};
setInterval(() => {                                 // watch the link and explain problems
  if (!WS.port) return;
  const st = WS.st, now = Date.now();
  if (!MON.first && now - MON.opened > 3000 && !MON.noData) { MON.noData = true; slog('No data from the radio after 3 s. On the radio: USB-VCP = LUA or Telemetry Mirror? Model with the manoeuvre script loaded?', 'warn'); }
  if (MON.lua && !MON.quad && now - MON.opened > 6000 && !MON.nobattWarned) { MON.nobattWarned = true; slog('Radio connected, but no flight values: quad on (battery in) and bound?', 'warn'); }
  if (st.last && now - st.last > 2000 && !MON.stall) { MON.stall = true; slog('Data stopped for more than 2 s (cable, radio menu or VCP mode changed?)', 'warn'); }
  if (st.last && now - st.last < 1000 && MON.stall) { MON.stall = false; slog('Data flowing again', 'ok'); }
  if (st.bad_crc > MON.crc + 20) { MON.crc = st.bad_crc; slog(`${st.bad_crc} damaged frames so far (loose cable or USB hub?)`, 'warn'); }
}, 1000);
$('logclear').onclick = () => { SLOG.length = 0; $('slog').innerHTML = ''; };
$('logsave').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([SLOG.join('\n') + '\n'], {type: 'text/plain'})); a.download = 'ground-station-log.txt'; a.click(); };

// ---- Web Serial: the same parser as live_telemetry.py, in the browser ----
const WS = {port: null, writer: null, buf: new Uint8Array(0), started: null,
  st: {frames: 0, bad_crc: 0, last: null, cells: 6, track: [], mnvr: null, link: null, log: 'in this browser (Save CSV)'}};
const TF = ['volt', 'amp', 'mah', 'bat_pct', 'rqly', 'rssi1', 'rssi2', 'rsnr', 'tpwr_mw', 'tqly', 'lat', 'lon',
  'sats', 'gspd_kmh', 'hdg', 'alt', 'vspd', 'pitch', 'roll', 'yaw', 'mode'];
function crc8(a) { let c = 0; for (const b of a) { c ^= b; for (let i = 0; i < 8; i++) c = c & 0x80 ? ((c << 1) ^ 0xD5) & 0xFF : (c << 1) & 0xFF; } return c; }
function wsTrack(u) {
  const st = WS.st;
  if (u.lat && (st.sats || 0) >= 4) {
    const t = st.track[st.track.length - 1];
    if (!t || t[0] !== u.lat || t[1] !== u.lon) { st.track.push([u.lat, u.lon]); if (st.track.length > 2000) st.track.shift(); }
  }
}
function wsApply(u, link) {
  Object.assign(WS.st, u); WS.st.frames++; WS.st.last = Date.now(); WS.st.link = link; wsTrack(u);
  if (link === 'crsf' && !MON.crsf) { MON.crsf = true; slog('Data: Telemetry Mirror (CRSF). Values only; for manoeuvres set USB-VCP = LUA.', 'ok'); }
  if (link === 'liftoff' && !MON.sim) { MON.sim = true; slog('Data: Liftoff simulator (via live_telemetry.py --liftoff)', 'ok'); }
  if (link === 'lua' && !MON.lua) { MON.lua = true; slog('Data: radio script (LUA). Values and manoeuvres from this page.', 'ok'); }
  if (u.volt > 1 && !MON.quad) { MON.quad = true; slog(`Quad telemetry arriving: ${u.volt.toFixed(1)} V${u.rqly != null ? ', link ' + u.rqly + ' %' : ''}`, 'ok'); }
}
function crsf(t, p) {
  const v = new DataView(p.buffer, p.byteOffset, p.byteLength), u = {}, deg = r => Math.round(r / 1e4 * 1800 / Math.PI) / 10;
  if (t === 0x08 && p.length >= 8) Object.assign(u, {volt: v.getUint16(0) / 10, amp: v.getUint16(2) / 10, mah: (p[4] << 16) | (p[5] << 8) | p[6], bat_pct: p[7]});
  else if (t === 0x14 && p.length >= 10) Object.assign(u, {rssi1: -p[0], rssi2: -p[1], rqly: p[2], rsnr: v.getInt8(3), rf_mode: p[5], tpwr_idx: p[6], tqly: p[8]});
  else if (t === 0x02 && p.length >= 15) Object.assign(u, {lat: v.getInt32(0) / 1e7, lon: v.getInt32(4) / 1e7, gspd_kmh: v.getUint16(8) / 10,
    hdg: v.getUint16(10) / 100, gps_alt: v.getUint16(12) - 1000, sats: p[14]});
  else if (t === 0x09 && p.length >= 2) { const r = v.getUint16(0); u.alt = r & 0x8000 ? r & 0x7FFF : (r - 10000) / 10; if (p.length >= 4) u.vspd = v.getInt16(2) / 100; }
  else if (t === 0x07 && p.length >= 2) u.vspd = v.getInt16(0) / 100;
  else if (t === 0x1E && p.length >= 6) Object.assign(u, {pitch: -deg(v.getInt16(0)), roll: deg(v.getInt16(2)), yaw: deg(v.getInt16(4))});
  else if (t === 0x21) { const z = p.indexOf(0); u.mode = String.fromCharCode(...(z < 0 ? p : p.subarray(0, z))); }
  if (Object.keys(u).length) { wsApply(u, 'crsf'); arrived(wsData()); }
}
function textLine(line) {
  const f = line.split(','), n = x => (x === '' || isNaN(+x)) ? null : +x;
  if (f[0] === 'T' && f.length >= TF.length + 1) {
    const u = {};
    TF.forEach((k, i) => { const x = f[i + 1].trim(); const val = k === 'mode' ? (x || null) : n(x); if (val !== null) u[k] = val; }); if (u.pitch) u.pitch = -u.pitch;          // Betaflight counts nose down as positive, this page nose up
    wsApply(u, 'lua'); arrived(wsData());
  } else if (f[0] === 'K' && f.length >= 10) {
    const v = f.slice(1, 14).map(n);
    WS.st.sticks = {out: v.length === 13 && !v.slice(9).includes(null) ? v.slice(9) : null, ail: v[0], ele: v[1], thr: v[2], rud: v[3], dial: v[4], sa: v[5], sb: v[6], sc: v[7], sd: v[8], t: Date.now() / 1000, at: performance.now()}; RATE.hit('lines'); arrived(wsData());
  } else if (f[0] === 'M' && f.length >= 8) {
    WS.st.mnvr = {state: f[1], sel: n(f[2]), size: n(f[3]), elapsed: n(f[4]), total: n(f[5]), sb: n(f[6]), msg: f.slice(7).join(',').trim(), t: Date.now() / 1000};
    if (!MON.lua) { MON.lua = true; slog('Data: radio script (LUA). Values and manoeuvres from this page.', 'ok'); }
    const m = WS.st.mnvr;
    if (m.sb !== MON.sb) { MON.sb = m.sb; slog(m.sb === 1 ? 'SB down: ready for manoeuvres' : m.sb === 0 ? 'SB middle (macro record position)' : 'SB up: manoeuvres off'); }
    if (m.state !== MON.mstate) { const was = MON.mstate; MON.mstate = m.state;
      if (m.state === 'run') slog(`Manoeuvre running (#${m.sel}, ${m.size} %)`, 'ok');
      else if (m.state === 'rec') slog('Recording a macro');
      else if (was) slog('Manoeuvre ended' + (m.msg ? ': ' + m.msg : ''), /abort|lost/.test(m.msg) ? 'warn' : ''); }
    WS.st.last = Date.now();
  }
}
function feed(chunk) {
  const b = new Uint8Array(WS.buf.length + chunk.length); b.set(WS.buf); b.set(chunk, WS.buf.length);
  let i = 0;
  while (b.length - i >= 4) {
    if ((b[i] === 0x54 || b[i] === 0x4D || b[i] === 0x4B) && b[i + 1] === 0x2C) {          // 'T,', 'M,' or 'K,'
      const j = b.indexOf(10, i);
      if (j < 0) { if (b.length - i > 512) { i++; continue; } break; }
      textLine(String.fromCharCode(...b.subarray(i, j)).trim()); i = j + 1; continue;
    }
    if (![0xC8, 0xEA, 0xEE, 0xEC].includes(b[i]) || b[i + 1] < 2 || b[i + 1] > 62) { i++; continue; }
    const len = b[i + 1];
    if (b.length - i < len + 2) break;
    const fr = b.subarray(i + 2, i + 2 + len);
    if (crc8(fr.subarray(0, len - 1)) === fr[len - 1]) { crsf(fr[0], fr.slice(1, len - 1)); i += len + 2; }
    else { WS.st.bad_crc++; i++; }
  }
  WS.buf = b.slice(i);
}
async function wsSend(line) {
  if (!WS.writer) return false;
  try { await WS.writer.write(new TextEncoder().encode(line)); return true; } catch (e) { return false; }
}
function stopDemo(why) {                             // a real source started: no more simulated quad
  if (!DEMO) return;
  DEMO = false; demo.track.length = 0; Object.assign(demo.m, {state: 'idle'});
  $('p_demo').textContent = 'NO SIM'; $('p_demo').title = 'Simulation stopped. Flight values come only from the radio (Connect radio) or live_telemetry.py; reload the page for the demo again.';
  slog(`Simulation stopped (${why}). Flight values: Connect radio, or live_telemetry.py --liftoff for Liftoff. Reload the page for the demo again.`, 'ok');
}
function wsData() {
  const d = Object.assign({}, WS.st);
  d.age = d.last == null ? null : (Date.now() - d.last) / 1000;
  return d;
}

setInterval(() => {                                   // heartbeat for PC-started manoeuvres + CSV rows, 5 per second
  if (!WS.port) return;
  wsSend('H\n');
}, 200);
async function wsOpen(port) {
  const info = port.getInfo ? port.getInfo() : {};
  slog(`Opening the port${info.usbVendorId ? ` (USB ${info.usbVendorId.toString(16)}:${(info.usbProductId || 0).toString(16)})` : ''} …`);
  try {
    await port.open({baudRate: 115200});
    Object.assign(MON, {first: null, crsf: false, lua: false, quad: false, nobattWarned: false, noData: false, stall: false, sb: null, mstate: null, crc: 0, opened: Date.now()});
    slog('Port open, waiting for data …', 'ok'); $('connhelp').open = false;
    WS.port = port; WS.writer = port.writable.getWriter(); WS.started = new Date();
    DEMO = false; $('p_demo').style.display = 'none';
    $('usbbtn').textContent = 'Radio connected'; $('usbbtn').disabled = true; $('csvbtn').style.display = '';
    port.addEventListener('disconnect', () => { WS.port = null; WS.writer = null; $('usbbtn').textContent = 'Reconnect radio'; $('usbbtn').disabled = false; slog('Radio disconnected (cable pulled or radio left USB Serial mode)', 'bad'); $('connhelp').open = true; });
    const reader = port.readable.getReader();
    while (true) { const {value, done} = await reader.read(); if (done) break; if (value) { if (!MON.first) { MON.first = Date.now(); slog(`First bytes after ${((MON.first - MON.opened) / 1000).toFixed(1)} s`); } feed(value); } }
  } catch (e) {
    const busy = /Failed to open|NetworkError/i.test(e.message + e.name), already = e.name === 'InvalidStateError';
    slog('Could not open the port: ' + e.message, 'bad');
    if (busy) slog('The port is used by another program, or its Windows driver did not start (yellow mark in the Device Manager, see the link above). Close Betaflight App, EdgeTX Companion, slicer software and other tabs of this page, replug the radio, try again. Still failing: try Microsoft Edge, or test with python tools/live_telemetry.py --port COMx.', 'warn');
    else if (already) slog('This page already has the port open: reload the page (F5) and connect again.', 'warn');
    else slog('Check: Pocket on, USB cable in, "USB Serial (VCP)" chosen on the radio, USB-VCP = LUA or Telemetry Mirror.', 'warn');
    $('connhelp').open = true;
  }
}
async function wsConnect() {
  let port;
  slog('Choose the radio in the browser list …');
  try { port = await navigator.serial.requestPort(); } catch (e) { slog('No port chosen (list closed). Nothing listed? Radio in "USB Serial (VCP)" mode, cable a data cable?', 'warn'); return; }
  if (DEMO) {                       // start clean: reload without the demo values, then reopen the port just allowed
    try { sessionStorage.setItem('radio', '1'); } catch (e) {}
    location.reload(); return;
  }
  wsOpen(port);
}
let wantRadio = false;
try { wantRadio = sessionStorage.getItem('radio') === '1'; sessionStorage.removeItem('radio'); } catch (e) {}
if (!SERVED && 'serial' in navigator && wantRadio) {
  DEMO = false;
  navigator.serial.getPorts().then(ps => { if (ps.length) wsOpen(ps[ps.length - 1]); });
}
if (!SERVED && 'serial' in navigator) $('usbbtn').style.display = '';
else if ('serial' in navigator) setInterval(() => { const d = window.GSX && GSX.d || {}; $('usbbtn').style.display = WS.port || !d.link && !d.ai_bridge ? '' : 'none'; }, 700);          // from live_telemetry.py: when that has no radio itself, the page can take it
$('usbbtn').onclick = wsConnect;
$('usbbtn2').onclick = wsConnect;
// opening message: how this page gets its data
if (SERVED) slog('Served by live_telemetry.py: data comes from the Python tool.', 'ok');
else if (!('serial' in navigator)) slog('This browser has no Web Serial (Firefox/Safari): demo only. Use Chrome or Edge for the radio.', 'warn');
else if (DEMO) slog('Demo with a simulated quad. Press Connect radio for the real Pocket.');
else slog('Ready. Follow the steps above, then press Connect radio.');
if (SERVED || !('serial' in navigator)) $('usbbtn2').style.display = 'none';


async function cmd(body) {
  if (WS.port) {
    const line = {start: `S,${body.n},${body.size}\n`, stop: 'X\n', record: 'R\n'}[body.cmd];
    if (!line || !await wsSend(line)) { $('mnmsg').textContent = 'not sent: radio not connected'; slog('Command not sent: radio not connected', 'bad'); }
    else slog({start: `Start sent: manoeuvre #${body.n}, ${body.size} %`, stop: 'Stop sent', record: 'Record sent'}[body.cmd]);
    return;
  }
  if (DEMO) {
    const m = demo.m;
    if (body.cmd === 'start' && m.state === 'idle') {
      Object.assign(m, {sel: body.n, size: body.size, total: DEMO_TOTAL[body.n] || 1000, elapsed: 0, state: DEMO_TOTAL[body.n] ? 'run' : 'idle',
        msg: DEMO_TOTAL[body.n] ? '' : 'record first'});
      demo.start = Date.now();
    } else if (body.cmd === 'stop') Object.assign(m, {state: 'idle', msg: 'stopped (PC)'});
    else if (body.cmd === 'record') Object.assign(m, {state: 'idle', msg: 'recording needs the real radio'});
    return;
  }
  try {
    const r = await (await fetch('/cmd', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})).json();
    if (!r.ok) $('mnmsg').textContent = 'not sent: ' + r.error;
  } catch (e) { $('mnmsg').textContent = 'not sent: tool stopped'; }
}
$('mnsize').oninput = () => $('mnsizev').textContent = $('mnsize').value + ' %';
$('mnstart').onclick = () => cmd({cmd: 'start', n: +$('mnsel').value, size: +$('mnsize').value});
$('mnstop').onclick = () => cmd({cmd: 'stop'});
$('mnrec').onclick = () => cmd({cmd: $('mnrec').dataset.rec ? 'stop' : 'record'});
document.addEventListener('keydown', e => { if (window.GAME && GAME.on) return; const typing = e.target.closest && e.target.closest('input,textarea,select,button,summary'); if (e.code === 'Escape' || (e.code === 'Space' && !typing)) { e.preventDefault(); cmd({cmd: 'stop'}); } });
function manoeuvres(m) {
  const on = m && (Date.now() / 1000 - m.t) < 2;
  const st = on ? m.state : null;
  ['mnstart', 'mnrec', 'mnsel', 'mnsize'].forEach(id => $(id).disabled = !on || st !== 'idle' && !(id === 'mnrec' && st === 'rec'));
  $('mnstop').disabled = !on;
  $('mnrec').textContent = st === 'rec' ? 'Stop recording' : 'Record macro';
  $('mnrec').dataset.rec = st === 'rec' ? '1' : '';
  if (!on) {
    $('mnstate').textContent = 'radio script not connected (USB-VCP = LUA)';
    pill($('mnsb'), 'SB –', ''); $('mnbar').style.width = '0'; $('mntime').textContent = ''; return;
  }
  pill($('mnsb'), m.sb === 1 ? 'SB ready' : m.sb === 0 ? 'SB middle' : 'SB up', m.sb === 1 ? 'ok' : '');
  $('mnstate').textContent = st === 'run' ? 'running ' + mnNames[m.sel] + ' · ' + m.size + ' %' : st === 'rec' ? 'recording macro' : 'idle';
  cls($('mnstate'), st === 'run' ? 'warn' : st === 'rec' ? 'bad' : '');
  const pct = st === 'run' && m.total ? Math.min(100, m.elapsed / m.total * 100) : 0;
  $('mnbar').style.width = pct + '%'; $('mnbar').style.background = 'var(--warn)';
  $('mntime').textContent = st === 'run' ? (m.elapsed / 100).toFixed(1) + ' / ' + (m.total / 100).toFixed(1) + ' s' : '';
  $('mnmsg').textContent = st === 'run' ? 'Space / Esc = stop · SB up or a stick = stop' : m.msg || (m.sb !== 1 ? 'flip SB down to allow a start' : 'sticks centred, then Start');
}

// Optional FPV video: the Skydroid receiver is a USB camera (UVC); the browser may use it on localhost
let stream = null;
// a file that belongs to the page: next to it, or from the website when the page was opened by double-click
const HOMEPAGE = 'https://subraumkontinuum.github.io/fpv-5inch-build/demo/', ownFile = async name => { for (const b of location.protocol === 'file:' ? [HOMEPAGE] : ['', ...(location.href.startsWith(HOMEPAGE) ? [] : [HOMEPAGE])]) { const r = await fetch(b + name).catch(() => null); if (r && r.ok && !/html/.test(r.headers.get('content-type') || '')) return r; } return null; };
const SRC = window.SRC = {kind: ''};                    // where the picture comes from: camera, screen, dji, file, game
const store = (k, v) => { try { if (v !== undefined) localStorage.setItem(k, v); return localStorage.getItem(k); } catch (e) { return null; } };
async function listCams() {
  const devs = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput');
  const want = store('cam');
  $('vsel').innerHTML = devs.map((d, i) => `<option value="${d.deviceId}">${d.label || 'camera ' + (i + 1)}</option>`).join('')
    + (navigator.mediaDevices.getDisplayMedia ? '<option value="screen">Screen or window (simulator) …</option>' : '');
  const pick = devs.find(d => d.deviceId === want) || devs.find(d => /skydroid|uvc|usb|video/i.test(d.label));
  if (pick) $('vsel').value = pick.deviceId;
  else if (!devs.length && $('vsel').querySelector('option[value=screen]')) $('vsel').value = 'screen';   // no camera: offer the simulator window
}
// the picture is the front window; what went wrong with it stands in the window itself
function showVideo(on, err) { $('vidcard').classList.toggle('on', on); $('verr').hidden = !err; $('verr').textContent = err || ''; if (window.DECK) DECK.fit(); }
function stopVideo() { if (window.COP && COP.tape) COP.tape.close(); if (window.GAME) GAME.stop(); if (window.DJI && DJI.on) DJI.stop(); if (window.FILM) FILM.stop(); SRC.kind = ''; if (stream) stream.getTracks().forEach(t => t.stop()); stream = null; }
async function startVideo() {
  stopVideo(); const id = $('vsel').value;
  try {
    if (id === 'screen') {                             // the simulator window: Liftoff in windowed or borderless mode
      stream = await navigator.mediaDevices.getDisplayMedia({video: {frameRate: {ideal: 60}, width: {max: 1920}, height: {max: 1200}}, audio: false, selfBrowserSurface: 'exclude'});   // more pixels only cost time
      stream.getVideoTracks()[0].addEventListener('ended', () => { showVideo(true, 'The window is gone. Press Game window to choose it again.'); });
    } else
    stream = await navigator.mediaDevices.getUserMedia({video: id ? {deviceId: {exact: id}, width: {ideal: 1280}} : true, audio: false});
    $('vid').srcObject = stream; SRC.kind = id === 'screen' ? 'screen' : 'camera';
    if (!id) await listCams();                       // labels appear only after the first permission
    const st = stream.getVideoTracks()[0].getSettings();
    $('vinfo').textContent = `${st.width}×${st.height} @ ${Math.round(st.frameRate || 0)} fps`;
    if (id !== 'screen') { store('cam', st.deviceId || id); store('video', 'on'); } else store('video', 'off');   // a window must be picked again after a reload
    showVideo(true); $('vbtn').textContent = 'Stop picture';
    stopDemo(id === 'screen' ? 'game window as video' : 'camera as video');
  } catch (e) {
    showVideo(true, (id === 'screen' ? 'No window: ' : 'No camera: ') + e.message + (id === 'screen' ? '' : '. Is the receiver plugged in? Does another app use it?')); $('vinfo').textContent = '–';
  }
}
$('vbtn').onclick = async () => {
  if ($('vidcard').classList.contains('on')) {
    stopVideo(); showVideo(false); $('vbtn').textContent = 'Camera'; store('video', 'off');
  } else { if (!$('vsel').options.length) await listCams(); await startVideo(); }
};
$('vsel').onchange = startVideo;
$('vwin').onclick = async () => {                   // straight to the window picker, without asking for a camera first
  if (!navigator.mediaDevices || !navigator.mediaDevices.getDisplayMedia) { showVideo(true, 'This browser cannot show another window. Use Chrome or Edge on a PC.'); return; }
  if (!$('vsel').querySelector('option[value=screen]')) await listCams();
  $('vsel').value = 'screen'; await startVideo();
};
$('novex').onclick = async () => { await FILM.example(); if (window.DETECT && !DETECT.on) DETECT.set(true); };
for (const id of ['cambr', 'camct']) $(id).oninput = () => { const a = +$('cambr').value, b = +$('camct').value; $('vid').style.filter = a === 100 && b === 100 ? '' : `brightness(${a}%) contrast(${b}%)`; };
$('vbig').onclick = () => { $('vbig').textContent = document.querySelector('main').classList.toggle('big') ? 'Smaller' : 'Bigger'; DECK.fit(); };
for (const b of document.querySelectorAll('#novid button[data-for]')) { b.onclick = () => $(b.dataset.for).click(); if (b.dataset.for === 'vwin') b.hidden = !(navigator.mediaDevices && navigator.mediaDevices.getDisplayMedia); }
if (navigator.mediaDevices && store('video') === 'on') listCams().then(startVideo);

// the flown track: the tool sends only the points this page does not have yet
const TRK = {n: 0, pts: [], drawn: 0, reset: true};
// fast lane state, see below
const FAST = {d: null, n: 0, t0: 0, t: -1e9, hz: 0, drawn: true};
async function tick() {
  if (window.RP && RP.on) { update(RP.data()); return; }
  if (window.GAME && GAME.on) { update(GAME.data()); return; }
  if (WS.port || (!SERVED && !DEMO)) { update(wsData()); return; }
  if (DEMO) { update(demoData()); return; }
  if (tick.busy) return; tick.busy = true;
  try { const d = await (await fetch('/data.json?t=' + TRK.n)).json();
    if (d.track_from != null) { if (d.track_from !== TRK.n) { TRK.pts = []; TRK.reset = true; } TRK.pts.push(...d.track); TRK.n = d.track_n; if (TRK.pts.length > 2000) TRK.pts.splice(0, TRK.pts.length - 2000); d.track = TRK.pts; }
    update(d); if (MON.toolDown) { MON.toolDown = false; slog('Python tool reachable again', 'ok'); } }
  catch (e) { pill($('p_link'), 'TOOL STOPPED', 'bad'); if (!MON.toolDown) { MON.toolDown = true; slog('Python tool not reachable: is live_telemetry.py still running?', 'bad'); } }
  tick.busy = false;
}
if (DEMO) $('p_demo').style.display = '';
document.body.classList.toggle('served', SERVED);
document.addEventListener('click', e => { const m = document.querySelector('.menu[open]'); if (m && !m.contains(e.target)) m.open = false; });
setInterval(tick, 200); tick();
// fast lane: attitude, sticks and the flight line over the video are drawn with the next picture of the screen after a new value came in,
// not with the 5 updates per second that fill the cards, charts, map and recording
function arrived(d) {
  if (window.GAME && GAME.on) return;
  FAST.d = d; FAST.n++; const now = FAST.t = performance.now(); if (now - FAST.t0 > 1000) { FAST.hz = FAST.n * 1000 / (now - FAST.t0 || 1); FAST.n = 0; FAST.t0 = now; }
  if (FAST.drawn) { FAST.drawn = false; requestAnimationFrame(fastDraw); }   // at most once per screen frame
}
function fastDraw() {
  FAST.drawn = true;
  const base = window.GSX && GSX.d; if (!base || !FAST.d || (window.RP && RP.on)) return;
  const d = Object.assign({}, base, FAST.d, {track: base.track});
  PRED.last = predict(d, false); videoOverlay(d); GSX.fast(d); const now = performance.now();
  if (!RATE.tight || now - (FAST.slow || 0) > 48) { FAST.slow = now; sticksUpdate(d.sticks); horizon(d.pitch, d.roll, d.yaw ?? d.hdg, d); }
}
// the demo and a replay have no lines coming in: they move with the screen
(function smooth() { if (!DEMO) return; requestAnimationFrame(smooth); if (document.hidden) return; if (!(window.RP && RP.on) && !(window.GAME && GAME.on) && window.GSX && GSX.d) { FAST.d = demoNow(); FAST.t = performance.now(); FAST.drawn = false; fastDraw(); } })();
if (SERVED && window.EventSource) {
  const es = new EventSource('/stream');
  es.onmessage = e => {
    let d; try { d = JSON.parse(e.data); } catch (err) { return; }
    if (d.sticks) { d.sticks.at = performance.now() - Math.max(0, (Date.now() / 1000 - d.sticks.t) * 1000); if (d.sticks.t !== FAST.st) { FAST.st = d.sticks.t; RATE.hit('lines'); } }
    arrived(d);
  };
}
