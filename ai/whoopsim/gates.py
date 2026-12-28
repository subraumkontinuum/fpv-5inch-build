"""Gates and tracks. A gate is a square opening (centre, heading of passage, inner size);
it is drawn either as a square frame or as one face of a cube, like the tube cubes in the tAInyPilot videos."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Gate:
    centre: np.ndarray          # middle of the opening, metres
    heading: float              # direction of passage, rad (0 = +x)
    size: float = 0.6           # inner width and height, metres
    cube: bool = False          # draw the whole cube (12 edges); the opening is its front face

    def normal(self):
        return np.array([np.cos(self.heading), np.sin(self.heading), 0.0])

    def side(self):
        return np.array([-np.sin(self.heading), np.cos(self.heading), 0.0])

    def edges(self):
        """line segments (pairs of points) that the camera sees"""
        h, n, sd, up = self.size / 2, self.normal(), self.side(), np.array([0, 0, 1.0])
        c = self.centre
        def square(cc):
            p = [cc + sd * a * h + up * b * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            return [(p[i], p[(i + 1) % 4]) for i in range(4)]
        if not self.cube:
            return square(c)
        front, back = square(c), square(c + n * self.size)
        sides = [(a[0], b[0]) for a, b in zip(front, back)]
        return front + back + sides

    def passage(self, p0, p1):
        """+1 when the step p0 -> p1 went through the opening the right way, -1 the wrong way, 0 otherwise"""
        n = self.normal()
        d0, d1 = np.dot(p0 - self.centre, n), np.dot(p1 - self.centre, n)
        if (d0 < 0) == (d1 < 0):
            return 0
        t = d0 / (d0 - d1)
        hit = p0 + (p1 - p0) * t - self.centre
        inside = abs(np.dot(hit, self.side())) < self.size / 2 and abs(hit[2]) < self.size / 2
        return (1 if d0 < 0 else -1) if inside else 0


def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-9), 0, 1)
    return np.linalg.norm(p - (a + ab * t))


def make_track(kind, rng):
    """kinds: straight, slalom, oval, figure8, cube, random"""
    size = rng.uniform(0.5, 0.9)
    h = lambda: rng.uniform(0.5, 1.4)
    cube = rng.random() < 0.4
    gates = []
    if kind == 'straight':
        n = rng.integers(2, 5)
        for i in range(n):
            gates.append(Gate(np.array([2.5 + i * rng.uniform(2, 3.5), rng.uniform(-0.6, 0.6), h()]), rng.uniform(-0.3, 0.3), size, cube))
    elif kind == 'slalom':
        for i in range(5):
            gates.append(Gate(np.array([2.5 + i * 2.5, (1 if i % 2 else -1) * rng.uniform(0.6, 1.4), h()]), rng.uniform(-0.4, 0.4), size, cube))
    elif kind in ('oval', 'figure8'):
        r, n = rng.uniform(2.5, 4.5), int(rng.integers(4, 8))
        for i in range(n):
            a = 2 * np.pi * (i + 0.5) / n                  # half a step off: no gate on the crossing of the 8
            if kind == 'oval':
                p = np.array([r * np.sin(a) * 1.5, r - r * np.cos(a), h()]); hd = np.arctan2(r * np.sin(a), r * np.cos(a) * 1.5)
            else:
                p = np.array([r * np.sin(a), r * np.sin(a) * np.cos(a), h()])
                d = np.array([np.cos(a), np.cos(2 * a)]); hd = np.arctan2(d[1], d[0])
            gates.append(Gate(p + np.array([2.5, 0, 0]), hd, size, cube))
    elif kind == 'cube':
        # one cube, flown through on a loop: in through the front, around, in again (like the video)
        c = np.array([3.0, 0.0, rng.uniform(0.4, 0.8)])
        gates = [Gate(c, 0.0, size, True), Gate(c + np.array([size + 2.5, 0, 0]), np.pi, size, False)]
    else:  # random
        p, hd = np.array([0.0, 0, 1.0]), 0.0
        for i in range(int(rng.integers(3, 7))):
            hd += rng.uniform(-0.9, 0.9)
            p = p + np.array([np.cos(hd), np.sin(hd), 0]) * rng.uniform(2.2, 4.0)
            p[2] = h()
            gates.append(Gate(p.copy(), hd + rng.uniform(-0.3, 0.3), size, cube))
    return gates
