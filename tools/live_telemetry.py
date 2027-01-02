"""Live telemetry on the PC: reads CRSF telemetry mirrored by the RadioMaster Pocket over USB.

Radio: SYS -> Hardware -> USB-VCP, then plug the Pocket into the PC and choose "USB Serial (VCP)":
  - Telemetry Mirror: raw CRSF telemetry, read-only.
  - LUA: the manoeuvre script (config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) sends telemetry as text lines and
    accepts manoeuvre commands from the page (start / stop / record). Both formats are detected automatically.

Usage:
  python tools/live_telemetry.py --port COM5              # Windows (see Device Manager -> Ports)
  python tools/live_telemetry.py --port /dev/ttyACM0      # Linux
  python tools/live_telemetry.py --list                   # list serial ports
  python tools/live_telemetry.py --replay capture.bin     # replay a raw capture (testing)
  python tools/live_telemetry.py --liftoff                # Liftoff simulator telemetry (UDP 127.0.0.1:9001)
  python tools/live_telemetry.py --dji                    # no radio: only the page, and it takes the live stream of a DJI drone (RTMP)

Opens a live page on http://localhost:8080 (tools/live_telemetry.html: battery per cell, link, height,
artificial horizon, GPS map with home and distance, 2-minute charts, armed timer) and prints a status line.
Every session is logged to telemetry-YYYYMMDD-HHMMSS.csv (5 rows per second); --raw also saves the raw bytes.
Needs: pip install pyserial
"""
import argparse, csv, json, math, socket, struct, sys, threading, time
from pathlib import Path
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0, str(Path(__file__).resolve().parent))
import access

SYNC = (0xC8, 0xEA, 0xEE, 0xEC)
FIELDS = ['time', 'volt', 'amp', 'mah', 'bat_pct', 'rqly', 'rssi1', 'rssi2', 'rsnr', 'tqly', 'tpwr_idx', 'tpwr_mw', 'rf_mode',
          'lat', 'lon', 'sats', 'gspd_kmh', 'hdg', 'gps_alt', 'alt', 'vspd', 'pitch', 'roll', 'yaw', 'mode']

state = {k: None for k in FIELDS}
state['frames'] = 0
state['bad_crc'] = 0
state['last'] = None        # time of the last good frame
state['cells'] = 6
state['track'] = []          # GPS track for the map
state['track_n'] = 0         # points added since the start (the list keeps the newest 2000)
state['mnvr'] = None         # manoeuvre status from the radio script (USB-VCP = LUA)
state['sticks'] = None       # stick, dial and switch positions from the radio script (USB-VCP = LUA)
state['link'] = None         # 'crsf' or 'lua'
lock = threading.Lock()
fresh = threading.Condition(lock)                        # wakes the pages that wait for new values (/stream)
news = [0]                                              # counts them
ser = None                   # open serial port, for commands to the radio
ser_lock = threading.Lock()
last_poll = 0.0              # last time the page asked for data; heartbeat only while the page is open

TFIELDS = ['volt', 'amp', 'mah', 'bat_pct', 'rqly', 'rssi1', 'rssi2', 'rsnr', 'tpwr_mw', 'tqly', 'lat', 'lon',
           'sats', 'gspd_kmh', 'hdg', 'alt', 'vspd', 'pitch', 'roll', 'yaw', 'mode']


def crc8(data):
    # CRSF CRC8, polynomial 0xD5, over type + payload
    c = 0
    for b in data:
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0xD5) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


def parse(ftype, p):
    # Decode one CRSF telemetry frame into state
    u = {}
    if ftype == 0x08 and len(p) >= 8:                      # battery
        v, a = struct.unpack('>HH', p[:4])
        u.update(volt=v / 10, amp=a / 10, mah=int.from_bytes(p[4:7], 'big'), bat_pct=p[7])
    elif ftype == 0x14 and len(p) >= 10:                   # link statistics
        u.update(rssi1=-p[0], rssi2=-p[1], rqly=p[2], rsnr=struct.unpack('b', p[3:4])[0],
                 rf_mode=p[5], tpwr_idx=p[6], tqly=p[8])
    elif ftype == 0x02 and len(p) >= 15:                   # GPS
        lat, lon, gs, hd, al, sats = struct.unpack('>iiHHHB', p[:15])
        u.update(lat=lat / 1e7, lon=lon / 1e7, gspd_kmh=gs / 10, hdg=hd / 100, gps_alt=al - 1000, sats=sats)
    elif ftype == 0x09 and len(p) >= 2:                    # baro altitude (+ vario)
        raw = struct.unpack('>H', p[:2])[0]
        u['alt'] = (raw & 0x7FFF) if raw & 0x8000 else (raw - 10000) / 10
        if len(p) >= 4:
            u['vspd'] = struct.unpack('>h', p[2:4])[0] / 100
    elif ftype == 0x07 and len(p) >= 2:                    # vario
        u['vspd'] = struct.unpack('>h', p[:2])[0] / 100
    elif ftype == 0x1E and len(p) >= 6:                    # attitude, rad * 10000; Betaflight: nose down is plus, here nose up
        pi, ro, ya = struct.unpack('>hhh', p[:6])
        u.update(pitch=-round(math.degrees(pi / 1e4), 1), roll=round(math.degrees(ro / 1e4), 1),
                 yaw=round(math.degrees(ya / 1e4), 1))
    elif ftype == 0x21:                                    # flight mode text
        u['mode'] = p.split(b'\0')[0].decode('ascii', 'replace')
    if not u:
        return
    with lock:
        state.update(u)
        state['frames'] += 1
        state['last'] = time.time()
        told()
        if 'lat' in u and u['lat'] and state['sats'] and state['sats'] >= 4:
            if not state['track'] or state['track'][-1] != [u['lat'], u['lon']]:
                state['track'].append([u['lat'], u['lon']])
                state['track_n'] += 1
                del state['track'][:-2000]


