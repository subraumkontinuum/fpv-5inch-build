#!/usr/bin/env python3
"""ai/gamesim.py is the same world as the built-in simulator of the page: same courses, same craft, same flight.

Takes the flight code out of tools/live_telemetry.html, runs it in Node with the same stick movements and compares the flight paths.
"""
import json, math, re, subprocess, sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ai'))
import gamesim as G  # noqa: E402
from learn import Net  # noqa: E402

html = (ROOT / 'tools/live_telemetry.html').read_text(encoding='utf-8')
game = html[html.index('<script id="gs-game">'):]


def part(start, end):
    i = game.index(start)
    return game[i:game.index(end, i)]


js = "const D2R = Math.PI / 180, cl = (v, a) => Math.max(-a, Math.min(a, v)), cl01 = v => Math.max(0, Math.min(1, v)), hyp = Math.hypot, opt = {mode: 'angle', course: 'oval'}; let gates = [], hit = null; const X = {}, coach = {on: false}; const crash = w => { hit = w; }, gatePassed = () => {};\n" \
    + part('const CRAFT =', 'const COL =') + part('const norm =', 'function reset(') + part('function turn(', '// ---- laps') .split('function crash')[0].split('// ---- practising')[0] + """
const job = JSON.parse(require('fs').readFileSync(0)), out = [];
for (const [craft, sticks, mode] of job.runs) { opt.mode = mode; const C = CRAFT[craft], S = {x: 0, y: 3, z: 0, ...pose(0), vx: 0, vy: 0, vz: 0, wr: 0, wp: 0, wy: 0, T: 9.81, bat: 4, next: 0, st: {}}, path = []; C.p = Math.log(1 / C.tw) / Math.log(C.hov); gates = [{x: 900, y: 2, z: 900, yaw: 0}]; hit = null;
  for (const [ail, ele, thr, rud] of sticks) { gates[0].x = S.x + 90; gates[0].z = S.z + 90; let a = 1 / 30; while (a > 1e-6) { const h = Math.min(a, 1 / 400); step(S, C, {ail, ele, rud, thr: thr * 100, acro: mode === 'acro'}, h); a -= h; } path.push([S.x, S.y, S.z, ...S.F, ...S.U]); } out.push(path); }
const c = {}; for (const k in COURSES) if (!COURSES[k].cube && !COURSES[k].room && !COURSES[k].gow && k !== 'wild') c[k] = {loop: !!COURSES[k].loop, gates: COURSES[k].gates}; console.log(JSON.stringify({c, CRAFT, IN, OUT, DEEP, out}));"""

# a flight with smooth random sticks, recorded in gamesim
runs, paths = [], []
for craft, mode in [(c, m) for m in ('angle', 'acro') for c in G.CRAFT]:
    s = G.Sim(1, mode=mode, randomise=False, course='straight', craft=craft, seed=3, noise=False)
    s.gates[:] = 900; s.gates[..., 1] = 2; s.reset = lambda m: None
    s.pos[:] = torch.tensor([0, 3.0, 0]); s.vel[:] = 0; s.T[:] = 1; hov = float(G.hover(s.par)[0]) * 2 - 1; s.out[:, 2] = hov; s.queue[..., 2] = hov
    gen, a, log, path = torch.Generator().manual_seed(5), torch.zeros(4), [], []
    for i in range(240):
        a = 0.92 * a + 0.08 * torch.randn(4, generator=gen) * 4; act = a.clone()
        if mode == 'acro':                                              # keep it roughly upright, otherwise it tumbles
            act[0], act[1] = a[0] * 0.6 + 2 * float(s.R[0, 1]), a[1] * 0.6 + 2 * float(s.F[0, 1])
        act[2] = hov + 0.12 * (3 - float(s.pos[0, 1])) - 0.1 * float(s.vel[0, 1]) + 0.05 * a[2]
        s.step(act[None]); log.append(s.queue[0, G.BACK - 1 - int(s.delay[0])].tolist()); path.append([*s.pos[0].tolist(), *s.F[0].tolist(), *s.U[0].tolist()])
    runs.append([craft, log, mode]); paths.append(path)
r = subprocess.run(['node', '-e', js], input=json.dumps({'runs': runs}), capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-1500:]
r = json.loads(r.stdout)

assert (r['IN'], r['OUT'], r['DEEP']) == (G.IN, G.OUT, G.DEEP), 'gate size differs'
for k, c in r['CRAFT'].items():
    assert tuple(c[x] for x in ('full', 'ex', 'idle', 'sag', 'up', 'down', 'axial', 'k', 'q', 'r')) == G.CRAFT[k][:10], f'craft {k} differs'
assert list(r['c']) == G.NAMES, 'other courses'
for k, c in r['c'].items():
    loop, gs = G.COURSES[k]; assert loop == c['loop'] and len(gs) == len(c['gates']), k
    for a, b in zip(gs, c['gates']):
        assert max(abs(x - y) for x, y in zip(a[:3], b)) < 1e-6 and abs(math.sin(a[3] - math.radians(b[3]))) < 1e-6, f'{k}: gate {a} / {b}'
