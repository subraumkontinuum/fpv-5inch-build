"""Counts gates in Liftoff by position: taken, touched, missed, lap times. For the ready-made tracks (site-tools/liftoff_tracks.py).

Liftoff sends where the quad is, and the gates of our tracks are known (liftoff_gates.json), so nobody has to watch and count.
Which track is flown and where its zero point lies shows by itself: all of them are tried at the same time and the one that fits
best counts. Used by live_telemetry.py --liftoff; the result is state['gates'].
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RADIUS = 0.12                                                    # half the size of a 5" quad, roughly


def load():
    for p in (HERE / 'liftoff_gates.json', HERE.parent / 'config/liftoff/liftoff_gates.json'):
        if p.exists():
            return json.loads(p.read_text(encoding='utf-8'))
    return None


class Track:
    """One track, seen with one idea of where the quad started (add: what to add to its position)."""

    def __init__(self, name, spec, size, frame):
        self.name, self.gates, self.loop, self.spawn, self.size, self.frame = name, spec['gates'], spec['loop'], spec['spawn'], size, frame
        self.taken = self.touched = self.missed = self.resets = 0
        self.laps = []
        self.start()

    def start(self):
        self.next, self.prev, self.t0, self.n, self.bad = 0, None, None, 0, False

    def feed(self, t, p, home):
        """returns a line of text when a lap or a run is over"""
        x, y, z = p if self.frame is None else (p[0] - home[0] + self.spawn[0], p[1] - home[1] + self.frame, p[2] - home[2] + self.spawn[1])
        gx, gz, yaw = self.gates[self.next]
        s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        now = ((x - gx) * s + (z - gz) * c, (x - gx) * c - (z - gz) * s, y - self.size['middle'])          # ahead of the gate, to its right, above its middle
        was, self.prev = self.prev, now
        if was is None or not was[0] < 0 <= now[0]:
            return None
        f = -was[0] / max(1e-6, now[0] - was[0])
        off = max(abs(was[1] + (now[1] - was[1]) * f), abs(was[2] + (now[2] - was[2]) * f))
        if off > 8:                                              # passes far away: not this gate at all
            return None
        good, frame = off < self.size['opening'] / 2 - RADIUS, off < self.size['outside'] / 2 + RADIUS
        self.taken += good
        self.touched += frame and not good
        self.missed += not frame
        self.bad |= not good
        i, last, text = self.next, len(self.gates) - 1, None
        if self.loop and i == 0 or not self.loop and i == last:
            if self.t0 is not None and self.n >= last - (not self.loop):
                lap = {'t': round(t - self.t0, 2), 'clean': not self.bad}
                self.laps.append(lap)
                text = f"{self.name}: {'lap' if self.loop else 'run'} {lap['t']:.1f} s, {'clean' if lap['clean'] else 'with a gate touched or missed'}"
        if i == 0:
            self.t0, self.n, self.bad = t, 0, not good
        else:
            self.n += 1
        self.next = 0 if i == last else i + 1
        self.prev = None
        return text

    def info(self):
        clean = [x['t'] for x in self.laps if x['clean']]
        return {'track': self.name, 'next': self.next + 1, 'of': len(self.gates), 'taken': self.taken, 'touched': self.touched, 'missed': self.missed, 'resets': self.resets,
                'laps': len(self.laps), 'clean': len(clean), 'last': self.laps[-1]['t'] if self.laps else None, 'best': min(clean) if clean else None}


class Counter:
    def __init__(self, data=None):
        d = data or load()
        # zero point of the positions: the track's own, or the start; the start pad stands on the ground or 1.6 m high
        self.all = [Track(n, s, d, f) for n, s in d['tracks'].items() for f in (None, 0.1, 1.616)] if d else []
        self.home = self.last = self.best = None

    def feed(self, t, p):
        """t: the game's clock, p: position from Liftoff. Returns text worth printing, or None."""
        text = None
        if self.home is None or self.last and (t < self.last[0] - 0.5 or math.dist(p, self.last[1]) > 5):       # new start or reset
            if self.best and self.best.n and self.best.t0 is not None:
                text = f'{self.best.name}: reset before gate {self.best.next + 1}'
            for k in self.all:
                k.resets += self.home is not None and k.t0 is not None
                k.start()
            self.home = list(p)
        self.last = (t, list(p))
        for k in self.all:
            line = k.feed(t, p, self.home)
            if line and k is self.best:
                text = line
        b = max(self.all, key=lambda k: k.taken - 2 * k.missed - k.touched, default=None)
        if b and b.taken and (self.best is None or b.taken - 2 * b.missed - b.touched > self.best.taken - 2 * self.best.missed - self.best.touched):
            self.best = b
        return text

    def info(self):
        return self.best.info() if self.best else None
