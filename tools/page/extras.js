// ---- Profiles, voice, flight time left, limits, wind, recording, replay, auto-tune, offline map, HUD, night look
(() => {
const MONO = 'ui-monospace,"JetBrains Mono",Consolas,monospace';
const jget = k => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } };
const jset = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
const isArmed = d => { const m = d.mode || ''; return !!m && !m.endsWith('*') && !['WAIT', '!ERR', '!FS!'].includes(m); };
const lastPos = d => d.track && d.track.length ? d.track[d.track.length - 1] : null;
const bearing = (a, b) => { const r = D2R, y = Math.sin((b[1] - a[1]) * r) * Math.cos(b[0] * r),
  x = Math.cos(a[0] * r) * Math.sin(b[0] * r) - Math.sin(a[0] * r) * Math.cos(b[0] * r) * Math.cos((b[1] - a[1]) * r); return (Math.atan2(y, x) / r + 360) % 360; };
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const download = (name, text, type) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type})); a.download = name; a.click(); };
const stamp = t => { const d = new Date(t), z = x => String(x).padStart(2, '0'); return `${d.getFullYear()}${z(d.getMonth() + 1)}${z(d.getDate())}-${z(d.getHours())}${z(d.getMinutes())}`; };

// ===== craft profiles =====
const PDEF = {
  velox: {name: 'Velox 5in', cells: 6, cap: 1300, use: 80, cellv: '3.6 / 3.5', tilt: 25, fov: 120, angle: 55, k: 0.25, tau: 0.15, maxDist: 300, maxAlt: 120},
  argus: {name: 'Argus 5in', cells: 6, cap: 1300, use: 80, cellv: '3.6 / 3.5', tilt: 25, fov: 120, angle: 55, k: 0.25, tau: 0.15, maxDist: 300, maxAlt: 120},
  meteor: {name: 'Meteor75', cells: 1, cap: 680, use: 80, cellv: '3.6 / 3.5', tilt: 15, fov: 160, angle: 35, k: 0.6, tau: 0.1, maxDist: 0, maxAlt: 0},
  game: {name: 'Simulator', cells: 6, cap: 1300, use: 80, cellv: '3.6 / 3.5', tilt: 20, fov: 120, angle: 55, k: 0.3, tau: 0.12, maxDist: 0, maxAlt: 0},
  liftoff: {name: 'Liftoff (sim)', cells: 6, cap: 1300, use: 80, cellv: '3.6 / 3.5', tilt: 30, fov: 120, angle: 55, k: 0.25, tau: 0.15, maxDist: 0, maxAlt: 0},
};
let PROFS = jget('profiles');
if (!PROFS) PROFS = JSON.parse(JSON.stringify(PDEF));
Object.keys(PDEF).forEach(k => { if (!(k in PROFS)) PROFS[k] = JSON.parse(JSON.stringify(PDEF[k])); });   // new default profiles
if (PROFS.game.name === 'Built-in simulator') PROFS.game.name = PDEF.game.name;   // too long for the list
let pid = localStorage.getItem('profile') in PROFS ? localStorage.getItem('profile') : 'velox', pickedByHand = false;
const cellV = p => { const m = String(p.cellv || '').match(/([\d.]+)\D+([\d.]+)/); return m ? [+m[1], +m[2]] : [3.6, 3.5]; };
function applyProfile() {
  const p = window.PROF = PROFS[pid];
  Object.assign(CAM, {tilt: +p.tilt, fov: +p.fov}); Object.assign(PRED, {k: +p.k, angleLimit: +p.angle, tau: +p.tau});
  $('camtilt').value = CAM.tilt; $('camfov').value = CAM.fov;
  $('profsel').innerHTML = Object.entries(PROFS).map(([k, v]) => `<option value="${k}">${v.name.replace(/</g, '')}</option>`).join('');
  $('profsel').value = pid; jset('profiles', PROFS); localStorage.setItem('profile', pid);
  $('zonetxt').textContent = [+p.maxDist && p.maxDist + ' m', +p.maxAlt && p.maxAlt + ' m high'].filter(Boolean).join(' · ') || 'off';
  zoneCircle(); windReset();
}
$('profsel').onchange = () => { pid = $('profsel').value; pickedByHand = true; applyProfile(); slog(`Profile: ${PROF.name}`); };
['camtilt', 'camfov'].forEach(id => $(id).onchange = () => { PROF.tilt = +$('camtilt').value || 0; PROF.fov = +$('camfov').value || 120; applyProfile(); });
$('profedit').onclick = () => {
  const f = $('profform'); Object.entries(PROF).forEach(([k, v]) => { if (f.elements[k]) f.elements[k].value = v; });
  $('profdel').disabled = pid in PDEF; $('profdlg').showModal();
};
$('profdlg').addEventListener('close', () => {
  const how = $('profdlg').returnValue, f = $('profform');
  if (how === 'del' && !(pid in PDEF)) { delete PROFS[pid]; pid = 'velox'; }
  else if (how === 'save' || how === 'new') {
    const p = {}; Object.keys(PDEF.velox).forEach(k => { const v = f.elements[k].value; p[k] = k === 'name' || k === 'cellv' ? v : +v; });
    if (how === 'new') { pid = 'p' + Date.now().toString(36); if (p.name === PROF.name) p.name += ' (copy)'; }
    PROFS[pid] = p;
  } else return;
  applyProfile();
});

// ===== voice =====
const V = {on: localStorage.getItem('voice') === 'on', last: {}};
function say(txt, key, gap = 20000) {
  if (!V.on || !window.speechSynthesis) return;
  const n = Date.now(); if (key) { if (V.last[key] && n - V.last[key] < gap) return; V.last[key] = n; }
  const u = new SpeechSynthesisUtterance(txt); u.lang = 'en-US'; u.rate = 1.05; speechSynthesis.speak(u);
}
window.speak = say;
const voiceBtn = () => { $('voicebtn').textContent = V.on ? 'Voice on' : 'Voice off'; $('voicebtn').classList.toggle('on', V.on); };
$('voicebtn').onclick = () => { V.on = !V.on; localStorage.setItem('voice', V.on ? 'on' : 'off'); voiceBtn(); if (!window.speechSynthesis) slog('This browser cannot speak (no speech synthesis).', 'warn'); else if (V.on) say('Voice on'); else speechSynthesis.cancel(); };
function sayStatus() {
  const d = G.d || {}, p = lastPos(d), parts = [];
  if (d.alt != null) parts.push(`height ${Math.round(d.alt)} meters`);
  if (home && p) parts.push(`distance ${Math.round(haversine(home, p))} meters`);
  if (d.volt != null) parts.push(`battery ${(d.volt / cellsOf(d)).toFixed(1)} volts per cell`);
  if (G.left != null) parts.push(G.left > 0 ? `${Math.max(0, Math.round(G.left / 60))} minutes left` : 'land now');
  const was = V.on; V.on = true; say(parts.join(', ') || 'no data'); V.on = was;
}
document.addEventListener('keydown', e => {
  if (e.target.closest('input,select,textarea,dialog')) return;
  if (e.key === 's' || e.key === 'S') sayStatus();
  if (e.key === 'Escape' && !$('hud').hidden) hudOff();
  if (RP.on && e.key === ' ') { e.preventDefault(); RP.toggle(); }
  if (RP.on && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) RP.seek(RP.t + (e.key === 'ArrowLeft' ? -5000 : 5000));
});