def told():
    # something new is in state: the waiting pages get it at once. Only with the lock held
    news[0] += 1
    fresh.notify_all()


def num(x):
    try:
        v = float(x)
        return int(v) if v.is_integer() else v
    except ValueError:
        return None


def parse_line(line):
    # Text lines from mnvr.lua (USB-VCP = LUA)
    f = line.split(',')
    if f[0] == 'T' and len(f) >= len(TFIELDS) + 1:
        u = {k: (v.strip() or None) if k == 'mode' else (num(v) if v else None) for k, v in zip(TFIELDS, f[1:])}
        u = {k: v for k, v in u.items() if v is not None}
        if u.get('pitch'):
            u['pitch'] = -u['pitch']                          # Betaflight: nose down is plus, here nose up
        with lock:
            state.update(u)
            state['frames'] += 1
            state['last'] = time.time()
            state['link'] = 'lua'
            told()
            if u.get('lat') and (state['sats'] or 0) >= 4:
                if not state['track'] or state['track'][-1] != [u['lat'], u['lon']]:
                    state['track'].append([u['lat'], u['lon']])
                    state['track_n'] += 1
                    del state['track'][:-2000]
    elif f[0] == 'K' and len(f) >= 10:
        v = [num(x) for x in f[1:14]]
        with lock:
            state['sticks'] = {'ail': v[0], 'ele': v[1], 'thr': v[2], 'rud': v[3], 'dial': v[4],
                               'sa': v[5], 'sb': v[6], 'sc': v[7], 'sd': v[8], 't': time.time(),
                               'out': v[9:13] if len(v) == 13 and None not in v[9:13] else None}       # CH1 to CH4 as they leave the radio
            told()
    elif f[0] == 'M' and len(f) >= 8:
        with lock:
            state['mnvr'] = {'state': f[1], 'sel': num(f[2]), 'size': num(f[3]), 'elapsed': num(f[4]),
                             'total': num(f[5]), 'sb': num(f[6]), 'msg': ','.join(f[7:]).strip(), 't': time.time()}
            state['last'] = time.time()


def feed(buf):
    # Consume complete CRSF frames or text lines from a bytearray; keeps an incomplete tail
    i = 0
    while len(buf) - i >= 4:
        if buf[i] in (0x54, 0x4D, 0x4B) and buf[i + 1] == 0x2C:      # 'T,', 'M,' or 'K,'
            j = buf.find(b'\n', i)
            if j < 0:
                if len(buf) - i > 512:
                    i += 1
                    continue
                break
            parse_line(buf[i:j].decode('ascii', 'replace').strip())
            i = j + 1
            continue
        if buf[i] not in SYNC or not 2 <= buf[i + 1] <= 62:
            i += 1
            continue
        n = buf[i + 1]
        if len(buf) - i < n + 2:
            break
        frame = buf[i + 2:i + 2 + n]
        if crc8(frame[:-1]) == frame[-1]:
            parse(frame[0], bytes(frame[1:-1]))
            with lock:
                state['link'] = 'crsf'
            i += n + 2
        else:
            with lock:
                state['bad_crc'] += 1
            i += 1
    del buf[:i]


def status_line():
    s = state
    f = lambda k, fmt: (fmt % s[k]) if s[k] is not None else '-'
    return (f"{f('volt', '%.1f')} V  {f('amp', '%.1f')} A  {f('mah', '%d')} mAh | LQ {f('rqly', '%d')} % "
            f"RSSI {f('rssi1', '%d')} dBm | alt {f('alt', '%.1f')} m  vs {f('vspd', '%.1f')} m/s | "
            f"sats {f('sats', '%d')}  {f('gspd_kmh', '%.0f')} km/h | {s['mode'] or '-'}   ")


PAGE = Path(__file__).with_name('live_telemetry.html')
APP_FILES = {'/manifest.webmanifest': ('manifest.webmanifest', 'application/manifest+json'), '/sw.js': ('sw.js', 'text/javascript'),
             '/gs-icon-192.png': ('gs-icon-192.png', 'image/png'), '/gs-icon-512.png': ('gs-icon-512.png', 'image/png')}


DJI = {'srv': None, 'error': None, 'port': 1935}   # RTMP server for DJI Fly (tools/rtmp_server.py), started by --dji or by the page
HEADSET = {'srv': None, 'port': 8090, 'error': None}   # the picture on a Quest (tools/headset.py)
FETCH = {}     # detection models being downloaded: name -> bytes done, bytes in all, error
MODELS = {'yolo11n.onnx': 'https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.onnx', 'visdrone.onnx': None}   # None: made by tools/get_models.py
MEDIA = {'example-traffic.mp4': 'video/mp4', 'example-traffic.json': 'application/json'}   # example flight and what was counted in it
DOOR = access.Door()   # who may ask this server for anything (tools/access.py); gets a key with --bind
AIMAX = 30     # a real quad gets this much AI stick at most, percent; the page and the radio script cut it off as well
MIXER = None   # AI bridge (tools/ai_bridge.py), set by --vjoy
PICS = None    # pictures for the gate trainer (tools/gate_pictures.py), set by --liftoff
# Control API for an LLM (stage 6, docs/34-ai-pilot.md). It never reaches the sticks: it can set the copilot's
# mode and target and start or stop manoeuvres; steering for real stays the pilot's tick box and SB switch.
COPILOT = {'status': None, 'status_t': 0, 'cmd': None, 'cmd_id': 0}
API_MODES = ('marker', 'gate', 'object', 'policy', 'hold')