for (craft, _, mode), p, q in zip(runs, paths, r['out']):
    way = sum(math.dist(p[i][:3], p[i - 1][:3]) for i in range(1, len(p))); d = max(math.dist(a[:3], b[:3]) for a, b in zip(p, q)); turned = max(math.dist(a[3:6], b[3:6]) for a, b in zip(p, q))
    print(f'{craft} {mode}: {way:.0f} m of flight in 8 s, at most {d:.2f} m and {math.degrees(turned):.1f} deg apart'); assert way > 10 and d < 0.03 * way and turned < 0.1, 'the flight models differ'

G.LATE = True                                                    # late sticks: soon() must land where the quad really is when the next stick arrives
s = G.Sim(64, seed=4, course='race'); s.reset = lambda m: None; s.gates[:] = 900; s.pos[:, 1] = 30
for _ in range(12):
    s.step(torch.rand(64, 4) * 2 - 1)
s.pos[:, 1] += 40; g = G.soon(s); far = 0.0
for j in range(5):
    m = s.delay == j; far = max(far, float((s.pos - g.pos).norm(dim=1)[m].max()), float((s.F - g.F).norm(dim=1)[m].max())); s.step(torch.rand(64, 4) * 2 - 1)
assert far < 1e-3, f'looking ahead is off by {far}'
v = s.obs(); assert v[0].shape == (64, 3, 48, 64) and v[1].shape == (64, 38); print(f'late sticks ok: looking ahead 0 to 130 ms is {far * 1000:.2f} mm off'); G.LATE = False

s = G.Sim(48, seed=2); got = bad = 0                                 # the teacher gets round, the network fits the observation
for _ in range(240):
    _, _, _, i = s.step(G.teacher(s, 5.0)); got += int(i['got'].sum()); bad += int((i['crash'] | i['gone']).sum())
m, v = s.obs(); a = Net(s.state().shape[1])(m.float(), v); assert a.shape == (48, 4) and m.shape == (48, 3, 48, 64) and v.shape == (48, 18)
assert got > 40 and bad < got * 0.08, (got, bad)
print(f'gamesim ok: teacher flew {got} gates, {bad} lost')

# ---- the cube: same size, same routes, same distances to the pipes, same picture size
import cubesim as Q  # noqa: E402
js = "const D2R = Math.PI / 180, cl01 = v => Math.max(0, Math.min(1, v)), hyp = Math.hypot, opt = {course: 'cube-spin'};\n" + part('const LOOP =', 'const IN =') + """
SOL = {pipes: PIPES, joints: CORNERS, r: PIPE, j: JOINT}; const pts = JSON.parse(require('fs').readFileSync(0)), o = {EDGE, MID, PIPE, JOINT, near: pts.map(p => near(...p).d), r: {}};
for (const k in COURSES) if (COURSES[k].cube) o.r[k] = {gates: COURSES[k].gates, turns: COURSES[k].turns, line: route(COURSES[k])}; console.log(JSON.stringify(o));"""
pts = (torch.rand(300, 3, generator=torch.Generator().manual_seed(1)) * 1.2 - 0.6 + torch.tensor([0, Q.MID, 0]))
r = subprocess.run(['node', '-e', js], input=json.dumps(pts.tolist()), capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1500:]; r = json.loads(r.stdout)
assert all(abs(a - b) < 1e-9 for a, b in ((r['EDGE'], Q.EDGE), (r['MID'], Q.MID), (r['PIPE'], Q.PIPE), (r['JOINT'], Q.JOINT))), 'cube size differs'
c = Q.Cube(24, randomise=False, seed=1); d = (c.gap(pts) - torch.tensor(r['near'])).abs().max(); assert d < 1e-4, f'distance to the pipes differs by {d}'
assert list(r['r']) == Q.NAMES, 'other cube routes'
for k, x in r['r'].items():
    assert x['turns'] == Q.ROUTES[k][1] and all(abs(a - b) < 1e-6 for g, h in zip(x['gates'], Q.COURSES[k][1]) for a, b in zip([*g[:3], math.radians(g[3])], h)), k
    a, b = torch.tensor(x['line']), Q.line(k)[:, :2]; assert a.shape == b.shape and (a - b).abs().max() < 0.005, f'{k}: the line differs'
got = bad = 0
for _ in range(240):
    _, _, _, i = c.step(Q.teacher(c, 6.0)); got += int(i['got'].sum()); bad += int((i['crash'] | i['gone']).sum())
m, v = c.obs(); a = Net(c.state().shape[1])(m.float(), v); assert a.shape == (24, 4) and got > 150 and bad == 0, (got, bad)
print(f'cubesim ok: same cube as the page, teacher flew {got} sides, {bad} lost')
