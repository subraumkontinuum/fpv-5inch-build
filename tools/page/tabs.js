// ---- Tabs: Live / Blackbox / Config check / Batteries / Latency
const TABS = {live: 'main', vid: 't_vid', bb: 't_bb', cfg: 't_cfg', bat: 't_bat', lat: 't_lat', upd: 't_upd'};
function showTab(k) {
  Object.entries(TABS).forEach(([key, id]) => {
    const el = id === 'main' ? document.querySelector('main') : $(id);
    const on = key === k;
    if (id === 'main') { el.style.display = on ? '' : 'none'; $('foot').style.display = on ? '' : 'none'; }
    else el.hidden = !on;
  });
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.toggle('on', b.dataset.t === k));
  try { localStorage.setItem('tab', k); } catch (e) {}
  if (k === 'bat') batRender();
  if (k === 'live' && window.DECK) DECK.fit();
  if (k === 'bb' && BBV.a) setTimeout(bbCharts, 30);
  if (k === 'vid' && window.VIDEO) setTimeout(VIDEO.draw, 30); else if (window.VIDEO) $('vavid').pause();
}
document.querySelectorAll('nav.tabs button').forEach(b => b.onclick = () => showTab(b.dataset.t));

// ---- small canvas plot helper (no libraries, so it works offline)
const PC = ['#4aa8ff', '#f47230', '#00b894', '#f2a600', '#ee7fac'];
function plot(cv, o) {
  const dpr = window.devicePixelRatio || 1, W = cv.clientWidth || 600, H = cv.height / (cv._dpr || 1);
  cv._dpr = dpr; cv.width = W * dpr; cv.height = H * dpr;
  const g = cv.getContext('2d'); g.scale(dpr, dpr); g.clearRect(0, 0, W, H);
  const L = 46, R = 10, T = 18, B = o.xlabel ? 26 : 16, pw = W - L - R, ph = H - T - B;
  let x0 = o.xmin ?? Infinity, x1 = o.xmax ?? -Infinity, y0 = o.ymin ?? Infinity, y1 = o.ymax ?? -Infinity;
  const ly = v => o.logy ? Math.log10(Math.max(v, 1e-12)) : v;
  o.series.forEach(s => { for (let i = 0; i < s.x.length; i++) {
    if (o.xmin === undefined) x0 = Math.min(x0, s.x[i]); if (o.xmax === undefined) x1 = Math.max(x1, s.x[i]);
    const v = ly(s.y[i]); if (!isFinite(v)) continue;
    if (o.ymin === undefined) y0 = Math.min(y0, v); if (o.ymax === undefined) y1 = Math.max(y1, v);
  } });
  if (o.ymin !== undefined) y0 = ly(o.ymin); if (o.ymax !== undefined) y1 = ly(o.ymax);
  if (!(x1 > x0)) x1 = x0 + 1; if (!(y1 > y0)) { y1 = y0 + 1; }
  const pad = (y1 - y0) * 0.05; if (o.ymin === undefined) y0 -= pad; if (o.ymax === undefined) y1 += pad;
  const X = x => L + (x - x0) / (x1 - x0) * pw, Y = v => T + (1 - (ly(v) - y0) / (y1 - y0)) * ph;
  g.font = '11px system-ui'; g.fillStyle = '#8a919c'; g.strokeStyle = '#262a31'; g.lineWidth = 1;
  const nice = (a, b, n) => { const st = Math.pow(10, Math.floor(Math.log10((b - a) / n))), m = [1, 2, 5, 10].find(k => (b - a) / (st * k) <= n) * st; const r = []; for (let v = Math.ceil(a / m) * m; v <= b; v += m) r.push(+v.toFixed(10)); return r; };
  const yt = o.logy ? nice(Math.floor(y0), Math.ceil(y1), 5).filter(v => Number.isInteger(v)) : nice(y0, y1, 4);
  yt.forEach(v => { const yy = T + (1 - (v - y0) / (y1 - y0)) * ph; if (yy < T - 1 || yy > T + ph + 1) return;
    g.beginPath(); g.moveTo(L, yy); g.lineTo(L + pw, yy); g.stroke(); g.textAlign = 'right'; g.fillText(o.logy ? '1e' + v : (Math.abs(v) >= 1000 ? v.toFixed(0) : +v.toFixed(2)), L - 5, yy + 4); });
  g.textAlign = 'center'; nice(x0, x1, Math.max(3, Math.floor(pw / 80))).forEach(v => g.fillText(+v.toFixed(2), X(v), T + ph + 14));
  if (o.xlabel) { g.textAlign = 'right'; g.fillText(o.xlabel, L + pw, H - 2); }
  if (o.title) { g.textAlign = 'left'; g.fillStyle = '#e8eaed'; g.fillText(o.title, L, 12); }
  (o.hlines || []).forEach(([v, lab]) => { const yy = Y(v); g.setLineDash([4, 4]); g.strokeStyle = '#8a919c'; g.beginPath(); g.moveTo(L, yy); g.lineTo(L + pw, yy); g.stroke(); g.setLineDash([]); g.fillStyle = '#8a919c'; g.textAlign = 'right'; g.fillText(lab, L + pw - 2, yy - 3); });
  (o.vlines || []).forEach(([v, lab, col]) => { const xx = X(v); g.setLineDash([4, 4]); g.strokeStyle = col || '#f47230'; g.beginPath(); g.moveTo(xx, T); g.lineTo(xx, T + ph); g.stroke(); g.setLineDash([]); g.fillStyle = col || '#f47230'; g.textAlign = 'left'; g.fillText(lab, xx + 3, T + 10); });
  g.save(); g.beginPath(); g.rect(L, T, pw, ph); g.clip();
  o.series.forEach((s, k) => { g.strokeStyle = s.color || PC[k % PC.length]; g.lineWidth = s.w || 1.5; g.beginPath(); let started = false;
    for (let i = 0; i < s.x.length; i++) { const yy = Y(s.y[i]); if (!isFinite(yy)) { started = false; continue; } if (!started) { g.moveTo(X(s.x[i]), yy); started = true; } else g.lineTo(X(s.x[i]), yy); }
    g.stroke(); });
  g.restore();
  let lx = L + 6; const legend = o.series.filter(s => s.label);
  if (legend.length > 1 || o.legend) legend.forEach((s, k) => { g.fillStyle = s.color || PC[k % PC.length]; g.fillRect(lx + (o.title ? 200 : 0), 4, 10, 3); g.fillStyle = '#e8eaed'; g.textAlign = 'left'; g.fillText(s.label, lx + 14 + (o.title ? 200 : 0), 9); lx += g.measureText(s.label).width + 30; });
}
// bin a long column to ~npts points (mean per bin)
function binned(t, y, npts = 1500, mask) {
  const n = y.length, step = Math.max(1, Math.floor(n / npts)), xs = [], ys = [];
  for (let i = 0; i < n; i += step) { let s = 0, c = 0; for (let k = i; k < Math.min(n, i + step); k++) if (!mask || mask[k]) { s += y[k]; c++; } xs.push(t[Math.min(n - 1, i + (step >> 1))]); ys.push(c ? s / c : NaN); }
  return {x: xs, y: ys};
}

