// ---- hold position: how far has the picture moved since the place was remembered, and which tilt brings the quad back
// Seeing: the remembered picture is laid over the new one until it fits (shift, closer or further, roll, pitch). Decides on about 1500 spots with
// an edge; spots that do not fit (screen texts, somebody walking by, noise) count less. Distances come out as a share of the distance to what the camera sees.
// Deciding: one observer per axis (place, speed, steady push such as a trim error or a draught). The picture is old and the last sticks are still on their
// way, so those are flown ahead before it decides. No page elements in here, so it can be tested alone.
const HOLD = window.HOLD = (() => {
const cl = (v, a) => Math.max(-a, Math.min(a, v)), RAD = Math.PI / 180;
// ---- pictures: grey, half and quarter size, a little blur against the noise of analog video
function half(g, w, h) { const W = w >> 1, H = h >> 1, o = new Float32Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = 2 * y * w + 2 * x; o[y * W + x] = (g[i] + g[i + 1] + g[i + w] + g[i + w + 1]) / 4; } return {g: o, w: W, h: H}; }
function soft(m) { const {g, w, h} = m, a = new Float32Array(g.length), o = new Float32Array(g.length);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; a[i] = (g[x ? i - 1 : i] + 2 * g[i] + g[x < w - 1 ? i + 1 : i]) / 4; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; o[i] = (a[y ? i - w : i] + 2 * a[i] + a[y < h - 1 ? i + w : i]) / 4; } return {g: o, w, h}; }
function picture(px, w, h) { const g = new Float32Array(w * h); for (let i = 0, j = 0; i < g.length; i++, j += 4) g[i] = 0.299 * px[j] + 0.587 * px[j + 1] + 0.114 * px[j + 2]; const a = soft(half(g, w, h)), b = soft(half(a.g, a.w, a.h)); a.no = texts(g, w, h, a.w, a.h); b.no = new Uint8Array(b.w * b.h); for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) { const i = 2 * y * a.w + 2 * x; b.no[y * b.w + x] = a.no[i] | a.no[i + 1] | a.no[i + a.w] | a.no[i + a.w + 1]; } return [b, a]; }      // [small, middle]
// screen texts (white with a black rim) never move with the room: such spots are not remembered, otherwise a dark room looks as if the quad stood still
function texts(g, w, h, W, H) { const o = new Uint8Array(W * H), d = []; for (let i = w * 9 + 5; i < w * (h - 2); i += 97) d.push(Math.abs(g[i - w] - 2 * g[i] + g[i + w])); d.sort((a, b) => a - b); const most = 110 + 3.5 * d[d.length >> 1] / 1.65;          // noise measured across the lines
  for (let y = 1; y < H - 2; y++) for (let x = 1; x < W - 2; x++) { let lo = 999, hi = -1; for (let b = -1; b < 3; b++) for (let a = -1; a < 3; a++) { const v = g[(2 * y + b) * w + 2 * x + a]; if (v < lo) lo = v; if (v > hi) hi = v; }
    if (hi - lo > most) for (let b = Math.max(0, y - 3); b < Math.min(H, y + 4); b++) for (let a = Math.max(0, x - 3); a < Math.min(W, x + 4); a++) o[b * W + a] = 1; } return o; }
// ---- camera: pixel <-> direction. A simulator draws straight lines straight, a real wide lens bends them (angle in proportion to the distance from the middle)
function lens(cam, w, h) { const a = cam.fov / 2 * RAD, f = cam.fish ? w / 2 / a : w / 2 / Math.tan(a), cx = (w - 1) / 2, cy = (h - 1) / 2;
  return {ray(x, y, o) { const u = (x - cx) / f, v = (y - cy) / f; if (!cam.fish) { o[0] = u; o[1] = v; o[2] = 1; return; } const r = Math.hypot(u, v) || 1e-9, s = Math.sin(r) / r; o[0] = u * s; o[1] = v * s; o[2] = Math.cos(r); },
    px(P, o) { if (!cam.fish) { const z = P[2] > 0.05 ? P[2] : 0.05; o[0] = cx + f * P[0] / z; o[1] = cy + f * P[1] / z; return; } const r = Math.hypot(P[0], P[1]) || 1e-9, k = f * Math.atan2(r, P[2]) / r; o[0] = cx + P[0] * k; o[1] = cy + P[1] * k; }}; }
