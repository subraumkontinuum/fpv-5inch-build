"""Saves pictures of the game together with where the quad was, so the gate eye (ai/gate_eye.py) can learn from them.

Switched on in the page (AI panel, fine tuning: "save pictures for training"). Liftoff tells place and attitude many times a second, the
page sends about four pictures a second. Both get the time of this PC; how late the pictures are, the trainer finds out by itself.
Result: gate-pictures/<date>/ with 00001.jpg ..., pictures.csv and poses.csv. Nothing leaves the PC.
"""
import base64
import collections
import csv
import math
import threading
import time
from pathlib import Path

MOST = 4000                                                      # pictures per session, about 100 MB


class Pictures:
    def __init__(self, folder='gate-pictures', clock=time.perf_counter):
        self.folder, self.clock, self.lock = Path(folder), clock, threading.Lock()
        self.dir = self.poses = self.pics = self.kept = None
        self.n, self.last, self.recent = 0, -9e9, collections.deque(maxlen=120)

    def pose(self, ts, pos, yaw, pitch, roll):
        """every telemetry packet; kept only around pictures"""
        t = self.clock()
        row = [f'{t:.4f}', f'{ts:.4f}', *(f'{v:.4f}' for v in pos), f'{yaw:.3f}', f'{pitch:.3f}', f'{roll:.3f}']
        with self.lock:
            self.now = (*pos, yaw, pitch, roll)
            if self.poses and t - self.last < 2:
                self.poses.writerow(row)
            else:
                self.recent.append(row)

    def picture(self, body):
        """from the page: {jpg: base64, age: ms since the picture was taken, tilt, fov, track}"""
        t = self.clock() - float(body.get('age') or 0) / 1000
        with self.lock:
            if not self.recent and not self.poses:
                return {'ok': False, 'error': 'no position from Liftoff yet'}
            if self.dir is None or t - self.last > 60 or self.n >= MOST:                  # a new session
                self._open()
            self.last = self.clock()
            for row in self.recent:
                self.poses.writerow(row)
            self.recent.clear()
            p = self.now
            if self.kept and math.dist(p[:3], self.kept[:3]) < 0.15 and all(abs((a - b + 180) % 360 - 180) < 3 for a, b in zip(p[3:], self.kept[3:])):
                return {'ok': True, 'n': self.n, 'folder': str(self.dir), 'same': True}      # standing still: one picture is enough
            data = base64.b64decode(body['jpg'])
            if data[:2] != b'\xff\xd8':
                raise ValueError('not a JPEG picture')
            self.kept, self.n = p, self.n + 1
            name = f'{self.n:05d}.jpg'
            (self.dir / name).write_bytes(data)
            self.pics.writerow([name, f'{t:.4f}', float(body.get('tilt') or 0), float(body.get('fov') or 120), body.get('track') or ''])
            for f in self.files:
                f.flush()
            return {'ok': True, 'n': self.n, 'folder': str(self.dir)}

    def _open(self):
        for f in getattr(self, 'files', []):
            f.close()
        self.dir, self.n, self.kept = self.folder / time.strftime('%Y%m%d-%H%M%S'), 0, None
        self.dir.mkdir(parents=True, exist_ok=True)
        self.files = [open(self.dir / f, 'a', newline='') for f in ('poses.csv', 'pictures.csv')]
        self.poses, self.pics = (csv.writer(f) for f in self.files)
        self.poses.writerow('t ts x y z yaw pitch roll'.split())
        self.pics.writerow('file t tilt fov track'.split())
