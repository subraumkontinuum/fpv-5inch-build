// ---- own place from the picture: a filter for quads that send no position (the whoop has no GPS, no height sensor, and its attitude comes once a second)
// Between two pictures it flies a model of the quad with the sticks that were sent. Every picture then pulls that guess to where the edges of the gates really are.
// On the way it learns how strong the quad is, how it is trimmed, which way the air pushes, and its own camera: tilt, field of view and how much the lens bends lines. Where the gates stand is part of what it estimates: it finds them on the way, nobody tells it.
// Metres: x east, z north, y up, zero = where it took off; radians inside. No page elements in here, so it can be tested alone.
const PLACE = window.PLACE = (() => {
const RAD = Math.PI / 180, cl = (v, a) => Math.max(-a, Math.min(a, v)), hyp = Math.hypot, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), sq = v => v * v;
const X = 0, Y = 1, Z = 2, VX = 3, VY = 4, VZ = 5, RO = 6, PI = 7, YA = 8, WR = 9, WP = 10, PE = 11, PN = 12, KT = 13, TR = 14, TP = 15, WY = 16, CT = 17, CF = 18, CB = 19, N0 = 20, MOST = 26, NM = N0 + 4 * MOST, FLOOR = 0.08;
const rate = v => v * (200 + 470 * v * v) * RAD;                 // stick (-1 to 1) to turn rate, as in the quads' settings
// one short step of the model. s = state, u = sticks in shares and throttle 0 to 1, m = the quad: full, ex, idle, axial, k, q, tilt (radians at full stick), quick (1/s), lag (s), acro: a stick is a turn rate
function fly(s, u, h, m) {
  const cr = Math.cos(s[RO]), sr = Math.sin(s[RO]), cp = Math.cos(s[PI]), sp = Math.sin(s[PI]), cy = Math.cos(s[YA]), sy = Math.sin(s[YA]);
  const G = m.g || 9.81, ux = -sy * sp * cr + cy * sr, uy = cp * cr, uz = -cy * sp * cr - sy * sr, T = G * m.full * sq(u.volt / 4) * Math.pow(m.idle + (1 - m.idle) * u.thr, m.ex) * s[KT], v = hyp(s[VX], s[VY], s[VZ]), dr = m.k + m.q * v;
  const lift = T * Math.max(0, Math.min(1, 1 - (s[VX] * ux + s[VY] * uy + s[VZ] * uz) / (m.axial * Math.sqrt(Math.max(0.05, T / G))))), low = s[Y] <= FLOOR + 0.02 && lift * uy < G;
  const a = Math.min(1, h / m.lag); const acro = u.acro ?? m.acro; s[WR] += ((acro ? u.wr ?? rate(u.ail) : cl((u.ail * m.tilt + s[TR] - s[RO]) * m.quick, 8.7)) - s[WR]) * a; s[WP] += ((acro ? -(u.wp ?? rate(u.ele)) : cl((-u.ele * m.tilt + s[TP] - s[PI]) * m.quick, 8.7)) - s[WP]) * a;
  s[WY] += ((u.wy ?? rate(u.rud)) - s[WY]) * a;
  if (low) { s[RO] = s[PI] = s[WR] = s[WP] = 0; s[VX] *= 0.8; s[VZ] *= 0.8; s[VY] = 0; s[Y] = FLOOR; s[YA] += s[WY] * h; return; }
  const wp = s[WP], wy = s[WY], tp = sp / cp; s[RO] += (s[WR] + tp * (cr * wy + sr * wp)) * h; s[PI] += (cr * wp - sr * wy) * h; s[YA] += (sr * wp + cr * wy) / cp * h;        // turning while tilted moves the tilt too
  s[VX] += (ux * lift - dr * s[VX] + s[PE]) * h; s[VY] += (uy * lift - G - dr * s[VY]) * h; s[VZ] += (uz * lift - dr * s[VZ] + s[PN]) * h; s[X] += s[VX] * h; s[Y] += s[VY] * h; s[Z] += s[VZ] * h; if (s[Y] < FLOOR) { s[Y] = FLOOR; if (s[VY] < 0) s[VY] = 0; } }
// a lens that bends lines: b = 0 straight, 0.5 stereographic, 1 fisheye. The edge of the picture stays at half the field of view. k(r) says by how much a point at tangent r moves outwards or inwards
const bent = (r, b, half) => { if (r < 1e-6) r = 1e-6; const a = Math.max(0.02, 1 - b); return Math.tan(a * Math.atan(r)) / r * half / Math.tan(a * Math.atan(half)); };
const straight = (r, b, half) => { if (r < 1e-6) return 1 / bent(1e-6, b, half); const a = Math.max(0.02, 1 - b); return Math.tan(Math.min(1.5, Math.atan(r * Math.tan(a * Math.atan(half)) / half) / a)) / r; };
// the axes of the camera in the world: ahead, right, up
function eye(s, tilt) { const ct = Math.cos(tilt), st = Math.sin(tilt), cy = Math.cos(s[YA]), sy = Math.sin(s[YA]), cp = Math.cos(s[PI]), sp = Math.sin(s[PI]), cr = Math.cos(s[RO]), sr = Math.sin(s[RO]);
  const a = sy * cp, b = sp, c = cy * cp, ux = -sy * sp * cr + cy * sr, uy = cp * cr, uz = -cy * sp * cr - sy * sr; return [a * ct + ux * st, b * ct + uy * st, c * ct + uz * st, cy * cr + sy * sp * sr, -cp * sr, -sy * cr + cy * sp * sr, ux * ct - a * st, uy * ct - b * st, uz * ct - c * st]; }
// how fast each guess may go wrong by itself, per square root of a second. Lengths in a room: a third of that (small frames), pushes of the air are weaker there and change less
const DRIFT = {[X]: 0.02, [Y]: 0.02, [Z]: 0.02, [VX]: 0.35, [VY]: 0.35, [VZ]: 0.35, [RO]: 0.02, [PI]: 0.02, [YA]: 0.015, [WR]: 1.2, [WP]: 1.2, [PE]: 0.5, [PN]: 0.5, [KT]: 0.012, [TR]: 0.004, [TP]: 0.004, [WY]: 0.6, [CT]: 0.0005, [CF]: 0.0005, [CB]: 0.0005};
const START = {[X]: 0.02, [Y]: 0.01, [Z]: 0.02, [VX]: 0.02, [VY]: 0.02, [VZ]: 0.02, [RO]: 0.03, [PI]: 0.03, [YA]: 0.01, [WR]: 0.1, [WP]: 0.1, [PE]: 0.4, [PN]: 0.4, [KT]: 0.12, [TR]: 0.03, [TP]: 0.03, [WY]: 0.05, [CT]: 0.035, [CF]: 0.06};
const LONG = [X, Y, Z, VX, VY, VZ, PE, PN].map(String);                     // everything that is a length: with small gates it counts in bigger numbers

function make() {
  const F = {gates: [], on: false, t: null, now: null, craft: null, size: 2.9, open: 0.759, deep: 0.12, seen: 0, lost: 0, delay: 0.017, n: N0, unit: 1, fit: null, blind: [], ghost: null, T: {v: 2.2, many: 8, far: 18, gate: 12, open: 4}};
  let s = new Float64Array(NM), P = new Float64Array(NM * NM), told = [], seeds = [], att = null, attT = null, yaw0 = null, volt = 4, trail = [], id = 0;
  F.state = () => s; F.CAL = [CT, CF, CB]; F.lens = [0, 0.02]; F.other = () => { F.fresh = true; }; F.camera = () => F.cam ? {tilt: (F.cam.tilt + s[CT]) / RAD, fov: 2 * Math.atan(F.cam.half / (1 + s[CF])) / RAD, bend: s[CB], sure: Math.sqrt(P[CB * NM + CB])} : null; F.bend = r => (1 + s[CF]) * bent(r, s[CB], F.cam ? F.cam.half : 1.7); F.ray = (x, y) => { const c = F.cam; if (!c) return [x, y]; const q = 1 / (1 + s[CF]), k = q * straight(Math.hypot(x, y) * q, s[CB], c.half); return [x * k, y * k]; }; F.sure = i => Math.sqrt(P[i * NM + i]);
  // on the ground, or taken over in flight (air)
  F.reset = (o = {}) => { const C0 = F.cam && !F.fresh ? F.CAL.map(i => [i, s[i], Math.max((START[i] ?? F.lens[1]) / 4, 1.5 * Math.sqrt(P[i * NM + i]))]) : []; s = new Float64Array(NM); P = new Float64Array(NM * NM); told = []; seeds = []; att = attT = yaw0 = null; trail = []; F.gates = []; F.n = N0; F.t = null; F.now = null; F.lost = 0; F.seen = 0; s[Y] = FLOOR; s[KT] = 1; F.ghost = null; for (const i in START) P[i * NM + +i] = sq(START[i] * (LONG.includes(i) ? F.unit : 1)); s[CB] = F.lens[0]; P[CB * NM + CB] = sq(F.lens[1]); for (const [i, v, d] of C0) { s[i] = v; P[i * NM + i] = sq(d); } F.fresh = false;
    if (o.air) { const L = F.unit; s[Y] = (L > 1 ? 1 : 1.6) * L; P[Y * NM + Y] = sq(L > 1 ? 0.5 * L : 1); for (const i of [VX, VZ]) P[i * NM + i] = 4 * (L > 1 ? 0.25 * L * L : 1); P[VY * NM + VY] = L > 1 ? 0.25 * L * L : 1; for (const i of [RO, PI]) P[i * NM + i] = sq(0.2); } };          // taken over in flight: how fast and how high is not known yet, the first gates tell
  function add(g, sd, J) {                                        // a new gate at the end of the state; J: how it hangs on the quad's own place
    if (F.gates.length >= MOST) return null; const i = F.n; F.n += 4; [s[i], s[i + 1], s[i + 2], s[i + 3]] = [g.x, g.y, g.z, g.yaw];
    for (let a = 0; a < 4; a++) { for (let c = 0; c < i; c++) { let v = 0; if (J) for (let b = 0; b < N0; b++) if (J[a][b]) v += J[a][b] * P[b * NM + c]; P[(i + a) * NM + c] = P[c * NM + i + a] = v; } }
    for (let a = 0; a < 4; a++) for (let c = 0; c < 4; c++) { let v = 0; if (J) for (let b = 0; b < N0; b++) if (J[a][b]) v += J[a][b] * P[(i + c) * NM + b]; P[(i + a) * NM + i + c] = v; }
    for (let a = 0; a < 4; a++) for (let c = 0; c < 4; c++) P[(i + a) * NM + i + c] += Array.isArray(sd[0]) ? sd[a][c] : a === c ? sq(sd[a]) : 0;
    const q = {id: ++id, i, n: 0, t: 0, miss: 0}; F.gates.push(q); return q; }
  function drop(q) { const i = q.i, n = F.n; for (let a = i; a < n - 4; a++) s[a] = s[a + 4]; for (let a = 0; a < n; a++) for (let c = i; c < n - 4; c++) P[a * NM + c] = P[a * NM + c + 4]; for (let a = i; a < n - 4; a++) for (let c = 0; c < n; c++) P[a * NM + c] = P[(a + 4) * NM + c];
    for (let a = 0; a < n; a++) for (let c = n - 4; c < n; c++) P[a * NM + c] = P[c * NM + a] = 0; F.n -= 4; F.gates = F.gates.filter(g => g !== q); for (const g of F.gates) if (g.i > i) g.i -= 4; }
  // a frame is not where it should be. On a course it is taken off the map and learned again. The only one in the room is still there: then the quad's own place is what is wrong, and the next pictures may move it further
  function doubt(q) { if (!F.only || (q.loose = (q.loose || 0) + 1) > 6) { drop(q); return; } for (const [i, d] of [[X, 0.4], [Z, 0.4], [Y, 0.15], [VX, 0.3], [VZ, 0.3], [VY, 0.15]]) P[i * NM + i] += sq(d * F.unit); P[YA * NM + YA] += sq(0.15); q.bad = q.miss = 0; F.lost = Math.max(F.lost, 25); F.ghost = null; F.doubts = (F.doubts || 0) + 1; }
  // what the quad was told at time t (it obeys a little later), sticks in percent
  F.told = (t, o) => { told.push({t, ail: cl((o.ail || 0) / 100, 1), ele: cl((o.ele || 0) / 100, 1), rud: cl((o.rud || 0) / 100, 1), wy: o.wy == null ? null : o.wy * RAD, acro: o.acro, wr: o.wr == null ? null : o.wr * RAD, wp: o.wp == null ? null : o.wp * RAD, thr: Math.max(0.02, Math.min(1, ((o.thr ?? -100) + 100) / 200))}); while (told.length > 200) told.shift(); };
  const obeys = t => { let u = null; for (let i = told.length - 1; i >= 0; i--) if (told[i].t + F.delay <= t + 1e-6) { u = told[i]; break; } return u || {ail: 0, ele: 0, rud: 0, wy: 0, thr: 0.02}; };
  const A = new Float64Array(N0 * N0), B = new Float64Array(N0 * NM), a0 = new Float64Array(N0), a1 = new Float64Array(N0);
  function onward(h, u) {                                         // the guess and how sure it is, one step on
    const n = F.n, m = F.craft, core = s.slice(0, N0); a0.set(core); fly(a0, u, h, m);
    for (let j = 0; j < N0; j++) { const e = 1e-4; a1.set(core); a1[j] += e; fly(a1, u, h, m); for (let i = 0; i < N0; i++) A[i * N0 + j] = (a1[i] - a0[i]) / e; }
    for (let i = 0; i < N0; i++) for (let c = 0; c < n; c++) { let v = 0; for (let k = 0; k < N0; k++) { const w = A[i * N0 + k]; if (w) v += w * P[k * NM + c]; } B[i * NM + c] = v; }
    for (let i = 0; i < N0; i++) for (let c = N0; c < n; c++) P[i * NM + c] = P[c * NM + i] = B[i * NM + c];
    for (let i = 0; i < N0; i++) for (let j = 0; j < N0; j++) { let v = 0; for (let k = 0; k < N0; k++) { const w = A[j * N0 + k]; if (w) v += w * B[i * NM + k]; } P[i * NM + j] = v; }
    for (const i in DRIFT) P[i * NM + +i] += sq(DRIFT[i] * (LONG.includes(i) ? F.unit * (F.unit > 2 ? 0.35 : 1) : 1)) * h; s.set(a0); }
  function through(state, from, to, step) { let t = from; while (t < to - 1e-5) { const h = Math.min(1 / 60, to - t), u = {...obeys(t + h / 2), volt}; step(h, u, state); t += h; } }
  // many small measurements at once: rows of {h: [[index, slope] ...], r: seen minus expected, v: variance}; x0 = the guess before this picture
  const K = new Float64Array(NM), D = new Float64Array(NM);
  function pull(rows, Q, gate = F.T.gate) { const n = F.n; D.fill(0); let used = 0;
    for (const w of rows) { K.fill(0, 0, n); for (const [i, g] of w.h) { const o = i * NM; for (let c = 0; c < n; c++) K[c] += g * Q[o + c]; } let S = w.v, r = w.r; for (const [i, g] of w.h) { S += g * K[i]; r -= g * D[i]; }
      if (r * r > gate * S) continue; used++; const e = r / S; for (let c = 0; c < n; c++) D[c] += K[c] * e; for (let a = 0; a < n; a++) { const f = K[a] / S; if (f) for (let c = 0; c < n; c++) Q[a * NM + c] -= f * K[c]; } }
    return used; }
  // a point of a gate in the picture (pixels), c = [size and focal length], out = [x, y, depth]
  const spot = (st, E, i, u, v, w, c, out) => { const sh = Math.sin(st[i + 3]), ch = Math.cos(st[i + 3]), dx = st[i] + u * ch + w * sh - st[X], dy = st[i + 1] + v - st[Y] - 0.03, dz = st[i + 2] - u * sh + w * ch - st[Z], z = dx * E[0] + dy * E[1] + dz * E[2]; out[2] = z; if (z < 0.15) return false; const u1 = (dx * E[3] + dy * E[4] + dz * E[5]) / z, v1 = (dx * E[6] + dy * E[7] + dz * E[8]) / z, fo = c.f * (1 + st[CF]) * bent(Math.hypot(u1, v1), st[CB], c.half); out[0] = c.cx + fo * u1; out[1] = c.cy - fo * v1; return true; };
  // the edges of gate q in this picture: for every spot along them how far the real edge lies beside the expected one
  function edges(q, st, E, c, hit, wide, Q) { const i = q.i, rows = [], a = F.size * F.open / 2, b = F.size / 2, p = [0, 0, 0], p2 = [0, 0, 0], n1 = [0, 0, 0], side = Math.sign((st[i] - st[X]) * Math.sin(st[i + 3]) + (st[i + 2] - st[Z]) * Math.cos(st[i + 3])) || 1; let want = 0;
    for (const [half, sign] of [[a, 1], [b, -1]]) for (let e = 0; e < 4; e++) for (let k = -2; k <= 2; k++) {
      const l = k * 0.4 * half, U = [half, l, -half, l][e], V = [l, half, l, -half][e], ou = [1, 0, -1, 0][e], ov = [0, 1, 0, -1][e]; let best = null, bw = 0;
      for (const w of [F.deep, -F.deep]) { if (!spot(st, E, i, U, V, w, c, p) || !spot(st, E, i, U + 0.05 * ov, V + 0.05 * ou, w, c, p2) || !spot(st, E, i, U + 0.05 * ou, V + 0.05 * ov, w, c, n1)) { best = null; break; }
        let tx = p2[0] - p[0], ty = p2[1] - p[1]; const L = hyp(tx, ty) || 1e-9; let nx = -ty / L, ny = tx / L; if (nx * (n1[0] - p[0]) + ny * (n1[1] - p[1]) < 0) { nx = -nx; ny = -ny; }
        if (!best) { best = {x: p[0], y: p[1], z: p[2], nx, ny, w}; } else { const o = (p[0] - best.x) * best.nx + (p[1] - best.y) * best.ny; if (sign > 0 ? o < 0 : o > 0) best = {x: p[0], y: p[1], z: p[2], nx, ny, w}; } }
      if (!best || best.x < 2 || best.y < 2 || best.x > c.w - 3 || best.y > c.h - 3) continue; want++;
      // how the expected spot moves with the quad's place and attitude and with the gate
      const h = [], base = best.x * best.nx + best.y * best.ny, at = (E2) => spot(st, E2, i, U, V, best.w, c, p2) ? p2[0] * best.nx + p2[1] * best.ny : base;
      for (const j of [X, Y, Z]) { const o = st[j]; st[j] += 1e-3; h.push([j, (at(E) - base) / 1e-3]); st[j] = o; } for (const j of [RO, PI, YA]) { const o = st[j]; st[j] += 1e-4; h.push([j, (at(eye(st, c.tilt + st[CT])) - base) / 1e-4]); st[j] = o; }
      for (let j = 0; j < 3; j++) h.push([i + j, -h[j][1]]); { const o = st[i + 3]; st[i + 3] += 1e-4; h.push([i + 3, (at(E) - base) / 1e-4]); st[i + 3] = o; } h.push([CT, (at(eye(st, c.tilt + st[CT] + 1e-4)) - base) / 1e-4]); { const o = st[CF]; st[CF] += 1e-4; h.push([CF, (at(E) - base) / 1e-4]); st[CF] = o; } { const o = st[CB]; st[CB] += 1e-3; h.push([CB, (at(E) - base) / 1e-3]); st[CB] = o; }          // the camera itself: a little more or less tilt, a little longer or shorter lens
      let S = 1; for (const [j, g] of h) for (const [l2, g2] of h) S += g * g2 * Q[j * NM + l2]; const reach = Math.max(2.5, Math.min(wide, 3 * Math.sqrt(S)));
      // walk along the normal: inside the opening no colour, outside colour (outer edge: the other way round); take the change nearest to where it should be
      const see = d => { const x = Math.round(best.x + best.nx * d), y = Math.round(best.y + best.ny * d); return x >= 0 && y >= 0 && x < c.w && y < c.h ? (hit(x, y) ? 1 : 0) : -1; }; let found = null;
      for (let d = 0; d <= reach && found == null; d += 0.5) for (const o of d ? [d, -d] : [0]) { const l1 = see(o - 0.5), l0 = see(o + 0.5), far = see(o - 1.5); if (l1 < 0 || l0 < 0) continue; if (sign > 0 ? !l1 && far === 0 && l0 : l1 && !l0 && see(o + 1.5) === 0) { found = o; break; } }
      if (found == null) continue; rows.push({h, r: found, v: F.T.v, z: best.z}); }
    return {rows, want}; }
  // From far away a gate turned to the left looks almost like one turned to the right. So both are laid over the picture, the quad's own place held still, until one of them clearly fits better
  function laid(q, yaw, st, E, c, hit) { const i = q.i, keep = [st[i], st[i + 1], st[i + 2], st[i + 3]]; st[i + 3] = yaw; let out = null;
    for (let it = 0; it < 5; it++) { const {rows, want} = edges(q, st, E, c, hit, 9, P); if (rows.length < 8 || want < 12) break; const M = [0, 1, 2, 3].map(() => new Float64Array(5)); let cost = (want - rows.length) * 4;
      for (const w of rows) { const e = Math.min(1, 3 / Math.max(1e-9, Math.abs(w.r))); cost += Math.min(9, w.r * w.r) / 0.8; const g = w.h.slice(6, 10).map(v => v[1]); for (let a = 0; a < 4; a++) { for (let b = 0; b < 4; b++) M[a][b] += e * g[a] * g[b]; M[a][4] += e * g[a] * w.r; } }
      M[0][0] += 0.5; M[1][1] += 0.5; M[2][2] += 0.5; M[3][3] += 2; out = {cost: cost / want, x: st[i], y: st[i + 1], z: st[i + 2], yaw: st[i + 3]};
      for (let a = 0; a < 4; a++) { const d = M[a][a]; for (let b = a; b < 5; b++) M[a][b] /= d; for (let r = 0; r < 4; r++) if (r !== a) { const k = M[r][a]; for (let b = a; b < 5; b++) M[r][b] -= k * M[a][b]; } } st[i] += cl(M[0][4], 0.8); st[i + 1] += cl(M[1][4], 0.4); st[i + 2] += cl(M[2][4], 0.8); st[i + 3] += cl(M[3][4], 0.35); }
    [st[i], st[i + 1], st[i + 2], st[i + 3]] = keep; return out; }
  function mirrored(q, E, c, hit) { const i = q.i, dx = s[i] - s[X], dz = s[i + 2] - s[Z], r = hyp(dx, dz), look = Math.atan2(dx, dz); let off = wrap(s[i + 3] - look); if (Math.cos(off) < 0) off = wrap(off + Math.PI); if (r < 2.5 || r > 16) { q.open = r >= 16; return; }
    const a = Math.max(0.25, Math.abs(off)); let one = laid(q, look + (off < 0 ? -a : a), s, E, c, hit), two = laid(q, look + (off < 0 ? a : -a), s, E, c, hit); if (!one || !two) return;
    if (Math.min(one.cost, two.cost) > 1) { q.bad = (q.bad || 0) + 1; if (q.bad % 3 === 0) for (const k of [0.25, -0.25, 0.8, -0.8]) { const o = laid(q, look + k, s, E, c, hit); if (o && o.cost < 0.5 && o.cost < two.cost) { two = o; q.doubt = 60; } } if (q.bad > (F.only ? 6 : 12) && Math.min(one.cost, two.cost) > 1) { doubt(q); return; } } else { q.bad = Math.max(0, (q.bad || 0) - 1); if (!q.bad) q.loose = 0; } q.costs = [one.cost, two.cost, one.yaw / RAD, two.yaw / RAD]; q.open = r > 4 && Math.abs(wrap(one.yaw - two.yaw)) > 0.35 && two.cost < 1.6 * one.cost + 0.05; q.doubt = cl((q.doubt || 0) * 0.97 + (one.cost - two.cost) * 10, 60); if (q.doubt < 14 || two.cost > 0.75 * one.cost) return;
    q.doubt = -10; const b = q.id, n = q.n, tt = q.t; drop(q); const J = [0, 1, 2, 3].map(() => new Float64Array(N0)), R = hyp(two.x - s[X], two.z - s[Z]), sn = Math.sin(look), cs = Math.cos(look), ia = sq(0.15 + 0.03 * R), il = sq(0.06 + 0.01 * R); J[0][X] = J[1][Y] = J[2][Z] = J[3][YA] = 1; J[0][YA] = R * cs; J[2][YA] = -R * sn; J[1][PI] = R;
    const g = add(two, [[ia * sn * sn + il * cs * cs, 0, (ia - il) * sn * cs, 0], [0, il, 0, 0], [(ia - il) * sn * cs, 0, ia * cs * cs + il * sn * sn, 0], [0, 0, 0, 0.02]], J); if (g) Object.assign(g, {id: b, n, t: tt, doubt: -10, turned: (q.turned || 0) + 1}); }
  // attitude from the telemetry: old, and only once in a while. It is compared with what was believed back then
  function level(d, t, age) { if (d.pitch == null || d.roll == null || d.att === attT) return; attT = d.att ?? t; if (yaw0 == null && d.yaw != null) yaw0 = wrap(d.yaw * RAD - s[YA]); const ta = t - age; let b = trail[0]; for (const q of trail) if (q.t <= ta) b = q; if (!b) return;
    pull1([[RO, d.roll * RAD - b.ro, sq(3 * RAD)], [PI, d.pitch * RAD - b.pi, sq(3 * RAD)], ...(d.yaw != null ? [[YA, wrap(d.yaw * RAD - yaw0 - b.ya), sq(1.5 * RAD)]] : [])]); }
  const pull1 = L => { pull(L.map(([i, r, v]) => ({h: [[i, 1]], r, v})), P, 1e9); for (let c = 0; c < F.n; c++) s[c] += D[c]; };
  const pose = (st, t) => ({t, x: st[X], y: st[Y] - FLOOR, z: st[Z], yaw: st[YA], pitch: st[PI] / RAD, roll: st[RO] / RAD, vx: st[VX], vy: st[VY], vz: st[VZ]});
  F.gate = q => ({x: s[q.i], y: s[q.i + 1] - FLOOR, z: s[q.i + 2], yaw: s[q.i + 3], sd: hyp(F.sure(q.i), F.sure(q.i + 2)), turn: q.open ? 9 : F.sure(q.i + 3)});
  // how sure the way to a gate is, in metres (that is what counts for flying; the place on the whole map may be further off)
  F.apart = q => Math.sqrt([[X, q.i], [Z, q.i + 2]].reduce((v, [a, b]) => v + Math.max(0, P[a * NM + a] + P[b * NM + b] - 2 * P[a * NM + b]), 0));
  // the frames as the filter expects them in the last picture, for drawing: corners as shares of the picture
  F.frames = () => { const c = F.cam, out = []; if (!c) return out; const E = eye(s, c.tilt + s[CT]), p = [0, 0, 0]; for (const q of F.gates) { if (q.n < 4) continue; const Q = []; for (const h of [F.size * F.open / 2, F.size / 2]) { const l = []; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) if (spot(s, E, q.i, u * h, v * h, 0, c, p) && p[2] < 30) l.push([p[0] / c.w, p[1] / c.h]); if (l.length === 4) Q.push(l); } if (Q.length === 2) out.push(Q); } return out; };
  // how good are model and sticks alone? Every second a copy flies on without the picture; a second later it is compared with the place that the picture says by then. [metres beside it, metres flown, metres beside it if it had just kept its speed]
  function blindly(tc) { const g = F.ghost; if (g && tc < g.t + 1) return; if (g && tc < g.t + 1.3 && F.seen && s[Y] > FLOOR + 0.1 * F.unit) { const q = g.s, a = q.slice(), d = tc - g.t; through(q, g.t, tc, (h, u, st) => fly(st, u, h, F.craft)); const off = (x, y, z) => hyp(s[X] - x, s[Y] - y, s[Z] - z) / F.unit; F.blind.push([off(q[X], q[Y], q[Z]), off(a[X], a[Y], a[Z]), off(a[X] + a[VX] * d, a[Y] + a[VY] * d, a[Z] + a[VZ] * d)]); if (F.blind.length > 600) F.blind.shift(); }
    F.ghost = F.seen && s[Y] > FLOOR + 0.1 * F.unit ? {t: tc, s: s.slice(0, N0)} : null; }
  // once per picture. t = now, old = age of the picture (s), o: {w, h, fov, tilt (degrees), hit(x, y), d (telemetry), dAge, cells}; afterwards F.found takes whole gates from the picture
  F.look = (t, old, o) => { const tc = t - old; if (o.d && o.d.volt) volt = o.d.volt / (o.d.cells || 1); if (F.t == null) { F.t = tc; } let fresh = tc > F.t + 1e-4;
    if (tc - F.t > 1) F.t = tc - 1; if (fresh) { through(s, F.t, tc, (h, u) => onward(h, u)); F.t = tc; trail.push({t: tc, ro: s[RO], pi: s[PI], ya: s[YA]}); if (trail.length > 90) trail.shift(); if (o.d) level(o.d, t, o.dAge || 0); }
    const f = o.w / 2 / Math.tan(o.fov / 2 * RAD), c = {w: o.w, h: o.h, cx: (o.w - 1) / 2, cy: (o.h - 1) / 2, f, tilt: o.tilt * RAD, half: Math.tan(o.fov / 2 * RAD)}; F.cam = c; s[CB] = Math.max(-0.1, Math.min(0.98, s[CB])); F.seen = 0;
    if (fresh && o.hit) { const near = F.gates.map(q => ({q, r: hyp(s[q.i] - s[X], s[q.i + 2] - s[Z])})).filter(v => v.r < F.T.far).sort((a, b) => a.r - b.r);
      const x0 = s.slice(0, F.n), P0 = P.slice(); let best = null;
      for (let it = 0; it < 2; it++) { const Q = it ? P0.slice() : P, st = s, E = eye(st, c.tilt + st[CT]), all = []; for (const v of near) { const g = edges(v.q, st, E, c, o.hit, it ? 5 : 14, P0); v.part = g.want ? g.rows.length / g.want : 0; v.want = g.want; if (g.rows.length < 5 || v.part < 0.3) { v.ok = false; continue; } v.ok = true; const many = g.rows.length / F.T.many * (v.q.open ? F.T.open : 1); for (const w of g.rows) { w.v *= Math.max(1, many); all.push(w); } }
        if (!all.length) { break; }
        if (!it) { const a = all.filter(w => w.z < F.T.far).map(w => Math.abs(w.r)).sort((p, q) => p - q), z = near.find(v => v.ok); F.fit = a.length > 9 && z ? {px: a[a.length >> 1], m: a[a.length >> 1] * z.r / c.f / F.unit, r: z.r / F.unit} : null; }          // before anything is corrected: how far the frames lie beside where they were expected
        if (it) for (const w of all) for (const [i, g] of w.h) w.r += g * (st[i] - x0[i]);                             // second look, from the better guess, but still weighed against the first
        const used = pull(all, Q); if (it) { P.set(Q); } for (let i = 0; i < F.n; i++) s[i] = x0[i] + D[i]; best = used;
        if (F.only && hyp(s[X] - x0[X], s[Y] - x0[Y], s[Z] - x0[Z]) > (0.3 + 0.02 * F.lost) * F.unit) { s.set(x0); P.set(P0); for (const v of near) v.ok = false; break; } }          // no quad jumps: these were not the edges of the frame
      for (const v of near) { const q = v.q; if (v.ok) { q.n++; q.t = t; q.miss = Math.max(0, q.miss - 2); F.seen++; } else if (v.want > 8 && v.r > 2 && v.r < 18 && v.part < 0.3) q.miss += near.some(b => b.ok) ? 1 : 0.2; }
      { const E = eye(s, c.tilt + s[CT]); for (const v of near) if (v.ok) mirrored(v.q, E, c, o.hit); }
      F.lost = F.seen ? 0 : F.lost + 1; for (const q of [...F.gates]) if (q.miss > 10 + 0.2 * Math.min(60, q.n)) doubt(q); }
    if (fresh) blindly(tc); F.now = s.slice(0, N0); through(F.now, tc, t, (h, u, st) => fly(st, u, h, F.craft)); F.pose = pose(F.now, t); F.then = pose(s, tc); return F.pose; };
  // there is only one frame, so the one in the picture is that one, however wrong the own place has become: set it anew from there. The nose tells from which side
  const sn0 = Math.sin, cs0 = Math.cos;
  function moor(q, a, R, up, sr, sl, t) { const i = q.i, sn = Math.sin(a), cs = Math.cos(a), ya = F.sure(YA); [s[X], s[Y], s[Z]] = [s[i] - R * sn, s[i + 1] - up - 0.03, s[i + 2] - R * cs]; for (const k of [X, Y, Z]) for (let c = 0; c < F.n; c++) P[k * NM + c] = P[c * NM + k] = 0;
    const ia = sq(sr), il = sq(sl) + sq(R * ya); P[X * NM + X] = ia * sn * sn + il * cs * cs + P[i * NM + i]; P[Z * NM + Z] = ia * cs * cs + il * sn * sn + P[(i + 2) * NM + i + 2]; P[X * NM + Z] = P[Z * NM + X] = (ia - il) * sn * cs; P[Y * NM + Y] = sq(sl) + sq(0.05 * R) + P[(i + 1) * NM + i + 1]; for (const k of [VX, VY, VZ]) P[k * NM + k] += sq(0.3 * F.unit); q.t = t; q.miss = 0; F.moored = (F.moored || 0) + 1; F.ghost = null; }
  // whole gates in the picture as directions (degrees from the nose and the horizon), the attitude taken from F.then: known ones put it right after a long gap, unknown ones become part of the map
  F.found = (list, t) => { for (const o of list) { const H = Math.tan(o.top * RAD) - Math.tan(o.bot * RAD); if (H < 0.05) continue; const R = o.size / H; if (R > 26 || R < 1.5) continue; const a = s[YA] + o.az * RAD, g = {x: s[X] + R * Math.sin(a), y: s[Y] + 0.03 + R * Math.tan(o.el * RAD), z: s[Z] + R * Math.cos(a), yaw: a}, sr = 0.25 + R * 1.6 / o.sharp, sl = 0.12 + 0.02 * R;
      let best = null, bd = 1; for (const q of F.gates) { const dx = s[q.i] - g.x, dz = s[q.i + 2] - g.z, along = dx * Math.sin(a) + dz * Math.cos(a), side = dx * Math.cos(a) - dz * Math.sin(a), m = hyp(along / (1.2 + 3 * sr), side / (1 + 2.5 * sl), (s[q.i + 1] - g.y) / 1.7); if (m < bd) { bd = m; best = q; } }
      if (best) { if (t - best.t < 0.3) continue;                 // its edges were not where they should be: first roughly, the edges do the rest in the next picture
        const i = best.i, dx = s[i] - s[X], dz = s[i + 2] - s[Z], r = hyp(dx, dz), sx = dx / r, cz = dz / r, k = wrap(a - Math.atan2(dx, dz)), v = [sq(sr) + 0.1, sq(sl / r) + 1e-3, sq(sl) + 0.02];
        pull([{h: [[i, sx], [i + 2, cz], [X, -sx], [Z, -cz]], r: R - r, v: v[0]}, {h: [[i, cz / r], [i + 2, -sx / r], [X, -cz / r], [Z, sx / r], [YA, -1]], r: k, v: v[1]}, {h: [[i + 1, 1], [Y, -1], [PI, -r]], r: g.y - s[i + 1], v: v[2]}], P); for (let c = 0; c < F.n; c++) s[c] += D[c]; best.n++; continue; }
      let e = seeds.find(q => hyp(q.x - g.x, q.z - g.z) < 0.6 + 0.2 * R && Math.abs(q.y - g.y) < 1.2); if (!e) { e = {n: 0}; seeds.push(e); } Object.assign(e, {x: g.x, y: g.y, z: g.z, t, n: e.n + 1}); if (e.n < 3) continue; seeds = seeds.filter(q => q !== e);
      if (F.only && F.gates.length) { const q = F.gates.reduce((u, v) => v.n > u.n ? v : u), far = hyp(s[q.i] - R * sn0(a) - s[X], s[q.i + 2] - R * cs0(a) - s[Z]) / F.unit; if (far > 0.5 + 1.2 * (t - q.t) && !(e.n > 12 && R < 2.4 * F.unit)) { seeds.push(e); continue; }          // something of the same colour on the wall: the quad cannot have come that far
        moor(F.gates.reduce((u, v) => v.n > u.n ? v : u), a, R, g.y - s[Y] - 0.03, sr, sl, t); continue; }
      const sn = Math.sin(a), cs = Math.cos(a), J = [0, 1, 2, 3].map(() => new Float64Array(N0)); J[0][X] = J[1][Y] = J[2][Z] = J[3][YA] = 1; J[0][YA] = R * cs; J[2][YA] = -R * sn; J[1][PI] = R; const ia = sq(sr), il = sq(sl); add(g, [[ia * sn * sn + il * cs * cs, 0, (ia - il) * sn * cs, 0], [0, il, 0, 0], [(ia - il) * sn * cs, 0, ia * cs * cs + il * sn * sn, 0], [0, 0, 0, 0.36]], J); }
    seeds = seeds.filter(q => t - q.t < 1); };
  return F; }
return {make, fly, FLOOR};
})();