// ===== state per update: time left, limits, callouts =====
const G = {d: null, ampAvg: null, lastT: null, armed: false, armT: 0, live: false, lowSince: null, landSince: null, gpsOk: false, minuteSaid: false, left: null};
let zone = null;
function zoneCircle() {
  if (!HAS_MAP) return; if (zone) { map.removeLayer(zone); zone = null; }
  if (home && +PROF.maxDist) zone = L.circle(home, {radius: +PROF.maxDist, color: '#ff5d5d', weight: 2, dashArray: '8 6', fill: false, interactive: false}).addTo(map);
}
function zoneState(d) {
  const p = lastPos(d), dist = home && p ? haversine(home, p) : null;
  const fd = +PROF.maxDist && dist != null ? dist / PROF.maxDist : 0, fa = +PROF.maxAlt && d.alt != null ? d.alt / PROF.maxAlt : 0;
  return {dist, fd, fa, f: Math.max(fd, fa)};
}
function callouts(d) {
  const t = nowMs(), live = d.age != null && d.age < 2, armed = isArmed(d) && live, cells = cellsOf(d), cell = d.volt != null ? d.volt / cells : null;
  const [warnV, landV] = cellV(PROF);
  if (armed && !G.armed) { G.armT = t; G.minuteSaid = false; say('Armed', 'arm', 3000); }
  if (!armed && G.armed && live) { const s = (t - G.armT) / 1000; say(`Disarmed. Flight time ${Math.floor(s / 60)} minutes ${Math.round(s % 60)}`, 'disarm', 3000); }
  G.armed = armed;
  if (G.live && !live && !DEMO) say('Telemetry lost', 'tlm', 15000);
  G.live = live; if (!live) return;
  G.lowSince = cell != null && cell < warnV ? (G.lowSince ?? t) : null; G.landSince = cell != null && cell < landV ? (G.landSince ?? t) : null;
  if (G.landSince && t - G.landSince > 3000) say('Land now', 'land', 15000);
  else if (G.lowSince && t - G.lowSince > 3000) say('Battery low', 'low', 30000);
  if (d.rqly != null && armed) { if (d.rqly < 50) say('Link critical', 'lq', 8000); else if (d.rqly < 70) say('Link low', 'lq', 20000); }
  if (d.sats != null && d.link !== 'liftoff' && d.link !== 'game') { if (d.sats >= 6) G.gpsOk = true; else if (G.gpsOk) { G.gpsOk = false; say('GPS lost', 'gps', 20000); } }
  const z = zoneState(d);
  if (z.fd >= 1) say('Distance limit', 'zd', 10000); else if (z.fd >= 0.9) say('Approaching distance limit', 'zd9', 30000);
  if (z.fa >= 1) say('Height limit', 'za', 10000);
  if (armed && G.left != null && G.left < 60 && G.left > 0 && !G.minuteSaid) { G.minuteSaid = true; say('One minute left'); }
}
function timeLeft(d) {
  const t = nowMs();
  if (d.amp != null && d.amp > 1) {
    const dt = G.lastT ? Math.min(2, (t - G.lastT) / 1000) : 0.2;
    G.ampAvg = G.ampAvg == null ? d.amp : G.ampAvg + (d.amp - G.ampAvg) * Math.min(1, dt / 20);
  }
  G.lastT = t;
  if (d.mah == null || !G.ampAvg) { G.left = null; return '–'; }
  const mahLeft = PROF.cap * PROF.use / 100 - d.mah;
  G.left = mahLeft * 3.6 / G.ampAvg;
  return mahLeft <= 0 ? `land now (${PROF.use} % used)` : `≈ ${mmss(G.left)} to ${PROF.use} %`;
}

// ===== wind from drift: steady flight means tilt push = drag on the air speed, so wind = ground velocity - push / drag =====
const W = {e: 0, n: 0, sum: 0, prev: null, ae: 0, an: 0};
function windReset() { Object.assign(W, {e: 0, n: 0, sum: 0, prev: null, ae: 0, an: 0}); }
function windStep(d) {
  if (d.gspd_kmh == null || d.hdg == null || d.pitch == null || d.roll == null || !isArmed(d)) { W.prev = null; return; }
  const t = nowMs() / 1000, v = d.gspd_kmh / 3.6, c = d.hdg * D2R, vn = v * Math.cos(c), ve = v * Math.sin(c);
  const p = W.prev; W.prev = {t, vn, ve}; if (!p) return;
  const dt = t - p.t; if (dt < 0.05 || dt > 1.5) return;
  W.an += ((vn - p.vn) / dt - W.an) * 0.4; W.ae += ((ve - p.ve) / dt - W.ae) * 0.4;   // smoothed measured acceleration
  if (v > 6 || Math.abs(d.pitch) > 35 || Math.abs(d.roll) > 35 || Math.hypot(W.an, W.ae) > 2.5) return;   // slow, steady flight only
  const yaw = (d.yaw ?? d.hdg) * D2R, af = 9.81 * Math.tan(-d.pitch * D2R), ar = 9.81 * Math.tan(d.roll * D2R);
  const pn = af * Math.cos(yaw) - ar * Math.sin(yaw), pe = af * Math.sin(yaw) + ar * Math.cos(yaw);
  let wn = vn - (pn - W.an) / PRED.k, we = ve - (pe - W.ae) / PRED.k; const m = Math.hypot(wn, we); if (m > 20) { wn *= 20 / m; we *= 20 / m; }
  const a = Math.min(1, dt / (W.sum < 10 ? 3 : 15)); W.n += (wn - W.n) * a; W.e += (we - W.e) * a; W.sum += dt;
}
const windNow = () => W.sum >= 8 ? [W.e, W.n] : null;