// ---- Blackbox tab
const BBV = {u8: null, logs: [], name: '', sel: -1, d: null, a: null};
const bbdrop = $('bbdrop');
['dragover', 'dragenter'].forEach(e => bbdrop.addEventListener(e, ev => { ev.preventDefault(); bbdrop.classList.add('over'); }));
['dragleave', 'drop'].forEach(e => bbdrop.addEventListener(e, ev => { ev.preventDefault(); bbdrop.classList.remove('over'); }));
bbdrop.addEventListener('drop', ev => { const f = ev.dataTransfer.files[0]; if (f) bbLoad(f); });
$('bbfile').onchange = e => { const f = e.target.files[0]; if (f) bbLoad(f); };
async function bbLoad(f) {
  $('bblist').innerHTML = '<p class="mute">Reading ' + f.name + ' …</p>';
  BBV.u8 = new Uint8Array(await f.arrayBuffer()); BBV.name = f.name;
  const parts = BBL.split(BBV.u8);
  if (!parts.length) { $('bblist').innerHTML = '<p class="bad">No Betaflight blackbox log in this file.</p>'; return; }
  BBV.logs = parts.map(([s, e], i) => {
    let hd = {}; try { hd = BBL.header(BBV.u8, s, e).h; } catch (x) {}
    const dt = (hd['Log start datetime'] || '').replace('T', ' ').slice(0, 19);
    return {i, s, e, size: e - s, date: dt.startsWith('0000') ? '' : dt, craft: hd['Craft name'] || '', fw: (hd['Firmware revision'] || '').split(' ').slice(0, 2).join(' ')};
  });
  const short = BBV.logs.filter(l => l.size < 120e3).length;
  const big = BBV.logs.reduce((m, l) => l.size > m.size ? l : m, BBV.logs[0]);
  $('bblist').innerHTML = `<p><b>${f.name}</b>: ${parts.length} logs${short ? `, ${short} of them very short (armed for about a second or less)` : ''}. Click a log.</p>
    <div class="tblwrap"><table><tr><th>#</th><th>start</th><th>size</th><th>≈ length</th><th>craft</th><th>firmware</th></tr>${BBV.logs.slice().reverse().map(l => `<tr class="click" data-i="${l.i}"><td>${l.i + 1}</td><td>${l.date || '–'}</td><td>${(l.size / 1024).toFixed(0)} KB</td><td>${l.size < 120e3 ? 'short' : '≈ ' + Math.round(l.size / 145e3) + ' s'}</td><td>${l.craft}</td><td>${l.fw}</td></tr>`).join('')}</table></div>`;
  document.querySelectorAll('#bblist tr.click').forEach(tr => tr.onclick = () => bbAnalyse(+tr.dataset.i));
  bbAnalyse(big.i);
}
async function bbAnalyse(i) {
  BBV.sel = i; const l = BBV.logs[i];
  document.querySelectorAll('#bblist tr.click').forEach(tr => tr.classList.toggle('sel', +tr.dataset.i === i));
  $('bbout').hidden = false; $('bbtitle').textContent = `Log ${i + 1}: decoding …`; $('bbwarn').innerHTML = '';
  await new Promise(r => setTimeout(r, 30));
  try { const d = BBL.open(BBV.u8, BBV.logs.map(q => [q.s, q.e]), i, {cols: BBA.COLS.concat('baroAlt')}); BBV.a = BBR.make(d, BBA.analyse(d), {file: BBV.name, log: i + 1}); BBV.own = true; }
  catch (e) { $('bbtitle').textContent = `Log ${i + 1}: cannot be read (${e.message})`; BBV.a = null; return; }
  if (!BBV.a.empty && BBV.a.flyTime >= 3) FLIGHTS.keep(BBV.a);
  bbRender();
}
const f1 = (v, d = 1) => v == null || !isFinite(v) ? '–' : (+v).toFixed(d);
const rowh = (k, v) => `<div class="row">${k} <b>${v}</b></div>`;
function bbRender() {
  const a = BBV.a;
  $('bbtitle').textContent = `${a.what || 'Log ' + a.log} · ${a.date || a.file || ''}${a.quad || a.craft ? ' · ' + (a.quad || a.craft) : ''} · ${f1(a.duration, 0)} s`;
  if (a.empty) { $('bbwarn').innerHTML = '<li class="mute">Too short to analyse (armed only briefly).</li>'; return; }
  const w = a.warn.map(([c, t]) => `<li class="${c}">${t}</li>`).concat(a.info.map(t => `<li class="ok">${t}</li>`));
  if (!a.warn.length) w.unshift('<li class="ok">Nothing unusual found.</li>');
  $('bbwarn').innerHTML = w.join('');
  $('bbnote').textContent = a.scale && a.scale !== '200' ? `current scale ${a.scale}` : (a.scale ? 'current scale 200 (default, probably not calibrated)' : '');
  $('bbflight').innerHTML = rowh('armed', f1(a.duration, 0) + ' s') + rowh('in the air (throttle up)', f1(a.flyTime / 60, 1) + ' min') +
    rowh('hover throttle at the FC', f1(a.hoverThr, 0) + ' %') + rowh('motor speed in hover', a.hoverRpm ? f1(a.hoverRpm, 0) + ' rpm' : '–') +
    rowh('disarm', a.disarm.join(', ') || '–') + rowh('log rate', f1(a.fs / 1000, 2) + ' kHz');
  $('bbbat').innerHTML = rowh('cells (guessed)', (a.cells || '–') + 'S') + rowh('start per cell', f1(a.vStart, 2) + ' V') +
    rowh('lowest under load', f1(a.vMin, 2) + ' V') + rowh('end of flight', f1(a.vEnd, 2) + ' V') +
    rowh('used (logged)', f1(a.mah, 0) + ' mAh') + rowh('current in flight, avg / max', f1(a.aFly, 1) + ' / ' + f1(a.aMax, 0) + ' A');
  $('bbctl').innerHTML = rowh('I-term roll / pitch in hover', f1(a.iMed0, 0) + ' / ' + f1(a.iMed1, 0)) +
    a.track.map(t => rowh(['roll', 'pitch'][t.axis] + ' lag / tracking error', f1(t.lagMs, 0) + ' ms / ' + f1(t.err, 0) + ' %')).join('') +
    a.noise.map(x => rowh(['roll', 'pitch', 'yaw'][x.axis] + ' noise removed', f1(x.reductionDb, 0) + ' dB')).join('') +
    rowh('max motor output', a.motorMax ? f1(Math.max(...a.motorMax), 0) + ' %' : '–');
  bbCharts();
}
function bbCharts() {
  const a = BBV.a; if (!a || a.empty) return; const c = a.curves, x = c.x;
  // balance
  const cv = $('bbcg'), g = cv.getContext('2d'); g.clearRect(0, 0, cv.width, cv.height); $('bbcgtxt').innerHTML = '';
  if (a.motorMed && a.motorMed.length === 4) {
    const pos = [[230, 160], [230, 60], [90, 160], [90, 60]], mx = Math.max(...a.motorMed);
    g.strokeStyle = '#333a44'; g.lineWidth = 6; g.beginPath(); g.moveTo(90, 60); g.lineTo(230, 160); g.moveTo(230, 60); g.lineTo(90, 160); g.stroke();
    g.fillStyle = '#8a919c'; g.font = '11px system-ui'; g.textAlign = 'center'; g.fillText('▲ front', 160, 14);
    a.motorMed.forEach((m, k) => { const [x, y] = pos[k], r = 14 + 22 * m / mx; g.fillStyle = PC[k]; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
      g.fillStyle = '#e8eaed'; g.font = '600 12px system-ui'; g.fillText('M' + (k + 1) + ' ' + m.toFixed(1) + ' %', x, y + (y < 100 ? -r - 6 : r + 14)); });
    $('bbcgtxt').innerHTML = a.cg ? rowh('front / rear', f1(a.cg.front, 1) + ' / ' + f1(a.cg.rear, 1) + ' %') + rowh('left / right', f1(a.cg.left, 1) + ' / ' + f1(a.cg.right, 1) + ' %') : '<div class="mute">Needs at least 5 s in the air.</div>';
  }
  const v = c.volt.filter(q => q != null), n = y => y.map(q => q == null ? NaN : q);
  plot($('bbp1'), {series: [{x, y: n(c.volt), color: PC[0]}], title: 'V per cell', ymin: Math.max(3.0, Math.min(...v, 4) - 0.1), ymax: Math.min(4.35, Math.max(...v, 3.7) + 0.05), hlines: [[3.6, '3.6 V battery low'], [3.5, '3.5 V land']]});
  plot($('bbp2'), {series: [{x, y: n(c.amp), color: PC[1]}], title: 'current A (as logged)', ymin: 0});
  plot($('bbp3'), {series: [{x, y: n(c.thr), color: PC[2]}], title: 'throttle at the FC %', ymin: 0, xlabel: 's'});
  plot($('bbp4'), {series: c.mot.map((y, k) => ({x, y: n(y), label: 'M' + (k + 1) + ' ' + BBA.MOTOR[k], color: PC[k], w: 1.2})), ymin: 0, xlabel: 's', legend: true});
  for (const k of [0, 1, 2]) { const q = $('bbn' + k); q.getContext('2d').clearRect(0, 0, q.width, q.height); } for (const k of [5, 6]) { const q = $('bbp' + k); q.getContext('2d').clearRect(0, 0, q.width, q.height); }
  a.noise.forEach(q => { const f = q.pu.map((_, k) => k * q.df); plot($('bbn' + q.axis), {series: [{x: f, y: q.pu, color: '#8a919c', w: 1, label: 'raw'}, {x: f, y: q.pg, color: PC[0], w: 1.3, label: 'filtered'}], logy: true, title: ['Roll', 'Pitch', 'Yaw'][q.axis], xlabel: 'Hz', xmin: 0, xmax: f[f.length - 1], vlines: a.motorHz ? [[a.motorHz, a.motorHz.toFixed(0) + ' Hz']] : []}); });
  if (a.sticks) a.sticks.y.forEach(([sp, gy], ax) => { const x = sp.map((_, k) => k * a.sticks.dt); plot($('bbp' + (5 + ax)), {series: [{x, y: sp, color: '#8a919c', label: 'stick (setpoint)'}, {x, y: gy, color: PC[ax], label: 'gyro'}], title: ['Roll °/s', 'Pitch °/s'][ax], xlabel: ax ? 's' : ''}); });
}
$('bbtobat').onclick = () => {
  const a = BBV.a; if (!a) return;
  showTab('bat');
  $('bdate').value = (a.date || new Date().toISOString()).slice(0, 10); $('bquad').value = a.quad || a.craft || '';
  $('bmin').value = f1(a.flyTime / 60, 1); $('bvs').value = f1(a.vStart, 2); $('bve').value = ''; $('bnote').value = `log ${a.log}, end under load ${f1(a.vEnd, 2)} V/cell, logged ${f1(a.mah, 0)} mAh`;
  $('bmsg').textContent = 'Filled from the log: add the pack name, resting voltage and charger mAh.';
};
// ---- every flight in one list: the ones of this repo (data/flights, made with site-tools/flights.mjs) and each log ever opened in this browser
const FLIGHTS = window.FLIGHTS = (() => {
  const X = {all: []}, W = HOMEPAGE; let base = '', open = '';
  const sum = r => ({id: r.id, date: r.date, quad: r.quad || r.craft || '', what: r.what || `${r.file || ''} log ${r.log}`, flyTime: r.flyTime, hoverThr: r.hoverThr, vStart: r.vStart, vMin: r.vMin, aFly: r.aFly, front: r.cg ? r.cg.fb : null, warn: r.warn.filter(w => w[0] !== 'ok').length});
  X.load = async () => {
    let repo = []; for (const b of ['', W]) { if (repo.length || b && location.href.startsWith(W)) continue; try { const r = await fetch(b + 'flights/index.json', {cache: 'no-cache'}); if (r.ok) { repo = (await r.json()).flights; base = b; } } catch (e) {} }
    const known = new Set(repo.map(f => f.id)), own = []; for (const k of await IDB.keys('flights').catch(() => [])) if (!known.has(k)) { const r = await IDB.get('flights', k).catch(() => null); if (r) own.push({...sum(r), own: true}); }
    X.all = [...repo, ...own].sort((a, b) => String(b.date || '').localeCompare(String(a.date || '')) || String(b.what).localeCompare(String(a.what), undefined, {numeric: true})); X.show(); };
  X.keep = async r => { if (X.all.some(f => f.id === r.id)) return; await IDB.put('flights', r.id, r).catch(() => {}); X.load(); };
  X.show = () => {
    const q = $('flquad'), had = q.value, names = [...new Set(X.all.map(f => f.quad))].filter(Boolean); q.replaceChildren(new Option('all quads', ''), ...names.map(n => new Option(n))); q.value = names.includes(had) ? had : ''; const l = X.all.filter(f => !q.value || f.quad === q.value);
    $('flsum').textContent = l.length ? `${l.length} flights, ${(l.reduce((a, f) => a + f.flyTime, 0) / 60).toFixed(0)} minutes in the air` : 'No flights yet: open a log below';
    const cell = t => { const d = document.createElement('td'); d.textContent = t; return d; }, head = document.createElement('tr'); head.innerHTML = '<th>date</th><th>quad</th><th>flight</th><th>in the air</th><th>hover throttle</th><th>V per cell, start and lowest</th><th>current</th><th>nose heavy</th><th>findings</th><th></th>';
    $('fllist').replaceChildren(head, ...l.map(f => { const r = document.createElement('tr'); r.className = 'click' + (f.id === open ? ' sel' : ''); r.append(cell(f.date || '–'), cell(f.quad), cell(f.what), cell(`${Math.floor(f.flyTime / 60)}:${String(Math.round(f.flyTime % 60)).padStart(2, '0')}`), cell(f1(f.hoverThr, 0) + ' %'), cell(`${f1(f.vStart, 2)}, ${f1(f.vMin, 2)}`), cell(f1(f.aFly, 1) + ' A'), cell(f.front == null ? '–' : `${f.front > 0 ? '+' : ''}${f.front.toFixed(0)} %`), cell(f.warn || 'none')); const d = cell(''); if (f.own) { const b = document.createElement('button'); b.textContent = 'Delete'; b.onclick = async e => { e.stopPropagation(); if (!confirmDel(b)) return; await IDB.del('flights', f.id); X.load(); }; d.append(b); } r.append(d); r.onclick = () => X.open(f); return r; })); };
  X.open = async f => {
    let r = null; try { r = f.own ? await IDB.get('flights', f.id) : await (await fetch(`${base}flights/${f.id}.json`)).json(); } catch (e) {} if (!r) { $('flsum').textContent = 'This flight could not be loaded'; return; }
    open = f.id; BBV.a = r; BBV.own = false; $('bbout').hidden = false; X.show(); bbRender(); $('bbout').scrollIntoView({behavior: 'smooth', block: 'start'}); };
  $('flquad').onchange = X.show; X.load(); return X; })();

