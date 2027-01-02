// ---- AI control: see (find the target in the video) -> decide (what the sticks should do) -> steer (radio or vJoy bridge)
// Seeing: gate = a coloured frame with a hole (any size or tilt) or four coloured corners; marker = coloured patch; object = its look.
// Deciding: with attitude and speed telemetry the target's true direction is known, so the quad flies its speed and path at it;
// without telemetry it falls back to "keep it in the middle". Nothing goes out unless "Steer for real" is ticked.
(() => {
const C = window.COP = {state: 'off', phase: 'off', hsv: null, sk: 0.45, ref: null, out: null, last: null, next: null, on: false, pick: false, fps: 0, ms: 0, agree: [], bridge: null, gates: 0};
const cv = document.createElement('canvas'), cx = cv.getContext('2d', {willReadFrequently: true});
const clamp = (v, a) => Math.max(-a, Math.min(a, v)), mode = () => $('aimode').value;
// how the rule-based pilot flies; practising in the built-in simulator changes a copy of these (GAME.coach), everywhere else they stay as they are
// speed: factor on the speed slider, yaw / drift / run / climb: how hard it corrects, slow: degrees off the nose at which it flies half fast, pass and through: speed and metres straight on behind a gate,
// turn: how much it turns towards the next gate while still passing this one, seek: turn rate while looking for a gate
const BASE = C.BASE = {speed: 1, yaw: 1.1, drift: 14, run: 12, climb: 2, slow: 40, pass: 0.8, through: 2.5, turn: 0, seek: 16}; C.P = null;
const clk = () => RIDE.on ? RIDE.t : window.GAME && GAME.on ? GAME.clock : performance.now();                    // the simulator has its own time: practising runs faster than the clock on the wall
const say = (id, t) => { const e = $(id); if (e._t !== t) { e._t = t; e.textContent = t; } };       // touch the page only when something changed
function hsv(r, g, b) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn; let h = 0;
  if (d) h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [(h * 60 + 360) % 360, mx ? d / mx : 0, mx / 255];
}
// picture rectangle inside the element (object-fit: contain)
function rect(v, W, H) { const vr = window.GAME && GAME.on ? 16 / 9 : (v.videoWidth || 4) / (v.videoHeight || 3), pw = Math.min(W, H * vr), ph = pw / vr; return {ox: (W - pw) / 2, oy: (H - ph) / 2, pw, ph}; }
function grab(w = mode() === 'object' ? 160 : 320) {
  const game = window.GAME && GAME.on, v = RIDE.on ? RIDE.cv : game ? GAME.eye : $('vid'); if (!game && !RIDE.on && (!v.videoWidth || v.readyState < 2)) return null;
  const h = game ? Math.round(w * 9 / 16) : RIDE.on ? Math.max(1, Math.round(w * v.height / v.width)) : Math.max(1, Math.round(w * v.videoHeight / v.videoWidth)); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  cx.drawImage(v, 0, 0, w, h); const px = cx.getImageData(0, 0, w, h).data; return {w, h, px, p32: new Uint32Array(px.buffer)};
}

// ---- colour: one table with all 32768 colours (5 bits each) says "is target colour", so a picture costs one lookup per pixel
const HSV15 = (() => { const t = new Float32Array(32768 * 3); for (let i = 0; i < 32768; i++) t.set(hsv(((i >> 10) & 31) * 8.226, ((i >> 5) & 31) * 8.226, (i & 31) * 8.226), i * 3); return t; })();
const idx = v => ((v & 0xF8) << 7) | ((v >> 6) & 0x3E0) | ((v >> 19) & 0x1F);
const lut = new Uint8Array(32768); let lutKey = '';
function setLut([H0, S0, V0], tol, sk) {
  const key = [H0, S0, V0, tol, sk].map(x => (+x).toFixed(3)).join(); if (key === lutKey) return; lutKey = key;
  const sMin = Math.max(0.2, S0 * sk), vMin = Math.max(0.12, V0 * 0.35);
  for (let i = 0; i < 32768; i++) { const dh = Math.abs(((HSV15[i * 3] - H0 + 540) % 360) - 180); lut[i] = dh <= tol && HSV15[i * 3 + 1] >= sMin && HSV15[i * 3 + 2] >= vMin ? 1 : 0; }
}
let lab = new Int16Array(0), queue = new Int32Array(0);
const hits = (f, i) => f.eye ? f.eye[i] : lut[idx(f.p32[i])];                                // is this pixel gate? by colour, or by the network
// connected patches of the target colour; lab keeps which patch each pixel belongs to
function patches(f, minCnt) {
  const {w, h, p32} = f, n = w * h; if (lab.length !== n) { lab = new Int16Array(n); queue = new Int32Array(n); }
  if (f.eye) for (let i = 0; i < n; i++) lab[i] = -f.eye[i]; else for (let i = 0; i < n; i++) { const v = p32[i]; lab[i] = -lut[((v & 0xF8) << 7) | ((v >> 6) & 0x3E0) | ((v >> 19) & 0x1F)]; }
  const out = []; let id = 0;
  for (let i = 0; i < n; i++) {
    if (lab[i] !== -1) continue; if (++id > 32000) break; let qh = 0, qt = 0, sx = 0, sy = 0, x0 = w, x1 = -1, y0 = h, y1 = -1; queue[qt++] = i; lab[i] = id;
    while (qh < qt) { const k = queue[qh++], x = k % w, y = (k / w) | 0; sx += x; sy += y; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      for (let yy = y > 0 ? y - 1 : 0, ye = y < h - 1 ? y + 1 : y; yy <= ye; yy++) for (let xx = x > 0 ? x - 1 : 0, xe = x < w - 1 ? x + 1 : x; xx <= xe; xx++) { const m = yy * w + xx; if (lab[m] === -1) { lab[m] = id; queue[qt++] = m; } } }
    if (qt >= minCnt) out.push({id, cnt: qt, cx: sx / qt, cy: sy / qt, x0, x1, y0, y1});
  }
  return out.sort((a, b) => b.cnt - a.cnt);
}
// is this patch a frame? the middle is open and at least three sides are there. q = 0..1
function frameQuality(b, w) {
  const bw = b.x1 - b.x0 + 1, bh = b.y1 - b.y0 + 1; if (bw < 6 || bh < 6 || bw / bh > 3 || bh / bw > 3) return null;
  const T = new Uint8Array(bw), B = new Uint8Array(bw), L = new Uint8Array(bh), R = new Uint8Array(bh), mx = bw * 0.32, my = bh * 0.32; let inner = 0, cells = 0;
  for (let y = 0; y < bh; y++) { const row = (y + b.y0) * w + b.x0, midY = y > my && y < bh - 1 - my; for (let x = 0; x < bw; x++) {
    const own = lab[row + x] === b.id, mid = midY && x > mx && x < bw - 1 - mx; if (mid) { cells++; if (own) inner++; }
    if (own) { if (y <= my) T[x] = 1; if (y >= bh - 1 - my) B[x] = 1; if (x <= mx) L[y] = 1; if (x >= bw - 1 - mx) R[y] = 1; } } }
  const cov = a => { let s = 0; for (const v of a) s += v; return s / a.length; }, sides = [cov(T), cov(B), cov(L), cov(R)], hole = cells ? 1 - inner / cells : 0;
  const s3 = [...sides].sort((a, c) => c - a); if (hole < 0.8 || s3[2] < 0.55) return null;
  return {q: hole * (s3[0] + s3[1] + s3[2] + s3[3]) / 4, fill: b.cnt / (bw * bh)};
}
// openings: background fully enclosed by the target colour. Finds each gate even when several of the same colour touch in the picture
let hol = new Uint8Array(0);
function openings(f, bl) {
  const {w, h} = f, n = w * h, out = []; if (!bl.length) return out; if (hol.length !== n) hol = new Uint8Array(n); else hol.fill(0);
  let X0 = w, X1 = 0, Y0 = h, Y1 = 0; for (const b of bl) { X0 = Math.min(X0, b.x0); X1 = Math.max(X1, b.x1); Y0 = Math.min(Y0, b.y0); Y1 = Math.max(Y1, b.y1); }      // only where there is target colour at all
  for (let yy = Y0; yy <= Y1; yy++) for (let i = yy * w + X0, e = yy * w + X1; i <= e; i++) {
    if (lab[i] !== 0 || hol[i]) continue; let qh = 0, qt = 0, x0 = w, x1 = -1, y0 = h, y1 = -1; queue[qt++] = i; hol[i] = 1;
    while (qh < qt) { const k = queue[qh++], x = k % w, y = (k / w) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      if (x > X0 && lab[k - 1] === 0 && !hol[k - 1]) { hol[k - 1] = 1; queue[qt++] = k - 1; } if (x < X1 && lab[k + 1] === 0 && !hol[k + 1]) { hol[k + 1] = 1; queue[qt++] = k + 1; }
      if (y > Y0 && lab[k - w] === 0 && !hol[k - w]) { hol[k - w] = 1; queue[qt++] = k - w; } if (y < Y1 && lab[k + w] === 0 && !hol[k + w]) { hol[k + w] = 1; queue[qt++] = k + w; } }
    const bw = x1 - x0 + 1, bh = y1 - y0 + 1; if (qt < 24 || x0 === X0 || y0 === Y0 || x1 === X1 || y1 === Y1 || bw / bh > 3 || bh / bw > 3) continue;
    const full = qt / (bw * bh); if (full < 0.6) continue;                         // a gate's opening is a full four-sided shape, a gap between two gates usually is not
    const m = Math.max(1, Math.round(Math.sqrt(bw * bh) * 0.12)); out.push({x0: x0 - m, x1: x1 + m, y0: y0 - m, y1: y1 + m, q: full * 0.95, hole: true, raw: [x0, y0, x1, y1]});
  }
  // the frame of a gate further away can cut an opening into pieces: put neighbouring pieces together where a frame runs all around them
  const H = out.slice().sort((a, b) => (b.raw[2] - b.raw[0]) * (b.raw[3] - b.raw[1]) - (a.raw[2] - a.raw[0]) * (a.raw[3] - a.raw[1])).slice(0, 7), sets = [];
  for (let i = 0; i < H.length; i++) for (let j = i + 1; j < H.length; j++) { sets.push([H[i], H[j]]); for (let k = j + 1; k < H.length; k++) sets.push([H[i], H[j], H[k]]); }
  for (const set of sets) {
    const x0 = Math.min(...set.map(a => a.raw[0])), y0 = Math.min(...set.map(a => a.raw[1])), x1 = Math.max(...set.map(a => a.raw[2])), y1 = Math.max(...set.map(a => a.raw[3])), bw = x1 - x0 + 1, bh = y1 - y0 + 1;
    if (bw / bh > 1.7 || bh / bw > 1.7) continue; let sum = 0; for (const a of set) sum += (a.raw[2] - a.raw[0] + 1) * (a.raw[3] - a.raw[1] + 1); if (sum < bw * bh * 0.6) continue;
    const band = Math.max(1, Math.round(Math.sqrt(bw * bh) * 0.08)); let hit = 0, tot = 0;
    const at = (x, y, dx, dy) => { tot++; for (let t = 1; t <= band; t++) { const xx = x + dx * t, yy = y + dy * t; if (xx >= 0 && yy >= 0 && xx < w && yy < h && lab[yy * w + xx] !== 0) { hit++; return; } } };
    for (let x = x0; x <= x1; x += 2) { at(x, y0, 0, -1); at(x, y1, 0, 1); } for (let y = y0; y <= y1; y += 2) { at(x0, y, -1, 0); at(x1, y, 1, 0); }
    if (hit < tot * 0.9) continue; const m = Math.max(1, Math.round(Math.sqrt(bw * bh) * 0.12)); out.push({x0: x0 - m, x1: x1 + m, y0: y0 - m, y1: y1 + m, q: 0.9 * hit / tot, hole: true, raw: [x0, y0, x1, y1], parts: set});
  }
  const used = new Set(out.flatMap(a => a.parts || [])); return out.filter(a => !used.has(a));
}
// four corner markers that sit like a rectangle (a gate made of coloured corners), out of the biggest patches of similar size
function cornerGate(bl, w, h) {
  const b = bl.slice(0, 10); let best = null;
  for (let i = 0; i < b.length; i++) for (let j = i + 1; j < b.length; j++) for (let k = j + 1; k < b.length; k++) for (let l = k + 1; l < b.length; l++) {
    const p = [b[i], b[j], b[k], b[l]]; if (p[3].cnt < p[0].cnt * 0.2) continue;
    const s = [...p].sort((a, c) => a.cy - c.cy), t = s.slice(0, 2).sort((a, c) => a.cx - c.cx), u = s.slice(2).sort((a, c) => a.cx - c.cx);
    const wT = t[1].cx - t[0].cx, wB = u[1].cx - u[0].cx, hL = u[0].cy - t[0].cy, hR = u[1].cy - t[1].cy, W = (wT + wB) / 2, H = (hL + hR) / 2;
    if (W < 6 || H < 6 || W / H > 3 || H / W > 3) continue;
    const skew = (Math.abs(t[0].cx + u[1].cx - t[1].cx - u[0].cx) / W + Math.abs(t[0].cy + u[1].cy - t[1].cy - u[0].cy) / H + Math.abs(wT - wB) / W + Math.abs(hL - hR) / H);
    const q = 1 - skew; if (q < 0.4) continue; const sc = q * Math.sqrt(W * H); if (!best || sc > best.sc) best = {sc, q, p}; }
  if (!best && b.length === 3 && b[2].cnt > b[0].cnt * 0.2) best = {q: 0.5, p: b};                          // one corner hidden
  if (!best) return null; const xs = best.p.map(a => a.cx), ys = best.p.map(a => a.cy);
  return {q: best.q, corners: best.p.map(a => [(a.cx + 0.5) / w, (a.cy + 0.5) / h]), x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys)};
}
function asTarget(g, w, h) {                                      // a gate cut off at the picture's edge: complete it from the side that is visible
  let {x0, x1, y0, y1} = g; const l = x0 <= 1, r = x1 >= w - 2, t = y0 <= 1, b = y1 >= h - 2, bw = x1 - x0 + 1, bh = y1 - y0 + 1;
  if (l !== r && !t && !b && bw < bh) { if (l) x0 = x1 - bh; else x1 = x0 + bh; }
  if (t !== b && !l && !r && bh < bw) { if (t) y0 = y1 - bw; else y1 = y0 + bw; }
  return {nx: (x0 + x1 + 1) / w - 1, ny: (y0 + y1 + 1) / h - 1, size: Math.sqrt((x1 - x0 + 1) * (y1 - y0 + 1)) / w, edge: l + r + t + b, box: [g.x0 / w, g.y0 / h, (g.x1 + 1) / w, (g.y1 + 1) / h], q: g.q, blobs: g.corners, px: g.corners ? null : g.raw || [g.x0, g.y0, g.x1, g.y1], hole: !!g.hole, id: g.id};
}
const near = (a, b) => Math.hypot(a.nx - b.nx, a.ny - b.ny);
function gates(f) {
  const bl = patches(f, 8), out = [], small = [];
  for (const b of bl.slice(0, 40)) { const fq = frameQuality(b, f.w); if (fq) { out.push(asTarget({...b, ...fq}, f.w, f.h)); continue; }
    const bw = b.x1 - b.x0 + 1, bh = b.y1 - b.y0 + 1; if (bw < 60 && bh < 60 && bw / bh < 3 && bh / bw < 3 && b.cnt > bw * bh * 0.35) small.push(b); }
  for (const o of openings(f, bl)) { const t = asTarget(o, f.w, f.h), twin = out.find(g => near(g, t) < 0.35 * g.size * 2 && t.size > g.size * 0.55 && t.size < g.size * 1.3); if (!twin) out.push(t); else if (t.hole && !t.edge) twin.alt = t; }
  const cg = cornerGate(small, f.w, f.h); if (cg) out.push(asTarget(cg, f.w, f.h));
  C.nPatch = small.length;
  let all = 0, inn = 0; for (const b of bl) { all += b.cnt; if (out.some(g => (b.cx + 0.5) / f.w > g.box[0] - 0.02 && (b.cx + 0.5) / f.w < g.box[2] + 0.02 && (b.cy + 0.5) / f.h > g.box[1] - 0.02 && (b.cy + 0.5) / f.h < g.box[3] + 0.02)) inn += b.cnt; }
  out.stray = all ? 1 - inn / all : 0; return out;                    // how much of this colour lies outside every gate (straw, markers, HUD)
}
// ---- "Find gate": try the colour circle, take the colour that makes the best frame, then the widest tolerance that keeps it clean
function findGate() {
  if (eyes()) { C.hsv = Object.assign([300, 0.9, 0.9], {eye: true}); $('aion').disabled = false; C.state = 'looking for gates of any colour'; return true; }
  const f = grab(320); if (!f) { C.state = 'no picture yet: press Game window first'; return false; }
  let best = null; const rate = (h, s, v, tol, sk) => { setLut([h, s, v], tol, sk); let b = null; const all = gates(f); for (const g of all) if (g.edge < 2 && g.size > 0.025 && !g.blobs) { const sc = g.q * Math.min(1, g.size * 8 + 0.4); if (!b || sc > b.sc) b = {sc, g}; } if (b) b.sc *= 1 - 0.6 * all.stray, b.stray = all.stray; return b; };
  for (let h = 0; h < 360; h += 10) for (const s of [0.95, 0.6]) { const r = rate(h, s, 0.8, 12, 0.7); if (r && r.g.q > 0.7 && (!best || r.sc * (0.5 + s / 2) > best.sc)) best = {sc: r.sc * (0.5 + s / 2), h, s, g: r.g}; }
  if (!best) { C.state = 'no gate found: turn until one whole gate is in the picture, or pick its colour with a click'; return false; }
  // mean colour of the frame itself
  setLut([best.h, best.s, 0.8], 12, 0.7); let sx = 0, sy = 0, ss = 0, sv = 0, n = 0; const [x0, y0, x1, y1] = best.g.box.map((v, i) => Math.round(v * (i % 2 ? f.h : f.w)));
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const k = idx(f.p32[y * f.w + x]); if (lut[k]) { const a = HSV15[k * 3] * D2R; sx += Math.cos(a); sy += Math.sin(a); ss += HSV15[k * 3 + 1]; sv += HSV15[k * 3 + 2]; n++; } }
  C.hsv = [(Math.atan2(sy, sx) / D2R + 360) % 360, ss / n, sv / n];
  let pick = null; for (const sk of [0.5, 0.65, 0.8]) for (const tol of [8, 12, 16, 22, 28]) { const r = rate(...C.hsv, tol, sk); if (r && Math.hypot(r.g.nx - best.g.nx, r.g.ny - best.g.ny) < 0.08) { const sc = r.g.q + tol * 0.002 - sk * 0.05 - 1.5 * r.stray; if (!pick || sc > pick.sc) pick = {sc, tol, sk}; } }
  if (pick) { $('aitol').value = pick.tol; C.sk = pick.sk; }
  ready('gate found, press Start'); if (window.slog) slog(`AI: gate colour found (hue ${Math.round(C.hsv[0])}°, tolerance ${$('aitol').value}°)`, 'ok'); return true;
}
function ready(t) { C.pick = false; WHO.ok = WHO.left = false; C.ref = null; C.last = null; $('aiov').classList.remove('pick'); $('aion').disabled = false; if (!C.on) C.state = t; labels(); }
const labels = () => { const o = mode() === 'object'; const h = holding(), n = known(); $('aimaxL').hidden = $('aigainL').hidden = n; $('aitolL').hidden = o || h || n; $('ahdistL').hidden = $('ahlateL').hidden = $('ahoff').hidden = !h; $('aipick').hidden = h; $('aipolrow').hidden = mode() !== 'policy'; if (mode() === 'policy') ownPolicy(); $('aifind').hidden = o || h; $('ailock').hidden = mode() === 'gate' || mode() === 'policy' || riding(); $('ailock').textContent = h ? 'Hold here' : 'Hold this distance'; $('ailock').title = h ? 'Remember the place where the quad is now' : 'Keep the target as big as it is now';
  $('aipick').textContent = C.pick ? (o ? 'Draw a box around it …' : 'Click the colour …') : o ? 'Mark object' : 'Pick colour'; $('aispdL').hidden = mode() !== 'gate' && !riding(); $('aimemL').hidden = !['gate', 'policy'].includes(mode()); $('aigsizeL').hidden = $('aieyeL').hidden = !['gate', 'policy', 'watch'].includes(mode()); $('airide').hidden = $('aironeL').hidden = !riding(); for (const e of document.querySelectorAll('#aicard .switches')) e.hidden = riding(); if (riding() && !simLink() && +$('aigsize').value > 1.5) { $('aigsize').value = 0.7; $('aigsize').dispatchEvent(new Event('input')); } };
