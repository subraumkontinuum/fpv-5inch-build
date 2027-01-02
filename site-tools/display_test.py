#!/usr/bin/env python3
"""How fast are the displays? From the stick line on the USB cable to the stick on the screen, and how often everything is drawn.

  python site-tools/display_test.py [--leaflet DIR] [--root OTHER_CLONE]     --root: measures another version of tools/ the same way
  python site-tools/display_test.py --only-numbers                           no check, only the numbers

1  radio in the page (Web Serial): 20 stick lines a second go in, the time until the stick is drawn
2  radio through live_telemetry.py (a real serial line, only the other end is this test): the same
3  built-in simulator, pilot flying: pictures a second, sticks, horizon and gyro a second
A machine without a graphics card draws the simulator on the processor, so its pictures a second say little about a real PC; the rest does.
"""
import argparse, asyncio, json, os, statistics as st, subprocess, sys, threading, time
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
# every dot of a stick that is drawn: when and where; and how often a canvas is drawn at all
WATCH = """(() => { window.__dots = []; window.__drawn = {}; const P = CanvasRenderingContext2D.prototype, arc = P.arc; P.arc = function (x, y, r, ...a) { if (r === 9 && this.canvas.id === 'gr') __dots.push([performance.timeOrigin + performance.now(), x]); return arc.call(this, x, y, r, ...a); };
  const clear = P.clearRect, last = {}; P.clearRect = function (...a) { const k = this.canvas.id, t = performance.now(); if (k && t - (last[k] || -9) > 2) { last[k] = t; __drawn[k] = (__drawn[k] || 0) + 1; } return clear.apply(this, a); }; })();"""
SERIAL = """(() => { const enc = new TextEncoder(); let ctl; const port = {getInfo: () => ({}), open: async () => {}, close: async () => {}, addEventListener() {}, readable: new ReadableStream({start: c => { ctl = c; }}), writable: new WritableStream({write() {}})};
  Object.defineProperty(navigator, 'serial', {value: {requestPort: async () => port, getPorts: async () => [port], addEventListener() {}}, configurable: true}); window.__in = s => ctl.enqueue(enc.encode(s)); })();"""
PAD = """window.__ax = [0, 0, -1, 0, -1, -1, -1, -1]; navigator.getGamepads = () => [{id: 'Radiomaster Pocket Joystick (Vendor: 1209 Product: 4f54)', index: 0, connected: true, mapping: '', axes: window.__ax, buttons: [], timestamp: 0}];"""
LINE = lambda v: f'K,{v},0,-20,0,60,1,-1,-1,-1,{v},0,-20,0\n'


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


def lags(sent, dots, W=150):
    """For every stick value that was sent: milliseconds until it, or a newer one, was on the screen; and how many were skipped."""
    px = lambda v: W / 2 + v / 100 * (W / 2 - 12); seen = []
    for t, x in dots:
        k = next((k for k in range(len(sent) - 1, -1, -1) if sent[k][0] <= t + 1 and abs(px(sent[k][1]) - x) < 0.3), None)
        if k is not None:
            seen.append((t, k))
    out = [next((t for t, i in seen if i >= k and t >= t0 - 1), None) for k, (t0, _) in enumerate(sent)]
    return [a - t0 for a, (t0, _) in zip(out, sent) if a is not None], len(sent) - len({k for _, k in seen})


say = lambda l, lost: f'{st.median(l):.0f} ms, 95 % {sorted(l)[int(len(l) * .95)]:.0f} ms, {lost} of {len(VALUES)} never shown' if l else 'nothing was drawn'
VALUES = [round(80 * __import__('math').sin(i * 2.399)) for i in range(120)]