// ---- Config check tab
const MODES = {0: 'ARM', 1: 'ANGLE', 2: 'HORIZON', 3: 'ALTHOLD (2025+) / BARO', 5: 'MAG', 6: 'HEADFREE', 7: 'HEADADJ', 8: 'CAMSTAB', 11: 'POSHOLD (2025+)', 12: 'PASSTHRU',
  13: 'BEEPER', 15: 'LEDLOW', 17: 'CALIB', 19: 'OSD OFF', 20: 'TELEMETRY', 26: 'BLACKBOX', 27: 'FAILSAFE', 28: 'AIRMODE', 29: '3D', 30: 'FPV ANGLE MIX',
  31: 'BLACKBOX ERASE', 32: 'CAMERA 1', 33: 'CAMERA 2', 34: 'CAMERA 3', 35: 'TURTLE (flip over after crash)', 36: 'PREARM', 37: 'BEEP GPS COUNT', 39: 'VTX PIT MODE',
  40: 'USER1', 41: 'USER2', 42: 'USER3', 43: 'USER4', 44: 'PID AUDIO', 45: 'PARALYZE', 46: 'GPS RESCUE', 47: 'ACRO TRAINER', 48: 'VTX CONTROL DISABLE',
  49: 'LAUNCH CONTROL', 50: 'MSP OVERRIDE', 51: 'STICK COMMAND DISABLE', 52: 'BEEPER MUTE', 53: 'READY', 54: 'LAP TIMER RESET'};