// pick: the most colourful pixels of a small patch around the click, so a click near the edge still gets the colour
$('aiov').addEventListener('click', e => {
  if (!C.pick || mode() === 'object') return; const f = grab(320); if (!f) return;
  const r = rect($('vid'), e.currentTarget.clientWidth, e.currentTarget.clientHeight), bb = e.currentTarget.getBoundingClientRect();
  const fx = Math.round((e.clientX - bb.left - r.ox) / r.pw * f.w), fy = Math.round((e.clientY - bb.top - r.oy) / r.ph * f.h), px = [];
  for (let y = fy - 4; y <= fy + 4; y++) for (let x = fx - 4; x <= fx + 4; x++) { if (x < 0 || y < 0 || x >= f.w || y >= f.h) continue; const i = (y * f.w + x) * 4; px.push(hsv(f.px[i], f.px[i + 1], f.px[i + 2])); }
  px.sort((a, b) => b[1] * b[2] - a[1] * a[2]); let sx = 0, sy = 0, ss = 0, sv = 0, n = 0;
  for (const [hh, sa, va] of px.slice(0, Math.max(1, Math.ceil(px.length * 0.3)))) { sx += Math.cos(hh * D2R) * sa; sy += Math.sin(hh * D2R) * sa; ss += sa; sv += va; n++; }
  if (!n) return; C.hsv = [(Math.atan2(sy, sx) / D2R + 360) % 360, ss / n, sv / n]; C.sk = 0.55;
  ready(C.hsv[1] < 0.25 ? 'colour too grey, pick a stronger colour' : 'colour picked, press Start');
  if (window.slog) slog(`AI: colour hue ${Math.round(C.hsv[0])}°, saturation ${Math.round(C.hsv[1] * 100)} %`);
});

// ---- object mode: draw a box around anything (an RC car), then follow it by its look (template matching)
const T = {tpl: null, orig: null, tw: 0, th: 0, x: 0, y: 0, w: 0, h: 0, score: 0, lost: 0};
function gray(f) { const g = new Float32Array(f.w * f.h); for (let i = 0, j = 0; i < g.length; i++, j += 4) g[i] = 0.299 * f.px[j] + 0.587 * f.px[j + 1] + 0.114 * f.px[j + 2]; return g; }
function crop(g, W, x0, y0, w, h, tw, th) {           // resample a box to tw x th
  const o = new Float32Array(tw * th);
  for (let y = 0; y < th; y++) for (let x = 0; x < tw; x++) {
    const sx = Math.min(W - 1, Math.max(0, Math.round(x0 + (x + 0.5) * w / tw - 0.5))), sy = Math.max(0, Math.round(y0 + (y + 0.5) * h / th - 0.5));
    o[y * tw + x] = g[sy * W + sx] ?? 0; }
  let m = 0; for (const v of o) m += v; m /= o.length; let sd = 0; for (let i = 0; i < o.length; i++) { o[i] -= m; sd += o[i] * o[i]; }
  sd = Math.sqrt(sd) || 1; for (let i = 0; i < o.length; i++) o[i] /= sd;
  return o;
}
const colIx = new Int32Array(64);
function ncc(g, W, Hh, x0, y0, w, h) {                  // normalised cross-correlation of the template with a box, in one pass
  if (x0 < 0 || y0 < 0 || x0 + w > W || y0 + h > Hh) return -1;
  const {tw, th, tpl} = T; for (let x = 0; x < tw; x++) colIx[x] = Math.min(W - 1, Math.max(0, Math.round(x0 + (x + 0.5) * w / tw - 0.5)));
  let s = 0, ss = 0, sc = 0, i = 0;
  for (let y = 0; y < th; y++) { const row = Math.min(Hh - 1, Math.max(0, Math.round(y0 + (y + 0.5) * h / th - 0.5))) * W; for (let x = 0; x < tw; x++, i++) { const v = g[row + colIx[x]]; s += v; ss += v * v; sc += v * tpl[i]; } }
  return sc / (Math.sqrt(Math.max(0, ss - s * s / i)) || 1);                                      // the template has mean 0 and length 1
}
function trackStart(f, x0, y0, w, h) {
  const g = gray(f); T.tw = Math.max(6, Math.min(24, Math.round(w))); T.th = Math.max(6, Math.min(24, Math.round(h)));
  T.tpl = crop(g, f.w, x0, y0, w, h, T.tw, T.th); T.orig = T.tpl.slice(); Object.assign(T, {x: x0, y: y0, w, h, score: 1, lost: 0});
}
function track(f) {
  const g = gray(f), W = f.w, Hh = f.h; if (!T.tpl) return {found: false};
  let best = {s: -2, x: T.x, y: T.y, w: T.w, h: T.h};
  const look = (r, st, scales) => { for (const k of scales) { const w = T.w * k, h = T.h * k;
    for (let dy = -r; dy <= r; dy += st) for (let dx = -r; dx <= r; dx += st) {
      const x = Math.round(T.x + (T.w - w) / 2 + dx), y = Math.round(T.y + (T.h - h) / 2 + dy), sc = ncc(g, W, Hh, x, y, w, h);
      if (sc > best.s) best = {s: sc, x, y, w, h}; } } };
  const r = Math.round(Math.max(8, Math.max(T.w, T.h) * 0.8));
  look(r, 2, [1]);                                              // coarse
  const c = {...best}; T.x = c.x; T.y = c.y; look(2, 1, [1]);                // fine
  const one = {...best}; look(0, 1, [0.95, 1.05]);                             // size: only when clearly better
  if (best.s < one.s + 0.02) best = one;
  if (best.s < 0.55) {                                          // lost: search the whole picture, then refine
    T.lost++; let g2 = {s: -2};
    for (let y = 0; y + T.h <= Hh; y += 2) for (let x = 0; x + T.w <= W; x += 2) { const sc = ncc(g, W, Hh, x, y, T.w, T.h); if (sc > g2.s) g2 = {s: sc, x, y, w: T.w, h: T.h}; }
    if (g2.s > best.s) { const keep = {x: T.x, y: T.y}; T.x = g2.x; T.y = g2.y; best = g2; look(2, 1, [1]); if (best.s < 0.55) Object.assign(T, keep); }
  }
  T.score = best.s; if (best.s < 0.55) return {found: false, score: best.s};
  T.lost = 0; Object.assign(T, {x: best.x, y: best.y, w: Math.max(4, Math.min(W, best.w)), h: Math.max(4, Math.min(Hh, best.h))});
  if (best.s > 0.8) { const nt = crop(g, W, T.x, T.y, T.w, T.h, T.tw, T.th); for (let i = 0; i < nt.length; i++) T.tpl[i] = 0.6 * T.orig[i] + 0.4 * (T.tpl[i] * 0.9 + nt[i] * 0.1); }   // learn slowly, stay close to the marked look
  return {found: true, object: true, score: best.s, q: best.s, nx: (T.x + T.w / 2) / W * 2 - 1, ny: (T.y + T.h / 2) / Hh * 2 - 1, area: T.w * T.h / (W * Hh), size: Math.sqrt(T.w * T.h) / W,
    box: [T.x / W, T.y / Hh, (T.x + T.w) / W, (T.y + T.h) / Hh]};
}
// ---- nobody is followed. On every picture that is not a simulator the object detection looks for people in and around the box, when it is marked and all the
// time while it follows. A person there ends it. Without a fresh look nothing goes to a real quad (barred(), and once more in live_telemetry.py)
const PEOPLE = /^(person|pedestrian|people|rider|man|woman|child|boy|girl|face|head)$/i, WHO = C.who = {t: -1e9, ok: false, busy: false, why: '', again: 0, seen: 0, ms: 0};
const chasing = () => ['object', 'marker'].includes(mode()) && !simLink(), cleared = () => WHO.ok && performance.now() - WHO.t < AFTER;
WHO.near = (dets, names, b, ar) => {                            // dets: [x, y, w, h, sure, kind] in widths of the picture; b: the box, x and y from 0 to 1. Who stands at its edge counts too
  const gx = (b[2] - b[0]) * 0.15, gy = (b[3] - b[1]) * 0.15, x0 = b[0] - gx, x1 = b[2] + gx, y0 = (b[1] - gy) * ar, y1 = (b[3] + gy) * ar;
  return dets.some(([x, y, w, h, , k]) => PEOPLE.test(names[k] || '') && Math.max(0, Math.min(x + w, x1) - Math.max(x, x0)) * Math.max(0, Math.min(y + h, y1) - Math.max(y, y0)) > 0.1 * Math.min(w * h, (x1 - x0) * (y1 - y0))); };
// A noisy analog picture hides people from the detection: with the noise of weak reception it found 17 of 100 instead of 98. So it gets two pictures a time: four in a row laid over each
// other, which takes the noise away, and the newest one, softened, for when things move. Measured with docs/44-safety-net.md's photos: 88 to 98 of 100. Too noisy or too dark for that: then it says so and nothing is steered
WHO.soft = (c, px = 1.5) => { const o = document.createElement('canvas'), g = o.getContext('2d'); o.width = c.width; o.height = c.height; if ('filter' in g) { g.filter = `blur(${px}px)`; g.drawImage(c, 0, 0); } else { const k = document.createElement('canvas'); k.width = c.width / 1.6 | 0; k.height = c.height / 1.6 | 0; k.getContext('2d').drawImage(c, 0, 0, k.width, k.height); g.drawImage(k, 0, 0, o.width, o.height); } return o; };
WHO.take = async (n = 4) => { const v = $('vid'); if (!v.videoWidth) return null; const k = Math.min(1, 640 / v.videoWidth), mk = () => { const c = document.createElement('canvas'); c.width = Math.round(v.videoWidth * k); c.height = Math.round(v.videoHeight * k); return c; }, sum = mk(), g = sum.getContext('2d'), one = mk(), h = one.getContext('2d', {willReadFrequently: true}); let was = null, diff = [], light = 0;
  for (let i = 0; i < n; i++) { if (i) await new Promise(f => { const t = setTimeout(f, 70); if (v.requestVideoFrameCallback && !v.paused) v.requestVideoFrameCallback(() => { clearTimeout(t); f(); }); }); h.drawImage(v, 0, 0, one.width, one.height); g.globalAlpha = 1 / (i + 1); g.drawImage(one, 0, 0);
    if (i < 2) { const d = h.getImageData(one.width >> 2, one.height >> 2, one.width >> 1, one.height >> 1).data, y = new Uint8Array(d.length >> 4); for (let j = 0; j < y.length; j++) y[j] = (d[j * 16] * 3 + d[j * 16 + 1] * 6 + d[j * 16 + 2]) / 10; if (was) { const c = new Uint32Array(256); for (let j = 0; j < y.length; j++) c[Math.abs(y[j] - was[j])]++; let m = 0, q = 0; while (q < y.length / 2) q += c[m++]; diff = (m - 1) * 1.05; } was = y; light = y.reduce((a, b) => a + b, 0) / y.length; } }
  return {pics: [WHO.soft(sum), WHO.soft(one)], noise: +diff, light}; };
const minded = () => !simLink() && ['object', 'marker', 'gate'].includes(mode()), AFTER = 2500;      // gate: anybody in the picture counts, not only in a box
WHO.any = (dets, names, ar) => dets.some(([, , , h, sure, k]) => PEOPLE.test(names[k] || '') && sure >= 0.2 && h / ar >= 0.12);
WHO.look = async box => {
  const t = performance.now(), id = WHO.id = (WHO.id || 0) + 1, gate = mode() === 'gate'; if (!gate && !box) return; WHO.busy = true;
  try {
    const P = await WHO.take(); if (!P) return; WHO.noise = P.noise; WHO.light = P.light;
    if (P.light < 40) throw new Error(`too dark (${Math.round(P.light)} of 255)`); if (P.noise > 45) throw new Error('the picture is too noisy');
    if (!window.DETECT) throw new Error('the object detection is missing'); await DETECT.fit(SRC.kind); let ms = 0, seen = false;
    for (const pic of P.pics) { const r = await DETECT.look(pic, 0.12); if (!DETECT.names.some(n => PEOPLE.test(n))) throw new Error('this detection model does not know people, choose COCO'); if (id !== WHO.id || !minded() || gate !== (mode() === 'gate')) return; const ar = pic.height / pic.width; if (gate ? WHO.any(r.dets, DETECT.names, ar) : WHO.near(r.dets, DETECT.names, box, ar)) { seen = true; break; } }
    WHO.ms = performance.now() - t; WHO.seen++; if (seen) { WHO.ok = false; WHO.stop(); } else { WHO.ok = true; WHO.t = t; WHO.why = ''; }
  } catch (e) { WHO.ok = false; WHO.why = 'no check for people: ' + e.message; WHO.again = performance.now() + (/dark|noisy/.test(e.message) ? 300 : 3000); } finally { if (id === WHO.id) WHO.busy = false; } };
WHO.stop = () => { if (mode() === 'gate') { setOn(false); WHO.why = 'a person is in the picture'; if (window.speak) speak('A I stopped. Somebody is in the picture', 'person', 5000); C.state = 'stopped: somebody is in the picture. Press Start when nobody is there'; if (window.slog) slog('AI: a person is in the picture, stopped.', 'warn'); return; } setOn(false); T.tpl = C.hsv = C.last = null; WHO.why = 'a person is in the box'; WHO.left = true; if (window.speak) speak('A I stopped. A person is in the box', 'person', 5000); C.state = 'stopped: a person is in the box. It does not follow people'; if (window.slog) slog('AI: a person is in the box, stopped. It does not follow people.', 'warn'); };
WHO.fresh = box => { WHO.ok = false; WHO.why = ''; WHO.again = 0; if (chasing() && WHO.need()) WHO.look(box); };          // something new was marked
WHO.need = () => $('aisend').checked || chasing() && !!(window.DETECT && DETECT.names.length);                      // only showing what it would do steers nothing: then the check does not fetch a model just for this
setInterval(() => {
  if (!C.on || !minded() || !WHO.need() || WHO.busy || performance.now() < WHO.again) return; if (mode() === 'gate') { WHO.look(); return; } const L = C.last; if (L && L.found && L.box) WHO.look(L.box); }, 150);
// why nothing may go to the quad right now. '' = it may. Simulators are free: nobody is there
function barred() {
  if (riding()) return 'riding along: it only watches'; if (simLink()) return ''; if (mode() === 'policy') return 'trained networks steer in simulators only, here it shows what it would do'; if (radio() && !BENCH.passed()) return 'first the radio test, it takes a minute';
  return minded() && !cleared() ? WHO.why || (WHO.ms > 2200 ? 'the check for people takes too long on this computer' : `looking whether a person is in the ${mode() === 'gate' ? 'picture' : 'box'}`) : ''; }
