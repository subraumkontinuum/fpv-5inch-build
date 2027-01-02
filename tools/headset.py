"""The picture of the ground station on a Meta Quest (or a phone, a tablet): the small server the headset opens.

live_telemetry.py starts it when somebody presses "Quest" in the page, and stops it again. The picture itself does not
pass through here: the page on the PC and the browser in the headset talk to each other directly (WebRTC). This server only
hands out the viewer page (headset.html) and carries the two notes with which they find each other.

  http://<PC>:8090/<code>     the picture in a window of the headset
  https://<PC>:8490/<code>    the same with the big screen in the room (WebXR needs https; the certificate is made here, so the
                              browser warns once)

Nothing else can be reached through it: no telemetry, no commands. The code is part of the address, stays the same on this PC
(so a bookmark in the headset keeps working) and lies with the certificate in ~/.fpv-ground-station.
Only the standard library is needed.
"""
import base64, hashlib, json, os, re, secrets, socket, ssl, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import access

HOME = Path(os.environ.get('FPV_GS_HOME') or Path.home() / '.fpv-ground-station')
VIEWER = Path(__file__).with_name('headset.html')
MOST = 4                                  # viewers at the same time


# ---- a certificate of our own, in plain Python: key on the curve P-256, signed by itself ----
P = 2**256 - 2**224 + 2**192 + 2**96 - 1
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296, 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)


def _add(a, b):
    if a is None or b is None:
        return a or b
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    k = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, P)
    x = (k * k - a[0] - b[0]) % P
    return x, (k * (a[0] - x) - a[1]) % P


def _mul(k, q=G):
    r = None
    while k:
        if k & 1:
            r = _add(r, q)
        q, k = _add(q, q), k >> 1
    return r