async def main(a):
    root = Path(a.root).resolve() if a.root else ROOT; html = (root / 'tools/live_telemetry.html').read_text()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])

        async def page(init, url='http://localhost:1/', own=True):
            pg = await b.new_page(viewport={'width': 1500, 'height': 950}); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); await pg.add_init_script(WATCH + init)
            if a.leaflet:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgis' in u or 'carto' in u or 'github.io' in u, lambda r: r.fulfill(status=404, body=''))
            if own:
                await pg.route('http://localhost:1/**', lambda r: r.fulfill(body=html if r.request.url.endswith(':1/') else '', content_type='text/html', status=200 if r.request.url.endswith(':1/') else 404))
            await pg.goto(url); await pg.wait_for_timeout(900); return pg
        # 1: the radio in the page
        pg = await page(SERIAL); await pg.click('#usbbtn'); await pg.wait_for_timeout(600)
        sent = await pg.evaluate("""async vals => { const o = []; for (const v of vals) { await new Promise(f => setTimeout(f, 50)); o.push([performance.timeOrigin + performance.now(), v]); __in(`K,${v},0,-20,0,60,1,-1,-1,-1,${v},0,-20,0\\n`); } await new Promise(f => setTimeout(f, 500)); return o; }""", VALUES)
        l, lost = lags(sent, await pg.evaluate('__dots')); print(f'      radio in the page:                {say(l, lost)}'); web = (l, lost); errs = pg.errs; await pg.close()
        # 2: through the Python tool
        import pty, tty
        m, s = pty.openpty(); tty.setraw(s); port = 18080 + os.getpid() % 900
        srv = subprocess.Popen([sys.executable, str(root / 'tools/live_telemetry.py'), '--port', os.ttyname(s), '--http', str(port)], cwd='/tmp', stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); await asyncio.sleep(1.5); sent = []
        if srv.poll() is not None:
            sys.exit('live_telemetry.py did not start: ' + srv.stderr.read()[-300:])
        threading.Thread(target=lambda: [os.read(m, 4096) for _ in iter(int, 1)], daemon=True).start()
        pg = await page('', f'http://localhost:{port}/', own=False); await pg.wait_for_timeout(500)
        for i, v in enumerate(VALUES):                            # as the radio does it: sticks 20 times a second, telemetry 5 times
            await asyncio.sleep(0.05); sent.append((time.time() * 1000, v)); os.write(m, LINE(v).encode())
            if i % 4 == 0:
                os.write(m, b'T' + b',' * 20 + b'\n')
        await pg.wait_for_timeout(500); l, lost = lags(sent, await pg.evaluate('__dots')); print(f'      radio through live_telemetry.py:  {say(l, lost)}'); py = (l, lost); errs += pg.errs; await pg.close(); srv.terminate()
        # 3: the simulator, the pilot flies, the AI is off
        pg = await page(PAD); await pg.evaluate("[...document.querySelectorAll('.seg button, button')].filter(b => b.textContent.trim() === 'Gyro').forEach(b => b.click())"); await pg.click('#vgame'); await pg.wait_for_timeout(1500)
        await pg.evaluate("__ax[2] = -0.2; window.__move = setInterval(() => { const t = performance.now() / 1000; __ax[0] = 0.2 * Math.sin(3 * t); __ax[1] = 0.2 * Math.cos(2 * t); __ax[3] = 0.2 * Math.sin(t); }, 5)"); await pg.wait_for_timeout(4000)
        r = await pg.evaluate("""async () => { const all = {}; if (window.RATE) { const h = RATE.hit; RATE.hit = k => { all[k] = (all[k] || 0) + 1; h(k); }; } __drawn = {}; let n = 0, on = true; const t0 = performance.now(), k = () => { n++; on && requestAnimationFrame(k); }; requestAnimationFrame(k); await new Promise(f => setTimeout(f, 6000)); on = false; const s = (performance.now() - t0) / 1000, o = {}; for (const k in __drawn) o[k] = __drawn[k] / s; if (window.RATE) { o.gr = all.gr / s; o.game = all.game / s; o.said = RATE.hz.gr; o.per = RATE.period; o.tight = RATE.tight ? 1 : 0; } return {fps: n / s, ...o}; }""")
        errs += pg.errs; print(f"      simulator: {r['fps']:.0f} pictures a second; drawn a second: sticks {r.get('gr', 0):.0f}, horizon {r.get('hz', 0):.0f}, gyro {r.get('gy3d', 0):.0f}", {k: round(v, 1) for k, v in r.items() if k in ('game', 'said', 'per', 'tight')} or ''); await pg.close(); await b.close()
    if a.only_numbers:
        return 0
    check(web[1] <= 1 and st.median(web[0]) < 30 and sorted(web[0])[int(len(web[0]) * .95)] < 50, f'radio in the page: every stick line is on the screen after {say(*web)}')
    check(py[1] <= 2 and st.median(py[0]) < 40 and sorted(py[0])[int(len(py[0]) * .95)] < 70, f'through live_telemetry.py: {say(*py)}')
    least = min(0.85 * r['fps'], 14) if r.get('tight') else 0.85 * r['fps']; check(all(r.get(k, 0) > least for k in ('gr', 'hz', 'gy3d')), 'in the simulator sticks, horizon and gyro are drawn ' + ('less often, because this machine does not keep up with its screen' if r.get('tight') else 'with every picture')); check(not errs, f'no page errors {errs[:3]}')
    print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--root'); ap.add_argument('--only-numbers', action='store_true')
    sys.exit(asyncio.run(main(ap.parse_args())))
