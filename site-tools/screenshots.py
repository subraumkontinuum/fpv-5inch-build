#!/usr/bin/env python3
"""Screenshots of the ground station page (tools/live_telemetry.html) for README and docs.

Everything is simulated, nothing needs a radio or a quad:
- telemetry: a fake Pocket over Web Serial sends the LUA lines of mnvr.lua (a hover with a SQUARE running)
- video: Chromium's fake camera plays a drawn test picture with OSD text (no real camera image)
- map: tiles are replaced by plain grey squares (no imagery in the screenshots)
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
    const pitch = (-3 + Math.sin(s)).toFixed(1), roll = (2 * Math.cos(s * 1.3)).toFixed(1);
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

        # live, desktop
        pg, errs = await page(1440, 1700)
        await pg.click('#usbbtn')
        await pg.click('#vbtn')
        await pg.evaluate("document.getElementById('mnsel').value = '2'")
        await pg.wait_for_timeout(9000)
        await pg.screenshot(path=str(OUT / 'live-telemetry.png'), full_page=True)
        print('live', errs)
        # full-screen HUD over the (fake) video
        await pg.click('#hudbtn'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=str(OUT / 'ground-station-hud.png'))
        await pg.keyboard.press('Escape')
        # live, phone
        pg, errs = await page(410, 860, 2)
        await pg.click('#usbbtn')
        await pg.evaluate("document.getElementById('mnsel').value = '2'")
        await pg.wait_for_timeout(5000)
        await pg.screenshot(path=str(OUT / 'live-telemetry-mobile.png'))
        print('mobile', errs)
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


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--leaflet', help='folder with leaflet.js / leaflet.css (else loaded from unpkg.com)')
    ap.add_argument('--bbl', help='a .BBL file for the Blackbox tab screenshot')
    ap.add_argument('--diff', default=str(ROOT / 'config/velox-5in/betaflight-4.5.1-diff.txt'))
    ap.add_argument('--batteries', help='JSON list of battery-log entries for the Batteries tab screenshot')
    asyncio.run(main(ap.parse_args()))
