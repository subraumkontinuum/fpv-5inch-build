#!/usr/bin/env python3
"""Ride along: a whoop is flown by hand, the page only watches and says where it believes to be.

The stand-in pilot has hands: he steers in steps of a twentieth of a second, a bit late and never quite steady, through one 70 cm frame in the room of the simulator, which flies like
the real Meteor75. The page gets what the real one sends: a late, noisy, bent picture, the sticks, the attitude once a second. Where the quad really was is only known to this test.
Then the same over the way of the real quad: the ride is recorded into one video file, opened again, and sent once more as camera picture and radio lines.
  python site-tools/ride_test.py [--leaflet DIR] [--seeds 2] [--wrong] [--wind strong] [--keep FILE]
"""
import argparse, asyncio, json, math, statistics as st, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
INIT = """(() => { let s = %d; Math.random = () => (s = (s * 16807) %% 2147483647) / 2147483647; })();
window.__ax = [0, 0, -1, 0, -1, -1, -1, -1]; navigator.getGamepads = () => window.__pad === false ? [] : [{id: 'Radiomaster Pocket Joystick (Vendor: 1209 Product: 4f54)', index: 0, connected: true, mapping: '', axes: window.__ax, buttons: Array.from({length: 24}, () => ({pressed: false, value: 0}))}];
localStorage.setItem('game', JSON.stringify(%s));"""
# a pilot with hands. He knows where he is, which only a simulator can tell
PILOT="""(sec, kind) => { const Q = FEEL.QUADS.whoop, G = GAME.COURSES.frame.frame, S0 = () => GAME.S, P = window.__p = window.__p || {i: 0, t: 0, shake: [0, 0, 0], n: 0, hold: 0, log: []};
  const cl = (v, a) => Math.max(-a, Math.min(a, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), g = () => { let s = 0; for (let i = 0; i < 6; i++) s += Math.random(); return (s - 3) * 1.41; };
  const WAY = [[0.1, 1.15, -1.5, 0, 2.5], [0.1, 1.15, 1.7, 0, 0], [0.1, 1.2, 1.9, 180, 2], [0.1, 1.15, -1.3, 180, 0], [-0.9, 1.2, -1.6, 90, 1], [0.1, 1.15, -1.7, 0, 1.5], [0.6, 1.25, -1.2, -10, 1]];
  for (let i = 0; i < sec * 60; i++) { const S = S0(); if (i %% 3 === 0) { const w = WAY[P.i %% WAY.length], yaw = Math.atan2(S.F[0], S.F[2]), dx = w[0] - S.x, dy = w[1] - S.y, dz = w[2] - S.z, d = Math.hypot(dx, dz), v = Math.min(0.9, 0.9 * d + 0.05), vx = dx / (d || 1) * v, vz = dz / (d || 1) * v, ax = 1.6 * (vx - S.vx), az = 1.6 * (vz - S.vz), s = Math.sin(yaw), c = Math.cos(yaw), f = ax * s + az * c, r = ax * c - az * s;
      for (let k = 0; k < 3; k++) P.shake[k] = P.shake[k] * 0.9 + 0.022 * g();
      const T = 35 * Q.more * Math.PI / 180, clip = x => cl(x, 0.9), inv = w => { let a = -1, b = 1; for (let i = 0; i < 20; i++) { const m = (a + b) / 2; if (FEEL.does({ail: 100 * m, ele: 0, rud: 0, thr: 0}, Q, true).wr < w) a = m; else b = m; } return a; }, lean = (want, now) => inv(cl(7 * (want * 57.3 - now), 250)), ac = window.__acro,
        a = ac ? lean(Math.atan(r / 9.81), Math.atan2(-S.R[1], S.U[1]) * 57.3) : FEEL.tilt(100 * Math.atan(r / 9.81) / T, Q) / 100, e = ac ? lean(Math.atan(f / 9.81), -Math.asin(cl(S.F[1], 1)) * 57.3) : FEEL.tilt(100 * Math.atan(f / 9.81) / T, Q) / 100, y = FEEL.turn(cl(110 * wrap(w[3] * Math.PI / 180 - yaw), 90), Q) / 100;
      __ax[0] = clip(a + P.shake[0]); __ax[1] = clip(e + P.shake[1]); __ax[3] = clip(y + P.shake[2] * 0.7); const need = (9.81 + 3 * (cl(1.5 * dy, 0.6) - S.vy)) / 9.81 / Math.max(0.6, S.U[1]);
      if (S.state === 'wait' && !S.low) __ax[2] = -1; else { const C = GAME.craft('meteor'), V = 4.0, u = (Math.pow(Math.max(0.05, need) / (C.full * (V / 4) ** 2), 1 / C.ex) - C.idle) / (1 - C.idle); P.trim = cl((P.trim || 0) + 0.004 * (cl(dy, 0.4) - 0.5 * S.vy), 0.2); __ax[2] = cl(FEEL.lift(200 * Math.max(0.01, u + P.trim) - 100, Q) / 100 + 0.01 * g(), 1); }
      if (d < 0.22 && Math.abs(wrap(w[3] * Math.PI / 180 - yaw)) < 0.25) { P.hold += 0.05; if (P.hold > w[4]) { P.i++; P.hold = 0; } } }
    GAME.skip(1 / 60); if (i %% 2 === 0) { const F = COP.own, U = COP.U || 1, q = F.pose, T = F.gates.filter(x => x.n > 10).sort((a, b) => b.n - a.n)[0]; const o = {t: +S0().t.toFixed(2), x: S0().x, y: S0().y, z: S0().z, st: S0().state, say: COP.state}; if (F.on && q && T) { const w = F.gate(T); o.p = [q.x / U, q.y / U + 0.08, q.z / U, q.yaw]; o.g = [w.x / U, w.y / U + 0.08, w.z / U, w.yaw]; o.n = F.gates.length; o.pm = 2 * F.apart(T) / U; o.c = GAME.crashes; } P.log.push(o); } }
  const l = P.log; P.log = []; return l; }""".replace('%%','%')


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