def api_copilot(body):
    cmd = {k: body[k] for k in ('mode', 'action', 'box', 'hue') if k in body}
    if cmd.get('mode') not in (None,) + API_MODES:
        raise ValueError('mode must be one of ' + ', '.join(API_MODES))
    if cmd.get('action') not in (None, 'start', 'stop'):
        raise ValueError('action must be start or stop')
    box = cmd.get('box')
    if box is not None and (len(box) != 4 or not all(0 <= float(v) <= 1 for v in box) or box[2] <= box[0] or box[3] <= box[1]):
        raise ValueError('box = [x0, y0, x1, y1], fractions 0..1 of the video picture')
    with lock:
        COPILOT['cmd_id'] += 1
        cmd['id'] = COPILOT['cmd_id']
        COPILOT['cmd'] = cmd
    return {'ok': True, 'queued': cmd, 'note': 'the page applies it within 0.2 s; steering for real needs the pilot (tick box + SB down)'}


def api_session(rows):
    try:
        with open(state['log'], newline='') as fh:
            data = list(csv.DictReader(fh))
    except (OSError, KeyError, TypeError):
        data = []
    return {'log': state.get('log'), 'rows_total': len(data), 'rows': data[-rows:]}


def api_state():
    with lock:
        d = {k: v for k, v in state.items() if k not in ('track',)}
        d['track_last'] = state.get('track', [])[-20:]
        cp = COPILOT['status']
        fresh = cp is not None and time.time() - COPILOT['status_t'] < 3
    d['age'] = None if d.get('last') is None else round(time.time() - d['last'], 2)
    return {'telemetry': d, 'copilot': cp if fresh else None, 'bridge': MIXER.info if MIXER is not None else None}


def to_radio(body):
    """AI sticks for a real quad. The page has checked all this already; here it is checked again, whatever the page does."""
    by = body.get('by')
    if by == 'policy':
        raise ValueError('a trained network steers in simulators only')
    if by == 'watch':
        raise ValueError('riding along only watches')
    if by in ('object', 'marker', 'gate') and body.get('nobody') is not True:
        raise ValueError('no steering without the check that nobody is there')
    if by != 'stop' and body.get('tested') is not True:
        raise ValueError('first the radio test in the page')
    ail, ele, rud = (max(-AIMAX, min(AIMAX, int(round(float(body.get(k) or 0))))) for k in ('ail', 'ele', 'rud'))
    ok = send('A,%d,%d,%d\n' % (ail, ele, rud))                        # mnvr.lua adds it while SB is down. Never throttle
    return {'ok': ok, 'bridge': {'active': ok, 'rud': rud, 'ele': ele, 'why': 'sent to the radio (SB down to steer)'}}


def dji_set(on):
    # the RTMP server runs only while somebody wants it: Windows asks about the firewall when it starts
    if on and DJI['srv'] is None:
        import rtmp_server
        try:
            DJI['srv'], DJI['error'] = rtmp_server.RtmpServer(DJI['port']), None
        except OSError as e:
            DJI['error'] = f"port {DJI['port']} is taken ({e.strerror}): another RTMP server is running, close it"
    elif not on and DJI['srv'] is not None:
        DJI['srv'].stop()
        DJI['srv'] = None
    return dji_info()


def dji_info():
    return DJI['srv'].info() if DJI['srv'] is not None else {'on': False, 'live': False, 'error': DJI['error']}


def headset_set(on):
    # the server for the headset listens in the network, so it runs only while somebody wants it
    if on and HEADSET['srv'] is None:
        import headset
        try:
            HEADSET['srv'], HEADSET['error'] = headset.Headset(HEADSET['port']), None
        except OSError as e:
            HEADSET['error'] = f"port {HEADSET['port']} is taken ({e.strerror}): close the older window of this tool"
    elif not on and HEADSET['srv'] is not None:
        HEADSET['srv'].stop()
        HEADSET['srv'] = None
    return HEADSET['srv'].info() if HEADSET['srv'] is not None else {'on': False, 'error': HEADSET['error']}


def beside(name, *folders):
    # a file next to this script, in one of these folders next to it, or in the repo
    root = PAGE.parents[1]
    return next((p for p in [PAGE.with_name(name)] + [b / f / name for f in folders for b in (PAGE.parent, root)] if p.is_file()), None)


def model_fetch(name):
    # downloads a detection model once, into the folder "models" next to this script
    import urllib.request
    url, to = MODELS[name], PAGE.parent / 'models' / name
    f = FETCH[name] = {'done': 0, 'size': 0, 'error': None}
    try:
        to.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'fpv-ground-station'}), timeout=30) as r, open(to.with_suffix('.part'), 'wb') as fh:
            f['size'] = int(r.headers.get('Content-Length') or 0)
            while True:
                b = r.read(1 << 17)
                if not b:
                    break
                fh.write(b)
                f['done'] += len(b)
        if f['size'] and f['done'] != f['size']:
            raise OSError('download broken off')
        to.with_suffix('.part').replace(to)
    except OSError as e:
        f['error'] = str(e)


