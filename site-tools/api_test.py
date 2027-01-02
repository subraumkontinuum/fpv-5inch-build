#!/usr/bin/env python3
"""Control API (stage 6) and MCP server against a running live_telemetry.py with simulated Liftoff data,
and the page applying an LLM command (object box) in a headless browser.
  python site-tools/api_test.py [--leaflet DIR]
"""
import argparse, asyncio, json, math, socket, struct, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT / 'site-tools'))
FAIL = []
def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok: FAIL.append(what)

def liftoff_sender(port, stop):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); t = 0.0
    while not stop.is_set():
        pos, q, vel = (math.sin(t) * 5, 2.0, t), (0, 0, 0, 1), (0, 0, 3)
        pkt = struct.pack('<f3f4f3f3f4f2fB4f', t, *pos, *q, *vel, 0, 0, 0, 0, 0, 0, 0, 0.8, 16.0, 4, 1, 1, 1, 1)
        s.sendto(pkt, ('127.0.0.1', port)); t += 0.01; time.sleep(0.01)   # ≈ 100 packets/s like the game

def j(url, body=None, page=False):                          # page: like the page itself, which a browser marks with its origin
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type': 'application/json', **({'Origin': '/'.join(url.split('/')[:3])} if page else {})})
    with urllib.request.urlopen(req, timeout=3) as r: return json.loads(r.read())

async def main(a):
    http, udp = 8111, 9133
    tmp = Path(tempfile.mkdtemp())
    proc = subprocess.Popen([sys.executable, str(ROOT / 'tools/live_telemetry.py'), '--liftoff', str(udp), '--http', str(http)], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stop = threading.Event(); threading.Thread(target=liftoff_sender, args=(udp, stop), daemon=True).start()
    base = f'http://127.0.0.1:{http}'
    try:
        time.sleep(2)
        st = j(base + '/api/state')
        check(st['telemetry'].get('link') == 'liftoff' and st['telemetry'].get('frames', 0) > 5, f"GET /api/state: link {st['telemetry'].get('link')}, frames {st['telemetry'].get('frames')}")
        r = j(base + '/api/copilot', {'mode': 'banana'}); check(not r['ok'] and 'mode' in r['error'], 'bad mode refused')
        r = j(base + '/api/copilot', {'box': [0.5, 0.5, 0.4, 0.6]}); check(not r['ok'], 'bad box refused')
        r = j(base + '/api/manoeuvre', {'n': 2, 'size': 20}); check(not r['ok'] and 'radio' in r['error'], 'manoeuvre without a radio refused')
        time.sleep(1)
        ses = j(base + '/api/session?rows=5'); check(ses['rows_total'] > 0 and len(ses['rows']) <= 5, f"GET /api/session: {ses['rows_total']} rows logged")
        # MCP tools against the same server
        import os; os.environ['FPV_GS_URL'] = base
        import importlib, mcp_server; importlib.reload(mcp_server)
        tools = await mcp_server.server.list_tools()
        names = sorted(t.name for t in tools)
        check(names == ['get_session', 'get_state', 'set_copilot', 'start_manoeuvre', 'stop_manoeuvre'], f'MCP tools: {names}')
        check(not any('stick' in t.name for t in tools), 'no MCP tool for the sticks')
        import base64, io
        from PIL import Image
        pic = io.BytesIO(); Image.new('RGB', (384, 216), (90, 120, 150)).save(pic, 'JPEG'); r = j(base + '/gate-picture', {'jpg': base64.b64encode(pic.getvalue()).decode(), 'age': 5, 'tilt': 20, 'fov': 120, 'track': ''}, True)
        d = tmp / r['folder'] if r.get('ok') else None; check(d is not None and (d / '00001.jpg').is_file() and len((d / 'poses.csv').read_text().splitlines()) > 5, f'POST /gate-picture saves the picture and where the quad was ({r})')
        st2 = mcp_server.get_state(); check(st2['telemetry']['link'] == 'liftoff', 'MCP get_state works')
        # the page applies an LLM command: follow the toy car in this box
        from page_test import y4m, car
        y4m(tmp / 'car.y4m', car, 240)
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', f'--use-file-for-fake-video-capture={tmp / "car.y4m"}'])
            pg = await b.new_page(viewport={'width': 1440, 'height': 1600}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            if a.leaflet:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await pg.goto(base + '/'); await pg.wait_for_timeout(1500)
            await pg.click('#vbtn'); await pg.wait_for_timeout(2000)
            await pg.evaluate("document.getElementById('vid').pause()")
            from page_test import RED
            fx, fy = (await pg.evaluate(RED))[:2]
            box = [fx - 0.07, fy - 0.075, fx + 0.07, fy + 0.075]
            r = mcp_server.set_copilot(box=box, action='start'); check(r['ok'], 'MCP set_copilot(box, start) queued')
            await pg.wait_for_timeout(1000); await pg.evaluate("document.getElementById('vid').play()"); await pg.wait_for_timeout(2500)
            st3 = mcp_server.get_state()['copilot'] or {}
            check(st3.get('mode') == 'object' and st3.get('on') and st3.get('found'), f"page follows the object from the API: {st3.get('state')}")
            check(st3.get('steering_out') is False, 'steering for real still off (the pilot decides)')
            sent = []
            pg.on('request', lambda rq: sent.append(rq.post_data) if rq.url.endswith('/ai') else None)
            await pg.check('#aisend'); await pg.check('#aithr'); await pg.wait_for_timeout(1200)
            bodies = [json.loads(b) for b in sent if b]
            thr_ok = bodies and all(b.get('thr') is not None and -100 <= b['thr'] <= 100 for b in bodies[-5:])
            check(thr_ok, f'AI throttle sent with steering (sim): {len(bodies)} /ai lines, last {bodies[-1] if bodies else None}')
            await pg.uncheck('#aithr'); sent.clear(); await pg.wait_for_timeout(600)
            bodies = [json.loads(b) for b in sent if b]
            check(bodies and bodies[-1].get('thr') is None, 'AI throttle off: no thr sent, throttle stays the pilot\'s')
            await pg.uncheck('#aisend')
            hz = await pg.evaluate("FAST.hz")
            check(hz > 25, f'fast lane: page gets {hz:.0f} telemetry values/s (was 5)')
            fps = await pg.evaluate("COP.fps")
            check(fps > 17, f'copilot runs at {fps:.0f} frames/s (was 15)')
            check(not errs, f'no page errors {errs}')
            await b.close()
    finally:
        stop.set(); proc.terminate()
    print('FAILED: ' + '; '.join(FAIL) if FAIL else 'ALL OK'); sys.exit(1 if FAIL else 0)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet')
    asyncio.run(main(ap.parse_args()))
