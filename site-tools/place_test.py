#!/usr/bin/env python3
"""Own place from the picture (script gs-place): the AI flies unknown courses without being told where, how high or how fast it is.

The simulator only tells it what the Meteor75's radio link brings: the sticks that were sent, volts, and its attitude once a second, late and a little wrong.
With --sense lens its picture is bent like the one of an FPV camera as well; that, too, it has to find out by itself.
The clock is turned by hand. Every number is another course; those used while building the filter were 1 to 12.
  python site-tools/place_test.py [--leaflet DIR] [--ort DIR]                      the check: a few courses, also with everything assumed about the quad wrong
  python site-tools/place_test.py --compare [--seeds 21-32] [--wrong 1] [--sense lens] [--craft meteor] [--rows "wind;all of it"]      the table of docs/43-ai-technology.md
  python site-tools/place_test.py --draw docs/images/ai-own-place.png --seeds 21           one flight from above
"""
import argparse, asyncio, http.server, json, statistics, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).parent))
from memory_test import INIT

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
ROWS = [('nothing', 'none', '0'), ('picture breaks off', 'picture', '0'), ('wind', 'wind', '0'), ('133 ms late', 'none', '133'), ('all of it', 'both', '133'), ('analog picture', 'analog', '0'), ('all of it, analog', 'both analog', '133')]
# what the filter assumes is wrong, another way in every flight: thrust 15 %, drag 40 %, response 25 %, delay 30 ms, camera 2 degrees of tilt and 4 of field of view
WRONG = """(K => { let q = GAME.opt.seed * 104729 + 11; const r = () => { q = (q * 48271) % 2147483647; return q / 2147483647 * 2 - 1; }; for (let i = 0; i < 5; i++) r(); const M = GAME.model();
  COP.wrong = {full: M.full * (1 + .15 * K * r()), k: M.k * (1 + .4 * K * r()), q: M.q * (1 + .4 * K * r()), quick: M.quick * (1 + .25 * K * r()), lag: M.lag * (1 + .5 * K * Math.abs(r())), axial: M.axial * (1 + .3 * K * r())}; COP.wrongDelay = .03 * K * r();
  const dt = 2 * K * r(), df = 4 * K * r(), L = COP.look; COP.look = () => { CAM.tilt += dt; CAM.fov += df; try { L(); } finally { CAM.tilt -= dt; CAM.fov -= df; } }; })"""
FLY = """async ([sec, kmh, wrong, air]) => { window.requestAnimationFrame = () => 0; await new Promise(r => setTimeout(r, 60)); document.getElementById('aispd').value = kmh; if (wrong) (%s)(wrong);
  if (air) { const k = (t, c) => document.body.dispatchEvent(new KeyboardEvent(t, {code: c, bubbles: true})); k('keydown', 'KeyW'); GAME.skip(1.1); k('keyup', 'KeyW'); k('keydown', 'ArrowUp'); GAME.skip(0.5); k('keyup', 'ArrowUp'); GAME.skip(0.2); }
  document.getElementById('ghand').click(); const c = Math.cos(Math.atan2(GAME.S.F[0], GAME.S.F[2])), s = Math.sin(Math.atan2(GAME.S.F[0], GAME.S.F[2])), near = []; let told = false;
  for (let i = 0; i < sec * 30; i++) { GAME.skip(1 / 30); if (GAME.opt.pilot !== 'gate') for (let j = 0; j < 4000 && COP.busy(); j++) await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); });
    const S = GAME.S, F = COP.own, T = COP.mem.target, G = T && F.gates.find(q => q.id === T.id), g = GAME.gates[S.next]; const d = GAME.tele(); if (d.lat != null || d.alt != null || d.vspd != null || d.gspd_kmh != null) told = true;
    if (F.on && G && g) { const w = F.gate(G), ax = w.x - F.pose.x, az = w.z - F.pose.z, off = Math.hypot(ax * c + az * s - (g.x - S.x), -ax * s + az * c - (g.z - S.z)); if (off < 5) near.push([Math.hypot(ax, az), off]); }
    if (S.state === 'done' || GAME.missed || GAME.crashes || GAME.hits > 20) break; }
  const l = GAME.laps[0]; return {gates: Math.min(GAME.passed, GAME.gates.length), n: GAME.gates.length, clean: !!l && l.clean && !GAME.missed && !GAME.crashes && !GAME.hits, time: l ? l.t : null, near, told, say: COP.state, seen: document.getElementById('aiseet').textContent, cam: COP.own.camera(), says: document.getElementById('aicam').textContent}; }""" % WRONG