const SERFN = [[1, 'MSP'], [2, 'GPS'], [4, 'FrSky telemetry'], [32, 'SmartPort'], [64, 'Serial RX'], [128, 'Blackbox'], [1024, 'ESC sensor'], [2048, 'SmartAudio'], [8192, 'Tramp'], [16384, 'RunCam'], [65536, 'FrSky OSD'], [131072, 'VTX (MSP)'], [262144, 'MSP DisplayPort']];
const portName = id => id === 20 ? 'USB' : id >= 30 && id < 40 ? 'SoftSerial ' + (id - 29) : id >= 40 && id < 50 ? 'LPUART ' + (id - 39) : 'UART' + (id + 1);
function cfgCheck(txt) {
  const set = {}, feat = {on: [], off: []}, aux = [], serial = [], W = [];
  let fw = '', craft = '';
  txt.split(/\r?\n/).forEach(line => {
    const s = line.trim(); let m;
    if ((m = s.match(/^# Betaflight \/ (\S+) .*? (\d+\.\d+\.\d+)/))) fw = m[2] + ' (' + m[1] + ')';
    else if ((m = s.match(/^set (\S+) = (.*)$/))) set[m[1]] = m[2].trim();
    else if ((m = s.match(/^feature (-?)(\S+)/))) (m[1] ? feat.off : feat.on).push(m[2]);
    else if ((m = s.match(/^aux (\d+) (\d+) (\d+) (\d+) (\d+)/))) aux.push({i: +m[1], mode: +m[2], ch: +m[3], lo: +m[4], hi: +m[5]});
    else if ((m = s.match(/^serial (\d+) (\d+)/))) serial.push({id: +m[1], fn: +m[2]});
    else if ((m = s.match(/^name (.+)/))) craft = m[1];
  });
  if (set.craft_name) craft = set.craft_name;
  if (!fw && !Object.keys(set).length) return {W: [['bad', 'This does not look like Betaflight CLI output.']]};
  const add = (c, t) => W.push([c, t]), on = k => (set[k] || '').toUpperCase() === 'ON', act = aux.filter(a => a.hi > a.lo && !(a.lo === 900 && a.hi === 900));
  const has = id => act.some(a => a.mode === id);
  if (!has(0)) add('bad', 'No ARM switch (aux mode 0) set up.');
  if (!has(1) && !has(2)) add('warn', 'No ANGLE or HORIZON mode: the quad flies only in Acro. Fine for experienced pilots, hard for beginners.');
  else if (act.some(a => a.mode === 1 && a.lo <= 900 && a.hi >= 2100)) add('ok', 'ANGLE mode is always on (whole channel range): self-levelling beginner setup.');
  const seen = {}; act.forEach(a => { const k = a.mode; if (seen[k] && JSON.stringify([seen[k].ch, seen[k].lo, seen[k].hi]) === JSON.stringify([a.ch, a.lo, a.hi])) add('warn', `Mode ${MODES[k] || k} is set twice with the same range (aux ${seen[k].i} and aux ${a.i}): a leftover, delete one with "aux ${a.i} 0 0 900 900 0 0".`); seen[k] = seen[k] || a; });
  const tlt = (set.throttle_limit_type || 'OFF').toUpperCase(), tlp = +(set.throttle_limit_percent || 100);
  if (tlt !== 'OFF' && tlp < 100) add('ok', `Throttle limited to ${tlp} % (${tlt}). If the radio also limits it (taming dial), the limits multiply.`);
  if (set.thr_mid) add('ok', `Throttle curve middle (thr_mid) = ${set.thr_mid} %. It should sit at the hover point the blackbox shows.`);
  if (feat.off.includes('AIRMODE')) add('ok', 'Airmode off: the quad settles on landing; turn it on once you fly Acro.');
  if ((set.failsafe_procedure || '').toUpperCase() === 'GPS-RESCUE') {
    if (!feat.on.includes('GPS') && !serial.some(p => p.fn & 2)) add('bad', 'Failsafe is GPS rescue, but no GPS port or feature is set up.');
    if (on('gps_rescue_allow_arming_without_fix')) add('warn', 'GPS rescue is the failsafe but arming without a GPS fix is allowed: without a fix there is no home point. Set gps_rescue_allow_arming_without_fix = OFF once rescue is tested.');
    else add('ok', 'Failsafe: GPS rescue, arming needs a GPS fix.');
  }
  if (!('ibata_scale' in set)) add('warn', 'Current sensor scale is the default (ibata_scale 200): the mAh counter is probably wrong. Calibrate with the charger: new = old × logged mAh ÷ charged mAh.');
  else add('ok', `Current sensor calibrated (ibata_scale ${set.ibata_scale}).`);
  if (set.blackbox_sample_rate || set.debug_mode) add('ok', `Blackbox: rate ${set.blackbox_sample_rate || 'default'}, debug ${set.debug_mode || 'NONE'}.`);
  if ((set.blackbox_device || '').toUpperCase() === 'NONE') add('warn', 'Blackbox is off (blackbox_device = NONE).');
  ['SERVO_TILT', 'CHANNEL_FORWARDING'].forEach(f => { if (feat.on.includes(f)) add('warn', `Feature ${f} is on: not needed on a quad (leftover). "feature -${f}".`); });
  if ((set.dshot_bidir || '').toUpperCase() === 'OFF') add('warn', 'Bidirectional DShot is off: no RPM filter and no eRPM in the log.');
  if (set.small_angle && +set.small_angle < 180) add('ok', `Arming only below ${set.small_angle}° tilt (small_angle).`);
  if (set.motor_poles && set.motor_poles !== '14') add('ok', `motor_poles = ${set.motor_poles} (check against the motor).`);
  if (set.vbat_warning_cell_voltage) add('ok', `Battery warning at ${(+set.vbat_warning_cell_voltage / 100).toFixed(2)} V per cell.`);
  if (set.bat_capacity && set.osd_cap_alarm && +set.osd_cap_alarm > +set.bat_capacity * 0.85) add('warn', `OSD mAh alarm ${set.osd_cap_alarm} is above 85 % of the pack (${set.bat_capacity} mAh).`);
  if (!serial.some(p => p.fn & 64) && !set.serialrx_provider && !set.rx_uart) add('warn', 'No port has Serial RX: is the receiver wired to a UART?');
  if (set.rc_rate || set.roll_rc_rate) add('ok', `Rates: rc rate ${set.roll_rc_rate || set.rc_rate}, super rate ${set.roll_srate || set.roll_super_rate || 'default'}, expo ${set.roll_expo || set.rc_expo || 'default'}.`);
  if (set.angle_limit) add('ok', `Angle mode tilt limit ${set.angle_limit}°.`);
  const tbl = (title, head, rows) => `<div class="card"><h2>${title}</h2><div class="tblwrap"><table><tr>${head.map(x => `<th>${x}</th>`).join('')}</tr>${rows.map(r => `<tr>${r.map(x => `<td>${x}</td>`).join('')}</tr>`).join('') || `<tr><td class="mute" colspan="${head.length}">none</td></tr>`}</table></div></div>`;
  const tables = tbl('Modes (switches)', ['aux', 'mode', 'channel', 'range'], act.map(a => [a.i, MODES[a.mode] || 'mode ' + a.mode, 'AUX' + (a.ch + 1) + ' = CH' + (a.ch + 5), a.lo + '–' + a.hi])) +
    tbl('Ports', ['port', 'functions'], serial.filter(p => p.fn).map(p => [portName(p.id), SERFN.filter(([b]) => p.fn & b).map(x => x[1]).join(', ') || p.fn]).concat(Object.keys(set).filter(k => /_uart$/.test(k)).map(k => [set[k], k.replace('_uart', '')]))) +
    tbl('Features and key settings', ['setting', 'value'], [['features on', feat.on.join(', ') || '–'], ['features off', feat.off.join(', ') || '–']].concat(['throttle_limit_type', 'throttle_limit_percent', 'thr_mid', 'thr_expo', 'failsafe_procedure', 'ibata_scale', 'vbat_scale', 'bat_capacity', 'blackbox_sample_rate', 'debug_mode', 'angle_limit', 'small_angle'].filter(k => k in set).map(k => [k, set[k]])));
  return {W, tables, meta: [fw, craft].filter(Boolean).join(' · ')};
}
$('cfgrun').onclick = () => {
  const r = cfgCheck($('cfgin').value);
  $('cfgwarn').innerHTML = r.W.map(([c, t]) => `<li class="${c}">${t}</li>`).join(''); $('cfgtables').innerHTML = r.tables || ''; $('cfgmeta').textContent = r.meta || '';
};
$('cfgfile').onchange = async e => { const f = e.target.files[0]; if (f) { $('cfgin').value = await f.text(); $('cfgrun').click(); } };
$('cfgin').addEventListener('drop', async e => { const f = e.dataTransfer.files[0]; if (f) { e.preventDefault(); $('cfgin').value = await f.text(); $('cfgrun').click(); } });

// ---- Batteries tab (stored in this browser; export/backup as files)
const BKEY = 'packlog';
const bload = () => { try { return JSON.parse(localStorage.getItem(BKEY) || '[]'); } catch (e) { return []; } };
const bstore = l => { try { localStorage.setItem(BKEY, JSON.stringify(l)); return true; } catch (e) { return false; } };
let BLOG = bload();
$('bdate').value = new Date().toISOString().slice(0, 10);
$('bsave').onclick = () => {
  const e = {pack: $('bpack').value.trim(), date: $('bdate').value, quad: $('bquad').value.trim(), min: +$('bmin').value || null, vs: +$('bvs').value || null,
    ve: +$('bve').value || null, mah: +$('bmah').value || null, ir: +$('bir').value || null, note: $('bnote').value.trim()};
  if (!e.pack) { $('bmsg').textContent = 'Give the pack a name first.'; return; }
  BLOG.push(e); const ok = bstore(BLOG);
  $('bmsg').textContent = ok ? 'Saved.' : 'Saved for this session only (this browser does not allow storage here); use Backup.';
  ['bmin', 'bvs', 'bve', 'bmah', 'bir', 'bnote'].forEach(id => $(id) && ($(id).value = ''));
  batRender();
};
function batRender() {
  const packs = [...new Set(BLOG.map(e => e.pack))];
  $('bpacks').innerHTML = packs.map(p => `<option value="${p}">`).join('');
  if (!BLOG.length) { $('bsum').innerHTML = 'No entries yet.'; $('btab').innerHTML = ''; return; }
  $('bsum').innerHTML = `<table><tr><th>pack</th><th>cycles</th><th>flight time</th><th>mAh per min</th><th>last IR/cell</th><th>last</th></tr>${packs.map(p => {
    const l = BLOG.filter(e => e.pack === p), tm = l.reduce((s, e) => s + (e.min || 0), 0), rate = l.filter(e => e.min && e.mah).map(e => e.mah / e.min);
    const irs = l.filter(e => e.ir), ir = irs.length ? irs[irs.length - 1].ir : null, ir0 = irs.length > 1 ? irs[0].ir : null;
    const trend = ir && ir0 ? (ir > ir0 * 1.3 ? ' <span class="warn">▲ rising</span>' : '') : '';
    return `<tr><td><b>${p}</b></td><td>${l.length}</td><td>${tm.toFixed(1)} min</td><td>${rate.length ? (rate.reduce((s, v) => s + v, 0) / rate.length).toFixed(0) : '–'}</td><td>${ir ? ir.toFixed(1) + ' mΩ' + trend : '–'}</td><td>${l[l.length - 1].date}</td></tr>`;
  }).join('')}</table>`;
  $('btab').innerHTML = `<tr><th>date</th><th>pack</th><th>quad</th><th>min</th><th>start V</th><th>end V (rest)</th><th>mAh in</th><th>IR mΩ</th><th>notes</th><th></th></tr>` +
    BLOG.map((e, k) => [k, e]).reverse().map(([k, e]) => `<tr><td>${e.date}</td><td>${e.pack}</td><td>${e.quad || ''}</td><td>${e.min ?? ''}</td><td>${e.vs ?? ''}</td><td>${e.ve ?? ''}</td><td>${e.mah ?? ''}</td><td>${e.ir ?? ''}</td><td>${e.note || ''}</td><td><button data-del="${k}">×</button></td></tr>`).join('');
  document.querySelectorAll('#btab button[data-del]').forEach(b => b.onclick = () => { if (confirmDel(b)) { BLOG.splice(+b.dataset.del, 1); bstore(BLOG); batRender(); } });
}
function confirmDel(b) { if (b.dataset.armed) return true; b.dataset.armed = '1'; b.textContent = 'delete?'; setTimeout(() => { b.dataset.armed = ''; b.textContent = '×'; }, 2500); return false; }
const download = (name, text, type) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type})); a.download = name; a.click(); };
$('bexp').onclick = () => { const k = ['date', 'pack', 'quad', 'min', 'vs', 've', 'mah', 'ir', 'note']; download('battery-log.csv', ['date,pack,quad,flight_min,start_v_cell,end_v_cell_rest,mah_charged,ir_mohm_cell,notes'].concat(BLOG.map(e => k.map(x => String(e[x] ?? '').replace(/,/g, ' ')).join(','))).join('\n') + '\n', 'text/csv'); };
$('bjson').onclick = () => download('battery-log.json', JSON.stringify(BLOG, null, 1), 'application/json');
$('bimp').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { const l = JSON.parse(await f.text()); if (Array.isArray(l)) { BLOG = l; bstore(BLOG); batRender(); $('bmsg').textContent = `Restored ${l.length} entries.`; } } catch (x) { $('bmsg').textContent = 'Not a battery-log backup.'; } };