def models_info():
    return {n: {'here': beside(n, 'models', 'ai/models') is not None, 'can_fetch': MODELS[n] is not None, **FETCH.get(n, {})} for n in MODELS}


class Handler(BaseHTTPRequestHandler):
    # The copilot posts up to 30 times a second: keep the connection open, send each answer in one packet without waiting
    protocol_version = 'HTTP/1.1'
    disable_nagle_algorithm = True

    def reply(self, body, ctype):
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')          # no other page may show this one inside itself and collect clicks
        self.send_header('X-Content-Type-Options', 'nosniff')
        self._headers_buffer.append(b'\r\n')
        head, self._headers_buffer = b''.join(self._headers_buffer), []
        self.wfile.write(head + body)

    def do_POST(self):
        # Manoeuvre commands for the radio script: {"cmd": "start", "n": 2, "size": 20} | stop | record
        # AI copilot (stage 2, Liftoff via vJoy): POST /ai {"rud": %, "ele": %}
        if not DOOR.enter(self):
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0)) or 0) or b'{}')
            path = self.path.split('?')[0]
            if path not in ('/api/copilot', '/api/manoeuvre') and not (access.is_here(self.client_address[0]) and self.headers.get('Origin')):
                raise ValueError('only the page itself, on this PC, may do this')          # the sticks above all: no agent, no script, no other device
            if path in ('/api/copilot', '/api/copilot-status', '/api/manoeuvre'):
                if path == '/api/copilot':
                    res = api_copilot(body)
                elif path == '/api/copilot-status':          # the page reports what its copilot does
                    with lock:
                        COPILOT['status'], COPILOT['status_t'] = body, time.time()
                    res = {'ok': True}
                else:
                    if body.get('stop'):
                        ok = send('X\n')
                    else:
                        ok = send('S,%d,%d\n' % (int(body.get('n', 1)), int(body.get('size', 20))))
                    res = {'ok': ok, 'error': None if ok else 'no radio on the serial port',
                           'note': 'the radio starts it only with SB down and the sticks centred'}
                self.reply(json.dumps(res).encode(), 'application/json')
                return
            if path == '/dji':                               # the page starts and stops the RTMP server for DJI Fly
                self.reply(json.dumps(dji_set(bool(body.get('on')))).encode(), 'application/json')
                return
            if path == '/headset':                           # the picture on a Quest: the page starts and stops the server for it, and passes on how to find it
                hs = HEADSET['srv']
                if 'on' in body:
                    res = headset_set(bool(body['on']))
                elif hs is None:
                    res = {'on': False, 'want': []}
                elif 'offer' in body:
                    res = {'ok': hs.offer(str(body['id']), str(body['offer'])), 'answer': hs.answer(str(body['id']))}
                else:
                    res = hs.wait(body.get('known') or [])
                self.reply(json.dumps(res).encode(), 'application/json')
                return
            if path == '/models':                            # the page asks for a detection model that is not here yet
                name = body.get('name')
                if not MODELS.get(name):
                    raise ValueError('this model cannot be downloaded here: python tools/get_models.py visdrone')
                if beside(name, 'models', 'ai/models') is None and FETCH.get(name, {'error': 'not started'})['error'] is not None:
                    threading.Thread(target=model_fetch, args=(name,), daemon=True).start()
                    time.sleep(0.05)
                self.reply(json.dumps(models_info()).encode(), 'application/json')
                return
            if path == '/gate-picture':                      # the page saves what the game shows, for ai/gate_eye.py
                self.reply(json.dumps(PICS.picture(body) if PICS else {'ok': False, 'error': 'only with --liftoff'}).encode(), 'application/json')
                return
            if self.path == '/ai':
                if MIXER is not None:                      # Liftoff: vJoy bridge (simulator: the AI may also have the throttle)
                    ail, ele, rud = (int(round(float(body.get(k) or 0))) for k in ('ail', 'ele', 'rud'))
                    thr = body.get('thr')
                    thr = None if thr is None else float(thr)
                    MIXER.set_ai(rud, ele, time.time(), ail, thr)
                    res = {'ok': True, 'bridge': MIXER.info}
                elif ser is not None:                       # radio on USB (LUA): a real quad
                    res = to_radio(body)
                else:
                    res = {'ok': False, 'error': 'no radio port and no vJoy bridge'}
                self.reply(json.dumps(res).encode(), 'application/json')
                return
            c = body.get('cmd')
            line = {'start': 'S,%d,%d\n' % (int(body.get('n', 1)), int(body.get('size', 20))),
                    'stop': 'X\n', 'record': 'R\n'}.get(c)
            if self.path != '/cmd' or not line:
                raise ValueError('unknown command')
            ok = send(line)
            err = None
            if not ok:
                err = ('Liftoff: the Pocket is a USB joystick here, the PC cannot reach its script. Start manoeuvres and macros on the radio '
                       '(manoeuvre screen, SB down); they reach Liftoff through the joystick and the vJoy bridge'
                       if state.get('link') == 'liftoff' else 'no serial port (replay?)')
            res = {'ok': ok, 'error': err}
        except Exception as e:
            res = {'ok': False, 'error': str(e)}
        self.reply(json.dumps(res).encode(), 'application/json')

    def do_GET(self):
        global last_poll
        if not DOOR.enter(self):
            return
        if self.path.startswith('/stream'):              # fast lane: the newest values pushed the moment they come (server-sent events), up to 120 per second
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Connection', 'close')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            seen = -1
            try:
                while True:
                    with fresh:
                        fresh.wait_for(lambda: news[0] != seen, timeout=5)
                        f = news[0]
                        d = {k: v for k, v in state.items() if k != 'track'} if f != seen else None
                    if d is None:
                        self.wfile.write(b': still here\n\n')       # notices a closed page
                    else:
                        seen = f
                        d['age'] = None if d['last'] is None else round(time.time() - d['last'], 3)
                        if MIXER is not None:
                            d['ai_bridge'] = MIXER.info
                        self.wfile.write(b'data: ' + json.dumps(d, default=str).encode() + b'\n\n')
                    self.wfile.flush()
                    time.sleep(1 / 120)
            except OSError:                              # page closed or reloaded
                self.close_connection = True
                return
        if self.path.startswith('/dji/video'):           # the drone's pictures as they arrive (records, see rtmp_server.frames)
            if DJI['srv'] is None:
                self.send_error(404)
                return
            import rtmp_server
            self.send_response(200)
            self.send_header('Content-Type', 'application/octet-stream')
            self.send_header('Connection', 'close')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.close_connection = True
            srv = DJI['srv']
            try:
                for rec in rtmp_server.frames(srv.stream, lambda: srv.on):
                    self.wfile.write(rec)
            except OSError:
                pass
            return
        if self.path.startswith('/data.json'):
            last_poll = time.time()
            with lock:
                d = dict(state)
                n = state['track_n']
                have = self.path.partition('?t=')[2]     # points the page already has: send only the new ones
                if have.isdigit() and int(have) <= n:
                    k = n - int(have)
                    d['track_from'], d['track'] = (int(have), state['track'][-k:] if k else []) if k <= len(state['track']) else (n - len(state['track']), list(state['track']))
            if MIXER is not None:
                d['ai_bridge'] = MIXER.info
            if COPILOT['cmd'] is not None:
                d['copilot_cmd'] = COPILOT['cmd']
            d['age'] = None if d['last'] is None else round(time.time() - d['last'], 2)
            body, ctype = json.dumps(d).encode(), 'application/json'
        elif self.path.startswith('/dji/state'):
            body, ctype = json.dumps(dji_info()).encode(), 'application/json'
        elif self.path.startswith('/models/state'):
            body, ctype = json.dumps(models_info()).encode(), 'application/json'
        elif self.path.split('?')[0][1:] in MODELS or self.path.split('?')[0][1:] in MEDIA:
            name = self.path.split('?')[0][1:]
            f = beside(name, 'models', 'ai/models', 'media')
            if f is None:
                self.send_error(404)
                return
            body, ctype = f.read_bytes(), MEDIA.get(name, 'application/octet-stream')
        elif self.path.startswith('/api/state'):
            body, ctype = json.dumps(api_state()).encode(), 'application/json'
        elif self.path.startswith('/api/session'):
            from urllib.parse import urlparse, parse_qs
            q = parse_qs(urlparse(self.path).query)
            body, ctype = json.dumps(api_session(max(1, min(5000, int(q.get('rows', ['300'])[0]))))).encode(), 'application/json'
        elif self.path.split('?')[0] in APP_FILES:      # installable app: manifest, service worker, icons
            name, ctype = APP_FILES[self.path.split('?')[0]]
            body = PAGE.with_name(name).read_bytes()
        elif self.path.split('?')[0] in ('/policy.onnx', '/policy-acro.onnx', '/policy-cube.onnx', '/policy-late.onnx', '/gate-eye.onnx'):  # trained networks: next to this script, or from the repo
            name = self.path.split('?')[0][1:]
            f = next((p for p in (PAGE.with_name(name), PAGE.parents[1] / 'ai/models' / name) if p.is_file()), None)
            if f is None:
                self.send_error(404)
                return
            body, ctype = f.read_bytes(), 'application/octet-stream'
        elif self.path.startswith(('/update/', '/flights/')):    # radio files and quad settings for the Update tab (the page asks the website first), flights for the Blackbox tab
            kind, _, name = self.path.split('?')[0][1:].partition('/')
            f = None
            for up in (PAGE.with_name(kind).resolve(), (PAGE.parents[1] / 'data' / kind).resolve()):
                g = (up / name).resolve()
                if f is None and up in g.parents and g.is_file():
                    f = g
            if f is None:
                self.send_error(404)
                return
            body, ctype = f.read_bytes(), 'application/octet-stream'
        else:
            body, ctype = PAGE.read_bytes(), 'text/html; charset=utf-8'
        self.reply(body, ctype)

    def log_message(self, *a):
        pass