# the same flight three times: where it really was, where the filter believed it was, and where the sent sticks alone would put it
WAY = """async ([wrong]) => { window.requestAnimationFrame = () => 0; await new Promise(r => setTimeout(r, 60)); (%s)(wrong); const B = PLACE.make(), L = COP.own.look, O = COP.own.told, R = COP.own.reset; const way = [], x0 = GAME.S.x, z0 = GAME.S.z;
  COP.own.reset = o => { R(o); B.reset(o); }; COP.own.told = (t, u) => { O(t, u); B.told(t, u); }; COP.own.look = (t, old, o) => { const r = L(t, old, o); B.craft = COP.own.craft; B.delay = COP.own.delay; B.look(t, old, {...o, hit: null, d: {...o.d, pitch: null}}); return r; };
  document.getElementById('aispd').value = 12; document.getElementById('ghand').click(); let shot = null; for (let i = 0; i < 1800; i++) { GAME.skip(1 / 30); const S = GAME.S, F = COP.own; if (F.pose && i %% 3 === 0) way.push([S.x, S.z, F.pose.x + x0, F.pose.z + z0, B.pose.x + x0, B.pose.z + z0]); if (i === 150) { const c = document.getElementById('aimask'), e = document.createElement('canvas'); e.width = 960; e.height = 540; const g = e.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(GAME.eye, 0, 0, 960, 540); const a = e.toDataURL(); g.drawImage(c, 0, 0, 960, 540); shot = [a, e.toDataURL()]; } if (S.state === 'done' || GAME.missed || GAME.crashes) break; }
  return {way, shot, true: GAME.gates.map(g => [g.x, g.z, g.yaw]), map: COP.own.gates.filter(q => q.n > 20).map(q => COP.own.gate(q)).map(g => [g.x + x0, g.z + z0, g.yaw]), clean: !!GAME.laps[0] && GAME.laps[0].clean, gates: GAME.passed}; }""" % WRONG