// ===== flight display extras: home arrow and wind, bottom corners =====
function arrow(x, cx, cy, r, ang, col) {
  x.save(); x.translate(cx, cy); x.strokeStyle = '#ffffff40'; x.lineWidth = 1.5; x.beginPath(); x.arc(0, 0, r, 0, 7); x.stroke();
  x.rotate(ang * D2R); x.fillStyle = col; x.beginPath(); x.moveTo(0, -r + 2); x.lineTo(r * 0.55, r * 0.6); x.lineTo(0, r * 0.25); x.lineTo(-r * 0.55, r * 0.6); x.closePath(); x.fill(); x.restore();
}
function pfdPanes(x, w, h, hdg, d) {
  const ph = 44, py = h - ph - 6, pane = px => { x.fillStyle = 'rgba(6,10,16,.62)'; x.beginPath(); x.roundRect ? x.roundRect(px, py, 178, ph, 9) : x.rect(px, py, 178, ph); x.fill(); };
  x.save(); x.textAlign = 'left';
  const p = lastPos(d), hd = hdg ?? 0;
  pane(12); x.fillStyle = '#8793a3'; x.font = `600 11px ${MONO}`; x.fillText('HOME', 62, py + 17);
  if (home && p && haversine(home, p) > 2) {
    arrow(x, 36, py + ph / 2, 16, bearing(p, home) - hd, '#35d49a');
    x.fillStyle = '#fff'; x.font = `700 17px ${MONO}`; x.fillText(Math.round(haversine(home, p)) + ' m', 62, py + 37);
  } else { x.fillStyle = '#8793a3'; x.font = `600 14px ${MONO}`; x.fillText(home ? 'here' : 'no home yet', 62, py + 36); }
  const wv = windNow(); pane(w - 190); x.fillStyle = '#8793a3'; x.font = `600 11px ${MONO}`; x.fillText('WIND (est.)', w - 140, py + 17);
  if (wv) {
    const sp = Math.hypot(...wv), to = (Math.atan2(wv[0], wv[1]) / D2R + 360) % 360;
    if (sp > 0.5) arrow(x, w - 166, py + ph / 2, 16, to - hd, '#7cc4ff');
    x.fillStyle = '#fff'; x.font = `700 15px ${MONO}`; x.fillText(`${sp.toFixed(1)} m/s` + (sp > 0.5 ? ` ${String(Math.round((to + 180) % 360)).padStart(3, '0')}°` : ''), w - 140, py + 37);
  } else { x.fillStyle = '#8793a3'; x.font = `600 13px ${MONO}`; x.fillText('fly slowly', w - 140, py + 36); }
  x.restore();
}
function annItems(d) {
  if (!+PROF.maxDist && !+PROF.maxAlt) return [];
  const z = zoneState(d), live = d.age != null && d.age < 2;
  return [['ZONE', !home ? '–' : z.f >= 1 ? 'OUT' : Math.round(z.f * 100) + ' %', !live || !home ? '' : z.f >= 1 ? 'bad' : z.f >= 0.9 ? 'warn' : 'ok']];
}

// ===== recording =====
const RF = ['t', 'lat', 'lon', 'sats', 'alt', 'vspd', 'gspd_kmh', 'hdg', 'pitch', 'roll', 'yaw', 'volt', 'amp', 'mah', 'rqly', 'rssi1', 'tpwr_mw', 'mode', 'ail', 'ele', 'thr', 'rud', 'sb', 'ai_rud', 'ai_ele', 'ai_ail'];
const newRec = () => ({id: Date.now(), frames: [], lastF: -1, saved: 0, src: '', maxDist: 0, maxAlt: 0});
let REC = newRec();
function record(d) {
  if (RP.on || d.age == null || d.age >= 2 || d.frames === REC.lastF) return;
  REC.lastF = d.frames; REC.src = DEMO ? 'demo' : d.link === 'liftoff' ? 'Liftoff' : d.link === 'game' ? 'built-in simulator' : SERVED ? 'Python tool' : 'radio (USB)';
  const p = lastPos(d), k = d.sticks && (nowMs() / 1000 - d.sticks.t) < 2 ? d.sticks : {};
  const r = Object.assign({}, d, {t: Date.now(), lat: d.lat ?? (p && p[0]), lon: d.lon ?? (p && p[1]), ail: k.ail, ele: k.ele, thr: k.thr, rud: k.rud, sb: k.sb,
    ai_rud: window.COP && COP.out ? COP.out.rud : null, ai_ele: window.COP && COP.out ? COP.out.ele : null, ai_ail: window.COP && COP.out ? COP.out.ail : null});
  REC.frames.push(RF.map(f => r[f] == null ? null : r[f])); if (REC.frames.length > 100000) REC.frames.shift();
  if (home && p) REC.maxDist = Math.max(REC.maxDist, haversine(home, p)); if (d.alt != null) REC.maxAlt = Math.max(REC.maxAlt, d.alt);
  $('csvbtn').style.display = '';
}
const recMeta = r => ({id: r.id, start: r.frames.length ? r.frames[0][0] : r.id, end: r.frames.length ? r.frames[r.frames.length - 1][0] : r.id, n: r.frames.length, src: r.src, profile: PROF.name, maxDist: Math.round(r.maxDist), maxAlt: +r.maxAlt.toFixed(1)});
async function recSave(force) {
  if (DEMO || REC.frames.length < 25 || (!force && REC.frames.length === REC.saved)) return;
  REC.saved = REC.frames.length;
  try {
    await IDB.put('sessions', 'f:' + REC.id, {fields: RF, frames: REC.frames}); await IDB.put('sessions', 'm:' + REC.id, recMeta(REC));
    const metas = (await IDB.keys('sessions')).filter(k => String(k).startsWith('m:')).sort();
    for (const k of metas.slice(0, Math.max(0, metas.length - 15))) { await IDB.del('sessions', k); await IDB.del('sessions', 'f:' + k.slice(2)); }
    sesList();
  } catch (e) { if (!REC.warned) { REC.warned = true; slog('Cannot keep sessions in this browser (storage blocked); use the export buttons.', 'warn'); } }
}
setInterval(recSave, 15000);
window.addEventListener('pagehide', () => recSave(true));
const sesObj = r => ({start: r.frames.length ? r.frames[0][0] : Date.now(), fields: RF, frames: r.frames, src: r.src});
const toObjs = s => s.frames.map(a => { const o = {}; s.fields.forEach((f, i) => o[f] = a[i]); return o; });
function exportCSV(s) {
  const cols = s.fields.filter(f => f !== 't');
  download(`telemetry-${stamp(s.start)}.csv`, ['time,' + cols.join(',')].concat(toObjs(s).map(o => new Date(o.t).toISOString() + ',' + cols.map(c => o[c] == null ? '' : String(o[c]).replace(/,/g, ' ')).join(','))).join('\n') + '\n', 'text/csv');
}
function exportGPX(s) {
  const pts = toObjs(s).filter(o => o.lat && o.lon);
  if (!pts.length) { slog('No GPS positions in this session, GPX not written.', 'warn'); return; }
  download(`flight-${stamp(s.start)}.gpx`, `<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="FPV ground station" xmlns="http://www.topografix.com/GPX/1/1">\n<trk><name>FPV flight ${new Date(s.start).toISOString().slice(0, 16)}</name><trkseg>\n`
    + pts.map(o => `<trkpt lat="${o.lat.toFixed(7)}" lon="${o.lon.toFixed(7)}">${o.alt != null ? `<ele>${o.alt.toFixed(1)}</ele>` : ''}<time>${new Date(o.t).toISOString()}</time></trkpt>`).join('\n')
    + '\n</trkseg></trk>\n</gpx>\n', 'application/gpx+xml');
}
const exportJSON = s => download(`session-${stamp(s.start)}.json`, JSON.stringify(s), 'application/json');
$('csvbtn').onclick = $('expcsv').onclick = () => exportCSV(sesObj(REC));
$('expgpx').onclick = () => exportGPX(sesObj(REC));
$('expjson').onclick = () => exportJSON(sesObj(REC));
$('recnew').onclick = async () => { await recSave(true); REC = newRec(); slog('New session started.'); };
async function sesList() {
  let metas = [];
  try { const ks = (await IDB.keys('sessions')).filter(k => String(k).startsWith('m:')).sort().reverse(); metas = await Promise.all(ks.map(k => IDB.get('sessions', k))); } catch (e) {}
  $('seslist').innerHTML = metas.length ? '<tr><th>start</th><th>length</th><th>max</th><th></th></tr>' + metas.map(m => `<tr><td>${new Date(m.start).toLocaleString([], {dateStyle: 'short', timeStyle: 'short'})}<br><span class="mute">${m.src || ''}</span></td>
    <td>${mmss((m.end - m.start) / 1000)}</td><td>${m.maxDist} m · ${m.maxAlt} m</td><td style="white-space:nowrap"><button data-a="play" data-id="${m.id}">Replay</button> <button data-a="csv" data-id="${m.id}">CSV</button> <button data-a="gpx" data-id="${m.id}">GPX</button> <button data-a="del" data-id="${m.id}">×</button></td></tr>`).join('')
    : '<tr><td class="mute">Sessions are kept here automatically (last 15) once data comes in.</td></tr>';
  $('seslist').querySelectorAll('button').forEach(b => b.onclick = async () => {
    const id = +b.dataset.id;
    if (b.dataset.a === 'del') { if (!confirmDel(b)) return; await IDB.del('sessions', 'm:' + id); await IDB.del('sessions', 'f:' + id); sesList(); return; }
    const s = await IDB.get('sessions', 'f:' + id), m = await IDB.get('sessions', 'm:' + id); if (!s) return; s.start = m.start;
    if (b.dataset.a === 'csv') exportCSV(s); else if (b.dataset.a === 'gpx') exportGPX(s); else RP.load(toObjs(s), `session ${new Date(m.start).toLocaleString([], {dateStyle: 'short', timeStyle: 'short'})}`);
  });
}
sesList();

