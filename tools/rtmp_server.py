"""Takes the live stream of a DJI drone (DJI Fly -> Transmission -> Live Streaming Platforms -> RTMP) and hands it on.

  DJI drone -> controller -> phone (DJI Fly) --Wi-Fi, RTMP--> this server --> the ground station page (/dji/video, decoded in the browser)
                                                                       \\--> VLC, OBS, tools/detect.py: rtmp://<this-pc>:1935/live

Only Python's own library: no Node.js, no ffmpeg. Nothing is decoded or re-encoded here, every picture is passed on as it arrives,
so the server adds next to no delay and no load. live_telemetry.py starts it when "DJI stream" is pressed; alone it works as a relay:
  python tools/rtmp_server.py [--port 1935]
Any other RTMP sender works too: OBS, ffmpeg, an Android app that streams the FPV receiver.
"""
import argparse, os, socket, struct, threading, time
from collections import deque

VIDEO, AUDIO, META = 9, 8, 18
CHUNK = 4096                    # size of the chunks we send
KEEP = 12_000_000               # bytes kept since the last key picture, so a new viewer starts at once


# ---- AMF0, the notation of RTMP commands --------------------------------------------------------------------------------
def amf(*values):
    out = b''
    for v in values:
        if v is None:
            out += b'\x05'
        elif isinstance(v, bool):
            out += b'\x01' + bytes([v])
        elif isinstance(v, (int, float)):
            out += b'\x00' + struct.pack('>d', v)
        elif isinstance(v, str):
            b = v.encode()
            out += b'\x02' + struct.pack('>H', len(b)) + b
        else:
            out += b'\x03' + b''.join(struct.pack('>H', len(k)) + k.encode() + amf(x) for k, x in v.items()) + b'\x00\x00\x09'
    return out


def unamf(b, i=0):
    out = []
    while i < len(b):
        v, i = _value(b, i)
        out.append(v)
    return out


def _pairs(b, i):
    d = {}
    while True:
        n = struct.unpack_from('>H', b, i)[0]
        i += 2
        if n == 0 and b[i:i + 1] == b'\x09':
            return d, i + 1
        k = b[i:i + n].decode('utf-8', 'replace')
        d[k], i = _value(b, i + n)


def _value(b, i, depth=0):
    t = b[i]
    i += 1
    if t == 0:
        return struct.unpack_from('>d', b, i)[0], i + 8
    if t == 1:
        return bool(b[i]), i + 1
    if t == 2:
        n = struct.unpack_from('>H', b, i)[0]
        return b[i + 2:i + 2 + n].decode('utf-8', 'replace'), i + 2 + n
    if t == 3:
        return _pairs(b, i)
    if t in (5, 6):
        return None, i
    if t == 8:
        return _pairs(b, i + 4)
    if t == 10:
        n, i, a = struct.unpack_from('>I', b, i)[0], i + 4, []
        for _ in range(min(n, 1000)):
            v, i = _value(b, i)
            a.append(v)
        return a, i
    if t == 11:
        return struct.unpack_from('>d', b, i)[0], i + 10
    if t == 12:
        n = struct.unpack_from('>I', b, i)[0]
        return b[i + 4:i + 4 + n].decode('utf-8', 'replace'), i + 4 + n
    raise ValueError(f'AMF type {t}')


# ---- one stream: the newest picture group, and everybody who watches ------------------------------------------------------
class Viewer:
    """A queue for one watcher. Whoever is too slow skips to the next key picture instead of falling behind."""

    def __init__(self, limit=240):
        self.q, self.cond, self.limit, self.skip, self.open = deque(), threading.Condition(), limit, False, True

    def put(self, item):
        kind, _, data, key = item
        with self.cond:
            if len(self.q) > self.limit:
                self.q.clear()
                self.skip = True
            if self.skip and kind == VIDEO and not key:
                return
            if kind == VIDEO:
                self.skip = False
            self.q.append(item)
            self.cond.notify()

    def get(self, timeout=1.0):
        with self.cond:
            if not self.q:
                self.cond.wait(timeout)
            return self.q.popleft() if self.q else None

    def close(self):
        with self.cond:
            self.open = False
            self.cond.notify()