def draw(path, r):
    import base64, io, math
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
    fig = plt.figure(figsize=(12, 5.6), facecolor='#14171c'); ax = fig.add_axes([0.03, 0.09, 0.50, 0.87]); ax.set_facecolor('#14171c'); ax.set_aspect('equal'); ax.grid(color='#262b33', lw=0.6); ax.tick_params(colors='#8b93a0', labelsize=9); ax.set_xlabel('metres', color='#8b93a0', fontsize=10); [v.set_color('#262b33') for v in ax.spines.values()]
    W = r['way']
    for n, (x, z, yaw) in enumerate(r['true']):
        c, s = 1.45 * math.cos(math.radians(yaw)), 1.45 * math.sin(math.radians(yaw)); ax.plot([x - c, x + c], [z + s, z - s], color='#ff8a3c', lw=5, solid_capstyle='butt', label='gate' if n == 0 else None); ax.text(x + s * 1.7, z + c * 1.7, str(n + 1), color='#cfd5de', fontsize=11, ha='center', va='center')
    for n, (x, z, yaw) in enumerate(r['map']):
        c, t = 1.45 * math.cos(yaw), 1.45 * math.sin(yaw); ax.plot([x - c, x + c], [z + t, z - t], color='#4fe3ff', lw=2.4, solid_capstyle='butt', label='gate on its own map' if n == 0 else None)
    ax.plot([w[4] for w in W], [w[5] for w in W], color='#8b93a0', lw=1.6, ls=(0, (4, 3)), label='from the sent sticks alone'); ax.plot([w[0] for w in W], [w[1] for w in W], color='#ffffff', lw=3.4, label='where it really flew'); ax.plot([w[2] for w in W], [w[3] for w in W], color='#4fe3ff', lw=1.6, label='where the filter believes it is')
    xs = [w[0] for w in W] + [g[0] for g in r['true']]; zs = [w[1] for w in W] + [g[1] for g in r['true']]; ax.set_xlim(min(xs) - 5, max(xs) + 22); ax.set_ylim(min(zs) - 4, max(zs) + 5)
    ax.legend(facecolor='#1c2027', edgecolor='#262b33', labelcolor='#cfd5de', fontsize=10, loc='lower right')
    for k, (img, t) in enumerate(zip(r['shot'], ('What it gets: a noisy picture, bent by the lens', 'Magenta: gate colour. Blue: where it expects the frame'))):
        a = fig.add_axes([0.555, 0.535 - 0.485 * k, 0.43, 0.42]); a.imshow(Image.open(io.BytesIO(base64.b64decode(img.split(',')[1])))); a.axis('off'); a.set_title(t, color='#e8ebf0', fontsize=10.5, loc='left')
    fig.savefig(path, dpi=110, facecolor=fig.get_facecolor()); print(path, r['gates'], r['clean'], f"at most {max(math.hypot(w[0] - w[2], w[1] - w[3]) for w in W):.2f} m beside the truth, the sticks alone {max(math.hypot(w[0] - w[4], w[1] - w[5]) for w in W):.1f} m")


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_bytes()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            n = self.path.split('?')[0]; net = ROOT / 'ai/models' / n.rsplit('/', 1)[-1]; body = html if n == '/' else net.read_bytes() if n.endswith('.onnx') and net.is_file() else b''
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if n == '/' else 'application/octet-stream'); self.end_headers(); self.wfile.write(body)

        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); two = asyncio.Semaphore(2)

        async def fly(seed, trouble='none', lag='0', sense='whoop', wrong=0, craft='velox', course='wild', pilot='gate', mode='angle', air=False, sec=60, twice=False):
            async with two:
                c = await b.new_context(viewport={'width': 1100, 'height': 700}); q = await c.new_page(); errs = []; q.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await q.add_init_script(INIT % (seed * 31 + 5, json.dumps({'course': course, 'seed': seed, 'trouble': trouble, 'lag': lag, 'craft': craft, 'pilot': pilot, 'mode': mode, 'sense': sense})))
                if a.leaflet:
                    await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
                if a.ort:
                    await q.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(Path(a.ort) / r.request.url.split('/dist/')[1])))
                await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u or 'github.io' in u, lambda r: r.fulfill(status=404, body='')); await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(300); await q.click('#vgame'); await q.wait_for_timeout(300)
                for k, v in (('trouble', trouble), ('sense', sense), ('lag', lag), ('craft', craft)):
                    assert await q.evaluate(f'GAME.opt.{k}') == v, f'the page does not know {k} = {v}'
                if pilot != 'gate':
                    await q.wait_for_function("document.getElementById('aipolinfo').textContent.includes('loaded')", timeout=60000)
                r = await (q.evaluate(WAY, [wrong]) if a.draw else q.evaluate(FLY, [sec, a.kmh, wrong, air])); r['errs'] = errs
                if twice:                                       # back to the start: what does it still know about its camera?
                    r['start'] = await q.evaluate("() => { document.getElementById('greset').click(); for (let i = 0; i < 12; i++) GAME.skip(1 / 30); return COP.own.camera(); }")
                await c.close(); return r

        def line(R):
            t = [r['time'] for r in R if r['clean']]; return f"{sum(r['clean'] for r in R)} of {len(R)} clean, {sum(r['gates'] for r in R)} of {sum(r['n'] for r in R)} gates" + (f", {sum(t) / len(t):.1f} s" if t else '')

        def off(R, lo, hi):
            e = sorted(x[1] for r in R for x in r['near'] if lo <= x[0] < hi); return statistics.median(e) * 100, e[int(len(e) * 0.95)] * 100
        if a.draw:
            draw(a.draw, await fly(int(a.seeds.split('-')[0]), 'analog', sense='lens', wrong=1))
        elif a.compare:
            lo, hi = (a.seeds.split('-') * 2)[:2]; seeds = range(int(lo), int(hi) + 1); print(f'{len(seeds)} courses, {a.craft}, {a.kmh:g} km/h, told: {a.sense}, assumptions wrong x {a.wrong:g}')
            for name, trouble, lag in ROWS:
                if a.rows and name not in a.rows.split(';'):
                    continue
                R = await asyncio.gather(*[fly(s, trouble, lag, a.sense, a.wrong, a.craft) for s in seeds]); print(f'{name:20s} {line(R)}' + (f", to the next gate from 3 to 6 m: {off(R, 3, 6)[0]:.0f} cm off, 95 % {off(R, 3, 6)[1]:.0f} cm" if a.sense != 'full' else ''), flush=True)
        else:
            R = await asyncio.gather(*[fly(s) for s in (1, 5, 21)]); check(not any(r['told'] for r in R), 'the page is told no place, height or speed'); check(all(r['clean'] for r in R), f'three unknown courses: {line(R)}')
            m, w = off(R, 0, 3); check(m < 6 and w < 25, f'at the gate it knows its place to {m:.0f} cm, 95 % {w:.0f} cm'); check(all('Place' in r['seen'] for r in R), f"the page says so: {R[0]['seen']}")
            W = await asyncio.gather(*[fly(s, 'both', '133', wrong=1) for s in (1, 5, 21, 22)]); check(sum(r['clean'] for r in W) >= 3 or sum(r['gates'] for r in W) >= 36, f'wind, picture breaking off, 133 ms late, and everything assumed about the quad is wrong: {line(W)}')
            B = await asyncio.gather(*[fly(s, sense='lens', wrong=1, twice=s == 471) for s in (471, 472, 473)]); check(sum(r['clean'] for r in B) >= 2 and sum(r['gates'] for r in B) >= 27, f'a lens that bends lines, and nobody tells it: {line(B)}')
            bend = [r['cam']['bend'] for r in B if r['cam']]; check(len(bend) == 3 and all(abs(v - 0.5) < 0.12 for v in bend), f"it finds out how much: {', '.join(f'{v:.2f}' for v in bend)} (right: 0.50), the page says: {B[0]['says']}"); k = B[0]['start']; check(k and abs(k['bend'] - 0.5) < 0.15, f"and still knows it at the next start: {k and round(k['bend'], 2)}")
            N = await asyncio.gather(*[fly(s, 'analog', craft='meteor') for s in (2, 3)]); check(all(r['clean'] for r in N), f'Meteor75 with a noisy analog picture: {line(N)}')
            K = [await fly(4, air=True)]; check(K[0]['clean'], f'handed over in flight: {line(K)}'); L = [await fly(1, course='oval', sec=130)]; check(L[0]['clean'], f'oval, several laps: {line(L)}')
            if a.ort:
                P = await asyncio.gather(*[fly(1, course='slalom', pilot='policy', mode=m) for m in ('angle', 'acro')]); check(all(r['clean'] for r in P), f'the trained networks (Angle, Acro) on the slalom: {line(P)}'); R += P
            F = [await fly(1, sense='full')]; check(F[0]['told'] and F[0]['clean'] and not F[0]['near'], 'with a position from the simulator the filter stays out of it')
            E = [e for r in R + W + B + N + K + L + F for e in r['errs']]; check(not E, f'no page errors {E[:2]}'); print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED')
        await b.close()
    srv.shutdown(); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--compare', action='store_true'); ap.add_argument('--draw', help='picture for the docs'); ap.add_argument('--seeds', default='21-32'); ap.add_argument('--rows'); ap.add_argument('--wrong', type=float, default=0); ap.add_argument('--sense', default='whoop'); ap.add_argument('--craft', default='velox'); ap.add_argument('--kmh', type=float, default=12)
    sys.exit(asyncio.run(main(ap.parse_args())))
