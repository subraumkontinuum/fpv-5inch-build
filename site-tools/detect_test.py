#!/usr/bin/env python3
"""DJI stream, object detection, video analysis and the list of flights: the real live_telemetry.py, a real RTMP sender (ffmpeg) and the page in a browser.

  python tools/get_models.py                                     # once: YOLO11n
  python site-tools/detect_test.py [--leaflet DIR] [--ort DIR] [--shots DIR]
Needs ffmpeg, playwright, numpy, opencv-python, onnxruntime.
"""
import argparse, asyncio, json, random, subprocess, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
FAIL, HTTP, RTMP = [], 18470, 18471


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


def give(folder): return lambda r: r.fulfill(path=str(Path(folder) / r.request.url.split('/dist/')[1]))


def ff(*a): return ['ffmpeg', '-v', 'error', '-y', *a]


def sender(url, clip): return subprocess.Popen(ff('-re', '-stream_loop', '-1', '-i', clip, '-f', 'lavfi', '-i', 'anullsrc', '-c:v', 'libx264', '-preset', 'ultrafast', '-tune', 'zerolatency', '-g', '30', '-b:v', '2M', '-c:a', 'aac', '-f', 'flv', url), stderr=subprocess.DEVNULL)


def traffic(seed):
    """Drawn traffic: boxes that move, vanish now and then, get doubtful, change their name; a picture that drifts."""
    r, looks = random.Random(seed), []
    objs = [dict(x=r.random(), y=r.random() * 0.5, w=0.02 + r.random() * 0.05, vx=(r.random() - 0.5) * 0.12, vy=(r.random() - 0.5) * 0.05, k=r.choice([3, 3, 4, 9, 1, 0]), a=r.random() * 8, b=6 + r.random() * 14) for _ in range(24)]
    for i in range(100):
        t, d = i * 0.2, []
        for o in objs:
            if not o['a'] < t < o['b'] or r.random() < 0.12:
                continue
            k = 4 if o['k'] == 3 and r.random() < 0.15 else o['k']
            x, y = o['x'] + (o['vx'] + 0.02) * t, o['y'] + o['vy'] * t
            if not 0 < x < 1 - o['w'] or not 0 < y < 0.55:
                continue
            o['n'] = o.get('n', 0) + 1
            d.append([x + r.gauss(0, 0.001), y + r.gauss(0, 0.001), o['w'], o['w'] * 0.7, k, 0.2 + 0.7 * r.random()])
        looks.append([t, d])
    return looks, sum(o.get('n', 0) >= 5 for o in objs)


