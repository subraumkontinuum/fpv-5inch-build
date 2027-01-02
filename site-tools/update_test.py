#!/usr/bin/env python3
"""The Update tab: radio files onto an SD card, settings into a quad. Card and quad are stand-ins inside the browser.

Card: refused when it is no radio card; first flash keeps the old files, writes, reads back; trims and receiver number stay; an own model on our number moves; newer version = warning;
a write error puts the old files back; damaged download changes nothing; an interrupted update is noticed; going back brings every byte back, also to before the first flash.
Quad: a stand-in that speaks Betaflight's command line: differences, untick, write, restart, compare, put back; a refused line saves nothing; an unknown board is left alone; read only until asked.
  python site-tools/update_test.py [--leaflet DIR] [--shot PREFIX]
"""
import argparse, asyncio, http.server, json, re, sys, tempfile, threading
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'site-tools'))
import sounds, update_package  # noqa: E402
FAIL = []
# as EdgeTX writes a model back: three blanks, quotes, trims, receiver number
OLD13 = '''semver: 2.10.0
header: 
   name: "Meteor75"
   bitmap: ""
   labels: ""
   modelId: 
      0: 
         val: 7
timers: 
   0: 
      start: 0
      name: "Fly"
flightModeData: 
   0: 
      trim: 
         0: 
            value: 3
            mode: 0
         2: 
            value: -18
            mode: 0
      name: "Dial"
      swtch: "NONE"
      gvars: 
         0: 
            val: 61
         1: 
            val: 60
         2: 
            val: 1
thrTraceSrc: Thr
'''
CARD = """async ([old13, name]) => { const o = await navigator.storage.getDirectory(); try { await o.removeEntry(name, {recursive: true}); } catch (e) {} const r = await o.getDirectoryHandle(name, {create: true}); window.__card = r;
  window.__put = async (p, t) => { const q = p.split('/'); let d = r; for (const x of q.slice(0, -1)) d = await d.getDirectoryHandle(x, {create: true}); const w = await (await d.getFileHandle(q[q.length - 1], {create: true})).createWritable(); await w.write(t); await w.close(); };
  window.__get = async p => { const q = p.split('/'); let d = r; try { for (const x of q.slice(0, -1)) d = await d.getDirectoryHandle(x); return await (await (await d.getFileHandle(q[q.length - 1])).getFile()).text(); } catch (e) { return null; } };
  window.__tree = async () => { const o = {}; const go = async (d, p) => { for await (const [n, h] of d.entries()) if (h.kind === 'directory') { if (n !== 'FPV5INCH') await go(h, p + n + '/'); } else o[p + n] = await (await h.getFile()).text(); }; await go(r, ''); return o; };
  for (const d of ['MODELS', 'SCRIPTS', 'SOUNDS', 'RADIO']) await r.getDirectoryHandle(d, {create: true});
  await __put('RADIO/radio.yml', 'checksum: 1\\nsemver: 2.10.0\\nboard: pocket\\n'); await __put('MODELS/model00.yml', 'header:\\n   name: "POCKET"\\n'); await __put('MODELS/model13.yml', old13); await __put('MODELS/model12.yml', 'header:\\n   name: "WING"\\ntimers:\\n'); await __put('SCRIPTS/TELEMETRY/mnvr.lua', '-- old'); }"""