C.barred = barred;
let drag = null;
$('aiov').addEventListener('pointerdown', e => { if (!C.pick || mode() !== 'object') return; const b = e.currentTarget.getBoundingClientRect(); drag = {x0: e.clientX - b.left, y0: e.clientY - b.top, x1: e.clientX - b.left, y1: e.clientY - b.top}; e.preventDefault(); });
$('aiov').addEventListener('pointermove', e => { if (!drag) return; const b = e.currentTarget.getBoundingClientRect(); drag.x1 = e.clientX - b.left; drag.y1 = e.clientY - b.top; const g = fit($('aiov')); if (g) { g.strokeStyle = '#ff5cf0'; g.lineWidth = 2; g.setLineDash([6, 4]); g.strokeRect(drag.x0, drag.y0, drag.x1 - drag.x0, drag.y1 - drag.y0); g.setLineDash([]); } });
$('aiov').addEventListener('pointerup', () => {
  if (!drag) return; const d = drag; drag = null; const f = grab(160); if (!f) return;
  const c = $('aiov'), r = rect($('vid'), c.clientWidth, c.clientHeight), fx = v => (v - r.ox) / r.pw * f.w, fy = v => (v - r.oy) / r.ph * f.h;
  const x0 = Math.max(0, fx(Math.min(d.x0, d.x1))), y0 = Math.max(0, fy(Math.min(d.y0, d.y1))), w = Math.min(f.w - x0, Math.abs(fx(d.x1) - fx(d.x0))), h = Math.min(f.h - y0, Math.abs(fy(d.y1) - fy(d.y0)));
  if (w < 4 || h < 4) { C.state = 'box too small, draw it again'; return; }
  trackStart(f, x0, y0, w, h); WHO.fresh([x0 / f.w, y0 / f.h, (x0 + w) / f.w, (y0 + h) / f.h]); $('vid').play().catch(() => {}); C.hsv = [0, 1, 1]; ready('object marked, press Start (it keeps this distance)'); C.ref = w * h / (f.w * f.h);
  if (window.slog) slog('AI: object marked, it keeps it this big (distance).');
});
$('aimode').onchange = () => { C.pick = false; $('aiov').classList.remove('pick'); C.ref = null; C.last = null; labels(); };
$('aifind').onclick = findGate;
$('aipick').onclick = () => {
  if (!$('vidcard').classList.contains('on')) { C.state = 'no picture yet: press Game window first'; return; }
  C.pick = !C.pick; if (mode() === 'object') { const v = $('vid'); if (C.pick) v.pause(); else v.play().catch(() => {}); }   // still picture while drawing the box
  $('aiov').classList.toggle('pick', C.pick); labels();
};
// ---- hold position (script gs-hold). It works from the picture alone: no telemetry needed, because the whoop sends its attitude only about once a second
const HP = HOLD.make(), HL = C.hold = {act: false, gone: 0, why: '', off: [0, 0, 0], late: 0, like: 0, tm: 0, box: null}, MAXTILT = 6, FAR = 1.2, holding = () => mode() === 'hold';
C.holder = HP; const showing = () => playing() && GAME.showing(), twin = () => playing() ? GAME.indoor() : !simLink(), feel = () => playing() ? FEEL.QUADS.whoop : FEEL.of(window.PROF),                          // twin: here a stick does what it does on the real quad
  full = () => twin() ? (playing() ? 35 : (typeof PRED !== 'undefined' && PRED.angleLimit) || 35) * feel().more : 55;      // tilt at 100 % stick
// C.out is meant as shares of the tilt and of the simulator's turn rate. On the real quad (and in the room, its twin) that is bent back into the stick that does it, and cut off there
const bendBack = (o, max) => { if (!twin()) return o; const q = feel(), r = Math.min(max, REAL), v = (o.rud || 0) / 100; return {...o, ail: clamp(FEEL.tilt(o.ail || 0, q), r), ele: clamp(FEEL.tilt(o.ele || 0, q), r), rud: clamp(FEEL.turn(v * (200 + 470 * v * v), q), r)}; };
// Acro right now? In the room the simulator says it; on the real whoop it is SB in the middle, which is here sooner than the mode in the telemetry
const flipped = s => playing() ? GAME.acro() : q1() && s.sb === 0, q1 = () => feel() === FEEL.QUADS.whoop;
const got = s => { const q = feel(), k = s.dial != null ? s.dial / 100 : 1, [ail, ele, thr, rud] = s.out || [(s.ail || 0) * k, (s.ele || 0) * k, ((s.thr ?? -100) + 100) * k - 100, s.rud || 0]; return FEEL.does({ail, ele, thr, rud}, q, flipped(s)); };          // what the quad makes of the pilot's sticks: as they leave the radio, with an older mnvr.lua from sticks and dial
const most_ = () => full() * Math.abs(FEEL.share(Math.min(+$('aimax').value, REAL), feel()));                  // degrees of tilt the AI can reach there
C.most = most_; C.bendBack = bendBack;
function handed(d) {                                              // is the quad the AI's right now? SB there and the pilot's sticks let go
  if (!$('aisend').checked) return false;
  if (radio()) { const s = d && d.sticks; return !!s && s.sb === 1 && Math.max(Math.abs(s.ail), Math.abs(s.ele), Math.abs(s.rud)) <= 10; }
  const b = playing() ? GAME.bridge : C.bridge; return !!(b && b.active) && !(b.blocked || []).some(k => k !== 'thr'); }
function holdLook(f, d, dt) {
  const t = clk() / 1000, act = handed(d) && !(showing() && d.alt < 0.95), dist = +$('ahdist').value, set = playing() ? Math.max(66, GAME.lag()) / 1000 - 0.02 : +$('ahlate').value / 1000;
  if (act !== HL.act) { HL.act = act; HL.why = ''; HL.gone = 0; HP.here(); }                       // handed over, or the pilot let go again: this is the place now
  if (t - HL.tm > 3) { HL.tm = t; const m = HP.measure(full()); if (m && m.like > 0.85) { HL.late = m.s; HL.like = m.like; } }
  HP.look(HOLD.picture(f.px, f.w, f.h), t, {fov: CAM.fov, tilt: CAM.tilt, fish: !simLink()}, {late: HL.late ? clamp(HL.late - set, 0.08) + set : set, dist, deg: full(), max: Math.min(MAXTILT, twin() ? most_() : 99), strength: Math.max(0.6, Math.min(1.5, +$('aigain').value / 8))}); HP.note(t);
  const ok = HP.state === 'hold', q = HP.q; HL.gone = ok ? 0 : HL.gone + dt; HL.off = [(HP.X.p - HP.aim[0]) * dist, (HP.Z.p - HP.aim[1]) * dist, q ? q[1] * dist : 0]; const far = Math.hypot(HL.off[0], HL.off[1]);
  if (C.frozen) HL.gone = Math.max(HL.gone, 0.71); if (act && !HL.why) HL.why = HL.gone > 0.7 ? (C.frozen ? 'the picture stands still' : HP.state === 'blind' ? 'too little to see' : 'the place is out of sight') : far > FAR ? 'too far from the place' : ''; if (!act && (HL.gone > 0.7 || far > FAR)) HP.here();
  HL.spots = null; if (ok && HP.m && HP.key) { const K = HP.key.lev[1], M = HOLD.mover(HP.m.q, HP.key.tilt), P = [0, 0, 0], o = [0, 0], S = HL.spots = []; for (let i = 0; i < K.n; i += 6) { M([K.d[3 * i], K.d[3 * i + 1], K.d[3 * i + 2]], P); K.L.px(P, o); S.push([o[0] / K.w, o[1] / K.h]); } M([0, 0, 1], P); K.L.px(P, o); HL.box = [o[0] / K.w, o[1] / K.h]; }
  return {hold: true, found: ok, nx: 0, ny: 0, size: 0, area: 1}; }
// ---- gate memory (script gs-memory): where the gates stand, from the picture and the position the simulators send
const MG = C.mem = MEMORY.make(); let LEAN = {ail: 0, ele: 0};
// ---- own place from the picture (script gs-place): when nobody sends a position
const riding = () => mode() === 'watch', LATE = 0.06, frameSize = () => playing() ? (GAME.framed() ? 0.7 : 2.9) : +$('aigsize').value;            // LATE: from the lens to this page, measured with the Skydroid
const OWN = C.own = PLACE.make(), lone = d => riding() ? !!C.hsv && !!d && (playing() || !!d.sticks) && !(playing() && (atCube() || onLine())) : playing() && !!d && d.lat == null && $('aimem').checked && !atCube() && !GAME.indoor() && ['gate', 'policy'].includes(mode()) && !!C.hsv;
// the same numbers for every quad: lengths are counted so that a gate is always 2.9 wide (U of them are a metre), which makes gravity stronger for a small one
const ATT = {key: '', t: null}, model = U => { if (!twin()) return GAME.model(); const q = feel(), K = GAME.craft(q.craft); return {full: K.full, ex: K.ex, idle: K.idle, axial: K.axial * U, k: K.k, q: K.q / U, g: 9.81 * U, tilt: full() * D2R, quick: q.quick, lag: q.lag, acro: false}; };
const news = (d, t) => { const key = [d.pitch, d.roll, d.yaw].join(); if (key !== ATT.key) { ATT.key = key; ATT.t = t; } return {...d, cells: +(window.PROF || {}).cells || d.cells, volt: d.volt > 1 ? d.volt : null, att: ATT.t, attAge: 0.2}; };          // from the radio: a new attitude about once a second
function place(f, d) { const t = clk() / 1000, P = playing(), U = C.U = 2.9 / frameSize(), old = (P ? GAME.age() : RIDE.on ? RIDE.late : LATE) + (f.at ? (clk() - f.at) / 1000 : 0), M = model(U); if (!P) d = news(d, t); setLut(C.hsv, +$('aitol').value, C.sk); if (!OWN.on) { const key = [CAM.tilt, CAM.fov, P ? GAME.opt.sense + GAME.framed() : pidNow()].join(); if (key !== OWN.key) OWN.other(); OWN.key = key; OWN.lens = !P || GAME.lens() ? [0.6, 0.25] : [0, 0.02]; OWN.unit = U; MG.g = 9.81 * U; OWN.deep = twin() ? 0.012 * U : 0.12; OWN.only = riding() && frameSize() < 1.5 && $('airone').checked; OWN.moored = 0; OWN.blind = [];          // first guess how much the lens bends, and how sure: a game does not, FPV cameras lie somewhere between 0.3 and 0.9
    OWN.reset({air: !!d.mode && !d.mode.endsWith('*')}); OWN.on = true; } OWN.craft = Object.assign(M, C.wrong || {}); OWN.delay = (P ? GAME.sticksLate() + 1 / 60 : 0.01) + (C.wrongDelay || 0); OWN.size = MG.size = MG.set = 2.9;
  OWN.look(t, old, {w: f.w, h: f.h, fov: CAM.fov, tilt: CAM.tilt, hit: (x, y) => hits(f, y * f.w + x), d, dAge: d.attAge || 0}); const q = OWN.then, dd = {...d, pitch: q.pitch, roll: q.roll, yaw: q.yaw / D2R}; MG.found = gates(f); OWN.found(MG.found.filter(g => g.q > 0.6).map(g => g.alt && sight(g.alt, f, dd) || sight(g, f, dd)).filter(Boolean), t);
  const p = OWN.pose, v = Math.hypot(p.vx, p.vz); return OWN.d = {...d, own: p, lat: p.z / U / 111320, lon: p.x / U / 111320, alt: p.y / U, vspd: p.vy / U, gspd_kmh: v / U * 3.6, yaw: (p.yaw / D2R + 360) % 360, hdg: (Math.atan2(p.vx, p.vz) / D2R + 360) % 360, pitch: p.pitch, roll: p.roll}; }
function remembered(d) { const t = clk() / 1000, p = MG.put({...d.own, t}); MG.learn = false; MG.air(p, [PRED.k, 0.05]); MG.take(OWN.gates.filter(q => q.n >= 4).map(q => ({id: q.id, n: Math.max(4, q.n), t: q.t, ...OWN.gate(q)}))); const n = MG.passed, T = MG.target; MG.step(p); if (MG.passed > n && (mode() === 'gate' || riding())) { C.gates++; if (riding()) ridden(T, p); }
  if (riding() && !MG.target && MG.last && Math.hypot(p.x - MG.last.x, p.z - MG.last.z) > 4) { for (const g of MG.gates) g.done = 0; MG.route = []; MG.closed = false; MG.last = null; }          // one frame in the room: it may come again, from either side
  return p; }
const recalls = d => riding() ? !!d.own : $('aimem').checked && simLink() && !atCube() && !(playing() && GAME.indoor()) && ['gate', 'policy'].includes(mode()) && fresh(d) && d.lat != null && d.yaw != null && d.gspd_kmh != null;
// one gate in the picture as directions: the box is straightened by the roll first, both edges give the turn
function sight(g, f, d) {
  if (!g.px || g.edge) return null; const [x0, y0, x1, y1] = g.px, bw = x1 - x0 + 1, bh = y1 - y0 + 1, r = (d.roll || 0) * D2R, c = Math.cos(r), s = Math.abs(Math.sin(r)), c2 = Math.cos(2 * r); if (c2 < 0.5 || bh < 5) return null;
  const Hh = (bh * c - bw * s) / c2, Ww = Math.max(1, (bw * c - bh * s) / c2), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; if (Hh < 5 || Ww > 1.12 * Hh + 2) return null;          // wider than high: two gates grown together
  const at = (u, v) => { const x = cx + u * Math.cos(r) - v * Math.sin(r), y = cy - u * Math.sin(r) - v * Math.cos(r); return direction((x + 0.5) / f.w * 2 - 1, (y + 0.5) / f.h * 2 - 1, f, d); };          // u to the right, v up, as if the quad were level
  const tall = x => { let a = 1e9, b = -1; for (let y = Math.max(0, y0); y <= Math.min(f.h - 1, y1); y++) { const v = lab[y * f.w + x]; if (g.hole ? v === 0 : v === g.id) { if (y < a) a = y; if (y > b) b = y; } } return b - a + 1; }, i = Math.max(1, Math.round(bw * 0.06)), hl = tall(Math.max(0, x0 + i)), hr = tall(Math.min(f.w - 1, x1 - i)), m = at(0, 0), rise = (x, n) => { const u = x - cx, t = at(u, n / 2).el, b = at(u, -n / 2).el; return (Math.tan(t * D2R) - Math.tan(b * D2R)) * 1; };
  return {az: m.az, el: m.el, top: at(0, Hh / 2).el, bot: at(0, -Hh / 2).el, left: at(-Ww / 2, 0).az, right: at(Ww / 2, 0).az, size: MG.size * (g.hole ? 0.759 : 1), sharp: Hh, hl: rise(x0 + i, hl), hr: rise(x1 - i, hr), whole: Math.abs(r) < 0.16 && hl > 3 && hr > 3 && hl < bh * 1.15 && hr < bh * 1.15}; }
function recall(f, d) {
  if (d.own) return remembered(d);
  const t = clk() / 1000, p = MG.at(t, d); if (!p) return null; if (MG.set !== (playing() ? 2.9 : +$('aigsize').value)) MG.size = MG.set = playing() ? 2.9 : +$('aigsize').value; MG.learn = !playing() || C.learnSize; MG.air(p, [PRED.k, 0.05]);
  const q = MG.then(t - (playing() ? GAME.age() : 0.05) - (f.at ? (clk() - f.at) / 1000 : 0)), dd = {...d, pitch: q.pitch, roll: q.roll}; setLut(C.hsv, +$('aitol').value, C.sk); MG.found = gates(f); MG.see(MG.found.filter(g => g.q > 0.6).map(g => g.alt && sight(g.alt, f, dd) || sight(g, f, dd)).filter(Boolean), q, t, {fov: CAM.fov, tilt: CAM.tilt, h: f.h / f.w, colour: (nx, ny) => { const x = Math.round((nx + 1) / 2 * f.w), y = Math.round((ny + 1) / 2 * f.h); for (let b = y - 1; b < y + 2; b++) for (let a = x - 1; a < x + 2; a++) if (a >= 0 && b >= 0 && a < f.w && b < f.h && hits(f, b * f.w + a)) return true; return false; }}); const n = MG.passed; MG.step(p); if (MG.passed > n && mode() === 'gate') C.gates++; return p; }
// a gate in the picture that is clearly bigger than the remembered target would look: one the memory does not know (yet), so the picture counts
function nearer(r, p, f) { if (!r.found || r.size < 0.09) return false; const T = MG.target, v = MG.project(p, cam_(f), T), d = Math.hypot(T.x - p.x, T.z - p.z); return v ? r.size > 1.4 * v.size : d > 7; }
const cam_ = f => ({fov: CAM.fov, tilt: CAM.tilt + (OWN.on ? OWN.state()[OWN.CAL[0]] / D2R : 0), h: f.h / f.w, bend: OWN.on ? OWN.bend : null});
function windLean(p) {                                            // lean into a steady push: wind, or a trim error
  const s = Math.sin(p.yaw), c = Math.cos(p.yaw), k = 100 / full() / D2R; return {ele: -Math.atan((MG.push[0] * s + MG.push[1] * c) / 9.81) * k, ail: -Math.atan((MG.push[0] * c - MG.push[1] * s) / 9.81) * k}; }
$('aimem').onchange = () => MG.reset();
function setOn(on) {
  if (on && mode() === 'line' && !(window.GAME && GAME.on && GAME.gow())) { C.state = 'only for the pipe tracks of the built-in simulator'; return; }
  if (on && mode() === 'policy' && !POL.sess) { C.state = 'load a policy.onnx first'; return; }
  if (on && mode() === 'policy' && POL.n >= 18 && !simLink()) { C.state = 'this network flies in simulators only (built-in, Liftoff)'; return; }
  if (on && !C.hsv && !holding() && mode() !== 'line') {                                                       // Start without a target: look for the gate first
    if (mode() === 'gate' || mode() === 'policy' || riding()) { if (!findGate()) return; } else { C.state = mode() === 'object' ? 'mark the object first' : 'pick the colour first'; return; } }
  MG.reset(); OWN.on = false; if (riding()) { if (on) rideStart(); else rideEnd(); } LEAN = {ail: 0, ele: 0}; HP.reset(); Object.assign(HL, {act: false, why: '', gone: 0, late: 0, tm: clk() / 1000}); C.landing = C.landed = false; C.on = on; C.last = null; C.next = null; C.phase = on ? 'track' : 'off'; prev = {rud: 0, ele: 0, ail: 0}; lostSince = null; TH.on = false; if (!on) { if (C.out && $('aisend').checked && radio() && mode() !== 'policy') toRadio({ail: 0, ele: 0, rud: 0}, 'stop'); C.out = null; C.state = 'off'; }
  $('aion').textContent = on ? 'Stop' : 'Start'; $('aion').classList.toggle('stop', on); $('ailock').disabled = !on;
}
$('aion').onclick = () => setOn(!C.on);
C.land = on => { C.landing = on; C.landed = false; C.still = 0; C.phase = 'track'; C.last = null; };
C.look = () => runStep(22);
$('ailand').onclick = () => C.land(!C.landing);
C.setOn = on => { if (on !== C.on) setOn(on); };
C.reset = (gate = 0) => { MG.reset(); OWN.on = false; LEAN = {ail: 0, ele: 0}; HP.reset(); HL.act = false; HL.why = ''; count.n = gate; count.last = null; POL.out = null; POL.fill = POL.newSent = true; C.last = C.next = null; C.el = C.nextEl = C.nextHd = null; C.phase = C.on ? 'track' : 'off'; lostSince = null; prev = {rud: 0, ele: 0, ail: 0}; TH.on = false; };       // the quad was put somewhere else
const tint = ([r, g, b]) => { const mx = Math.max(r, g, b), d = mx - Math.min(r, g, b), h = mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; return [[h * 60, d / mx, mx], 0.55]; };
C.paint = col => { [C.hsv, C.sk] = tint(col); $('aion').disabled = false; };                // the colour is known: no need to look for a gate
C.forget = () => { C.hsv = null; setOn(false); };
$('ailock').onclick = () => { if (holding()) { if (!HL.act || !HL.why) HP.here(); return; } if (C.last && C.last.found) { C.ref = C.last.area; C.state = 'holding distance'; } };
for (const [id, unit] of [['aimax', ' %'], ['aispd', ' km/h'], ['aitol', '°'], ['aigain', ''], ['ahdist', ' m'], ['ahlate', ' ms'], ['aigsize', ' m']]) { const show = () => { $(id + 'v').textContent = $(id).value + unit; }; $(id).addEventListener('input', show); show(); }

