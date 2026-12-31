#!/usr/bin/env python3
"""Screenshots of the ground station page (tools/live_telemetry.html) for README and docs.

Everything is simulated, nothing needs a radio or a quad:
- telemetry: a fake Pocket over Web Serial sends the LUA lines of mnvr.lua (a hover with a SQUARE running)
- video: Chromium's fake camera plays a drawn test picture with OSD text (no real camera image);
  for the AI copilot a drawn toy car driving around
- map: tiles are replaced by plain grey squares (no imagery in the screenshots)
- built-in simulator: really flown while the pictures are taken, by the trained network and the practising AI
- Blackbox / Config check / Batteries: a real .BBL and the Velox diff, if given

Usage:
  npm pack leaflet@1.9.4 && tar xzf leaflet-1.9.4.tgz        # Leaflet, if unpkg.com is not reachable
  python site-tools/screenshots.py --leaflet package/dist --bbl BTFL_BLACKBOX_LOG.BBL
Needs: pip install playwright pillow && playwright install chromium
"""
import argparse, asyncio, io, json, math, os, random, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'tools/live_telemetry.html').as_uri()
OUT = ROOT / 'docs/images'


def font(size):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 'C:/Windows/Fonts/consolab.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def test_video(path, frames=50):
    """Y4M test clip: sky, hills, field, OSD text. Clearly a drawing, not a camera picture."""
    W, H = 640, 480
    rnd = random.Random(3)
    blobs = [(rnd.randint(0, W), rnd.randint(260, H), rnd.randint(14, 26)) for _ in range(40)]
    f = font(24)
    with open(path, 'wb') as out:
        out.write(f'YUV4MPEG2 W{W} H{H} F25:1 Ip A1:1 C420jpeg\n'.encode())
        for k in range(frames):
            im = Image.new('RGB', (W, H))
            d = ImageDraw.Draw(im)
            for y in range(230):
                c = int(130 + y * 0.35)
                d.line([(0, y), (W, y)], fill=(110, c, 220))
            d.polygon([(0, 235), (130, 210), (260, 228), (420, 205), (640, 232), (640, 260), (0, 260)], fill=(90, 120, 90))
            d.rectangle([0, 248, W, H], fill=(84, 134, 62))
            for x, y, r in blobs:
                xx = (x + k * 2) % W
                d.ellipse([xx - r, y - r / 2, xx + r, y + r / 2], fill=(68, 112, 52))
            d.line([(300, 200), (340, 200)], fill='white', width=2)
            d.line([(320, 180), (320, 220)], fill='white', width=2)
            for txt, xy in (('23.1V', (20, 20)), ('ANGL', (290, 20)), ('00:42', (540, 20)), ('6.5M', (300, 410)),
                            ('11.2A  355MAH', (20, 440)), ('SAT 11', (520, 440))):
                d.text(xy, txt, font=f, fill='white', stroke_width=2, stroke_fill='black')
            y, u, v = im.convert('YCbCr').split()
            out.write(b'FRAME\n' + y.tobytes() + u.resize((W // 2, H // 2)).tobytes() + v.resize((W // 2, H // 2)).tobytes())


def car_video(path, frames=240):
    """Y4M drawing of a toy car driving around on a tiled floor, next to a red box of the same colour,
    for the AI copilot screenshot (object mode). Clearly a drawing."""
    W, H = 640, 360
    f = font(18)
    with open(path, 'wb') as out:
        out.write(f'YUV4MPEG2 W{W} H{H} F30:1 Ip A1:1 C420jpeg\n'.encode())
        for k in range(frames):
            t = k / 30
            img = Image.new('RGB', (W, H), (95, 100, 105))
            d = ImageDraw.Draw(img)
            for y in range(0, H, 32):
                for x in range(0, W, 32):
                    if (x // 32 + y // 32) % 2 == 0:
                        d.rectangle([x, y, x + 31, y + 31], fill=(105, 110, 112))
            d.rectangle([0, 300, W, H], fill=(70, 75, 70))
            d.rectangle([520, 60, 600, 110], fill=(200, 40, 40))
            cx, cy = 320 + 170 * math.sin(t * 0.9), 190 + 60 * math.sin(t * 1.3)
            sc = 1 + 0.25 * math.sin(t * 0.5)
            w2, h2 = 34 * sc, 18 * sc
            for wx in (-0.6, 0.6):
                for wy in (-1, 1):
                    r = 7 * sc
                    d.ellipse([cx + wx * w2 - r, cy + wy * h2 - r, cx + wx * w2 + r, cy + wy * h2 + r], fill=(15, 15, 15))
            d.rectangle([cx - w2, cy - h2, cx + w2, cy + h2], fill=(200, 40, 40))
            d.rectangle([cx - w2 * 0.45, cy - h2, cx + w2 * 0.45, cy - h2 * 0.2], fill=(30, 30, 40))
            d.rectangle([cx + w2 * 0.8, cy - h2 * 0.5, cx + w2 * 0.95, cy + h2 * 0.5], fill=(250, 230, 120))
            d.text((12, 12), 'TEST PICTURE: TOY CAR', font=f, fill=(235, 235, 235))
            yuv = img.convert('YCbCr')
            y_, u_, v_ = yuv.split()
            out.write(b'FRAME\n' + y_.tobytes() + u_.resize((W // 2, H // 2)).tobytes() + v_.resize((W // 2, H // 2)).tobytes())


def grey_tile():
    b = io.BytesIO()
    Image.new('RGB', (256, 256), (205, 207, 210)).save(b, 'PNG')
    return b.getvalue()


# fake Pocket: T lines (telemetry) and M lines (manoeuvre state), as mnvr.lua sends them
FAKE_RADIO = r"""
(() => {
  const enc = new TextEncoder(); let t0 = performance.now();
  function line() {
    const s = (performance.now() - t0) / 1000;
    const v = (23.6 - s * 0.05).toFixed(2), a = (11 + Math.sin(s * 3)).toFixed(1), mah = Math.round(340 + s * 3);
    const lat = (50.0 + 0.00003 * Math.sin(s / 2)).toFixed(7), lon = (10.0 + 0.00004 * Math.cos(s / 2)).toFixed(7);
    const pitch = (3 - Math.sin(s)).toFixed(1),                    // as Betaflight sends it: nose down is plus
       roll = (2 * Math.cos(s * 1.3)).toFixed(1);
    const T = `T,${v},${a},${mah},72,98,-55,-58,9,25,100,${lat},${lon},11,13,45,${(6 + Math.sin(s / 3) * 0.5).toFixed(1)},0.2,${pitch},${roll},45,ANGL\n`;
    const el = Math.round(Math.min(1550, 200 + s * 40));
    const M = `M,run,2,20,${el},1550,1,running SQUARE\n`;
    const K = `K,${Math.round(22 * Math.sin(s * 1.1))},${Math.round(16 * Math.sin(s * 0.7 + 1))},-24,${Math.round(8 * Math.sin(s * 0.4))},50,1,1,-1,-1\n`;
    return enc.encode(T + M + K);
  }
  const port = {open: async () => {}, addEventListener() {},
    writable: {getWriter: () => ({write: async () => {}})},
    readable: {getReader: () => ({read: async () => { await new Promise(r => setTimeout(r, 200)); return {value: line(), done: false}; }})}};
  Object.defineProperty(navigator, 'serial', {configurable: true, value: {requestPort: async () => port, getPorts: async () => [port]}});
})();
"""


async def main(a):
    tmp = Path(tempfile.gettempdir()) / 'skydroid'
    tmp.mkdir(exist_ok=True)
    clip = tmp / 'test-picture.y4m'
    test_video(clip)
    leaf = Path(a.leaflet) if a.leaflet else None
    tile = grey_tile()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
                                          f'--use-file-for-fake-video-capture={clip}'])

        async def page(w, h, scale=1):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=scale)
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(FAKE_RADIO)
            await pg.add_init_script("try{if(!sessionStorage.getItem('shot')){localStorage.clear();sessionStorage.setItem('shot','1')}}catch(e){}")
            if leaf:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(leaf / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(body=tile, content_type='image/png'))
            await pg.goto(PAGE)
            await pg.wait_for_timeout(500)
            return pg, errs

        # live, desktop: the whole cockpit is one screen
        pg, errs = await page(1600, 960)
        await pg.click('#usbbtn')
        await pg.click('#vbtn')
        await pg.evaluate("document.getElementById('mnsel').value = '2'")
        await pg.wait_for_timeout(9000)
        await pg.screenshot(path=str(OUT / 'live-telemetry.png'))
        print('live', errs)
        # live, phone
        pg, errs = await page(410, 860, 2)
        await pg.click('#usbbtn')
        await pg.evaluate("document.getElementById('mnsel').value = '2'")
        await pg.wait_for_timeout(5000)
        await pg.screenshot(path=str(OUT / 'live-telemetry-mobile.png'))
        print('mobile', errs)
        # gyro over USB: a stand-in for Betaflight answers the page's questions
        from tracks_test import MOCK
        pg, errs = await page(1600, 960, 2); await pg.evaluate("DECK.show('gyro', true)"); await pg.evaluate(MOCK, 16.384); await pg.wait_for_timeout(11000)
        await (await pg.query_selector('#d_mid')).screenshot(path=str(OUT / 'ground-station-gyro.png')); print('gyro', errs, await pg.text_content('#gyinfo'))
        # tools
        pg, errs = await page(1400, 900)
        if a.bbl:
            await pg.click('nav.tabs button[data-t=bb]')
            await pg.set_input_files('#bbfile', a.bbl)
            await pg.wait_for_timeout(12000)
            await pg.add_style_tag(content='header,nav.tabs{position:static!important}')  # sticky bars would cover an element shot
            await (await pg.query_selector('#bbout')).screenshot(path=str(OUT / 'ground-station-blackbox.png'))
        diff = Path(a.diff)
        if diff.exists():
            await pg.click('nav.tabs button[data-t=cfg]')
            await pg.fill('#cfgin', diff.read_text())
            await pg.click('#cfgrun')
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=str(OUT / 'ground-station-config-check.png'))
        if a.batteries:
            entries = json.loads(Path(a.batteries).read_text())
            await pg.evaluate("l => { localStorage.setItem('packlog', JSON.stringify(l)); }", entries)
            await pg.reload()
            await pg.wait_for_timeout(400)
            await pg.click('nav.tabs button[data-t=bat]')
            await pg.set_viewport_size({'width': 1400, 'height': 600})
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=str(OUT / 'ground-station-batteries.png'))
        print('tools', errs)
        await b.close()
        # AI copilot following a (drawn) toy car, object mode
        car = tmp / 'toy-car.y4m'
        car_video(car)
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
                                          f'--use-file-for-fake-video-capture={car}'])
        pg, errs = await page(1600, 960)
        await pg.click('#usbbtn')
        await pg.click('#vbtn')
        await pg.wait_for_timeout(2500)
        await pg.select_option('#aimode', 'object')
        await pg.click('#aipick')
        await pg.wait_for_timeout(300)
        cur = await pg.evaluate("""(() => { const v = document.getElementById('vid'), c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight;
          const x = c.getContext('2d'); x.drawImage(v, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let sx = 0, sy = 0, n = 0;
          for (let y = 0; y < c.height; y++) for (let k = 0; k < c.width; k++) { const i = (y * c.width + k) * 4; if (d[i] > 160 && d[i+1] < 80 && !(y < 115 && k > 510)) { sx += k; sy += y; n++; } }
          const r = document.getElementById('aiov').getBoundingClientRect(); return [sx / n / c.width, sy / n / c.height, r.left, r.top, r.width, r.height, c.width / c.height]; })()""")
        fx, fy, L, T, Wd, Hd, ar = cur
        pw = min(Wd, Hd * ar); ph = pw / ar; ox = L + (Wd - pw) / 2; oy = T + (Hd - ph) / 2
        cx, cy, hw, hh = ox + fx * pw, oy + fy * ph, 46 / 640 * pw, 28 / 360 * ph
        await pg.mouse.move(cx - hw, cy - hh); await pg.mouse.down(); await pg.mouse.move(cx + hw, cy + hh, steps=4); await pg.mouse.up()
        await pg.click('#aion')
        await pg.wait_for_timeout(3000)
        await pg.add_style_tag(content='header,nav.tabs{position:static!important}')
        r1 = await (await pg.query_selector('#centre')).bounding_box()
        r2 = await (await pg.query_selector('#side')).bounding_box()
        await pg.screenshot(path=str(OUT / 'ground-station-ai-copilot.png'),
                            clip={'x': r1['x'], 'y': r1['y'], 'width': r2['x'] + r2['width'] - r1['x'], 'height': r1['height']})
        print('ai copilot', errs, await pg.evaluate("document.getElementById('aistate').textContent"))
        await b.close()


