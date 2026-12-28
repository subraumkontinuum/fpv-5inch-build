#!/usr/bin/env python3
"""The page flies: detection + steering + throttle as a closed loop against a drawn stand-in for Liftoff (closed_loop_sim.js).

Reports per track: gates passed / hit / missed, how well the detection matches the true gate, frame rate and CPU time.
  python site-tools/closed_loop_test.py [--leaflet DIR] [--seconds 25] [--tracks straight,slalom,updown,oval] [--page FILE] [--report]
--report only prints (for comparing versions); without it the run fails when fewer gates are passed than expected.
"""
import argparse, asyncio, http.server, json, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
NEED = {'straight': 4, 'slalom': 3, 'updown': 3, 'oval': 4}


async def fly(p, a, track, page_html):
    b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = await b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.add_init_script(f"window.__simcfg = {json.dumps({'track': track, **json.loads(a.cfg)})};\n" + (ROOT / 'site-tools/closed_loop_sim.js').read_text())
    if a.leaflet:
        await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
    await pg.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body=''))
    await pg.goto(f'http://localhost:{a.port}/'); await pg.wait_for_timeout(1000)
    await pg.click('#vwin'); await pg.wait_for_timeout(1200)
    if await pg.query_selector('#aifind') and not a.pick:
        await pg.select_option('#aimode', 'gate'); await pg.click('#aifind'); await pg.wait_for_timeout(600)
    else:
        await pg.select_option('#aimode', a.mode)
        await pg.evaluate("COP.hsv = [19, 0.92, 0.9]; document.getElementById('aion').disabled = false")
    await pg.evaluate("for (const id of ['aisend', 'aithr']) { const e = document.getElementById(id); if (!e.checked) e.click(); }")
    await pg.evaluate("([t, f]) => { for (const [id, v] of [['camtilt', t], ['camfov', f]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change')); } }", [a.camtilt or json.loads(a.cfg).get('tilt', 30), json.loads(a.cfg).get('fov', 120)])
    if a.speed:
        await pg.evaluate(f"document.getElementById('aispd').value = {a.speed}")
    c = await pg.context.new_cdp_session(pg); await c.send('Performance.enable')
    m0 = {m['name']: m['value'] for m in (await c.send('Performance.getMetrics'))['metrics']}
    await pg.click('#aion')
    err = []; seen = tot = 0
    for _ in range(a.seconds * 5):
        await pg.wait_for_timeout(200)
        r = await pg.evaluate("(() => { const L = COP.last, t = SIMQ.truth; return {t, f: !!(L && L.found && !L.coast), n: L && [L.nx, L.ny], c: SIMQ.crashed, done: SIMQ.next >= SIMQ.gates.length}; })()")
        if r['t'] and abs(r['t'][0]) < 0.9 and abs(r['t'][1]) < 0.9 and 1.5 < r['t'][2] < 25:
            tot += 1
            if r['f']:
                seen += 1; err.append(max(abs(r['n'][0] - r['t'][0]), abs(r['n'][1] - r['t'][1])))
        if r['c'] or (r['done'] and track != 'oval'):
            break
    m1 = {m['name']: m['value'] for m in (await c.send('Performance.getMetrics'))['metrics']}
    T = m1['Timestamp'] - m0['Timestamp']
    s = await pg.evaluate("({p: SIMQ.passed, h: SIMQ.hits, m: SIMQ.missed, c: SIMQ.crashed, log: SIMQ.log, fps: COP.fps, ms: COP.ms, st: COP.state})")
    if a.shot:
        await pg.screenshot(path=f'{a.shot}-{track}.png')
    err.sort()
    print(f"{track:9s} passed {s['p']} hit {s['h']} missed {s['m']}{' CRASHED' if s['c'] else ''} in {T:.0f} s | gate seen {100 * seen / max(1, tot):.0f} % of {tot}, "
          f"off by {err[len(err) // 2] if err else 9:.3f} (median, of half a picture) | {s['fps']:.0f} looks/s, {s['ms']:.1f} ms | "
          f"page busy {100 * (m1['TaskDuration'] - m0['TaskDuration']) / T:.0f} % (script {100 * (m1['ScriptDuration'] - m0['ScriptDuration']) / T:.0f} %) | {s['st']}")
    if a.verbose:
        print('   ', s['log'])
    await b.close()
    return s, errs


async def main(a):
    html = Path(a.page).read_bytes()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if self.path == '/' else 404); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers()
            if self.path == '/':
                self.wfile.write(html)

        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); a.port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
    bad = []
    async with async_playwright() as p:
        for t in a.tracks.split(','):
            s, errs = await fly(p, a, t, html)
            if not a.report and (s['p'] < NEED[t] or s['c']):              # a slow test machine can spoil one flight: one more try
                s, errs = await fly(p, a, t, html)
            if errs:
                bad.append(f'{t}: page errors {errs[:3]}')
            if s['p'] < NEED[t] or s['c']:
                bad.append(f"{t}: {s['p']} gates, expected {NEED[t]}")
    if a.report:
        return 0
    print('FAILED: ' + '; '.join(bad) if bad else 'ALL OK')
    return 1 if bad else 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--leaflet'); ap.add_argument('--seconds', type=int, default=25); ap.add_argument('--tracks', default='straight,slalom,updown,oval')
    ap.add_argument('--page', default=str(ROOT / 'tools/live_telemetry.html')); ap.add_argument('--report', action='store_true'); ap.add_argument('--shot'); ap.add_argument('--verbose', action='store_true')
    ap.add_argument('--cfg', default='{}', help='JSON for the stand-in: color, w, h, fov, tilt, frame'); ap.add_argument('--speed', type=int); ap.add_argument('--camtilt', type=int, help='camera tilt set in the page (default: the right one)')
    ap.add_argument('--mode', default='gate'); ap.add_argument('--pick', action='store_true', help='set the colour by hand instead of "Find gate"')
    sys.exit(asyncio.run(main(ap.parse_args())))