class Stream:
    def __init__(self):
        self.lock, self.viewers = threading.Lock(), set()
        self.reset(None, None)

    def reset(self, name, sender):
        self.name, self.sender, self.since = name, sender, time.time()
        self.meta = self.video_head = self.audio_head = None
        self.group, self.group_bytes, self.codec, self.frames, self.bytes = [], 0, None, 0, 0
        self.t = deque(maxlen=240)                              # arrival time and size of the last pictures

    def push(self, kind, ts, data):
        """One message of the sender. Video data is an FLV video tag: frame type and codec, then for H.264: 0 = settings, 1 = picture."""
        if not data:
            return
        key = head = False
        if kind == VIDEO:
            codec = data[0] & 15
            self.codec = {7: 'h264', 12: 'h265', 2: 'flv1'}.get(codec, 'h265' if data[1:5] in (b'hvc1', b'hev1') else 'unknown')
            head = codec == 7 and data[1] == 0
            key = data[0] >> 4 & 7 == 1 and not head
        elif kind == AUDIO:
            head = data[0] >> 4 == 10 and len(data) > 1 and data[1] == 0
        with self.lock:
            if kind == META:
                self.meta = data
            elif head and kind == VIDEO:
                self.video_head = data
            elif head:
                self.audio_head = data
            else:
                if kind == VIDEO:
                    if key or self.group_bytes > KEEP:
                        self.group, self.group_bytes = [], 0
                    self.frames += 1
                    self.t.append((time.time(), len(data)))
                if self.group or key:
                    self.group.append((kind, ts, data, key))
                    self.group_bytes += len(data)
            watching = list(self.viewers)
        for v in watching:
            v.put((kind, ts, data, key or head))

    def watch(self):
        """A new viewer gets the settings and everything since the last key picture first."""
        v = Viewer()
        with self.lock:
            for kind, data in ((META, self.meta), (VIDEO, self.video_head), (AUDIO, self.audio_head)):
                if data:
                    v.q.append((kind, 0, data, True))
            v.q.extend(self.group)
            self.viewers.add(v)
        return v

    def leave(self, v):
        v.close()
        with self.lock:
            self.viewers.discard(v)

    def info(self):
        now = time.time()
        with self.lock:
            last = [x for x in self.t if now - x[0] < 2]
            size = {k: int(v) for k, v in (unamf(self.meta)[-1] or {}).items() if k in ('width', 'height') and v} if self.meta and isinstance(unamf(self.meta)[-1], dict) else {}
            return {'live': self.sender is not None, 'name': self.name, 'from': self.sender, 'codec': self.codec, 'fps': round(len(last) / 2, 1), 'kbps': round(sum(x[1] for x in last) * 8 / 2000),
                    'seconds': round(now - self.since) if self.sender else 0, 'viewers': len(self.viewers), 'age': round(now - self.t[-1][0], 2) if self.t else None, **size}


