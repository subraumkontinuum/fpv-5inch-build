#!/usr/bin/env python3
"""The safety net (docs/44-safety-net.md) is tried on purpose: foreign web pages, devices without the key, a trained network and a
person in the box against a real radio. The "radio" is a serial port made here; every stick line that reaches it is counted.
  python site-tools/safety_test.py [--leaflet DIR] [--ort DIR] [--people PHOTO]     PHOTO with people: also asks the real detection model (needs --ort)
"""
import argparse, asyncio, base64, http.client, json, os, re, socket, subprocess, sys, tempfile, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT / 'site-tools'))
FAIL = []
def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok: FAIL.append(what)

def ask(host, port, path, body=None, head=None, name=None):
    """One request with exactly these headers -> (status, text, headers)."""
    c = http.client.HTTPConnection(host, port, timeout=8); h = {'Host': name or f'{host}:{port}', **(head or {})}
    c.request('GET' if body is None else 'POST', path, None if body is None else json.dumps(body), h)
    r = c.getresponse(); t = r.read(4000) if 'stream' not in path else r.read(20); out = r.status, t.decode('utf-8', 'replace'), dict(r.getheaders()); c.close(); return out

def start(args, tmp, env=None, wait=None):
    p = subprocess.Popen([sys.executable, '-u', *map(str, args)], cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, **(env or {})}); out = []
    threading.Thread(target=lambda: [out.append(l) for l in p.stdout], daemon=True).start()
    for _ in range(150):
        if p.poll() is not None or wait and re.search(wait, ''.join(out)): break
        time.sleep(0.1)
    time.sleep(0.5); return p, out

def lan():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try: s.connect(('192.0.2.1', 9)); ip = s.getsockname()[0]
        except OSError: return None
    return None if ip.startswith('127.') else ip