def beside(log, G):
    """How far its own place, seen from the frame, is from the true one (metres), from 10 s on, and how far it says it may be. Not in the 5 s after a crash: the simulator puts the quad somewhere else then."""
    out, n, back = [], 0, -9
    for o in log:
        if o.get('c', n) > n:
            n, back = o['c'], o['t']
        if 'p' not in o or o['t'] < 10 or 0 <= o['t'] - back < 5:
            continue
        t = (o['x'] - G[0], o['y'] - G[1], o['z'] - G[2]); dx, dy, dz = (o['p'][k] - o['g'][k] for k in range(3))
        out.append((min(math.dist((dx * math.cos(b) - dz * math.sin(b), dy, dx * math.sin(b) + dz * math.cos(b)), t) for b in (o['g'][3], o['g'][3] + math.pi)), o['pm']))          # a frame has no front and back
    return out


# what is assumed about quad and camera is wrong on purpose
WRONG = "() => { const M = GAME.craft('meteor'), L = COP.look; COP.wrong = {full: M.full * 0.85, tilt: 35 * 1.08 * 0.88 * Math.PI / 180, quick: 11, lag: 0.07}; COP.wrongDelay = 0.03; COP.look = () => { CAM.tilt += 3; CAM.fov -= 8; try { L(); } finally { CAM.tilt -= 3; CAM.fov += 8; } }; }"
ROWS = "Object.fromEntries(['arfit', 'arblind', 'arseen', 'arsure', 'arpass', 'arsay', 'aihead', 'aistate'].map(k => [k, document.getElementById(k).textContent]))"
# the recorded ride as camera and radio of the real quad: the page gets a picture from getUserMedia and lines from a serial port, nothing else
RADIO = """(() => { const enc = new TextEncoder(), sent = window.__sent = []; 
  const port = {getInfo: () => ({}), open: async () => {}, close: async () => {}, addEventListener() {}, readable: new ReadableStream({start: c => { window.__push = s => c.enqueue(enc.encode(s)); }}), writable: new WritableStream({write: b => { sent.push(new TextDecoder().decode(b)); }})};
  Object.defineProperty(navigator, 'serial', {value: {requestPort: async () => port, getPorts: async () => [], addEventListener() {}}, configurable: true}); })();"""
