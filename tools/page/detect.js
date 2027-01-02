// ---- object detection on any picture of this page (YOLO, ONNX Runtime Web). It runs in a worker of its own: neither the display nor the AI pilot waits for it.
// Boxes are kept as [x, y, w, h] in widths of the picture (0..1 across), so they fit every size it is drawn in.
const DETECT = window.DETECT = (() => {
const X = {on: false, dets: [], ms: 0, fps: 0, ep: '', err: '', tr: null, events: [], ok: true}, say = (id, t) => { const e = $(id); if (e && e._t !== t) { e._t = t; e.textContent = t; } };
const LIB = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/';
const MODELS = {coco: {file: 'yolo11n.onnx', name: 'COCO: everyday things, from the side', short: 'COCO'}, visdrone: {file: 'visdrone.onnx', name: 'VisDrone: traffic and people, from above', short: 'VisDrone'}, own: {file: '', name: 'Own YOLO file (.onnx)', short: 'own model'}};
const S = X.S = Object.assign({model: 'coco', conf: 0.35, rate: 15, classes: '', boxes: true, signal: true, every: 5}, (() => { try { return JSON.parse(localStorage.getItem('detect')) || {}; } catch (e) { return {}; } })());
const keep = () => { try { localStorage.setItem('detect', JSON.stringify(S)); } catch (e) {} };
// one colour per kind of object, the same everywhere; things that are easily mistaken for each other share a group, so an object may change its name without becoming a new one
const KIND = {car: ['#338ced', 'v'], van: ['#9887ef', 'v'], truck: ['#e24d8b', 'v'], bus: ['#0aac23', 'v'], train: ['#0aac23', 't'], person: ['#e76624', 'p'], pedestrian: ['#e76624', 'p'], people: ['#d28e05', 'p'], motor: ['#00a888', 'm'], motorcycle: ['#00a888', 'm'], motorbike: ['#00a888', 'm'], bicycle: ['#eb6263', 'm'], tricycle: ['#7fb2a8', 'm'], 'awning-tricycle': ['#7fb2a8', 'm']};
const NICE = {motor: 'motorbike', 'awning-tricycle': 'covered tricycle', people: 'rider, sitting', others: 'other'}, colour = n => (KIND[n] || ['#a3afb2'])[0], nice = n => NICE[n] || n, group = n => (KIND[n] || [0, n])[1];
X.colour = colour; X.nice = nice;

// ---- the worker: letterbox, network, boxes, doubles out
function work() {
  let s = null, M = null; const c = new OffscreenCanvas(640, 640), g = c.getContext('2d', {willReadFrequently: true});
  const over = (a, b) => { const w = Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0]), h = Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]); if (w <= 0 || h <= 0) return 0; const i = w * h; return i / (a[2] * a[3] + b[2] * b[3] - i); };
  function boxes(o, conf, P) {                                   // Ultralytics exports: [1, 4 + classes, n] or turned round; or already sorted out: [1, n, 6]
    const [, a, b] = o.dims, D = o.data, out = [], add = (x, y, w, h, p, k) => out.push([(x - P.dx) / P.s / P.iw, (y - P.dy) / P.s / P.iw, w / P.s / P.iw, h / P.s / P.iw, p, k]);
    if (b === 6 && a <= 1000) { for (let j = 0; j < a; j++) { const i = j * 6; if (D[i + 4] >= conf) add(D[i], D[i + 1], D[i + 2] - D[i], D[i + 3] - D[i + 1], D[i + 4], Math.round(D[i + 5])); } return out; }
    const turned = a > b, n = turned ? a : b, K = (turned ? b : a) - 4, v = turned ? (k, j) => D[j * b + k] : (k, j) => D[k * n + j];
    for (let j = 0; j < n; j++) { let p = conf, k = -1; for (let q = 0; q < K; q++) { const x = turned ? D[j * b + 4 + q] : D[(4 + q) * n + j]; if (x >= p) { p = x; k = q; } } if (k >= 0) { const w = v(2, j), h = v(3, j); add(v(0, j) - w / 2, v(1, j) - h / 2, w, h, p, k); } }
    out.sort((q, r) => r[4] - q[4]); const kept = []; for (const q of out) { if (kept.length >= 600) break; if (!kept.some(r => { const u = over(q, r); return u > 0.45 && r[5] === q[5] || u > 0.75; })) kept.push(q); } return kept; }
  onmessage = async e => { const m = e.data; try {
    if (m.load) {
      if (!self.ort) { importScripts(m.lib + 'ort.webgpu.min.js'); ort.env.wasm.wasmPaths = m.lib; ort.env.wasm.numThreads = 1; ort.env.logLevel = 'error'; }
      if (s) { await s.release(); s = null; } M = m.info; let ep = 'cpu'; const bytes = new Uint8Array(m.load);
      const ad = m.gpu && navigator.gpu ? await navigator.gpu.requestAdapter({powerPreference: 'high-performance'}).catch(() => null) : null, soft = ad && (ad.isFallbackAdapter || ad.info && (ad.info.isFallbackAdapter || /swiftshader|llvmpipe/i.test(ad.info.architecture + ad.info.description)));          // a graphics card that is only software is slower than the processor
      if (ad && (!soft || m.gpu === 2)) try { s = await ort.InferenceSession.create(bytes, {executionProviders: ['webgpu']}); await s.run({[s.inputNames[0]]: new ort.Tensor('float32', new Float32Array(3 * M.size * M.size), [1, 3, M.size, M.size])}); ep = 'graphics card'; } catch (x) { s = null; }
      if (!s) s = await ort.InferenceSession.create(bytes, {executionProviders: ['wasm']}); postMessage({id: m.id, ep}); return; }
    const b = m.pic, iw = b.width, ih = b.height, N = M.size, H = M.free ? Math.max(32, Math.ceil(N * Math.min(1, ih / iw) / 32) * 32) : N, W = M.free && ih > iw ? Math.max(32, Math.ceil(N * iw / ih / 32) * 32) : N, HH = ih > iw ? N : H, k = Math.min(W / iw, HH / ih), nw = Math.round(iw * k), nh = Math.round(ih * k), dx = (W - nw) >> 1, dy = (HH - nh) >> 1, A = W * HH;
    if (c.width !== W || c.height !== HH) { c.width = W; c.height = HH; } g.fillStyle = 'rgb(114,114,114)'; g.fillRect(0, 0, W, HH); g.drawImage(b, dx, dy, nw, nh); b.close();
    const p = g.getImageData(0, 0, W, HH).data, x = new Float32Array(3 * A); for (let i = 0; i < A; i++) { x[i] = p[i * 4] / 255; x[A + i] = p[i * 4 + 1] / 255; x[2 * A + i] = p[i * 4 + 2] / 255; }
    const t = performance.now(), r = await s.run({[s.inputNames[0]]: new ort.Tensor('float32', x, [1, 3, HH, W])}), o = r[s.outputNames[0]]; if (o.getData && o.location && o.location !== 'cpu') await o.getData(true);
    postMessage({id: m.id, dets: boxes(o, m.conf, {iw, dx, dy, s: k}), ms: performance.now() - t, ar: ih / iw});
  } catch (x) { postMessage({id: m.id, err: String(x && x.message || x).slice(0, 300)}); } }; }
