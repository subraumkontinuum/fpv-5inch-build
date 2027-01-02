#!/usr/bin/env python3
"""The built-in simulator (button Play), with a stand-in for the Pocket as USB joystick.

Checks: the Pocket is picked (not a gear shifter or vJoy), throttle down-then-up takes off, sticks move the quad the right way, SB down hands
over to the AI, a stick and the throttle take back, SB up ends it, nothing is ever sent to the tool or a radio, and the AI flies every course.
  python site-tools/game_test.py [--leaflet DIR] [--full] [--shot PREFIX]      (--full: whoop, other colours and light, faster)
"""
import argparse, asyncio, http.server, sys, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
NET = ROOT / 'ai/models/policy.onnx'
FAIL = []
PADS = """window.__ax = [0, 0, -1, 0, -1, -1, -1, -1];
navigator.getGamepads = () => { const b = Array.from({length: 24}, () => ({pressed: false, value: 0})); return [
  {id: 'T500 RS Gear Shift (Vendor: 044f)', index: 0, connected: true, mapping: '', axes: [0, 0], buttons: b}, {id: 'vJoy - Virtual Joystick', index: 1, connected: true, mapping: '', axes: [0, 0, 0, 0, 0, 0, 0, 0], buttons: b},
  {id: 'Radiomaster Pocket Joystick (Vendor: 1209 Product: 4f54)', index: 2, connected: true, mapping: '', axes: window.__ax, buttons: b}]; };"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        FAIL.append(what)


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_bytes(); posts = []

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split('?')[0]; net = NET.with_name(path.rsplit('/', 1)[-1] or 'x'); body = html if path == '/' else net.read_bytes() if path in ('/policy.onnx', '/policy-acro.onnx', '/policy-cube.onnx', '/policy-late.onnx', '/gate-eye.onnx') and net.is_file() else None
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if path == '/' else 'application/octet-stream'); self.end_headers()
            if body:
                self.wfile.write(body)

        def do_POST(self):
            posts.append(self.path); self.send_response(404); self.end_headers()

        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])

        async def page(opt='{}'):
            c = await b.new_context(viewport={'width': 1500, 'height': 950}); q = await c.new_page(); q.errs = []
            q.on('pageerror', lambda e: q.errs.append(str(e)[:200]))
            await q.add_init_script(PADS + f"\nif (!localStorage.getItem('game')) localStorage.setItem('game', '{opt}');")
            if a.leaflet:
                await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            if a.ort:
                await q.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(Path(a.ort) / r.request.url.split('/dist/')[1])))
            await q.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body=''))
            await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(700)
            check(await q.evaluate("!document.getElementById('aisend').checked"), 'steering is off before Play') if opt == '{}' else None
            await q.click('#vgame'); await q.wait_for_timeout(1500); return q
        async def by_hand():
            # 1: the pilot
            q = await page()
            S = lambda e: q.evaluate(f"(() => {{ const S = GAME.S; return {e}; }})()")

            async def ax(**k):
                await q.evaluate("k => { const n = {ail: 0, ele: 1, thr: 2, rud: 3, sb: 5}; for (const i in k) window.__ax[n[i]] = k[i]; }", k)
            # wait in game time: a machine without graphics card draws slowly and the game then runs slower than the clock
            async def gt(sec, q=q):
                t0 = await q.evaluate('GAME.S.t')
                for _ in range(int(sec * 100)):
                    await q.wait_for_timeout(50)
                    if await q.evaluate('GAME.S.t') - t0 >= sec:
                        return
            await q.wait_for_timeout(3000)
            check('Pocket' in await q.text_content('#gpad'), 'the Pocket is picked: ' + await q.text_content('#gpad'))
            check(await q.evaluate("document.getElementById('profsel').value") == 'game' and await q.evaluate("localStorage.getItem('profile')") == 'velox', 'own camera profile, the real craft stays remembered')
            await ax(thr=-0.3); await gt(0.7)
            check(await S('S.state') == 'fly' and await S('S.y') > 0.3, f"throttle down, then up: takes off ({await S('S.y'):.1f} m)")
            for name, k, expr in (('forward', {'ele': 0.4}, '-Math.asin(S.F[1]) * 57.3'), ('right', {'ail': 0.4}, 'Math.atan2(-S.R[1], S.U[1]) * 57.3')):
                await ax(**k); await gt(0.45); v = await S(expr); check(15 < v < 30, f'stick {name} 40 %: tilts {v:.0f} deg'); await ax(**{i: 0 for i in k})
            y0 = await S('Math.atan2(S.F[0], S.F[2])'); await ax(rud=0.3); await gt(0.3); await ax(rud=0); check(((await S('Math.atan2(S.F[0], S.F[2])') - y0 + 9.42) % 6.283) - 3.14 > 0.1, 'yaw right turns right')
            # 2: hand over and take back
            await q.click('#greset'); await ax(thr=-1); await q.wait_for_timeout(500); await ax(sb=1); await q.wait_for_timeout(1500); await gt(4.5)
            r = await q.evaluate("({on: COP.on, act: GAME.bridge.active, thr: GAME.bridge.thr, y: GAME.S.y, head: document.getElementById('aihead').textContent})")
            check(r['on'] and r['act'] and r['thr'] is not None and r['y'] > 1, f'SB down: the AI starts by itself and takes off ({r})')
            await ax(ail=-0.6); await gt(0.2); r = await q.evaluate("({b: GAME.bridge.blocked, s: GAME.S.st.ail})"); check('ail' in r['b'] and abs(r['s'] + 0.6) < 0.01, f'a moved stick is the pilot\'s at once: {r}'); await ax(ail=0)
            await ax(thr=-0.3); await gt(0.1); r = await q.evaluate("({b: GAME.bridge.blocked, t: GAME.S.st.thr})"); check('thr' in r['b'] and abs(r['t'] + 30) < 1, f'the throttle stick takes the throttle back: {r}')
            await ax(sb=-1); await q.wait_for_timeout(150); check(not await q.evaluate('GAME.bridge.active'), 'SB up: the AI is out')
            await q.click('#vbtn'); await q.wait_for_timeout(300)
            check(not await q.evaluate("GAME.on || COP.on || document.getElementById('aisend').checked || document.getElementById('aithr').checked"), 'leaving the game switches steering off again')
            check('/ai' not in posts and '/cmd' not in posts, 'nothing was sent to the tool'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
            # just watching, on a phone: one tap, no sticks
            c = await b.new_context(**p.devices['Pixel 7']); q = await c.new_page(); errs = []; q.on('pageerror', lambda e: errs.append(str(e)[:200]))
            await q.add_init_script("localStorage.setItem('game', JSON.stringify({course: 'straight'}))")
            if a.leaflet:
                await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await q.goto(f'http://localhost:{srv.server_address[1]}/?demo'); await q.wait_for_timeout(700); await q.tap('#vgame'); top = 0; seen = []
            STATE = "({y: GAME.S.y, p: GAME.passed, c: GAME.crashes, l: GAME.laps.length, s: COP.landed ? 'landed' : COP.landing ? 'landing' : COP.phase, vis: document.getElementById('gcv').getBoundingClientRect().height})"
            for _ in range(500):
                await q.wait_for_timeout(200); r = await q.evaluate(STATE); top = max(top, r['y'])
                if not seen or seen[-1] != r['s']:
                    seen.append(r['s'])
                if 'landed' in seen and r['s'] == 'track' and r['y'] > 1:
                    break
            check(top > 1.5 and r['p'] >= 4 and r['l'] >= 1 and not r['c'] and 'landing' in seen and 'landed' in seen, f'phone, one tap: takes off, flies 4 gates, lands, starts again ({r["p"]} gates, {r["c"]} crashes)')
            check(r['vis'] > 150, f"the picture is on the screen ({r['vis']:.0f} px high)")
            await q.tap('#gshow')
            for _ in range(150):
                await q.wait_for_timeout(200)
                if await q.evaluate("GAME.S.state === 'wait' && !COP.on && document.getElementById('gwatch').getBoundingClientRect().height > 0"):
                    break
            check(await q.evaluate("GAME.S.state === 'wait' && GAME.S.y < 0.2 && !COP.on"), '"Land" brings it down and stops'); check(not errs, f'no page errors {errs[:3]}'); await c.close()
            # PC without a radio: no SB, so a button, key B and Start / Stop do it
            q = await page('{"course":"straight"}'); await q.evaluate("window.__ax = null; navigator.getGamepads = () => []"); await q.wait_for_timeout(400); txt = await q.text_content('#aichain')
            check('SB' not in txt and 'press B' in txt, 'without a radio nothing asks for SB'); st = "({sb: GAME.bridge.sb, ai: GAME.bridge.active, on: COP.on, y: GAME.S.y, btn: document.getElementById('ghand').textContent, head: document.getElementById('aihead').textContent})"
            await q.click('#ghand'); await q.wait_for_timeout(5000); r = await q.evaluate(st); check(r['ai'] and r['y'] > 0.4 and 'Fly yourself' in r['btn'], f'the button hands over, the AI takes off ({r})')
            await q.keyboard.press('b'); await q.wait_for_timeout(500); r = await q.evaluate(st); check(not r['ai'] and not r['sb'], f'key B takes it back ({r})')
            if r['on']:
                await q.click('#aion')
            await q.click('#aion'); await q.wait_for_timeout(1500); r = await q.evaluate(st); check(r['sb'] and r['on'], f'Start hands over ({r})')
            await q.click('#aion'); await q.wait_for_timeout(2500); r = await q.evaluate(st); check(not r['sb'] and not r['on'], f'Stop takes it back and stays off ({r})'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
            # after a crash: on from the gate before, without hitting it again, and the lap clock goes on
            q = await page('{"course":"oval"}'); await q.evaluate("window.__ax = null; navigator.getGamepads = () => []"); await q.click('#ghand')
            for _ in range(200):
                await q.wait_for_timeout(200)
                if await q.evaluate('GAME.passed >= 2'):
                    break
            t = await q.evaluate("(() => { const S = GAME.S; S.y = 0.3; S.vy = -9; S.vx = S.vz = 0; return S.t; })()")
            for _ in range(300):                                       # game time, not seconds: slow machines
                await q.wait_for_timeout(200)
                if await q.evaluate(f'GAME.passed >= 3 || GAME.crashes > 1 || GAME.S.t > {t + 25}'):
                    break
            r = await q.evaluate("({c: GAME.crashes, h: GAME.hits, p: GAME.passed, t: GAME.S.t})"); check(r['c'] == 1 and r['h'] == 0 and r['p'] >= 3 and r['t'] > t, f'after a crash it goes on from the gate before ({r}, clock was {t:.1f})'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
            # Acro: the AI takes over a quad that is tilted far over and saves it
            q = await page('{"course":"oval","mode":"acro"}'); await q.evaluate("window.__ax = null; navigator.getGamepads = () => []"); await q.click('#ghand'); await q.wait_for_timeout(5000)
            await q.evaluate("(() => { const S = GAME.S, a = 65 * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), R = S.R, U = S.U; S.y = 9; S.R = R.map((v, i) => v * c - U[i] * s); S.U = U.map((v, i) => v * c + R[i] * s); window.__t0 = S.t; })()")
            for _ in range(150):
                await q.wait_for_timeout(200)
                if await q.evaluate('GAME.S.t > __t0 + 4 || GAME.crashes > 0'):
                    break
            r = await q.evaluate("({up: GAME.S.U[1], y: GAME.S.y, crashes: GAME.crashes, net: COP.state})"); check(r['up'] > 0.8 and not r['crashes'], f'Acro: the AI saves a quad rolled over by 65 deg ({r})'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
            # the cube: a whoop, its own colour, collisions with thin pipes, sides in order, lap time to beat; everything as before afterwards
            q = await page('{"course":"cube-spin","craft":"velox"}'); await q.evaluate("window.__ax = null; navigator.getGamepads = () => []"); await q.fill('#gbeat', '1,9')
            r = await q.evaluate("""(async () => { const o = {craft: GAME.opt.craft, hidden: ['gcraft', 'gpilot', 'gpractise'].every(i => !document.getElementById(i).getBoundingClientRect().width)};
              const go = async (x, z, vx, vz) => { const S = GAME.S, t = GAME.S.t; Object.assign(S, {x, y: 0.9, z, vx, vy: 0, vz, state: 'fly', T: 9.81}); for (let i = 0; i < 100 && GAME.S.t < t + 0.25 && GAME.S.state === 'fly'; i++) await new Promise(r => setTimeout(r, 50)); return [GAME.passed, GAME.hits, GAME.crashes]; };
              o.through = [await go(0, -0.4, 0, 1.2), await go(0.2, 0, 1.2, 0), await go(0, -0.4, 0, 1.2)]; o.beat = document.getElementById('gbeatinfo').textContent; o.touch = await go(0.31, -0.45, 0, 1); o.crash = await go(0.31, -0.6, 0, 4); return o; })()""")
            check(r['craft'] == 'meteor' and r['hidden'] and r['through'] == [[1, 0, 0], [2, 0, 0], [3, 0, 0]] and 'beaten by' in r['beat'], f'cube: in, out, lap ({r})'); check(r['touch'][1] >= 1 and r['touch'][2] == 0 and r['crash'][2] == 1, 'cube: touching a pipe bounces, hitting it fast is a crash')
            await q.select_option('#gcourse', 'oval'); await q.wait_for_timeout(400); r = await q.evaluate("[GAME.opt.craft, document.getElementById('aimode').value, GAME.bridge.max]"); check(r[:2] == ['velox', 'gate'], f'after the cube everything is as before ({r})'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
            # it practises: faster than at the start, only clean laps kept, the values survive a reload and stay in the game
            q = await page('{"course":"straight"}'); await q.click('#gpractise'); await q.evaluate("window.__raf = requestAnimationFrame; window.requestAnimationFrame = () => 0; 1")
            for _ in range(420):                                       # flown ahead instead of waited for: a slow machine only needs longer
                r = await q.evaluate("(() => { for (let i = 0; i < 120; i++) GAME.skip(1 / 30); const D = GAME.coach.D; return {n: D.log.length, kept: D.log.filter(e => e.res === 'kept').length, start: D.start, t: D.t, crashes: GAME.crashes}; })()")
                if r['kept'] >= 2 and r['t'] < r['start'] * 0.97 or r['n'] >= 25:                # the steps are random: some runs start slowly
                    break
            await q.evaluate('window.requestAnimationFrame = window.__raf; 1'); check(r['kept'] >= 2 and r['t'] < r['start'] * 0.97, f'the AI practises and gets faster ({r})')
            await q.click('#gpractise'); r = await q.evaluate("({on: GAME.coach.on, game: COP.P.speed, base: COP.BASE.speed, text: document.getElementById('gptext').textContent, vis: document.getElementById('gpcv').getBoundingClientRect().height})")
            check(not r['on'] and r['game'] != r['base'] and '% faster' in r['text'] and r['vis'] > 60, f"practised values stay, curve and text are there ({r})")
            await q.reload(); await q.wait_for_timeout(700); await q.click('#vgame'); await q.wait_for_timeout(700); check(await q.evaluate('COP.P.speed') == r['game'], 'and after a reload'); check(not q.errs, f'no page errors {q.errs[:3]}'); await q.context.close()
        part, _, share = a.part.partition(':')
        if part in ('', 'hand') and not a.only_net and not a.only_late:
            await by_hand()
        # 3: the AI flies every course
        runs = [] if a.only_extra or a.only_net else [('straight', '', 4), ('slalom', '', 5), ('hills', '', 5), ('oval', '', 6), ('race', '', 5)]
        if a.full or a.only_extra:
            runs += [('oval', '"craft":"meteor"', 5), ('slalom', '"color":"blue"', 5), ('race', '"light":"evening"', 5), ('oval', '"color":"pink","light":"overcast"', 6), ('race', '"craft":"meteor","color":"pink"', 5), ('oval', '"fast":1', 9)]

        async def fly(course, extra, need):
            net = '"pilot":"policy"' in extra
            q = await page('{"course":"%s"%s}' % (course, ',' + extra if extra else '')); await q.wait_for_timeout(1500)
            if 'fast' in extra:
                await q.evaluate("document.getElementById('aispd').value = 25")
            for _ in range(80 if net else 0):
                await q.wait_for_timeout(250)
                if 'loaded' in await q.text_content('#aipolinfo'):
                    break
            await q.evaluate("window.__ax[5] = 1"); r = None
            for _ in range(a.seconds * 4):
                await q.wait_for_timeout(1000); r = await q.evaluate("({p: GAME.passed, h: GAME.hits, m: GAME.missed, c: GAME.crashes, l: GAME.laps.map(x => [+x.t.toFixed(1), x.who, x.clean]), st: COP.state, fps: Math.round(COP.fps), cnt: COP.count.n, t: +GAME.S.t.toFixed(0)})")
                if r['c'] > 1 or r['t'] >= a.seconds or r['p'] >= need + 1 or r['l'] and course in ('straight', 'slalom', 'hills'):
                    break
            if a.shot:
                await q.screenshot(path=f'{a.shot}-{course}{len(extra)}.png')
            print(f"      {course:9s}{extra:34s} gates {r['p']} hit {r['h']} missed {r['m']} crashes {r['c']} laps {r['l']} {r['fps']} looks/s, {r['t']} s, {r['st']} {q.errs[:2] or ''}"); await q.context.close()
            return r['p'] >= need and not r['c'] and (not net or 'cube' in course or abs(r['cnt'] - r['p']) <= 1)
        runs += [] if a.only_net else [(c, '"mode":"acro"', n) for c, n in (('slalom', 5), ('hills', 5), ('oval', 6))]      # Acro: nothing levels by itself, the AI has to
        if a.ort and NET.is_file():                                     # the trained network that comes with the page; its gate counter agrees with the game
            runs += [(c, '"mode":"acro","pilot":"policy"', n) for c, n in (('slalom', 5), ('oval', 8), ('race', 8))]
            runs += [(c, '"pilot":"policy"', n) for c, n in (('straight', 4), ('slalom', 5), ('hills', 5), ('oval', 9), ('race', 9))]
        if a.ort and NET.with_name('policy-cube.onnx').is_file():
            runs += [(c, '"pilot":"policy"', n) for c, n in (('cube-spin', 10), ('cube-weave', 10), ('cube-clover', 10))]
        if a.ort and NET.with_name('policy-late.onnx').is_file():       # sticks 133 ms late, as with a game in another window
            late = [(c, '"lag":"133","pilot":"policy"', n) for c, n in (('slalom', 5), ('hills', 5), ('oval', 7), ('race', 7))]; runs = late if a.only_late else runs + late
        if part == 'hand':
            runs = []
        if share:                                                       # fly:2/3 = the second third of the flights, so that GitHub can fly them side by side
            k, of = map(int, share.split('/')); runs = runs[k - 1::of]
        for course, extra, need in runs:
            ok = await fly(course, extra, need) or await fly(course, extra, need); check(ok, f'AI flies {course} {extra}: at least {need} gates, no crash')
        await b.close()
    print('FAILED: ' + '; '.join(FAIL) if FAIL else 'ALL OK'); sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--only-net', action='store_true'); ap.add_argument('--only-late', action='store_true'); ap.add_argument('--full', action='store_true'); ap.add_argument('--only-extra', action='store_true'); ap.add_argument('--part', default='', help='hand: only what the pilot does; fly: only the flights of the AI; fly:2/3: the second third of them'); ap.add_argument('--shot'); ap.add_argument('--seconds', type=int, default=45)
    asyncio.run(main(ap.parse_args()))