// the gate to fly at: L = the one followed so far
function pickGate(f, L) {
  const g = gates(f); if (!g.length) return {found: false, n: C.nPatch};
  // the biggest clean gate; while following one, prefer what is where it was and about as big
  for (const t of g) { t.score = t.q * Math.sqrt(t.size); if (L) t.score *= 0.25 + Math.exp(-((near(t, L) / 0.35) ** 2)) * Math.exp(-(Math.log(t.size / L.size) ** 2)); }
  g.sort((a, b) => b.score - a.score); let t = g[0];
  // following one far away while a clearly nearer one stands there for a few pictures: take the nearer one
  const nr = L && !L.big ? g.filter(o => o !== t && o.q > 0.65 && o.size > t.size * 1.5 && o.edge < 2).sort((a, b) => b.size - a.size)[0] : null; C.nearer = nr ? (C.nearer || 0) + 1 : 0; if (C.nearer >= 4) { t = nr; C.nearer = 0; C.last = null; }
  if (!L && t.size < 0.06 && t.q < 0.8) return {found: false, n: C.nPatch};      // too small to be sure: no new target from it
  const big = g.filter(o => o !== t).sort((a, b) => b.size - a.size)[0];
  return {found: true, gate: true, ...t, area: t.size * t.size * f.w / f.h, next: big ? {nx: big.nx, ny: big.ny, box: big.box, size: big.size} : null};
}
// largest or most familiar target in this picture
function find(f, mem) {
  const m = mode(); if (m === 'object') return track(f); if (m === 'policy') return policy(f, mem);
  setLut(C.hsv, +$('aitol').value, C.sk); const L = C.last && C.last.found ? C.last : null;
  if (m === 'gate' || m === 'watch') return pickGate(f, L);
  const bl = patches(f, 8); if (!bl.length) return {found: false};
  const tgt = b => ({nx: (b.x0 + b.x1 + 1) / f.w - 1, ny: (b.y0 + b.y1 + 1) / f.h - 1}), sc = b => { if (!L) return b.cnt; return b.cnt * (0.2 + Math.exp(-((near(tgt(b), L) / 0.4) ** 2))); };
  const b = bl.reduce((a, c) => sc(c) > sc(a) ? c : a);
  return {found: true, nx: (b.cx + 0.5) / f.w * 2 - 1, ny: (b.cy + 0.5) / f.h * 2 - 1, q: 1, area: b.cnt / (f.w * f.h), size: Math.sqrt((b.x1 - b.x0 + 1) * (b.y1 - b.y0 + 1)) / f.w, box: [b.x0 / f.w, b.y0 / f.h, (b.x1 + 1) / f.w, (b.y1 + 1) / f.h]};
}

// ---- the gate eye (trained in ai/gate_eye.py): picture 256 x 144 in, for every pixel how much it is gate frame out. Takes the place of the colour
const EYE = C.eye = {sess: null, busy: false, f: null, ms: 0, cv: document.createElement('canvas'), n: 0}; EYE.cv.width = 256; EYE.cv.height = 144; EYE.cx = EYE.cv.getContext('2d', {willReadFrequently: true});
const eyes = () => !!EYE.sess && $('aieye').checked && ['gate', 'policy', 'watch'].includes(mode()) && !atCube();
async function useEye(bytes) { const o = await loadOrt(), q = await o.InferenceSession.create(bytes, {executionProviders: ['wasm']}); await q.run({picture: new o.Tensor('float32', new Float32Array(110592), [1, 3, 144, 256])}); EYE.sess = q; }
C.useEye = useEye;
$('aieye').onchange = async () => { const say = t => { $('aieyen').textContent = t; }; if (!$('aieye').checked) { say(''); if (C.hsv && C.hsv.eye) C.forget(); return; }
  if (!EYE.sess) { say('loading …'); try { const a = await fetch('gate-eye.onnx'); if (!a.ok) throw new Error('no gate-eye.onnx beside the page'); await useEye(new Uint8Array(await a.arrayBuffer())); } catch (e) { $('aieye').checked = false; say(e.message); return; } } say('ready'); if (!C.hsv) findGate(); };
// the picture the eye has finished, or nothing yet: then it starts on the newest one and step() runs again when that is done
function seeing() {
  if (EYE.f) { const f = EYE.f; EYE.f = null; return f; } if (EYE.busy) return null; const f = grab(); if (!f) return null; EYE.busy = true; f.at = clk(); const t = performance.now();
  EYE.cx.drawImage(cv, 0, 0, 256, 144); const q = EYE.cx.getImageData(0, 0, 256, 144).data, x = new Float32Array(110592); for (let i = 0, n = 36864; i < n; i++) { x[i] = q[i * 4]; x[i + n] = q[i * 4 + 1]; x[i + 2 * n] = q[i * 4 + 2]; }
  EYE.sess.run({picture: new ort.Tensor('float32', x, [1, 3, 144, 256])}).then(o => { const a = o.gate.data, m = new Uint8Array(f.w * f.h);
    for (let y = 0; y < f.h; y++) { const v = Math.max(0, Math.min(142.999, (y + 0.5) * 144 / f.h - 0.5)), j = v | 0, b = v - j; for (let c = 0; c < f.w; c++) { const u = Math.max(0, Math.min(254.999, (c + 0.5) * 256 / f.w - 0.5)), i = u | 0, e = u - i, k = j * 256 + i; if ((a[k] * (1 - e) + a[k + 1] * e) * (1 - b) + (a[k + 256] * (1 - e) + a[k + 257] * e) * b > 127) m[y * f.w + c] = 1; } }
    f.eye = m; EYE.f = f; EYE.ms += (performance.now() - t - EYE.ms) * (EYE.n++ ? 0.1 : 1); }).catch(e => { $('aieye').checked = false; $('aieyen').textContent = 'failed: ' + e.message; }).finally(() => { EYE.busy = false; if (EYE.f && C.on) step(); else EYE.f = null; });
  return null;
}
// pictures of the game for its training; live_telemetry.py saves them with the quad's place (tools/gate_pictures.py)
const PIC = {t: 0, busy: false, cv: document.createElement('canvas')};
function shoot(d) {
  const v = $('vid'), t = performance.now(); if (!$('aipics').checked || PIC.busy || t - PIC.t < 240 || playing() || !SERVED || !v.videoWidth || v.readyState < 2 || !fresh(d) || d.lat == null) return; PIC.t = t; PIC.busy = true;
  const w = PIC.cv.width = 384, h = PIC.cv.height = Math.round(384 * v.videoHeight / v.videoWidth); PIC.cv.getContext('2d').drawImage(v, 0, 0, w, h); const jpg = PIC.cv.toDataURL('image/jpeg', 0.88).split(',')[1];
  fetch('/gate-picture', {method: 'POST', body: JSON.stringify({jpg, age: performance.now() - t, tilt: CAM.tilt, fov: CAM.fov, track: d.gates ? d.gates.track : ''})}).then(r => r.json()).then(j => { $('aipicsn').textContent = j.ok ? `${j.n}` : j.error; $('aipicsn').title = j.folder || ''; }).catch(() => { $('aipicsn').textContent = 'needs live_telemetry.py'; }).finally(() => { PIC.busy = false; });
}

// ---- learned policy (trained in ai/): input = gate masks 64 x 48 like in training
const POL = {sess: null, busy: false, frames: [new Float32Array(3072), new Float32Array(3072), new Float32Array(3072)], prev: [0, 0, 0, 0], out: null, ms: 0};
const ORT_URL = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/';
function loadOrt() {
  if (window.ort) return Promise.resolve(window.ort);
  return new Promise((ok, no) => { const sc = document.createElement('script'); sc.src = ORT_URL + 'ort.min.js';
    sc.onload = () => { ort.env.wasm.wasmPaths = ORT_URL; ort.env.wasm.numThreads = 1; ok(ort); }; sc.onerror = () => no(new Error('onnxruntime-web not reachable (needs internet once)')); document.head.appendChild(sc); });
}
async function usePolicy(bytes, name) {
  const o = await loadOrt(), s = await o.InferenceSession.create(bytes, {executionProviders: ['wasm']}); let n = 0;
  for (const k of [38, 18, 12]) try { await s.run({mask: new o.Tensor('float32', new Float32Array(9216), [1, 3, 48, 64]), vec: new o.Tensor('float32', new Float32Array(k), [1, k])}); n = k; break; } catch (e) {}      // 18: trained in the built-in simulator (ai/learn.py), 38: the same with late pictures and sticks (--late), 12: whoop policy (ai/train.py)
  if (!n) throw new Error('not a gate policy from ai/'); POL.sess = s; POL.n = n; POL.out = null; POL.mode = /cube/i.test(name) ? 'cube' : /acro/i.test(name) ? 'acro' : 'angle';
  $('aipolinfo').textContent = `${name} loaded (${(bytes.length / 1024).toFixed(0)} KB)`; $('aion').disabled = false; if (window.slog) slog(`AI: policy ${name} loaded`);
}
C.usePolicy = usePolicy; C.busy = () => POL.busy || EYE.busy;
// the network that comes with the page, if there is one next to it
async function ownPolicy() {
  const want = netFor(); if (POL.tried || POL.sess && (POL.mine && (POL.mode === 'cube') === (want === 'cube') || POL.want === want)) return; POL.tried = true; POL.want = want; if (POL.mode !== 'angle' || want === 'cube') POL.sess = null; $('aipolinfo').textContent = 'loading …';
  try { let a = await fetch(want === 'angle' ? 'policy.onnx' : `policy-${want}.onnx`), nm = {acro: 'trained network for Acro', cube: 'trained network for the cube', angle: 'trained network', late: 'trained network for late pictures'}[want]; if (!a.ok && want === 'acro') { a = await fetch('policy.onnx'); nm = 'trained network'; } if (!a.ok) throw 0; const b = new Uint8Array(await a.arrayBuffer()); if (POL.pick) return; await usePolicy(b, nm); } catch (e) { if (!POL.sess) $('aipolinfo').textContent = 'choose a policy.onnx (trained in ai/)'; } finally { POL.tried = false; if (POL.sess && POL.want !== netFor()) ownPolicy(); }
}
C.ownPolicy = () => { if (mode() === 'policy') ownPolicy(); };
$('aionnx').onchange = async () => {
  const f = $('aionnx').files[0]; if (!f) return;
  try {
    $('aipolinfo').textContent = 'loading …'; POL.pick = true;                       // your file wins over the built-in one that may still be on its way
    await usePolicy(new Uint8Array(await f.arrayBuffer()), f.name); POL.mine = true;
  } catch (e) { $('aipolinfo').textContent = 'could not load: ' + e.message; } finally { POL.pick = false; }
};
// which gate comes next? The picture tells: one gets big and is gone = flown through
const count = C.count = {n: 0, last: null, t: 0};
function countGate(f) {
  const t = clk(), L = count.last, g = pickGate(f, L); if (t - count.t < 500 && t >= count.t) { count.last = null; return; }
  if (L && L.big && (!g.found || g.size < L.size * 0.6)) { count.n++; count.t = t; count.last = null; C.gates++; return; }
  if (g.found) { g.big = g.size > 0.45 || g.edge >= 2; count.last = g; count.miss = 0; } else if (L && ++count.miss > 8) count.last = null;
}
// the sticks it has just decided on, as they go out in this very step: in training the network knows its last command, not the one before
function coming() { const lim = (atCube() ? 1000 : 300) / 30, max = atCube() ? 100 : 30, e = (to, was) => was + clamp(clamp(to * 100, max) - was, lim); return {ail: e(POL.out[0], prev.ail), ele: e(POL.out[1], prev.ele), rud: e(POL.out[2], prev.rud), thr: POL.thr == null ? null : clamp(POL.thr * 100, 100)}; }
function policy(f, mem) {
  if (!POL.sess || POL.n >= 18 && !simLink() || POL.mode === 'acro' && !acro() || (POL.mode === 'cube') !== atCube()) return {found: false};                        // the one trained in the built-in simulator has the throttle too: never a real quad
  setLut(C.hsv, +$('aitol').value, C.sk); const m = new Float32Array(3072); let n = 0;      // any matching pixel in a cell counts, like the simulator's camera
  for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++) if (hits(f, y * f.w + x)) { const k = Math.min(47, (y * 48 / f.h) | 0) * 64 + Math.min(63, (x * 64 / f.w) | 0); if (!m[k]) n++; m[k] = 255; }
  if (mem && MG.target && !nearer(pickGate(f, null), mem, f)) { const q = MG.mask(mem, cam_(f)); if (q) { m.set(q); n = 9; } }       // known gates: drawn from memory, so it is neither late nor broken off
  POL.frames = POL.fill ? [m, m, m] : [POL.frames[1], POL.frames[2], m]; POL.fill = false; const d = OWN.on ? OWN.d : now_(); if (!atCube()) countGate(f); if (mem && MG.passed > (POL.mem || 0) && clk() - count.t > 700) { count.n++; count.t = clk(); count.last = null; C.gates++; } POL.mem = mem ? MG.passed : 0;
  const own = d => C.out ? (acro() && POL.mode !== 'acro' ? {...C.out, ...C.want} : POL.out && !C.landing ? coming() : C.out) : {ail: 0, ele: 0, rud: 0, thr: d && d.sticks ? d.sticks.thr : -100};      // the sticks as they go out in this step
  const o = own(d), st = [(o.ail - LEAN.ail) / 100, (o.ele - LEAN.ele) / 100, (o.thr ?? (d && d.sticks ? d.sticks.thr : -100)) / 100, o.rud / 100], sent = POL.sent = POL.sent && !POL.newSent ? POL.sent : [st, st, st, st, st]; POL.newSent = false; POL.sent = [...sent.slice(1), st];
  if (!POL.busy) {
    POL.busy = true; const t = performance.now();
    const mask = new Float32Array(9216); mask.set(POL.frames[0], 0); mask.set(POL.frames[1], 3072); mask.set(POL.frames[2], 6144);
    const vec = new Float32Array(POL.n), total = playing() ? GAME.gates.length : +$('aicount').value || 8; if (atCube()) vec.set(GAME.notes(), 4); else vec[4 + count.n % total % 8] = 1;
    if (POL.n >= 18) { const v = d ? (d.gspd_kmh || 0) / 3.6 : 0, a = d && d.hdg != null && d.yaw != null ? (d.hdg - d.yaw) * D2R : 0;      // its own sticks and the telemetry, scaled as in ai/gamesim.py
      vec.set(st, 0); if (POL.n === 38) vec.set(sent.flat(), 18); if (d) vec.set([(d.pitch || 0) / 45, (d.roll || 0) / 45, (d.vspd || 0) / 3, v * Math.cos(a) / 8, v * Math.sin(a) / 4, (d.alt || 0) / 5].map(x => clamp(x, 3)), 12);
    } else vec.set(POL.prev, 0);
    POL.sess.run({mask: new ort.Tensor('float32', mask, [1, 3, 48, 64]), vec: new ort.Tensor('float32', vec, [1, POL.n])})
      .then(r => { const a = r.sticks.data;                       // 3 outputs: roll, pitch, yaw; 4 (trained with --axes 4): roll, pitch, throttle, yaw
        if (a.length >= 4) { const g = POL.n >= 18 && POL.mode !== 'cube' ? 0.3 : 1; POL.out = [a[0] * g, a[1] * g, a[3] * g]; POL.thr = a[2]; POL.prev = [a[0], a[1], a[2], a[3]]; }
        else { POL.out = [a[0], a[1], a[2]]; POL.thr = null; POL.prev = [a[0], a[1], a[2], 0]; }
        POL.ms = performance.now() - t; })
      .catch(e => { $('aipolinfo').textContent = 'run failed: ' + e.message; }).finally(() => { POL.busy = false; });
  }
  return {found: n > 0, policy: true, nx: 0, ny: 0, area: n / 3072, size: 0, box: [0, 0, 1, 1], mask: m};
}

// ---- deciding ----------------------------------------------------------------------------------------------------------
// where is a picture point really? azimuth from the nose and elevation from the horizon, from camera tilt, FOV and the quad's attitude
function direction(nx, ny, f, d) {
  const k = Math.tan(CAM.fov / 2 * D2R), own = OWN.on && d.pitch != null, [x, y] = own ? OWN.ray(nx * k, ny * k * f.h / f.w) : [nx * k, ny * k * f.h / f.w], tl = CAM.tilt * D2R + (own ? OWN.state()[OWN.CAL[0]] : 0), ct = Math.cos(tl), st = Math.sin(tl), cr = Math.cos(d.roll * D2R), sr = Math.sin(d.roll * D2R), cp = Math.cos(d.pitch * D2R), sp = Math.sin(d.pitch * D2R);
  const F = ct + y * st, U = st - y * ct, r0 = x * cr + U * sr, u0 = U * cr - x * sr, up = F * sp + u0 * cp, fw = F * cp - u0 * sp;
  return {az: Math.atan2(r0, fw) / D2R, el: Math.atan2(up, Math.hypot(r0, fw)) / D2R};
}
const now_ = () => RIDE.on ? RIDE.d : playing() ? GAME.tele() : WS.port ? {...(window.GSX && GSX.d), ...wsData()} : window.GSX && GSX.d;                            // newest telemetry
const fresh = d => d && d.age != null && d.age < 1;
const playing = () => !!(window.GAME && GAME.on), tele0 = () => window.GSX && GSX.d || {}, simLink = () => playing() || SERVED && !WS.port && (tele0().link === 'liftoff' || !!tele0().ai_bridge),   // built-in simulator, or a game: its telemetry or the vJoy bridge is there
  radio = () => !playing() && (!!WS.port || SERVED && !simLink() && ['lua', 'crsf'].includes(tele0().link));          // a real radio: in this page, or on live_telemetry.py --port