// ===== replay =====
const RP = window.RP = {on: false, f: [], i: 0, t: 0, t0: 0, t1: 0, playing: true, speed: 1, name: '', track: [], tIdx: [], last: 0, drag: false};
function resetStats() {
  home = null; if (homeMk && HAS_MAP) map.removeLayer(homeMk); homeMk = null;
  minCell = maxAlt = maxSpd = null; armedSince = null; armedTotal = 0; centred = false; lastFrames = -1;
  for (const k in hist) hist[k].length = 0; PRED.checks = []; PRED.errs = [];
  if (track) track.setLatLngs([]); if (predLine) predLine.setLatLngs([]);
  windReset(); zoneCircle(); Object.assign(G, {ampAvg: null, lastT: null, armed: false, live: false, lowSince: null, landSince: null, gpsOk: false, left: null});
}
RP.load = (frames, name) => {
  frames = frames.filter(f => f.t != null && isFinite(f.t)).sort((a, b) => a.t - b.t);
  if (frames.length < 2) { slog('Nothing to replay in ' + name, 'warn'); return; }
  Object.assign(RP, {on: true, f: frames, name, t0: frames[0].t, t1: frames[frames.length - 1].t, playing: true, track: [], tIdx: []});
  frames.forEach(f => { if (f.lat && f.lon) RP.track.push([f.lat, f.lon]); RP.tIdx.push(RP.track.length); });
  document.body.classList.add('replay'); $('rpbar').hidden = false; $('rpname').textContent = name; $('rpplay').textContent = 'Pause';
  showTab('live'); RP.seek(RP.t0); slog(`Replay: ${name} (${mmss((RP.t1 - RP.t0) / 1000)})`, 'ok');
};
RP.seek = t => {
  RP.t = Math.max(RP.t0, Math.min(RP.t1, t)); RP.last = Date.now(); resetStats();
  const f = RP.f; let i = 0, armedFrom = null;
  for (; i < f.length && f[i].t <= RP.t; i++) {             // rebuild the session values up to here
    const o = f[i], cells = PROF.cells || 6;
    if (!home && o.lat && (o.sats == null || o.sats >= 6)) home = [o.lat, o.lon];
    if (o.volt != null && o.amp > 1) minCell = Math.min(minCell ?? 99, o.volt / cells);
    if (o.alt != null) maxAlt = Math.max(maxAlt ?? -1e9, o.alt); if (o.gspd_kmh != null) maxSpd = Math.max(maxSpd ?? 0, o.gspd_kmh);
    const a = isArmed(o); if (a && armedFrom == null) armedFrom = o.t; if (!a && armedFrom != null) { armedTotal += o.t - armedFrom; armedFrom = null; }
  }
  armedSince = armedFrom; RP.i = Math.max(0, i - 1);
  for (const k in hist) hist[k].push(...f.slice(Math.max(0, i - HIST), i).map(o => o[k]));
  if (home && HAS_MAP) homeMk = L.circleMarker(home, {radius: 7, color: '#fff', weight: 2, fillColor: '#35d49a', fillOpacity: 1}).bindTooltip('home').addTo(map);
  zoneCircle();
};
RP.toggle = () => { RP.playing = !RP.playing; RP.last = Date.now(); if (RP.playing && RP.t >= RP.t1) RP.seek(RP.t0); $('rpplay').textContent = RP.playing ? 'Pause' : 'Play'; };
RP.data = () => {
  const n = Date.now(); if (RP.playing && !RP.drag) RP.t += (n - RP.last) * RP.speed; RP.last = n;
  if (RP.t >= RP.t1) { RP.t = RP.t1; if (RP.playing) { RP.playing = false; $('rpplay').textContent = 'Play'; } }
  while (RP.i < RP.f.length - 1 && RP.f[RP.i + 1].t <= RP.t) RP.i++;
  const o = RP.f[RP.i]; simNow = o.t;
  if (!RP.drag) $('rpseek').value = Math.round((RP.t - RP.t0) / Math.max(1, RP.t1 - RP.t0) * 1000);
  $('rptime').textContent = `${mmss((RP.t - RP.t0) / 1000)} / ${mmss((RP.t1 - RP.t0) / 1000)}`;
  return Object.assign({}, o, {age: 0, frames: RP.i, bad_crc: 0, cells: PROF.cells || 6, link: 'replay', log: RP.name, mnvr: null,
    track: RP.track.slice(0, RP.tIdx[RP.i]), sticks: o.ail != null ? {ail: o.ail, ele: o.ele, thr: o.thr, rud: o.rud, sb: o.sb, t: o.t / 1000} : null});
};
RP.close = () => { RP.on = false; simNow = null; resetStats(); document.body.classList.remove('replay'); $('rpbar').hidden = true; slog('Replay closed, back to live data.'); };
$('rpplay').onclick = RP.toggle; $('rpclose').onclick = RP.close;
$('rpspeed').onchange = () => { RP.speed = +$('rpspeed').value; };
$('rpseek').oninput = () => { RP.drag = true; RP.seek(RP.t0 + $('rpseek').value / 1000 * (RP.t1 - RP.t0)); };
$('rpseek').onchange = () => { RP.drag = false; RP.last = Date.now(); };
// files: session JSON from this page, CSV from this page or from live_telemetry.py
function parseCSV(txt) {
  const lines = txt.split(/\r?\n/).filter(Boolean), head = lines[0].split(',').map(h => h.trim());
  return lines.slice(1).map(l => { const v = l.split(','), o = {};
    head.forEach((h, i) => { const x = v[i]; if (x === undefined || x === '' || x === 'None') return; o[h] = h === 'mode' || h === 'rf_mode' ? x : h === 'time' ? x : +x; });
    o.t = Date.parse(o.time); return o; });
}
$('rpfile').onchange = async () => {
  const f = $('rpfile').files[0]; if (!f) return; const txt = await f.text(); $('rpfile').value = '';
  try {
    if (/^\s*\{/.test(txt)) { const s = JSON.parse(txt); RP.load(toObjs(s), f.name); }
    else RP.load(parseCSV(txt), f.name);
  } catch (e) { slog(`Cannot read ${f.name}: ${e.message}`, 'bad'); }
};
// blackbox: attitude from the gyro (Betaflight axes: roll + = right wing down, pitch + = nose down, yaw + = nose left), height from the baro
function bblFrames(d) {
  const c = d.col, n = d.n, T = d.time, g = [0, 1, 2].map(i => c[`gyroADC[${i}]`]), rc = [0, 1, 2, 3].map(i => c[`rcCommand[${i}]`]);
  if (!g[0] || n < 100) throw new Error('log has no gyro data');
  const bias = [0, 0, 0]; let nb = 0;
  for (let i = 0; i < n && T[i] - T[0] < 1e6; i++) if (!rc[3] || rc[3][i] < 1050) { for (let a = 0; a < 3; a++) bias[a] += g[a][i]; nb++; }
  if (nb > 20) for (let a = 0; a < 3; a++) bias[a] /= nb; else bias.fill(0);
  const baro = c.baroAlt, b0 = baro ? baro[Math.min(n - 1, 50)] : 0, vb = c.vbatLatest, am = c.amperageLatest;
  // quaternion body (x fwd, y right, z down) -> world (north, east, down)
  let q0 = 1, q1 = 0, q2 = 0, q3 = 0, mah = 0, nextT = T[0], altPrev = null, tPrev = null;
  const gps = (d.gps || []).map(r => ({t: d.gIdx.time != null ? r[d.gIdx.time] : null, sats: r[d.gIdx.GPS_numSat], lat: r[d.gIdx['GPS_coord[0]']] / 1e7, lon: r[d.gIdx['GPS_coord[1]']] / 1e7,
    spd: r[d.gIdx.GPS_speed] * 0.036, crs: r[d.gIdx.GPS_ground_course] / 10})).filter(o => o.t != null && o.lat);
  let gi = 0;
  const slow = d.slowRows || [], fmI = d.sIdx && d.sIdx.flightModeFlags; let si = 0, mode = 'ACRO';
  let base = Date.parse(d.h['Log start datetime'] || ''); if (!(base > 1e12)) base = Date.now(); const out = [];
  for (let i = 1; i < n; i++) {
    const dt = (T[i] - T[i - 1]) / 1e6; if (!(dt > 0 && dt < 0.05)) continue;
    const p = (g[0][i] - bias[0]) * D2R, qq = -(g[1][i] - bias[1]) * D2R, r = -(g[2][i] - bias[2]) * D2R, h = dt / 2;
    const a0 = q0 + (-q1 * p - q2 * qq - q3 * r) * h, a1 = q1 + (q0 * p + q2 * r - q3 * qq) * h, a2 = q2 + (q0 * qq - q1 * r + q3 * p) * h, a3 = q3 + (q0 * r + q1 * qq - q2 * p) * h;
    const nm = Math.hypot(a0, a1, a2, a3); q0 = a0 / nm; q1 = a1 / nm; q2 = a2 / nm; q3 = a3 / nm;
    if (am) mah += am[i] / 100 * dt / 3.6;
    if (T[i] < nextT) continue; nextT = T[i] + 1e5;                 // 10 frames per second
    while (fmI != null && si < slow.length && slow[si][0] <= T[i]) { const fl = slow[si][fmI + 1]; mode = fl & 1 ? 'ANGL' : fl & 2 ? 'HOR' : 'ACRO'; si++; }
    const roll = Math.atan2(2 * (q0 * q1 + q2 * q3), 1 - 2 * (q1 * q1 + q2 * q2)) / D2R, pitch = Math.asin(Math.max(-1, Math.min(1, 2 * (q0 * q2 - q3 * q1)))) / D2R;
    const yaw = (Math.atan2(2 * (q0 * q3 + q1 * q2), 1 - 2 * (q2 * q2 + q3 * q3)) / D2R + 360) % 360;
    const alt = baro ? (baro[i] - b0) / 100 : null, t = base + (T[i] - T[0]) / 1000;
    const vspd = alt != null && altPrev != null ? (alt - altPrev) / ((t - tPrev) / 1000) : 0; altPrev = alt; tPrev = t;
    while (gi < gps.length - 1 && gps[gi + 1].t <= T[i]) gi++;
    const G1 = gps.length && gps[gi].t <= T[i] ? gps[gi] : null;
    out.push({t, pitch, roll, yaw, alt, vspd, mode, volt: vb ? vb[i] / 100 : null, amp: am ? am[i] / 100 : null, mah: am ? Math.round(mah) : null,
      ail: rc[0] ? rc[0][i] / 5 : null, ele: rc[1] ? rc[1][i] / 5 : null, rud: rc[2] ? -rc[2][i] / 5 : null, thr: rc[3] ? (rc[3][i] - 1500) / 5 : null,
      lat: G1 && G1.lat, lon: G1 && G1.lon, sats: G1 ? G1.sats : null, gspd_kmh: G1 ? G1.spd : null, hdg: G1 ? G1.crs : yaw});
  }
  for (let i = 1; i < out.length; i++) out[i].vspd = out[i - 1].vspd + (out[i].vspd - out[i - 1].vspd) * 0.3;   // calm the baro
  // the gyro only knows turns, not north. Line the yaw up with GPS: tilt pushes the quad where it tilts to
  // (push = measured acceleration + drag x speed), so try every offset and keep the one where push and tilt agree best
  if (out.filter(o => o.gspd_kmh != null).length > 50) {
    const vel = o => [o.gspd_kmh / 3.6 * Math.sin(o.hdg * D2R), o.gspd_kmh / 3.6 * Math.cos(o.hdg * D2R)], S = [];
    for (let i = 5; i < out.length - 5; i++) { const A = out[i - 5], B = out[i + 5], o = out[i]; if (A.gspd_kmh == null || B.gspd_kmh == null || o.gspd_kmh == null) continue;
      const va = vel(A), vb = vel(B), v = vel(o), dt = (B.t - A.t) / 1000; if (!(dt > 0)) continue;
      S.push({pe: (vb[0] - va[0]) / dt + PRED.k * v[0], pn: (vb[1] - va[1]) / dt + PRED.k * v[1], af: Math.tan(-o.pitch * D2R), ar: Math.tan(o.roll * D2R), y: o.yaw * D2R}); }
    let best = 0, bestS = -Infinity, tot = 0;
    for (let off = 0; off < 360; off += 2) { const r = off * D2R; let sc = 0;
      S.forEach(q => { const y = q.y + r; sc += (q.af * Math.sin(y) + q.ar * Math.cos(y)) * q.pe + (q.af * Math.cos(y) - q.ar * Math.sin(y)) * q.pn; });
      tot += Math.abs(sc); if (sc > bestS) { bestS = sc; best = off; } }
    if (S.length > 50 && bestS > 0) out.forEach(o => { o.yaw = (o.yaw + best) % 360; if (o.gspd_kmh == null) o.hdg = o.yaw; });
  }
  return out;
}
window.bblFrames = bblFrames;
$('bbreplay').onclick = () => {
  const a = BBV.a; if (!a || a.empty) return; const l = BBV.own && BBV.logs[BBV.sel];
  if (!l) { const F = BBR.frames(a); if (F.length) RP.load(F, `${a.quad || a.craft}: ${a.what || a.file}`); else $('bbnote').textContent = 'No attitude was kept for this flight.'; return; }
  try {
    const d = BBL.open(BBV.u8, BBV.logs.map(q => [q.s, q.e]), BBV.sel, {cols: ['gyroADC[0]', 'gyroADC[1]', 'gyroADC[2]', 'rcCommand[0]', 'rcCommand[1]', 'rcCommand[2]', 'rcCommand[3]', 'vbatLatest', 'amperageLatest', 'baroAlt']});
    RP.load(bblFrames(d), `${BBV.name} log ${BBV.sel + 1}`);
  } catch (e) { $('bbnote').textContent = 'Replay not possible: ' + e.message; }
};

// ===== auto-tune the prediction on recorded flight =====
function tuneSamples(fr) {
  const S = []; let j = 0;
  for (let i = 1; i < fr.length - 1; i++) {
    const o = fr[i]; if (!o.lat || o.gspd_kmh == null || o.pitch == null || o.roll == null || o.hdg == null || o.gspd_kmh < 4) continue;
    while (j < fr.length && fr[j].t < o.t + 2000) j++; if (j >= fr.length) break;
    const q = fr[j]; if (!q.lat || q.t - o.t > 2400) continue;
    const pr = fr[i - 1], dt = (fr[i + 1].t - pr.t) / 1000; if (!(dt > 0) || pr.gspd_kmh == null || fr[i + 1].gspd_kmh == null) continue;
    const vel = x => { const v = x.gspd_kmh / 3.6, c = x.hdg * D2R; return [v * Math.sin(c), v * Math.cos(c)]; };
    const a = vel(fr[i + 1]), b = vel(pr), mLon = 111320 * Math.cos(o.lat * D2R);
    S.push({d: {gspd_kmh: o.gspd_kmh, hdg: o.hdg, yaw: o.yaw, pitch: o.pitch, roll: o.roll, vspd: o.vspd, mode: o.mode,
      sticks: o.ail != null ? {ail: o.ail, ele: o.ele, rud: o.rud} : null}, acc: [(a[0] - b[0]) / dt, (a[1] - b[1]) / dt],
      e: (q.lon - o.lon) * mLon, n: (q.lat - o.lat) * 111320, st: /^(ANGL|HOR|STAB|ALTH|POSH)/.test(o.mode || '') && o.ail != null});
  }
  return S.length > 600 ? S.filter((_, i) => i % Math.ceil(S.length / 600) === 0) : S;
}
function tuneScore(S, prm) {
  // wind for this drag value, from the slow samples (same formula as the live estimate)
  let we = 0, wn = 0, nw = 0;
  S.forEach(s => { const d = s.d, v = d.gspd_kmh / 3.6; if (v > 6) return; const c = d.hdg * D2R, y = (d.yaw ?? d.hdg) * D2R, af = 9.81 * Math.tan(-d.pitch * D2R), ar = 9.81 * Math.tan(d.roll * D2R);
    we += v * Math.sin(c) - (af * Math.sin(y) + ar * Math.cos(y) - s.acc[0]) / prm.k; wn += v * Math.cos(c) - (af * Math.cos(y) - ar * Math.sin(y) - s.acc[1]) / prm.k; nw++; });
  const wind = nw >= 10 ? [we / nw, wn / nw] : null;
  const err = S.map(s => { const P = simulate(s.d, prm, wind, 20, s.st).pts[20]; return Math.hypot(P[0] - s.e, P[1] - s.n); }).sort((a, b) => a - b);
  return {err: err[err.length >> 1], wind};
}
$('tunebtn').onclick = () => {
  const fr = RP.on ? RP.f : toObjs(sesObj(REC)), S = tuneSamples(fr);
  if (S.length < 30) { $('tuneinfo').textContent = `Not enough flight to fit (${S.length} usable points; needs about a minute moving faster than 4 km/h with GPS, or Liftoff).`; return; }
  $('tuneinfo').textContent = 'fitting …';
  setTimeout(() => {
    const before = tuneScore(S, PRED), sticks = S.some(s => s.st);
    let best = {err: before.err, k: PRED.k, angleLimit: PRED.angleLimit, tau: PRED.tau};
    for (let k = 0.05; k <= 1.2001; k += 0.05)
      for (const angleLimit of sticks ? [35, 40, 45, 50, 55, 60, 65, 70, 75] : [PRED.angleLimit])
        for (const tau of sticks ? [0.08, 0.12, 0.15, 0.2, 0.3, 0.4] : [PRED.tau]) {
          const r = tuneScore(S, {k, angleLimit, tau}); if (r.err < best.err) best = {err: r.err, k: +k.toFixed(2), angleLimit, tau};
        }
    Object.assign(PROF, {k: best.k, angle: best.angleLimit, tau: best.tau}); applyProfile();
    $('tuneinfo').textContent = `${S.length} points: 2 s error ${before.err.toFixed(1)} m → ${best.err.toFixed(1)} m (median). Saved to "${PROF.name}": drag ${best.k}/s` + (sticks ? `, angle ${best.angleLimit}°, response ${best.tau} s` : ' (Acro: attitude only, so only drag is fitted)');
  }, 30);
};
$('tunereset').onclick = () => { const def = PDEF[pid] || PDEF.velox; Object.assign(PROF, {k: def.k, angle: def.angle, tau: def.tau}); applyProfile(); $('tuneinfo').textContent = 'Prediction back to the defaults.'; };

// ===== offline map: keep the tiles of an area =====
async function tileInfo() { try { $('tileinfo').textContent = `${await IDB.count('tiles')} tiles kept`; } catch (e) { $('tileinfo').textContent = 'no tile storage in this browser'; } }
if (HAS_MAP && window.CachedTiles) {
  tileInfo();
  $('tilesave').onclick = async () => {
    const lay = Object.values(LAYERS).find(l => map.hasLayer(l)); if (!lay) return;
    const b = map.getBounds(), z0 = map.getZoom(), list = [];
    for (let z = z0; z <= Math.min(19, z0 + 3); z++) {
      const a = map.project(b.getNorthWest(), z).divideBy(256).floor(), c = map.project(b.getSouthEast(), z).divideBy(256).floor();
      const cnt = (c.x - a.x + 1) * (c.y - a.y + 1); if (list.length + cnt > 3000) break;
      for (let x = a.x; x <= c.x; x++) for (let y = a.y; y <= c.y; y++) list.push({x, y, z});
    }
    $('tilesave').disabled = true; let done = 0, fail = 0;
    const job = async t => {
      const key = `${lay.options.cacheName}/${t.z}/${t.x}/${t.y}`;
      try { if (!(await IDB.get('tiles', key))) { const r = await fetch(L.Util.template(lay._url, L.extend({}, lay.options, {s: lay._getSubdomain(t), r: '', x: t.x, y: t.y, z: t.z}))); if (!r.ok) throw 0; await IDB.put('tiles', key, await r.blob()); } }
      catch (e) { fail++; }
      done++; if (done % 10 === 0 || done === list.length) $('tileinfo').textContent = `saving ${done} / ${list.length}` + (fail ? `, ${fail} failed` : '');
    };
    for (let i = 0; i < list.length; i += 6) await Promise.all(list.slice(i, i + 6).map(job));
    $('tilesave').disabled = false; slog(`Map area saved for offline use: ${list.length - fail} tiles, zoom ${z0}–${list[list.length - 1].z}.`, fail ? 'warn' : 'ok'); tileInfo();
  };
  $('tileclear').onclick = async () => { if (!confirmDel($('tileclear'))) return; await IDB.clear('tiles'); $('tileclear').textContent = 'Clear map cache'; tileInfo(); };
} else { $('tilesave').disabled = $('tileclear').disabled = true; $('tileinfo').textContent = HAS_MAP ? '' : 'map library not loaded yet (open once with internet)'; }

// ===== HUD: full screen, conformal to the camera (horizon and ladder sit where they are in the picture) =====
function hudOn() {
  $('hud').hidden = false; $('hudvid').srcObject = stream || null;
  const el = $('hud'); if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
}
function hudOff() { $('hud').hidden = true; $('hudvid').srcObject = null; if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); }
$('hudbtn').onclick = hudOn; $('hudx').onclick = hudOff;
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && !$('hud').hidden) hudOff(); });
function hudDraw(d) {
  if ($('hud').hidden) return;
  const c = $('hudc'), dpr = window.devicePixelRatio || 1, W = c.clientWidth, H = c.clientHeight; c.width = W * dpr; c.height = H * dpr;
  const x = c.getContext('2d'); x.scale(dpr, dpr);
  const v = $('hudvid'), vid = !!(v.srcObject && v.videoWidth), vr = vid ? v.videoWidth / v.videoHeight : W / H;
  const pw = Math.min(W, H * vr), ph = pw / vr, ox = (W - pw) / 2, oy = (H - ph) / 2, s = Math.max(0.8, Math.min(pw, ph * 1.5) / 900);
  const fpx = (pw / 2) / Math.tan(CAM.fov / 2 * D2R), pitch = d.pitch || 0, roll = d.roll || 0, tilt = vid ? CAM.tilt : 0, GR = '#4dff9a';
  const Y = el => { const e = el - pitch - tilt; return Math.abs(e) > 85 ? null : -fpx * Math.tan(e * D2R); };
  x.save(); x.beginPath(); x.rect(ox, oy, pw, ph); x.clip(); x.translate(ox + pw / 2, oy + ph / 2); x.rotate(-roll * D2R);
  const y0 = Y(0) ?? (pitch + tilt > 0 ? -1e4 : 1e4), big = Math.hypot(pw, ph);
  if (!vid) { x.fillStyle = '#123a66'; x.fillRect(-big, -big * 2, big * 2, big * 2 + y0); x.fillStyle = '#4a3219'; x.fillRect(-big, y0, big * 2, big * 2); }
  x.strokeStyle = GR; x.fillStyle = GR; x.shadowColor = '#000'; x.shadowBlur = 4 * s; x.lineWidth = 2.5 * s; x.font = `700 ${Math.round(15 * s)}px ${MONO}`;
  x.beginPath(); x.moveTo(-big, y0); x.lineTo(-90 * s, y0); x.moveTo(90 * s, y0); x.lineTo(big, y0); x.stroke();
  for (let p = -30; p <= 30; p += 10) {
    if (!p) continue; const y = Y(p); if (y == null || Math.abs(y) > ph * 0.36) continue; const l = 70 * s, gap = 34 * s;
    x.setLineDash(p < 0 ? [10 * s, 8 * s] : []); x.beginPath(); x.moveTo(-gap - l, y); x.lineTo(-gap, y); x.moveTo(gap, y); x.lineTo(gap + l, y); x.stroke(); x.setLineDash([]);
    x.textAlign = 'left'; x.fillText(p, gap + l + 8 * s, y + 5 * s); x.textAlign = 'right'; x.fillText(p, -gap - l - 8 * s, y + 5 * s);
  }
  if (PRED.last) drawPathLine(x, PRED.last, (az, el) => { const y = Y(el); return y == null ? null : [fpx * Math.tan(az * D2R), y]; }, pw / 2, ph / 2, s);
  const P = PRED.last;
  if (P && P.speed > 1) { const fx = fpx * Math.tan(Math.max(-60, Math.min(60, P.drift)) * D2R), fy = Y(P.gamma);
    if (fy != null) { x.lineWidth = 3 * s; x.beginPath(); x.arc(fx, fy, 11 * s, 0, 7); x.moveTo(fx - 11 * s, fy); x.lineTo(fx - 30 * s, fy); x.moveTo(fx + 11 * s, fy); x.lineTo(fx + 30 * s, fy); x.moveTo(fx, fy - 11 * s); x.lineTo(fx, fy - 22 * s); x.stroke(); } }
  x.restore();
  // fixed symbols: nose marker, boxes, heading, corners
  const cx = ox + pw / 2, cy = oy + ph / 2, nyy = cy - fpx * Math.tan(-tilt * D2R);   // the nose: straight ahead, below the centre by the camera tilt
  x.save(); x.strokeStyle = GR; x.fillStyle = GR; x.shadowColor = '#000'; x.shadowBlur = 4 * s; x.lineWidth = 3 * s;
  x.beginPath(); x.moveTo(cx - 40 * s, nyy); x.lineTo(cx - 18 * s, nyy); x.lineTo(cx - 9 * s, nyy + 10 * s); x.lineTo(cx, nyy); x.lineTo(cx + 9 * s, nyy + 10 * s); x.lineTo(cx + 18 * s, nyy); x.lineTo(cx + 40 * s, nyy); x.stroke();
  const box = (bx, val, unit, left) => { const bw = 110 * s, bh = 38 * s; x.strokeRect(left ? bx : bx - bw, cy - bh / 2, bw, bh); x.font = `700 ${Math.round(22 * s)}px ${MONO}`; x.textAlign = 'center';
    x.fillText(val, left ? bx + bw / 2 : bx - bw / 2, cy + 8 * s); x.font = `600 ${Math.round(12 * s)}px ${MONO}`; x.fillText(unit, left ? bx + bw / 2 : bx - bw / 2, cy - bh / 2 - 8 * s); };
  x.lineWidth = 2 * s;
  box(ox + 24 * s, d.gspd_kmh == null ? '–' : Math.round(d.gspd_kmh), 'km/h', true);
  box(ox + pw - 24 * s, d.alt == null ? '–' : d.alt.toFixed(1), 'm' + (d.vspd != null ? `  ${d.vspd >= 0 ? '▲' : '▼'}${Math.abs(d.vspd).toFixed(1)}` : ''), false);
  const hdg = d.yaw ?? d.hdg; x.font = `700 ${Math.round(18 * s)}px ${MONO}`; x.textAlign = 'center';
  x.fillText(hdg == null ? '–' : String(Math.round((hdg + 360) % 360)).padStart(3, '0') + '°', cx, oy + 30 * s);
  x.font = `700 ${Math.round(16 * s)}px ${MONO}`; x.textAlign = 'left';
  const cells = cellsOf(d), cell = d.volt != null ? d.volt / cells : null, [warnV, landV] = cellV(PROF);
  x.fillStyle = cell != null && cell < landV ? '#ff5d5d' : cell != null && cell < warnV ? '#ffb340' : GR;
  x.fillText(`${d.volt == null ? '–' : d.volt.toFixed(1) + ' V'}  ${cell == null ? '' : cell.toFixed(2) + ' V/cell'}`, ox + 18 * s, oy + ph - 42 * s);
  x.fillStyle = GR; x.fillText(`${d.mah == null ? '' : d.mah + ' mAh  '}${G.left == null ? '' : G.left > 0 ? mmss(G.left) + ' left' : 'LAND'}`, ox + 18 * s, oy + ph - 18 * s);
  x.fillText(`${(d.mode || '–').replace('*', '')}  ${isArmed(d) ? 'ARMED' : 'SAFE'}  ${$('timer').textContent}`, ox + 18 * s, oy + 30 * s);
  x.textAlign = 'right'; x.fillStyle = d.rqly != null && d.rqly < 50 ? '#ff5d5d' : d.rqly != null && d.rqly < 70 ? '#ffb340' : GR;
  x.fillText(`LQ ${d.rqly ?? '–'} %`, ox + pw - 18 * s, oy + ph - 42 * s);
  const p = lastPos(d); x.fillStyle = GR;
  if (home && p) { const dist = haversine(home, p); x.fillText(`HOME ${Math.round(dist)} m`, ox + pw - 70 * s, oy + ph - 18 * s); if (dist > 2) arrow(x, ox + pw - 40 * s, oy + ph - 24 * s, 16 * s, bearing(p, home) - (hdg ?? 0), GR); x.fillStyle = GR; }
  const z = zoneState(d), warn = !d.age || d.age < 2 ? (cell != null && cell < landV ? 'LAND NOW' : z.f >= 1 ? 'OUTSIDE LIMIT' : d.rqly != null && d.rqly < 50 ? 'LINK LOW' : '') : 'NO TELEMETRY';
  if (window.DETECT) DETECT.hud(x, ox, oy, pw, s);
  if (window.COP) COP.hud(x, ox, oy, pw, ph, s);
  if (warn) { x.fillStyle = '#ff5d5d'; x.textAlign = 'center'; x.font = `800 ${Math.round(30 * s)}px ${MONO}`; x.fillText(warn, cx, oy + ph * 0.3); }
  x.restore();
}

