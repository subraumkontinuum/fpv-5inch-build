"""FPV camera that renders only a gate mask (64 x 48), like the input of the tAInyPilot policy.

The real mask comes from the colour detection in the ground station (or a trained gate segmenter);
here it is drawn from the gate geometry, with the errors a real mask has: missing pieces, specks,
thick or thin lines, a fisheye or a game (pinhole) lens, a camera tilt that is not quite known.
"""
import numpy as np

W, H = 64, 48


class Camera:
    def __init__(self, tilt=20.0, fov=150.0, fisheye=True, pole=0.012):
        self.tilt, self.fov, self.fisheye, self.pole = tilt, fov, fisheye, pole

    @staticmethod
    def randomised(rng):
        fish = rng.random() < 0.7
        return Camera(tilt=rng.uniform(5, 30), fov=rng.uniform(130, 170) if fish else rng.uniform(100, 130), fisheye=fish,
                      pole=rng.uniform(0.008, 0.02))

    def basis(self, state):
        """camera axes in the world: forward, right, up (tilted up by `tilt`, follows pitch and roll)"""
        f, r = state.forward(), state.right()
        up = np.array([0, 0, 1.0])
        # body: pitch (nose down +) about right axis, roll (right down +) about forward axis
        pt, rl, tl = np.radians(state.pitch), np.radians(state.roll), np.radians(self.tilt)
        bf = f * np.cos(pt) - up * np.sin(pt)
        bu = up * np.cos(pt) + f * np.sin(pt)
        br = r * np.cos(rl) - bu * np.sin(rl)
        bu = bu * np.cos(rl) + r * np.sin(rl)
        cf = bf * np.cos(tl) + bu * np.sin(tl)          # camera tilted up
        cu = bu * np.cos(tl) - bf * np.sin(tl)
        return cf, br, cu

    def project(self, pts, state):
        """world points (N x 3) -> pixel x, y and depth; NaN behind the camera / outside the lens"""
        cf, cr, cu = self.basis(state)
        d = pts - state.pos
        z, x, y = d @ cf, d @ cr, d @ cu
        half = np.radians(self.fov / 2)
        with np.errstate(invalid='ignore', divide='ignore'):
            if self.fisheye:                               # equidistant fisheye: radius ~ angle from the axis
                ang = np.arctan2(np.hypot(x, y), z)
                rr = ang / half * (W / 2)
                az = np.arctan2(y, x)
                u, v = W / 2 + rr * np.cos(az), H / 2 - rr * np.sin(az)
                ok = ang < half * 1.05
            else:
                fpx = (W / 2) / np.tan(half)
                u, v = W / 2 + fpx * x / z, H / 2 - fpx * y / z
                ok = z > 0.05
        u, v = np.where(ok, u, np.nan), np.where(ok, v, np.nan)
        return u, v, np.linalg.norm(d, axis=1)

    def render(self, gates, state, rng=None, noise=True, samples=48):
        m = np.zeros((H, W), np.uint8)
        segs = [e for g in gates for e in g.edges()]
        if not segs:
            return m
        t = np.linspace(0, 1, samples)[:, None]
        pts = np.concatenate([a + (b - a) * t for a, b in segs])
        u, v, dist = self.project(pts, state)
        okp = ~np.isnan(u)
        u, v, dist = u[okp], v[okp], dist[okp]
        fpx = (W / 2) / np.radians(self.fov / 2)            # px per rad (fisheye)
        rad = np.clip(self.pole / np.maximum(dist, 0.05) * fpx, 0.5, 4)
        for du in (-2, -1, 0, 1, 2):
            for dv in (-2, -1, 0, 1, 2):
                sel = du * du + dv * dv <= rad * rad + 0.5
                iu, iv = np.round(u[sel] + du).astype(int), np.round(v[sel] + dv).astype(int)
                k = (iu >= 0) & (iu < W) & (iv >= 0) & (iv < H)
                m[iv[k], iu[k]] = 255
        if noise and rng is not None:
            if rng.random() < 0.7:                          # missing pieces
                m[rng.random((H, W)) < rng.uniform(0, 0.25)] = 0
            for _ in range(rng.poisson(1.5)):               # specks of the same colour elsewhere
                cx, cy, r = rng.integers(0, W), rng.integers(0, H), rng.integers(0, 3)
                m[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1] = 255
            if rng.random() < 0.05:                         # a lost frame
                m[:] = 0
        return m