class Server(ThreadingHTTPServer):
    # Windows lets two programs share a port with this flag: the page could then come from an old, forgotten window
    allow_reuse_address = sys.platform != 'win32'

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):     # a browser tab that closes a connection is no error
            super().handle_error(request, client_address)


class Server6(Server):
    address_family = socket.AF_INET6


def send(line):
    with ser_lock:
        if ser is None:
            return False
        ser.write(line.encode('ascii'))
        return True


def heartbeat(stop):
    # Tells the radio script that the page is open; a run started from the page stops 0.5 s after this ends
    while not stop.is_set():
        time.sleep(0.2)
        if time.time() - last_poll < 1.0:
            try:
                send('H\n')
            except Exception:
                pass


def logger(path, stop):
    # 5 rows per second while frames arrive
    with open(path, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(FIELDS)
        last = -1
        while not stop.is_set():
            time.sleep(0.2)
            with lock:
                if state['frames'] == last:
                    continue
                last = state['frames']
                state['time'] = datetime.now().isoformat(timespec='milliseconds')
                w.writerow([state[k] for k in FIELDS])
            fh.flush()


# ---- Liftoff simulator (UDP telemetry) ------------------------------------------------------
# Liftoff streams little-endian float32 values in the order of "StreamFormat" in
# %AppData%/../LocalLow/LuGus Studios/Liftoff/TelemetryConfiguration.json (see docs/30-ground-station.md).
# Unity coordinates: X right (east), Y up, Z forward (north), metres and seconds.
LIFTOFF_FIELDS = {'Timestamp': 1, 'Position': 3, 'Attitude': 4, 'Velocity': 3, 'Gyro': 3, 'Input': 4, 'Battery': 2, 'MotorRPM': None}
LIFTOFF_DEFAULT = ['Timestamp', 'Position', 'Attitude', 'Velocity', 'Gyro', 'Input', 'Battery', 'MotorRPM']
SIM_ORIGIN = (50.0, 10.0)        # neutral map point the sim position is drawn around
lift = {'order': None, 'votes': [0, 0], 'home': None, 'last_t': None, 'in_bipolar': False}


def qrot(q, v):
    # rotate vector v by unit quaternion q = (x, y, z, w)
    x, y, z, w = q
    vx, vy, vz = v
    tx, ty, tz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)
    return (vx + w * tx + y * tz - z * ty, vy + w * ty + z * tx - x * tz, vz + w * tz + x * ty - y * tx)