// ===== night look =====
const night = on => { document.body.classList.toggle('night', on); $('nightbtn').classList.toggle('on', on); localStorage.setItem('night', on ? '1' : '0'); };
$('nightbtn').onclick = () => night(!document.body.classList.contains('night')); night(localStorage.getItem('night') === '1');

// ===== hook called by update() =====
let beforeGame = null;
window.GSX = {
  play(on) { if (on) { beforeGame = pid; pid = 'game'; } else if (pid === 'game') pid = beforeGame || 'velox'; applyProfile(); if (on) try { localStorage.setItem('profile', beforeGame); } catch (e) {} },   // the game has its own camera and limits; a reload comes back with the real craft
  wind: windNow, pfdPanes, annItems,
  fast(d) { G.d = d; window.GSX.d = d; hudDraw(d); },   // fast lane: newest values between the full updates
  update(d) {
    G.d = d; window.GSX.d = d;
    if (d.link === 'liftoff' && pid !== 'liftoff' && !pickedByHand && PROFS.liftoff) { pid = 'liftoff'; pickedByHand = true; applyProfile(); slog('Profile switched to Liftoff (sim). Pick another one at the top if needed.'); }
    if (home && !zone && +PROF.maxDist) zoneCircle();
    windStep(d); $('tleft').textContent = timeLeft(d); callouts(d); record(d); hudDraw(d);
    const n = REC.frames.length; $('recinfo').textContent = RP.on ? 'paused while replaying' : n ? `${mmss(n / 5)} · ${n} samples${DEMO ? ' (demo, not kept)' : ''}` : 'waiting for data';
  },
};
// installable app when served (live_telemetry.py or the docs website)
if (location.protocol.startsWith('http')) {
  const m = document.createElement('link'); m.rel = 'manifest'; m.href = 'manifest.webmanifest'; document.head.appendChild(m);
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
}
applyProfile(); voiceBtn();
})();