def who_may_ask(tmp):
    print('\nWho may talk to the ground station'); GS, KEY = ROOT / 'tools/live_telemetry.py', 'test-key-123'
    p, out = start([GS, '--http', 8131], tmp, wait='Live page'); J = {'Content-Type': 'text/plain'}; own = {**J, 'Origin': 'http://127.0.0.1:8131'}
    try:
        cmd = {'mode': 'gate', 'action': 'start'}; a = lambda path, body=None, head=None, name=None: ask('127.0.0.1', 8131, path, body, head, name)
        check(a('/api/state')[0] == 200 and a('/')[0] == 200, 'this PC: page and telemetry')
        check(a('/api/copilot', cmd, J)[0] == 200, 'a program on this PC (MCP server) may choose the target')
        for o in ('https://example.org', 'null', 'http://localhost:3000', 'http://127.0.0.1:8131.example.org'):
            check(a('/api/copilot', cmd, {**J, 'Origin': o})[0] == 403 and a('/api/state', None, {'Origin': o})[0] == 403, f'another web page is refused: {o}')
        check(a('/stream', None, {'Sec-Fetch-Site': 'cross-site', 'Sec-Fetch-Mode': 'no-cors'})[0] == 403, 'the same without an Origin header: refused')
        check(a('/api/state', name='evil.example:8131')[0] == 403, 'a foreign name that points to this PC: refused')
        check('DENY' == a('/')[2].get('X-Frame-Options'), 'no other page can show this one inside itself')
        t = json.loads(a('/ai', {'ail': 30}, J)[1]); check(not t['ok'] and 'only the page' in t['error'], 'sticks: a program without the page is refused')
        t = json.loads(a('/ai', {'ail': 30}, own)[1]); check('no radio port' in t['error'], 'sticks: the page itself gets through (no radio here)')
        import mcp_server; names = [x.name for x in asyncio.run(mcp_server.server.list_tools())]; check(len(names) == 5 and not any(w in n for n in names for w in ('stick', 'arm', 'throttle')), f'no tool for sticks, throttle or arming: {names}')
    finally: p.terminate()
    ip = lan()
    if not ip: print('      no network here, the key is not tested'); return
    p, out = start([GS, '--http', 8132, '--bind', '0.0.0.0', '--key', KEY], tmp, wait='Live page')
    try:
        a = lambda path, body=None, head=None: ask(ip, 8132, path, body, head); B = {'Authorization': 'Bearer ' + KEY}
        check(a('/api/state')[0] == 401 and a('/')[0] == 401 and a('/api/state', None, {'Authorization': 'Bearer wrong-key'})[0] == 401, 'another device without the key or with a wrong one: refused')
        check(a('/api/state', None, B)[0] == 200 and a('/api/copilot', {'mode': 'gate'}, B)[0] == 200, 'with the key: telemetry and target')
        t = json.loads(a('/ai', {'ail': 30}, {**B, 'Origin': f'http://{ip}:8132'})[1]); check(not t['ok'] and 'on this PC' in t['error'], 'sticks from another device: refused even with the key')
        check(a('/api/copilot', {'mode': 'gate'}, {**B, 'Origin': 'https://example.org'})[0] == 403, 'another web page is refused even with the key')
        s, _, h = a(f'/?key={KEY}', None, {'Accept': 'text/html'}); ck = h.get('Set-Cookie', ''); check(s == 303 and h.get('Location') == '/' and 'HttpOnly' in ck and 'SameSite=Strict' in ck and KEY not in ck, 'key in the address: kept as a cookie, gone from the address')
        check(a('/api/state', None, {'Cookie': ck.split(';')[0]})[0] == 200, 'the browser gets in with the cookie')
        check(ask('127.0.0.1', 8132, '/api/state')[0] == 200, 'this PC still needs no key')
    finally: p.terminate()
    p, out = start([GS, '--http', 8133, '--bind', '0.0.0.0'], tmp, wait='Live page'); k = re.search(r'with this key: (\S+)', ''.join(out)); p.terminate(); check(bool(k) and len(k[1]) == 8, 'without --key it makes one and prints it')
    p, out = start([GS, '--http', 8133, '--bind', '0.0.0.0', '--key', 'short'], tmp); check(p.wait(5) != 0 and 'at least 8' in ''.join(out), 'a key that is too short: does not start')
    # the MCP server over the network
    M, hello = ROOT / 'tools/mcp_server.py', {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-03-26', 'capabilities': {}, 'clientInfo': {'name': 'test', 'version': '1'}}}; A = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
    p, out = start([M, '--http', 8134], tmp, wait='MCP server')
    try:
        check(ask('127.0.0.1', 8134, '/mcp', hello, A)[0] == 200, 'MCP server: this PC'); check(ask('127.0.0.1', 8134, '/mcp', hello, {**A, 'Origin': 'https://example.org'})[0] == 403, 'MCP server: another web page is refused')
        try: ask(ip, 8134, '/mcp', hello, A); check(False, 'MCP server: closed to the network unless you ask for it')
        except OSError: check(True, 'MCP server: closed to the network unless you ask for it')
    finally: p.terminate()
    p, out = start([M, '--http', 8135, '--host', '0.0.0.0'], tmp, {'FPV_GS_KEY': KEY}, 'MCP server')
    try: check(ask(ip, 8135, '/mcp', hello, A)[0] == 401 and ask(ip, 8135, '/mcp', hello, {**A, 'Authorization': 'Bearer ' + KEY})[0] == 200, 'MCP server in the network: only with the key')
    finally: p.terminate()
    try: import cv2, numpy, detect  # noqa: F401
    except ImportError: print('      no OpenCV here, the picture server of detect.py is not tested')
    else:
        s = detect.MjpegServer(8136, key=KEY); check(ask(ip, 8136, '/')[0] == 401 and ask(ip, 8136, '/stream')[0] == 401 and ask(ip, 8136, f'/?key={KEY}', None, {'Accept': 'text/html'})[0] == 303, 'picture of detect.py for other devices: only with the key'); s.stop()
    import rtmp_server; r = rtmp_server.RtmpServer(19351)
    class P(rtmp_server.Peer):
        def __init__(self, ip): self.addr, self.server, self.role, self.said = (ip, 1), r, None, []
        def send(self, *a): pass
        def status(self, code, *a): self.said.append(code)
        def play(self): pass
    far, near = P('192.168.1.77'), P('127.0.0.1'); check(far.on_command(['play', 0, None, 'live']) is True and far.role is None and 'NetStream.Play.Failed' in far.said and near.on_command(['play', 0, None, 'live']) is False and near.role == 'play', 'DJI stream: other devices may send it, only this PC may watch it'); r.stop()


def second_lock():
    print('\nThe Python tool checks the sticks again'); import live_telemetry as L; got = []; L.send = lambda s: got.append(s) or True
    def no(body):
        try: L.to_radio(body); return False
        except ValueError: return True
    T = {'tested': True}; check(no({'ail': 5, 'by': 'policy', **T}) and no({'ail': 5, 'by': 'watch', **T}) and no({'ail': 5, 'by': 'object', **T}) and no({'ail': 5, 'by': 'gate', **T}) and no({'ail': 5, 'by': 'marker', 'nobody': False, **T}) and not got, 'a network, riding along, or flying without the check for people: nothing is sent'); check(no({'ail': 5, 'by': 'hold'}) and not got, 'a radio that was never tested: nothing is sent'); L.to_radio({'by': 'stop'}); check(got == ['A,0,0,0\n'], 'letting go always works'); got.clear()
    L.to_radio({'ail': 80, 'ele': -99, 'rud': 12.4, 'thr': 50, 'by': 'gate', 'nobody': True, **T}); L.to_radio({'ail': 4, 'by': 'object', 'nobody': True, **T}); check(got == ['A,30,-30,12\n', 'A,4,0,0\n'], f'30 % at most and never throttle: {got}')
    check(no({'ail': float('nan'), 'by': 'gate', 'nobody': True, **T}), 'a stick that is not a number: refused')


async def real_radio(a, tmp):
    print('\nA real radio on USB, the page in a browser'); import pty, tty
    from playwright.async_api import async_playwright
    from page_test import y4m, car, RED, ONNX
    m, s = pty.openpty(); tty.setraw(m); tty.setraw(s); os.set_blocking(m, False); rx, stop = [b''], threading.Event()
    def radio():                                                    # what mnvr.lua sends: telemetry, sticks in the middle, SB down
        while not stop.is_set():
            try: os.write(m, b'T,4.1,1,10,90,99,-50,-52,8,25,99,,,0,0,0,1.0,0,0,0,0,ANGL\nK,0,0,0,0,100,1,1,0,0\n')
            except BlockingIOError: pass
            try: rx[0] += os.read(m, 65536)
            except BlockingIOError: pass
            time.sleep(0.05)
    threading.Thread(target=radio, daemon=True).start(); y4m(tmp / 'car.y4m', car, 240)
    def lines():
        got = re.findall(rb'^A,(-?\d+),(-?\d+),(-?\d+)$', rx[0], re.M); rx[0] = b''; return [tuple(map(int, g)) for g in got]
    p, out = start([ROOT / 'tools/live_telemetry.py', '--port', os.ttyname(s), '--http', 8137], tmp, wait='Live page')
    try:
        async with async_playwright() as pw:
            async def page(video):
                b = await pw.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-video-capture={video}']); pg = await b.new_page(viewport={'width': 1440, 'height': 1600}); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
                if a.leaflet: await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
                if a.ort: await pg.route('https://cdn.jsdelivr.net/npm/onnxruntime-web@*/dist/**', lambda r: r.fulfill(path=str(Path(a.ort) / r.request.url.split('/dist/')[1])))
                await pg.add_init_script("localStorage.setItem('bench', JSON.stringify({t: Date.now(), ok: true})); localStorage.setItem('profile', 'meteor')"); await pg.goto('http://127.0.0.1:8137/'); await pg.wait_for_timeout(1500); await pg.click('#vbtn'); await pg.wait_for_timeout(2000); return b, pg
            state = lambda pg: pg.evaluate("[COP.on, COP.state, COP.barred(), document.getElementById('aichain').innerText.replace(/\\s+/g, ' ')]")
            b, pg = await page(tmp / 'car.y4m')
            async def mark():
                await pg.evaluate("document.getElementById('vid').pause()"); fx, fy = (await pg.evaluate(RED))[:2]; await pg.evaluate("document.getElementById('vid').play()")
                return ask('127.0.0.1', 8137, '/api/copilot', {'box': [fx - 0.07, fy - 0.075, fx + 0.07, fy + 0.075], 'action': 'start'})[0] == 200
            check(await pg.evaluate("GSX.d.link") == 'lua', 'the page sees a real radio')
            # the detection is a stand-in here: no answer, then nobody, then a person. --people asks the real one
            await pg.evaluate("() => { window.__who = 'silent'; DETECT.fit = async () => {}; DETECT.names = ['person', 'car']; DETECT.look = async () => { if (__who === 'silent') throw new Error('no model'); const L = COP.last, b = L && L.box || [0.4, 0.4, 0.6, 0.6], v = document.getElementById('vid'), r = v.videoHeight / v.videoWidth; return {dets: [[b[0], b[1] * r, b[2] - b[0], (b[3] - b[1]) * r, 0.9, 1], ...(__who === 'person' ? [[0, 0, 1, r, 0.6, 0]] : [[0.01, 0.01, 0.03, 0.06, 0.9, 0]])], ms: 5}; }; }")
            await pg.check('#aisend'); lines(); await mark(); await pg.wait_for_timeout(2500); st = await state(pg); L = lines()
            check(st[0] and not L and 'no check for people' in st[2] and 'no check for people' in st[3], f'detection does not work: it watches, nothing goes to the radio ({st[2]})')
            await pg.evaluate("__who = 'nobody'"); await pg.wait_for_timeout(5000); lines(); await pg.wait_for_timeout(1500); L = lines(); st = await state(pg)
            check(st[0] and len(L) > 15 and max(max(map(abs, l)) for l in L) <= 30, f'nobody in the box (somebody elsewhere in the picture): it steers, {len(L)} lines in 1.5 s, most {max([max(map(abs, l)) for l in L] or [0])} %')
            await pg.evaluate("__who = 'person'"); await pg.wait_for_timeout(1200); lines(); await pg.wait_for_timeout(1000); st = await state(pg); L = lines()
            check(not st[0] and 'person' in st[1] and 'does not follow people' in st[3] and not L, f'a person comes into the box: stopped, nothing goes to the radio, the panel says why ({st[1]})')
            await pg.click('#aion'); await pg.wait_for_timeout(500); check(not (await state(pg))[0], 'Start alone does not bring it back: the object has to be marked again')
            await mark(); await pg.wait_for_timeout(1800); st = await state(pg); check(not st[0] and not any(any(l) for l in lines()), 'marked again with the person still there: stops again')
            await pg.evaluate("__who = 'nobody'"); await pg.evaluate("document.getElementById('aimode').value = 'marker'; document.getElementById('aimode').onchange(); COP.hsv = [0, 0.8, 0.78]; COP.setOn(true)"); await pg.wait_for_timeout(1200); st = await state(pg); L = lines(); check(st[0] and len(L) > 5, f'coloured marker, nobody near it: it steers ({len(L)} lines)')
            await pg.evaluate("__who = 'person'"); await pg.wait_for_timeout(1000); st = await state(pg); check(not st[0], 'somebody wears or carries the marker: stopped')
            # through gates: anybody in the picture counts
            await pg.evaluate("() => { __who = 'nobody'; document.getElementById('aimode').value = 'gate'; document.getElementById('aimode').onchange(); COP.hsv = [0, 0.8, 0.78]; COP.setOn(true); }"); await pg.wait_for_timeout(1600); st = await state(pg); check(st[0] and st[2] == '', f'flying through gates, nobody in the picture: it may steer ({st[1]})')
            await pg.evaluate("__who = 'person'"); await pg.wait_for_timeout(1200); st = await state(pg); check(not st[0] and 'somebody' in st[1], f'somebody comes into the picture: stopped ({st[1]})')
            # a picture in which nobody could be seen is no proof that nobody is there. Noise and darkness are laid over the camera
            for name, css in (('too dark', 'brightness(0.12)'), ('too noisy', None)):
                await pg.evaluate("() => { __who = 'nobody'; const D = CanvasRenderingContext2D.prototype; if (D.__di) D.drawImage = D.__di; }"); await mark(); await pg.wait_for_timeout(1500)
                await pg.evaluate("css => { const D = CanvasRenderingContext2D.prototype; D.__di = D.__di || D.drawImage; D.drawImage = function (v, ...a) { if (v !== document.getElementById('vid') || this.canvas.id) return D.__di.call(this, v, ...a); if (css) { const f = this.filter; this.filter = css; D.__di.call(this, v, ...a); this.filter = f; } else { D.__di.call(this, v, ...a); if (this.canvas.width >= 600) { const q = this.getImageData(0, 0, this.canvas.width, this.canvas.height), d = q.data; for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 300; d[i] += n; d[i + 1] += n; d[i + 2] += n; } this.putImageData(q, 0, 0); } } }; }", css)
                await pg.wait_for_timeout(3200); lines(); await pg.wait_for_timeout(700); st = await state(pg); check(name in st[2] and not any(any(l) for l in lines()), f'picture {name}: nothing goes to the radio ({st[2]})')
            await pg.evaluate("() => { const D = CanvasRenderingContext2D.prototype; D.drawImage = D.__di; }")
            # a detection that hangs: the last "nobody" is too old after 2.5 s
            await pg.evaluate("__who = 'nobody'"); await mark(); await pg.wait_for_timeout(1500); await pg.evaluate("() => { DETECT.look = () => new Promise(() => {}); }"); await pg.wait_for_timeout(3200); lines(); await pg.wait_for_timeout(800); check(not lines() and (await state(pg))[0], 'the detection hangs: after 2.5 s nothing goes to the radio any more')
            await pg.evaluate("COP.setOn(false)")
            if a.ort:                                               # trained networks: the one for the whoop (12 inputs, was not blocked before) and one of the simulator
                for f in (ONNX, ROOT / 'ai/models/policy-late.onnx'):
                    await pg.select_option('#aimode', 'policy'); await pg.wait_for_function("() => !/loading|trained in/.test(document.getElementById('aipolinfo').textContent)", timeout=20000); await pg.set_input_files('#aionnx', str(f)); await pg.wait_for_function("n => document.getElementById('aipolinfo').textContent.startsWith(n)", arg=f.name, timeout=20000)
                    await pg.evaluate("COP.hsv = [0, 0.8, 0.78]; COP.setOn(true)"); lines(); await pg.wait_for_timeout(2000); st = await state(pg); o = await pg.evaluate("COP.out"); L = lines()
                    check(not L and (('simulators only' in st[2] and o is not None) if f is ONNX else not st[0]), f'{f.name}: ' + (f'shows what it would do {o}, nothing goes to the radio' if st[0] else 'does not start') + f' ({len(L)} lines)'); await pg.evaluate("COP.setOn(false)")
            check(not pg.errs, f'no page errors {pg.errs}'); await b.close()
            if a.people and a.ort:
                from PIL import Image, ImageOps; im = ImageOps.contain(Image.open(a.people).convert('RGB'), (640, 360)); W, H = im.size
                def photo(d, t): d._image.paste(im, ((640 - W) // 2, (360 - H) // 2))
                y4m(tmp / 'people.y4m', photo, 60); b, pg = await page(tmp / 'people.y4m'); await pg.check('#aisend')
                D = await pg.evaluate("(async () => { DETECT.S.model = 'coco'; const r = await DETECT.look(document.getElementById('vid'), 0.25); return r.dets.map(d => [DETECT.names[d[5]], d[0], d[1] * 640 / 360, d[0] + d[2], (d[1] + d[3]) * 640 / 360, d[4]]); })()"); print('      found:', [(d[0], round(d[5], 2)) for d in D])
                for d in D:
                    w, h = d[3] - d[1], d[4] - d[2]; box = [max(0, d[1]), max(0, d[2]), min(1, d[3]), min(1, d[4])] if d[0] != 'person' else [d[1] + w * 0.3, d[2] + h * 0.15, d[3] - w * 0.3, d[2] + h * 0.5]
                    lines(); ask('127.0.0.1', 8137, '/api/copilot', {'box': box, 'action': 'start'}); await pg.wait_for_timeout(4000); st = await state(pg); L = lines(); print(f'      box on {d[0]}: on {st[0]}, {st[1]!r}, {len(L)} lines, look {await pg.evaluate("COP.who.ms | 0")} ms')
                    if d[0] == 'person': check(not st[0] and 'person' in st[1] and not any(any(l) for l in L), 'real photo, real model: does not follow the person')
                await b.close()
    finally: stop.set(); p.terminate()


async def main(a):
    tmp = Path(tempfile.mkdtemp()); await asyncio.to_thread(who_may_ask, tmp); second_lock()
    if os.name == 'nt': print('the radio test needs Linux or macOS')
    else: await real_radio(a, tmp)
    print('\n' + ('FAILED: ' + '; '.join(FAIL) if FAIL else 'ALL OK')); sys.stdout.flush(); os._exit(1 if FAIL else 0)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet'); ap.add_argument('--ort'); ap.add_argument('--people')
    asyncio.run(main(ap.parse_args()))