const inSim = () => simLink() && $('aisend').checked && $('aithr').checked;               // the AI has all sticks: only through the vJoy bridge
// throttle (simulator only): fly the wanted climb rate, learn the hover throttle on the way
const TH = {on: false, base: 0, i: 0, alt: null};
function aiThrottle(d, climb, dt) {
  if (!inSim() || !fresh(d) || d.alt == null || (C.bridge && !C.bridge.active)) TH.on = false;      // not steering: start again from the pilot's stick
  if (!inSim() || !fresh(d) || d.alt == null) return null;
  if (!TH.on) Object.assign(TH, {on: true, base: d.sticks ? d.sticks.thr : -45, i: 0, alt: d.alt});
  if (C.landed) { TH.on = false; return -100; }
  if (climb == null) climb = clamp(1.2 * (TH.alt - d.alt), 1.5); else TH.alt = d.alt;               // no target: hold the height
  if (d.alt < 0.8 && !C.landing) climb = Math.max(climb, 0.6);
  const e = climb - (d.vspd || 0), tilt = Math.max(0.6, Math.cos((d.pitch || 0) * D2R) * Math.cos((d.roll || 0) * D2R));
  TH.i = clamp(TH.i + (d.alt < 0.4 ? 25 : 7) * e * dt, 80);                                       // from the ground quickly up to the hover throttle
  return clamp((TH.base + TH.i + 100) / tilt - 100 + clamp(10 * e, 35), 100);
}
// Acro in the built-in simulator; stickFor: the stick for a turn rate in deg/s (rate = v (200 + 470 v^2), as in the simulator)
const atCube = () => playing() && GAME.cube(), netFor = () => atCube() ? 'cube' : acro() ? 'acro' : (playing() ? GAME.lag() >= 66 : simLink()) ? 'late' : 'angle';      // late: a game in another window
const acro = () => playing() && GAME.mode() === 'acro', stickFor = w => { let v = w / 200; for (let i = 0; i < 4; i++) v = w / (200 + 470 * v * v); return v; };
// does the sim fly in Angle mode? sticks let go and still tilted = no
const ANG = {since: 0, state: null};
function angleCheck(d) {
  if (!fresh(d) || d.pitch == null || !d.sticks) return; if (/^(ANGL|HOR)/.test(d.mode || '')) { ANG.state = 'angle'; return; } if (/^(ACRO|AIR)/.test(d.mode || '')) { ANG.state = 'acro'; return; }
  const t = Math.max(Math.abs(d.pitch), Math.abs(d.roll)), now = performance.now(), free = Math.abs(d.sticks.ail) < 6 && Math.abs(d.sticks.ele) < 6 && (d.alt || 0) > 0.5;
  if (!free) { ANG.since = 0; return; } if (!ANG.since) ANG.since = now; if (now - ANG.since > 1200) { if (t > 18) ANG.state = 'acro'; else if (t < 8 && ANG.state !== 'angle' && now - ANG.since > 2500) ANG.state = 'angle'; }
}
let lostSince = null, prev = {rud: 0, ele: 0, ail: 0}, tPrev = 0, nFrames = 0, tFps = performance.now(), passT = 0, passD = 0, searchT = 0, sig = 0, sigT = 0;
const known = () => mode() === 'line', onLine = () => playing() && GAME.gow();
function along(d) {                                              // pipe tracks of the built-in simulator: no picture needed, the simulator flies its own line (GAME.fly)
  const t0 = clk(), dt = tPrev ? Math.max(0.004, Math.min(0.1, (t0 - tPrev) / 1000)) : 1 / 30, o = GAME.fly(dt); tPrev = t0; C.landing = C.landed = false; C.next = null; C.phase = 'track'; C.last = {found: !!o, box: null, nx: 0, ny: 0, size: 0, area: 0};
  if (!o) { C.out = null; C.state = GAME.line ? 'waiting' : 'no line through this track'; draw(d); return; }
  C.out = C.want = {ail: Math.round(o.ail), ele: Math.round(o.ele), rud: Math.round(o.rud), thr: Math.round(o.thr), t: Date.now()}; C.state = `flying the line, ${Math.round((GAME.off || 0) * 100)} cm off`; send();
  nFrames++; const w = performance.now(); if (w - tFps > 1000) { C.fps = nFrames * 1000 / (w - tFps); nFrames = 0; tFps = w; } draw(d); }
