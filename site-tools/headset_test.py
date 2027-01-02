#!/usr/bin/env python3
"""The "Quest" button: the picture of the page in another browser over the real way (small server, WebRTC), and how late it is there.

  python site-tools/headset_test.py [--leaflet DIR] [--iwer FILE] [--shot DIR]     --iwer: build/iwer.js of the npm package iwer, Meta's emulator of a Quest: then the big screen is tested too

The picture of the camera carries the time as black and white squares; the other browser reads it, so the delay is measured and not believed.
"""
import argparse, asyncio, json, os, statistics as st, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
BITS = 24
# a camera whose picture says when it was taken: 24 squares = milliseconds of the clock
CAM = """(() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 640; c.height = 480; let k = 0; const draw = () => { const t = Math.round(performance.timeOrigin + performance.now()) % 16777216; g.fillStyle = `hsl(${k++ % 360} 40% 40%)`; g.fillRect(0, 0, 640, 480); for (let i = 0; i < 24; i++) { g.fillStyle = t >> i & 1 ? '#fff' : '#000'; g.fillRect(32 + (i % 12) * 48, 120 + (i / 12 | 0) * 96, 48, 96); } requestAnimationFrame(draw); }; draw();
  navigator.mediaDevices.getUserMedia = async () => c.captureStream(); navigator.mediaDevices.enumerateDevices = async () => [{kind: 'videoinput', deviceId: 'x', label: 'USB camera'}]; })();"""