let W = null, n = 0; const wait = new Map();
const ask = (m, move) => new Promise((ok, no) => { if (!W) { W = new Worker(URL.createObjectURL(new Blob([`(${work})()`], {type: 'text/javascript'}))); W.onmessage = e => { const q = wait.get(e.data.id); if (!q) return; wait.delete(e.data.id); if (e.data.err) q[1](new Error(e.data.err)); else q[0](e.data); }; W.onerror = e => { for (const q of wait.values()) q[1](new Error(e.message || 'the worker stopped')); wait.clear(); W = null; have = ''; }; } m.id = ++n; wait.set(n, [ok, no]); W.postMessage(m, move); });

// ---- models: from this browser, from next to the page, or fetched by live_telemetry.py
function read(buf) {                                             // Ultralytics files carry the names of their classes and the input size as text at the end
  const b = new Uint8Array(buf), t = new TextDecoder('latin1').decode(b.subarray(Math.max(0, b.length - 65536))), l = (t.match(/\{0: '[^}]*\}/g) || []).pop() || '', names = [...l.matchAll(/\d+: ["']([^"']*)["']/g)].map(m => m[1]), z = t.match(/\[(\d{3,4}), \d{3,4}\]/);
  if (!names.length) throw new Error('no class names in this file: it has to be a YOLO model exported by Ultralytics'); return {names, size: z ? +z[1] : 640, free: /'dynamic': True/.test(t)}; }
let have = '', loading = null;
async function bytes(key, note) {
  const M = MODELS[key]; const kept = await IDB.get('models', key).catch(() => null); if (kept) return kept.bytes || kept;
  if (!M.file) throw new Error('Choose your .onnx file first.');
  const get = async () => { const r = SERVED ? await fetch(M.file).then(r => r.ok ? r : null).catch(() => null) : await ownFile(M.file); if (!r) return null; note(`Loading ${M.short} …`); return r.arrayBuffer(); };
  let b = await get(); if (b) return b;
  if (SERVED && key === 'coco') { for (let i = 0; i < 600; i++) { const s = (await (await fetch(i ? '/models/state' : '/models', i ? {} : {method: 'POST', body: JSON.stringify({name: M.file})})).json())[M.file]; if (!s) break; if (s.error) throw new Error('Download failed: ' + s.error); if (s.here && (b = await get())) return b; note(`Downloading ${M.short}: ${s.size ? Math.round(s.done / s.size * 100) : 0} %`); await new Promise(f => setTimeout(f, 400)); } }
  throw new Error(key === 'visdrone' ? 'The VisDrone model is not here yet. Choose your visdrone.onnx once, it stays in this browser. To make one: python tools/get_models.py visdrone' : 'The model file yolo11n.onnx is not next to this page. Choose it once, it stays in this browser.'); }
X.ready = (note = () => {}) => {                                  // resolves when the chosen model can be asked; loads it only once
  if (loading) return loading; if (have === S.model && W) return Promise.resolve(); const key = S.model;
  return loading = (async () => { try { X.err = ''; const b = await bytes(key, note); const info = read(b); note(`Starting ${MODELS[key].short} …`); const o = new URLSearchParams(location.search), gpu = o.has('gpu') ? 2 : !o.has('cpu'), r = await ask({load: b.slice(0), lib: LIB, info, gpu}); X.info = info; X.ep = r.ep; have = key; X.names = info.names; $('detlist').replaceChildren(...info.names.map(n => new Option(nice(n)))); note(''); } finally { loading = null; } if (S.model !== key) return X.ready(note); })(); };
X.has = async key => !!await IDB.get('models', key).catch(() => null) || SERVED && await fetch('/models/state').then(r => r.json()).then(j => !!(j[MODELS[key].file] || {}).here).catch(() => false);
X.fit = async kind => { if (S.chosen) return; const key = ['dji', 'file'].includes(kind) && await X.has('visdrone') ? 'visdrone' : 'coco'; if (key !== S.model) { S.model = key; show(); } };          // until you choose one yourself
X.use = async file => { const b = await file.arrayBuffer(), info = read(b), key = info.names.includes('awning-tricycle') ? 'visdrone' : info.names.length === 80 && info.names[0] === 'person' ? 'coco' : 'own'; await IDB.put('models', key, {bytes: b, name: file.name}).catch(() => {}); S.model = key; S.chosen = true; have = ''; keep(); show(); return key; };
X.look = async (source, conf = S.conf) => { await X.ready(); const pic = await createImageBitmap(source), r = await ask({pic, conf}, [pic]); X.ms += (r.ms - X.ms) * (X.ms ? 0.2 : 1); return r; };
const wanted = () => { const l = S.classes.toLowerCase().split(',').map(s => s.trim()).filter(Boolean); return l.length ? new Set(X.names.map((n, i) => l.includes(n) || l.includes(nice(n)) ? i : -1).filter(i => i >= 0)) : null; }; X.wanted = wanted;

// ---- one number for each object as long as it is in the picture. Every look: where should it be now, which box is nearest, first the sure boxes, then the doubtful ones for objects already known
class Tracker {
  constructor(names) { Object.assign(this, {names, list: [], next: 1, t: null, gone: [], drift: [0, 0], done: []}); }
  update(all, t, conf) {
    const dt = this.t == null ? 0 : Math.max(1e-3, t - this.t), G = i => group(this.names[i]), age = Math.max(1, 5 * dt), fresh = [], closed = []; this.t = t; if (dt > 3) { closed.push(...this.close()); }
    for (const o of this.list) { const v = o.hits > 1 ? [o.vx, o.vy] : this.drift; o.q = [o.b[0] + v[0] * (t - o.last), o.b[1] + v[1] * (t - o.last), o.b[2], o.b[3]]; }
    const left = new Set(all.keys()), free = new Set(this.list), match = (ok, tight) => { const P = []; for (const i of left) { const d = all[i]; if (!ok(d)) continue; for (const o of free) { if (G(o.k) !== G(d[5]) || tight && !o.id) continue; const s = near(o.q, d) * (o.k === d[5] ? 1 : 0.85); if (s > 0.2) P.push([s, o, i]); } } P.sort((a, b) => b[0] - a[0]);
      for (const [, o, i] of P) { if (!free.has(o) || !left.has(i)) continue; free.delete(o); left.delete(i); const d = all[i], h = Math.max(1e-3, t - o.last), f = o.hits > 1 ? 0.4 : 1; o.vx += ((d[0] + d[2] / 2 - o.b[0] - o.b[2] / 2) / h - o.vx) * f; o.vy += ((d[1] + d[3] / 2 - o.b[1] - o.b[3] / 2) / h - o.vy) * f; o.b = d.slice(0, 4); o.p = d[4]; o.votes[d[5]] = (o.votes[d[5]] || 0) + d[4]; o.k = +Object.keys(o.votes).reduce((a, b) => o.votes[b] > o.votes[a] ? b : a); o.hits++; o.last = t; if (d[4] > o.best) { o.best = d[4]; o.top = true; } if (!o.id && (o.hits >= 3 || o.hits >= 2 && dt > 0.3)) { o.id = this.next++; fresh.push(o); } } };
    match(d => d[4] >= conf); match(d => d[4] < conf, true);
    for (const i of left) { const d = all[i]; if (d[4] >= conf) this.list.push({id: 0, k: d[5], b: d.slice(0, 4), p: d[4], best: d[4], top: true, votes: {[d[5]]: d[4]}, vx: this.drift[0], vy: this.drift[1], hits: 1, first: t, last: t}); }
    const v = this.list.filter(o => o.last === t && o.hits > 2), mid = k => { const l = v.map(o => o[k]).sort((a, b) => a - b); return l[l.length >> 1]; }; if (v.length > 3) this.drift = [mid('vx'), mid('vy')];          // how the picture itself moves: new objects start with it
    this.list = this.list.filter(o => { const out = o.q && (o.q[0] > 1.02 || o.q[1] < -0.02 - o.q[3] || o.q[0] + o.q[2] < -0.02); if (t - o.last > (o.id ? age : dt * 1.5) || out && o.last < t) { if (o.id) { closed.push(o); this.done.push(o); } return false; } return true; });
    return {seen: this.list.filter(o => o.last === t), fresh, closed}; }
  close() { const l = this.list.filter(o => o.id); this.done.push(...l); this.list = []; return l; }
  totals() { const T = {}; for (const o of [...this.done, ...this.list]) if (o.id) { const n = this.names[o.k]; T[n] = (T[n] || 0) + 1; } return T; } }
function near(a, b) {                                             // 1 = same place and size; small objects may move by more than their own size between two looks
  const w = Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0]), h = Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]), A = a[2] * a[3], B = b[2] * b[3], i = w > 0 && h > 0 ? w * h : 0, u = i / (A + B - i), r = Math.min(A, B) / Math.max(A, B), d = Math.hypot(a[0] + a[2] / 2 - b[0] - b[2] / 2, a[1] + a[3] / 2 - b[1] - b[3] / 2) / Math.sqrt((A + B) / 2);
  return Math.max(u, r > 0.35 ? 0.75 * (1 - d / 1.1) * Math.sqrt(r) : 0); }