LIVE = """file => { const push = s => window.__push(s);
  const v = document.createElement('video'), c = document.createElement('canvas'), a = document.createElement('canvas'), g = a.getContext('2d', {willReadFrequently: true}); v.muted = true; c.width = 640; c.height = 360;
  navigator.mediaDevices.getUserMedia = async () => c.captureStream(); navigator.mediaDevices.enumerateDevices = async () => [{kind: 'videoinput', deviceId: 'x', label: 'USB camera'}];
  window.__go = async () => { v.src = URL.createObjectURL(file); await new Promise(r => { v.onloadeddata = r; }); a.width = v.videoWidth; a.height = v.videoHeight; let tk = -99, tt = -99;
    const next = () => { g.drawImage(v, 0, 0); c.getContext('2d').drawImage(a, 0, 0); const px = g.getImageData(0, 360, 640, 16).data, b = []; for (let i = 0; i < 160; i++) b.push(px[(((i / 80 | 0) * 8 + 4) * 640 + i % 80 * 8 + 4) * 4 + 1] > 127 ? 1 : 0); const o = COP.tape.unpack(b);
      if (o) { const t = o.t / 1000, s = [o.ail - 100, o.ele - 100, o.thr - 100, o.rud - 100]; if (t - tk > 0.049) { tk = t; push(`K,${s.join()},100,1,1,-1,-1,${s.join()}\\n`); } if (t - tt > 0.199) { tt = t; push(`T,${(o.volt / 100).toFixed(2)},1,10,90,99,-50,-52,8,25,99,,,0,0,0,1.0,0,${-(o.pitch / 4 - 128)},${o.roll / 4 - 180},${o.yaw / 4},ANGL${o.armed ? '' : '*'}\\n`); } }
      if (v.ended) { window.__over = true; return; } v.requestVideoFrameCallback(next); }; v.onended = () => { window.__over = true; }; v.requestVideoFrameCallback(next); await v.play(); }; }"""


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_text(); tmp = Path(tempfile.mkdtemp())
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])

        async def page(game=None, seed=1):
            pg = await b.new_page(viewport={'width': 1280, 'height': 900}, accept_downloads=True); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
            await pg.add_init_script(INIT % (seed * 31 + 5, json.dumps(game)) if game else RADIO + "localStorage.setItem('profile', 'meteor')")
            if a.leaflet:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgis' in u or 'carto' in u or 'github.io' in u, lambda r: r.fulfill(status=404, body=''))
            await pg.route('http://localhost:1/**', lambda r: r.fulfill(body=html if r.request.url.endswith(':1/') else '', content_type='text/html', status=200 if r.request.url.endswith(':1/') else 404)); await pg.goto('http://localhost:1/'); await pg.wait_for_timeout(400)
            return pg

        async def ride(seed, prep=None, sec=60, record=False, wind='none', acro=False):
            pg = await page({'course': 'frame', 'roomLag': '100', 'wind': wind}, seed); await pg.click('#vgame'); await pg.wait_for_timeout(300); await pg.evaluate('window.requestAnimationFrame = () => 0'); await pg.wait_for_timeout(50)
            if prep:
                await pg.evaluate(prep)
            await pg.evaluate("() => { GAME.skip(0.2); COP.setOn(true); __ax[5] = 1; }"); await pg.evaluate('window.__acro = %s; if (__acro) __ax[5] = 0' % str(acro).lower()); log = []; path = None             # SB is down all the time: nothing may go out all the same
            if record:
                await pg.evaluate("document.getElementById('arrec').click()")
                for _ in range(sec * 15):                          # the recorder needs real time between the pictures
                    log += await pg.evaluate(f'({PILOT})(1 / 15)'); await pg.wait_for_timeout(25)
                async with pg.expect_download() as d:
                    await pg.evaluate("document.getElementById('arrec').click()")
                path = Path(a.keep) if a.keep else tmp / 'ride.webm'; await (await d.value).save_as(path)
            else:
                for _ in range(sec // 5):
                    log += await pg.evaluate(f'({PILOT})(5)')
            r = await pg.evaluate(f"({{...{ROWS}, off: null, through: GAME.through || 0, crashes: GAME.crashes, active: GAME.bridge.active, mode: GAME.data().mode, out: COP.out, G: GAME.COURSES.frame.frame, cam: COP.own.camera()}})"); both = beside(log, r['G']); r['e'] = sorted(e for e, _ in both); r['sure'] = sorted(e for e, pm in both if pm < 0.5); r['errs'] = pg.errs; r['path'] = path; r['cover'] = len(r['e']) / max(1, sum(o['t'] >= 10 for o in log)); await pg.close(); return r

        say = lambda r: f"{st.median(r['e']) * 100:.0f} cm beside the truth, 95 % {r['e'][int(len(r['e']) * 0.95)] * 100:.0f} cm; while it is sure ({len(r['sure']) / len(r['e']) * 100:.0f} % of the time): 95 % {r['sure'][int(len(r['sure']) * 0.95)] * 100:.0f} cm; the page says: {r['arfit']} | {r['arblind']} | {r['arseen']} | sure {r['arsure']} | through {r['arpass']} | {r['arsay']}"
        if a.only:
            for s in range(1, a.seeds + 1):
                r = await ride(s, WRONG if a.wrong else None, wind=a.wind, acro=a.acro); print(s, 'flown through', r['through'], 'crashes', r['crashes'], say(r), r['errs'])
            await b.close(); return 0
        for s in range(1, a.seeds + 1):
            r = await ride(s); check(r['through'] >= 3 and st.median(r['e']) < 0.12 and r['cover'] > 0.9 and r['arsay'].startswith('Good'), f'ride {s}: {say(r)}'); check(not r['active'] and r['out'] is not None, 'SB down the whole time: it shows what it would do, nothing goes out'); check(not r['errs'], f"no page errors {r['errs']}")
        r = await ride(3, WRONG); check(st.median(r['e']) < 0.2, f'thrust, tilt, delay and camera assumed wrong: {say(r)}')
        r = await ride(5, acro=True); check(r['mode'].startswith('ACRO') and r['through'] >= 3 and st.median(r['e']) < 0.15 and not r['errs'], f"in Acro, SB in the middle ({r['mode']}): {say(r)}")
        # SB as on the real whoop: up Angle, middle Acro, down Angle with the AI; in the room and outdoors with the whoop. The Velox keeps what the field says
        pg = await page({'course': 'room', 'wind': 'none'}, 3); await pg.click('#vgame'); await pg.wait_for_timeout(300); await pg.evaluate('window.requestAnimationFrame = () => 0'); m = await pg.evaluate("""() => { const o = {}; for (const [course, craft] of [['room', 'velox'], ['oval', 'meteor'], ['oval', 'velox']]) { for (const [id, v] of [['gcourse', course], ['gcraft', craft]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change')); } o[course + ' ' + craft] = [-1, 0, 1].map(v => { __ax[5] = v; GAME.skip(0.1); return GAME.data().mode.slice(0, 4); }).join(' '); } return o; }"""); check(m == {'room velox': 'ANGL ACRO ANGL', 'oval meteor': 'ANGL ACRO ANGL', 'oval velox': 'ANGL ANGL ANGL'} and not pg.errs, f'SB picks the mode: {m} {pg.errs}'); await pg.close()
        R = await ride(4, sec=40, record=True); size = R['path'].stat().st_size; check(size > 2e5, f"recorded, {size / 1e6:.1f} MB: {say(R)}")
        # opened again in a page that knows nothing
        pg = await page(); await pg.evaluate("document.getElementById('aropen').closest('#airide').hidden = false"); await pg.set_input_files('#aropen', str(R['path'])); await pg.wait_for_timeout(1500)
        check(await pg.evaluate("COP.tape.on && document.getElementById('aimode').value === 'watch' && PROF.cells == 1"), 'opens, chooses the whoop and the mode by itself')
        for _ in range(400):
            await pg.wait_for_timeout(500)
            if await pg.evaluate('!!COP.tape.over'): break
        r = await pg.evaluate(f"({{...{ROWS}, n: COP.tape.n, bad: COP.tape.bad, pass: COP.ride.pass.length, on: COP.on}})"); check(r['n'] > 500 and r['bad'] < r['n'] * 0.02 and not r['on'] and r['pass'] >= 2, f"the same ride from the file, {r['n']} pictures, {r['bad']} unreadable: {r['arfit']} | {r['arblind']} | {r['arseen']} | sure {r['arsure']} | through {r['arpass']} | {r['arsay']}"); check(not pg.errs, f'no page errors {pg.errs}'); await pg.close()
        # over the way of the real quad: camera and radio
        pg = await page(); await pg.evaluate("() => { const i = document.createElement('input'); i.type = 'file'; i.id = '__f'; document.body.append(i); }"); await pg.set_input_files('#__f', str(R['path'])); await pg.evaluate(f"() => ({LIVE})(document.getElementById('__f').files[0])")
        await pg.wait_for_timeout(600); await pg.click('#usbbtn'); await pg.wait_for_timeout(300); await pg.evaluate("() => { document.getElementById('aimode').value = 'watch'; document.getElementById('aimode').onchange(); document.getElementById('vbtn').click(); }"); await pg.evaluate("() => { __go(); }"); await pg.wait_for_timeout(1200)
        size = await pg.evaluate("document.getElementById('aigsize').value"); await pg.evaluate("() => { document.getElementById('aisend').checked = true; COP.setOn(true); }"); await pg.wait_for_timeout(2500); q = await pg.evaluate("[...document.querySelectorAll('#aichain li:not([hidden])')].map(l => l.className + ': ' + l.textContent)"); print('      ', q)
        for _ in range(400):
            await pg.wait_for_timeout(500)
            if await pg.evaluate('!!window.__over'): break
        r = await pg.evaluate(f"({{...{ROWS}, sent: __sent.filter(x => x.startsWith('A')), lines: __sent.length, pass: COP.ride.pass.length}})"); check(r['pass'] >= 2 and r['lines'] > 20, f"as camera picture and radio lines: {r['arfit']} | {r['arblind']} | {r['arseen']} | sure {r['arsure']} | through {r['arpass']} | {r['arsay']}"); check(size == '0.7', f'frame size set to {size} m by itself')
        check(not r['sent'], f"SB down, Steer for real ticked: no stick line to the radio {r['sent'][:3]}"); check(not pg.errs, f'no page errors {pg.errs}'); await pg.close(); await b.close()
    print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--seeds', type=int, default=2); ap.add_argument('--only', action='store_true', help='only the rides, no check'); ap.add_argument('--wrong', action='store_true'); ap.add_argument('--wind', default='none'); ap.add_argument('--acro', action='store_true', help='the stand-in pilot flies in Acro, SB in the middle'); ap.add_argument('--keep', help='keep the recorded ride here')
    sys.exit(asyncio.run(main(ap.parse_args())))
