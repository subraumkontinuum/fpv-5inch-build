#!/usr/bin/env python3
"""The guided radio test of the page, against a stand-in for the Pocket that follows the rules of mnvr.lua and the mixer (L15). A good radio passes, and each broken one has to fail at the right step.
  python site-tools/bench_test.py [--leaflet DIR] [--shot DIR]
"""
import argparse, asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
FAIL = []
# the Pocket: takes A lines, sends K lines 20 times a second. `bad` = what is broken. A hand follows what the page says
RADIO = """bad => { const enc = new TextEncoder(), R = window.R = {ail: 0, ele: 0, thr: -100, rud: 0, sb: -1, sa: -1, ai: [0, 0, 0], t: -1e9, sent: [], dial: 60}; let c0;
  const port = {getInfo: () => ({}), open: async () => {}, close: async () => {}, addEventListener() {}, readable: new ReadableStream({start: c => { c0 = c; }}), writable: new WritableStream({write: b => { for (const l of new TextDecoder().decode(b).split('\\n')) { const m = l.match(/^A,(-?\\d+),(-?\\d+),(-?\\d+)/); if (!m) continue; R.sent.push(+m[1]); if (R.sb !== 1 && bad !== 'sb up') return; const cap = bad === 'cap' ? 100 : 30; R.ai = m.slice(1).map(v => Math.max(-cap, Math.min(cap, +v))); R.t = performance.now(); } }})};
  Object.defineProperty(navigator, 'serial', {value: {requestPort: async () => port, getPorts: async () => [], addEventListener() {}}, configurable: true}); localStorage.setItem('profile', 'meteor');
  setInterval(() => { const free = Math.max(Math.abs(R.ail), Math.abs(R.ele), Math.abs(R.rud)) < 10 || bad === 'stick', on = free && (R.sb === 1 || bad === 'sb up' || bad === 'sb off' && R.was) && (performance.now() - R.t < 300 || bad === 'silent'); if (R.sb === 1) R.was = true; const a = on ? R.ai : [0, 0, 0], k = R.dial / 100, o = [R.ail * k + a[0] + 1, R.ele * k + a[1] - 1, R.thr + (bad === 'throttle' ? Math.abs(a[0]) / 2 : 0), R.rud + a[2]].map(Math.round); if (bad === 'swapped') [o[0], o[1]] = [o[1], o[0]];
    c0.enqueue(enc.encode(`K,${R.ail},${R.ele},${R.thr},${R.rud},60,${R.sa},${R.sb},-1,-1${bad === 'old' ? '' : ',' + o.join()}\\n`)); }, 50);
  setInterval(() => { const s = (document.getElementById('benchsay') || {}).textContent || ''; if (s === R.say) return; R.say = s; setTimeout(() => { if (/Now flip SB down/.test(s)) R.sb = 1; else if (/stick forward/.test(s)) R.ele = 60; else if (/Let go of the stick/.test(s)) R.ele = 0; else if (/Flip SB up/.test(s)) R.sb = -1; else if (/Flip SB down and move/.test(s)) R.sb = 1; }, 400); }, 30); }"""

# the camera of the quad: coloured things on a shelf. `stuck`: covering it changes nothing in what goes out
CAM = """stuck => { const c = document.createElement('canvas'); c.width = 640; c.height = 360; const g = c.getContext('2d'); let q = 7; const r = () => (q = (q * 16807) % 2147483647) / 2147483647, T = Array.from({length: 260}, () => [r() * 800 - 80, r() * 340, 8 + r() * 50, 8 + r() * 45, `hsl(${r() * 360 | 0} 60% ${20 + r() * 60 | 0}%)`]); const t0 = performance.now();
  setInterval(() => { const R = window.R || {}, cover = /Cover the camera|Flip SB up/.test(R.say || '') && performance.now() - (R.cov = R.cov || performance.now()) > 700; g.fillStyle = cover ? '#050505' : '#98958c'; g.fillRect(0, 0, 640, 360); if (!cover) { const x = 22 * Math.sin((performance.now() - t0) / 700); for (const [a, b, w, h, k] of T) { g.fillStyle = k; g.fillRect(a + x, b, w, h); } } if (cover && stuck && window.COP && COP.bench.on && !R.stuck) { R.stuck = true; Object.defineProperty(COP, 'out', {get: () => ({ail: 9, ele: 0, rud: 0}), set() {}}); } }, 33);
  navigator.mediaDevices.getUserMedia = async () => c.captureStream(30); navigator.mediaDevices.enumerateDevices = async () => [{kind: 'videoinput', deviceId: 'x', label: 'USB camera'}]; }"""

def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