X.Tracker = Tracker;

// ---- drawing: shared by the front window, the head-up display, recordings and the video tab
X.paint = (g, list, ox, oy, pw, sc = 1) => {
  const many = list.length > 14; g.save(); g.font = `600 ${Math.round(12 * sc)}px Bahnschrift,"DIN Alternate","Segoe UI",sans-serif`; g.textBaseline = 'middle'; g.textAlign = 'left'; g.shadowBlur = 0; g.lineJoin = 'miter';
  for (const o of list) { const [x, y, w, h] = o.b, X0 = ox + x * pw, Y0 = oy + y * pw, w1 = w * pw, h1 = h * pw, c = colour(o.n); g.strokeStyle = '#000a'; g.lineWidth = 3.5 * sc; g.strokeRect(X0, Y0, w1, h1); g.strokeStyle = c; g.lineWidth = (o.id ? 2 : 1) * sc; g.strokeRect(X0, Y0, w1, h1);
    if (many && w1 < 38 * sc) continue; const t = o.id ? `${nice(o.n)} ${o.id}` : nice(o.n), tw = g.measureText(t).width + 8 * sc, th = 16 * sc, ty = Y0 - th >= oy ? Y0 - th : Y0 + h1; g.fillStyle = c; g.fillRect(X0 - sc, ty, tw, th); g.fillStyle = '#0b0f11'; g.fillText(t, X0 + 3 * sc, ty + th / 2 + 0.5); }
  g.restore(); };
