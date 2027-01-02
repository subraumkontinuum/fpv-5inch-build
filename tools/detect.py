#!/usr/bin/env python3
"""Object detection from the command line: FPV receiver, DJI stream, video, photo, webcam, RTSP or YouTube. Finds, follows and counts cars, people and more.

The ground station page does the same in the browser (switch "Detection", tab "Video"). This tool is for everything a page cannot do: a PC without a screen,
RTSP cameras, YouTube links, NVIDIA cards through CUDA, a picture stream for a phone or the Quest browser, long recordings.

  python tools/detect.py --list-devices                         # which number has the receiver?
  python tools/detect.py --device 1                             # Skydroid, live window with boxes
  python tools/detect.py --dji                                  # DJI Fly streams to this PC (prints the address to enter)
  python tools/detect.py --source flight.mp4 --count            # a video: count and print a table, no window
  python tools/detect.py --source photo.jpg                     # a photo, writes photo-objects.jpg
  python tools/detect.py --source https://youtu.be/...          # needs: pip install yt-dlp
  python tools/detect.py --source rtsp://192.168.1.50:8554/live # phone app or IP camera
  python tools/detect.py --device 1 --model visdrone --http 8090 --no-window    # watch in the browser of a phone or the Meta Quest
  python tools/detect.py --device 1 --classes person,car --record flight.mp4 --record-raw raw.mp4 --events events.jsonl

Needs: pip install opencv-python numpy onnxruntime     (NVIDIA: onnxruntime-gpu, other cards on Windows: onnxruntime-directml)
Models: python tools/get_models.py   and   python tools/get_models.py visdrone
"""
import argparse, ast, json, os, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
MODELS = {'coco': 'yolo11n.onnx', 'visdrone': 'visdrone.onnx'}
IMAGES = ('.jpg', '.jpeg', '.png', '.bmp', '.webp', '.tif', '.tiff')

BACKENDS = {
    "auto": None,
    "dshow": getattr(cv2, "CAP_DSHOW", None),   # Windows, usually lowest latency
    "msmf": getattr(cv2, "CAP_MSMF", None),     # Windows Media Foundation
    "v4l2": getattr(cv2, "CAP_V4L2", None),     # Linux
    "avf": getattr(cv2, "CAP_AVFOUNDATION", None),  # macOS
}


# ---------------------------------------------------------------- capture

def default_backend():
    if sys.platform.startswith("win"):
        return "dshow"
    if sys.platform.startswith("linux"):
        return "v4l2"
    if sys.platform == "darwin":
        return "avf"
    return "auto"


def open_capture(source, backend, width=0, height=0, fps=0):
    """Open a UVC device (int) or a URL/file (str)."""
    api = BACKENDS.get(backend)
    if isinstance(source, int) and api is not None:
        cap = cv2.VideoCapture(source, api)
    else:
        cap = cv2.VideoCapture(source)
    if isinstance(source, int):
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        if width:
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        if height:
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        if fps:
            cap.set(cv2.CAP_PROP_FPS, fps)
    return cap


def list_devices(backend, max_index=8):
    print(f"Probing video devices 0..{max_index - 1} (backend: {backend}) ...")
    found = 0
    for i in range(max_index):
        cap = open_capture(i, backend)
        if cap.isOpened():
            ok, frame = cap.read()
            if ok and frame is not None:
                h, w = frame.shape[:2]
                print(f"  [{i}] {w}x{h}")
                found += 1
        cap.release()
    if not found:
        print("  no devices found - is the receiver plugged in?")
    print("Tip: unplug the receiver and run again; the index that disappears is the receiver.")


