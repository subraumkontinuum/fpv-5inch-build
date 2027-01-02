// ---- what a stick does on a real quad. Betaflight bends it: in Angle mode the tilt follows the rate curve (angle_limit x rate / highest rate), so 30 % stick is far less than 30 % of the tilt.
// Checked in the blackbox logs of the Meteor75 (2026-12-29): tilt right to about 1 degree, turning to 2 %, thrust to 7 %. Liftoff and the courses outdoors of the simulator: a stick is its share of the tilt
const FEEL = window.FEEL = (() => {
const cl = (v, a) => Math.max(-a, Math.min(a, v));
// stick, yaw: rates of the type ACTUAL [in the middle, at the end (deg/s), expo]; thr: [thr_mid, thr_hover, expo]; more: measured tilt against angle_limit; quick (1/s), lag (s): how fast the tilt follows; cap: AI sticks at most
// acro: the rates of its own profile for Acro (config/meteor75-pro-ii/setup.txt, rateprofile 1)
const QUADS = {whoop: {craft: 'meteor', stick: [70, 600, 0], yaw: [70, 550, 0], thr: [0.25, 0.18, 0], more: 1.08, quick: 14, lag: 0.05, acro: {stick: [100, 750, 0.2], yaw: [100, 600, 0]}}, five: {craft: 'velox', stick: [40, 670, 0], yaw: [70, 670, 0], thr: [0.5, 0.5, 0.5], more: 1, quick: 14, lag: 0.05, acro: {stick: [40, 670, 0], yaw: [70, 670, 0]}}};
const rate = (v, [mid, end, e]) => v * mid + Math.max(0, end - mid) * Math.abs(v) * (v ** 5 * e + v * (1 - e));
const back = (y, f) => { let a = -1, b = 1; for (let i = 0; i < 22; i++) { const m = (a + b) / 2; if (f(m) < y) a = m; else b = m; } return (a + b) / 2; };
const gas = (x, [mid, hover, e]) => { x = Math.max(0, Math.min(1, x)); const lo = x < mid, t = lo ? x / mid : (x - mid) / (1 - mid), a = lo ? 0 : hover, c = lo ? hover : 1, b = lo ? hover * 0.5 * (1 + e) : 1 + (hover - 1) * 0.5 * (1 + e); return (1 - t) * (1 - t) * a + 2 * t * (1 - t) * b + t * t * c; };
const share = (v, q) => rate(cl(v, 1), q.stick) / q.stick[1];
return {QUADS, gas, of: p => QUADS[p && +p.cells === 1 ? 'whoop' : 'five'],
  // sticks in percent -> what the quad makes of them: roll and pitch in percent of the tilt, yaw in degrees a second, throttle -100 to 100. In Acro roll and pitch are turn rates (wr, wp) as well
  does: (s, q, acro = false) => ({acro, ...(acro ? {wr: rate(cl(s.ail / 100, 1), q.acro.stick), wp: rate(cl(s.ele / 100, 1), q.acro.stick)} : {}), ail: 100 * share(s.ail / 100, q), ele: 100 * share(s.ele / 100, q), wy: rate(cl(s.rud / 100, 1), acro ? q.acro.yaw : q.yaw), thr: 200 * gas((s.thr + 100) / 200, q.thr) - 100}),
  // the other way round: the stick for a share of the tilt, for a turn rate, for a throttle
  tilt: (x, q) => 100 * back(cl(x / 100, 1), v => share(v, q)), turn: (w, q) => 100 * back(w, v => rate(v, q.yaw)), lift: (x, q) => 100 * back((x + 100) / 200, v => gas((v + 1) / 2, q.thr)),
  share: (v, q) => share(v / 100, q)}; })();