const named = l => l.map(o => ({b: o.b, id: o.id, n: X.names[o.k], p: o.p}));

// ---- live, on the front window
const vid = $('vid'), box = (W, H) => { const r = (vid.videoWidth || 16) / (vid.videoHeight || 9), pw = Math.min(W, H * r), ph = pw / r; return {ox: (W - pw) / 2, oy: (H - ph) / 2, pw, ph}; };
const picture = () => $('vidcard').classList.contains('on') && vid.videoWidth > 0 && vid.readyState >= 2, analog = () => SRC.kind === 'camera';
let sc = null; function signal() {                                // an analog receiver without a signal shows one colour or snow: neighbouring points of a real picture are alike, those of snow are not
  sc = sc || Object.assign(document.createElement('canvas'), {width: 320, height: 240}); const g = sc.getContext('2d', {willReadFrequently: true}), w = Math.min(320, vid.videoWidth >> 1), h = Math.min(240, vid.videoHeight >> 1); g.drawImage(vid, (vid.videoWidth - w) >> 1, (vid.videoHeight - h) >> 1, w, h, 0, 0, w, h); const p = g.getImageData(0, 0, w, h).data; let a = 0, b = 0, aa = 0, bb = 0, ab = 0, n = 0;
  for (let y = 0; y < h; y += 2) for (let x = 0; x < w - 1; x += 2) { const i = (y * w + x) * 4 + 1, u = p[i], v = p[i + 4]; a += u; b += v; aa += u * u; bb += v * v; ab += u * v; n++; } const va = aa / n - (a / n) ** 2, vb = bb / n - (b / n) ** 2; if (Math.sqrt(va) < 5) return 'one colour'; return (ab / n - a * b / n / n) / Math.max(1e-6, Math.sqrt(va * vb)) < 0.8 ? 'snow' : ''; }