class LatestFrameReader:
    """Reads frames in a thread and keeps only the newest one.

    Detection is slower than the camera, so reading in the main loop would queue up
    old frames and add seconds of latency. Here the main loop always gets the latest frame.
    """

    def __init__(self, open_fn, reconnect=2.0, sequential=False):
        self.open_fn = open_fn
        self.reconnect = reconnect
        self.sequential = sequential          # files: hand over every frame, drop nothing
        self.taken = threading.Event()
        self.taken.set()
        self.lock = threading.Lock()
        self.frame = None
        self.seq = self.given = 0
        self.alive = True
        self.connected = False
        self.cap = open_fn()
        fps = self.cap.get(cv2.CAP_PROP_FPS) if self.cap is not None else 0
        self.fps = fps if 1 <= fps <= 240 else 0
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while self.alive:
            if self.cap is None or not self.cap.isOpened():
                self.connected = False
                if self.reconnect <= 0:
                    self.alive = False
                    break
                time.sleep(self.reconnect)
                self.cap = self.open_fn()
                continue
            if self.sequential:
                self.taken.wait()
                self.taken.clear()
            ok, frame = self.cap.read()
            if not ok or frame is None:
                self.connected = False
                self.cap.release()
                self.cap = None
                continue
            self.connected = True
            with self.lock:
                self.frame = frame
                self.seq += 1

    def latest(self):
        with self.lock:
            out = self.seq, (None if self.frame is None else self.frame.copy())
        if self.sequential and out[0] != self.given:           # only a new picture asks for the next one, else some would be skipped
            self.given = out[0]
            self.taken.set()
        return out

    def stop(self):
        self.alive = False
        self.taken.set()
        if self.cap is not None:
            self.cap.release()


# ---------------------------------------------------------------- analog signal check