# a quad: Betaflight's command line with what it holds; save keeps it, exit forgets; both restart (the port goes away)
QUAD = """([board, fw, set, aux, off]) => { const F = ['AIRMODE', 'TELEMETRY', 'OSD', 'GPS', 'LED_STRIP'], N = {set: {...set}, aux: {...aux}, feat: Object.fromEntries(F.map(f => [f, !off.includes(f)])), beacon: {RX_LOST: false, RX_SET: false}, prof: [{angle_limit: '60'}, {angle_limit: '55'}], adj: {}, rate: [0, 1, 2].map(i => ({rateprofile_name: '-', thr_mid: i === 1 ? '40' : '50', thr_hover: '50', roll_rc_rate: i === 1 ? '5' : '7', pitch_rc_rate: '7', yaw_rc_rate: '7', roll_expo: '0', pitch_expo: '0', yaw_expo: '0', roll_srate: '67', pitch_srate: '67', yaw_srate: '67'})), p: 0, r: 1};
  const S = window.__quad = {saved: structuredClone(N), now: structuredClone(N), said: [], refuse: '', opens: 0, saves: 0}; const enc = new TextEncoder(); let ctl = null, cli = false, line = '', ctx = null;
  const out = t => { if (ctl) ctl.enqueue(enc.encode(t.replace(/\\n/g, '\\r\\n'))); }, away = () => { cli = false; S.now = structuredClone(S.saved); const c = ctl; ctl = null; setTimeout(() => { try { c.close(); } catch (e) {} }, 60); };
  const dump = () => { const q = S.now; let t = `\\n# version\\n# Betaflight / STM32G474 (G474) ${fw} Aug  3 2026 / 02:34:05 (6dbc4218f) MSP API: 1.48\\n\\n# start the command batch\\nbatch start\\n\\nboard_name ${board}\\nmanufacturer_id BEFH\\n\\n# name: METEOR\\n\\n# feature\\n`; for (const f in q.feat) t += `feature -${f}\\n`; for (const f in q.feat) if (q.feat[f]) t += `feature ${f}\\n`; t += '\\n# beacon\\n'; for (const f in q.beacon) t += `beacon ${q.beacon[f] ? '' : '-'}${f}\\n`; t += '\\n# aux\\n'; for (let i = 0; i < 20; i++) t += `aux ${i} ${q.aux[i] || '0 0 900 900 0 0'}\\n`; t += '\\n# adjrange\\n'; for (let i = 0; i < 30; i++) t += `adjrange ${i} 0 ${q.adj[i] || '0 900 900 0 0 0 0'}\\n`; t += '\\n# master\\n'; for (const k in q.set) t += `set ${k} = ${q.set[k]}\\n`;
    q.prof.forEach((p, i) => { t += `\\nprofile ${i}\\n\\n# profile ${i}\\n`; for (const k in p) t += `set ${k} = ${p[k]}\\n`; }); t += `\\n# restore original profile selection\\nprofile ${q.p}\\n`; q.rate.forEach((p, i) => { t += `\\nrateprofile ${i}\\n\\n# rateprofile ${i}\\n`; for (const k in p) t += `set ${k} = ${p[k]}\\n`; }); return t + `\\n# restore original rateprofile selection\\nrateprofile ${q.r}\\n\\n# save configuration\\nsave\\n`; };
  const run = l => { S.said.push(l); const q = S.now; let m; if (l === 'exit') return away(); if (l === 'save') { S.saves++; S.saved = structuredClone(q); return away(); } if (l === 'dump all') return out(l + '\\n' + dump() + '\\n# ');
    if (S.refuse && l.includes(S.refuse)) return out(l + '\\n###ERROR IN set: INVALID VALUE###\\n\\n# '); if ((m = /^rateprofile (\\d)$/.exec(l))) { q.r = +m[1]; return out(l + '\\n# '); } if ((m = /^(feature|beacon) (-?)(\\w+)$/.exec(l))) { (m[1] === 'feature' ? q.feat : q.beacon)[m[3]] = !m[2]; return out(l + '\\n\\n# '); } if ((m = /^aux (\\d+) (.*)$/.exec(l))) { q.aux[m[1]] = m[2]; return out(l + '\\n\\n# '); } if ((m = /^adjrange (\\d+) 0 (.*)$/.exec(l))) { q.adj[m[1]] = m[2]; return out(l + '\\n\\n# '); }
    if ((m = /^set (\\w+) = (.*)$/.exec(l))) { const T = m[1] in q.set ? q.set : m[1] in q.prof[0] ? q.prof[q.p] : m[1] in q.rate[0] ? q.rate[q.r] : null; if (!T) return out(l + '\\n###ERROR IN set: INVALID NAME###\\n\\n# '); T[m[1]] = m[2]; return out(l + `\\n${m[1]} set to ${m[2]}\\n\\n# `); } out(l + '\\n###ERROR: UNKNOWN COMMAND###\\n\\n# '); };
  return window.__port = {fake: true, getInfo: () => ({}), open: async () => { S.opens++; if (ctl) throw new Error('already open'); if (S.slow) { S.slow--; throw new Error('Failed to open'); } __port.readable = new ReadableStream({start(c) { ctl = c; }, cancel() { ctl = null; }}); __port.writable = new WritableStream({write(b) { for (const ch of new TextDecoder().decode(b)) { if (!cli) { if (ch === '#') { cli = true; line = ''; out("\\nEntering CLI Mode, type 'exit' to reboot, or 'help'\\n\\n# "); } continue; } if (ch === '\\n') { const l = line; line = ''; run(l); } else line += ch; } }}); }, close: async () => {}}, 1; }"""


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what, flush=True)
    if not ok:
        FAIL.append(what)