// q = [right, up, forward (shares of the distance), roll, pitch (radians; right side down, nose up)]: where a remembered direction shows up now
function mover(q, tilt) { const st = Math.sin(tilt), ct = Math.cos(tilt), sr = Math.sin(q[3]), cr = Math.cos(q[3]), sp = Math.sin(q[4]), cp = Math.cos(q[4]);
  return (d, o) => { const f = d[2] * ct + d[1] * st, k = f > 0.2 ? 1 / f : 5;                    // everything is taken for a wall in front of the quad
    const x = d[0] * k - q[0], y = (d[2] * st - d[1] * ct) * k - q[1], z = f * k - q[2];           // level axes: right, up, forward
    const z1 = z * cp + y * sp, y1 = y * cp - z * sp, x2 = x * cr - y1 * sr, y2 = y1 * cr + x * sr; o[0] = x2; o[1] = z1 * st - y2 * ct; o[2] = z1 * ct + y2 * st; }; }
// ---- remember a picture: in every little field the spots with the strongest edges
function remember(pic, cam) {
  const lev = pic.map((m, l) => { const {g, w, h, no} = m, L = lens(cam, w, h), cell = 5, pts = [];
    for (let y0 = 3; y0 + cell < h - 3; y0 += cell) for (let x0 = 3; x0 + cell < w - 3; x0 += cell) { const c = [];
      for (let y = y0; y < y0 + cell; y++) for (let x = x0; x < x0 + cell; x++) { const i = y * w + x; if (no[i]) continue; const gx = (g[i + 1] - g[i - 1]) / 2, gy = (g[i + w] - g[i - w]) / 2; c.push([gx * gx + gy * gy, x, y, g[i], gx, gy]); }
      c.sort((a, b) => b[0] - a[0]); for (const p of c.slice(0, l ? 2 : 4)) if (p[0] > 1.5) pts.push(p); }
    const n = pts.length, o = {n, w, h, L, T: new Float32Array(n), gx: new Float32Array(n), gy: new Float32Array(n), d: new Float32Array(3 * n)}, r = [0, 0, 0];
    pts.forEach((p, i) => { o.T[i] = p[3]; o.gx[i] = p[4]; o.gy[i] = p[5]; L.ray(p[1], p[2], r); o.d.set(r, 3 * i); }); return o; });
  return {lev, tilt: cam.tilt * RAD, n: lev[1].n}; }
function solve(A, b, n) { for (let i = 0; i < n; i++) { let p = i; for (let j = i + 1; j < n; j++) if (Math.abs(A[j][i]) > Math.abs(A[p][i])) p = j; [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]]; if (Math.abs(A[i][i]) < 1e-12) return null;
  for (let j = i + 1; j < n; j++) { const f = A[j][i] / A[i][i]; for (let k = i; k < n; k++) A[j][k] -= f * A[i][k]; b[j] -= f * b[i]; } } for (let i = n - 1; i >= 0; i--) { for (let k = i + 1; k < n; k++) b[i] -= A[i][k] * b[k]; b[i] /= A[i][i]; } return b; }