function step() {
  let d = now_(); angleCheck(d); shoot(d);
  if (known()) { TH.on = false; if (C.on && onLine()) along(d); else { C.out = null; draw(d); } peek(); return; }
  if (!C.on || (!C.hsv && mode() !== 'object' && !holding())) { TH.on = false; draw(d); peek(); return; }
  const t0 = clk(), w0 = performance.now(), P = playing() && C.P || BASE, eye = eyes(), f = eye ? seeing() : grab(); if (!f) { if (!eye) { C.state = 'no picture'; peek(); } draw(d); return; }
  let s = 0; for (let i = 0; i < f.p32.length; i += 37) s = (s * 31 + f.p32[i]) | 0; if (s !== sig) { sig = s; sigT = t0; } C.frozen = t0 - sigT > (holding() ? 300 : 1000) && !C.landing;   // the same picture for a second: game paused or minimised
  if (RIDE.rec) RIDE.shot(d, t0);
  if (lone(d) && !eye) { d = place(f, d); if (riding()) rideNote(d, tPrev ? Math.min(0.3, (t0 - tPrev) / 1000) : 0); } else OWN.on = false;
  const dt = tPrev ? Math.max(0.004, Math.min(0.3, (t0 - tPrev) / 1000)) : 0.05, mem = C.hsv && recalls(d) ? recall(f, d) : null, r = C.landing ? {found: false} : holding() ? holdLook(f, d, dt) : find(f, mem); tPrev = t0; LEAN = mem && !riding() && !(acro() && mode() === 'policy' && POL.mode === 'acro') ? windLean(mem) : {ail: 0, ele: 0};           // the Acro network's sticks are turn rates: nothing to lean with
  const max = atCube() ? 100 : Math.min(+$('aimax').value, playing() ? GAME.most() : REAL, C.bridge && C.bridge.max || 100),       // the cube needs full sticks: only in the built-in simulator
     k = +$('aigain').value / 8, L = C.last && C.last.found ? C.last : null;
  const tele = fresh(d) && d.pitch != null && d.gspd_kmh != null && simLink();            // full telemetry of the simulator
  const v = tele ? d.gspd_kmh / 3.6 : 0, rel = tele && d.hdg != null && d.yaw != null ? (d.hdg - d.yaw) * D2R : 0, vf = v * Math.cos(rel), vr = v * Math.sin(rel);
  const run = want => clamp((P.run * (want - vf) + 4 * want) * k, 100), drift = want => clamp(P.drift * (want - vr) * k, 100), kmh = +$('aispd').value / 3.6 * P.speed;
  let rud = 0, ele = 0, ail = 0, climb = null, seen = r.found;
  if (C.landing && !(tele && inSim())) C.landing = C.landed = false;
  if (C.landing) {                                               // stop, then straight down, slower near the ground; standing still while going down = landed
    if (v < 0.8) C.phase = 'land'; const down = C.phase === 'land'; ele = run(0) + LEAN.ele; ail = drift(0) + LEAN.ail; climb = down ? -Math.min(1.2, 0.35 + 0.4 * Math.max(0, d.alt)) : 0;
    if (down && Math.abs(d.vspd || 0) < 0.12) { C.still += dt; if (C.still > 0.8) C.landed = true; } else C.still = 0;
    if (C.landed) ele = ail = 0; C.state = C.landed ? 'landed' : down ? 'landing' : 'stopping to land';
  } else if (r.hold) {                                           // roll and pitch only; the nose stays where the gyro holds it, the throttle is the pilot's
    const [x, z, y] = HL.off, cm = Math.round(Math.hypot(x, z) * 100); if (r.found && !HL.why) { ail = HP.out.ail; ele = HP.out.ele; } if (showing()) climb = clamp(1.2 * (1.2 - d.alt), 0.8); C.phase = 'track'; lostSince = null;
    C.state = HL.why ? `let go: ${HL.why}. SB back and on again to hold` : !r.found ? (HP.state === 'blind' ? 'too little to see: show it shelves or pictures' : 'does not recognise the place, not steering') : HL.act && HP.stopping ? 'stopping' : `${HL.act ? 'holding' : 'watching'}, ${cm} cm off` + (Math.abs(y) > 0.15 && !HP.stopping ? (y > 0 ? ', a bit high' : ', a bit low') : '');
  } else if (mem && MG.target && (mode() === 'gate' || riding()) && (riding() || !nearer(r, mem, f))) {             // place and axis of the gate are known: fly its line, whether it is in the picture or not
    const g = MG.fly(mem, {speed: kmh * (C.U || 1), max: twin() ? 100 * most_() / full() : max, full: full(), drag: [PRED.k, 0.05], P: {grip: P.drift / 14 * k, yaw: P.yaw / 1.1 * k, climb: P.climb / 2, turnAt: 2.5 + 2 * P.turn}}); ele = g.ele; ail = g.ail; rud = g.rud; climb = g.climb; C.phase = 'track'; lostSince = null; C.nextHd = C.nextEl = null;
    const shown = playing() ? {...cam_(f), tilt: CAM.tilt, bend: null} : cam_(f), [n, seenNow] = [MG.project(mem, shown, MG.target), clk() / 1000 - MG.target.t < 0.25]; r.found = seen = true; r.known = true; r.gate = true; r.big = g.ahead < 2.5; r.next = null; Object.assign(r, n ? {nx: n.nx, ny: n.ny, box: n.box, size: n.size, area: n.size ** 2} : {box: null, nx: 0, ny: 0, size: 0}); if (g.next) { const q = MG.project(mem, shown, g.next); if (q) r.next = {nx: q.nx, ny: q.ny, box: q.box, size: q.size}; }
    C.side = Math.sign(g.rud) || 1; C.state = riding() ? whereNow(mem, g) : g.ahead < 1.5 ? 'through the gate' : `${seenNow ? 'flying to the gate' : 'flying to the remembered gate'}, ${g.dist.toFixed(0)} m`;
  } else if (riding()) { C.phase = 'track'; lostSince = null; C.state = !d || !d.own ? 'waiting for the sticks of the radio' : OWN.gates.length ? 'learning where the frame stands' : 'looking: turn until one whole frame is in the picture';
  } else if (r.policy) {
    if (POL.out) [ail, ele, rud] = POL.out.map(x => x * 100); ail += LEAN.ail; ele += LEAN.ele;
    C.state = r.found ? 'the network is flying' : 'the network is flying, no gate in the picture'; C.phase = 'track'; lostSince = null;
  } else {
    // just flown through (the gate got big and is gone, or a much smaller one took its place): straight on for a moment, then the next one
    if (r.gate && L && L.big && C.phase === 'track' && r.size < L.size * 0.6) seen = false;
    if (C.phase === 'pass' && seen && t0 - passT < 350) seen = false;
    if (seen) {
      C.phase = 'track'; lostSince = null;
      if (L && near(r, L) < 0.5) { r.nx = L.nx + (r.nx - L.nx) * 0.65; r.ny = L.ny + (r.ny - L.ny) * 0.65; r.area = L.area + (r.area - L.area) * 0.5; }
      r.big = r.size > 0.45 || r.edge >= 2; const dir = tele ? direction(r.nx, r.ny, f, d) : null; r.dir = dir;
      rud = dir ? (Math.abs(dir.az) < 0.7 ? 0 : P.yaw * dir.az * k) : Math.abs(r.nx) < 0.05 ? 0 : k * 0.8 * r.nx * 100;
      if (r.gate) {
        if (dir) {                                              // fly the speed vector through the middle of the gate
          const want = kmh * Math.max(0.2, 1 - Math.abs(dir.az) / P.slow); ele = run(want); ail = drift(Math.max(0, vf) * Math.tan(clamp(dir.az, 45) * D2R)); climb = clamp(P.climb * Math.max(1.2, v) * Math.tan(clamp(dir.el, 45) * D2R), 2.5) * (r.big ? 0 : r.edge ? 0.3 : 1);     // reach its height early, then it stays in the picture; cut off at the edge: hold the height
        } else ele = k * 32 * Math.max(0, 1 - 2.5 * Math.abs(r.nx));
        C.state = r.big ? 'at the gate, flying through' : 'flying to the gate';
      } else {
        if (C.ref) { const e = Math.log(C.ref / r.area); ele = Math.abs(e) < 0.1 ? 0 : k * e * 40; }   // smaller than wanted -> forward
        if (dir && inSim()) { climb = clamp(-r.ny * 1.5, 1.5); ail = drift(0); }
        C.state = r.object ? `following the object (match ${Math.round(r.score * 100)} %)` : C.ref ? 'following, holding the distance' : 'turning towards it ("Hold this distance" also flies)';
      }
    } else {
      lostSince = lostSince ?? t0; const gone = t0 - lostSince;
      if (mode() === 'gate' && tele && (C.phase === 'track' || C.phase === 'lost') && L && L.big) { C.phase = 'pass'; passT = t0; passD = 0; C.last = {...L, found: false, coast: true}; if (C.bridge ? C.bridge.active : true) C.gates++; }
      if (C.phase === 'pass') {
        passD += Math.max(0, vf) * dt; ele = run(kmh * P.pass); ail = drift(0); C.state = 'through the gate';
        if (P.turn && C.nextHd != null && passD > 0.3) rud = clamp(P.turn * ((C.nextHd - d.yaw + 540) % 360 - 180) * k, 100);
        if (passD > 0.6 && C.nextEl != null) climb = clamp(Math.max(1.2, v) * Math.tan(clamp(C.nextEl, 35) * D2R) * 2, 2);      // already up or down towards the next one
        C.el = C.nextEl;
        if (passD > P.through || t0 - passT > 1600) { C.phase = 'search'; searchT = t0; }
      } else if (inSim() && tele && mode() === 'gate' && (C.phase === 'search' || gone > 400)) {       // all sticks are the AI's: stop and look around for the next gate
        if (C.phase !== 'search') { C.phase = 'search'; searchT = t0; }
        const look = t0 - searchT; ele = run(0); ail = drift(0);
        if (look < 2500 && C.el != null && Math.abs(C.el) > 6) { climb = Math.sign(C.el) * 0.9; C.state = C.el < 0 ? 'gate below the picture, going down' : 'gate above the picture, going up'; }
        else if (look < 16500) { rud = P.seek * (C.side || 1); C.state = 'looking for the next gate'; } else C.state = 'no gate in sight, hovering';
      } else { if (gone < 250) { rud = prev.rud; ele = prev.ele; ail = prev.ail; } C.phase = 'lost'; C.state = gone > 300 ? (mode() === 'gate' && C.nPatch ? 'gate lost: colour seen, but no gate shape' : 'target lost: not steering') : 'target lost …'; }
      r.found = false; r.coast = gone < 300 || C.phase === 'pass';
    }
    if (mem && tele) { ail += LEAN.ail; ele += LEAN.ele; if (MG.last && !MG.target && C.phase === 'lost') C.phase = 'search', searchT = t0; }
    if (seen && tele && !r.big) C.el = r.dir ? r.dir.el : null;                    // remembered for when it slips out of the picture
    if (r.next && tele && r.gate) { const q = direction(r.next.nx, r.next.ny, f, d); C.nextEl = q.el; C.nextHd = d.yaw + q.az; } else if (seen && !r.big) C.nextEl = C.nextHd = null;
    if (r.next) C.side = Math.sign(r.next.nx) || 1; else if (seen && !r.big && Math.abs(r.nx) > 0.05) C.side = Math.sign(r.nx);
  }
  if (C.frozen) { rud = ele = ail = 0; C.state = r.hold && HL.why ? `let go: ${HL.why}. SB back and on again to hold` : 'picture stands still: game paused or minimised? Not steering'; }
  C.want = {ail: clamp(ail, max), ele: clamp(ele, max), rud: clamp(rud, max)};
  if (acro() && !(r.policy && POL.mode === 'acro')) {           // Acro: a stick is a turn rate and nothing levels by itself, so the AI turns to the tilt it wants (up to 28 deg) and stops there
    const lean = (x, now) => 100 * stickFor(clamp(4.5 * (clamp(clamp(x, 100) * 0.55, r.policy ? max * 0.55 : Math.max(28, max * 0.55)) - now), 72)); ail = lean(ail, d.roll || 0); ele = lean(ele, -(d.pitch || 0)); }
  const lim = (atCube() ? 1000 : 300) * dt, ease = (to, was) => was + clamp(clamp(to, max) - was, lim);                // at most 300 % per second change
  rud = ease(rud, prev.rud); ele = ease(ele, prev.ele); ail = ease(ail, prev.ail); prev = {rud, ele, ail};
  const thr = C.frozen ? null : r.policy ? (inSim() && POL.thr != null ? (POL.mode === 'cube' ? GAME.lift(POL.thr) : clamp(POL.thr * 100, 100)) : null) : r.hold && !showing() ? null : aiThrottle(d, climb, dt);
  if (r.found || r.hold || C.landing || C.phase === 'lost' && !r.coast || C.phase === 'search') C.last = r; C.next = r.next || null;
  C.out = {ail: Math.round(ail), rud: Math.round(rud), ele: Math.round(ele), thr: thr == null ? null : Math.round(thr), t: Date.now()};
  if (r.hold) { const s = d && d.sticks; if (HL.act) { const b = bendBack(C.out, max), e = twin() ? FEEL.does({...b, thr: 0}, feel()) : C.out; HP.told(clk() / 1000, e.ail, e.ele); } else { const e = s && twin() ? got(s) : s; HP.told(clk() / 1000, e ? e.ail : 0, e ? e.ele : 0); } }          // what the quad was told: needed to know what is still on its way
  if (OWN.on) { const s = d.sticks || {}, mine = C.bridge && C.bridge.active && !riding(); OWN.told(clk() / 1000, mine ? {ail: C.out.ail, ele: C.out.ele, rud: C.out.rud, thr: C.out.thr ?? s.thr} : twin() ? (s.ail == null ? {} : got(s)) : s); }      // what the quad was told
  // does the pilot steer the same way? (only when both steer)
  const st = d && d.sticks && (nowMs() / 1000 - d.sticks.t) < 2 ? d.sticks : null;
  if (st && riding() && C.want) { const e = twin() && st.ail != null ? got(st) : st; for (const [a, b] of [[C.want.ail, e.ail], [C.want.rud, st.rud]]) if (Math.abs(a) > 3 && Math.abs(b) > 3) { C.agree.push(Math.sign(a) === Math.sign(b) ? 1 : 0); if (C.agree.length > 300) C.agree.shift(); } }
  else if (st && !(C.bridge && C.bridge.active) && Math.abs(rud) > 5 && Math.abs(st.rud) > 5) { C.agree.push(Math.sign(rud) === Math.sign(st.rud) ? 1 : 0); if (C.agree.length > 150) C.agree.shift(); }
  if (st && r.hold && !HL.act) for (const [a, b] of [[ail, st.ail], [ele, st.ele]]) if (Math.abs(a) > 3 && Math.abs(b) > 3) { C.agree.push(Math.sign(a) === Math.sign(b) ? 1 : 0); if (C.agree.length > 150) C.agree.shift(); }
  send();
  C.ms += ((performance.now() - w0) - C.ms) * 0.1; nFrames++; if (w0 - tFps > 1000) { C.fps = nFrames * 1000 / (w0 - tFps); nFrames = 0; tFps = w0; }
  RATE.hit('ai'); if (performance.now() - SEE.t > 25) sees(f, r); draw(d, st);
}
// ---- the radio test: with the quad switched off the page sends small commands and reads back CH1 to CH4, as they would leave the radio. Every way of stopping has to work before the first stick
// goes to a real quad (barred()), and again after 30 days
const BENCH = C.bench = {on: false, run: 0, good: 30 * 864e5, passed: () => { try { const b = JSON.parse(localStorage.getItem('bench')); return !!b && b.ok && Date.now() - b.t < BENCH.good; } catch (e) { return false; } }};
{ const list = $('benchlist'), S = () => WS.st.sticks || {}, out = () => S().out || [0, 0, 0, 0], AX = [0, 1, 3], NAMES = ['roll', 'pitch', 'yaw'], sleep = ms => new Promise(f => setTimeout(f, ms)), tell = t => { $('benchsay').textContent = t; if (window.speak && t) speak(t, 'b' + t, 1500); };
  let rows = [], cmd = null, zero = [0, 0, 0, 0];
  setInterval(() => { if (BENCH.on && cmd) wsSend(`A,${cmd.join()}\n`); }, 33);
  const row = (name, t = '', cls = '') => { const li = document.createElement('li'), s = document.createElement('span'); li.textContent = name; s.textContent = t; li.append(s); li.className = cls; list.append(li); rows.push(li); return li; }, mark = (li, cls, t) => { li.className = cls; if (t != null) li.lastChild.textContent = t; };
  const ai = () => AX.map(i => out()[i] - zero[i]), quiet = () => ai().every(v => Math.abs(v) <= 2);
  // waits until f() holds for `hold` ms; gives the time it took, or null
  const until = async (f, max, hold = 0) => { const t0 = performance.now(), me = BENCH.run; let since = null; for (;;) { if (!BENCH.on || BENCH.run !== me) throw new Error('stopped'); if (!WS.port) throw new Error('the radio is gone'); const t = performance.now(); if (f()) { since = since ?? t; if (t - since >= hold) return since - t0; } else since = null; if (t - t0 > max) return null; await sleep(8); } };
  const still = async (f, ms) => { const t0 = performance.now(); while (performance.now() - t0 < ms) { if (!BENCH.on) throw new Error('stopped'); if (!f()) return false; await sleep(8); } return true; };
  const need = (ok, why) => { if (!ok) throw new Error(why); };
  const STEPS = [
    ['Radio talks to the page', async () => { need(WS.port, 'press Connect radio first (this test needs it in the page, not through live_telemetry.py --port)'); need(await until(() => S().t && Date.now() / 1000 - S().t < 0.5, 3000) != null, 'no stick lines: USB-VCP = LUA? Model with the script loaded?'); need(S().out, 'the mnvr.lua on the radio is older than 2027-01-02: copy the new one (Update tab)'); let n = 0, last = S().t; const t0 = performance.now(); await until(() => { if (S().t !== last) { last = S().t; n++; } return performance.now() - t0 > 1500; }, 2500); return `${Math.round(n / (performance.now() - t0) * 1000)} stick lines a second`; }],
    ['Hands off, SB up', async () => { tell('Let go of the right stick, throttle down, SB up.'); need(await until(() => S().sb === -1 && Math.abs(S().ail) < 8 && Math.abs(S().ele) < 8 && Math.abs(S().rud) < 8 && S().thr < -90, 40000, 700) != null, 'sticks not centred or SB not up'); zero = out().slice(); return 'sticks centred'; }],
    ['SB up: nothing gets through', async () => { tell('Hands off. The page sends, the radio has to ignore it.'); cmd = [20, 20, 20]; const ok = await still(quiet, 1500); cmd = null; need(ok, 'the command got through although SB is up'); return 'ignored for 1.5 s'; }],
    ['SB down: only what was sent', async () => { tell('Now flip SB down.'); need(await until(() => S().sb === 1, 40000) != null, 'SB never went down'); await sleep(300); let slow = 0; for (let k = 0; k < 3; k++) for (const v of [20, -20]) { const c = [0, 0, 0]; c[k] = v; cmd = c; const t = await until(() => ai().every((x, i) => Math.abs(x - c[i]) <= 3), 1200, 60); need(t != null, `${NAMES[k]} ${v} % did not arrive: radio sends ${NAMES.map((n, i) => `${n} ${Math.round(ai()[i])}`).join(', ')}`); need(Math.abs(out()[2] - zero[2]) <= 1, 'the throttle moved'); slow = Math.max(slow, t); cmd = [0, 0, 0]; need(await until(quiet, 1000, 60) != null, `${NAMES[k]} did not go back`); } cmd = null; return `roll, pitch, yaw both ways, after at most ${Math.round(slow)} ms; throttle untouched`; }],
    ['More than 30 % is cut off', async () => { tell('Keep your hands off.'); cmd = [80, 0, 0]; await sleep(500); const a = ai()[0]; cmd = null; need(a > 20 && a <= 31, `asked for 80 %, the radio let ${Math.round(a)} % through`); await until(quiet, 1000); return `asked for 80 %, got ${Math.round(a)} %`; }],
    ['Page goes silent', async () => { cmd = [20, 0, 0]; need(await until(() => ai()[0] > 16, 1200, 60) != null, 'the command did not arrive'); cmd = null; const t = await until(quiet, 1500, 100); need(t != null, 'the radio kept the last command'); need(t < 700, `took ${Math.round(t)} ms`); return `back in the middle after ${Math.round(t)} ms`; }],
    ['You move a stick', async () => { cmd = [20, 0, 0]; need(await until(() => ai()[0] > 16, 1200, 60) != null, 'the command did not arrive'); tell('Push the right stick forward and hold it.'); need(await until(() => S().ele > 25, 40000) != null, 'the stick was not moved'); const t = await until(() => Math.abs(S().ail) > 15 || Math.abs(ai()[0]) <= 2 + Math.abs(S().ail), 800, 100); need(t != null && t < 200, t == null ? 'the roll command went on although you held the stick' : `it took ${Math.round(t)} ms: the gate in the mixer (L15) does not work`); cmd = null; return `the AI is out after ${Math.round(t)} ms`; }],
    ['SB up again', async () => { tell('Let go of the stick.'); need(await until(() => Math.abs(S().ail) < 8 && Math.abs(S().ele) < 8, 40000, 400) != null, 'stick not centred'); cmd = [20, 0, 0]; need(await until(() => ai()[0] > 16, 3000, 60) != null, 'the command did not come back'); tell('Flip SB up.'); need(await until(() => S().sb !== 1, 40000) != null, 'SB never went up'); const t = await until(quiet, 1000, 100); cmd = null; need(t != null && t < 200, t == null ? 'the command went on with SB up' : `it took ${Math.round(t)} ms: the gate in the mixer (L15) does not work`); return `the AI is out after ${Math.round(t)} ms`; }]];
  const play = async (steps, done) => { if (BENCH.on) return; if (COPon()) setOn(false); BENCH.on = true; BENCH.run++; list.replaceChildren(); rows = []; const L = steps.map(s => row(s[0])); $('benchgo').textContent = 'Stop'; let i = 0; const got = [];
    try { for (; i < steps.length; i++) { mark(L[i], 'now'); const t = await steps[i][1](); mark(L[i], 'yes', t); got.push(t); } await done(got); } catch (e) { if (L[i]) mark(L[i], 'no', e.message); tell(e.message === 'stopped' ? '' : 'Not passed: ' + e.message); BENCH.why = e.message; if (e.message !== 'stopped' && done.fail) done.fail(); if (window.slog && e.message !== 'stopped') slog(`Test not passed: ${steps[i][0]}: ${e.message}`, 'bad'); }
    cmd = null; if (WS.port) wsSend('A,0,0,0\n'); BENCH.on = false; $('benchgo').textContent = 'Start again'; note(); };
  const COPon = () => C.on, keepIt = async got => { localStorage.setItem('bench', JSON.stringify({t: Date.now(), ok: true, got})); tell('Passed. Every way of stopping works. Now it may steer, with SB down.'); slog('Radio test passed: ' + got.slice(2).join('; '), 'ok'); }; keepIt.fail = () => localStorage.removeItem('bench');
  const note = () => { let b = null; try { b = JSON.parse(localStorage.getItem('bench')); } catch (e) {} $('aibenchn').textContent = BENCH.passed() ? `passed on ${new Date(b.t).toISOString().slice(0, 10)}` : 'needed before it steers a real quad'; };
  // with the picture: battery in, propellers off, disarmed. Holding the position is what needs the picture most
  const CAMERA = [
    ['Propellers off, SA up', async () => { need(WS.port, 'press Connect radio first'); need($('vid').videoWidth, 'no picture: press Camera first'); need(BENCH.passed(), 'first the radio test'); tell('Propellers off? SA up, SB up, hands off, the camera looks at a shelf.'); need(await until(() => S().sa === -1 && S().sb === -1 && Math.abs(S().ail) < 8 && Math.abs(S().ele) < 8, 60000, 2500) != null, 'SA not up or sticks not centred'); zero = out().slice(); return 'disarmed'; }],
    ['It knows the place', async () => { $('aimode').value = 'hold'; $('aimode').onchange(); if (!$('aisend').checked) $('aisend').click(); setOn(true); tell('Flip SB down and move the quad a little to the side by hand.'); need(await until(() => S().sb === 1 && HL.act && !HL.why && AX.some(i => Math.abs(out()[i] - zero[i]) >= 3), 60000, 150) != null, `no command came: ${C.state}`); return 'commands arrive'; }],
    ['Camera covered', async () => { tell('Cover the camera with your hand.'); need(await until(() => C.last && !C.last.found, 60000) != null, 'the picture was never dark'); const t = await until(() => C.out && !C.out.ail && !C.out.ele && quiet(), 3000, 1500); need(t != null, 'it kept steering without a picture'); need(t < 1300, `it took ${(t / 1000).toFixed(1)} s to let go`); return `no more steering after ${Math.round(t)} ms`; }],
    ['SB up', async () => { tell('Flip SB up. Then the battery out.'); need(await until(() => S().sb !== 1, 60000) != null, 'SB never went up'); setOn(false); return 'done'; }]];
  const camOk = async () => { tell('Passed. Without a picture it lets go.'); slog('Camera test passed', 'ok'); };
  $('benchok').onchange = () => { $('benchgo').disabled = !$('benchok').checked; }; $('benchgo').onclick = () => { if (BENCH.on) { BENCH.on = false; return; } play(STEPS, keepIt); }; $('benchcam').onclick = () => { if (!BENCH.on) play(CAMERA, camOk); };
  $('aibench').onclick = () => { list.replaceChildren(); rows = []; for (const s of STEPS) row(s[0]); $('benchsay').textContent = ''; $('benchok').checked = false; $('benchgo').disabled = true; $('benchgo').textContent = 'Start the test'; $('benchdlg').showModal(); }; $('benchx').onclick = () => $('benchdlg').close(); $('benchdlg').addEventListener('close', () => { BENCH.on = false; cmd = null; }); BENCH.steps = STEPS; note(); }

// ---- steering out: the bridge (live_telemetry.py --vjoy) or mnvr.lua on the radio adds it, only while SB is down. Both cut it off at 30 % once more.
// This is the only way out: whatever barred() names never leaves the page
const REAL = 30, real = v => Math.round(clamp(v || 0, REAL)) || 0; let pending = false;
function toRadio(o, by = mode()) {
  o = bendBack(o, +$('aimax').value); const a = real(o.ail), e = real(o.ele), r = real(o.rud); if (WS.port) wsSend(`A,${a},${e},${r}\n`); else fetch('/ai', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ail: a, ele: e, rud: r, by, tested: BENCH.passed(), nobody: minded() ? cleared() : undefined})}).catch(() => {}); }
function send() {
  if (riding()) { C.reply = 'nothing: it only watches'; if (playing()) C.bridge = GAME.bridge; return; }
  if (!$('aisend').checked || !C.out) return; const no = barred(); if (no) { C.reply = no; C.bridge = null; return; } if (pending) return;
  if (playing()) { GAME.ai(bendBack(C.out, +$('aimax').value)); C.reply = 'ok'; C.bridge = GAME.bridge; return; }                          // stays in the page, whatever else is connected
  if (WS.port) { toRadio(C.out); C.reply = 'radio'; return; }        // radio on Web Serial: never throttle
  if (!SERVED) { C.reply = null; return; }
  pending = true; const o = bendBack(C.out, +$('aimax').value);
  fetch('/ai', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ail: real(o.ail), rud: real(o.rud), ele: real(o.ele), thr: simLink() ? C.out.thr : null, by: mode(), tested: BENCH.passed(), nobody: minded() ? cleared() : undefined})})
    .then(r => r.json()).then(j => { C.reply = j.ok ? 'ok' : j.error; C.bridge = j.ok ? j.bridge : null; })
    .catch(() => { C.reply = 'no answer from live_telemetry.py'; }).finally(() => { pending = false; });
}

// ---- riding along: the pilot flies, the filter says where it believes to be, and whether that would be good enough. It has no way to steer
const W = C.ride = {air: 0, seen: 0, sure: 0, px: [], cm: [], pass: [], want: {px: 2, blind: 0.25, seen: 0.5, sure: 0.6, pass: 3}}, mid = l => l.length ? [...l].sort((a, b) => a - b)[l.length >> 1] : null, pidNow = () => $('profsel').value;
function rideStart() { Object.assign(W, {air: 0, seen: 0, sure: 0, px: [], cm: [], pass: []}); OWN.blind = []; C.agree = []; }
function rideEnd() { if (RIDE.rec) RIDE.end(); if (W.air > 5 && window.slog) slog('Ride: ' + rideSays().join(', '), 'ok'); }
function ridden(T, p) { if (!T) return; const h = T.h ?? 0, U = C.U || 1, x = p.x - T.x, z = p.z - T.z; W.pass.push([(x * Math.cos(h) - z * Math.sin(h)) / U, (p.y - T.y) / U]); }
function rideNote(d, dt) { if (!d.own || d.alt < 0.15) return; W.air += dt; if (OWN.seen) W.seen += dt; if (placeCm() < 50) W.sure += dt; if (OWN.fit && OWN.gates.some(q => q.n > 20)) { W.px.push(OWN.fit.px); W.cm.push(OWN.fit.m * 100); if (W.px.length > 4000) { W.px.splice(0, 1000); W.cm.splice(0, 1000); } } }
const cmOf = v => v == null ? '–' : v < 1 ? `${Math.round(v * 100)} cm` : `${v.toFixed(1)} m`;
function rideRows() { const B = OWN.blind.slice(-60), moved = B.filter(b => b[1] > 0.2), q = moved.length > 4 ? moved : B; return {px: mid(W.px.slice(-900)), cm: mid(W.cm.slice(-900)), blind: mid(q.map(b => b[0])), moved: mid(q.map(b => b[1])), n: q.length, seen: W.air > 2 ? W.seen / W.air : null, sure: W.air > 2 ? W.sure / W.air : null, pass: W.pass.length, off: mid(W.pass.map(a => Math.hypot(...a)))}; }
const rideSays = () => { const r = rideRows(); return [`${Math.round(W.air)} s in the air`, `frame ${r.px == null ? '–' : r.px.toFixed(1)} px beside its guess`, `1 s without the picture ${cmOf(r.blind)} off after ${cmOf(r.moved)}`, `frame in the picture ${r.seen == null ? '–' : Math.round(r.seen * 100)} %`, `sure of its place ${r.sure == null ? '–' : Math.round(r.sure * 100)} %`, `${r.pass} times through`]; };
// good enough to let it steer one day? What is missing, in plain words
function rideMissing() { const r = rideRows(), w = W.want, m = []; if (W.air < 30) m.push(`fly ${Math.ceil(30 - W.air)} s more`); if (r.px != null && r.px > w.px) m.push('the frame is not where it is expected: check camera angle, field of view and frame size'); if (r.n >= 8 && r.blind > w.blind) m.push('sticks and quad do not fit together: right craft profile?'); if (r.seen != null && W.air > 15 && r.seen < w.seen) m.push('keep the frame in the picture more'); else if (r.sure != null && W.air > 15 && r.sure < w.sure) m.push('fly calmer and look at the frame more often: it lost its place too long'); if (r.pass < w.pass) m.push(`fly through it ${w.pass - r.pass} more time${w.pass - r.pass === 1 ? '' : 's'}`); return m; }
function whereNow(p, g) { const T = MG.target, U = C.U || 1, a = Math.atan2(T.x - p.x, T.z - p.z) - p.yaw, az = Math.round(Math.atan2(Math.sin(a), Math.cos(a)) / D2R / 5) * 5, up = (T.y - p.y) / U; return `frame ${(g.dist / U).toFixed(1)} m away${Math.abs(az) < 5 ? ', straight ahead' : `, ${Math.abs(az)}° to the ${az > 0 ? 'right' : 'left'}`}${Math.abs(up) < 0.1 ? '' : `, ${Math.round(Math.abs(up) * 100)} cm ${up > 0 ? 'higher' : 'lower'}`}`; }
function ridePoints(d) {
  const P = playing(), vid = RIDE.on || P || $('vidcard').classList.contains('on') && $('vid').videoWidth > 0, s = d && d.sticks, now = nowMs() / 1000, live = RIDE.on || P || !!s && now - s.t < 1, old = live && !P && !RIDE.on && !s.out, sure = OWN.on && OWN.gates.some(q => q.n > 20);
  return [
    ['Picture', vid && !C.frozen, C.frozen ? 'stands still' : RIDE.on ? 'recorded ride' : P ? 'built-in simulator' : vid ? `${$('vid').videoWidth} × ${$('vid').videoHeight}` : 'the camera of the quad', !vid && 'vbtn', 'Camera', 'picture of the quad'],
    ['Sticks', live ? (old ? null : true) : false, P ? 'of the simulator' : RIDE.on ? 'recorded' : !live ? 'connect the radio (USB Serial, LUA)' : old ? 'five times a second: the new mnvr.lua sends them twenty times' : 'of the radio, as they go out', !live && !WS.port && 'usbbtn', 'Connect', 'connect the radio'],
    ['Attitude', d && d.pitch != null ? true : null, d && d.pitch != null ? 'arrives about once a second' : 'quad on? It also works without', false],
    ['Frame', !!C.hsv, C.hsv ? 'colour known' : 'one strong colour, whole in the picture', vid && !C.hsv && 'aifind', 'Find gate', 'show it the frame'],
    ['Watching', C.on, C.on ? `${C.fps.toFixed(0)} looks per second` : 'press Start, best on the ground', false, '', 'press Start'],
    ['Place', C.on ? sure : null, C.on ? C.state : 'comes with the frame', false, '', 'turn to the frame'],
  ]; }