def liftoff_config(port, fmt, folder=None):
    r"""Write Liftoff's TelemetryConfiguration.json (Windows: %LOCALAPPDATA%\..\LocalLow\LuGus Studios\Liftoff).
    An existing different file is kept as .bak. Returns the path, or None if Liftoff's folder is not there."""
    import os
    if folder is None:                                  # Windows, macOS, Linux (Unity's folders)
        la = os.environ.get('LOCALAPPDATA')
        home = Path.home()
        tries = ([Path(la).parent / 'LocalLow'] if la else []) + [home / 'Library/Application Support', home / '.config/unity3d']
        folder = next((t / 'LuGus Studios' / 'Liftoff' for t in tries if (t / 'LuGus Studios' / 'Liftoff').is_dir()), None)
        if folder is None:
            return None
    folder = Path(folder)
    if not folder.is_dir():
        return None
    f = folder / 'TelemetryConfiguration.json'
    text = json.dumps({'EndPoint': f'127.0.0.1:{port}', 'StreamFormat': list(fmt)}, indent=2) + '\n'
    if f.exists():
        old = f.read_text(encoding='utf-8', errors='replace')
        if old == text:
            return f
        f.with_suffix('.json.bak').write_text(old, encoding='utf-8')
    f.write_text(text, encoding='utf-8')
    return f


def liftoff_parse(data, fmt):
    vals, i = {}, 0
    for f in fmt:
        if f == 'MotorRPM':
            if i < len(data):
                n = data[i]; i += 1
                vals[f] = list(struct.unpack_from(f'<{n}f', data, i)) if i + 4 * n <= len(data) else []
                i += 4 * n
            continue
        n = LIFTOFF_FIELDS.get(f, 1)
        if i + 4 * n > len(data):
            break
        vals[f] = list(struct.unpack_from(f'<{n}f', data, i))
        i += 4 * n
    return vals


