#!/usr/bin/env python3
"""Gate eye: from the game window to labelled pictures, and from pictures to flying without a colour.

1. The page flies the drawn stand-in for Liftoff and saves pictures with the quad's place (page -> tools/gate_pictures.py). The camera
   angle and FOV written into the page are wrong on purpose. ai/gate_eye.py has to find the real ones and draw the gates in.
2. With ai/models/gate-eye.onnx: the page flies the same tracks with grey gates, which the colour marker cannot tell from the rest.

  python site-tools/gate_eye_test.py [--leaflet DIR] [--ort DIR] [--keep DIR]
"""
import argparse, asyncio, http.server, json, math, sys, tempfile, threading
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / 'ai'), str(ROOT / 'tools')]
import gate_eye, gate_pictures
FAIL = []
TAP = """(() => { const f = window.fetch; window.fetch = (u, o) => String(u) === '/gate-picture' ? savePicture(performance.now(), o.body).then(r => new Response(r)) : f(u, o);
  setInterval(() => { if (window.SIMQ) savePose(performance.now(), [SIMQ.x, SIMQ.y, SIMQ.z, SIMQ.yaw, SIMQ.pitch, SIMQ.roll]); }, 15); })();"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


async def fly(b, a, port, cfg, seconds, pics=None, eye=False, size=2.9):
    c = await b.new_context(viewport={'width': 1500, 'height': 950}); q = await c.new_page(); errs = []; q.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await q.add_init_script(f'window.__simcfg = {json.dumps(cfg)};\n' + (ROOT / 'site-tools/closed_loop_sim.js').read_text())
    if pics:
        now = [0.0]; pics.clock = lambda: now[0]

        def pose(t, p): now[0] = t / 1000; pics.pose(now[0], p[:3], p[3] % 360, p[4], p[5])

        def picture(t, body): now[0] = t / 1000; return json.dumps(pics.picture(json.loads(body)))
        await q.expose_function('savePose', pose); await q.expose_function('savePicture', picture); await q.add_init_script(TAP)
    if a.leaflet:
        await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
    if a.ort:
        await q.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(Path(a.ort) / r.request.url.split('/dist/')[1])))
    await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body='')); await q.goto(f'http://localhost:{port}/'); await q.wait_for_timeout(800)
    await q.evaluate("([t, f]) => { for (const [id, v] of [['camtilt', t], ['camfov', f]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change')); } }", [cfg.get('page_tilt', 30), cfg.get('page_fov', 120)])
    await q.click('#vwin'); await q.wait_for_timeout(1000); await q.select_option('#aimode', 'gate'); tick = "ids => { for (const i of ids) { const e = document.getElementById(i); if (!e.checked) e.click(); } }"
    await q.evaluate(f"document.getElementById('aigsize').value = {size}; document.getElementById('aispd').value = {cfg.get('kmh', 12)}")
    if eye:
        await q.evaluate(tick, ['aieye']); await q.wait_for_function("document.getElementById('aieyen').textContent === 'ready'", timeout=60000)
    await q.click('#aifind'); await q.wait_for_timeout(400); await q.evaluate(tick, ['aisend', 'aithr'] + (['aipics'] if pics else [])); on = await q.evaluate("!document.getElementById('aion').disabled")
    if on:
        await q.click('#aion')
    for _ in range(seconds * 4):
        await q.wait_for_timeout(250)
        if await q.evaluate("SIMQ.crashed || (SIMQ.next >= SIMQ.gates.length && __simcfg.track !== 'oval')"):
            break
    r = await q.evaluate("({passed: SIMQ.passed, hits: SIMQ.hits, missed: SIMQ.missed, crashed: SIMQ.crashed, gates: SIMQ.gates, ms: COP.eye.ms, fps: COP.fps, say: COP.state, note: document.getElementById('aipicsn').textContent})"); r['errs'] = errs; await c.close(); return r


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_bytes(); net = Path(a.net)

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = html if self.path == '/' else net.read_bytes() if self.path == '/gate-eye.onnx' and net.is_file() else b''
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if self.path == '/' else 'application/octet-stream'); self.end_headers(); self.wfile.write(body)

        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); port = srv.server_address[1]; tmp = Path(a.keep or tempfile.mkdtemp())
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pics = gate_pictures.Pictures(tmp); r = await fly(b, a, port, {'track': 'oval', 'tilt': 27, 'fov': 112, 'page_tilt': 22, 'page_fov': 120}, a.seconds, pics); check(pics.n > 40 and not r['errs'], f"pictures of the game with the quad's place: {pics.n} saved, page says \"{r['note']}\", {r['passed']} gates flown {r['errs'][:2]}")
        gates = [[g['x'], g['z'], g['yaw'], g['y']] for g in r['gates']]; s = gate_eye.Session(pics.dir); f = gate_eye.fit(s, [('oval', gates, [0, 0])], 2.2, 2.9); t, k, late, *_ = f['v']
        check(abs(t - 27) < 1.5 and abs(k - 112) < 4 and -0.02 < late < 0.08, f'camera found from the pictures: {t:.1f}° and FOV {k:.0f}° (real 27° and 112°, the page was told 22° and 120°), picture {late * 1000:.0f} ms late')
        gate_eye.read_track = lambda a: ([('oval', gates, [0, 0])], 2.2, 2.9, 0.0); gate_eye.label(SimpleNamespace(folder=pics.dir)); z = np.load(pics.dir / 'labels.npz'); on = z['x'][z['m'] == 1].astype(float); orange = (on[:, 0] > 1.6 * on[:, 2] + 20) & (on[:, 0] > 1.5 * on[:, 1]); check(len(on) > 2000 and orange.mean() > 0.8, f'gates drawn in: {orange.mean():.0%} of the labelled pixels have the colour of the gates')
        if net.is_file():
            for track in ('straight', 'slalom'):
                g = {'track': track, 'color': [150, 146, 140]}; c = await fly(b, a, port, g, 30); e = await fly(b, a, port, g, 30, eye=True); e = e if e['passed'] >= 3 else await fly(b, a, port, g, 40, eye=True); check(e['passed'] >= 3 and not e['crashed'] and not e['errs'], f"grey gates, {track}: {e['passed']} of 4 with the gate eye ({e['ms']:.0f} ms per picture, touched {e['hits']}, missed {e['missed']}), {c['passed']} by colour {e['errs'][:2]}")
        await b.close()
    srv.shutdown(); print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--keep'); ap.add_argument('--seconds', type=int, default=40); ap.add_argument('--net', default=str(ROOT / 'ai/models/gate-eye.onnx'))
    sys.exit(asyncio.run(main(ap.parse_args())))