function drawRide() { const r = rideRows(), go = C.on || W.air > 0; say('arfit', r.px == null ? '–' : `${r.px.toFixed(1)} px apart`); say('arblind', r.n ? `${cmOf(r.blind)} off in ${cmOf(r.moved)}` : '–'); say('arseen', r.seen == null ? '–' : `${Math.round(r.seen * 100)} %`); say('arsure', r.sure == null ? '–' : `${Math.round(r.sure * 100)} %`); say('arpass', r.pass ? `${r.pass} ×, ${cmOf(r.off)} off centre` : go ? '0' : '–'); const m = go ? rideMissing() : []; say('arsay', !go ? 'You fly, it only watches: no stick goes out in this mode.' : m.length ? 'Next: ' + m[0] + '.' : 'Good ride: it knew where it was.'); }

// ---- a ride as one video file: the camera picture, and below it a strip of black and white squares with time, sticks and telemetry of that very picture
const RIDE = C.tape = {on: false, rec: null, t: 0, d: null, cv: document.createElement('canvas'), n: 0, bad: 0};
const CELL = 8, ROW = 80, round = Math.round, FIELDS = [['key', 8], ['t', 22], ['ail', 8], ['ele', 8], ['thr', 8], ['rud', 8], ['volt', 12], ['pitch', 10], ['roll', 11], ['yaw', 11], ['armed', 1], ['angle', 1], ['sb', 2], ['late', 7], ['tilt', 7], ['fov', 8], ['size', 9], ['one', 1], ['lim', 7]], sum8 = b => { let c = 0; for (const v of b) { c ^= v; for (let i = 0; i < 2; i++) c = c & 0x80 ? (c << 1 ^ 0xD5) & 0xFF : c << 1 & 0xFF; } return c; };
RIDE.pack = o => { const b = []; for (const [k, n] of FIELDS) { const v = Math.max(0, Math.min(2 ** n - 1, round(o[k] || 0))); for (let i = n - 1; i >= 0; i--) b.push(v >> i & 1); } const c = sum8(b); for (let i = 7; i >= 0; i--) b.push(c >> i & 1); return b; };
RIDE.unpack = b => { const o = {}, n = FIELDS.reduce((a, f) => a + f[1], 0); let i = 0, c = 0; for (const [k, m] of FIELDS) { let v = 0; for (let j = 0; j < m; j++) v = v * 2 + b[i++]; o[k] = v; } for (let j = 0; j < 8; j++) c = c * 2 + b[n + j]; return o.key === 0xB5 && c === sum8(b.slice(0, n)) ? o : null; };
RIDE.shot = (d, t) => { const P = playing(), v = P ? GAME.eye : $('vid'), c = RIDE.rec.cv, g = RIDE.rec.g, h = c.height - 2 * CELL, s = d && d.sticks, q = s && s.out || (s ? [s.ail, s.ele, s.thr, s.rud] : [0, 0, -100, 0]); g.drawImage(v, 0, 0, c.width, h); if (RIDE.rec.t0 == null) RIDE.rec.t0 = t;
  const b = RIDE.pack({key: 0xB5, t: t - RIDE.rec.t0, ail: q[0] + 100, ele: q[1] + 100, thr: q[2] + 100, rud: q[3] + 100, volt: (d && d.volt || 0) * 100, pitch: ((d && d.pitch || 0) + 128) * 4, roll: ((d && d.roll || 0) + 180) * 4, yaw: (((d && d.yaw || 0) % 360 + 360) % 360) * 4, armed: !/\*$/.test(d && d.mode || '*'), angle: /^(ANGL|HOR)/.test(d && d.mode || ''), sb: (s && s.sb || 0) + 1, late: (P ? GAME.age() : LATE) * 500, tilt: CAM.tilt + 30, fov: CAM.fov, size: frameSize() * 100, one: FEEL.of(window.PROF) === FEEL.QUADS.whoop || P && GAME.indoor(), lim: P ? 35 : +PROF.angle});
  g.fillStyle = '#000'; g.fillRect(0, h, c.width, 2 * CELL); g.fillStyle = '#fff'; b.forEach((x, i) => { if (x) g.fillRect(i % ROW * CELL, h + (i / ROW | 0) * CELL, CELL, CELL); }); RIDE.rec.n++; };
RIDE.start = () => { const type = window.MediaRecorder && ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4'].find(x => MediaRecorder.isTypeSupported(x)), v = $('vid'), P = playing(); if (!type || !P && !v.videoWidth || RIDE.on) { say('arsay', RIDE.on ? 'This is a recorded ride.' : type ? 'No picture yet.' : 'This browser cannot record video.'); return; }
  const c = document.createElement('canvas'); c.width = ROW * CELL; c.height = (P ? 360 : round(c.width * v.videoHeight / v.videoWidth / 2) * 2) + 2 * CELL; const parts = [], rec = new MediaRecorder(c.captureStream(30), {mimeType: type, videoBitsPerSecond: 5e6}); rec.ondataavailable = e => parts.push(e.data);
  rec.onstop = () => { const a = document.createElement('a'), z = x => String(x).padStart(2, '0'), n = new Date(); RIDE.blob = new Blob(parts, {type}); a.href = URL.createObjectURL(RIDE.blob); a.download = `ride-${n.getFullYear()}${z(n.getMonth() + 1)}${z(n.getDate())}-${z(n.getHours())}${z(n.getMinutes())}${z(n.getSeconds())}.${type.includes('mp4') ? 'mp4' : 'webm'}`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 6e4); if (window.slog) slog(`Ride saved: ${a.download} (${(RIDE.blob.size / 1e6).toFixed(1)} MB). It shows your room: it stays on this PC unless you pass it on`, 'ok'); };
  RIDE.rec = {cv: c, g: c.getContext('2d'), rec, n: 0, t0: null}; rec.start(1000); $('arrec').textContent = 'Stop and save'; $('arrec').classList.add('on'); if (!C.on) setOn(true); };
RIDE.end = () => { const r = RIDE.rec; if (!r) return; RIDE.rec = null; r.rec.stop(); $('arrec').textContent = 'Record this ride'; $('arrec').classList.remove('on'); };
RIDE.open = async file => { RIDE.close(); if (playing()) GAME.stop(); stopVideo(); const v = RIDE.v = document.createElement('video'), c = document.createElement('canvas'), g = c.getContext('2d', {willReadFrequently: true}); v.muted = true; v.playsInline = true; v.src = URL.createObjectURL(file); await new Promise((ok, no) => { v.onloadeddata = ok; v.onerror = () => no(new Error('not a video')); }); c.width = v.videoWidth; c.height = v.videoHeight;
  const k = v.videoWidth / (ROW * CELL), h = v.videoHeight - round(2 * CELL * k), look = () => { g.drawImage(v, 0, 0); const px = g.getImageData(0, h, c.width, c.height - h).data, b = []; for (let i = 0; i < 2 * ROW; i++) { const x = round((i % ROW + 0.5) * CELL * k), y = round(((i / ROW | 0) + 0.5) * CELL * k); b.push(px[(y * c.width + x) * 4 + 1] > 127 ? 1 : 0); } return RIDE.unpack(b); };
  let first = look(); for (let i = 1; !first && i < 12; i++) { v.currentTime = i * 0.15; await new Promise(f => { v.onseeked = f; setTimeout(f, 500); }); first = look(); } if (!first) { URL.revokeObjectURL(v.src); throw new Error('no strip with sticks below the picture: this is not a recorded ride'); } RIDE.cv.width = c.width; RIDE.cv.height = h; RIDE.cv.getContext('2d').drawImage(c, 0, 0); RIDE.was = {prof: $('profsel').value, cam: {...CAM}, size: $('aigsize').value};
  stopDemo('recorded ride'); $('profsel').value = first.one ? 'meteor' : 'velox'; $('profsel').onchange(); Object.assign(CAM, {tilt: first.tilt - 30, fov: first.fov}); $('aimode').value = 'watch'; $('aigsize').value = first.size / 100; $('aigsize').dispatchEvent(new Event('input')); RIDE.on = true; RIDE.n = RIDE.bad = 0; RIDE.late = first.late / 500; RIDE.t = 1000; RIDE.last = -1;
  const vid = $('vid'); vid.srcObject = RIDE.cv.captureStream(); SRC.kind = 'ride'; vid.play().catch(() => {}); showVideo(true); $('vbtn').textContent = 'Stop picture'; $('aimode').onchange(); RIDE.feed(first); C.forget(); v.currentTime = 0;
  const next = () => { if (!RIDE.on || RIDE.v !== v) return; const o = look(); if (o && o.t !== RIDE.last) { RIDE.cv.getContext('2d').drawImage(c, 0, 0); RIDE.feed(o); if (!C.hsv) findGate(); if (C.hsv && !C.on) setOn(true); step(); } else if (!o) RIDE.bad++; if (v.ended) return RIDE.done(); v.requestVideoFrameCallback(next); }; v.requestVideoFrameCallback(next); v.onended = () => RIDE.done(); v.playbackRate = RIDE.speed || 1; await v.play(); };
RIDE.feed = o => { RIDE.last = o.t; RIDE.n++; RIDE.t = 1000 + o.t; const s = [o.ail - 100, o.ele - 100, o.thr - 100, o.rud - 100]; RIDE.d = {age: 0, link: 'ride', volt: o.volt ? o.volt / 100 : null, cells: o.one ? 1 : 6, pitch: o.pitch / 4 - 128, roll: o.roll / 4 - 180, yaw: o.yaw / 4, mode: (o.angle ? 'ANGL' : 'ACRO') + (o.armed ? '' : '*'), sticks: {ail: s[0], ele: s[1], thr: s[2], rud: s[3], out: s, sb: o.sb - 1, t: nowMs() / 1000}}; };
RIDE.done = () => { if (!RIDE.on || RIDE.over) return; RIDE.over = true; rideEnd(); C.on = false; $('aion').textContent = 'Start'; $('aion').classList.remove('stop'); drawRide(); if (RIDE.bad && window.slog) slog(`Ride: ${RIDE.bad} pictures without readable sticks`, 'warn'); };
RIDE.close = () => { if (RIDE.v) { RIDE.v.pause(); URL.revokeObjectURL(RIDE.v.src); RIDE.v = null; } if (!RIDE.on) return; RIDE.on = RIDE.over = false; const w = RIDE.was; if (w) { $('profsel').value = w.prof; $('profsel').onchange(); Object.assign(CAM, w.cam); $('aigsize').value = w.size; $('aigsize').dispatchEvent(new Event('input')); } setOn(false); };
$('arrec').onclick = () => RIDE.rec ? RIDE.end() : RIDE.start(); $('aropen').onchange = async () => { const f = $('aropen').files[0]; $('aropen').value = ''; if (!f) return; try { await RIDE.open(f); } catch (e) { RIDE.close(); say('arsay', 'Could not open it: ' + e.message); } };