async def main(a):
    tmp = Path(tempfile.mkdtemp()); M = update_package.build(tmp / 'update'); html = (ROOT / 'tools/live_telemetry.html').read_bytes(); bad = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            p = self.path.split('?')[0]; f = tmp / p.lstrip('/'); body = html if p == '/' else bad.get(p) or (f.read_bytes() if p.startswith('/update/') and '..' not in p and f.is_file() else None)
            self.send_response(200 if body else 404); self.send_header('Content-Type', 'text/html; charset=utf-8' if p == '/' else 'application/octet-stream'); self.end_headers()
            if body:
                self.wfile.write(body)

        def do_POST(self): self.send_response(404); self.end_headers()
        def log_message(self, *x): pass
    srv = http.server.ThreadingHTTPServer(('localhost', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(); c = await b.new_context(viewport={'width': 1500, 'height': 1000}, accept_downloads=True); q = await c.new_page(); errs = []; q.on('pageerror', lambda e: errs.append(str(e)[:200]))
        if a.leaflet:
            await q.route('https://unpkg.com/leaflet@1.9.4/dist/**', lambda r: r.fulfill(path=str(Path(a.leaflet) / r.request.url.split('/dist/')[1])))
        await q.route(lambda u: 'github.io' in u or 'arcgisonline' in u or 'cartocdn' in u, lambda r: r.abort()); await q.route('https://api.github.com/**', lambda r: r.fulfill(json={'tag_name': '2026.12.2'}, headers={'Access-Control-Allow-Origin': '*'}))
        await q.goto(f'http://localhost:{srv.server_address[1]}/'); await q.wait_for_timeout(600); await q.click('#updtab'); T = lambda i: q.inner_text('#' + i); shot = lambda n: q.screenshot(path=f'{a.shot}-{n}.png', full_page=True) if a.shot else asyncio.sleep(0)

        # ---- radio
        await q.evaluate("async () => { const o = await navigator.storage.getDirectory(); await UPDATE.use(await o.getDirectoryHandle('empty', {create: true})); }"); check('not the card' in await T('urstate') and await q.is_disabled('#urflash'), 'a folder that is no radio card: ' + (await T('urstate')).replace('\n', ': '))
        await q.evaluate(CARD, [OLD13, 'card']); before = await q.evaluate('__tree()'); await q.evaluate('UPDATE.use(__card)'); v = M['radio']['version']
        check(f'Version {v} is ready' in await T('urstate') and not await q.is_disabled('#urflash') and await q.evaluate('__tree()') == before, 'the card is read, nothing changed yet: ' + (await T('urmsg')).replace('\n', ' | ')); await shot('radio')
        await q.click('#urflash'); await q.wait_for_function("document.getElementById('urstate').textContent.includes('Up to date')", timeout=20000); after = await q.evaluate('__tree()'); m13 = after['MODELS/model13.yml']; new13 = (ROOT / 'config/edgetx/MODELS/model13.yml').read_text(encoding='utf-8')
        check(all(after[f['path']] is not None for f in M['radio']['files']) and after['MODELS/model10.yml'] == (ROOT / 'config/edgetx/MODELS/model10.yml').read_text(encoding='utf-8') and after['SCRIPTS/TELEMETRY/mnvr.lua'].startswith('-- mnvr.lua'), f"flashed: {(await T('urstate')).splitlines()[0]}, {len(M['radio']['files'])} files")
        import yaml
        o, n = yaml.safe_load(m13), yaml.safe_load(new13); t = o['flightModeData'][0].pop('trim'); r = o['header'].pop('modelId'); g = o['flightModeData'][0]['gvars'][2]; check(t == {0: {'value': 3, 'mode': 0}, 2: {'value': -18, 'mode': 0}} and r == {0: {'val': 7}} and g == {'val': 1}, f'kept in the model: trims {[x["value"] for x in t.values()]}, receiver number {r[0]["val"]}, hold unlocked'); o['flightModeData'][0]['gvars'][2] = n['flightModeData'][0]['gvars'][2]; check(o == n, 'everything else in the model is ours')
        check(after['MODELS/model14.yml'] == before['MODELS/model12.yml'] and '"Sim"' in after['MODELS/model12.yml'] and after['MODELS/model00.yml'] == before['MODELS/model00.yml'] and after['RADIO/radio.yml'] == before['RADIO/radio.yml'], 'the own model on our number moved to a free one; other models and radio settings untouched')
        i = await q.evaluate("__get('FPV5INCH/installed.json')"); d = await q.evaluate("__get('FPV5INCH/log.txt')"); check(json.loads(i)['version'] == v and f'installed {v}' in d and v in await T('ulog') and not await q.evaluate("__get('FPV5INCH/running.json')"), 'written down on the card and in the page: ' + d.strip()); await shot('radio-done')
        # newer version in the repo
        newer = json.loads(json.dumps(M)); newer['radio']['version'] = '2027.01.05'; newer['radio']['history'].insert(0, {'version': '2027.01.05', 'changes': ['Something new']}); bad['/update/manifest.json'] = json.dumps(newer).encode()
        await q.reload(); await q.wait_for_timeout(3500); check('radio 2027.01.05' in await q.text_content('#p_upd') and not await q.evaluate("document.getElementById('p_upd').hidden") and await q.evaluate("document.getElementById('updtab').classList.contains('new')"), 'a newer version in the repo: warning on the main page and a dot on the tab')
        await q.evaluate(CARD.replace("try { await o.removeEntry(name, {recursive: true}); } catch (e) {}", '').split("for (const d of ['MODELS'")[0] + '}', [OLD13, 'card']); await q.click('#p_upd') if await q.is_visible('#p_upd') else await q.click('#updtab'); await q.evaluate('UPDATE.use(__card)'); check('New: 2027.01.05' in await T('urstate') and 'Something new' in await T('urnew'), 'and in the tab what is new: ' + (await T('urstate')).replace('\n', ' | '))
        # damaged download: nothing changed; write error: the old files come back
        bad['/update/radio/SCRIPTS/TELEMETRY/mnvr.lua'] = b'-- cut off'; await q.click('#urflash'); await q.wait_for_function("document.getElementById('urstate').textContent.includes('Stopped')"); check('arrived damaged' in await T('urstate') and await q.evaluate('__tree()') == after, 'a damaged download changes nothing: ' + (await T('urstate')).splitlines()[1]); del bad['/update/radio/SCRIPTS/TELEMETRY/mnvr.lua']
        await q.evaluate("() => { const p = FileSystemFileHandle.prototype, f = p.createWritable; window.__real = f; p.createWritable = async function (...x) { if (this.name === 'mnvr.lua' && !window.__broke) { window.__late = (window.__late || 0) + 1; if (__late === 2) { window.__broke = true; throw new Error('the card is full'); } } return f.apply(this, x); }; }")
        await q.click('#urflash'); await q.wait_for_function("document.getElementById('urstate').textContent.includes('back in place')", timeout=20000); check(await q.evaluate('__tree()') == after, 'an error in the middle: ' + (await T('urstate')).splitlines()[1]); await q.evaluate("FileSystemFileHandle.prototype.createWritable = __real; 1")
        await q.evaluate("__put('FPV5INCH/running.json', '{}')"); await q.evaluate('UPDATE.use(__card)'); check('interrupted' in await T('urstate'), 'an interrupted update is noticed'); await q.click('#urflash'); await q.wait_for_function("document.getElementById('urstate').textContent.includes('Up to date: 2027')", timeout=20000); check(True, 'and flashing again repairs it')
        # going back: last version, then before the first flash
        async def back(text):
            await q.evaluate("document.getElementById('urmsg').textContent = ''"); await q.click(f'#urback tr:has-text("{text}") button'); await q.wait_for_function("document.getElementById('urmsg').textContent.includes('Back to')", timeout=20000); return await q.evaluate('__tree()')
        t = await back('version ' + v); check(t == after and f'Up to date: {v}' not in await T('urstate') and v in await T('urstate'), 'back to the version before, byte for byte'); t = await back('before the first update'); t.pop('MODELS/model14.yml', None); check(t == before, 'back to the state before the first flash, byte for byte (also the old model 12)')

        # ---- quad: factory state of the whoop, some lines already ours
        setup = [x for g in M['quads'][0]['groups'] for x, _ in g['lines']]; ours = {x.split(' = ')[0][4:]: x.split(' = ')[1] for x in setup if x.startswith('set ') and not re.search('angle_limit|rate|expo|thr_', x)}; fact = {**ours, 'failsafe_procedure': 'AUTO-LAND', 'ibata_scale': '750', 'vbat_max_cell_voltage': '430', 'craft_name': 'Meteor75 Pro II', 'acc_trim_roll': '8'}
        aux = {'0': '0 0 1700 2100 0 0', '1': '1 1 900 1300 0 0', '2': '2 1 1300 1700 0 0'}
        await q.evaluate(QUAD, ['BETAFPVG473_V2', '2026.6.1', fact, aux, ['LED_STRIP', 'GPS']]); await q.evaluate('async () => { UPDATE.wait = 60; await UPDATE.useQuad(__port); }'); st, li = await T('uqstate'), await T('uqlist')
        check('settings differ' in st and 'ibata_scale = 750' in li and '490' in li and 'angle_limit = 60' in li and 'AIRMODE' in li and 'acc_trim' not in li, 'differences: ' + st.replace('\n', ' | ')); check('newest is 2026.12.2' in await T('uqmsg'), 'newer firmware: ' + (await T('uqmsg')).splitlines()[0]); said = await q.evaluate('[...__quad.said]'); check(said == ['dump all', 'exit'], f'checking only reads: {said}'); await shot('quad')
        n0 = await q.evaluate('UPDATE.quad.diff.length'); await q.uncheck('input[aria-label="set craft_name = METEOR"]'); check(await q.evaluate('UPDATE.quad.diff.length') == n0 - 1, 'one line unticked stays out')
        await q.evaluate("__quad.refuse = 'ibata_scale'"); await q.click('#uqflash'); await q.wait_for_function("document.getElementById('uqstate').textContent.includes('Stopped')", timeout=20000); check('Nothing was saved' in await T('uqstate') and await q.evaluate('__quad.saves') == 0 and await q.evaluate("__quad.now.set.vbat_max_cell_voltage") == '430', 'a refused line: ' + (await T('uqstate')).splitlines()[1])
        await q.evaluate("async () => { __quad.refuse = ''; await UPDATE.useQuad(__port); }"); await q.wait_for_function("document.getElementById('uqstate').textContent.includes('differ')"); await q.uncheck('input[aria-label="set craft_name = METEOR"]'); was = await q.evaluate('structuredClone(__quad.saved)'); await q.evaluate('setTimeout(() => { __quad.slow = 2; }, 700)')
        async with q.expect_download() as dl:
            await q.click('#uqflash')
        full = Path(await (await dl.value).path()).read_text(); await q.wait_for_function("document.getElementById('uqmsg').textContent.includes('Written and compared')", timeout=30000); s = await q.evaluate('__quad.saved')
        check(s['set']['ibata_scale'] == '490' and s['prof'][0]['angle_limit'] == '35' and s['prof'][1]['angle_limit'] == '55' and s['aux']['0'] == '0 0 1575 2100 0 0' and s['aux']['6'] == '28 1 1300 1700 0 0' and not s['feat']['AIRMODE'] and s['set']['craft_name'] == 'Meteor75 Pro II' and s['set']['acc_trim_roll'] == '8', 'written, saved, restarted, compared: ' + (await T('uqmsg')).splitlines()[0]); check('board_name BETAFPVG473_V2' in full and 'ibata_scale = 750' in full, 'the full backup was downloaded first')
        R = s['rate']; check([R[i]['roll_srate'] for i in range(3)] == ['60', '75', '60'] and R[1]['rateprofile_name'] == 'ACRO' and {k: v for k, v in R[0].items() if 'name' not in k} == {k: v for k, v in R[2].items() if 'name' not in k} and s['adj']['0'] == '1 900 2100 12 1 0 0' and s['set']['airmode_start_throttle_percent'] == '15' and s['r'] == 1, 'Acro has its own rates, the AI the same as Angle, SB picks them'); check('1 of' in await T('uqstate') and 'in part' in await T('ulog'), 'the list says it was installed in part (one line left out)'); await shot('quad-done')
        await q.click('#uqback button'); await q.wait_for_function("document.getElementById('uqmsg').textContent.includes('Back to the values')", timeout=30000); s = await q.evaluate('__quad.saved'); s['aux'] = {k: v for k, v in s['aux'].items() if v != '0 0 900 900 0 0'}; s['adj'] = {k: v for k, v in s['adj'].items() if v != '0 900 900 0 0 0 0'}; check(s == was, 'put back: the quad holds exactly what it held before')
        # a quad on another rate profile, an unknown board
        await q.evaluate(QUAD, ['TMOTORVELOXF7SE', '4.5.1', {'throttle_dummy': '0'}, {}, []]); await q.evaluate("Object.assign(__quad.saved.set, {dshot_bidir: 'OFF'}); __quad.now = structuredClone(__quad.saved); 1"); await q.evaluate('UPDATE.useQuad(__port)'); await q.wait_for_function("document.getElementById('uqstate').textContent.includes('Velox')", timeout=15000)
        check('thr_mid = 50' in await T('uqlist') and not await q.is_checked('#uqlist h3:has-text("Taming on the radio") input'), 'Velox: rate profile 0 is compared although 1 is active; full power is not ticked by itself'); await q.click('#uqflash'); await q.wait_for_function("document.getElementById('uqmsg').textContent.includes('Written and compared')", timeout=30000); s = await q.evaluate('__quad.saved'); check(s['rate'][0]['thr_mid'] == '37' and s['rate'][1]['thr_mid'] == '40' and s['r'] == 1, 'written into profile 0, profile 1 untouched and active again')
        await q.evaluate(QUAD, ['SOMEBOARD', '4.5.1', {'a': '1'}, {}, []]); await q.evaluate('UPDATE.useQuad(__port)'); check('no settings for this board' in await T('uqstate') and await q.is_disabled('#uqflash') and await q.evaluate('__quad.saves') == 0, 'an unknown board is left alone'); check(not errs, f'no errors in the page {errs[:3]}'); await b.close()
    print('FAILED: ' + '; '.join(FAIL) if FAIL else 'ALL OK'); sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    if not sounds.files():
        print('espeak-ng is missing: the package is tested without voice files')
    ap = argparse.ArgumentParser(); ap.add_argument('--leaflet'); ap.add_argument('--shot'); asyncio.run(main(ap.parse_args()))
