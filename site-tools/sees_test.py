#!/usr/bin/env python3
"""The small picture "What the AI sees" is there and moves in every setup: every kind of course, every mode, AI on and AI off, a camera instead of the simulator.

For each setup the canvas is read again and again while the quad moves; at least half of the readings have to be new pictures and the picture has to be in view.
On the pipe tracks (RaceGOW) the AI flies by its map, so the picture is the map: checked against the camera, the next opening lies where the camera sees it.
  python site-tools/sees_test.py [--leaflet DIR] [--ort DIR] [--page FILE] [--shots DIR]
"""
import argparse, asyncio, http.server, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
# n looks at the canvas while the quad flies on: how many differ from the one before, how much of it is magenta, is it in view
WATCH = """async ([n, sim]) => { const c = document.getElementById('aimask'), r = c.getBoundingClientRect(), box = document.getElementById('aicard').getBoundingClientRect(); let was = null, moved = 0, pink = 0;
  for (let i = 0; i < n; i++) { if (sim) GAME.skip(0.15); await new Promise(f => setTimeout(f, 220)); const w = c.width, h = c.height, p = w && h ? c.getContext('2d').getImageData(0, 0, w, h).data : []; let s = w * h, k = 0; for (let j = 0; j < p.length; j += 4) { s = (s * 31 + p[j] * 3 + p[j + 1] * 5 + p[j + 2]) | 0; if (p[j] > 200 && p[j + 1] < 130 && p[j + 2] > 180) k++; }
    if (was != null && s !== was) moved++; was = s; pink += k / (w * h || 1); }
  const t = document.getElementById('aiseet'); return {moved: moved / (n - 1), pink: pink / n, seen: r.height > 60 && r.top >= box.top && r.bottom <= box.bottom + 1 && document.getElementById('aicard').scrollWidth <= document.getElementById('aicard').clientWidth, text: t ? t.textContent : ''}; }"""


def give(folder): return lambda r: r.fulfill(path=str(Path(folder) / r.request.url.split('/dist/')[1]))


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