READ = """(() => { const c = document.createElement('canvas'), g = c.getContext('2d', {willReadFrequently: true}), v = document.getElementById('v'); window.__late = []; const f = () => { if (v.videoWidth) { c.width = 640; c.height = 480; g.drawImage(v, 0, 0, 640, 480); let t = 0; for (let i = 0; i < 24; i++) if (g.getImageData(56 + (i % 12) * 48, 168 + (i / 12 | 0) * 96, 1, 1).data[1] > 128) t |= 1 << i; const d = (Math.round(performance.timeOrigin + performance.now()) % 16777216) - t; if (d >= 0 && d < 5000) __late.push(d); } v.requestVideoFrameCallback(f); }; v.requestVideoFrameCallback(f); })();"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


def ask(url, data=None, **head):
    r = urllib.request.Request(url, data=data, headers=head)
    try:
        with urllib.request.urlopen(r, timeout=5) as a:
            return a.status, a.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except OSError as e:
        return 0, str(e).encode()


async def main(a):
    port = 18100 + os.getpid() % 800; home = tempfile.mkdtemp(); env = {**os.environ, 'FPV_GS_HOME': home}
    srv = subprocess.Popen([sys.executable, str(ROOT / 'tools/live_telemetry.py'), '--dji', str(port + 900), '--http', str(port)], cwd='/tmp', env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); await asyncio.sleep(1.5)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); sys.path.insert(0, str(ROOT / 'tools')); import headset; mine = ','.join(headset.addresses()); direct = {**os.environ, **{k: f"{os.environ.get(k, 'localhost,127.0.0.1')},{mine}" for k in ('no_proxy', 'NO_PROXY')}}          # this machine's own address is never behind a proxy
            b2 = await p.chromium.launch(env=direct, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            pg = await b.new_page(viewport={'width': 1400, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); await pg.add_init_script(CAM)
            if a.leaflet:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgis' in u or 'carto' in u or 'github.io' in u, lambda r: r.fulfill(status=404, body='')); await pg.goto(f'http://localhost:{port}/'); await pg.wait_for_timeout(800)
            check(ask('http://127.0.0.1:8090/')[0] == 0, 'nothing listens in the network before the button is pressed')
            await pg.click('#vbtn'); await pg.wait_for_timeout(800); await pg.click('#vquest'); await pg.wait_for_selector('#qaddr button'); addr = 'http://' + await pg.text_content('#qaddr button'); code = addr.rsplit('/', 1)[1]; host = addr.split('/')[2]; await pg.wait_for_timeout(300)
            check(host.endswith(':8090') and len(code) == 5 and 'Waiting' in await pg.text_content('#qmsg'), f'one click: the address for the headset is there, {len(addr) - 7} characters to type')
            if a.shot:
                await pg.screenshot(path=f'{a.shot}/quest-dialog.png')
            # who gets in
            check(ask(f'http://{host}/wrong')[0] == 404 and ask(f'http://{host}/')[0] == 404, 'without the code: nothing'); check(ask(f'http://127.0.0.1:8090/{code}', Host='evil.example:8090')[0] == 403, 'a foreign name that points here: refused')
            check(ask(f'http://{host}/{code}/hello', b'{}', Origin='http://evil.example')[0] == 403, 'another web page: refused'); check(all(ask(f'http://{host}/{code}/{x}')[0] == 404 for x in ('data.json', 'stream', 'api/state', '../live_telemetry.py')), 'no telemetry, no files there, only the picture')
            # the picture
            async def viewer(url, init='', **k):
                c = await b2.new_context(viewport={'width': 1280, 'height': 720}, **k); q = await c.new_page(); q.errs = []; q.on('pageerror', lambda e: q.errs.append(str(e)[:200])); await q.add_init_script(init) if init else None; await q.goto(url); return q
            t0 = time.time(); q = await viewer(addr); await q.wait_for_function("document.getElementById('v').videoWidth > 0 && document.getElementById('msg').textContent === ''", timeout=20000); t1 = time.time() - t0; await q.evaluate(READ); await q.wait_for_timeout(8000)
            l = sorted(await q.evaluate('__late.slice(40)')); info = await q.text_content('#info'); kind = await q.evaluate("async () => { const o = {}; (await pc.getStats()).forEach(s => { if (s.type === 'codec') o.codec = s.mimeType; if (s.type === 'inbound-rtp') { o.fps = s.framesPerSecond; o.decoder = s.decoderImplementation; o.buffer = Math.round(1000 * s.jitterBufferDelay / s.jitterBufferEmittedCount); } if (s.type === 'remote-candidate') o.to = s.address; }); return o; }")
            weak = float(kind.get('fps') or 0) < 40          # a machine that cannot encode and decode as fast as the pictures come (GitHub's) lags behind by the pictures that wait
            check(len(l) > 40 and st.median(l) < (800 if weak else 120), f"the picture is there after {t1:.1f} s and {st.median(l):.0f} ms late (95 %: {l[int(len(l) * .95)]} ms; two browsers on this one machine, encoded and decoded by the processor). The page says: {info}"); print('      ', kind)
            await pg.wait_for_timeout(1200); check('Connected' in await pg.text_content('#qmsg') and '●' in await pg.text_content('#vquest'), 'and the PC says so: ' + (await pg.text_content('#qmsg')))
            # another picture, the values
            await pg.click('#qclose'); await pg.click('#vgame'); await q.wait_for_function("document.getElementById('v').videoWidth >= 640 && document.getElementById('v').videoWidth !== 640 || document.getElementById('val').textContent.includes('V')", timeout=20000); await q.wait_for_timeout(2500)
            check(await q.evaluate("Math.abs(v.videoWidth / v.videoHeight - 16 / 9) < 0.05") and 'V' in await q.text_content('#val') and 'km/h' in await q.text_content('#val'), 'simulator instead of camera: the same line goes on, with battery and speed: ' + await q.evaluate("[...document.querySelectorAll('#val span')].map(s => s.textContent).join(', ')"))
            if a.shot:
                await q.screenshot(path=f'{a.shot}/quest-window.png')
            # the page on the PC is loaded again: the headset comes back by itself
            await pg.reload(); await pg.wait_for_timeout(1500); await pg.click('#vquest'); await q.wait_for_function("document.getElementById('msg').textContent === '' && v.videoHeight === 480", timeout=30000); check(True, 'page reloaded on the PC: the headset finds back by itself')
            z = await viewer(addr, user_agent='Mozilla/5.0 (X11; Linux x86_64; Quest 3) AppleWebKit/537.36 (KHTML, like Gecko) OculusBrowser/40.0 Chrome/140.0 VR Safari/537.36'); await z.wait_for_selector('#ar', timeout=5000); check(await z.evaluate('BIG') == f"https://{host.split(':')[0]}:8490/{code}" and await z.is_visible('#vr'), 'the window in a Quest offers the big screen'); await z.context.close()
            # the big screen: https with the certificate from tools/headset.py
            big = f"https://{host.split(':')[0]}:8490/{code}"
            if a.iwer:
                x = await viewer(big, Path(a.iwer).read_text() + "\n;(() => { const d = new IWER.XRDevice(IWER.metaQuest3); d.installRuntime({forceInstall: true}); window.__xr = d; })();", ignore_https_errors=True); await x.wait_for_function("document.getElementById('v').videoWidth > 0", timeout=20000); check(await x.evaluate('isSecureContext'), 'https with a certificate made on this PC: the browser takes it as safe')
                await x.wait_for_selector('#ar', timeout=5000); await x.click('#ar'); await x.wait_for_timeout(2500); r = await x.evaluate('({n: XR.drawn, on: !!XR.s, set: XR.set})'); check(r['on'] and r['n'] > 20, f"emulated Quest: the big screen stands in the room, {r['n']} pictures drawn in 2.5 s")
                # is the picture really on the screen in the glasses? The emulator draws into the page: the black and white squares of the camera have to be there
                await x.evaluate("() => { const c = document.getElementById('c'); c.hidden = false; c.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:9;background:#456'; }"); await x.wait_for_timeout(600); from PIL import Image; import io; im = Image.open(io.BytesIO(await x.screenshot(path=f'{a.shot}/quest-big.png' if a.shot else None))).convert('L'); px = im.tobytes(); check(sum(v > 245 for v in px) > 3000 and sum(v < 12 for v in px) > 3000, 'the picture of the camera is on it')
                w0 = r['set']['w']
                await x.evaluate("__xr.controllers.right.updateAxes ? __xr.controllers.right.updateAxes('thumbstick', 0, -1) : 0"); await x.wait_for_timeout(700); await x.evaluate("__xr.controllers.right.updateAxes('thumbstick', 0, 0)"); w1 = await x.evaluate('XR.set.w'); check(w1 > w0 * 1.15, f'stick forward: the screen grows from {w0:.1f} to {w1:.1f} m')
                await x.evaluate("__xr.controllers.right.updateButtonValue('squeeze', 1)"); await x.wait_for_timeout(200); await x.evaluate("__xr.controllers.right.updateButtonValue('squeeze', 0)"); await x.wait_for_timeout(300); check(await x.evaluate('XR.set.head'), 'grip: it stays with the head, like goggles'); check(not x.errs, f'no errors in the headset {x.errs[:3]}'); await x.context.close()
            # off
            await pg.click('#qstop'); await pg.wait_for_timeout(1500); check(ask(f'http://{host}/{code}')[0] == 0 and not (await pg.text_content('#vquest')).endswith('●'), 'switched off: nothing listens any more'); check(not errs and not q.errs, f'no errors {errs[:3]} {q.errs[:3]}'); await b.close(); await b2.close()
        again = json.loads((Path(home) / 'headset.json').read_text())['code']; check(again == code and oct((Path(home) / 'headset.key').stat().st_mode)[-3:] == '600', 'the code stays for the next time, the key is readable only for this user')
    finally:
        srv.terminate()
    print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--iwer'); ap.add_argument('--shot')
    sys.exit(asyncio.run(main(ap.parse_args())))