async def main(a):
    html = (ROOT / 'tools/live_telemetry.html').read_text()
    async with async_playwright() as p:
        b = await p.chromium.launch()

        async def run(bad=None):
            c = await b.new_context(viewport={'width': 1280, 'height': 900}); pg = await c.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); await pg.add_init_script(f"({RADIO})({'null' if not bad else repr(bad)})")
            if a.leaflet:
                await pg.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
            await pg.route(lambda u: 'arcgis' in u or 'carto' in u or 'github.io' in u, lambda r: r.fulfill(status=404, body='')); await pg.route('http://localhost:1/**', lambda r: r.fulfill(body=html if r.request.url.endswith(':1/') else '', content_type='text/html', status=200 if r.request.url.endswith(':1/') else 404))
            await pg.goto('http://localhost:1/'); await pg.wait_for_timeout(1000); await pg.click('#usbbtn'); await pg.wait_for_timeout(700)
            # before the test: nothing may go out, whatever is ticked
            before = await pg.evaluate("async () => { document.getElementById('aisend').checked = true; COP.hsv = [20, 1, 1]; R.sb = 1; const n = R.sent.length; COP.setOn(true); COP.out = {ail: 20, ele: 0, rud: 0}; await new Promise(f => setTimeout(f, 500)); const r = [R.sent.slice(n).filter(Boolean).length, COP.barred()]; COP.setOn(false); R.sb = -1; return r; }") if not bad else None
            await pg.evaluate("document.getElementById('aitune').open = true"); await pg.click('#aibench'); off = await pg.evaluate("document.getElementById('benchgo').disabled"); await pg.check('#benchok'); await pg.click('#benchgo')
            for _ in range(200):
                await pg.wait_for_timeout(200)
                if a.shot and not bad and _ == 20:
                    await pg.screenshot(path=f'{a.shot}/bench-run.png')
                if not await pg.evaluate('COP.bench.on'): break
            r = await pg.evaluate("({steps: [...document.querySelectorAll('#benchlist li')].map(l => [l.className, l.firstChild.textContent, l.lastChild.textContent]), passed: COP.bench.passed(), say: document.getElementById('benchsay').textContent, barred: COP.barred(), most: Math.max(...R.sent), last: R.sent[R.sent.length - 1]})")
            if a.shot:
                await pg.screenshot(path=f"{a.shot}/bench-{bad or 'ok'}.png".replace(' ', '-'))
            await c.close(); return {**r, 'before': before, 'off': off, 'errs': pg.errs}
        r = await run(); check(r['before'][0] == 0 and 'radio test' in r['before'][1], f"never tested: no stick goes out ({r['before'][1]})"); check(r['off'], 'starts only after "the battery is out"')
        check(r['passed'] and all(s[0] == 'yes' for s in r['steps']) and len(r['steps']) == 8, 'a good radio passes: ' + '; '.join(f'{s[1]}: {s[2]}' for s in r['steps'])); check('radio test' not in r['barred'] and r['last'] == 0, 'then it may steer; the last line of the test is zero'); check(not r['errs'], f"no page errors {r['errs']}")
        # the camera test: a shelf that somebody swings to and fro, then a hand in front of the camera
        for blind in (False, True):
            c = await b.new_context(viewport={'width': 1280, 'height': 900}); pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200])); await pg.add_init_script(f"({RADIO})(null); ({CAM})({str(blind).lower()}); localStorage.setItem('bench', JSON.stringify({{t: Date.now(), ok: true}}))")
            await pg.route(lambda u: 'localhost:1/' not in u, lambda r: r.fulfill(status=404, body='')); await pg.route('http://localhost:1/**', lambda r: r.fulfill(body=html if r.request.url.endswith(':1/') else '', content_type='text/html', status=200 if r.request.url.endswith(':1/') else 404))
            await pg.goto('http://localhost:1/'); await pg.wait_for_timeout(1000); await pg.click('#usbbtn'); await pg.click('#vbtn'); await pg.wait_for_timeout(1200); await pg.evaluate("() => { document.getElementById('aitune').open = true; document.getElementById('aibench').click(); document.getElementById('benchcam').click(); }")
            for _ in range(150):
                await pg.wait_for_timeout(200)
                if not await pg.evaluate('COP.bench.on'): break
            r = await pg.evaluate("[...document.querySelectorAll('#benchlist li')].map(l => [l.className, l.firstChild.textContent, l.lastChild.textContent])"); good = all(s[0] == 'yes' for s in r)
            check(good if not blind else r[2][0] == 'no', ('camera test passes: ' if not blind else 'a page that keeps steering with a covered camera fails: ') + '; '.join(f'{s[1]}: {s[2]}' for s in r)); check(not errs, f'no page errors {errs}'); await c.close()
        for bad, step in [('old', 0), ('sb up', 2), ('throttle', 3), ('swapped', 3), ('cap', 4), ('silent', 5), ('stick', 6), ('sb off', 7)]:
            r = await run(bad); no = [i for i, s in enumerate(r['steps']) if s[0] == 'no']; check(no == [step] and not r['passed'], f"broken radio ({bad}): not passed, {' '.join(r['steps'][no[0]][1:]) if no else r['steps']}")
        await b.close()
    print('ALL OK' if not FAIL else f'{len(FAIL)} FAILED'); return bool(FAIL)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--leaflet'); ap.add_argument('--shot')
    sys.exit(asyncio.run(main(ap.parse_args())))