# ---- one RTMP connection ------------------------------------------------------------------------------------------------
class Peer:
    def __init__(self, sock, addr, server):
        self.s, self.addr, self.server = sock, addr, server
        self.f = sock.makefile('rb', 65536)
        self.out = threading.Lock()
        self.size_in, self.chunks, self.got, self.acked, self.window = 128, {}, 0, 0, 0
        self.app, self.role, self.viewer = '', None, None

    def read(self, n):
        b = self.f.read(n)
        if len(b) < n:
            raise ConnectionError('closed')
        self.got += n
        return b

    def shake(self):
        v = self.read(1)[0]
        if v != 3:
            raise ValueError('not RTMP' + (' (RTMPS is not supported: use rtmp://)' if v == 22 else ''))
        c1 = self.read(1536)
        self.s.sendall(b'\x03' + struct.pack('>II', 0, 0) + os.urandom(1528) + c1)
        self.read(1536)

    def message(self):
        """The next complete message: type, time in ms, stream number, data. RTMP cuts messages into chunks and mixes them."""
        while True:
            b = self.read(1)[0]
            fmt, cs = b >> 6, b & 63
            if cs == 0:
                cs = 64 + self.read(1)[0]
            elif cs == 1:
                lo, hi = self.read(2)
                cs = 64 + lo + hi * 256
            c = self.chunks.setdefault(cs, {'ts': 0, 'delta': 0, 'len': 0, 'type': 0, 'sid': 0, 'ext': False, 'buf': b''})
            fresh = not c['buf']
            if fmt < 3:
                t = int.from_bytes(self.read(3), 'big')
                if fmt < 2:
                    c['len'] = int.from_bytes(self.read(3), 'big')
                    c['type'] = self.read(1)[0]
                if fmt == 0:
                    c['sid'] = struct.unpack('<I', self.read(4))[0]
                c['ext'] = t == 0xFFFFFF
                if c['ext']:
                    t = struct.unpack('>I', self.read(4))[0]
                if fmt == 0:
                    c['ts'], c['delta'] = t, 0
                else:
                    c['delta'] = t
                    c['ts'] = c['ts'] + t & 0xFFFFFFFF
            else:
                if c['ext']:
                    self.read(4)
                if fresh:
                    c['ts'] = c['ts'] + c['delta'] & 0xFFFFFFFF
            if c['len'] > 20_000_000:
                raise ValueError('message too big')
            c['buf'] += self.read(min(self.size_in, c['len'] - len(c['buf'])))
            if self.window and self.got - self.acked >= self.window:
                self.acked = self.got
                self.send(2, 3, 0, 0, struct.pack('>I', self.got & 0xFFFFFFFF))
            if len(c['buf']) >= c['len']:
                data, c['buf'] = c['buf'], b''
                return c['type'], c['ts'], c['sid'], data

    def send(self, cs, kind, ts, sid, data):
        ts &= 0xFFFFFFFF
        ext = struct.pack('>I', ts) if ts >= 0xFFFFFF else b''
        out = [bytes([cs]) + min(ts, 0xFFFFFF).to_bytes(3, 'big') + len(data).to_bytes(3, 'big') + bytes([kind]) + struct.pack('<I', sid) + ext + data[:CHUNK]]
        for i in range(CHUNK, len(data), CHUNK):
            out.append(bytes([0xC0 | cs]) + ext + data[i:i + CHUNK])
        with self.out:
            self.s.sendall(b''.join(out))

    def command(self, *v):
        self.send(3, 20, 0, 0, amf(*v))

    def status(self, code, text, level='status'):
        self.send(5, 20, 0, 1, amf('onStatus', 0, None, {'level': level, 'code': code, 'description': text}))

    def on_command(self, v):
        """True as soon as the connection should end."""
        name, tid = v[0], v[1] if len(v) > 1 else 0
        if name == 'connect':
            self.app = str((v[2] or {}).get('app') or '').strip('/') if len(v) > 2 else ''
            self.send(2, 5, 0, 0, struct.pack('>I', 5_000_000))
            self.send(2, 6, 0, 0, struct.pack('>IB', 5_000_000, 2))
            self.send(2, 1, 0, 0, struct.pack('>I', CHUNK))
            self.command('_result', tid, {'fmsVer': 'FMS/3,0,1,123', 'capabilities': 31}, {'level': 'status', 'code': 'NetConnection.Connect.Success', 'description': 'Connection succeeded.', 'objectEncoding': 0})
        elif name == 'createStream':
            self.command('_result', tid, None, 1)
        elif name in ('releaseStream', 'FCPublish', 'getStreamLength', '_checkbw'):
            self.command('_result', tid, None, None)
            if name == 'FCPublish':
                self.command('onFCPublish', 0, None, {'code': 'NetStream.Publish.Start', 'description': str(v[3]) if len(v) > 3 else ''})
        elif name == 'publish':
            key = str(v[3] or '') if len(v) > 3 else ''
            self.role = 'publish'
            self.server.publish(self, '/'.join(x for x in (self.app, key.split('?')[0].strip('/')) if x) or 'live')
            self.send(2, 4, 0, 0, struct.pack('>HI', 0, 1))
            self.status('NetStream.Publish.Start', 'Start publishing')
        elif name == 'play':
            if not self.addr[0].startswith('127.'):              # the phone may send from the Wi-Fi, watching works on this PC only
                self.status('NetStream.Play.Failed', 'only on the PC of the ground station', 'error')
                return True
            self.role = 'play'
            self.send(2, 4, 0, 0, struct.pack('>HI', 0, 1))
            self.status('NetStream.Play.Reset', 'Playing and resetting')
            self.status('NetStream.Play.Start', 'Started playing')
            self.send(5, 18, 0, 1, amf('|RtmpSampleAccess', True, True))
            self.viewer = self.server.stream.watch()
            threading.Thread(target=self.play, daemon=True).start()
        elif name in ('FCUnpublish', 'deleteStream', 'closeStream'):
            return True
        return False

    def play(self):
        t0 = None
        try:
            while self.viewer.open:
                m = self.viewer.get()
                if m is None:
                    continue
                kind, ts, data, _ = m
                if ts and t0 is None:
                    t0 = ts
                self.send({VIDEO: 6, AUDIO: 4, META: 5}[kind], kind, max(0, ts - (t0 or 0)) if ts else 0, 1, data)
        except OSError:
            pass
        finally:
            self.server.stream.leave(self.viewer)
            self.close()

    def run(self):
        try:
            self.s.settimeout(30)
            self.shake()
            while True:
                kind, ts, _, data = self.message()
                if kind in (VIDEO, AUDIO):
                    if self.role == 'publish' and self.server.peer is self:
                        self.server.stream.push(kind, ts, data)
                elif kind == 1:
                    self.size_in = max(1, struct.unpack('>I', data[:4])[0] & 0x7FFFFFFF)
                elif kind == 2:
                    self.chunks.get(struct.unpack('>I', data[:4])[0], {}).update(buf=b'')
                elif kind == 4 and data[:2] == b'\x00\x06':       # ping
                    self.send(2, 4, 0, 0, b'\x00\x07' + data[2:6])
                elif kind == 5:
                    self.window = struct.unpack('>I', data[:4])[0]
                elif kind in (17, 20):
                    if self.on_command(unamf(data, 1 if kind == 17 else 0)):
                        break
                elif kind in (15, 18):
                    if self.role == 'publish' and self.server.peer is self:
                        v = unamf(data, 1 if kind == 15 else 0)
                        if v and v[0] == '@setDataFrame':
                            v = v[1:]
                        if v and v[0] == 'onMetaData' and isinstance(v[-1], dict):
                            self.server.stream.push(META, 0, amf('onMetaData', v[-1]))
                elif kind == 22:                                   # several messages in one
                    i, first = 0, None
                    while i + 11 <= len(data) and self.role == 'publish' and self.server.peer is self:
                        n, t = int.from_bytes(data[i + 1:i + 4], 'big'), int.from_bytes(data[i + 4:i + 7], 'big') | data[i + 7] << 24
                        first = t if first is None else first
                        if data[i] in (VIDEO, AUDIO):
                            self.server.stream.push(data[i], ts + t - first, data[i + 11:i + 11 + n])
                        i += 15 + n
        except (OSError, ValueError, IndexError, struct.error) as e:
            if isinstance(e, ValueError):
                self.server.error = f'{self.addr[0]}: {e}'
        finally:
            if self.viewer:
                self.viewer.close()
            self.server.gone(self)
            self.close()

    def close(self):
        try:
            self.s.close()
        except OSError:
            pass