let last = 0, sig = 0, beat = performance.now(), looks = 0, run = 0;
async function live() {
  const me = ++run; await X.fit(SRC.kind); if (me !== run) return;
  if (SRC.kind === 'file' && FILM.R && S.model !== 'visdrone') { X.note = ''; X.replay = true; status.k = null; while (X.on && me === run && SRC.kind === 'file' && FILM.el) { X.dets = VIDEO.boxesAt(FILM.R, FILM.el.currentTime); draw(); await new Promise(f => setTimeout(f, 30)); } X.replay = false; if (X.on && me === run) return live(); return; }          // the example without the big model: what was counted beforehand
  try { await X.ready(t => { X.note = t; status(); }); } catch (e) { X.err = e.message; X.set(false, true); status(); return; } X.note = ''; X.tr = new Tracker(X.names); X.events = [];
  while (X.on && me === run) {
    const t = performance.now(); if (!picture() || t - last < 1000 / S.rate - 4) { if (!picture()) { X.dets = []; draw(); } await new Promise(f => setTimeout(f, picture() ? 6 : 200)); continue; } last = t;
    if (X.tr.names !== X.names) { X.tr = new Tracker(X.names); } if (S.signal && analog()) { if (t - sig > 400) { sig = t; X.lost = signal(); } } else X.lost = '';
    if (X.lost) { X.dets = []; draw(); await new Promise(f => setTimeout(f, 100)); continue; }
    try { const r = await X.look(vid, S.conf * 0.5), only = wanted(); if (!X.on || me !== run) break; const q = X.tr.update(only ? r.dets.filter(d => only.has(d[5])) : r.dets, t / 1000, S.conf); X.dets = named(q.seen.filter(o => o.p >= S.conf || o.id)); for (const [kind, l] of [['appear', q.fresh], ['leave', q.closed]]) for (const o of l) note(kind, o, r.ar); }
    catch (e) { X.err = e.message; X.set(false, true); break; }
    looks++; if (t - beat > 1000) { X.fps = looks * 1000 / (t - beat); looks = 0; beat = t; } draw(); }
  if (me === run) { X.dets = []; draw(); } status(); }