def liftoff_apply(v, cells):
    u = {}
    q = v.get('Attitude')
    if q:
        # the docs disagree on X,Y,Z,W versus W,X,Y,Z: decide from the first second, when a quad on the ground is level
        if lift['order'] is None:
            a, b = abs(q[0]) + abs(q[2]), abs(q[1]) + abs(q[3])
            lift['votes'][0 if a < b else 1] += 1
            if sum(lift['votes']) >= 30:
                lift['order'] = 'xyzw' if lift['votes'][0] >= lift['votes'][1] else 'wxyz'
                print(f'\nLiftoff quaternion order: {lift["order"]}')
        qq = q if lift['order'] != 'wxyz' else [q[1], q[2], q[3], q[0]]
        fw, up, rt = qrot(qq, (0, 0, 1)), qrot(qq, (0, 1, 0)), qrot(qq, (1, 0, 0))
        u['pitch'] = math.degrees(math.asin(max(-1, min(1, fw[1]))))            # nose up positive
        u['roll'] = math.degrees(math.atan2(-rt[1], up[1]))                     # right wing down positive
        u['yaw'] = (math.degrees(math.atan2(fw[0], fw[2])) + 360) % 360         # compass heading
    t = v.get('Timestamp', [None])[0]
    p = v.get('Position')
    if p:
        if lift['home'] is None or (t is not None and lift['last_t'] is not None and t < lift['last_t'] - 0.5):
            lift['home'] = list(p)                                             # new flight after a reset
            with lock:
                state['track'], state['track_n'] = [], 0
        lift['home'][1] = min(lift['home'][1], p[1])                       # the quad appears 1.6 m up and drops: height counts from the ground
        e, h, n = p[0] - lift['home'][0], p[1] - lift['home'][1], p[2] - lift['home'][2]
        u['alt'] = round(h, 2)
        u['lat'] = SIM_ORIGIN[0] + n / 111320
        u['lon'] = SIM_ORIGIN[1] + e / (111320 * math.cos(math.radians(SIM_ORIGIN[0])))
        u['sats'] = 99
    lift['last_t'] = t
    vel = v.get('Velocity')
    if vel:
        sp = math.hypot(vel[0], vel[2])
        u['gspd_kmh'] = round(sp * 3.6, 1)
        u['vspd'] = round(vel[1], 2)
        if sp > 0.5:
            u['hdg'] = (math.degrees(math.atan2(vel[0], vel[2])) + 360) % 360
        elif 'yaw' in u:
            u['hdg'] = u['yaw']
    b = v.get('Battery')
    if b:
        pct, volt = b
        u['bat_pct'] = round(pct * 100 if pct <= 1.0 else pct)
        u['volt'] = round(volt * cells if volt < 5 else volt, 2)                 # per-cell or pack voltage
    u['rqly'], u['mode'] = 100, 'SIM'
    st = None
    inp = v.get('Input')
    if inp:
        thr, yaw, pit, rol = inp
        if thr < -0.05:
            lift['in_bipolar'] = True
        t100 = thr * 100 if lift['in_bipolar'] else thr * 200 - 100           # throttle as -100..100 like the radio
        st = {'ail': round(rol * 100), 'ele': round(pit * 100), 'thr': round(t100), 'rud': round(yaw * 100),
              'dial': None, 'sa': 1, 'sb': None, 'sc': None, 'sd': None, 't': time.time()}
    g = v.get('Gyro')
    with lock:
        state.update(u)
        if st:
            state['sticks'] = st
        if g:
            state['rates'] = {'pitch': g[0], 'roll': g[1], 'yaw': g[2]}
        if v.get('MotorRPM'):
            state['rpm'] = [round(x) for x in v['MotorRPM']]
        state['frames'] += 1
        state['last'] = time.time()
        state['link'] = 'liftoff'
        told()
        if u.get('lat') is not None:
            tr = state['track']
            if not tr or math.hypot((tr[-1][0] - u['lat']) * 111320, (tr[-1][1] - u['lon']) * 71500) > 0.5:
                tr.append([u['lat'], u['lon']])
                state['track_n'] += 1
                del tr[:-2000]


def liftoff_loop(port, fmt, cells, stop):
    global PICS
    import socket
    import gate_counter, gate_pictures
    import collections, stick_lag
    count, turns = gate_counter.Counter(), collections.deque(maxlen=2000)
    PICS = gate_pictures.Pictures()
    if MIXER is not None:
        threading.Thread(target=stick_lag.watch, args=(MIXER.sent, turns, state, stop), daemon=True).start()
    sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sk.bind(('127.0.0.1', port))
    sk.settimeout(0.25)
    print(f'Waiting for Liftoff telemetry on UDP 127.0.0.1:{port} (fields: {", ".join(fmt)})')
    t = 0
    while not stop.is_set():
        try:
            data, _ = sk.recvfrom(2048)
            v = liftoff_parse(data, fmt)
            liftoff_apply(v, cells)
            if v.get('Position') and v.get('Timestamp'):
                line = count.feed(v['Timestamp'][0], v['Position'])
                state['gates'] = count.info()
                if state.get('yaw') is not None:
                    PICS.pose(v['Timestamp'][0], v['Position'], state['yaw'], state['pitch'], state['roll'])
                if line:
                    print('\n' + line)
            if v.get('Gyro'):
                turns.append((time.perf_counter(), v['Gyro']))
        except socket.timeout:
            pass
        if time.time() - t > 0.25:
            t = time.time()
            sys.stdout.write('\r' + status_line())
            sys.stdout.flush()


