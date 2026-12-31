#!/usr/bin/env python3
"""Pipe tracks (RaceGOW) of the built-in simulator, and the gyro display.

Tracks: the line goes through every opening in order and keeps clear of the pipes; the AI flies clean laps on it in all sizes; an opening flown from the wrong side
does not count; the pilot takes over with a stick; track files (RaceGOW visualizer, TinyLaps) are read, broken ones refused; afterwards the open courses work as before.
Gyro: a stand-in for Betaflight on the USB port (MSP): angles, rates and their signs, a firmware that sends a quarter of the value, only questions are ever sent.
  python site-tools/tracks_test.py [--leaflet DIR] [--seconds 60]
"""
import argparse, asyncio, http.server, json, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
MOCK = """mul => { let ctl; const t0 = performance.now(), i16 = v => { v = Math.round(v) & 65535; return [v & 255, v >> 8]; }, rep = (c, p) => { const x = p.reduce((a, v) => a ^ v, p.length ^ c); ctl.enqueue(Uint8Array.from([36, 77, 62, p.length, c, ...p, x])); };
  const at = t => ({r: 40 * Math.sin(t * 2), p: 20 * Math.sin(t * 1.3), y: (t * 30) % 360, dr: 80 * Math.cos(t * 2), dp: 26 * Math.cos(t * 1.3), dy: 30}); window.__asked = {}; window.__closed = false;
  GYRO.open({open: async () => {}, close: async () => { window.__closed = true; }, readable: new ReadableStream({start(c) { ctl = c; }}), writable: new WritableStream({write(b) { for (let i = 0; i + 5 < b.length; i += 6) { const c = b[i + 4], a = at((performance.now() - t0) / 1000); __asked[c] = (__asked[c] || 0) + 1; if (b[i + 3]) __asked.data = 1;
    if (c === 108) rep(108, [...i16(a.r * 10), ...i16(-a.p * 10), ...i16(a.y)]); if (c === 102) rep(102, [0, 0, 0, 0, 0, 8, ...i16(a.dr * mul), ...i16(-a.dp * mul), ...i16(-a.dy * mul), 0, 0, 0, 0, 0, 0]);
    if (c === 110) rep(110, [42, 0, 0, 0, 0, 0, 0, ...i16(425)]); if (c === 2) rep(2, [66, 84, 70, 76]); if (c === 3) rep(3, [26, 6, 1]); } }})}); }"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_bytes()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            ok = self.path.split('?')[0] == '/'; self.send_response(200 if ok else 404); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers()
            if ok:
                self.wfile.write(html)

        def do_POST(self): self.send_response(404); self.end_headers()
        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); c = await b.new_context(viewport={'width': 1500, 'height': 950}); q = await c.new_page(); errs = []
        q.on('pageerror', lambda e: errs.append(str(e)[:200])); await q.add_init_script("navigator.getGamepads = () => [];")
        if a.leaflet:
            await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
        await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body=''))
        await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(700); await q.click('#vgame'); await q.wait_for_timeout(1200)

        # ---- the AI on every track, in the smallest and the largest size
        fly = """([c, size, sec]) => { for (const [id, v] of [['gsize', size], ['gcourse', c]]) { const e = document.getElementById(id); e.value = v; e.onchange(); } GAME.watch(true); let off = 0; for (let i = 0; i < sec * 5; i++) { GAME.skip(0.2); off = Math.max(off, GAME.off || 0); }
          const L = GAME.line, r = {laps: GAME.laps.map(l => [+l.t.toFixed(2), l.who, l.clean]), crashes: GAME.crashes, hits: GAME.hits, plan: L && +L.T.toFixed(2), three: GAME.three.ai, off, craft: GAME.opt.craft, mode: document.getElementById('aimode').value, n: GAME.gates.length}; GAME.watch(false); COP.setOn(false); GAME.reset(true); return r; }"""
        for k, n in (('gow-1', 12), ('gow-2', 14), ('gow-7', 22)):
            for size in ('0.76', '0.61'):
                r = await q.evaluate(fly, [k, size, a.seconds]); t = [x[0] for x in r['laps']]
                check(r['n'] == n and len(t) >= int(a.seconds / r['plan']) - 1 >= 1 and all(x[1] == 'ai' and x[2] for x in r['laps']) and not r['crashes'] and not r['hits'] and r['craft'] == 'meteor' and r['mode'] == 'line',
                      f"{k}, openings of {size} m: {len(t)} clean laps through {n} openings, best {min(t or [0]):.2f} s (planned {r['plan']}), at most {r['off'] * 100:.0f} cm off the line")
        r = await q.evaluate("""() => { const o = {}; for (const k in GAME.SIZES) { const {G, L} = GAME.SIZES[k]; let d = 9; for (const p of L.P) d = Math.min(d, LINE.near(G.pipes, p).d); o[k] = [L.X.length === G.pass.length && L.X.every((x, i) => !i || x > L.X[i - 1]), +d.toFixed(3)]; } return o; }""")
        check(len(r) == 6 and all(x[0] and x[1] > 0.18 for x in r.values()), f'the lines go through all openings in order, middle of the quad at least 18 cm from every pipe: {r}')

        # ---- the pilot
        r = await q.evaluate("""() => { const e = document.getElementById('gcourse'); e.value = 'gow-1'; e.onchange(); const g = GAME.gates[0], n = GAME.passed, put = (s, v) => { Object.assign(GAME.S, {x: g.x + s * g.n[0], y: g.y, z: g.z + s * g.n[2], vx: v * g.n[0], vy: 0, vz: v * g.n[2], T: 9.81, state: 'fly', next: 0}); };
          put(0.3, -2); GAME.skip(0.3); const wrong = GAME.passed - n; put(-0.3, 2); GAME.skip(0.3); return [wrong, GAME.passed - n, GAME.crashes]; }""")
        check(r[:2] == [0, 1], f'an opening counts only from the right side: {r}')
        await q.evaluate("GAME.reset(true)"); await q.keyboard.press('b'); await q.evaluate("GAME.skip(2)"); on = await q.evaluate("[GAME.bridge.active, GAME.S.state]"); await q.keyboard.down('ArrowRight'); await q.wait_for_function("GAME.bridge.blocked.includes('ail')", timeout=20000); held = await q.evaluate("GAME.bridge.blocked"); await q.keyboard.up('ArrowRight'); await q.keyboard.press('b'); await q.wait_for_function("!GAME.bridge.active", timeout=20000)          # the machines of GitHub draw few pictures a second: wait for it, not for a time
        check(on == [True, 'fly'] and 'ail' in held and not await q.evaluate("GAME.bridge.active"), f'key B hands over, a stick takes back at once ({held}), B ends it')

        # ---- track files: the same track written as visualizer and as TinyLaps file
        r = await q.evaluate("""() => { const T = GAME.COURSES['gow-2'].T, dir = g => [Math.sin(g[5] * Math.PI / 180), Math.cos(g[5] * Math.PI / 180)], same = (a, b) => a.pipes.length === b.pipes.length && a.gates.length === b.gates.length && a.gates.every((g, i) => Math.hypot(g[0] - b.gates[i][0], g[1] - b.gates[i][1], g[2] - b.gates[i][2]) < 1e-6 && Math.abs(dir(g)[0] - dir(b.gates[i])[0]) + Math.abs(dir(g)[1] - dir(b.gates[i])[1]) < 1e-6 && Math.sign(g[6]) === Math.sign(b.gates[i][6]));
          const vis = {pipes: T.pipes.map(([a, b]) => ({start: a, end: b})), gates: T.gates.map(([x, y, z, w, h, hd, up]) => ({position: [x, y, z], width: w, height: h, rotation: up ? [90, 0, 0] : hd % 180 ? [0, 0, 90] : [0, 0, 0]})), flightPath: T.way};
          const to = ([x, y, z]) => [x * 0.61, z * 0.61, -y * 0.61], quat = (hd, up) => up ? [-Math.sin(-up * Math.PI / 360), 0, 0, Math.cos(up * Math.PI / 360)] : [0, Math.sin((180 - hd) * Math.PI / 360), 0, Math.cos((180 - hd) * Math.PI / 360)], pts = T.gates.map(([x, y, z, w, h, hd, up]) => ({position: to([x, y, z]), size: [w * 0.61, h * 0.61], rotation: quat(hd, -up), exportToVelocidrone: true}));
          const tiny = LINE.read({format: 'whoop-gate-editor', version: 1, units: 'metres', name: 'x', connections: T.pipes.map(([a, b]) => ({start: to(a), end: to(b)})), racePoints: [{...pts[13], exportToVelocidrone: false}, ...pts]}), back = {pipes: tiny.pipes, gates: tiny.gates.map(g => [g[0] / 0.61, g[1] / 0.61, g[2] / 0.61, g[3], g[4], g[5], g[6]])};
          const bad = t => { try { GAME.open(t, 'x'); return ''; } catch (e) { return e.message; } }; return {vis: same(LINE.read(vis), T), tiny: same(back, T), n: tiny.gates.length, up: tiny.gates.map(g => g[6]).join(), bad: [bad('{'), bad('{"a":1}'), bad(JSON.stringify({...vis, gates: [...vis.gates, {position: [9, 9, 9], width: 1, height: 1}]})), bad(JSON.stringify({...vis, pipes: [{start: [0, 0, 0], end: [40, 0, 0]}]}))], file: JSON.stringify(vis)}; }""")
        check(r['vis'] and r['tiny'], f"a visualizer file and a TinyLaps file give the same pipes, openings and directions ({r['n']} openings, climb {r['up']})"); check(all(r['bad']), f"broken files are refused: {r['bad']}")
        await q.set_input_files('#gfile', files=[{'name': 'my track.visualizer.json', 'mimeType': 'application/json', 'buffer': r['file'].encode()}]); await q.wait_for_timeout(900)
        r = await q.evaluate(fly, ['gow-own', '0.76', 25]); check(len(r['laps']) >= 2 and all(x[2] for x in r['laps']), f"a track opened as a file: {r['laps']}"); await q.reload(); await q.wait_for_timeout(700)
        check('my track' in await q.inner_text('#gcourse') and await q.evaluate("GAME.opt.course") == 'gow-own', 'the opened track is still there after a reload')

        # ---- back to the gates outdoors
        await q.click('#vgame'); await q.wait_for_timeout(500); await q.evaluate("const e = document.getElementById('gcourse'); e.value = 'oval'; e.onchange(); 1"); await q.wait_for_timeout(300)
        r = await q.evaluate("[GAME.opt.craft, document.getElementById('aimode').value, document.body.className, GAME.line, document.getElementById('aimline').hidden]"); check(r[0] == 'velox' and r[1] == 'gate' and 'gow' not in r[2] and r[3] is None and r[4], f'afterwards the open course is as before: {r[:2]}')
        r = await q.evaluate("(() => { GAME.watch(true); GAME.skip(12); return [GAME.passed, GAME.crashes]; })()"); check(r[0] >= 2 and not r[1], f'and the AI flies by its eyes again: {r[0]} gates'); await q.evaluate("GAME.watch(false); COP.setOn(false); 1")
        r = await q.evaluate("(() => { document.getElementById('aimode').value = 'line'; document.getElementById('aimode').onchange(); COP.setOn(true); const r = [COP.on, COP.state]; document.getElementById('aimode').value = 'gate'; document.getElementById('aimode').onchange(); return r; })()"); check(not r[0], f'the line pilot refuses anything but the pipe tracks: {r[1]}')

        # ---- gyro
        await q.evaluate("DECK.show('gyro', true); GAME.watch(true); GAME.skip(3); 1"); await q.wait_for_timeout(1500); r = await q.evaluate("[GYRO.now().info, GYRO.log.length]"); check(r[0] == 'built-in simulator' and r[1] > 5, f'gyro display shows the simulator: {r}'); await q.evaluate("GAME.stop(); 1")
        for mul, what in ((16.384, 'as Betaflight sends it'), (4.096, 'a quarter of it')):
            await q.evaluate(MOCK, mul); await q.wait_for_timeout(6500)
            r = await q.evaluate("""() => { const n = GYRO.log.length, k = GYRO.log.slice(-n / 3 | 0); return {info: GYRO.now().info, asked: __asked, st: GYRO.now(), max: [1, 2, 3].map(i => Math.max(...k.map(q => Math.abs(q[i]))))}; }""")
            sure = 0
            for _ in range(12):                                      # signs: while it rolls right the angle grows, the same for nose up and turning right
                x = await q.evaluate("async () => { const a = GYRO.now(); await new Promise(r => setTimeout(r, 120)); const b = GYRO.now(); return [a.rate[0] * (b.roll - a.roll) >= -2, a.rate[1] * (b.pitch - a.pitch) >= -2, b.rate[2] > 0]; }"); sure += all(x)
            check(sure >= 9 and 60 < r['max'][0] < 90 and 25 < r['max'][2] < 35 and 'Betaflight 2026.6.1' in r['info'] and '4.25 V' in r['info'], f"gyro over USB, {what}: {r['info']}, turns {[round(v) for v in r['max']]} deg/s, signs fit {sure} of 12")
            check(set(r['asked']) <= {'2', '3', '10', '102', '108', '110'}, f"only questions are sent to the quad: {sorted(r['asked'])}"); await q.click('#gyusb'); await q.wait_for_timeout(400); check(await q.evaluate("__closed && !GYRO.Q.port"), 'the port is closed again')
        r = await q.evaluate("(() => { const p = [0x1E, 0x06, 0xD1, 0x02, 0x00, 0, 0], f = [0xC8, 8, ...p, crc8(p)]; feed(Uint8Array.from(f)); const a = [WS.st.pitch, WS.st.roll]; textLine('T,16,1,1,1,99,1,1,1,25,1,51.6,7.2,9,1,1,1,1,12.0,3,4,ANGL'); return [...a, WS.st.pitch, WS.st.roll]; })()")
        check(r == [-10, 2.9, -12, 3], f'radio: Betaflight sends nose down as plus, the page shows nose up as plus: {r}'); check(not errs, f'no errors in the page {errs[:3]}'); await b.close()
    print('FAILED: ' + '; '.join(FAIL) if FAIL else 'ALL OK'); sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet'); ap.add_argument('--seconds', type=int, default=60); asyncio.run(main(ap.parse_args()))
