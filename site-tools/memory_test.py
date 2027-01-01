#!/usr/bin/env python3
"""Gate memory: the page flies courses it has never seen, also with wind, a picture that breaks off and arrives late.

Every number is another course (course "Unknown course" of the built-in simulator). The clock is turned by hand, so the result does not depend on the machine.
  python site-tools/memory_test.py [--leaflet DIR] [--ort DIR]                     the check: a few courses, clean and in time
  python site-tools/memory_test.py --compare [--seeds 21-32] [--pilot gate|policy] [--kmh 12] [--stick 60]    with and without memory, all kinds of trouble
  python site-tools/memory_test.py --draw docs/images/ai-gate-memory.png           one course from above, both ways
"""
import argparse, asyncio, http.server, json, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
INIT = """(() => { let s = %d; Math.random = () => (s = (s * 16807) %% 2147483647) / 2147483647; })(); navigator.getGamepads = () => []; localStorage.setItem('game', JSON.stringify(%s));"""
FLY = """async ([sec, kmh, net, memory]) => { window.requestAnimationFrame = () => 0; await new Promise(r => setTimeout(r, 60)); document.getElementById('aispd').value = kmh; const m = document.getElementById('aimem'); if (m.checked !== memory) m.click();
  const x0 = GAME.S.x, z0 = GAME.S.z; document.getElementById('ghand').click(); let t = 0; const way = [];
  for (let i = 0; i < sec * 30; i++) { GAME.skip(1 / 30); if (net) for (let k = 0; k < 4000 && COP.busy(); k++) await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }); t += 1 / 30; if (i % 3 === 0) way.push([GAME.S.x, GAME.S.z, COP.state.includes('remembered') ? 1 : 0]); if (GAME.S.state === 'done' || GAME.missed || GAME.crashes || GAME.hits > 20) break; }
  const off = GAME.gates.map(g => Math.min(...COP.mem.gates.map(q => Math.hypot(q.x + x0 - g.x, q.z + z0 - g.z, q.y + 0.08 - g.y)))).sort((a, b) => a - b);
  const l = GAME.laps[0]; return {gates: Math.min(GAME.passed, GAME.gates.length), n: GAME.gates.length, clean: !!l && l.clean && !GAME.missed && !GAME.crashes && !GAME.hits, time: l ? l.t : null, known: off.filter(v => v < 1).length, off: off[off.length >> 1], way, true: GAME.gates.map(g => [g.x, g.z, g.yaw]), map: COP.mem.gates.filter(g => g.n >= 4).map(g => [g.x + x0, g.z + z0, COP.mem.axis(g, {x: g.x - 1, z: g.z - 1})]), say: COP.state}; }"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


def draw(path, old, new):
    import math
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 5.2), facecolor='#14171c', sharex=True, sharey=True)
    for a, r, t in zip(ax, (old, new), ('Without memory', 'With memory')):
        a.set_facecolor('#14171c'); a.set_aspect('equal'); a.grid(color='#262b33', lw=0.6); a.tick_params(colors='#8b93a0', labelsize=8); a.set_xlabel('metres', color='#8b93a0', fontsize=8); [v.set_color('#262b33') for v in a.spines.values()]
        for n, (x, z, yaw) in enumerate(r['true']):
            c, s = 1.45 * math.cos(math.radians(yaw)), 1.45 * math.sin(math.radians(yaw)); a.plot([x - c, x + c], [z + s, z - s], color='#ff8a3c', lw=4, solid_capstyle='butt', label='gate' if n == 0 else None); a.text(x + s * 1.6, z + c * 1.6, str(n + 1), color='#cfd5de', fontsize=9, ha='center', va='center')
        W = r['way']; a.plot([w[0] for w in W], [w[1] for w in W], color='#5aa9ff', lw=1.8, label='flown')
        if t == 'With memory':
            for k, (u, v) in enumerate(zip(W, W[1:])):
                if v[2]: a.plot([u[0], v[0]], [u[1], v[1]], color='#ff5cf0', lw=2.6)
            a.plot([], [], color='#ff5cf0', lw=2.6, label='flown from memory'); a.scatter([m[0] for m in r['map']], [m[1] for m in r['map']], marker='x', s=42, color='#ffffff', lw=1.4, zorder=5, label='remembered place')
        else:
            a.plot(*W[-1][:2], 'o', color='#5aa9ff', ms=6)
        a.set_title(f"{t}: {r['gates']} of {r['n']} gates" + (f", {r['time']:.1f} s, nothing touched" if r['clean'] else ', then lost'), color='#e8ebf0', fontsize=11); a.legend(facecolor='#1c2027', edgecolor='#262b33', labelcolor='#cfd5de', fontsize=8, loc='best')
    fig.tight_layout(); fig.savefig(path, dpi=110, facecolor=fig.get_facecolor()); print(path, old['gates'], old['say'], '|', new['gates'], new['clean'], new['time'])


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_bytes()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            n = self.path.split('?')[0]; net = ROOT / 'ai/models' / n[1:]; body = html if n == '/' else net.read_bytes() if n.endswith('.onnx') and net.is_file() else b''
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if n == '/' else 'application/octet-stream'); self.end_headers(); self.wfile.write(body)

        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); two = asyncio.Semaphore(2)

        async def fly(seed, trouble='none', lag='0', memory=True, pilot='gate', craft='velox', kmh=12, stick=a.stick):
            async with two:
                c = await b.new_context(viewport={'width': 1100, 'height': 700}); q = await c.new_page(); errs = []; q.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await q.add_init_script(INIT % (seed * 31 + 5, json.dumps({'course': 'wild', 'seed': seed, 'trouble': trouble, 'lag': lag, 'craft': craft, 'pilot': pilot, 'stick': stick})))
                if a.leaflet:
                    await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
                if a.ort:
                    await q.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(Path(a.ort) / r.request.url.split('/dist/')[1])))
                await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body='')); await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(300); await q.click('#vgame'); await q.wait_for_timeout(300)
                if pilot != 'gate':
                    await q.wait_for_function("document.getElementById('aipolinfo').textContent.includes('loaded')", timeout=60000)
                if a.eye:
                    await q.evaluate("document.getElementById('aieye').click()"); await q.wait_for_function("document.getElementById('aieyen').textContent === 'ready'", timeout=60000)
                r = await q.evaluate(FLY, [60, kmh, pilot != 'gate' or a.eye, memory]); r['errs'] = errs; r['left'] = await q.evaluate("(() => { const s = () => [document.getElementById('aimax').value, document.getElementById('aimax').max, GAME.bridge.max], a = s(); GAME.stop(); return [a, s().slice(0, 2)]; })()"); await c.close(); return r

        def line(R):
            t = [r['time'] for r in R if r['clean']]; return f"{sum(r['clean'] for r in R)} of {len(R)} clean, {sum(r['gates'] for r in R)} of {sum(r['n'] for r in R)} gates" + (f", {sum(t) / len(t):.1f} s" if t else '')
        if a.draw:
            draw(a.draw, *await asyncio.gather(*[fly(int(a.seeds.split('-')[0]), 'both', '133', m) for m in (False, True)]))
        elif a.compare:
            lo, hi = (a.seeds.split('-') * 2)[:2]; seeds = range(int(lo), int(hi) + 1); print(f"{len(seeds)} courses, {a.pilot}{', gate eye' if a.eye else ''}, {a.craft}, {a.kmh} km/h")
            for name, trouble, lag in (('nothing', 'none', '0'), ('picture breaks off', 'picture', '0'), ('wind', 'wind', '0'), ('133 ms late', 'none', '133'), ('all of it', 'both', '133')):
                if a.rows and name not in a.rows.split(','):
                    continue
                for memory in (True,) if a.eye else (False, True):
                    print(f"{name:20s} {'with memory' if memory else 'without':12s} {line(await asyncio.gather(*[fly(s, trouble, lag, memory, a.pilot, a.craft, a.kmh) for s in seeds]))}", flush=True)
        else:
            R = await asyncio.gather(*[fly(s) for s in (1, 5, 21)]); check(all(r['clean'] for r in R), f'three unknown courses: {line(R)}')
            check(all(r['known'] >= r['n'] - 1 and r['off'] < 0.45 for r in R), f"knows where the gates stand: {sum(r['known'] for r in R)} of {sum(r['n'] for r in R)} to within 1 m, half of them to {max(r['off'] for r in R) * 100:.0f} cm")
            W = await asyncio.gather(*[fly(s, 'both', '133') for s in (1, 5, 21, 22)]); check(sum(r['clean'] for r in W) >= 3, f'the same with wind, picture breaking off and 133 ms late: {line(W)}')
            F = await asyncio.gather(*[fly(s, kmh=30, stick='60') for s in (1, 5, 21, 22)]); t = [r['time'] for r in F if r['clean']]; check(len(t) >= 3 and sum(t) / len(t) < 20, f'60 % stick, only in the simulator: {line(F)}')
            check(all(r['left'] == [['60', '60', 60], ['30', '30']] for r in F) and all(r['left'][0] == ['30', '30', 30] for r in R), 'outside of it the limit is 30 % again')
            check(not any(r['errs'] for r in R + W + F), f"no page errors {[r['errs'] for r in R + W + F if r['errs']][:2]}"); print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED')
        await b.close()
    srv.shutdown(); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--compare', action='store_true'); ap.add_argument('--draw'); ap.add_argument('--rows', help='only these, e.g. "nothing,all of it"'); ap.add_argument('--eye', action='store_true', help='find the gates with the gate eye instead of their colour'); ap.add_argument('--seeds', default='21-32'); ap.add_argument('--pilot', default='gate'); ap.add_argument('--craft', default='velox'); ap.add_argument('--kmh', type=float, default=12); ap.add_argument('--stick', default='30', help='30 or 60 percent')
    sys.exit(asyncio.run(main(ap.parse_args())))