def main():
    ap = argparse.ArgumentParser(description='Live CRSF telemetry from the Pocket (USB-VCP = Telemetry Mirror)')
    ap.add_argument('--port', help='serial port, e.g. COM5 or /dev/ttyACM0')
    ap.add_argument('--baud', type=int, default=115200, help='ignored by USB VCP, kept for USB-serial adapters')
    ap.add_argument('--list', action='store_true', help='list serial ports and exit')
    ap.add_argument('--replay', help='replay a raw capture instead of a port')
    ap.add_argument('--raw', action='store_true', help='also save the raw bytes (for --replay)')
    ap.add_argument('--http', type=int, default=8080, help='port of the live page (0 = off)')
    ap.add_argument('--bind', default='127.0.0.1', help='address of the page and API; 0.0.0.0 makes them reachable in the LAN (e.g. for an LLM agent on the homelab), with a key')
    ap.add_argument('--key', help='with --bind: your own key for other devices, at least 8 characters (default: FPV_GS_KEY, or a new one at every start)')
    ap.add_argument('--cells', type=int, default=6, help='battery cell count for per-cell voltage (default 6)')
    ap.add_argument('--liftoff', nargs='?', const=9001, type=int, metavar='UDP_PORT',
                    help='read Liftoff simulator telemetry instead of the radio (default UDP port 9001)')
    ap.add_argument('--dji', nargs='?', const=1935, type=int, metavar='RTMP_PORT', help='take the live stream of a DJI drone from the start (DJI Fly, RTMP, default port 1935); works alone or with the other sources')
    import ai_bridge
    ai_bridge.add_args(ap)
    ap.add_argument('--liftoff-format', default=','.join(LIFTOFF_DEFAULT),
                    help='StreamFormat of TelemetryConfiguration.json, comma separated, same order')
    ap.add_argument('--no-liftoff-config', action='store_true', help="with --liftoff: do not write Liftoff's TelemetryConfiguration.json")
    a = ap.parse_args()

    if a.list:
        from serial.tools import list_ports
        for p in list_ports.comports():
            print(p.device, '-', p.description)
        return
    if a.vjoy_test:
        try:
            ai_bridge.vjoy_test()
        except KeyboardInterrupt:
            pass
        return
    if a.vjoy_show:
        ai_bridge.run(None, threading.Event(), show=True, want=a.vjoy_input)
        return
    alone = not a.port and not a.replay and not a.liftoff          # only the page: camera, DJI stream, video analysis, blackbox

    state['cells'] = a.cells
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    state['log'] = f'telemetry-{stamp}.csv'
    stop = threading.Event()
    if alone:
        state['log'] = None
    else:
        threading.Thread(target=logger, args=(state['log'], stop), daemon=True).start()
    if a.dji:
        DJI['port'] = a.dji
        i = dji_set(True)
        print('DJI stream: ' + (i['error'] or 'in DJI Fly choose Transmission > Live Streaming Platforms > RTMP and enter ' + ' or '.join(i['addresses'])))
    if a.http:
        if not access.is_here(a.bind):
            DOOR.key = access.make_key(a.key)
        try:
            srv = Server((a.bind, a.http), Handler)
        except OSError as e:
            sys.exit(f'Port {a.http} is already in use ({e.strerror}): an older window of this tool is still running. Close it, then start again.')
        if a.bind == '127.0.0.1':                    # browsers may try "localhost" as ::1 first; answer there too, so no request waits for a timeout
            try:
                threading.Thread(target=Server6(('::1', a.http), Handler).serve_forever, daemon=True).start()
            except OSError:
                pass
        if a.bind != '127.0.0.1':
            print(f'Open in the network on {a.bind}:{a.http} for devices with this key: {DOOR.key}   (FPV_GS_KEY={DOOR.key} for tools/mcp_server.py). They can read the telemetry, choose what the copilot follows and start manoeuvres, not steer')
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        print(f'Live page: http://localhost:{a.http}   {"log: " + state["log"] + "   " if state["log"] else ""}Ctrl+C to stop')

    if a.vjoy:                                      # AI pilot stage 2: Pocket joystick + copilot -> vJoy
        global MIXER
        MIXER = ai_bridge.mixer_from_args(a)
        threading.Thread(target=ai_bridge.run, args=(MIXER, stop), kwargs={'want': a.vjoy_input}, daemon=True).start()
        print(f'AI bridge on: copilot may add up to {a.ai_max:.0f} % yaw/pitch while SB is down; sticks always override')

    buf = bytearray()
    raw = open(f'telemetry-{stamp}.bin', 'wb') if a.raw else None
    try:
        if a.liftoff:
            fmt = [f.strip() for f in a.liftoff_format.split(',') if f.strip()]
            if not a.no_liftoff_config:
                cf = liftoff_config(a.liftoff, fmt)
                print(f'Liftoff telemetry config: {cf} (restart Liftoff if it was running)' if cf else
                      'Liftoff folder not found: put TelemetryConfiguration.json in %LOCALAPPDATA%\\..\\LocalLow\\LuGus Studios\\Liftoff by hand (start Liftoff once first)')
            liftoff_loop(a.liftoff, [f.strip() for f in a.liftoff_format.split(',') if f.strip()], a.cells, stop)
            return
        if a.replay:
            data = open(a.replay, 'rb').read()
            for k in range(0, len(data), 64):          # roughly real time: 64 bytes per 10 ms
                buf += data[k:k + 64]
                feed(buf)
                time.sleep(0.01)
            time.sleep(0.5)
            print(status_line())
            print(f"frames {state['frames']}, CRC errors {state['bad_crc']}")
            return
        if alone:                                      # nothing to read here: the page works with camera, DJI stream, videos and logs
            while True:
                time.sleep(1)
                i = dji_info()
                if i['on']:
                    sys.stdout.write('\r' + (f"DJI stream from {i['from']}: {i['codec']} {i['fps']:.0f} pictures/s, {i['kbps']} kbit/s" if i['live'] else 'DJI stream: waiting' + (f" ({i['error']})" if i['error'] else '')).ljust(90))
                    sys.stdout.flush()
        import serial
        global ser
        ser = serial.Serial(a.port, a.baud, timeout=0.1)
        threading.Thread(target=heartbeat, args=(stop,), daemon=True).start()
        t = 0
        while True:
            chunk = ser.read(ser.in_waiting or 1)          # what is there, at once; read(256) would wait for 256 bytes or 0.1 s
            if chunk:
                if raw:
                    raw.write(chunk)
                buf += chunk
                feed(buf)
            if time.time() - t > 0.25:
                t = time.time()
                sys.stdout.write('\r' + status_line())
                sys.stdout.flush()
    except KeyboardInterrupt:
        print()
    finally:
        stop.set()
        time.sleep(0.3)
        if raw:
            raw.close()


if __name__ == '__main__':
    main()