async def game(a):
    """The built-in simulator: the trained network on the race track (picture and animation), practising, phone."""
    import http.server, threading
    import update_package
    html = (ROOT / 'tools/live_telemetry.html').read_bytes(); up = Path(tempfile.mkdtemp()); update_package.build(up)

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split('?')[0]; body = html if path == '/' else (up / path[8:]).read_bytes() if path.startswith('/update/') and (up / path[8:]).is_file() else (ROOT / 'ai/models' / path[1:]).read_bytes() if path in ('/policy.onnx', '/policy-cube.onnx', '/policy-acro.onnx', '/policy-late.onnx') else None
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if self.path[1:2] in ('', '?') else 'application/octet-stream'); self.end_headers()
            if body:
                self.wfile.write(body)

        def log_message(self, *x):
            pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    leaf, ort, tile = Path(a.leaflet) if a.leaflet else None, Path(a.ort) if a.ort else None, grey_tile()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])

        async def page(opt, **ctx):
            pg = await (await b.new_context(**ctx)).new_page(); pg.on('pageerror', lambda e: print('  page error', e))
            if leaf:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(leaf / r.request.url.split('/dist/')[1])))
            if ort:
                await pg.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(ort / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(body=tile, content_type='image/png'))
            await pg.add_init_script(f"if (!localStorage.game) localStorage.setItem('game', '{json.dumps(opt)}')")
            await pg.goto(f'http://localhost:{srv.server_address[1]}/'); await pg.wait_for_timeout(600); await pg.click('#vgame'); await pg.wait_for_timeout(600)
            return pg

        async def until(pg, js, seconds=120):
            for _ in range(seconds * 5):
                if await pg.evaluate(js):
                    return True
                await pg.wait_for_timeout(200)
            print('  waited in vain for', js); return False

        async def film(pg, name, ms, size=(640, 360)):
            frames, last, start = [], 0, await pg.evaluate('GAME.clock'); r = await pg.evaluate("(() => { const r = document.getElementById('gcv').getBoundingClientRect(), w = Math.min(r.width, r.height * 16 / 9), h = w * 9 / 16; return {x: r.left + (r.width - w) / 2, y: r.top + (r.height - h) / 2, width: w, height: h}; })()")
            await pg.evaluate("(() => { window.__q = []; window.requestAnimationFrame = f => { __q.push(f); return 0; }; window.__step = () => { const q = __q; __q = []; for (const f of q) f(performance.now()); }; })()")
            while last < ms:                                          # the page draws only when told to: three steps of the simulator per picture of the animation
                for _ in range(3):
                    await pg.wait_for_timeout(35); await pg.evaluate('__step()')
                last = await pg.evaluate('GAME.clock') - start
                im = Image.open(io.BytesIO(await pg.screenshot(clip=r, type='jpeg', quality=92))).convert('RGB').resize(size, Image.LANCZOS); frames.append((im, last))
            ims = [f for f, _ in frames]; dur = [max(40, int(b_[1] - a_[1])) for a_, b_ in zip(frames, frames[1:])] + [120]; f = OUT / name
            ims[0].save(f, save_all=True, append_images=ims[1:], duration=dur, loop=0, quality=62, method=6); print('animation', len(ims), 'pictures', f.stat().st_size // 1024, 'KB', await pg.evaluate('[GAME.passed, GAME.hits]'))

        # the Update tab: a card with older files and a whoop as it comes from the factory, both stand-ins inside the browser
        if a.only in (None, 'update'):
            from update_test import CARD, OLD13, QUAD
            pg = await (await b.new_context(viewport={'width': 1400, 'height': 900})).new_page(); await pg.route(lambda u: 'unpkg' in u, lambda r: r.fulfill(path=str(leaf / r.request.url.split('/dist/')[1])) if leaf else r.continue_()); await pg.route('https://api.github.com/**', lambda r: r.fulfill(json={'tag_name': '2026.12.2'}, headers={'Access-Control-Allow-Origin': '*'}))
            await pg.goto(f'http://localhost:{srv.server_address[1]}/'); await pg.wait_for_timeout(600); await pg.click('#updtab'); await pg.evaluate(CARD, [OLD13, 'card']); await pg.evaluate("async () => { await __put('MODELS/model12.yml', 'header:\\n   name: \"Sim\"\\n'); await __put('FPV5INCH/installed.json', JSON.stringify({version: '2026.12.29', date: '2026-12-29 18-05-00'})); await UPDATE.load(); await UPDATE.use(__card); }")
            await pg.evaluate(QUAD, ['BETAFPVG473_V2', '2026.6.1', {'failsafe_procedure': 'DROP', 'failsafe_delay': '10', 'gyro_cal_on_first_arm': 'OFF', 'vbat_max_cell_voltage': '440', 'vbat_warning_cell_voltage': '350', 'vbat_min_cell_voltage': '330', 'ibata_scale': '750', 'blackbox_sample_rate': '1/4', 'craft_name': 'METEOR'}, {'0': '0 0 1575 2100 0 0', '1': '1 1 900 1300 0 0', '2': '35 2 1300 1700 0 0', '3': '13 2 1825 2100 0 0', '4': '13 3 1625 2100 0 0', '5': '1 1 1700 2100 0 0', '6': '28 1 1300 1700 0 0'}, ['AIRMODE', 'LED_STRIP', 'GPS']]); await pg.evaluate("async () => { Object.assign(__quad.saved.beacon, {RX_LOST: true, RX_SET: true}); __quad.now = structuredClone(__quad.saved); await UPDATE.useQuad(__port); }")
            await pg.evaluate("document.getElementById('urmsg').lastElementChild.remove()") if 'No internet' in await pg.inner_text('#urmsg') else None; await (await pg.query_selector('#t_upd .grid2')).screenshot(path=str(OUT / 'ground-station-update.png')); print('update', await pg.inner_text('#urstate'), await pg.inner_text('#uqstate')); await pg.context.close()
            if a.only == 'update':
                await b.close(); return
        # hold position: the pilot takes off with the keyboard and hands over
        pg = await page({'course': 'room'}, viewport={'width': 1500, 'height': 940}); await pg.keyboard.down('w'); await until(pg, 'GAME.S.y > 0.75', 30); await pg.keyboard.up('w'); await pg.keyboard.press('b'); await pg.evaluate("document.getElementById('aitune').open = true")
        await until(pg, 'GAME.stay && GAME.stay.t > 12 && Math.abs(COP.out.ail) + Math.abs(COP.out.ele) > 4', 90); await pg.screenshot(path=str(OUT / 'ground-station-hold.png')); print('hold', await pg.evaluate('[COP.state, GAME.stay.max]')); await pg.context.close()
        if a.only == 'hold':
            await b.close(); return
        # the trained network flies the race track: one picture of the page, then an animation of the FPV picture
        pg = await page({'course': 'race', 'pilot': 'policy'}, viewport={'width': 1500, 'height': 900})
        await until(pg, "document.getElementById('aipolinfo').textContent.includes('loaded')"); await pg.evaluate("document.getElementById('gcv').style.imageRendering = 'auto'")
        await pg.click('#ghand'); await until(pg, 'GAME.passed >= 2'); await until(pg, 'COP.count.last && COP.count.last.size > 0.14 && COP.count.last.size < 0.35', 20)
        await pg.screenshot(path=str(OUT / 'ground-station-game.png')); print('game', await pg.evaluate('[GAME.passed, GAME.hits, COP.state]'))
        await until(pg, 'GAME.passed >= 3'); await film(pg, 'ai-network-flying.webp', 9000)
        await pg.context.close()
        # practising: real tries, no drawn curve
        pg = await page({'course': 'straight'}, viewport={'width': 1500, 'height': 900}); await pg.click('#gpractise'); await until(pg, 'GAME.coach.D.log.length >= 16', 420)
        await (await pg.query_selector('#gprac')).screenshot(path=str(OUT / 'ground-station-practise.png')); print('practise', await pg.text_content('#gptext')); await pg.context.close()
        # the cube: the network after a few laps
        pg = await page({'course': 'cube-spin'}, viewport={'width': 1500, 'height': 940}); await until(pg, "document.getElementById('aipolinfo').textContent.includes('cube')"); await pg.click('#ghand')
        await until(pg, 'GAME.laps.length >= 6 && GAME.S.next === 0 && GAME.S.since > 0.6', 90); await pg.screenshot(path=str(OUT / 'ground-station-cube.png')); await film(pg, 'ai-cube-flying.webp', 5000); await pg.context.close()
        # a RaceGOW track: the line pilot after a lap, with the gyro display open
        pg = await page({'course': 'gow-2'}, viewport={'width': 1500, 'height': 940}); await pg.evaluate("DECK.show('gyro', true); GAME.watch(true); 1"); await until(pg, 'GAME.laps.length >= 3 && GAME.S.next === 1 && GAME.S.t - GAME.S.lap.t0 < 0.5', 120)
        await pg.screenshot(path=str(OUT / 'ground-station-racegow.png')); print('racegow', await pg.evaluate('GAME.laps.map(l => l.t.toFixed(2) + (l.clean ? "" : "!"))')); await film(pg, 'racegow-flying.webp', 9000); await pg.context.close()
        # full-screen head-up display over the simulator
        pg = await page({'course': 'race', 'pilot': 'policy'}, viewport={'width': 1440, 'height': 810}); await until(pg, "document.getElementById('aipolinfo').textContent.includes('loaded')"); await pg.click('#ghand'); await pg.click('#hudbtn')
        await until(pg, 'GAME.passed >= 3 && COP.count.last && COP.count.last.size > 0.14 && COP.count.last.size < 0.4', 60); await pg.screenshot(path=str(OUT / 'ground-station-hud.png')); print('hud'); await pg.context.close()
        # phone, just watching
        d = dict(p.devices['Pixel 7']); d['viewport'] = {'width': 412, 'height': 760}; d['device_scale_factor'] = 2; pg = await page({'course': 'oval'}, **d)
        await until(pg, 'GAME.passed >= 1', 90); await pg.evaluate("window.scrollTo(0, 0)"); await pg.wait_for_timeout(1200); await pg.screenshot(path=str(OUT / 'ground-station-game-mobile.png')); print('phone'); await b.close()


async def detect(a):
    """DJI stream, detection, video analysis, list of flights: the page as the website serves it, with the example flight and what was counted in it."""
    def body(name):
        return next((f.read_bytes() for f in (ROOT / 'tools' / (name or 'live_telemetry.html'), ROOT / 'tools/media' / (name or 'x'), ROOT / 'data' / (name or 'x')) if f.is_file()), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']); c = await b.new_context(viewport={'width': 1500, 'height': 940})

        async def serve(r):
            u = r.request.url
            if u.startswith('http://localhost:1/'):
                name = u[19:].split('?')[0]
                if name.startswith('dji'):
                    return await r.fulfill(body=json.dumps({'on': True, 'live': False, 'error': None, 'addresses': ['rtmp://192.168.178.20:1935/live']}), content_type='application/json')
                d = b'{"track": [], "track_from": 0, "track_n": 0, "frames": 0, "last": null, "age": null, "cells": 6, "bad_crc": 0}' if name == 'data.json' else body(name)
                return await (r.fulfill(body=d, content_type='application/octet-stream' if name else 'text/html') if d else r.fulfill(status=404, body=''))
            if 'leaflet' in u and a.leaflet:
                return await r.fulfill(path=str(Path(a.leaflet) / u.split('/dist/')[1]))
            await r.abort()
        await c.route('**/*', serve); q = await c.new_page(); await q.goto('http://localhost:1/'); await q.wait_for_timeout(900)
        await q.click('#vdji'); await q.wait_for_timeout(900); await (await q.query_selector('#centre')).screenshot(path=str(OUT / 'ground-station-dji.png')); await q.evaluate('DJI.stop(); showVideo(false)')
        await q.evaluate("DECK.show('det', true); $('novex').click()"); await q.wait_for_function('FILM.el && FILM.el.currentTime > 15.3 && DETECT.dets.length > 10', timeout=60000); await q.screenshot(path=str(OUT / 'ground-station-detection.png')); print('detection', await q.text_content('#detmsg'))
        await q.click('nav.tabs button[data-t=vid]'); await q.click('#vaex'); await q.wait_for_function('VIDEO.R'); await q.evaluate("$('vavid').pause(); $('vavid').currentTime = 17"); await q.wait_for_timeout(1200); await q.screenshot(path=str(OUT / 'ground-station-video.png'), full_page=True); print('video', await q.text_content('#vahead'))
        await q.click('nav.tabs button[data-t=bb]'); await q.wait_for_timeout(1200); await (await q.query_selector('#t_bb .card')).screenshot(path=str(OUT / 'ground-station-flights.png')); print('flights', await q.text_content('#flsum'))
        # the example with its boxes, picture by picture: the page draws, nothing is painted by hand
        await q.evaluate('''async () => { const v = window.__v = document.createElement('video'); v.muted = true; v.src = await FILM.traffic(); await new Promise(f => { v.onloadeddata = f; }); window.__c = Object.assign(document.createElement('canvas'), {width: 960, height: 540}); }'''); pics = []
        for i in range(72):
            d = await q.evaluate('''async t => { const v = __v, g = __c.getContext('2d'); v.currentTime = t; await new Promise(f => { v.onseeked = f; }); g.drawImage(v, 0, 0, 960, 540); DETECT.paint(g, VIDEO.boxesAt(VIDEO.R, t), 0, 0, 960, 0.9); return __c.toDataURL('image/jpeg', 0.92); }''', 13 + i / 8); pics.append(Image.open(io.BytesIO(__import__('base64').b64decode(d.split(',')[1]))).resize((720, 405)))
        pics[0].save(OUT / 'detection-traffic.webp', save_all=True, append_images=pics[1:], duration=125, loop=0, quality=52, method=6); print('film', (OUT / 'detection-traffic.webp').stat().st_size // 1000, 'KB'); await b.close()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--leaflet', help='folder with leaflet.js / leaflet.css (else loaded from unpkg.com)')
    ap.add_argument('--bbl', help='a .BBL file for the Blackbox tab screenshot')
    ap.add_argument('--diff', default=str(ROOT / 'config/velox-5in/betaflight-4.5.1-diff.txt'))
    ap.add_argument('--batteries', help='JSON list of battery-log entries for the Batteries tab screenshot')
    ap.add_argument('--ort', help='folder with onnxruntime-web dist (else loaded from jsdelivr)')
    ap.add_argument('--only', choices=['page', 'game', 'hold', 'racegow', 'update', 'detect'], help='only the live page and its tools, only the built-in simulator, or only its room or pipe track')
    a = ap.parse_args()
    if a.only not in ('game', 'hold', 'racegow', 'update', 'detect'):
        asyncio.run(main(a))
    if a.only not in ('page', 'detect'):
        asyncio.run(game(a))
    if a.only in (None, 'detect'):
        asyncio.run(detect(a))
