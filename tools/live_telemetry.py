"""Live telemetry on the PC: reads CRSF telemetry mirrored by the RadioMaster Pocket over USB.

Radio: SYS -> Hardware -> USB-VCP = Telemetry Mirror (EdgeTX). Plug the Pocket into the PC, choose
"USB Serial (VCP)" when it asks for the USB mode.

Usage:
  python tools/live_telemetry.py --port COM5              # Windows (see Device Manager -> Ports)
  python tools/live_telemetry.py --port /dev/ttyACM0      # Linux
  python tools/live_telemetry.py --list                   # list serial ports
  python tools/live_telemetry.py --replay capture.bin     # replay a raw capture (testing)

Opens a live page on http://localhost:8080 (values + GPS map) and prints a status line in the terminal.
Every session is logged to telemetry-YYYYMMDD-HHMMSS.csv (5 rows per second); --raw also saves the raw bytes.
Needs: pip install pyserial
"""
import argparse, csv, json, math, struct, sys, threading, time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SYNC = (0xC8, 0xEA, 0xEE, 0xEC)
FIELDS = ['time', 'volt', 'amp', 'mah', 'bat_pct', 'rqly', 'rssi1', 'rssi2', 'rsnr', 'tqly', 'tpwr_idx', 'rf_mode',
          'lat', 'lon', 'sats', 'gspd_kmh', 'hdg', 'gps_alt', 'alt', 'vspd', 'pitch', 'roll', 'yaw', 'mode']

state = {k: None for k in FIELDS}
state['frames'] = 0
state['bad_crc'] = 0
state['track'] = []          # GPS track for the map
lock = threading.Lock()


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
    elif ftype == 0x1E and len(p) >= 6:                    # attitude, rad * 10000
        pi, ro, ya = struct.unpack('>hhh', p[:6])
        u.update(pitch=round(math.degrees(pi / 1e4), 1), roll=round(math.degrees(ro / 1e4), 1),
                 yaw=round(math.degrees(ya / 1e4), 1))
    elif ftype == 0x21:                                    # flight mode text
        u['mode'] = p.split(b'\0')[0].decode('ascii', 'replace')
    if not u:
        return
    with lock:
        state.update(u)
        state['frames'] += 1
        if 'lat' in u and u['lat'] and state['sats'] and state['sats'] >= 4:
            if not state['track'] or state['track'][-1] != [u['lat'], u['lon']]:
                state['track'].append([u['lat'], u['lon']])
                del state['track'][:-2000]


def feed(buf):
    # Consume complete frames from a bytearray; keeps an incomplete tail
    i = 0
    while len(buf) - i >= 4:
        if buf[i] not in SYNC or not 2 <= buf[i + 1] <= 62:
            i += 1
            continue
        n = buf[i + 1]
        if len(buf) - i < n + 2:
            break
        frame = buf[i + 2:i + 2 + n]
        if crc8(frame[:-1]) == frame[-1]:
            parse(frame[0], bytes(frame[1:-1]))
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


PAGE = '''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Live telemetry</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>body{margin:0;font-family:system-ui,sans-serif;background:#111;color:#eee}
#g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;padding:8px}
.t{background:#1d1d1d;border-radius:8px;padding:10px}.l{font-size:12px;color:#aaa}.v{font-size:28px;font-weight:600}
.warn .v{color:#f5a623}.bad .v{color:#ff5a5a}#map{height:55vh;margin:0 8px 8px;border-radius:8px}
#s{padding:0 8px 8px;color:#888;font-size:12px}</style></head><body>
<div id="g"></div><div id="map"></div><div id="s"></div>
<script>
const T=[['volt','Battery','V',1,v=>v<21?'bad':v<22?'warn':''],['amp','Current','A',1],['mah','Used','mAh',0],
['rqly','Link quality','%',0,v=>v<50?'bad':v<70?'warn':''],['rssi1','RSSI','dBm',0],['alt','Altitude','m',1],
['vspd','Vertical speed','m/s',1],['gspd_kmh','Speed','km/h',0],['sats','Satellites','',0,v=>v<6?'bad':v<8?'warn':''],
['mode','Flight mode','',null],['pitch','Pitch','°',0],['roll','Roll','°',0]];
const g=document.getElementById('g');
g.innerHTML=T.map(t=>`<div class="t" id="t_${t[0]}"><div class="l">${t[1]}</div><div class="v">-</div></div>`).join('');
const map=L.map('map').setView([51.6,7.2],15);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}).addTo(map);
const line=L.polyline([],{color:'#4af'}).addTo(map);let mk=null,centred=false;
async function tick(){try{const d=await (await fetch('/data.json')).json();
for(const [k,,u,dp,cls] of T){const el=document.getElementById('t_'+k),v=d[k];
el.className='t '+(v!=null&&cls?cls(v):'');
el.querySelector('.v').textContent=v==null?'-':(dp==null?v:Number(v).toFixed(dp))+(u?' '+u:'');}
if(d.track.length){line.setLatLngs(d.track);const p=d.track[d.track.length-1];
if(!mk)mk=L.circleMarker(p,{radius:7,color:'#f5a623'}).addTo(map);else mk.setLatLng(p);
if(!centred){map.setView(p,17);centred=true}}
document.getElementById('s').textContent=`frames ${d.frames} · CRC errors ${d.bad_crc} · log ${d.log}`;
}catch(e){document.getElementById('s').textContent='no connection to live_telemetry.py'}}
setInterval(tick,200);tick();
</script></body></html>'''


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/data.json'):
            with lock:
                body = json.dumps(state).encode()
            ctype = 'application/json'
        else:
            body, ctype = PAGE.encode(), 'text/html; charset=utf-8'
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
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


def main():
    ap = argparse.ArgumentParser(description='Live CRSF telemetry from the Pocket (USB-VCP = Telemetry Mirror)')
    ap.add_argument('--port', help='serial port, e.g. COM5 or /dev/ttyACM0')
    ap.add_argument('--baud', type=int, default=115200, help='ignored by USB VCP, kept for USB-serial adapters')
    ap.add_argument('--list', action='store_true', help='list serial ports and exit')
    ap.add_argument('--replay', help='replay a raw capture instead of a port')
    ap.add_argument('--raw', action='store_true', help='also save the raw bytes (for --replay)')
    ap.add_argument('--http', type=int, default=8080, help='port of the live page (0 = off)')
    a = ap.parse_args()

    if a.list:
        from serial.tools import list_ports
        for p in list_ports.comports():
            print(p.device, '-', p.description)
        return
    if not a.port and not a.replay:
        ap.error('--port or --replay needed (see --list)')

    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    state['log'] = f'telemetry-{stamp}.csv'
    stop = threading.Event()
    threading.Thread(target=logger, args=(state['log'], stop), daemon=True).start()
    if a.http:
        srv = ThreadingHTTPServer(('127.0.0.1', a.http), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        print(f'Live page: http://localhost:{a.http}   log: {state["log"]}   Ctrl+C to stop')

    buf = bytearray()
    raw = open(f'telemetry-{stamp}.bin', 'wb') if a.raw else None
    try:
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
        import serial
        ser = serial.Serial(a.port, a.baud, timeout=0.1)
        t = 0
        while True:
            chunk = ser.read(256)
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