const note = (kind, o, ar) => { X.events.push({ts: new Date().toISOString(), event: kind, id: o.id, class: X.names[o.k], best_conf: +o.best.toFixed(3), seconds: +(o.last - o.first).toFixed(2), bbox: [o.b[0], o.b[1] / ar, o.b[2], o.b[3] / ar].map(v => +v.toFixed(4))}); if (X.events.length > 20000) X.events.splice(0, 1000); };
function draw() { const c = $('detov'), g = c.clientWidth ? fitCanvas(c) : null; if (g && X.on && S.boxes) { const r = box(c.clientWidth, c.clientHeight); X.paint(g, X.dets, r.ox, r.oy, r.pw, Math.max(0.8, r.pw / 900)); } status(); }
X.hud = (g, ox, oy, pw, s) => { if (X.on && S.boxes) X.paint(g, X.dets, ox, oy, pw, s); };
let shown = 0; function status() {
  const b = $('detbtn'); b.classList.toggle('ok', X.on && !X.note && !X.lost); b.classList.toggle('warn', !!(X.on && (X.note || X.lost))); b.setAttribute('aria-pressed', X.on); say('detbtn', !X.on ? 'Detection off' : X.note ? 'Loading …' : X.lost ? 'NO SIGNAL' : `Detection: ${X.dets.length}`); if (performance.now() - shown < 150 && X.on) return; shown = performance.now();
  say('deton', X.on ? 'Turn off' : 'Turn on'); $('deton').classList.toggle('stop', X.on); say('detmsg', X.err || X.note || (X.lost ? `No signal (${X.lost})` : X.replay ? 'Example, counted beforehand with VisDrone' : X.on && !picture() ? 'No picture in the front window yet' : X.on ? X.ms > 500 ? `${(X.ms / 1000).toFixed(1)} s a look on the ${X.ep === 'cpu' ? 'processor' : X.ep}: too slow to follow live. The Video tab counts without hurry` : `${X.fps.toFixed(0)} looks/s, ${X.ms.toFixed(0)} ms each on the ${X.ep === 'cpu' ? 'processor' : X.ep}` : 'Works on every picture in the front window')); $('detmsg').classList.toggle('bad', !!X.err); $('detfile').hidden = !(X.err && /[Cc]hoose/.test(X.err)) && S.model !== 'own';
  const T = X.replay ? Object.fromEntries(FILM.R.kinds.map(k => [k.n, k.count])) : X.tr ? X.tr.totals() : {}, now = {}; for (const o of X.dets) now[o.n] = (now[o.n] || 0) + 1; const k = [...new Set([...Object.keys(T), ...Object.keys(now)])].sort((a, b) => (T[b] || 0) - (T[a] || 0)), key = k.map(n => n + (now[n] || 0) + '/' + (T[n] || 0)).join(); if (status.k === key + X.on) return; status.k = key + X.on;
  const chip = (n, t) => { const e = document.createElement('span'); e.style.setProperty('--c', colour(n)); e.textContent = `${nice(n)} ${t}`; return e; }; $('detsum').replaceChildren(...(X.on ? k.filter(n => now[n]).slice(0, 6).map(n => chip(n, now[n])) : [])); $('detcount').replaceChildren(...(k.length ? [Object.assign(document.createElement('tr'), {innerHTML: '<th></th><th>now</th><th>counted</th>'}), ...k.map(n => { const r = document.createElement('tr'); r.innerHTML = '<td></td><td></td><td></td>'; r.children[0].append(chip(n, '')); r.children[1].textContent = now[n] || 0; r.children[2].textContent = T[n] || 0; return r; })] : [])); $('detnone').hidden = !!k.length; }