class RtmpServer:
    """Accepts one sender (the newest wins) and any number of viewers."""

    def __init__(self, port=1935, bind='0.0.0.0'):
        self.stream, self.peer, self.error, self.lock = Stream(), None, None, threading.Lock()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if os.name != 'nt':
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((bind, port))
        self.sock.listen(8)
        self.port, self.on = self.sock.getsockname()[1], True
        threading.Thread(target=self.accept, daemon=True).start()

    def accept(self):
        while self.on:
            try:
                s, addr = self.sock.accept()
            except OSError:
                return
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            threading.Thread(target=Peer(s, addr, self).run, daemon=True).start()

    def publish(self, peer, name):
        with self.lock:
            old, self.peer, self.error = self.peer, peer, None
            with self.stream.lock:
                self.stream.reset(name, peer.addr[0])
        if old and old is not peer:
            old.close()

    def gone(self, peer):
        with self.lock:
            if self.peer is peer:
                self.peer = None
                with self.stream.lock:
                    self.stream.sender = None
                    self.stream.group, self.stream.group_bytes = [], 0

    def info(self):
        return {'on': self.on, 'port': self.port, 'addresses': [f'rtmp://{ip}:{self.port}/live' for ip in local_ips()], 'error': self.error, **self.stream.info()}

    def stop(self):
        self.on = False
        self.sock.close()
        if self.peer:
            self.peer.close()
        for v in list(self.stream.viewers):
            v.close()


def local_ips():
    """Addresses of this PC in the network; the one that leads to the router comes first."""
    ips = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1', 9))                            # sends nothing, only chooses the way out
            ips.append(s.getsockname()[0])
    except OSError:
        pass
    try:
        ips += sorted({i[4][0] for i in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)})
    except OSError:
        pass
    return [ip for i, ip in enumerate(ips) if ip not in ips[:i] and not ip.startswith('127.')] or ['127.0.0.1']


def frames(stream, alive=lambda: True):
    """The stream for the page: records of length (4 bytes), kind (1 byte: 0 settings, 1 key picture, 2 picture, 3 nothing new), time in ms (4 bytes), H.264 data."""
    v = stream.watch()
    try:
        while v.open and alive():
            m = v.get(1.0)
            if m is None:
                yield struct.pack('>IBI', 0, 3, 0)
                continue
            kind, ts, data, key = m
            if kind != VIDEO or data[0] & 15 != 7 or len(data) < 6 or data[1] > 1:
                continue
            d = data[5:]
            yield struct.pack('>IBI', len(d), 0 if data[1] == 0 else 1 if key else 2, ts & 0xFFFFFFFF) + d
    finally:
        stream.leave(v)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='RTMP relay for DJI Fly and other senders')
    ap.add_argument('--port', type=int, default=1935)
    a = ap.parse_args()
    srv = RtmpServer(a.port)
    print('In DJI Fly: Transmission > Live Streaming Platforms > RTMP, phone in the same Wi-Fi:')
    for x in srv.info()['addresses']:
        print('  ' + x)
    print(f'Watch it: VLC > Open network stream > rtmp://127.0.0.1:{srv.port}/live     Ctrl+C to stop')
    try:
        while True:
            time.sleep(1)
            i = srv.info()
            print(f"\r{i['name']} from {i['from']}: {i['codec']} {i['fps']} pictures/s, {i['kbps']} kbit/s, {i['viewers']} watching    " if i['live'] else f"\rwaiting for a stream{'. ' + i['error'] if i['error'] else ''}                              ", end='', flush=True)
    except KeyboardInterrupt:
        srv.stop()