// ---- Latency tab: the square flashes, the page finds the flash in the camera picture
const LAT = {skip: 0, on: false, stream: null, samples: [], white: false, flipAt: 0, waiting: false, lo: null, hi: null, counter: false, timer: null};
async function latCams() {
  try { const devs = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput');
    $('lcam').innerHTML = devs.map((d, i) => `<option value="${d.deviceId}">${d.label || 'camera ' + (i + 1)}</option>`).join('');
    const p = devs.find(d => /skydroid|uvc|usb|video/i.test(d.label)); if (p) $('lcam').value = p.deviceId; } catch (e) {}
}
const lcv = document.createElement('canvas'); lcv.width = 48; lcv.height = 36; const lg = lcv.getContext('2d', {willReadFrequently: true});
function latBright() {
  const v = $('lvid'); if (!v.videoWidth) return null;
  const w = v.videoWidth, h = v.videoHeight, s = Math.min(w, h) * 0.3;
  lg.drawImage(v, (w - s) / 2, (h - s) / 2, s, s, 0, 0, 48, 36);
  const px = lg.getImageData(0, 0, 48, 36).data; let sum = 0; for (let i = 0; i < px.length; i += 4) sum += px[i] + px[i + 1] + px[i + 2];
  return sum / (px.length / 4) / 3;
}
function latFrame(now, meta) {
  if (!LAT.on) return;
  const b = latBright(); const t = meta && meta.presentationTime ? meta.presentationTime : performance.now();
  if (b != null) {
    $('lbright').textContent = b.toFixed(0);
    if (LAT.lo != null && LAT.hi != null && LAT.waiting) {
      const mid = (LAT.lo + LAT.hi) / 2;
      if (LAT.white ? b > mid : b < mid) { LAT.samples.push(t - LAT.flipAt); LAT.waiting = false; latShow(); }
    }
    if (!LAT.waiting && LAT.skip > 0) LAT.skip--;
    else if (!LAT.waiting) { if (LAT.white) LAT.hi = LAT.hi == null ? b : 0.8 * LAT.hi + 0.2 * b; else LAT.lo = LAT.lo == null ? b : 0.8 * LAT.lo + 0.2 * b; }
  }
  const v = $('lvid');
  if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(latFrame); else requestAnimationFrame(latFrame);
}
function latFlip() {
  if (!LAT.on) return;
  requestAnimationFrame(() => {
    LAT.white = !LAT.white; $('ltarget').style.background = LAT.white ? '#fff' : '#000';
    LAT.flipAt = performance.now(); LAT.waiting = LAT.lo != null && LAT.hi != null && Math.abs(LAT.hi - LAT.lo) > 25;
    if (!LAT.waiting) LAT.skip = 3;                 // learning: ignore the first frames after a flip
  });
  if (LAT.samples.length >= 20) { latStop(); $('linfo').textContent = 'Done: 20 flashes measured.'; return; }
  LAT.timer = setTimeout(latFlip, 500 + Math.random() * 300);
}
function latShow() {
  const s = LAT.samples.slice().sort((a, b) => a - b), med = s[s.length >> 1];
  $('lres').textContent = `${med.toFixed(0)} ms`; $('linfo').textContent = `median of ${s.length} flashes · min ${s[0].toFixed(0)} · max ${s[s.length - 1].toFixed(0)} ms`;
  const x = s.map((_, i) => i + 1); plot($('lhist'), {series: [{x, y: s, color: PC[0], label: 'sorted samples (ms)'}], ymin: 0, title: 'samples, sorted (ms)'});
}
async function latStart() {
  latStop(); LAT.samples = []; LAT.lo = LAT.hi = null; LAT.white = false; $('lres').textContent = '…';
  try {
    const id = $('lcam').value;
    LAT.stream = await navigator.mediaDevices.getUserMedia({video: id ? {deviceId: {exact: id}, frameRate: {ideal: 60}} : true, audio: false});
    $('lvid').srcObject = LAT.stream; if (!id) await latCams();
  } catch (e) { $('linfo').textContent = 'No camera: ' + e.message; return; }
  LAT.on = true; $('linfo').textContent = 'Learning black and white, then measuring …';
  const v = $('lvid'); if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(latFrame); else requestAnimationFrame(latFrame);
  LAT.timer = setTimeout(latFlip, 800);
}
function latStop() { LAT.on = false; clearTimeout(LAT.timer); if (LAT.stream) LAT.stream.getTracks().forEach(t => t.stop()); LAT.stream = null; }
$('lstart').onclick = latStart; $('lstop').onclick = () => { latStop(); $('linfo').textContent = 'Stopped.'; };
$('lmode').onclick = () => {   // millisecond counter: photograph screen and goggles/receiver together, the difference is the delay
  LAT.counter = !LAT.counter; $('lmode').textContent = LAT.counter ? 'Flash mode' : 'Counter mode';
  $('ltarget').style.background = '#000';
  const tick = () => { if (!LAT.counter) { $('lcount').textContent = ''; return; } $('lcount').textContent = (performance.now() % 100000).toFixed(0).padStart(5, '0'); requestAnimationFrame(tick); };
  tick();
  if (LAT.counter) $('linfo').textContent = 'Counter mode: point the camera at the counter, show the video next to it, take a photo of both; the difference between the two numbers is the delay.';
};
if (navigator.mediaDevices) latCams();


// start on the last used tab
try { const t = localStorage.getItem('tab'); if (t && TABS[t]) showTab(t); } catch (e) {}