// ---- lay the remembered picture over the new one, starting from q0. want, wide: what the pitch should be and how sure that is
const EPS = [0.004, 0.004, 0.004, 0.004, 0.004];
function match(key, pic, q0, want = 0, wide = 0.05) {
  let q = q0.slice(), out = null; const p = [0, 0], P = [0, 0, 0], d = [0, 0, 0];
  for (let l = 0; l < 2; l++) { const K = key.lev[l], m = pic[l], {n, w, h} = K; if (n < 60) return null; const I = new Float32Array(n), J = new Float32Array(5 * n), ok = new Uint8Array(n), R = new Float32Array(n);
    for (let it = 0; it < (l ? 4 : 7); it++) {
      const M = [mover(q, key.tilt)]; for (let k = 0; k < 5; k++) { const e = q.slice(); e[k] += EPS[k]; M.push(mover(e, key.tilt)); }
      let sI = 0, sT = 0, c = 0; const g = m.g;
      for (let i = 0; i < n; i++) { d[0] = K.d[3 * i]; d[1] = K.d[3 * i + 1]; d[2] = K.d[3 * i + 2]; M[0](d, P); K.L.px(P, p); const x = p[0], y = p[1]; ok[i] = 0; if (!(x > 1.5 && y > 1.5 && x < w - 3 && y < h - 3)) continue; ok[i] = 1; c++;
        const xi = x | 0, yi = y | 0, a = x - xi, b = y - yi, j = yi * w + xi, at = s => (g[s] * (1 - a) + g[s + 1] * a) * (1 - b) + (g[s + w] * (1 - a) + g[s + w + 1] * a) * b;
        const gx = ((at(j + 1) - at(j - 1)) / 2 + K.gx[i]) / 2, gy = ((at(j + w) - at(j - w)) / 2 + K.gy[i]) / 2; I[i] = at(j); sI += I[i]; sT += K.T[i];
        for (let k = 0; k < 5; k++) { M[k + 1](d, P); K.L.px(P, p); J[5 * i + k] = (gx * (p[0] - x) + gy * (p[1] - y)) / EPS[k]; } }
      if (c < n * 0.35 || c < 50) return null; const mI = sI / c, mT = sT / c; let vI = 0, vT = 0, cv = 0; for (let i = 0; i < n; i++) if (ok[i]) { const a = I[i] - mI, b = K.T[i] - mT; vI += a * a; vT += b * b; cv += a * b; }
      const gain = cl(Math.sqrt(vT / (vI || 1)), 3), abs = []; for (let i = 0; i < n; i++) if (ok[i]) { R[i] = (I[i] - mI) * gain + mT - K.T[i]; if (i % 3 === 0) abs.push(Math.abs(R[i])); }
      abs.sort((a, b) => a - b); const s = Math.max(1, 1.48 * abs[abs.length >> 1]), A = Array.from({length: 5}, () => new Float64Array(5)), B = new Float64Array(5); let ws = 0, wI = 0, wT = 0, wII = 0, wTT = 0, wIT = 0;
      for (let i = 0; i < n; i++) { if (!ok[i]) continue; const e = R[i] / (4.2 * s); if (Math.abs(e) >= 1) continue; const W = (1 - e * e) ** 2; ws += W; const u = I[i] - mI, t = K.T[i] - mT; wI += W * u; wT += W * t; wII += W * u * u; wTT += W * t * t; wIT += W * u * t; for (let a = 0; a < 5; a++) { const ja = J[5 * i + a] * gain; B[a] -= W * ja * R[i]; for (let b = a; b < 5; b++) A[a][b] += W * ja * J[5 * i + b] * gain; } }
      for (let a = 0; a < 5; a++) for (let b = 0; b < a; b++) A[a][b] = A[b][a];
      const soft = s * s * 12, pw = soft / (wide * wide); A[4][4] += pw; B[4] += pw * (want - q[4]); for (let a = 0; a < 4; a++) A[a][a] += soft / 4;           // the pitch is hard to tell from going up or down: what the sticks say helps
      const sx = [A[0][0], A[1][1], A[2][2]], dq = solve(A.map(r => [...r]), [...B], 5); if (!dq) return null; let big = 0; for (let k = 0; k < 5; k++) { dq[k] = cl(dq[k], 0.25); q[k] += dq[k]; big = Math.max(big, Math.abs(dq[k])); }
      const fit = (wIT - wI * wT / ws) / Math.sqrt(Math.max(1e-9, (wII - wI * wI / ws) * (wTT - wT * wT / ws))); out = {q, fit, share: ws / n, noise: s, sure: Math.sqrt(sx[0]) / s}; if (Math.hypot(q[0], q[1], q[2]) > 1.2 || Math.abs(q[3]) > 0.9) return null; if (big < 3e-4) break; } }
  return out; }