async def main(a):
    html = Path(a.page or ROOT / 'tools/live_telemetry.html').read_bytes(); nets = ROOT / 'ai/models'

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split('?')[0]; net = nets / (path[1:] or 'x'); body = html if path == '/' else net.read_bytes() if path.endswith('.onnx') and '/' not in path[1:] and net.is_file() else None
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if path == '/' else 'application/octet-stream'); self.end_headers(); self.wfile.write(body or b'')

        def do_POST(self): self.send_response(404); self.end_headers()
        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); errs = []

        async def page(size=(1500, 950), **kw):
            c = await b.new_context(viewport={'width': size[0], 'height': size[1]}, **kw); q = await c.new_page(); q.on('pageerror', lambda e: errs.append(str(e)[:200])); await q.add_init_script("navigator.getGamepads = () => [];")
            for host, d in (('https://unpkg.com/leaflet@1.9.4/dist/**', a.leaflet), ('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', a.ort)):
                if d:
                    await q.route(host, give(d))
            await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body='')); await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(700); return q

        # ---- the built-in simulator: every kind of course, the AI flying, then the pilot with the keys
        q = await page(); await q.click('#vgame'); await q.wait_for_timeout(1200)
        sets = [('oval', 'gate', 'angle'), ('oval', 'marker', 'angle'), ('room', 'hold', 'angle'), ('gow-1', 'line', 'angle'), ('gow-2', 'line', 'angle'), ('gow-7', 'line', 'angle')]
        if a.ort:
            sets += [('race', 'policy', 'angle'), ('slalom', 'policy', 'acro'), ('cube-weave', 'policy', 'angle'), ('cube-spin', 'policy', 'angle')]
        for course, mode, fly in sets:
            await q.evaluate("""([c, m, f]) => { if (GAME.S) { GAME.watch(false); COP.setOn(false); } for (const [id, v] of [['gcourse', c], ['gmode', f], ['aimode', m]]) { const e = document.getElementById(id); if (e.value !== v) { e.value = v; e.dispatchEvent(new Event('change')); } } GAME.reset(true); }""", [course, mode, fly])
            for _ in range(60 if mode == 'policy' else 0):
                if 'trained network' in await q.evaluate("document.getElementById('aipolinfo').textContent"):
                    break
                await q.wait_for_timeout(250)
            await q.wait_for_timeout(300); name = f"{course}, {mode}{', Acro' if fly == 'acro' else ''}"
            r = await q.evaluate(WATCH, [6, False]); check(r['seen'] and r['text'], f"{name}, AI off, quad on the ground: the picture is there ({r['text']})")
            await q.keyboard.down('w'); await q.wait_for_timeout(200); await q.evaluate("GAME.skip(0.5)"); await q.keyboard.up('w'); await q.keyboard.down('d'); r = await q.evaluate(WATCH, [8, True]); await q.keyboard.up('d'); check(r['moved'] > 0.5, f"{name}, AI off, you fly: {r['moved'] * 100:.0f} % new pictures")
            if a.shots:
                await q.screenshot(path=f'{a.shots}/{course}-{mode}-off.png')
            await q.evaluate("GAME.reset(true)"); live = mode == 'policy'                  # the networks answer in real time: no flying ahead
            if mode == 'marker':                                          # it follows, it does not take off: the pilot turns, the AI looks
                await q.evaluate("COP.paint([1, 0.36, 0.08]); COP.setOn(true)"); await q.keyboard.down('w'); await q.wait_for_timeout(200); await q.evaluate("GAME.skip(0.5)"); await q.keyboard.up('w'); await q.keyboard.down('d')
            else:
                await q.evaluate("GAME.watch(true)")
            await q.evaluate("GAME.skip(1.5)") if not live else await q.wait_for_timeout(4000)
            r = await q.evaluate(WATCH, [12, not live]); on = await q.evaluate("[COP.on, document.getElementById('aimode').value]")
            check(on == [True, mode] and r['moved'] > 0.5 and (r['pink'] > 0.0004 or mode == 'marker') and r['seen'], f"{name}, AI on: {r['moved'] * 100:.0f} % new pictures, {r['pink'] * 100:.2f} % magenta ({r['text']})")
            if a.shots:
                await q.screenshot(path=f'{a.shots}/{course}-{mode}-on.png')
            if mode == 'marker':
                await q.keyboard.up('d'); await q.evaluate("COP.setOn(false); COP.forget()")

        # ---- pipe tracks: the map is drawn with the camera's eye. The simulator marks the next opening with a light blue frame in the picture; both have to lie on each other
        r = await q.evaluate("""async () => { for (const [id, v] of [['gcourse', 'gow-1']]) { const e = document.getElementById(id); e.value = v; e.onchange(); } GAME.opt.line = false; GAME.course(); GAME.watch(true); GAME.skip(2); const c = document.createElement('canvas'), off = [], k = document.createElement('canvas'); k.width = 320; k.height = 180; const x = k.getContext('2d', {willReadFrequently: true});
          const mid = (g, hit) => { const p = g.getImageData(0, 0, 320, 180).data; let a = 999, b = -1, u = 999, v = -1, n = 0; for (let i = 0; i < p.length; i += 4) if (hit(p[i], p[i + 1], p[i + 2])) { const X = i / 4 % 320, Y = i / 1280 | 0; a = Math.min(a, X); b = Math.max(b, X); u = Math.min(u, Y); v = Math.max(v, Y); n++; } return n > 60 && a > 2 && b < 317 && u > 2 && v < 177 ? [(a + b) / 2, (u + v) / 2, b - a] : null; };
          for (let i = 0; i < 700; i++) { GAME.skip(0.04); const S = GAME.S, y = S.next; x.drawImage(GAME.eye, 0, 0, 320, 180); GAME.sketch(c); const m = mid(c.getContext('2d'), (r, g, b) => r > 200 && g < 120 && b > 180), q = mid(x, (r, g, b) => b > 150 && b - r > 70 && g - r > 40 && b >= g); if (m && q && q[2] > 25) off.push(Math.hypot(m[0] - q[0], m[1] - q[1]) / m[2]); }
          GAME.opt.line = true; GAME.watch(false); COP.setOn(false); GAME.course(); off.sort((a, b) => a - b); return [off.length, off[off.length >> 1], off[Math.floor(off.length * 0.9)]]; }""")
        check(r[0] >= 8 and r[1] < 0.1, f'the map lies on the camera picture: {r[0]} openings compared, off by {(r[1] or 9) * 100:.0f} % of their width in the middle, {(r[2] or 9) * 100:.0f} % at the 90th percentile')

        # ---- a camera or a game window instead of the simulator
        q = await page(); check((await q.evaluate(WATCH, [3, False]))['text'] == 'No picture yet', 'no picture chosen: it says so')
        await q.evaluate("""() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 640; c.height = 480; setInterval(() => { const t = performance.now() / 1000, x = 320 + 120 * Math.sin(t), y = 240 + 40 * Math.sin(t * 1.7); g.fillStyle = '#4a6b38'; g.fillRect(0, 0, 640, 480); for (let i = 0; i < 40; i++) { g.fillStyle = i % 2 ? '#2c3a22' : '#6f7a66'; g.fillRect(i * 97 % 640, i * 53 % 480, 30, 22); } g.strokeStyle = '#ff5a14'; g.lineWidth = 22; g.strokeRect(x - 70, y - 70, 140, 140); }, 30);
          const v = document.getElementById('vid'); v.srcObject = c.captureStream(30); v.play(); showVideo(true); }"""); await q.wait_for_timeout(900)
        for mode, press, want in (('gate', None, 'No gate colour yet'), ('gate', '#aifind', 'what counts as gate'), ('gate', '#aion', 'what counts as gate'), ('hold', None, 'once it runs'), ('hold', '#aion', 'spots it holds on to'), ('object', None, 'Nothing marked')):
            if press is None:
                await q.evaluate("m => { COP.setOn(false); const e = document.getElementById('aimode'); if (e.value !== m) { e.value = m; e.dispatchEvent(new Event('change')); } }", mode)
            else:
                await q.click(press)
            await q.wait_for_timeout(600); r = await q.evaluate(WATCH, [8, False]); check(want in r['text'] and r['moved'] > 0.5 and r['seen'], f"camera, {mode}{', ' + press if press else ''}: {r['moved'] * 100:.0f} % new pictures ({r['text']})")
            if a.shots:
                await q.screenshot(path=f"{a.shots}/camera-{mode}{(press or '').replace('#', '-')}.png")
        await q.evaluate("document.getElementById('vid').srcObject = null"); await q.wait_for_timeout(500); check((await q.evaluate(WATCH, [3, False]))['text'] == 'No picture yet', 'picture gone: it says so instead of showing the last one')

        # ---- a small laptop and a phone
        for size, kw, name in (((1366, 768), {}, 'laptop 1366 x 768'), ((1600, 1000), {}, 'screen 1600 x 1000'), ((390, 844), {'has_touch': True, 'is_mobile': True}, 'phone')):
            q = await page(size, **kw); await q.evaluate("() => { const e = document.getElementById('gcourse'); e.value = 'gow-1'; e.onchange(); }"); await q.click('#vgame'); await q.wait_for_timeout(700); await q.evaluate("GAME.watch(true)"); await q.wait_for_timeout(1500); r = await q.evaluate(WATCH, [8, False]); check(r['moved'] > 0.5 and r['seen'], f"{name}, RaceGOW: {r['moved'] * 100:.0f} % new pictures")
            if a.shots:
                await q.screenshot(path=f"{a.shots}/{name.split()[0]}.png", full_page=True)
            await q.evaluate("document.body.classList.add('fakefull')"); await q.wait_for_timeout(700); look = "() => { const c = document.getElementById('aipip'), p = c.clientWidth ? c.getContext('2d').getImageData(0, 0, c.width, c.height).data : []; let s = 0; for (const v of p) s = (s * 31 + v) | 0; return [c.clientWidth, s]; }"; was = await q.evaluate(look); await q.wait_for_timeout(900); now = await q.evaluate(look)
            check(was[0] >= 120 and was[1] != now[1], f'{name}, full screen: the picture runs in the corner, {now[0]} px wide')
            if a.shots:
                await q.screenshot(path=f"{a.shots}/{name.split()[0]}-full.png")
            await q.click('#aipip'); check((await q.evaluate(look))[0] == 0, f'{name}, full screen: a click puts it away')
        check(not errs, f'no errors in the page {errs[:3]}'); await b.close()
    srv.shutdown(); print('ALL OK' if not FAIL else 'FAILED: ' + '; '.join(FAIL)); return 1 if FAIL else 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--page'); ap.add_argument('--shots'); sys.exit(asyncio.run(main(ap.parse_args())))