X.set = (on, quiet) => { if (on === X.on) return; X.on = on; if (on) { X.err = ''; live(); } else { run++; X.dets = []; X.note = X.lost = ''; draw(); } if (!quiet && window.slog) slog(on ? 'Object detection on' : 'Object detection off'); status(); };
$('detbtn').onclick = $('deton').onclick = () => X.set(!X.on);

// ---- settings: the same block here and in the video tab
function block(el) { el.innerHTML = `<label>model<select data-k="model">${Object.entries(MODELS).map(([k, m]) => `<option value="${k}">${m.name}</option>`).join('')}</select></label><label>sure enough from <b></b><input type="range" data-k="conf" min="0.1" max="0.9" step="0.05"></label><label>only these <input type="text" data-k="classes" placeholder="all, or: car, person" list="detlist"></label>`;
  for (const e of el.querySelectorAll('[data-k]')) e.addEventListener(e.type === 'range' ? 'input' : 'change', () => { const k = e.dataset.k; S[k] = k === 'conf' ? +e.value : e.value; if (k === 'model') S.chosen = true; keep(); if (k === 'model') { X.err = ''; status.k = null; if (X.on) { X.set(false, true); X.set(true, true); } } show(); }); }
function show() { for (const e of document.querySelectorAll('.detset [data-k]')) { if (document.activeElement !== e || e.type !== 'text') e.value = S[e.dataset.k]; const b = e.parentElement.querySelector('b'); if (b) b.textContent = Math.round(S.conf * 100) + ' %'; } $('detrate').value = S.rate; $('detratev').textContent = S.rate + ' a second'; $('detboxes').checked = S.boxes; $('detsig').checked = S.signal; status(); }
for (const e of document.querySelectorAll('[data-block]')) block(e); $('detrate').oninput = () => { S.rate = +$('detrate').value; keep(); show(); }; $('detboxes').onchange = () => { S.boxes = $('detboxes').checked; keep(); draw(); }; $('detsig').onchange = () => { S.signal = $('detsig').checked; keep(); };
for (const id of ['detonnx', 'vaonnx']) $(id).onchange = async () => { const f = $(id).files[0]; $(id).value = ''; if (!f) return; try { const k = await X.use(f); X.err = ''; if (window.slog) slog(`Detection model ${f.name} kept in this browser (${MODELS[k].short})`, 'ok'); if (id === 'detonnx') { X.set(false, true); X.set(true); } else VIDEO.say(`${MODELS[k].short} is ready`); } catch (e) { X.err = e.message; if (id === 'vaonnx') VIDEO.say(e.message, true); status(); } };
$('detreset').onclick = () => { if (X.tr) X.tr = new Tracker(X.names); X.events = []; status.k = null; status(); };