def _tlv(tag, *parts):
    b = b''.join(parts); n = len(b)
    return bytes([tag]) + (bytes([n]) if n < 128 else (lambda s: bytes([128 + len(s)]) + s)(n.to_bytes((n.bit_length() + 7) // 8, 'big'))) + b


_seq = lambda *p: _tlv(0x30, *p)
_int = lambda v: _tlv(2, v.to_bytes(v.bit_length() // 8 + 1, 'big'))
_bits = lambda b: _tlv(3, b'\0' + b)


def _oid(s):
    v = [int(x) for x in s.split('.')]; out = bytearray([v[0] * 40 + v[1]])
    for x in v[2:]:
        part = [x & 127]
        while x := x >> 7:
            part.append(x & 127 | 128)
        out += bytes(reversed(part))
    return _tlv(6, bytes(out))


def certificate(names, days=1500):
    """(certificate, key) as PEM text. names: addresses and names of this PC"""
    d = secrets.randbelow(N - 1) + 1; x, y = _mul(d); point = b'\4' + x.to_bytes(32, 'big') + y.to_bytes(32, 'big')
    ecdsa = _seq(_oid('1.2.840.10045.4.3.2')); curve = _oid('1.2.840.10045.3.1.7'); when = lambda t: _tlv(0x17, time.strftime('%y%m%d%H%M%SZ', time.gmtime(t)).encode())
    who = _seq(_tlv(0x31, _seq(_oid('2.5.4.3'), _tlv(0x0c, b'FPV ground station on this PC'))))
    alt = b''.join(_tlv(0x87, socket.inet_aton(n)) if re.fullmatch(r'[\d.]+', n) else _tlv(0x82, n.encode()) for n in names)
    ext = _tlv(0xa3, _seq(_seq(_oid('2.5.29.17'), _tlv(4, _seq(alt))), _seq(_oid('2.5.29.19'), _tlv(1, b'\xff'), _tlv(4, _seq()))))
    body = _seq(_tlv(0xa0, _int(2)), _int(secrets.randbits(120) | 1), ecdsa, who, _seq(when(time.time() - 86400), when(time.time() + days * 86400)), who,
                _seq(_seq(_oid('1.2.840.10045.2.1'), curve), _bits(point)), ext)
    h = int.from_bytes(hashlib.sha256(body).digest(), 'big'); k = secrets.randbelow(N - 1) + 1; r = _mul(k)[0] % N; s = pow(k, -1, N) * (h + r * d) % N
    key = _seq(_int(0), _seq(_oid('1.2.840.10045.2.1'), curve), _tlv(4, _seq(_int(1), _tlv(4, d.to_bytes(32, 'big')), _tlv(0xa1, _bits(point)))))
    pem = lambda b, n: f'-----BEGIN {n}-----\n' + '\n'.join(re.findall('.{1,64}', base64.b64encode(b).decode())) + f'\n-----END {n}-----\n'
    return pem(_seq(body, ecdsa, _bits(_seq(_int(r), _int(s)))), 'CERTIFICATE'), pem(key, 'PRIVATE KEY')


def addresses():
    """the addresses of this PC in the network, the one towards the router first"""
    out = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('192.0.2.1', 9)); out.append(s.getsockname()[0]); s.close()      # sends nothing: only asks which way it would go
    except OSError:
        pass
    try:
        out += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    return [a for i, a in enumerate(out) if a not in out[:i] and not a.startswith(('127.', '169.254.'))]


def keep():
    """the code of this PC and the files of the certificate; made once"""
    HOME.mkdir(parents=True, exist_ok=True); f = HOME / 'headset.json'; crt, key = HOME / 'headset.crt', HOME / 'headset.key'
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError):
        d = {}
    if not re.fullmatch(f'[{access.ABC}]{{5}}', str(d.get('code', ''))):
        d = {'code': ''.join(secrets.choice(access.ABC) for _ in range(5))}
    if not (crt.is_file() and key.is_file() and d.get('until', 0) > time.time() + 30 * 86400):
        c, k = certificate(addresses() + ['localhost', '127.0.0.1']); crt.write_text(c)
        fd = os.open(key, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, 'w') as h:
            h.write(k)
        d['until'] = time.time() + 1500 * 86400
    f.write_text(json.dumps(d))
    return d['code'], crt, key


def direct(sdp, ip):
    """Chrome hides its own address behind a made-up name (xxxx.local) that the other side may not find. The real one is known here: it is the address this very connection comes from"""
    return re.sub(r'(a=candidate:\S+ \d+ \S+ \d+ )\S+\.local( )', lambda m: m[1] + ip + m[2], sdp)


class Headset:
    def __init__(self, port=8090):
        self.code, crt, key = keep(); self.port, self.tls, self.on, self.error = port, port + 400, True, None
        self.news = threading.Condition(); self.seen, self.wrong, self.locked = {}, 0, 0
        H = type('H', (Handler,), {'hub': self}); self.servers = [Server(('0.0.0.0', port), H)]
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(crt, key); s = Server(('0.0.0.0', self.tls), H); s.tls = ctx; self.servers.append(s)
        except (OSError, ssl.SSLError) as e:                     # without https there is still the window
            self.tls, self.error = None, str(e)
        for s in self.servers:
            threading.Thread(target=s.serve_forever, daemon=True).start()

    def stop(self):
        with self.news:
            self.on = False; self.news.notify_all()
        for s in self.servers:
            s.shutdown(); s.server_close()

    def info(self):
        a = addresses()
        return {'on': self.on, 'code': self.code, 'addresses': [f'http://{i}:{self.port}/{self.code}' for i in a], 'big': [f'https://{i}:{self.tls}/{self.code}' for i in a] if self.tls else [], 'error': self.error}

    # the page on this PC
    def wait(self, known, most=20):
        """who wants the picture and has no offer from the page yet; waits until somebody comes"""
        end = time.time() + most
        with self.news:
            while True:
                ids = [i for i, v in self.seen.items() if v['offer'] is None and i not in known]
                if ids or not self.on or time.time() > end:
                    return {'on': self.on, 'want': ids}
                self.news.wait(max(0.05, end - time.time()))

    def offer(self, i, sdp):
        with self.news:
            v = self.seen.get(i)
            if v is None:
                return False
            v['offer'] = direct(sdp, v['pc']); self.news.notify_all(); return True

    def answer(self, i, most=20):
        end = time.time() + most
        with self.news:
            while i in self.seen and self.seen[i]['answer'] is None and self.on and time.time() < end:
                self.news.wait(max(0.05, end - time.time()))
            return self.seen.pop(i, {}).get('answer')

    # the headset
    def hello(self, pc, ip):
        with self.news:
            for k in [k for k, v in self.seen.items() if time.time() - v['t'] > 60]:
                del self.seen[k]
            if len(self.seen) >= MOST:
                return None
            i = secrets.token_hex(8); self.seen[i] = {'t': time.time(), 'pc': pc, 'ip': ip, 'offer': None, 'answer': None}; self.news.notify_all(); return i

    def fetch(self, i, most=20):
        end = time.time() + most
        with self.news:
            while i in self.seen and self.seen[i]['offer'] is None and self.on and time.time() < end:
                self.news.wait(max(0.05, end - time.time()))
            return self.seen.get(i, {}).get('offer')

    def reply(self, i, sdp):
        with self.news:
            if i in self.seen and self.seen[i]['offer'] is not None:
                self.seen[i]['answer'] = direct(sdp, self.seen[i]['ip']); self.news.notify_all(); return True
            return False


class Server(ThreadingHTTPServer):
    allow_reuse_address = sys.platform != 'win32'
    daemon_threads = True
    tls = None

    def finish_request(self, request, client_address):           # the handshake in the thread of the visitor, so that nobody can hold up the others
        request.settimeout(30)
        if self.tls:
            request = self.tls.wrap_socket(request, server_side=True)
        super().finish_request(request, client_address)

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, ssl.SSLError, TimeoutError)):
            super().handle_error(request, client_address)


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    disable_nagle_algorithm = True
    hub = None

    def say(self, code, body=b'', ctype='application/json'):
        self.send_response(code)
        for k, v in {'Content-Type': ctype, 'Content-Length': str(len(body)), 'Cache-Control': 'no-store', 'X-Frame-Options': 'DENY', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer'}.items():
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)

    def inside(self):
        """Only with the code in the address, only under an address of this PC (not a foreign name that points here), only from the viewer page itself"""
        h, hub = self.headers, self.hub; host = (h.get('Host') or '').lower(); name = host.rsplit(':', 1)[0]; origin = h.get('Origin')
        if not re.fullmatch(r'[\d.]+|localhost', name) or origin is not None and origin.lower() not in ('http://' + host, 'https://' + host) or (h.get('Sec-Fetch-Site') in ('cross-site', 'same-site') and h.get('Sec-Fetch-Mode') != 'navigate'):
            self.close_connection = True; self.say(403, b'refused', 'text/plain'); return None
        p = self.path.split('?')[0].strip('/').split('/')
        if time.time() > hub.locked and secrets.compare_digest(p[0].lower().encode('utf-8', 'replace'), hub.code.encode()):
            hub.wrong = 0; return p[1:] or ['']
        if p[0] and time.time() > hub.locked:                    # 32^5 codes, and after 20 wrong ones a minute's rest
            hub.wrong += 1
            if hub.wrong >= 20:
                hub.wrong, hub.locked = 0, time.time() + 60
        time.sleep(0.5); self.close_connection = True; self.say(404, b'Wrong address: it stands in the ground station under "Quest", with the code at the end.', 'text/plain; charset=utf-8'); return None

    def do_GET(self):
        p = self.inside()
        if p is None:
            return
        if p[0] == 'offer' and len(p) == 2:
            o = self.hub.fetch(p[1]); self.say(200, json.dumps({'sdp': o, 'on': self.hub.on}).encode())
        elif p[0] == '':
            self.say(200, VIEWER.read_bytes().replace(b'{{big}}', (f"https://{self.headers['Host'].rsplit(':', 1)[0]}:{self.hub.tls}/{self.hub.code}" if self.hub.tls else '').encode()), 'text/html; charset=utf-8')
        else:
            self.say(404)

    def do_POST(self):
        p = self.inside()
        if p is None:
            return
        n = int(self.headers.get('Content-Length') or 0)
        if n > 100_000:
            self.close_connection = True; self.say(413); return
        try:
            body = json.loads(self.rfile.read(n) or b'{}')
            if p[0] == 'hello':
                i = self.hub.hello(self.connection.getsockname()[0], self.client_address[0]); self.say(200 if i else 503, json.dumps({'id': i}).encode())
            elif p[0] == 'answer' and len(p) == 2 and isinstance(body.get('sdp'), str):
                self.say(200, json.dumps({'ok': self.hub.reply(p[1], body['sdp'])}).encode())
            else:
                self.say(404)
        except ValueError:
            self.say(400)

    def log_message(self, *a):
        pass
