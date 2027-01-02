#!/usr/bin/env python3
"""Headless browser test of the ground station page (tools/live_telemetry.html), also run by CI.

Checks: demo runs without errors; AI copilot finds a gate in a drawn video and steers the right way;
object mode follows a drawn toy car (not the red box of the same colour); copilot output goes to the
radio as A lines over Web Serial; a policy.onnx runs in the page and gives the same sticks as Python.

  python site-tools/page_test.py [--leaflet DIR] [--ort DIR]     (DIR: unpacked npm package 'dist' folders)
Needs: pip install playwright pillow numpy onnxruntime && playwright install chromium
"""
import argparse, asyncio, math, re, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'tools/live_telemetry.html').as_uri()
ONNX = ROOT / 'site-tools/fixtures/policy-smoke.onnx'
FAIL = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        FAIL.append(what)


def y4m(path, draw, frames=180, W=640, H=360):
    with open(path, 'wb') as out:
        out.write(f'YUV4MPEG2 W{W} H{H} F30:1 Ip A1:1 C420jpeg\n'.encode())
        for k in range(frames):
            img = Image.new('RGB', (W, H), (95, 100, 105)); d = ImageDraw.Draw(img)
            for y in range(0, H, 32):
                for x in range(0, W, 32):
                    if (x // 32 + y // 32) % 2 == 0:
                        d.rectangle([x, y, x + 31, y + 31], fill=(105, 110, 112))
            draw(d, k / 30)
            y_, u_, v_ = img.convert('YCbCr').split()
            out.write(b'FRAME\n' + y_.tobytes() + u_.resize((W // 2, H // 2)).tobytes() + v_.resize((W // 2, H // 2)).tobytes())


def gate(d, t):
    cx, s = 320 + 160 * math.sin(t * 1.2), 70
    for dx in (-s, s):
        for dy in (-56, 56):
            d.ellipse([cx + dx - 11, 180 + dy - 11, cx + dx + 11, 180 + dy + 11], fill=(255, 60, 170))


def car(d, t):
    d.rectangle([520, 60, 600, 110], fill=(200, 40, 40))
    cx, cy, sc = 320 + 170 * math.sin(t * 0.9), 190 + 60 * math.sin(t * 1.3), 1 + 0.25 * math.sin(t * 0.5)
    w2, h2 = 34 * sc, 18 * sc
    for wx in (-0.6, 0.6):
        for wy in (-1, 1):
            r = 7 * sc; d.ellipse([cx + wx * w2 - r, cy + wy * h2 - r, cx + wx * w2 + r, cy + wy * h2 + r], fill=(15, 15, 15))
    d.rectangle([cx - w2, cy - h2, cx + w2, cy + h2], fill=(200, 40, 40))
    d.rectangle([cx - w2 * 0.45, cy - h2, cx + w2 * 0.45, cy - h2 * 0.2], fill=(30, 30, 40))
    d.rectangle([cx + w2 * 0.8, cy - h2 * 0.5, cx + w2 * 0.95, cy + h2 * 0.5], fill=(250, 230, 120))


FAKE_SERIAL = """(() => { window.__tx = [];
  const port = {readable: new ReadableStream({start(c) { window.__rx = c; }}),
    writable: new WritableStream({write(ch) { window.__tx.push(new TextDecoder().decode(ch)); }}),
    open: async () => {}, close: async () => {}, getInfo: () => ({usbVendorId: 0x0483, usbProductId: 0x5740}), addEventListener() {}};
  Object.defineProperty(navigator, 'serial', {value: {requestPort: async () => port, getPorts: async () => [], addEventListener() {}}, configurable: true});
})();"""

RED = """(() => { const v = document.getElementById('vid'), c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight;
  const x = c.getContext('2d'); x.drawImage(v, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let sx = 0, sy = 0, n = 0;
  for (let y = 0; y < c.height; y++) for (let k = 0; k < c.width; k++) { const i = (y * c.width + k) * 4; if (d[i] > 160 && d[i+1] < 80 && !(y < 115 && k > 510)) { sx += k; sy += y; n++; } }
  const r = document.getElementById('aiov').getBoundingClientRect(); return [sx / n / c.width, sy / n / c.height, r.left, r.top, r.width, r.height, c.width / c.height]; })()"""


async def main(a):
    tmp = Path(tempfile.mkdtemp())
    y4m(tmp / 'gate.y4m', gate); y4m(tmp / 'car.y4m', car, 240)
    async with async_playwright() as p:
        async def page(video, serial=False):
            b = await p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-video-capture={video}'])
            pg = await b.new_page(viewport={'width': 1440, 'height': 1600})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            if serial:
                await pg.add_init_script(FAKE_SERIAL); await pg.add_init_script("localStorage.setItem('bench', JSON.stringify({t: Date.now(), ok: true})); localStorage.setItem('profile', 'meteor')")          # the radio test is passed
            if a.leaflet:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            if a.ort:
                await pg.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(Path(a.ort) / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.fulfill(status=404, body=''))
            await pg.goto(PAGE + ('' if serial else '?demo'))
            await pg.wait_for_timeout(1200)
            return b, pg, errs

        # 1: demo + gate mode
        b, pg, errs = await page(tmp / 'gate.y4m')
        check(await pg.evaluate("DEMO && document.getElementById('foot').textContent.length > 0"), 'demo runs')
        # heading-up path: flying east with the nose east must point up, a drift to the right must point right
        await pg.evaluate("DECK.show('path')"); await pg.wait_for_timeout(400)          # drawings on a page that is not shown are skipped
        up = await pg.evaluate("""(() => { const g = CanvasRenderingContext2D.prototype, o = g.lineTo, L = []; g.lineTo = function (x, y) { if (this.canvas.id === 'fpath') L.push([x, y]); return o.call(this, x, y); };
          pathCard({pts: Array.from({length: 41}, (_, i) => [i * 0.3, -i * 0.1, 0]), yaw: Math.PI / 2, spdEnd: 3, altEnd: 2}, {}); g.lineTo = o; const c = document.getElementById('fpath'), e = L[40]; return [e[0] - c.width / 2, c.height * 0.72 - e[1]]; })()""")
        check(up[1] > 20 and up[0] > 5, f'predicted path card is heading-up (ahead {up[1]:.0f}, right {up[0]:.0f})')
        await pg.click('#vbtn'); await pg.wait_for_timeout(2000)
        await pg.evaluate("CLIP.start()"); await pg.wait_for_timeout(1800); await pg.evaluate("CLIP.stop()"); await pg.wait_for_timeout(700)
        clip = await pg.evaluate("[CLIP.blob ? CLIP.blob.size : 0, document.getElementById('clipinfo').textContent]"); check(clip[0] > 20000 and 'Saved' in clip[1], f'flight clip is a video file {clip}')
        check(await pg.evaluate("!DEMO && document.getElementById('p_demo').textContent === 'NO SIM'"), 'video on stops the simulated quad')
        await pg.evaluate("COP.hsv = [327, 0.76, 1]; document.getElementById('aion').disabled = false")
        await pg.select_option('#aimode', 'gate'); await pg.click('#aion')
        n = right = 0
        for _ in range(15):
            await pg.wait_for_timeout(200)
            r = await pg.evaluate("COP.last && COP.last.found ? [COP.last.nx, COP.out.rud] : null")
            if r:
                n += 1; right += abs(r[0]) < 0.06 or (r[0] > 0) == (r[1] > 0)
        check(n >= 13 and right == n, f'gate mode: found {n}/15, yaw right way {right}/{n}')
        check(not errs, f'no page errors (gate) {errs}')
        await b.close()

        # 2: object mode follows the toy car, not the red box
        b, pg, errs = await page(tmp / 'car.y4m')
        await pg.click('#vbtn'); await pg.wait_for_timeout(2000)
        await pg.select_option('#aimode', 'object'); await pg.click('#aipick'); await pg.wait_for_timeout(300)
        fx, fy, L, T, W, H, ar = await pg.evaluate(RED)
        pw = min(W, H * ar); ph = pw / ar; ox = L + (W - pw) / 2; oy = T + (H - ph) / 2
        cx, cy, hw, hh = ox + fx * pw, oy + fy * ph, 46 / 640 * pw, 28 / 360 * ph
        await pg.mouse.move(cx - hw, cy - hh); await pg.mouse.down(); await pg.mouse.move(cx + hw, cy + hh, steps=4); await pg.mouse.up()
        await pg.click('#aion')
        n = 0
        for _ in range(20):
            await pg.wait_for_timeout(200)
            n += bool(await pg.evaluate("COP.last && COP.last.found"))
        await pg.evaluate("document.getElementById('vid').pause()"); await pg.wait_for_timeout(800)
        fx, fy = (await pg.evaluate(RED))[:2]
        tx, ty = await pg.evaluate("[(COP.last.nx + 1) / 2, (COP.last.ny + 1) / 2]")
        err = math.hypot((fx - tx) * 640, (fy - ty) * 360)
        check(n >= 18 and err < 8, f'object mode: found {n}/20, box centre {err:.1f} px from the car')
        check(not errs, f'no page errors (object) {errs}')
        await b.close()

        # 3: output to the radio over Web Serial (A lines), and the policy.onnx
        b, pg, errs = await page(tmp / 'gate.y4m', serial=True)
        await pg.click('#usbbtn'); await pg.click('#vbtn'); await pg.wait_for_timeout(2000); await pg.evaluate("() => { DETECT.fit = async () => {}; DETECT.names = ['person', 'car']; DETECT.look = async () => ({dets: [], ms: 5}); }")          # the detection is a stand-in: nobody there
        await pg.evaluate("COP.hsv = [327, 0.76, 1]; document.getElementById('aion').disabled = false")
        await pg.select_option('#aimode', 'gate'); await pg.click('#aion'); await pg.check('#aisend'); await pg.wait_for_timeout(2500)
        lines = [l for l in await pg.evaluate("window.__tx.join('').split('\\n')") if l.startswith('A,')]
        check(len(lines) >= 5 and any(l != 'A,0,0,0' for l in lines) and all(len(l.split(',')) == 4 for l in lines), f'A lines to the radio: {len(lines)}, e.g. {lines[-1] if lines else None}')
        # a real quad gets 30 % at most, even if the slider and the answer of the last simulator flight say more
        await pg.evaluate("() => { const e = document.getElementById('aimax'); e.max = 100; e.value = 100; COP.bridge = {max: 60}; document.getElementById('aigain').value = 20; document.getElementById('aispd').value = 40; window.__tx.length = 0; }"); await pg.wait_for_timeout(1200)
        big = [max(abs(int(v)) for v in l.split(',')[1:4]) for l in await pg.evaluate("window.__tx.join('').split('\\n')") if re.fullmatch(r'A,-?\d+,-?\d+,-?\d+', l)]
        check(len(big) >= 5 and max(big) == 30, f'the radio never gets more than 30 %: {len(big)} lines, most {max(big) if big else None}')
        if a.ort:
            await pg.click('#aion'); await pg.uncheck('#aisend')
            await pg.select_option('#aimode', 'policy')
            await pg.set_input_files('#aionnx', str(ONNX))
            try:
                await pg.wait_for_function("/loaded|could not/.test(document.getElementById('aipolinfo').textContent)", timeout=20000)
            except Exception:
                pass
            info = await pg.evaluate("document.getElementById('aipolinfo').textContent")
            check('loaded' in info, f'policy.onnx loads in the page ({info})')
            await pg.click('#aion'); await pg.wait_for_timeout(2500)
            out = await pg.evaluate("COP.out")
            check(out is not None and any(abs(out[k]) > 0 for k in ('ail', 'ele', 'rud')), f'policy steers: {out}')
            # same numbers as Python for a fixed input
            web = await pg.evaluate("""(async () => { const m = new Float32Array(9216); for (let i = 0; i < 9216; i += 7) m[i] = 255; const v = new Float32Array(12); v[4] = 1;
              const s = await ort.InferenceSession.create(await (await fetch('data:application/octet-stream;base64,' + window.__onnx)).arrayBuffer());
              return Array.from((await s.run({mask: new ort.Tensor('float32', m, [1, 3, 48, 64]), vec: new ort.Tensor('float32', v, [1, 12])})).sticks.data); })()""".replace(
                "window.__onnx", repr(__import__('base64').b64encode(ONNX.read_bytes()).decode())))
            import onnxruntime as rt
            m = np.zeros(9216, np.float32); m[::7] = 255; v = np.zeros((1, 12), np.float32); v[0, 4] = 1
            ref = rt.InferenceSession(str(ONNX)).run(None, {'mask': m.reshape(1, 3, 48, 64), 'vec': v})[0][0]
            check(np.abs(np.array(web) - ref).max() < 1e-4, f'browser and Python give the same sticks (diff {np.abs(np.array(web) - ref).max():.1e})')
        check(not errs, f'no page errors (serial/policy) {errs}')
        await b.close()
    print('FAILED: ' + '; '.join(FAIL) if FAIL else 'ALL OK')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--leaflet'); ap.add_argument('--ort')
    asyncio.run(main(ap.parse_args()))