// ---- one axis: place p, speed v, steady push b, all as shares of the distance; tilt a (radians) follows the stick a moment later
const PULL = 4.5, TAU = 0.12, DRAG = 0.5;                             // how fast the observer believes the picture (1/s), how fast the quad tilts (s), air drag (1/s)
const axis = () => ({p: 0, v: 0, b: 0, a: 0});
function fly(x, cmd, dt, k) { x.a += (cmd - x.a) * (1 - Math.exp(-dt / TAU)); const acc = k * Math.tan(x.a) - DRAG * x.v + x.b; x.p += x.v * dt + acc * dt * dt / 2; x.v += acc * dt; }
function believe(x, p, dt) { const e = p - x.p, d = Math.min(dt, 0.1); x.p += Math.min(0.6, 3 * PULL * d) * e; x.v += 3 * PULL * PULL * d * e; x.b = cl(x.b + PULL * PULL * PULL * d * e, 1.5); }
// ---- the pilot of this mode. look() once per picture; stick = what the quad is told right now in % (AI and pilot), deg = tilt at 100 %
function make() {
  const H = {key: null, on: false, state: 'off', X: axis(), Z: axis(), out: {ail: 0, ele: 0}, q: null, aim: [0, 0], stopping: 0, fit: 0, lost: 0};       // stopping: seconds since it was taken over, 0 once it stands
  let base = null, org = [0, 0, 0, 0, 0], sent = [], tl = 0, guess = null; const seen = [];
  H.here = () => { H.key = null; H.lost = 0; guess = null; seen.length = 0; for (const a of [H.X, H.Z]) a.p = 0; };       // remember this place from the next picture on
  H.reset = () => { H.here(); H.X = axis(); H.Z = axis(); sent = []; tl = 0; H.out = {ail: 0, ele: 0}; };
  H.told = (t, ail, ele) => { sent.push([t, ail, ele]); if (sent.length > 900) sent.shift(); };
  const at = (t, i) => { let v = 0; for (let k = sent.length - 1; k >= 0; k--) if (sent[k][0] <= t) return sent[k][i]; return v; };
  H.look = (pic, t, cam, o) => {                                    // o: late (s, from the stick to the picture of it), dist (m), deg, max (deg), strength (1 = normal)
    const dt = cl(tl ? t - tl : 0.033, 0.3), k = 9.81 / o.dist, r = o.deg / 100 * RAD; tl = t;
    if (!H.key) { const K = remember(pic, cam); H.n = K.n; if (K.n < 260) { H.state = 'blind'; H.out = {ail: 0, ele: 0}; return H; } H.key = base = K; org = [0, 0, 0, 0, 0]; H.X.p = H.Z.p = 0; guess = [0, 0, 0, 0, 0]; H.stopping = 0.001; }
    for (let left = dt; left > 1e-4;) { const h = Math.min(left, 0.02), tt = t - o.late - left; fly(H.X, at(tt, 1) * r, h, k); fly(H.Z, at(tt, 2) * r, h, k); left -= h; }                      // up to the moment the picture shows
    const m = match(H.key, pic, guess, -H.Z.a - org[4], 0.03), okay = m && m.fit > 0.55 && m.share > 0.45; H.fit = m ? m.fit : 0;
    if (okay) { const q = m.q, s = 1 - org[2]; guess = q.slice(); H.lost = 0; H.q = [org[0] + s * q[0], org[1] + s * q[1], org[2] + s * q[2], org[3] + q[3], org[4] + q[4]]; H.m = m;
      believe(H.X, H.q[0], dt); believe(H.Z, H.q[2], dt); H.X.a += (H.q[3] - H.X.a) * 0.15;
      if (Math.hypot(q[0], q[1]) > 0.3 || Math.abs(q[2]) > 0.25 || m.share < 0.55) { const K = remember(pic, cam); if (K.n >= 260) { H.key = K; org = H.q.slice(); guess = [0, 0, 0, 0, 0]; } }       // far from the start: go on from a new picture
      else if (H.key !== base && Math.hypot(H.q[0], H.q[1], H.q[2]) < 0.12) { const g = match(base, pic, H.q, -H.Z.a, 0.03); if (g && g.fit > 0.6) { H.key = base; org = [0, 0, 0, 0, 0]; guess = g.q; } } }       // back near the start: the first picture again, so errors do not add up
    else { H.lost += dt; if (H.lost > 0.12) guess = [0, 0, 0, 0, 0]; }
    if (H.lost > 0.3) { H.state = 'lost'; H.out = {ail: 0, ele: 0}; return H; }
    // taken over while moving: stop first, the place is where it comes to rest
    if (H.stopping) { H.stopping += dt; H.aim = [H.X, H.Z].map(x => x.p + 0.3 * x.v); if (H.stopping > 4 || H.stopping > 0.7 && Math.hypot(H.X.v, H.Z.v) * o.dist < 0.25) H.stopping = 0; }
    // what is still on its way, then the tilt that brings it back
    const go = i => { const x = {...(i === 1 ? H.X : H.Z)}; for (let s = -o.late; s < 0; s += 0.02) fly(x, at(t + s, i) * r, 0.02, k); const w = 1.8 * (o.strength || 1), acc = -(w * w * (x.p - H.aim[i - 1]) + 2 * w * x.v) - x.b; return cl(Math.atan(acc / k) / RAD, o.max) / o.deg * 100; };
    H.out = {ail: go(1), ele: go(2)}; H.state = 'hold'; return H; };
  // how late does the picture follow the sticks? The roll seen in the picture is laid over the roll the sticks asked for, at every possible delay
  H.note = t => { if (H.q && !H.lost) { seen.push([t, H.q[3]]); if (seen.length > 600) seen.shift(); } };
  H.measure = deg => { if (seen.length < 200) return null; const t0 = seen[0][0], h = 0.01, n = Math.ceil((seen[seen.length - 1][0] - t0 + 0.7) / h), a = new Float32Array(n), r = deg / 100 * RAD; let x = 0; for (let i = 0; i < n; i++) { x += (at(t0 - 0.7 + i * h, 1) * r - x) * (1 - Math.exp(-h / TAU)); a[i] = x; }
    let best = null; for (let L = 0.03; L <= 0.5; L += 0.01) { let sx = 0, sy = 0, xx = 0, yy = 0, xy = 0; const m = seen.length; for (const [t, y] of seen) { const v = a[cl(Math.round((t - L - t0 + 0.7) / h), n - 1)]; sx += v; sy += y; xx += v * v; yy += y * y; xy += v * y; } const vx = xx - sx * sx / m, vy = yy - sy * sy / m; if (Math.sqrt(vx / m) < 0.6 * RAD) return null; const like = (xy - sx * sy / m) / Math.sqrt(vx * vy + 1e-12); if (!best || like > best.like) best = {s: L, like}; } return best.s > 0.045 && best.s < 0.45 ? best : null; };
  return H; }
return {picture, remember, match, lens, mover, make, cl, RAD};
})();