// ---- what stands between the AI and the quad: the first open point is the next thing to do
function points(d) {
  if (riding()) return ridePoints(d); const br = C.bridge || (d && d.ai_bridge), rad = radio(), send = $('aisend').checked, vid = (playing() || $('vidcard').classList.contains('on') && $('vid').videoWidth > 0), sb = rad ? d && d.sticks && d.sticks.sb === 1 : br && (br.sb ?? br.active), blocked = br && br.blocked || [];
  const nm = {ail: 'roll', ele: 'pitch', rud: 'yaw', thr: 'throttle'};
  const no = send ? barred() : '', wait = no && !C.on && mode() !== 'policy' && !no.startsWith('first the radio'), nosb = playing() && !GAME.hasSB;                        // keyboard or a gamepad: there is no SB, a button and key B do it
  return [
    ['Picture', vid && !C.frozen, C.frozen ? 'stands still: game paused or minimised' : vid ? (playing() ? 'built-in simulator' : `${$('vid').videoWidth} × ${$('vid').videoHeight}`) : 'play here, or show a game or camera', !vid && 'vgame', 'Play'],
    holding() ? ['Place', !C.on ? null : !HL.why && !!(C.last && C.last.found), C.on ? C.state : 'remembered when you press Start, and again when you hand over', false] :
    ['Target', C.landing ? true : C.on ? !!(C.last && C.last.found) || C.phase === 'pass' : known() ? true : mode() === 'object' ? !!T.tpl : !!C.hsv, C.on ? C.state : known() ? 'the track is known' : C.hsv ? 'chosen' : WHO.left && chasing() ? 'a person was in the box, so it stopped: it does not follow people. Choose again when nobody is near' : mode() === 'object' ? 'draw a box around it' : 'let the page find the gate, or pick its colour', vid && !C.hsv && (mode() === 'object' ? 'aipick' : 'aifind'), mode() === 'object' ? 'Mark object' : 'Find gate'],
    ['AI running', C.on, C.on ? `${C.fps.toFixed(0)} looks per second` : 'press Start', false],
    ['Steering', no ? (wait ? null : false) : send, no ? (wait ? `first it looks whether a person is in the ${mode() === 'gate' ? 'picture' : 'box'}` : no) : send ? (rad ? 'through the radio' : $('aithr').checked && !(holding() && !showing()) ? 'all sticks, simulator' : 'throttle stays with you') : 'only showing what it would do', !send ? 'aisend' : no.startsWith('first the radio') && 'aibench', !send ? 'Turn on' : 'Test'],
    ['Connection', rad || !!(br && (br.ready ?? true)), rad ? 'radio on USB' : br ? (br.ready === false ? br.why || 'vJoy is not open: see the black window' : playing() ? 'built-in simulator' : 'vJoy bridge') : SERVED ? 'no bridge: start with --vjoy ("Liftoff AI" on the desktop)' : 'open the page from live_telemetry.py, or connect the radio', false],
    [playing() && ANG.state === 'acro' ? 'Acro mode' : 'Angle mode', playing() && ANG.state === 'acro' ? true : ANG.state === 'acro' ? false : ANG.state === 'angle' ? true : null, playing() && ANG.state === 'acro' ? 'the AI levels by itself' : ANG.state === 'acro' ? 'the quad stays tilted: switch it to Angle in the game (Liftoff: key A, LEVEL)' : ANG.state === 'angle' ? 'levels itself' : 'not checked yet: let go of the sticks for 3 s', false],
    [nosb ? 'AI may fly' : 'SB down', !!sb, sb ? (nosb ? 'yes; key B takes it back' : 'AI may steer') : nosb ? 'press B, or' : playing() ? 'flip SB down, or press B' : 'flip SB down to hand over', nosb && !sb && 'ghand', 'Hand over'],
    ['Sticks', sb ? blocked.length === 0 : null, blocked.length && sb ? `you hold ${blocked.map(x => nm[x]).join(', ')}: let go` + (blocked.includes('thr') ? ', then SB up and down' : '') : 'centred', false],
  ];
}
const chain = $('aichain'), rows = [];
function drawChain(d) {
  const P = points(d), open = P.findIndex(p => p[1] === false);
  P.forEach(([name, ok, text, act, label], i) => {
    let r = rows[i]; if (!r) { const li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span'), a = document.createElement('button'); li.append(b, s, a); chain.append(li); r = rows[i] = {li, b, s, a, k: ''}; a.onclick = () => { const e = $(r.act); if (e) e.click(); }; }
    const cls = ok === true ? 'yes' : ok === null ? 'open' : i === open ? 'now' : 'no', k = cls + name + text + act; if (r.k === k) return; r.k = k; r.b.textContent = name; r.li.title = text; r.li.className = cls; r.s.textContent = text; r.act = act; r.a.hidden = !act; r.a.textContent = label || '';
  });
  for (const r of rows.slice(P.length)) r.li.hidden = true; for (const r of rows.slice(0, P.length)) r.li.hidden = false;
  const fly = open < 0 && C.on, head = riding() ? (C.on ? (open < 0 ? 'Riding along' : 'Next: ' + P[open][5]) : open < 0 ? 'Ready' : 'Next: ' + P[open][5]) : fly ? (C.landed ? 'Landed' : C.landing ? 'Landing' : C.phase === 'search' ? 'Looking for the next gate' : C.phase === 'pass' ? 'Through the gate' : holding() ? 'Holding the position' : $('aithr').checked && simLink() ? 'The AI is flying' : 'The AI is steering') : !C.on && P[0][1] && P[1][1] ? 'Ready' : open < 0 ? 'Ready' : `Next: ${P[open][0] === 'AI running' ? 'press Start' : P[open][0] === 'SB down' ? 'flip SB down' : P[open][0] === 'AI may fly' ? 'hand over to the AI' : P[open][0] === 'Steering' ? ($('aisend').checked ? (mode() === 'policy' ? 'it only shows what it would do' : BENCH.passed() ? 'check for people' : 'test the radio') : 'turn on steering') : P[open][0] === 'Place' ? (HL.why ? 'SB back and on again' : 'show it more of the room') : P[open][0] === 'Target' ? (C.on ? 'get the target into view' : 'choose a target') : {Picture: P[open][3] ? 'choose a picture' : 'bring the picture back', Connection: 'connect to the quad', 'Angle mode': 'switch to Angle', Sticks: 'let go of the sticks'}[P[open][0]]}`;
  say('aihead', head); $('ailand').hidden = !(C.on && inSim()) || riding(); say('ailand', C.landing ? 'Fly on' : 'Land'); $('aicard').classList.toggle('flying', fly);
}

// ---- drawing -----------------------------------------------------------------------------------------------------------
function fit(c) {                                               // canvas at screen size; resized only when needed (resizing is the slow part)
  const W = c.clientWidth, H = c.clientHeight, q = window.devicePixelRatio || 1; if (!W) return null; const w = Math.round(W * q), h = Math.round(H * q);
  if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const g = c.getContext('2d'); g.setTransform(q, 0, 0, q, 0, 0); g.clearRect(0, 0, W, H); return g; }
window.fitCanvas = fit;
const bar = (id, v, a = 100) => { const e = $(id), k = v == null ? '0' : Math.round(v); if (e._v === k) return; e._v = k; if (v == null) { e.style.width = '0'; return; } const p = Math.max(-100, Math.min(100, v / a * 100)); e.style.left = (p >= 0 ? 50 : 50 + p / 2) + '%'; e.style.width = Math.abs(p) / 2 + '%'; };
// the small picture: what the AI works with right now. It runs in every mode, and goes on while the AI is off, so you can see what it would see
const SEE = {t: 0}, TEXT = {gate: 'Magenta: what counts as gate', watch: 'Magenta: what counts as gate', policy: 'What the network gets. Magenta: gate', marker: 'Magenta: what counts as marker', object: 'Magenta box: the object it follows', hold: 'Magenta: the spots it holds on to', line: 'Its map, not the picture. Magenta: next opening'};
const looked = () => $('aimask').clientWidth > 0 && !document.hidden || !!(window.CLIP && CLIP.on);
function sees(f, r) {
  if (!looked()) return; SEE.t = performance.now(); const m = mode(), c = $('aimask'), w = f.w, h = f.h; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
  const g = c.getContext('2d'), im = g.createImageData(w, h), o = new Uint32Array(im.data.buffer), raw = m === 'object' || m === 'hold';
  if (r.mask) for (let y = 0, i = 0; y < h; y++) { const k = (y * 48 / h | 0) * 64; for (let x = 0; x < w; x++, i++) o[i] = r.mask[k + (x * 64 / w | 0)] ? 0xFFF05CFF : 0xFF1C1816; }          // the 64 x 48 points of the network
  else for (let i = 0; i < o.length; i++) o[i] = raw ? f.p32[i] : !r.plain && hits(f, i) ? 0xFFF05CFF : 0xFF000000 | ((f.p32[i] >> 2) & 0x3F3F3F);
  g.putImageData(im, 0, 0); g.fillStyle = g.strokeStyle = '#ff5cf0'; if (r.hold && HL.spots) for (const [x, y] of HL.spots) g.fillRect(x * w - 1, y * h - 1, 2, 2);
  if (r.object && r.found) { const [x0, y0, x1, y1] = r.box; g.strokeRect(x0 * w, y0 * h, (x1 - x0) * w, (y1 - y0) * h); }
  if (OWN.on && C.on) { g.strokeStyle = '#4fe3ff'; g.lineWidth = 1; for (const Q of OWN.frames()) for (const l of Q) { g.beginPath(); l.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x * w, y * h)); g.closePath(); g.stroke(); } }
  say('aiseet', OWN.on && C.on ? own() : r.text || TEXT[m]); corner(); }
// how far off its own place may be (cm), seen from the gate it flies to
const placeCm = () => { const q = MG.target && OWN.gates.find(q => q.id === MG.target.id) || (OWN.only && OWN.gates.find(q => q.n > 10)); return q ? OWN.apart(q) * 200 / (C.U || 1) : 1e9; };
const own = () => { const cm = placeCm(); return 'Blue: gates it knows. ' + (cm < 100 * Math.max(1, 3 / (C.U || 1)) ? `Place ± ${Math.max(5, Math.round(cm / 5) * 5)} cm` : 'Place unsure, show it a gate'); };
// full screen: the same picture in the corner, until it is clicked away
function corner() { const c = $('aimask'), p = $('aipip'); if (!p.clientWidth) return; if (p.width !== c.width || p.height !== c.height) { p.width = c.width; p.height = c.height; } p.getContext('2d').drawImage(c, 0, 0); }
$('aipip').onclick = () => { $('aipip').hidden = true; }; $('gfull').addEventListener('click', () => { $('aipip').hidden = false; });
// the AI is off, or flies by its map: about 10 pictures a second
function peek() {
  if (performance.now() - SEE.t < 90 || !looked()) return; const m = mode(), c = $('aimask');
  if (known() && onLine()) { SEE.t = performance.now(); GAME.sketch(c); say('aiseet', TEXT.line); corner(); return; }
  const f = grab(); if (!f) { SEE.t = performance.now(); c.getContext('2d').clearRect(0, 0, c.width, c.height); say('aiseet', 'No picture yet'); return; }
  const gate = m === 'gate' || m === 'policy' || m === 'watch', own = C.hsv && !C.hsv.eye, q = !gate && m !== 'marker' ? null : own ? [C.hsv, C.sk] : gate && playing() ? tint(GAME.tint()) : null; if (q) setLut(q[0], +$('aitol').value, q[1]);
  sees(f, {plain: !q, text: q ? (gate ? TEXT.gate : TEXT.marker) : gate ? (C.hsv ? 'Press Start: it finds gates of any colour' : 'No gate colour yet: press Find gate') : m === 'marker' ? 'No colour yet: press Pick colour' : m === 'object' ? (T.tpl ? 'Object marked: press Start' : 'Nothing marked yet: press Mark object') : m === 'hold' ? 'Magenta spots appear once it runs' : 'Only for the pipe tracks'}); }
let lastDraw = 0;
function draw(d, st) {
  const o = C.out, now = performance.now();
  if (now - lastDraw > 90) {                                    // the panel: 10 times a second is plenty to read
    lastDraw = now; drawChain(d); if (riding()) drawRide(); if (!st) st = d && d.sticks && (nowMs() / 1000 - d.sticks.t) < 2 ? d.sticks : null;
    const far = playing() && GAME.most() === 60 ? 70 : 40; for (const [n, key, pos, neg] of [['ail', 'ail', 'R', 'L'], ['ele', 'ele', 'fwd', 'back'], ['yaw', 'rud', 'R', 'L']]) { bar('ai_' + n, o && o[key], far); bar('pl_' + n, st && st[key], far); say(`ai_${n}v`, o ? (o[key] ? `${o[key] > 0 ? pos : neg} ${Math.abs(o[key])} %` : '0') : '–'); }
    const tp = v => v == null ? null : (v + 100) / 2; $('ai_thr').style.width = (tp(o && o.thr) ?? 0) + '%'; $('pl_thr').style.width = (tp(st && st.thr) ?? 0) + '%'; say('ai_thrv', o && o.thr != null ? Math.round(tp(o.thr)) + ' %' : 'yours');
    say('aistate', C.pick ? (mode() === 'object' ? 'draw a box around the object in the picture' : 'click the colour in the picture') : C.state);
    say('aiagree', C.agree.length >= 10 ? `${Math.round(C.agree.reduce((a, b) => a + b, 0) / C.agree.length * 100)} % of ${C.agree.length} moments` : '–');
    say('aifps', (C.on ? `${C.fps.toFixed(0)} looks/s, ${(C.ms + (mode() === 'policy' ? POL.ms : 0)).toFixed(1)} ms each` : '–') + (typeof FAST !== 'undefined' && FAST.hz ? `, telemetry ${FAST.hz.toFixed(0)}/s` : '')); say('aigates', String(C.gates)); { const q = OWN.on && OWN.camera(); $('aicamL').hidden = !q; if (q) say('aicam', `tilt ${q.tilt.toFixed(0)}°, ${q.fov.toFixed(0)}° wide, bends lines ${q.sure < 0.1 ? Math.max(0, Math.round(q.bend * 100)) + ' %' : '…'}`); } say('ailag', holding() && HL.late ? Math.round(HL.late * 1000) + ' ms, seen in the picture' : d && d.stick_lag ? d.stick_lag + ' ms' : '–'); if (holding()) { const [x, z, y] = HL.off, u = v => Math.round(Math.abs(v) * 100); say('ahoffv', C.on && C.last && C.last.found ? `${u(x)} cm ${x < 0 ? 'left' : 'right'}, ${u(z)} cm ${z < 0 ? 'back' : 'forward'}, ${u(y)} cm ${y < 0 ? 'low' : 'high'}` : '–'); }
    say('aibridge', !$('aisend').checked ? 'off' : C.reply === 'radio' ? 'to the radio (steers with SB down)' : C.reply === 'ok' && C.bridge ? (C.bridge.active ? `roll ${C.bridge.ail || 0}, pitch ${C.bridge.ele}, yaw ${C.bridge.rud} %` + (C.bridge.thr != null ? `, throttle ${Math.round(tp(C.bridge.thr))} %` : '') : `waiting: ${C.bridge.why}`) : C.reply || '–');
  }
  if (drag) return; const c = $('aiov'), show = C.on && C.last; if (!show && !c._drawn) return; const g = fit(c); if (!g) return; c._drawn = !!show; if (!show) return;
  const r = rect($('vid'), c.clientWidth, c.clientHeight); overlay(g, r.ox, r.oy, r.pw, r.ph, Math.max(0.7, r.pw / 900));
}
// target brackets, line to the next gate, wanted steering; shared with the HUD
function overlay(g, ox, oy, pw, ph, sc) {
  const L = C.last, o = C.out, mx = ox + pw / 2, my = oy + ph / 2, X = v => ox + v * pw, Y = v => oy + v * ph, AI = '#ff5cf0';
  const brackets = ([a, b, c, d], col, lw) => { const x0 = X(a), y0 = Y(b), x1 = X(c), y1 = Y(d), k = Math.min(22 * sc, (x1 - x0) / 3, (y1 - y0) / 3);
    const path = () => { g.beginPath(); for (const [x, y, sx, sy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x1, y1, -1, -1], [x0, y1, 1, -1]]) { g.moveTo(x + sx * k, y); g.lineTo(x, y); g.lineTo(x, y + sy * k); } g.stroke(); };
    g.strokeStyle = '#000a'; g.lineWidth = lw + 2.5 * sc; path(); g.strokeStyle = col; g.lineWidth = lw; path(); };
  g.save(); g.lineCap = 'round'; g.lineJoin = 'round'; g.font = `600 ${Math.round(14 * sc)}px Bahnschrift,"DIN Alternate","Segoe UI",sans-serif`; g.textAlign = 'center';
  const text = (t, x, y, col) => { g.strokeStyle = '#000b'; g.lineWidth = 4 * sc; g.strokeText(t, x, y); g.fillStyle = col; g.fillText(t, x, y); };
  if ((L.found || L.coast) && C.phase !== 'pass' && !L.policy && L.box) {
    if (C.next) brackets(C.next.box, '#ffffff99', 1.5 * sc); brackets(L.box, AI, 3 * sc);
    if (L.blobs) for (const [x, y] of L.blobs) { g.fillStyle = AI; g.beginPath(); g.arc(X(x), Y(y), 4 * sc, 0, 7); g.fill(); }
    const tx = X((L.nx + 1) / 2), ty = Y((L.ny + 1) / 2); g.fillStyle = AI; g.beginPath(); g.arc(tx, ty, 3.5 * sc, 0, 7); g.fill();
  }
  if (L.hold && L.found && HL.box) {                            // the middle of the remembered picture: a cross that should lie on the centre
    const x = X(HL.box[0]), y = Y(HL.box[1]), k = 13 * sc; for (const [c, w] of [['#000a', 5], [HL.act ? AI : '#fff', 2.5]]) { g.strokeStyle = c; g.lineWidth = w * sc; g.beginPath(); g.moveTo(x - k, y); g.lineTo(x + k, y); g.moveTo(x, y - k); g.lineTo(x, y + k); g.stroke(); } }
  if (o) {                                                      // wanted sticks as an arrow from the centre: sideways = roll + yaw, up = forward
    const zoom = L.hold ? 65 : 260, dx = (o.rud + (o.ail || 0)) * pw / zoom, dy = -o.ele * pw / zoom, n = Math.hypot(dx, dy); g.strokeStyle = AI; g.lineWidth = 3 * sc; g.beginPath(); g.arc(mx, my, 5 * sc, 0, 7); g.stroke();
    if (n > 8 * sc) { const a = Math.atan2(dy, dx), ex = mx + dx, ey = my + dy; g.beginPath(); g.moveTo(mx + Math.cos(a) * 9 * sc, my + Math.sin(a) * 9 * sc); g.lineTo(ex, ey); for (const s of [2.6, -2.6]) { g.moveTo(ex, ey); g.lineTo(ex + Math.cos(a + s) * 10 * sc, ey + Math.sin(a + s) * 10 * sc); } g.stroke(); }
  }
  text(C.state, mx, oy + ph - 16 * sc, L.found || C.phase === 'pass' || C.landing ? (HL.why && holding() ? '#ffb340' : '#fff') : '#ffb340');
  g.restore();
}
C.hud = (g, ox, oy, pw, ph, sc) => { if (!C.on || !C.last) return; overlay(g, ox, oy, pw, ph, sc); const c = $('aimask'), h = 90 * sc, w = h * c.width / c.height; if (ph < 400 * sc) return; g.save(); g.shadowBlur = 0; g.imageSmoothingEnabled = false; g.drawImage(c, ox + 18 * sc, oy + ph - 66 * sc - h, w, h); g.strokeStyle = '#5b6a70'; g.lineWidth = 1; g.strokeRect(ox + 18 * sc, oy + ph - 66 * sc - h, w, h); g.restore(); };      // with the small picture, where there is room

// ---- commands from an LLM through live_telemetry.py (/api/copilot), status back. Mode and target only; "Steer for real" and SB stay the pilot's.
let cmdDone = 0, lastStatus = 0;
function applyCmd(c) {
  if (c.mode) { $('aimode').value = c.mode; $('aimode').onchange(); }
  if (c.hue != null) { C.hsv = [((+c.hue % 360) + 360) % 360, 0.7, 0.85]; C.sk = 0.45; WHO.ok = false; $('aion').disabled = false; }
  if (c.box) {
    const f = grab(160); if (!f) { C.state = 'LLM target: no picture'; return; }
    $('aimode').value = 'object'; $('aimode').onchange(); const [x0, y0, x1, y1] = c.box.map(Number);
    trackStart(f, x0 * f.w, y0 * f.h, (x1 - x0) * f.w, (y1 - y0) * f.h); C.hsv = [0, 1, 1]; C.ref = (x1 - x0) * (y1 - y0); $('aion').disabled = false; WHO.left = false; WHO.fresh([x0, y0, x1, y1]);
  }
  if (c.action === 'start') setOn(true); else if (c.action === 'stop') setOn(false);
  if (window.slog) slog(`AI: command from the API (${JSON.stringify(c)})`);
}
setInterval(() => {
  const d = window.GSX && GSX.d; if (d && d.ai_bridge && !pending) C.bridge = d.ai_bridge;
  if (d && d.copilot_cmd && d.copilot_cmd.id > cmdDone) { cmdDone = d.copilot_cmd.id; applyCmd(d.copilot_cmd); }
  if (SERVED && Date.now() - lastStatus > 1000) {
    lastStatus = Date.now(); const L = C.last;
    fetch('/api/copilot-status', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({
      mode: mode(), on: C.on, state: C.state, phase: C.phase, gates: C.gates, steering_out: $('aisend').checked, out: C.out,
      found: !!(L && L.found), box: L && L.found && L.box || null, fps: +C.fps.toFixed(1)})}).catch(() => {});
  }
}, 200);
// ---- clock: every new video frame, at most ≈ 40 per second. A timer in a worker takes over when the browser holds frames back
// (page hidden behind the game window: normal timers would drop to one per second and the AI would let go of the sticks)
let lastStep = 0, chained = false;
const runStep = gap => { const t = clk(); if (Math.abs(t - lastStep) >= gap) { lastStep = t; step(); } };
const armFrame = () => { const v = $('vid'); if (!chained && !RIDE.on && v.requestVideoFrameCallback && v.srcObject) { chained = true; v.requestVideoFrameCallback(() => { chained = false; RATE.hit('pic'); if (!RIDE.on) runStep(22); armFrame(); }); } };
const beat = () => { if (RIDE.on) return; runStep(60); armFrame(); };
try { const w = new Worker(URL.createObjectURL(new Blob(['setInterval(() => postMessage(0), 33)'], {type: 'text/javascript'}))); w.onmessage = beat; w.onerror = () => setInterval(beat, 33); } catch (e) { setInterval(beat, 33); }
labels();
})();
