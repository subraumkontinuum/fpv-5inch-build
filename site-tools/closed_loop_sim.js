// Stand-in for Liftoff inside the test browser: a drawn FPV picture with coloured gates, simple Angle-mode physics and the
// telemetry of live_telemetry.py. The page's own output (POST /ai) flies the quad, so detection + steering are tested as a loop.
// Not Liftoff: no aerodynamics, no motor lag, invented track. Used by site-tools/closed_loop_test.py.
(() => {
  const D = Math.PI / 180, cfg = window.__simcfg || {};
  const W = cfg.w || 960, H = cfg.h || 540, FOV = cfg.fov || 120, TILT = cfg.tilt ?? 30, COL = cfg.color || [255, 96, 20];
  const HOVER = -45, LIM = cfg.lim || 45, IN = 1.1, OUT = 1.45;                     // gate half sizes inside / outside, m
  const tracks = {
    straight: [[0, 8], [0, 18], [0, 28], [0, 38]].map(([x, z]) => ({x, y: 2.2, z, yaw: 0})),
    slalom: [[1.5, 9], [-1.5, 19], [1.5, 29], [-1.5, 39]].map(([x, z]) => ({x, y: 2.2, z, yaw: 0})),
    updown: [[0, 9, 2.2], [0, 20, 3.8], [0, 31, 2.2], [0, 42, 3.4]].map(([x, z, y]) => ({x, y, z, yaw: 0})),
    oval: Array.from({length: 6}, (_, i) => { const a = i * 60 * D; return {x: 14 - 14 * Math.cos(a), y: 2.2, z: 14 * Math.sin(a), yaw: i * 60}; }).slice(1).concat([{x: 0, y: 2.2, z: 0, yaw: 0}]),
  };
  const gates = tracks[cfg.track || 'straight'];
  const S = window.SIMQ = {x: 0, y: 2.2, z: cfg.track === 'oval' ? 0 : 0, vx: 0, vy: 0, vz: 0, yaw: 0, pitch: 0, roll: 0, next: 0, passed: 0, hits: 0, missed: 0, crashed: false,
    ai: {ail: 0, ele: 0, rud: 0, thr: null}, aiT: -9, n: 0, log: [], gates, truth: null, sb: true, on: true};
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  const f = (W / 2) / Math.tan(FOV / 2 * D); let rnd = 7; const rand = () => (rnd = (rnd * 16807) % 2147483647) / 2147483647;
  const bales = Array.from({length: 60}, () => [rand() * 80 - 30, rand() * 80 - 15, 0.4 + rand() * 0.5, rand()]);
  function basis() { const sy = Math.sin(S.yaw * D), cy = Math.cos(S.yaw * D), sp = Math.sin(S.pitch * D), cp = Math.cos(S.pitch * D), sr = Math.sin(S.roll * D), cr = Math.cos(S.roll * D);
    const F = [sy * cp, sp, cy * cp], R0 = [cy, 0, -sy], U0 = [-sy * sp, cp, -cy * sp], R = R0.map((v, i) => v * cr - U0[i] * sr), U = U0.map((v, i) => v * cr + R0[i] * sr);
    const ct = Math.cos(TILT * D), st = Math.sin(TILT * D); return {F: F.map((v, i) => v * ct + U[i] * st), R, U: U.map((v, i) => v * ct - F[i] * st)}; }
  const cam = (b, p) => { const q = [p[0] - S.x, p[1] - S.y, p[2] - S.z], dot = a => a[0] * q[0] + a[1] * q[1] + a[2] * q[2]; return [dot(b.R), dot(b.U), dot(b.F)]; };
  function poly(b, pts, fill) {                                   // clip at the near plane, project, fill
    const c = pts.map(p => cam(b, p)), out = [], N = 0.05;
    for (let i = 0; i < c.length; i++) { const a = c[i], d = c[(i + 1) % c.length]; if (a[2] > N) out.push(a);
      if ((a[2] > N) !== (d[2] > N)) { const t = (N - a[2]) / (d[2] - a[2]); out.push(a.map((v, k) => v + (d[k] - v) * t)); } }
    if (out.length < 3) return; g.fillStyle = fill; g.beginPath();
    out.forEach((p, i) => { const X = W / 2 + f * p[0] / p[2], Y = H / 2 - f * p[1] / p[2]; i ? g.lineTo(X, Y) : g.moveTo(X, Y); }); g.closePath(); g.fill(); }
  function draw() {
    const b = basis(); g.fillStyle = '#9cc3e6'; g.fillRect(0, 0, W, H);
    const B = 400; poly(b, [[-B, 0, -B], [B, 0, -B], [B, 0, B], [-B, 0, B]], '#b98a45');                          // straw-coloured field: not far from orange
    const sx = Math.round(S.x / 4) * 4, sz = Math.round(S.z / 4) * 4;
    for (let i = -6; i < 6; i++) for (let k = -6; k < 6; k++) if ((((sx / 4 + i) + (sz / 4 + k)) & 1) === 0) { const x = sx + i * 4, z = sz + k * 4; poly(b, [[x, 0, z], [x + 4, 0, z], [x + 4, 0, z + 4], [x, 0, z + 4]], '#a97b3a'); }
    for (const [x, z, h, c] of bales) poly(b, [[x - h, 0, z], [x + h, 0, z], [x + h, h * 1.4, z], [x - h, h * 1.4, z]], c > 0.5 ? '#c79a3e' : '#4f7038');
    gates.map((q, i) => ({q, i, d: Math.hypot(q.x - S.x, q.z - S.z)})).sort((a, c) => c.d - a.d).forEach(({q, i, d}) => {
      if (d > 45) return; const c = Math.cos(q.yaw * D), s = Math.sin(q.yaw * D), P = (u, v) => [q.x + u * c, q.y + v, q.z - u * s];
      const sh = k => `rgb(${COL.map(v => Math.round(v * k)).join(',')})`;
      poly(b, [P(-OUT, IN), P(OUT, IN), P(OUT, OUT), P(-OUT, OUT)], sh(1)); poly(b, [P(-OUT, -OUT), P(OUT, -OUT), P(OUT, -IN), P(-OUT, -IN)], sh(0.62));
      poly(b, [P(-OUT, -IN), P(-IN, -IN), P(-IN, IN), P(-OUT, IN)], sh(0.85)); poly(b, [P(IN, -IN), P(OUT, -IN), P(OUT, IN), P(IN, IN)], sh(0.75));
      if (i === S.next) { const m = cam(b, [q.x, q.y, q.z]); S.truth = m[2] > 0.3 ? [f * m[0] / m[2] / (W / 2), -f * m[1] / m[2] / (H / 2), m[2]] : null; }
    });
    g.fillStyle = '#fff'; g.font = '16px monospace'; g.fillText('ANGL  ' + (performance.now() / 1000).toFixed(1), 30, 40); g.strokeStyle = '#fff'; g.strokeRect(W / 2 - 6, H / 2 - 6, 12, 12);
  }
  const exp = v => Math.sign(v) * (200 * Math.abs(v) + 470 * Math.abs(v) ** 3), cl = (v, a) => Math.max(-a, Math.min(a, v));
  let last = performance.now();
  function phys() {
    const now = performance.now(); let dt = Math.min(0.1, (now - last) / 1000); last = now; if (S.crashed || !S.on) return;
    const fresh = S.sb && now / 1000 - S.aiT < 0.3, a = fresh ? S.ai : {ail: 0, ele: 0, rud: 0, thr: null}, cap = v => cl((v || 0) / 100, 0.3);
    const ail = cap(a.ail), ele = cap(a.ele), rud = cap(a.rud), thr = a.thr == null ? HOVER : a.thr; S.st = {ail, ele, rud, thr};
    while (dt > 1e-4) { const h = Math.min(dt, 0.005); dt -= h; const px = S.x, pz = S.z, py = S.y;
      S.pitch += (-ele * LIM - S.pitch) * h / 0.12; S.roll += (ail * LIM - S.roll) * h / 0.12; S.yaw += exp(rud) * h;
      const T = 9.81 * ((thr + 100) / 2) / ((HOVER + 100) / 2), sy = Math.sin(S.yaw * D), cy = Math.cos(S.yaw * D), af = T * Math.sin(-S.pitch * D), ar = T * Math.sin(S.roll * D) * Math.cos(S.pitch * D), k = 0.35;
      S.vx += (af * sy + ar * cy - k * S.vx) * h; S.vz += (af * cy - ar * sy - k * S.vz) * h; S.vy += (T * Math.cos(S.pitch * D) * Math.cos(S.roll * D) - 9.81 - 0.5 * S.vy) * h;
      S.x += S.vx * h; S.y += S.vy * h; S.z += S.vz * h;
      const q = gates[S.next % gates.length]; if (q) { const c = Math.cos(q.yaw * D), s = Math.sin(q.yaw * D), d0 = (px - q.x) * s + (pz - q.z) * c, d1 = (S.x - q.x) * s + (S.z - q.z) * c;
        if (d0 < 0 && d1 >= 0) { const u = (S.x - q.x) * c - (S.z - q.z) * s, v = S.y - q.y, m = Math.max(Math.abs(u), Math.abs(v));
          if (m < 4) { if (m < IN) S.passed++; else if (m < OUT) S.hits++; else S.missed++; S.log.push([S.next, +u.toFixed(2), +v.toFixed(2), +(Math.hypot(S.vx, S.vz)).toFixed(1)]); S.next++; if (cfg.track === 'oval') S.next %= gates.length; } } }
      if (S.y < 0.1) { S.crashed = true; S.log.push(['ground', +S.x.toFixed(1), +S.z.toFixed(1)]); return; } }
  }
  const mLat = 111320, track = [];
  function telem() {
    const v = Math.hypot(S.vx, S.vz); S.n++; const st = S.st || {ail: 0, ele: 0, rud: 0, thr: HOVER};
    const p = [50 + S.z / mLat, 10 + S.x / (mLat * Math.cos(50 * D))]; if (S.n % 6 === 0) { track.push(p); if (track.length > 2000) track.shift(); }
    return {age: 0.01, last: Date.now() / 1000, frames: S.n, bad_crc: 0, cells: 6, link: 'liftoff', log: 'sim', mode: 'SIM', sats: 99, rqly: 100, alt: +S.y.toFixed(2), vspd: +S.vy.toFixed(2),
      gspd_kmh: +(v * 3.6).toFixed(1), hdg: v > 0.5 ? (Math.atan2(S.vx, S.vz) / D + 360) % 360 : ((S.yaw % 360) + 360) % 360, yaw: ((S.yaw % 360) + 360) % 360, pitch: S.pitch, roll: S.roll, lat: p[0], lon: p[1], mnvr: null,
      sticks: {ail: Math.round(st.ail * 100), ele: Math.round(st.ele * 100), rud: Math.round(st.rud * 100), thr: Math.round(st.thr), dial: null, sa: 1, sb: null, sc: null, sd: null, t: Date.now() / 1000},
      ai_bridge: {ready: true, sb: S.sb, max: 30, active: S.sb, ail: S.ai.ail, rud: S.ai.rud, ele: S.ai.ele, thr: S.ai.thr, blocked: [], why: S.sb ? 'steering' : 'SB up'}};
  }
  const of = window.fetch, ok = o => Promise.resolve(new Response(JSON.stringify(o), {headers: {'Content-Type': 'application/json'}}));
  window.fetch = (u, o) => { const p = String(u);
    if (p.startsWith('/data.json')) return ok(Object.assign(telem(), {track}));
    if (p === '/ai') { const b = JSON.parse(o.body); setTimeout(() => { S.ai = b; S.aiT = performance.now() / 1000; }, 10); return ok({ok: true, bridge: telem().ai_bridge}); }
    if (p.startsWith('/api/')) return ok({ok: true}); return of(u, o); };
  window.EventSource = class { constructor() { setInterval(() => this.onmessage && this.onmessage({data: JSON.stringify(telem())}), 16); } close() {} };
  const stream = cv.captureStream(0), tr = stream.getVideoTracks()[0];
  navigator.mediaDevices.getDisplayMedia = async () => { S.asked = true; return stream; };
  setInterval(() => { phys(); }, 8); setInterval(() => { draw(); tr.requestFrame(); }, cfg.frame || 33);
})();