// ---- keep it: photo, video with or without boxes, list of events
const stamp = () => new Date().toISOString().slice(0, 19).replace(/[T:]/g, '-'), save = X.save = (blob, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); };
const shot = (c, boxes) => { const g = c.getContext('2d'); g.drawImage(vid, 0, 0, c.width, c.height); if (boxes) X.paint(g, X.dets, 0, 0, c.width, Math.max(0.8, c.width / 1100)); };
$('detsnap').onclick = () => { if (!picture()) { X.err = 'No picture in the front window yet'; status(); return; } const c = document.createElement('canvas'); c.width = vid.videoWidth; c.height = vid.videoHeight; shot(c, S.boxes && X.on); c.toBlob(b => save(b, `picture-${stamp()}.png`)); };
$('detevents').onclick = () => save(new Blob([X.events.map(e => JSON.stringify(e)).join('\n') + '\n'], {type: 'application/x-ndjson'}), `objects-${stamp()}.jsonl`);
let rec = null; X.type = () => window.MediaRecorder && ['video/mp4;codecs=avc1', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'].find(t => MediaRecorder.isTypeSupported(t));
$('detrec').onclick = () => {
  if (rec) { rec.stop(); return; } if (!picture()) { X.err = 'No picture in the front window yet'; status(); return; } const c = document.createElement('canvas'), type = X.type(), parts = [], t0 = performance.now(), withBoxes = $('detrecbox').checked; if (!type) { X.err = 'This browser cannot record video.'; status(); return; } c.width = vid.videoWidth & ~1; c.height = vid.videoHeight & ~1; shot(c, false);
  const tick = new Worker(URL.createObjectURL(new Blob(['setInterval(() => postMessage(0), 33)'], {type: 'text/javascript'}))); tick.onmessage = () => { if (picture()) shot(c, withBoxes && X.on); $('detrec').textContent = `Stop (${((performance.now() - t0) / 1000).toFixed(0)} s)`; };
  rec = new MediaRecorder(c.captureStream(30), {mimeType: type, videoBitsPerSecond: 8e6}); rec.ondataavailable = e => e.data.size && parts.push(e.data); rec.onstop = () => { tick.terminate(); rec = null; $('detrec').textContent = 'Record video'; $('detrec').classList.remove('stop'); const b = X.film = new Blob(parts, {type: type.split(';')[0]}), name = `drone-${stamp()}.${/mp4/.test(type) ? 'mp4' : 'webm'}`; save(b, name); $('detana').hidden = false; $('detana').onclick = () => { showTab('vid'); VIDEO.open(new File([b], name, {type: b.type})); }; }; rec.start(1000); $('detrec').classList.add('stop'); };
X.names = []; show(); return X; })();