def signal_quality(frame, min_corr=0.85):
    """Rough analog signal check.

    Returns (ok, reason). A lost analog link shows either a flat colour (the receiver's
    blue/black screen) or static. Real images have strongly correlated neighbouring
    pixels (> 0.9); static does not (< 0.8).
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if float(cv2.resize(gray, (160, 120)).std()) < 6:
        return False, "flat image"
    h, w = gray.shape
    crop = gray[h // 4:3 * h // 4, w // 4:3 * w // 4].astype(np.float32)  # centre, skips OSD at the edges
    a, b = crop[:, :-1].ravel(), crop[:, 1:].ravel()
    a, b = a - a.mean(), b - b.mean()
    corr = float((a * b).mean() / max(1e-6, a.std() * b.std()))
    if corr < min_corr:
        return False, "static"
    return True, ""


# ---------------------------------------------------------------- model

class YoloModel:
    """YOLO11n via ONNX Runtime (tools/get_models.py)."""

    def __init__(self, weights, input_size=640, threads=0):
        try:
            import onnxruntime as ort
        except ImportError:
            sys.exit("YOLO needs onnxruntime: pip install onnxruntime")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads or max(1, (os.cpu_count() or 4) // 2)
        providers = [p for p in ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider")
                     if p in ort.get_available_providers()]
        self.sess = ort.InferenceSession(weights, sess_options=opts, providers=providers)
        self.input_name = self.sess.get_inputs()[0].name
        self.provider = self.sess.get_providers()[0]
        # Ultralytics exports carry class names and input size as metadata
        meta = self.sess.get_modelmeta().custom_metadata_map
        self.names = None
        try:
            names = ast.literal_eval(meta.get("names", ""))
            self.names = [names[i] for i in sorted(names)]
        except (ValueError, SyntaxError, TypeError, KeyError):
            pass
        try:
            self.size = int(ast.literal_eval(meta.get("imgsz", ""))[0])
        except (ValueError, SyntaxError, TypeError, IndexError):
            shape = self.sess.get_inputs()[0].shape
            self.size = shape[2] if isinstance(shape[2], int) else input_size
        self.free = "'dynamic': True" in meta.get("args", "")       # takes any input shape: a wide picture then needs no grey bars

    def detect(self, frame, conf, allowed=None):
        """[(x, y, w, h, class, confidence)] in points of the picture."""
        ih, iw = frame.shape[:2]
        s = min(self.size / ih, self.size / iw)
        nw, nh = int(iw * s), int(ih * s)
        W, H = (-(-nw // 32) * 32, -(-nh // 32) * 32) if self.free else (self.size, self.size)
        dx, dy = (W - nw) // 2, (H - nh) // 2
        canvas = np.full((H, W, 3), 114, np.uint8)
        canvas[dy:dy + nh, dx:dx + nw] = cv2.resize(frame, (nw, nh))
        blob = cv2.dnn.blobFromImage(canvas, 1 / 255.0, (W, H), swapRB=True)
        pred = self.sess.run(None, {self.input_name: blob.astype(np.float32)})[0][0].T  # (8400, 84)

        scores_all = pred[:, 4:]
        cls = scores_all.argmax(axis=1)
        score = scores_all[np.arange(len(cls)), cls]
        keep = score >= conf
        if allowed is not None:
            keep &= np.isin(cls, list(allowed))
        if not keep.any():
            return []
        p, cls, score = pred[keep], cls[keep], score[keep]
        cx, cy, w, h = p[:, 0], p[:, 1], p[:, 2], p[:, 3]
        x = (cx - w / 2 - dx) / s
        y = (cy - h / 2 - dy) / s
        boxes = np.stack([np.maximum(0, x), np.maximum(0, y), w / s, h / s], axis=1)
        idx = cv2.dnn.NMSBoxes(boxes.tolist(), score.tolist(), conf, 0.45)
        out = []
        for i in np.array(idx).flatten():
            bx, by, bw, bh = boxes[i]
            out.append((int(bx), int(by), int(bw), int(bh), int(cls[i]), float(score[i])))
        return out


# ---------------------------------------------------------------- following and counting
# The same way as in the page (class Tracker in live_telemetry.html), so both count alike; site-tools/detect_test.py compares them.

GROUP = {n: g for g, l in {'v': 'car van truck bus', 'p': 'person pedestrian people', 'm': 'motor motorcycle motorbike bicycle tricycle awning-tricycle'}.items() for n in l.split()}


def near(a, b):
    """1 = same place and size. Small objects may move by more than their own size between two looks, so the distance counts as well as the overlap."""
    w = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    h = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    A, B, i = a[2] * a[3], b[2] * b[3], w * h if w > 0 and h > 0 else 0
    r = min(A, B) / max(A, B, 1e-12)
    d = np.hypot(a[0] + a[2] / 2 - b[0] - b[2] / 2, a[1] + a[3] / 2 - b[1] - b[3] / 2) / np.sqrt((A + B) / 2 or 1e-12)
    return max(i / max(A + B - i, 1e-12), 0.75 * (1 - d / 1.1) * np.sqrt(r) if r > 0.35 else 0)


class Track:
    def __init__(self, det, t, drift):
        self.id, self.b, self.cls, self.p, self.best = 0, list(det[:4]), det[4], det[5], det[5]
        self.votes, self.v, self.hits, self.first, self.last, self.q = {det[4]: det[5]}, list(drift), 1, t, t, None


class Tracker:
    """Gives every object a number as long as it is in the picture, so a car that is seen for three seconds counts once. t = time in seconds."""

    def __init__(self, names, width=1):
        self.width = width                                   # of the picture, in the unit of the boxes
        self.names, self.list, self.done, self.next, self.t, self.drift = names, [], [], 1, None, [0, 0]

    def group(self, i):
        return GROUP.get(self.names[i], self.names[i])

    def update(self, dets, t, conf):
        """dets: everything from half of conf on; doubtful boxes only continue objects already known. Returns (seen now, new, gone)."""
        dt = 0 if self.t is None else max(1e-3, t - self.t)
        self.t, fresh, closed = t, [], self.close() if dt > 3 else []
        for o in self.list:
            v = o.v if o.hits > 1 else self.drift
            o.q = [o.b[0] + v[0] * (t - o.last), o.b[1] + v[1] * (t - o.last), o.b[2], o.b[3]]
        left, free = dict(enumerate(dets)), list(self.list)
        for sure in (True, False):
            pairs = [(near(o.q, d) * (1 if o.cls == d[4] else 0.85), k, i) for i, d in left.items() if (d[5] >= conf) == sure for k, o in enumerate(free) if (sure or o.id) and self.group(o.cls) == self.group(d[4])]
            used = set()
            for s, k, i in sorted((p for p in pairs if p[0] > 0.2), key=lambda p: -p[0]):
                if k in used or i not in left:
                    continue
                used.add(k)
                o, d = free[k], left.pop(i)
                h, f = max(1e-3, t - o.last), 0.4 if o.hits > 1 else 1
                for a in (0, 1):
                    o.v[a] += ((d[a] + d[a + 2] / 2 - o.b[a] - o.b[a + 2] / 2) / h - o.v[a]) * f
                o.b, o.p, o.best, o.hits, o.last = list(d[:4]), d[5], max(o.best, d[5]), o.hits + 1, t
                o.votes[d[4]] = o.votes.get(d[4], 0) + d[5]
                o.cls = max(sorted(o.votes), key=o.votes.get)
                if not o.id and (o.hits >= 3 or o.hits >= 2 and dt > 0.3):
                    o.id, self.next = self.next, self.next + 1
                    fresh.append(o)
            free = [o for k, o in enumerate(free) if k not in used]
        self.list += [Track(d, t, self.drift) for d in left.values() if d[5] >= conf]
        v = [o for o in self.list if o.last == t and o.hits > 2]
        if len(v) > 3:                                       # how the picture itself moves: new objects start with it
            self.drift = [sorted(o.v[a] for o in v)[len(v) // 2] for a in (0, 1)]
        keep = []
        for o in self.list:
            q, w = o.q, self.width
            left_picture = q and o.last < t and (q[0] > 1.02 * w or q[0] + q[2] < -0.02 * w or q[1] + q[3] < -0.02 * w)
            if left_picture or t - o.last > (max(1, 5 * dt) if o.id else dt * 1.5):
                if o.id:
                    closed.append(o)
                    self.done.append(o)
            else:
                keep.append(o)
        self.list = keep
        return [o for o in self.list if o.last == t], fresh, closed

    def close(self):
        gone = [o for o in self.list if o.id]
        self.done += gone
        self.list = []
        return gone

    def totals(self):
        out = {}
        for o in self.done + self.list:
            if o.id:
                out[self.names[o.cls]] = out.get(self.names[o.cls], 0) + 1
        return out


# ---------------------------------------------------------------- drawing

def color_for(ci):
    return tuple(int(c) for c in np.random.default_rng(ci * 7 + 3).integers(80, 256, 3))


def outlined(frame, text, x, y, size=0.5, col=(255, 255, 255), thick=1):
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size, (0, 0, 0), thick + 3)
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size, col, thick)


def draw_boxes(frame, objs, names):
    """objs: (x, y, w, h, class, confidence, id)"""
    for x, y, w, h, ci, conf, i in objs:
        x, y, w, h, col = int(x), int(y), int(w), int(h), color_for(ci)
        cv2.rectangle(frame, (x, y), (x + w, y + h), col, 2)
        text = f"{names[ci]} {i}" if i else f"{names[ci]} {conf:.2f}"
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        cv2.rectangle(frame, (x, max(0, y - th - 6)), (x + tw + 6, max(th + 6, y)), col, -1)
        cv2.putText(frame, text, (x + 3, max(th, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)


def draw_hud(frame, fps, ms, n, reason, totals):
    outlined(frame, f"{fps:4.1f} pictures/s, {ms:4.0f} ms a look, {n} objects", 10, frame.shape[0] - 12)
    for i, (k, v) in enumerate(sorted(totals.items(), key=lambda kv: -kv[1])[:8]):
        outlined(frame, f"{k}: {v}", 10, 22 + i * 20, 0.55)
    if reason:
        t = f"NO SIGNAL ({reason})"
        outlined(frame, t, (frame.shape[1] - cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)[0][0]) // 2, frame.shape[0] // 2, 1.0, (0, 0, 255), 2)


# ---------------------------------------------------------------- browser stream

class MjpegServer:
    """Serves the latest annotated frame as MJPEG plus a minimal viewer page.

    Each client gets a frame as soon as a new one is published (no fixed rate),
    which keeps the delay low for viewers such as the Meta Quest browser.
    """

    def __init__(self, port, quality=80, key=None):
        import access
        door = access.Door(access.make_key(key))
        self.cond = threading.Condition()
        self.jpeg = None
        self.seq = 0
        self.quality = quality
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if not door.enter(self):
                    return
                if self.path.startswith("/stream"):
                    self.send_response(200)
                    self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                    self.send_header("Cache-Control", "no-cache, no-store")
                    self.send_header("Pragma", "no-cache")
                    self.end_headers()
                    last = -1
                    try:
                        while True:
                            with outer.cond:
                                outer.cond.wait_for(lambda: outer.seq != last, timeout=2.0)
                                img, last = outer.jpeg, outer.seq
                            if img:
                                self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                                 + str(len(img)).encode() + b"\r\n\r\n" + img + b"\r\n")
                                self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                        pass
                    return
                body = (b"<!doctype html><meta name='viewport' content='width=device-width,initial-scale=1'>"
                        b"<title>FPV detection</title>"
                        b"<body style='margin:0;background:#000'>"
                        b"<img src='/stream' alt='FPV detection stream' "
                        b"style='width:100vw;height:100vh;object-fit:contain'></body>")
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        self.httpd = ThreadingHTTPServer(("0.0.0.0", port), Handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        import rtmp_server
        for ip in rtmp_server.local_ips():
            print(f"Picture with boxes for phone, PC or Meta Quest: http://{ip}:{port}/?key={door.key}")

    def publish(self, frame):
        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, self.quality])
        if ok:
            with self.cond:
                self.jpeg = buf.tobytes()
                self.seq += 1
                self.cond.notify_all()

    def stop(self):
        self.httpd.shutdown()



# ---------------------------------------------------------------- main

def youtube(url):
    try:
        import yt_dlp
    except ImportError:
        sys.exit('YouTube links need: pip install yt-dlp')
    with yt_dlp.YoutubeDL({'format': 'best[ext=mp4]/best', 'quiet': True}) as y:
        return y.extract_info(url, download=False)['url']


def find_model(name):
    f = next((p for p in (Path(name), HERE / 'models' / name, HERE / name, HERE.parent / 'models' / name) if p.is_file()), None)
    if f is None:
        sys.exit(f'{name} is missing. Get it once: python {Path(__file__).with_name("get_models.py")}{" visdrone" if "visdrone" in name else ""}')
    return str(f)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group()
    src.add_argument('--device', type=int, help='number of the USB receiver or webcam (default 1)')
    src.add_argument('--source', help='video, photo, folder number of a camera, rtmp:// rtsp:// udp:// address or YouTube link')
    src.add_argument('--dji', nargs='?', const=1935, type=int, metavar='PORT', help='take the stream of DJI Fly (starts the RTMP server of tools/rtmp_server.py)')
    ap.add_argument('--list-devices', action='store_true', help='show the cameras and stop')
    ap.add_argument('--backend', choices=list(BACKENDS), default=default_backend(), help='how to open the camera')
    ap.add_argument('--width', type=int, default=0, help='ask the camera for this size, e.g. 720')
    ap.add_argument('--height', type=int, default=0, help='e.g. 480 (NTSC) or 576 (PAL)')
    ap.add_argument('--model', choices=list(MODELS), default='coco', help='coco: everyday things from the side; visdrone: from above')
    ap.add_argument('--weights', help='any other YOLO file exported to ONNX by Ultralytics')
    ap.add_argument('--conf', type=float, default=0.35, help='sure enough from (0 to 1)')
    ap.add_argument('--classes', help='only these, e.g. person,car')
    ap.add_argument('--every', type=int, default=1, help='look only at every Nth picture (slow PC)')
    ap.add_argument('--threads', type=int, default=0, help='processor threads (default: half of the cores)')
    ap.add_argument('--no-signal-check', action='store_true', help='look for objects in snow too')
    ap.add_argument('--static-threshold', type=float, default=0.85, help='neighbouring points less alike than this count as snow (0 to 1)')
    ap.add_argument('--http', type=int, metavar='PORT', help='picture with boxes for browsers in the network')
    ap.add_argument('--key', help='with --http: your own key for the address, at least 8 characters (default: FPV_GS_KEY, or a new one at every start)')
    ap.add_argument('--http-quality', type=int, default=80, metavar='Q', help='JPEG quality, 30 to 95 (lower = less data)')
    ap.add_argument('--no-window', action='store_true')
    ap.add_argument('--count', action='store_true', help='for videos: no window, only the table at the end')
    ap.add_argument('--record', metavar='FILE', help='video with boxes (.mp4)')
    ap.add_argument('--record-raw', metavar='FILE', help='video without boxes (.mp4)')
    ap.add_argument('--events', metavar='FILE', help='one line (JSON) for every object that appears or leaves')
    ap.add_argument('--events-mode', choices=['tracks', 'all'], default='tracks', help='all: one line for every box in every look')
    ap.add_argument('--no-track', action='store_true', help='no numbers, no counting')
    ap.add_argument('--reconnect', type=float, default=2.0, help='seconds until the next try when a live source drops')
    ap.add_argument('--max-frames', type=int, default=0, help='stop after so many pictures')
    return ap.parse_args(argv)


def main(argv=None):
    a = parse_args(argv)
    if a.list_devices:
        list_devices(a.backend)
        return None
    model = YoloModel(a.weights or find_model(MODELS[a.model]), threads=a.threads)
    names = model.names or sys.exit('This model file carries no class names: export it with Ultralytics')
    print(f'{len(names)} kinds of objects, {model.size} points, on {model.provider.replace("ExecutionProvider", "")}')
    allowed = None
    if a.classes:
        want = [c.strip() for c in a.classes.split(',') if c.strip()]
        unknown = [n for n in want if n not in names]
        if unknown:
            sys.exit(f"{', '.join(unknown)}: not known. This model knows {', '.join(names)}")
        allowed = {names.index(n) for n in want}

    source = a.source if a.source else a.device if a.device is not None else 1
    if isinstance(source, str) and source.isdigit():
        source = int(source)
    if isinstance(source, str) and source.lower().endswith(IMAGES) and os.path.exists(source):      # a photo
        img = cv2.imdecode(np.fromfile(source, np.uint8), cv2.IMREAD_COLOR)
        dets = model.detect(img, a.conf, allowed)
        draw_boxes(img, [(*d, 0) for d in dets], names)
        out = Path(a.record) if a.record else Path(source).with_name(Path(source).stem + '-objects.jpg')
        cv2.imencode(out.suffix or '.jpg', img)[1].tofile(str(out))
        total = {}
        for d in dets:
            total[names[d[4]]] = total.get(names[d[4]], 0) + 1
        print(', '.join(f'{v} {k}' for k, v in sorted(total.items(), key=lambda kv: -kv[1])) or 'nothing found')
        print(f'picture with boxes: {out}')
        return total
    relay = None
    if a.dji:
        import rtmp_server
        relay = rtmp_server.RtmpServer(a.dji)
        print('In DJI Fly: Transmission > Live Streaming Platforms > RTMP, address ' + ' or '.join(relay.info()['addresses']))
        source = f'rtmp://127.0.0.1:{a.dji}/live'
    link = isinstance(source, str) and 'youtu' in source
    if link:
        source = youtube(source)
    is_file = isinstance(source, str) and (os.path.exists(source) or link)

    def opened():
        if relay is not None and not relay.info()['live']:     # nothing to open before the drone sends
            return None
        return open_capture(source, a.backend, a.width, a.height)
    reader = LatestFrameReader(opened, reconnect=0 if is_file else a.reconnect, sequential=is_file)
    analog = isinstance(source, int) and not a.no_signal_check
    server = MjpegServer(a.http, max(30, min(95, a.http_quality)), a.key) if a.http else None
    show = not a.no_window and not a.count and (not sys.platform.startswith('linux') or bool(os.environ.get('DISPLAY')))
    events = open(a.events, 'a') if a.events else None
    tracker = None if a.no_track else Tracker(names)
    rate = reader.fps if is_file and reader.fps else 30
    writers, most = {}, {}

    def write(path, frame):
        if path not in writers:
            writers[path] = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*'mp4v'), rate, (frame.shape[1], frame.shape[0]))
        writers[path].write(frame)

    def log(kind, o, t):
        if events and a.events_mode == 'tracks':
            events.write(json.dumps({'ts': time.strftime('%Y-%m-%dT%H:%M:%S'), 't': round(t, 2), 'event': kind, 'id': o.id, 'class': names[o.cls], 'seconds': round(o.last - o.first, 2),
                                     'best_conf': round(float(o.best), 3), 'bbox': [int(v) for v in o.b]}) + '\n')

    last, n, objs, reason, fps, ms, t0, before = 0, 0, [], '', 0.0, 0.0, time.time(), time.time()
    try:
        while reader.alive or reader.seq > last:
            seq, frame = reader.latest()
            if frame is None or seq == last:
                if not reader.alive and seq == last:
                    break
                time.sleep(0.002)
                continue
            last, n = seq, n + 1
            t = n / rate if is_file else time.time() - t0
            if a.record_raw:
                write(a.record_raw, frame)
            reason = signal_quality(frame, a.static_threshold)[1] if analog else ''
            if reason:
                objs = []
            elif n % max(1, a.every) == 0 or n == 1:
                w = time.perf_counter()
                dets = model.detect(frame, a.conf * 0.5 if tracker else a.conf, allowed)
                w = (time.perf_counter() - w) * 1000
                ms = 0.8 * ms + 0.2 * w if ms else w
                if events and a.events_mode == 'all':
                    for d in dets:
                        if d[5] >= a.conf:
                            events.write(json.dumps({'ts': time.strftime('%Y-%m-%dT%H:%M:%S'), 't': round(t, 2), 'frame': n, 'class': names[d[4]], 'conf': round(d[5], 3), 'bbox': [int(v) for v in d[:4]]}) + '\n')
                if tracker:
                    tracker.width = frame.shape[1]
                    seen, fresh, gone = tracker.update(dets, t, a.conf)
                    for o in fresh:
                        log('appear', o, t)
                    for o in gone:
                        log('leave', o, t)
                    objs = [(*o.b, o.cls, o.p, o.id) for o in seen if o.id or o.p >= a.conf]
                else:
                    objs = [(*d, 0) for d in dets]
                now = {}
                for o in objs:
                    now[names[o[4]]] = now.get(names[o[4]], 0) + 1
                for k, v in now.items():
                    most[k] = max(most.get(k, 0), v)
            e, before = time.time() - before, time.time()
            fps = 0.9 * fps + 0.1 / max(1e-6, e) if fps else 1 / max(1e-6, e)
            if a.record or server or show:
                draw_boxes(frame, objs, names)
                draw_hud(frame, fps, ms, len(objs), reason, tracker.totals() if tracker else {})
            if a.record:
                write(a.record, frame)
            if server:
                server.publish(frame)
            if show:
                cv2.imshow('Object detection (q = quit)', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            elif is_file and n % 50 == 0:
                print(f'\r{t:.0f} s of video done, {fps:.0f} pictures/s', end='', flush=True)
            if a.max_frames and n >= a.max_frames:
                break
    except KeyboardInterrupt:
        pass
    finally:
        reader.stop()
        for w in writers.values():
            w.release()
        if tracker:
            for o in tracker.close():
                log('leave', o, o.last)
        if events:
            events.close()
        if server:
            server.stop()
        if relay:
            relay.stop()
        if show:
            cv2.destroyAllWindows()
    total = tracker.totals() if tracker else {}
    print(f'\n{n} pictures')
    if total:
        print(f'{"":20}{"counted":>9}{"most at once":>14}')
        for k, v in sorted(total.items(), key=lambda kv: -kv[1]):
            print(f'{k:20}{v:9}{most.get(k, 0):14}')
    return total


if __name__ == '__main__':
    main()
