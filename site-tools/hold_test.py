#!/usr/bin/env python3
"""Hold position: the page keeps a whoop in place in the simulator's room, from the camera picture alone.

The room has a draught, a trim error, a noisy late picture and screen texts. The clock is turned by hand, so a slow machine changes nothing;
only the chance at the start (where the draught has carried it) differs from run to run.
Checks: at most 0.5 m off in 60 s with 166 and 200 ms delay, drifts away without the AI, the pilot takes over at once, it lets go when it cannot see.
  python site-tools/hold_test.py [--leaflet DIR] [--full] [--shot FILE]
"""
import argparse, asyncio, http.server, random, sys, tempfile, threading
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).parent))
from page_test import y4m

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
# chance is always the same; one stand-in for the Pocket: roll, pitch, throttle, yaw, -, SB
INIT = """(() => { let s = %d; Math.random = () => (s = (s * 16807) %% 2147483647) / 2147483647; })();
window.__ax = [0, 0, -1, 0, -1, -1, -1, -1]; navigator.getGamepads = () => window.__pad === false ? [] : [{id: 'Radiomaster Pocket Joystick (Vendor: 1209 Product: 4f54)', index: 0, connected: true, mapping: '', axes: window.__ax, buttons: Array.from({length: 24}, () => ({pressed: false, value: 0}))}];
localStorage.setItem('game', JSON.stringify(%s));
// flies ahead; the stand-in pilot has the throttle and lets the height wander by some centimetres
window.fly = (sec, ax = {}) => { requestAnimationFrame = () => 0; for (let i = 0; i < sec * 30; i++) { const S = GAME.S, want = 1.25 + 0.12 * Math.sin(S.t * 0.7); __ax[0] = ax.ail || 0; __ax[1] = ax.ele || 0; __ax[3] = ax.rud || 0; __ax[5] = ax.sb ?? -1;
  __ax[2] = S.state === 'wait' && !S.low ? -1 : Math.max(-0.95, Math.min(0.6, -0.3 + 1.1 * (want - S.y) - 0.7 * S.vy)); GAME.skip(1 / 30); } return state(); };
window.state = () => { const S = GAME.S, q = GAME.stay || {}; return {x: +S.x.toFixed(2), y: +S.y.toFixed(2), z: +S.z.toFixed(2), st: S.state, crashes: GAME.crashes, hits: GAME.hits, on: COP.on, act: COP.hold.act, why: COP.hold.why, say: COP.state, out: COP.out, held: q.t || 0, max: q.max || 0, rms: Math.sqrt((q.sum || 0) / (q.n || 1)), delay: COP.hold.late, thr: GAME.bridge.thr, blocked: GAME.bridge.blocked}; };"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


def shelf(k, base=[]):
    """One picture of the test video: a wall of coloured things that swings 24 pixels to both sides in 4 s, as if the quad did."""
    if not base:
        r = random.Random(3); im = Image.new('RGB', (800, 360), (150, 148, 140)); d = ImageDraw.Draw(im)
        for _ in range(260):
            x, y, c = r.randrange(780), r.randrange(340), r.randrange(30, 230); d.rectangle([x, y, x + r.randrange(8, 60), y + r.randrange(8, 50)], fill=(c, r.randrange(30, 230), c // 2 + 40))
        base.append(im)
    return base[0], 80 + 24 * __import__('math').sin(k * 1.5707963)


async def camera(p, url, leaflet):
    """The way to the real quad: a camera picture, sticks and SB from the radio, A lines back to it."""
    with tempfile.TemporaryDirectory() as tmp:
        clip = Path(tmp) / 'shelf.y4m'
        def draw(d, t):
            im, x = shelf(t); d._image.paste(im.crop((round(x), 0, round(x) + 640, 360)), (0, 0))
        y4m(clip, draw, 120); b = await p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-video-capture={clip}'])
        c = await b.new_context(viewport={'width': 1500, 'height': 950}, permissions=['camera']); q = await c.new_page(); errs = []; q.on('pageerror', lambda e: errs.append(str(e)[:300]))
        if leaflet:
            await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(leaflet) / r.request.url.split('/dist/')[1])))
        await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body='')); await q.add_init_script("localStorage.setItem('bench', JSON.stringify({t: Date.now(), ok: true})); localStorage.setItem('profile', 'meteor')"); await q.goto(url); await q.wait_for_timeout(600)
        await q.evaluate("""() => { window.st = {ail: 0, ele: 0, rud: 0, thr: -20, sb: -1}; window.sent = []; Object.defineProperty(GSX, 'd', {get: () => ({age: 0, pitch: 0, roll: 0, sticks: {...st, t: Date.now() / 1000}}), set() {}});
          WS.port = {}; WS.writer = {write: async x => { sent.push(new TextDecoder().decode(x)); }}; }""")
        await q.click('#vbtn'); await q.wait_for_timeout(1500); await q.select_option('#aimode', 'hold'); await q.click('#aion'); await q.wait_for_timeout(1000)
        look = "(async ms => { const o = [], t = Date.now(); while (Date.now() - t < ms) { o.push([COP.hold.off[0], COP.out.ail, COP.hold.act ? 1 : 0, COP.hold.why]); await new Promise(r => setTimeout(r, 50)); } return o; })"
        o = await q.evaluate(look + '(4500)'); lo, hi = min(x[0] for x in o), max(x[0] for x in o); opp = [x for x in o if abs(x[0]) > 0.08 and abs(x[1]) > 2]
        check(0.3 < hi - lo < 0.6, f'camera: the picture swings by 42 cm at 2 m, measured {(hi - lo) * 100:.0f} cm'); check(not await q.evaluate("sent.some(l => l[0] === 'A')") and not any(x[2] for x in o), 'watching only: nothing goes to the radio')
        await q.evaluate("document.getElementById('aisend').click()"); await q.wait_for_timeout(400); check(not await q.evaluate('COP.hold.act'), 'steering on, SB still back: the AI is not flying')
        await q.evaluate("st.sb = 1; sent.length = 0"); await q.wait_for_timeout(1500); r = await q.evaluate("({act: COP.hold.act, a: sent.filter(l => l[0] === 'A')})")
        check(r['act'] and len(r['a']) > 10 and any(l.split(',')[1] not in ('0', '-0') for l in r['a']) and all(l.strip().endswith(',0') for l in r['a']), f"SB: A lines go to the radio, yaw stays 0 ({len(r['a'])} lines, e.g. {r['a'][-1].strip() if r['a'] else '-'})")
        top = max(abs(int(l.split(',')[k])) for l in r['a'] for k in (1, 2)); deg = await q.evaluate('v => 35 * 1.08 * FEEL.share(v, FEEL.QUADS.whoop)', top); check(top <= 30 and deg <= 6, f'at most 30 % stick, which Betaflight makes {deg:.1f} degrees of'); await q.evaluate('st.ail = 30'); await q.wait_for_timeout(200); check(not await q.evaluate('COP.hold.act'), "a stick: the pilot's at once")
        await q.evaluate('st.ail = 0'); await q.wait_for_timeout(500); check(await q.evaluate('COP.hold.act'), 'let go: it holds again'); await q.evaluate("document.getElementById('vid').pause()"); await q.wait_for_timeout(800)
        r = await q.evaluate("({say: COP.state, out: COP.out, last: sent.filter(l => l[0] === 'A').pop()})"); check('let go: the picture stands still' in r['say'] and r['last'].strip() == 'A,0,0,0', f"the picture freezes: {r['say']} ({r['last'].strip()})")
        check(not errs, f'no page errors {errs[:3]}'); await b.close()


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_bytes()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            ok = self.path.split('?')[0] == '/'; self.send_response(200 if ok else 404); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers(); self.wfile.write(html if ok else b'')

        def do_POST(self):
            self.send_response(404); self.end_headers()

        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        await camera(p, f'http://localhost:{srv.server_address[1]}/', a.leaflet)
        if a.only_camera:
            print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])

        async def page(opt="{course: 'room'}", seed=5, play=True):
            c = await b.new_context(viewport={'width': 1500, 'height': 950}); q = await c.new_page(); q.errs = []; q.on('pageerror', lambda e: q.errs.append(str(e)[:300])); await q.add_init_script(INIT % (seed, opt))
            if a.leaflet:
                await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body='')); await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(500)
            if play:
                await q.click('#vgame'); await q.wait_for_timeout(300)
            return q
        text = lambda r: f"at most {r['max'] * 100:.0f} cm off, mostly {r['rms'] * 100:.0f} cm, in {r['held']:.0f} s"
        # without the AI it drifts away
        q = await page(); r = await q.evaluate("fly(4)"); r1 = await q.evaluate("(() => { const a = [GAME.S.x, GAME.S.z], n = GAME.crashes; let far = 0; for (let i = 0; i < 24 && GAME.crashes === n; i++) { fly(0.25); far = Math.max(far, Math.hypot(GAME.S.x - a[0], GAME.S.z - a[1])); } return far; })()")
        check(r['st'] == 'fly', f"the pilot takes off ({r['y']} m)"); check(r1 > 1, f'without the AI the draught and the trim error carry it {r1:.1f} m away in 6 s'); await q.context.close()
        # 30 % stick are 4 degrees, a push of 0.7 m/s2: trim error and draught together come close to that. So with other chances it may drift further, but has to come back
        runs = [('light draught, 166 ms late', "{course: 'room'}", 5), ('light draught, 200 ms late', "{course: 'room', roomLag: '200'}", 6)] + ([('strong draught', "{course: 'room', wind: 'strong'}", 7), ('100 ms late', "{course: 'room', roomLag: '100'}", 8), ('other chance 1', "{course: 'room', roomLag: '200'}", 21), ('other chance 2', "{course: 'room', roomLag: '200'}", 22)] if a.full else [])
        for name, opt, seed in runs if not a.only_watch else []:
            q = await page(opt, seed); await q.evaluate("fly(2)"); r = await q.evaluate("fly(1, {sb: 1})")
            for _ in range(6):
                r = await q.evaluate("fly(10, {sb: 1})")
            gave_up = 'strong' in name and r['why'].startswith('too far') and r['out']['ail'] == 0          # pushes harder than 6 degrees can hold: letting go is right
            check(r['on'] and r['act'] and not r['crashes'] and (gave_up or r['held'] > 56 and r['max'] < (1.2 if 'chance' in name else 0.5)), f"{name}: {text(r)}; measured delay {r['delay'] * 1000:.0f} ms {r['say'] if not r['act'] or r['why'] else ''}")
            if seed == 5:
                check(r['thr'] is None, 'the throttle stays with the pilot'); check(abs(r['out']['ail']) <= 11 and abs(r['out']['ele']) <= 11 and r['out']['rud'] == 0, f"at most 6 degrees of tilt, no yaw ({r['out']['ail']}, {r['out']['ele']} %)")
                if a.shot:
                    await q.evaluate("document.getElementById('aitune').open = true; fly(0.2, {sb: 1})"); await q.wait_for_timeout(200); await q.screenshot(path=a.shot)
                # a stick: the pilot has it at once, afterwards the new place counts
                # (towards the side with more room: with 6 degrees it needs about 2.5 m to stop from 2.3 m/s, the walls are 3.4 m from the middle)
                x0, push = r['x'], -0.35 if r['x'] > 0 else 0.35; r = await q.evaluate(f"fly(0.1, {{sb: 1, ail: {push}}})"); check('ail' in r['blocked'] and not r['act'], 'a moved stick is the pilot\'s at once'); await q.evaluate(f"fly(0.5, {{sb: 1, ail: {push}}})"); r = await q.evaluate("fly(9, {sb: 1})")
                check(r['act'] and not r['crashes'] and not r['hits'] and not r['why'] and abs(r['x'] - x0) > 0.3 and r['max'] < 0.5, f"let go again: stops and holds the new place ({r['x'] - x0:+.2f} m from the old one, {text(r)})")
                r = await q.evaluate("fly(0.2, {sb: -1})"); check(not r['act'] and 'watching' in r['say'], f"SB back: only watching ({r['say']})")
                # the picture goes: it lets go and stays out until SB is flipped again
                await q.evaluate("fly(2, {sb: 1})"); r = await q.evaluate("(() => { const real = GAME.holdPic = COP.holder.look; COP.holder.look = (pic, ...x) => { for (const m of pic) for (let i = 0; i < m.g.length; i++) m.g[i] = 90 + 12 * Math.random(); return real(pic, ...x); }; return fly(1.2, {sb: 1}); })()")
                check(r['why'] != '' and r['out']['ail'] == 0 and r['out']['ele'] == 0, f"no picture: {r['say']}"); r = await q.evaluate("(() => { COP.holder.look = GAME.holdPic; return fly(1, {sb: 1}); })()"); check(r['why'] != '' and r['out']['ail'] == 0, 'the picture is back: still out until the pilot hands over again')
                await q.evaluate("GAME.S.vx = GAME.S.vz = 0; fly(0.3, {sb: -1})"); r = await q.evaluate("fly(2, {sb: 1})"); check(r['act'] and not r['why'], f"SB again, after the pilot has stopped it: {r['say']}")
            check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
        # just watching (a phone): takes off, holds, lands; and the way in and out of the room through the AI panel
        q = await page("{course: 'oval'}"); await q.evaluate('window.__pad = false'); await q.select_option('#aimode', 'hold'); await q.wait_for_timeout(200); check(await q.evaluate("GAME.opt.course === 'room' && document.body.classList.contains('indoor')"), 'choosing "Hold position" goes into the room')
        await q.evaluate("GAME.watch(true); requestAnimationFrame = () => 0"); r = await q.evaluate("(() => { let top = 0, held = 0, max = 0, landed = false; for (let i = 0; i < 280 && !landed; i++) { GAME.skip(0.25); const s = state(); top = Math.max(top, s.y); if (s.act) { held = s.held; max = s.max; } landed = COP.landed; } return {top, held, max, landed, crashes: GAME.crashes}; })()")
        check(r['landed'] and r['held'] > 35 and r['max'] < 0.5 and not r['crashes'], f"watching: takes off, holds {r['held']:.0f} s (at most {r['max'] * 100:.0f} cm off), lands")
        await q.evaluate("GAME.watch(false); COP.setOn(false)"); await q.select_option('#aimode', 'gate'); check(await q.evaluate("GAME.opt.course === 'oval' && !document.body.classList.contains('indoor') && GAME.opt.craft === 'velox'"), 'another mode leads back out to the gates'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
        await b.close()
    srv.shutdown(); print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--leaflet'); ap.add_argument('--full', action='store_true'); ap.add_argument('--shot'); ap.add_argument('--only-camera', action='store_true'); ap.add_argument('--only-watch', action='store_true')
    sys.exit(asyncio.run(main(ap.parse_args())))