async def main(a):
    import detect
    names = ['pedestrian', 'people', 'bicycle', 'car', 'van', 'truck', 'tricycle', 'awning-tricycle', 'bus', 'motor', 'others']; tmp = Path(tempfile.mkdtemp()); clip = tmp / 'clip.mp4'
    # a corner of the example, four times as large: COCO sees 3 to 5 vehicles there in every look, not one at the limit
    subprocess.run(ff('-ss', '12', '-t', '6', '-i', str(ROOT / 'tools/media/example-traffic.mp4'), '-vf', 'crop=320:180:560:60,scale=1280:720', '-c:v', 'libx264', '-preset', 'fast', '-g', '15', str(clip)), check=True); subprocess.run(ff('-ss', '3', '-i', str(clip), '-frames:v', '1', str(tmp / 'photo.jpg')), check=True)
    srv = subprocess.Popen([sys.executable, str(ROOT / 'tools/live_telemetry.py'), '--http', str(HTTP), '--dji', str(RTMP)], cwd=tmp, stdout=subprocess.DEVNULL); send = None
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']); c = await b.new_context(viewport={'width': 1500, 'height': 950}, accept_downloads=True); errs = []
            for host, d in (('https://unpkg.com/leaflet@1.9.4/dist/**', a.leaflet), ('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', a.ort)):
                if d:
                    await c.route(host, give(d))
            await c.route(lambda u: any(h in u for h in ('arcgisonline', 'cartocdn', 'github.io')), lambda r: r.fulfill(status=404, body=''))
            q = await c.new_page(); q.on('pageerror', lambda e: errs.append(str(e)[:200])); await asyncio.sleep(1); await q.goto(f'http://localhost:{HTTP}/?cpu'); await q.wait_for_timeout(800)

            async def until(js, sec=60, step=250):
                for _ in range(int(sec * 1000 / step)):
                    if await q.evaluate(js):
                        return True
                    await q.wait_for_timeout(step)
                return False

            async def shot(name, **k):
                if a.shots:
                    await q.screenshot(path=f'{a.shots}/{name}.png', **k)

            # ---- counting: page and command line follow objects in the same way
            same, there, counted = [], 0, 0
            for seed in range(6):
                L, n = traffic(seed); T = detect.Tracker(names)
                for t, d in L:
                    T.update([tuple(x) for x in d], t, 0.35)
                js = await q.evaluate("([L, names]) => { const T = new DETECT.Tracker(names); for (const [t, d] of L) T.update(d.map(([x, y, w, h, k, p]) => [x, y, w, h, p, k]), t, 0.35); return T.totals(); }", [L, names]); same.append(js == T.totals()); there += n; counted += sum(js.values())
            check(all(same), f'page and tools/detect.py count drawn traffic alike ({sum(same)} of 6 runs; the last one {js})'); check(0.85 < counted / there < 1.25, f'{there} drawn objects, interrupted, doubtful and renamed: counted {counted}')

            # ---- the DJI stream
            await q.click('#vdji'); await q.wait_for_timeout(800); check(str(RTMP) in await q.text_content('#djiurl') and 'Waiting' in await q.text_content('#djimsg'), f"DJI: shows the address {await q.text_content('#djiurl')} and waits"); await shot('dji-wait')
            send = sender(f'rtmp://127.0.0.1:{RTMP}/live/drone', str(clip)); check(await until("DJI.live && $('vid').videoWidth === 1280 && $('djiwait').hidden", 15), 'DJI: the picture is in the front window')
            n = await q.evaluate('DJI.shown'); await q.wait_for_timeout(3000); n = await q.evaluate('DJI.shown') - n; check(n > 45, f'DJI: {n / 3:.0f} pictures a second'); check('1280 × 720' in await q.text_content('#vinfo'), 'DJI: ' + await q.text_content('#vinfo'))
            look = await asyncio.to_thread(subprocess.run, ff('-i', f'rtmp://127.0.0.1:{RTMP}/live/drone', '-t', '2', '-f', 'framecrc', '-'), capture_output=True, text=True, timeout=40); check(look.returncode == 0 and len(look.stdout.splitlines()) > 50, 'the same stream plays in another program (VLC, OBS)')

            # ---- detection on and off
            await q.evaluate("DECK.show('det', true)"); await q.click('#detbtn'); check(await until("DETECT.info && DETECT.ms > 0", 90), f"detection on: {await q.text_content('#detmsg')}"); await shot('dji-detect'); above = (ROOT / 'tools/models/visdrone.onnx').is_file(); n = await q.evaluate("DETECT.names.length"); check(n == (11 if above else 80), f"model chosen by itself for a drone: {'VisDrone, it is here' if above else 'COCO, VisDrone is not here'} ({n} kinds)")
            await q.click('#detbtn'); await q.wait_for_timeout(400); check(await q.evaluate("!DETECT.on && !DETECT.dets.length && $('detbtn').textContent === 'Detection off'"), 'detection off: no boxes left')
            send.terminate(); send.wait(); check(await until("!DJI.live && !$('djiwait').hidden", 12), 'drone gone: the page waits again'); send = sender(f'rtmp://127.0.0.1:{RTMP}/live', str(clip)); check(await until("DJI.live", 15), 'drone back: the picture returns by itself')
            with_boxes = q.expect_download(timeout=30000); await q.click('#detrec'); await q.wait_for_timeout(2500)
            async with with_boxes as dl:
                await q.click('#detrec')
            f = await (await dl.value).path(); check(Path(f).stat().st_size > 50000, f'recorded {Path(f).stat().st_size / 1000:.0f} KB of video'); await q.click('#vdji'); send.terminate(); send.wait(); send = None

            # ---- an analog receiver without a signal
            await q.evaluate("""() => { const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 640; c.height = 480; window.__snow = true; setInterval(() => { const im = g.createImageData(640, 480); for (let i = 0; i < im.data.length; i += 4) { const v = window.__snow ? Math.random() * 255 : 128 + 90 * Math.sin(i / 4 % 640 / 60) * Math.cos(i / 2560 / 50); im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); }, 80); $('vid').srcObject = c.captureStream(); $('vid').play(); SRC.kind = 'camera'; showVideo(true); DETECT.set(true); }"""); check(await until("DETECT.lost === 'snow'", 15), 'receiver: snow means no signal'); await q.evaluate("window.__snow = false"); check(await until("DETECT.lost === ''", 10), 'receiver: a picture means signal'); await q.evaluate("DETECT.set(false); stopVideo(); showVideo(false)")

            # ---- video tab: the example, counted beforehand
            await q.click('nav.tabs button[data-t=vid]'); await q.click('#vaex'); check(await until("VIDEO.R && VIDEO.R.example && $('vavid').duration > 25", 15), 'example flight open'); r = await q.evaluate("Object.fromEntries(VIDEO.R.kinds.map(k => [k.n, [k.count, k.most]]))"); check(r.get('car', [0])[0] == 13, f'example, counted with VisDrone: {r}')
            await q.evaluate("$('vavid').pause(); $('vavid').currentTime = 16"); await q.wait_for_timeout(900); n = await q.evaluate("(() => { const c = $('vaov'), p = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < p.length; i += 4) if (p[i]) n++; return n; })()"); check(n > 2000, f'boxes on the paused video ({n} points)'); await shot('video-example', full_page=True)
            # ---- an own video, counted here
            await q.set_input_files('#vafile', str(clip)); check(await until("$('vatitle').textContent === 'clip.mp4' && !$('varun').disabled && !VIDEO.R", 10), 'own video open'); await q.select_option('#varate', '2'); await q.click('#varun'); check(await until("!VIDEO.busy && VIDEO.R", 240), f"own video counted: {await q.text_content('#vamsg')}"); r = await q.evaluate("[VIDEO.R.objects.length, VIDEO.R.looked, VIDEO.R.kinds.map(k => k.n)]"); check(r[1] == 12 and r[0] >= 3, f'{r[1]} looks, {r[0]} objects, {r[2]}')
            async with q.expect_download() as dl:
                await q.click('#vacsv')
            t = Path(await (await dl.value).path()).read_text(); check(t.startswith('id,kind,from_s') and len(t.splitlines()) == r[0] + 1, 'list of objects as CSV')
            await q.set_input_files('#vafile', str(tmp / 'photo.jpg')); await until("$('vatitle').textContent === 'photo.jpg' && !$('varun').disabled", 10); await q.click('#varun'); check(await until("!VIDEO.busy && VIDEO.R && VIDEO.R.still", 60), f"photo: {await q.text_content('#vamsg')}")
            # ---- kept in this browser: results, and a model of one's own
            await q.evaluate("f => fetch('yolo11n.onnx').then(r => r.blob()).then(b => DETECT.use(new File([b], 'mine.onnx')))", None); await q.reload(); await q.wait_for_timeout(900); check('clip.mp4' in await q.text_content('#valist') and 'photo.jpg' in await q.text_content('#valist'), 'after a reload the analyses are still there'); check(await q.evaluate("IDB.get('models', 'coco').then(m => m.name)") == 'mine.onnx', 'a model chosen once stays in this browser')

            # ---- blackbox: all flights
            await q.click('nav.tabs button[data-t=bb]'); n = len(json.loads((ROOT / 'data/flights/index.json').read_text())['flights']); check(await until(f"document.querySelectorAll('#fllist tr.click').length === {n}", 10), f"blackbox: {await q.text_content('#flsum')}")
            await q.select_option('#flquad', 'Velox 5in'); await q.click('#fllist tr.click >> nth=0'); check(await until("BBV.a && !$('bbout').hidden && $('bbtitle').textContent.includes('Hover test 3')", 10), f"opened: {await q.text_content('#bbtitle')}"); await q.wait_for_timeout(600); await shot('blackbox', full_page=True)
            n = await q.evaluate("['bbp1', 'bbp4', 'bbn0', 'bbp5'].map(id => { const c = $(id), p = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < p.length; i += 4) if (p[i]) n++; return n; })"); check(min(n) > 1500, f'its curves are drawn {n}'); await q.click('#bbreplay'); await q.wait_for_timeout(1200); check(await q.evaluate("RP.on && RP.f.length > 500 && RP.f.every(f => f.lat == null)"), 'its replay runs in Live, without positions')
            check(not errs, f'no errors in the page {errs[:3]}'); await b.close()

        # ---- the command line
        r = subprocess.run([sys.executable, str(ROOT / 'tools/detect.py'), '--source', str(clip), '--count', '--every', '5', '--events', str(tmp / 'e.jsonl')], capture_output=True, text=True, timeout=300); ev = [json.loads(x) for x in (tmp / 'e.jsonl').read_text().splitlines()] if (tmp / 'e.jsonl').exists() else []; check(r.returncode == 0 and 'counted' in r.stdout and '180 pictures' in r.stdout and ev and len([e for e in ev if e['event'] == 'appear']) == len([e for e in ev if e['event'] == 'leave']), f'tools/detect.py counts a video: {r.stdout.splitlines()[-1:]} {r.stderr[-200:]}')
        r = subprocess.run([sys.executable, str(ROOT / 'tools/detect.py'), '--source', str(tmp / 'photo.jpg')], capture_output=True, text=True, timeout=120); check(r.returncode == 0 and (tmp / 'photo-objects.jpg').is_file(), 'and a photo')
    finally:
        srv.terminate()
        if send:
            send.terminate()
    print('ALL OK' if not FAIL else 'FAILED: ' + '; '.join(FAIL)); return 1 if FAIL else 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--shots'); sys.exit(asyncio.run(main(ap.parse_args())))
