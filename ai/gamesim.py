"""The built-in simulator of the ground station page, for training: thousands of quads at once, in torch (CPU or CUDA).

Same courses, gates, flight model, camera and limits as tools/live_telemetry.html (script gs-game), so a policy trained here flies there.
World as in the page: x east, y up, z north; yaw 0 = north, clockwise. Body axes R (right), U (up), F (forward).

Observation: masks (N, 3, 48, 64) uint8, the last three pictures reduced to "gate colour or not", and vec (N, 18):
  previous sticks (4), next gate modulo 8 as one-hot (8), telemetry (6): pitch, roll, climb, speed ahead, speed sideways, height.
Angle mode: roll and pitch sticks are tilt angles. Acro (mode='acro'): they are turn rates and nothing levels by itself.
With LATE = True (learn.py --late) picture and sticks arrive late, 0 to 100 and 0 to 130 ms, different in every flight, and vec has 38 numbers:
the 18 above and the five sticks before the last one (20). From those the network can work out where the quad is by now.
Action -1..1 (4): roll, pitch, throttle, yaw. Roll, pitch and yaw count 30 % (the page's limit for the AI), throttle fully.
"""
import copy
import math
import torch

IN, OUT, DEEP = 1.1, 1.45, 0.12
W, H = 64, 48
HZ, SUB = 30, 4
LATE, BACK, FILM = False, 8, 6                                     # late picture and sticks; how many sticks and pictures are kept
CAP = 0.3
TELE = torch.tensor([1 / 45, 1 / 45, 1 / 3, 1 / 8, 1 / 4, 1 / 5])
D2R = math.pi / 180
# Measured in the blackbox logs of the real quads (docs/43-ai-technology.md#the-flight-model): thrust in weights at full throttle and 4 V per cell without sag, exponent, idle share,
# volts per cell lost in a hover (grows with thrust^1.5), seconds the motors need to speed up and to slow down. Not measured: climbing speed at which the props of a hover pull no more
# (from their pitch; few samples of the Velox agree), drag, drag at speed, radius. Last: resting volts per cell (changes from flight to flight)
CRAFT = {'velox': (19.3, 2.04, 0.08, 0.05, 0.024, 0.016, 20.0, 0.25, 0.05, 0.16, 4.0), 'meteor': (11.3, 1.82, 0.085, 0.076, 0.04, 0.037, 10.0, 0.5, 0.06, 0.06, 4.0)}
NPAR = 11
MAXG, SEE = 12, 7                                                  # gates per course; the camera draws the nearest ones


def loop(n, f):
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi
        p, q = f(a), f(a + 0.01)
        out.append((*p, math.atan2(q[0] - p[0], q[2] - p[2])))
    return out


def _race(a):
    r = 30 + 6 * math.cos(2 * a) + 3 * math.sin(3 * a)
    return (36 - r * math.cos(a), 2.6 + 0.9 * math.sin(2 * a), 1.1 * r * math.sin(a))


COURSES = {
    'straight': (False, [(0, 2.2, z, 0) for z in (10, 21, 32, 43)]),
    'slalom': (False, [(1.8 if i % 2 == 0 else -1.8, 2.2, 10 + 11 * i, 0) for i in range(5)]),
    'hills': (False, [(0, y, 10 + 12 * i, 0) for i, y in enumerate((2.2, 3.8, 2.2, 4, 2.2))]),
    'oval': (True, loop(8, lambda a: (18 - 18 * math.cos(a), 2.2, 24 * math.sin(a)))),
    'race': (True, loop(12, _race)),
}
NAMES = list(COURSES)
FULL = {k: len(v[1]) for k, v in COURSES.items()}                             # gates for full marks


def spin(par, T, u, h):
    """thrust in weights after h seconds with throttle u (0 to 1): the battery sags under the load, the motors need time"""
    full, ex, idle, sag, up, down = par[:, :6].unbind(1); V = (par[:, 10] - sag * T.clamp_min(0) ** 1.5).clamp_min(2.4)
    want = full * (V / 4) ** 2 * (idle + (1 - idle) * u.clamp(0.02, 1)) ** ex; return T + (want - T) * (h / torch.where(want > T, up, down)).clamp_max(1)


def pull(par, T, climb):
    """what is left of the thrust when the quad already moves along its own axis"""
    return T * (1 - climb / (par[:, 6] * T.clamp_min(0.05).sqrt())).clamp(0, 1)


def throttle(par, T):
    """the throttle (0 to 1) for a thrust in weights"""
    full, ex, idle, sag = par[:, :4].unbind(1); T = T.clamp(0, 6); V = (par[:, 10] - sag * T ** 1.5).clamp_min(2.4)
    return (((T / (full * (V / 4) ** 2)) ** (1 / ex) - idle) / (1 - idle)).clamp(0, 1)


def hover(par):
    return throttle(par, torch.ones_like(par[:, 0]))


def brief(par):
    """the quad in six numbers, for the critic: thrust at full throttle, hover throttle, drag, drag at speed, radius, motor lag"""
    T = torch.full_like(par[:, 0], 3.0)
    for _ in range(12):
        T = 0.5 * (T + par[:, 0] * ((par[:, 10] - par[:, 3] * T ** 1.5).clamp_min(2.4) / 4) ** 2)
    return torch.stack([T, hover(par), par[:, 7], par[:, 8], par[:, 9], par[:, 4]], 1)


def spread(rand, k):
    """no two quads are alike: factors for training, wider where nothing was measured"""
    lo = [0.72, 0.96, 0.8, 0.6, 0.7, 0.7, 0.7, 0.8, 0.8, 0.9, 0.89]; hi = [1.3, 1.04, 1.2, 1.5, 1.6, 1.8, 1.6, 1.25, 1.25, 1.14, 1.08]
    return torch.stack([rand(k, lo=a, hi=b) for a, b in zip(lo, hi)], 1)


def unit(v):
    return v / v.norm(dim=-1, keepdim=True).clamp_min(1e-6)


def dot(a, b):
    return (a * b).sum(-1)


class Sim:
    def __init__(self, n, device='cpu', randomise=True, course=None, craft=None, seed=0, seconds=40, noise=True, mode='angle'):
        self.acro = mode == 'acro'
        self.n, self.dev, self.randomise, self.course, self.craft, self.noise = n, torch.device(device), randomise, course, craft, noise
        self.g = torch.Generator(self.dev).manual_seed(seed)
        self.maxt = seconds * HZ
        z = lambda *s: torch.zeros(n, *s, device=self.dev)
        self.pos, self.vel, self.R, self.U, self.F, self.w, self.T = z(3), z(3), z(3), z(3), z(3), z(3), z()
        self.gates, self.cnt, self.isloop = z(MAXG, 4), z().long(), z().bool()
        self.next, self.passed, self.t, self.prev, self.out = z().long(), z().long(), z().long(), z(4), z(4)
        self.par, self.kind, self.delay, self.queue = z(NPAR), z().long(), z().long(), z(BACK, 4); self.plate = z().long()
        self.thing, self.tsize = z(2, 3), z(2, 2)                              # things of the gate colour that are no gates: the barn, and in training a random one
        self.tilt, self.fov, self.film, self.lapt = z(), z(), torch.zeros(n, FILM, H, W, dtype=torch.uint8, device=self.dev), z()
        base = torch.zeros(len(NAMES), MAXG, 4, device=self.dev); cnt = []
        for i, k in enumerate(NAMES):
            g = torch.tensor(COURSES[k][1], dtype=torch.float32, device=self.dev); base[i, :len(g)] = g; cnt.append(len(g))
        self.base, self.bcnt = base, torch.tensor(cnt, device=self.dev)
        self.bloop = torch.tensor([COURSES[k][0] for k in NAMES], device=self.dev)
        yy, xx = torch.meshgrid(torch.arange(H, device=self.dev), torch.arange(W, device=self.dev), indexing='ij')
        self.pix = torch.stack([torch.ones(H * W, device=self.dev), ((xx + 0.5) / W * 2 - 1).float().reshape(-1), (1 - (yy + 0.5) / H * 2).float().reshape(-1)], 1)
        self.idx, self.up3 = torch.arange(MAXG, device=self.dev), torch.tensor([0, 0.03, 0], device=self.dev)
        self.fixed = None if course is None else torch.tensor([NAMES.index(c) for c in ([course] * n if isinstance(course, str) else course)], device=self.dev)
        self.reset(torch.ones(n, dtype=torch.bool, device=self.dev))

    def rand(self, *s, lo=0.0, hi=1.0):
        return torch.rand(*s, generator=self.g, device=self.dev) * (hi - lo) + lo

    def randint(self, lo, hi, *s):
        return torch.randint(lo, hi, s, generator=self.g, device=self.dev)

    def reset(self, m):
        k = int(m.sum())
        if not k:
            return
        rnd = self.randomise
        kind = self.randint(0, len(NAMES), k) if self.course is None else self.fixed[m]
        g = self.base[kind].clone(); c = self.bcnt[kind]
        if rnd:                                                       # half the time a changed course: mirrored, stretched, gates moved and turned
            ch = (self.rand(k) < 0.5).float()[:, None]
            mir = torch.where(self.rand(k) < 0.5, -1.0, 1.0)[:, None] * ch + (1 - ch)
            sc = self.rand(k, 1, lo=0.85, hi=1.25) * ch + (1 - ch)
            g[..., 0] = g[..., 0] * mir * sc + ch * self.rand(k, MAXG, lo=-1, hi=1)
            g[..., 2] = g[..., 2] * sc + ch * self.rand(k, MAXG, lo=-1, hi=1)
            g[..., 1] = (g[..., 1] + ch * self.rand(k, MAXG, lo=-0.6, hi=0.8)).clamp_min(1.7)
            g[..., 3] = g[..., 3] * mir + ch * self.rand(k, MAXG, lo=-0.25, hi=0.25)
        self.kind[m], self.gates[m], self.cnt[m], self.isloop[m] = kind, g, c, self.bloop[kind]
        cr = torch.tensor([CRAFT[self.craft] if self.craft else CRAFT['velox'], CRAFT[self.craft] if self.craft else CRAFT['meteor']], device=self.dev)[(self.rand(k) < 0.35).long()]
        if rnd:
            cr = cr * spread(self.rand, k)
        self.par[m] = cr
        n_ = (self.idx[None] < c[:, None]).float()[..., None]; mid_ = (g[..., [0, 2]] * n_).sum(1) / c[:, None]; th, ts = torch.zeros(k, 2, 3, device=self.dev), torch.zeros(k, 2, 2, device=self.dev)
        th[:, 0, 0], th[:, 0, 1], th[:, 0, 2] = mid_[:, 0] + 60, 3.2, mid_[:, 1] + 40; ts[:, 0, 0], ts[:, 0, 1] = 7.5, 3.2
        if rnd:                                                       # anywhere around the course, a few metres off the gates, a ball or a house
            for q, p_, big in ((0, 0.35, 7), (1, 0.4, 2)):
                j = (self.rand(k) * c).long(); at = g[torch.arange(k, device=self.dev), j, :3]; a = self.rand(k, hi=2 * math.pi); d = self.rand(k, lo=4 + big, hi=35); on = (self.rand(k) < p_)[:, None]; w = self.rand(k, 2, lo=0.2, hi=big)
                new = torch.stack([at[:, 0] + d * a.sin(), w[:, 1] + self.rand(k, hi=1.5), at[:, 2] + d * a.cos()], 1); th[:, q] = torch.where(on, new, th[:, q]); ts[:, q] = torch.where(on, w, ts[:, q])
            ts[:, 0] *= (self.rand(k) < 0.8).float()[:, None]
        self.thing[m], self.tsize[m] = th, ts
        self.tilt[m] = (20 + (self.rand(k, lo=-4, hi=4) if rnd else 0)) * D2R
        self.fov[m] = (120 + (self.rand(k, lo=-5, hi=5) if rnd else 0)) * D2R
        self.delay[m] = self.randint(0 if LATE else 1, 5 if LATE else 3, k) if rnd else torch.ones(k, dtype=torch.long, device=self.dev)
        self.plate[m] = self.randint(0, 4, k) if rnd and LATE else torch.zeros(k, dtype=torch.long, device=self.dev)                  # age of the picture
        # start on the ground 8 m before the first gate, or (training) flying somewhere between two gates
        i = torch.zeros(k, dtype=torch.long, device=self.dev); ar = torch.arange(k, device=self.dev); mid = torch.zeros(k, dtype=torch.bool, device=self.dev)
        g0 = g[:, 0]; yaw = g0[:, 3]; pos = torch.stack([g0[:, 0] - 8 * yaw.sin(), torch.full_like(yaw, 0.08), g0[:, 2] - 8 * yaw.cos()], 1)
        straight = ~self.bloop[kind]; pos[:, 0] = torch.where(straight, torch.zeros_like(yaw), pos[:, 0])
        vel = torch.zeros(k, 3, device=self.dev)
        if rnd:
            mid = self.rand(k) < 0.7; j = (self.rand(k) * c).long(); prv = torch.where(j > 0, j - 1, torch.where(self.bloop[kind], c - 1, j)); a, b = g[ar, prv], g[ar, j]
            a = torch.where((prv == j)[:, None], torch.stack([b[:, 0] - 8 * b[:, 3].sin(), b[:, 1], b[:, 2] - 8 * b[:, 3].cos(), b[:, 3]], 1), a)
            f = self.rand(k, 1, lo=0.05, hi=0.7); p = a[:, :3] + (b[:, :3] - a[:, :3]) * f + self.rand(k, 3, lo=-1.0, hi=1.0) * torch.tensor([1.0, 0.7, 1.0], device=self.dev); p[:, 1].clamp_(min=0.5)
            y = torch.atan2(b[:, 0] - p[:, 0], b[:, 2] - p[:, 2]) + self.rand(k, lo=-0.6, hi=0.6); sp = self.rand(k, lo=0, hi=8)
            i = torch.where(mid, j, i); pos = torch.where(mid[:, None], p, pos); yaw = torch.where(mid, y, yaw + self.rand(k, lo=-0.2, hi=0.2)); vel = torch.where(mid[:, None], torch.stack([y.sin() * sp, 0 * sp, y.cos() * sp], 1), vel)
        self.pos[m], self.vel[m], self.next[m] = pos, vel, i
        s, co, o = yaw.sin(), yaw.cos(), torch.zeros_like(yaw)
        self.F[m], self.R[m], self.U[m] = torch.stack([s, o, co], 1), torch.stack([co, o, -s], 1), torch.stack([o, o + 1, o], 1)
        if self.acro and rnd:                                         # nothing levels by itself: also start tilted
            t = (self.rand(k, 2, lo=-25, hi=25) * mid[:, None].float()) * D2R; R0, U0, F0 = self.R[m], self.U[m], self.F[m]
            F0 = unit(F0 + U0 * t[:, :1].tan()); U0 = torch.linalg.cross(F0, R0); R0, U0 = unit(R0 - U0 * t[:, 1:].tan()), unit(U0 + R0 * t[:, 1:].tan()); self.F[m], self.U[m], self.R[m] = F0, U0, R0
        self.w[m] = 0; self.T[m] = torch.where(mid, torch.ones_like(yaw), o)
        hov = torch.where(mid, hover(cr) * 2 - 1, torch.full_like(yaw, -1.0)); st = torch.stack([o, o, hov, o], 1)
        self.prev[m] = st; self.out[m] = st; self.queue[m] = st[:, None].expand(-1, BACK, -1)
        self.passed[m] = 0; self.t[m] = 0; self.lapt[m] = -1
        self.dist = self.gdist()
        r = self.render(); self.film[m] = r[m][:, None].expand(-1, FILM, -1, -1)

    def gate(self, k=0):
        i = self.next + k; i = torch.where(self.isloop, i % self.cnt, i.clamp_max(self.cnt - 1))
        return self.gates[torch.arange(self.n, device=self.dev), i]

    def gdist(self):
        return (self.pos - self.gate()[:, :3]).norm(dim=1)

    def render(self):
        """gate mask by casting one ray per pixel at every gate plane; bars get at least one pixel, like the page's reduction from 320 x 180"""
        ct, st = self.tilt.cos()[:, None], self.tilt.sin()[:, None]; k = (self.fov / 2).tan()[:, None]
        f, u, eye = self.F * ct + self.U * st, self.U * ct - self.F * st, self.pos + self.up3
        ok = self.idx[None] < self.cnt[:, None]; rel = self.gates[..., :3] - eye[:, None]; dist = rel.norm(dim=2) + 200 * ((rel * f[:, None]).sum(2) < -2) + 1e4 * ~ok
        ix = dist.topk(SEE, 1, largest=False)[1]; ok = ok.gather(1, ix); rel = rel.gather(1, ix[..., None].expand(-1, -1, 3)); yaw = self.gates[..., 3].gather(1, ix); s, c = yaw.sin(), yaw.cos()      # the nearest gates in front
        basis = torch.stack([f, self.R * k, u * k * (9 / 16)], 1)                                                  # a ray is basis[0] + nx basis[1] + ny basis[2]
        z = torch.zeros_like(s); axes = torch.stack([torch.stack([s, z, c], 2), torch.stack([c, z, -s], 2)], 1)      # gate normal and side, (N, 2, G, 3)
        den = self.pix @ (basis @ axes[:, 0].transpose(1, 2)); rs = self.pix @ (basis @ axes[:, 1].transpose(1, 2)); ru = self.pix @ basis[:, :, 1:2]       # (N, P, G)
        num, side = (rel * axes[:, 0]).sum(2)[:, None], (rel * axes[:, 1]).sum(2)[:, None]
        t = num / torch.where(den.abs() < 1e-4, 1e-4, den); m, e = torch.maximum((rs * t - side).abs(), (ru * t - rel[..., 1][:, None]).abs()), t * (k * 0.55 / W * 2)[..., None]
        hit = (t > 0.05) & (t < 60) & ((m - (IN + OUT) / 2).abs() < e + (OUT - IN) / 2) & ok[:, None]
        if self.noise:                                                # trees hide far gates now and then
            hit &= ~((t > 14) & (self.rand(self.n, 1, SEE) < 0.25))
        rel = self.thing - eye[:, None]; z = (rel * f[:, None]).sum(2); on = (z > 1) & (self.tsize[..., 0] > 0); z = z.clamp_min(1) * k                  # solid patches, always facing the camera
        cx, cy, sx, sy = (rel * self.R[:, None]).sum(2) / z, (rel * u[:, None]).sum(2) / z * 16 / 9, self.tsize[..., 0] / z, self.tsize[..., 1] / z * 16 / 9
        solid = ((self.pix[None, :, 1:2] - cx[:, None]).abs() < sx[:, None]) & ((self.pix[None, :, 2:3] - cy[:, None]).abs() < sy[:, None]) & on[:, None]
        out = (hit.any(-1) | solid.any(-1)).reshape(self.n, H, W)
        if self.noise:
            out &= self.rand(self.n, H, W) > 0.06 * (self.rand(self.n, 1, 1) < 0.5)
            out |= self.rand(self.n, H, W) < 0.004 * (self.rand(self.n, 1, 1) < 0.3)
        return out.to(torch.uint8) * 255

    def tele(self):
        yaw = torch.atan2(self.F[:, 0], self.F[:, 2]); s, c = yaw.sin(), yaw.cos()
        vf, vr = self.vel[:, 0] * s + self.vel[:, 2] * c, self.vel[:, 0] * c - self.vel[:, 2] * s
        return torch.stack([self.F[:, 1].clamp(-1, 1).asin() / D2R, torch.atan2(-self.R[:, 1], self.U[:, 1]) / D2R, self.vel[:, 1], vf, vr, (self.pos[:, 1] - 0.08).clamp_min(0)], 1)

    def obs(self):
        one = torch.nn.functional.one_hot(self.next % self.cnt % 8, 8).float()
        v = [self.out, one, (self.tele() * TELE.to(self.dev)).clamp(-3, 3)]
        return self.mask, torch.cat(v + ([self.queue[:, -6:-1].flatten(1)] if LATE else []), 1)

    @property
    def mask(self):
        """the three pictures the pilot sees: the newest one is as old as this flight's delay"""
        i = FILM - 3 - self.plate[:, None] + torch.arange(3, device=self.dev)[None]
        return self.film[torch.arange(self.n, device=self.dev)[:, None], i]

    def state(self):
        """what only the critic sees in training: where the next two gates really are"""
        yaw = torch.atan2(self.F[:, 0], self.F[:, 2]); s, c = yaw.sin(), yaw.cos(); out = [self.tele() * TELE.to(self.dev), self.out]
        for k in (0, 1):
            g = self.gate(k); d = g[:, :3] - self.pos; out += [torch.stack([d[:, 0] * c - d[:, 2] * s, d[:, 1], d[:, 0] * s + d[:, 2] * c], 1) / 10, torch.stack([(g[:, 3] - yaw).sin(), (g[:, 3] - yaw).cos()], 1)]
        return torch.cat(out + [brief(self.par)], 1)

    def turn(self, r, p, y):
        R, U, F = self.R, self.U, self.F; r, p, y = r[:, None], p[:, None], y[:, None]
        u1, f1 = U + R * r - F * p, unit(F + U * p + R * y); u1 = unit(u1 - f1 * dot(u1, f1)[:, None]); self.F, self.U = f1, u1
        self.R = torch.stack([u1[:, 1] * f1[:, 2] - u1[:, 2] * f1[:, 1], u1[:, 2] * f1[:, 0] - u1[:, 0] * f1[:, 2], u1[:, 0] * f1[:, 1] - u1[:, 1] * f1[:, 0]], 1)

    def step(self, action):
        a = action.clamp(-1, 1); want = a * torch.tensor([CAP, CAP, 1, CAP], device=self.dev)
        lim = torch.tensor([3 / HZ, 3 / HZ, 9, 3 / HZ], device=self.dev); last = self.out                       # the page changes the sticks by at most 300 % a second
        self.out = last + (want - last).clamp(-lim, lim)
        self.queue = torch.cat([self.queue[:, 1:], self.out[:, None]], 1); st = self.queue[torch.arange(self.n, device=self.dev), BACK - 1 - self.delay]
        k, q, rad = self.par[:, 7:10].unbind(1); h = 1 / HZ / SUB
        crash = torch.zeros(self.n, dtype=torch.bool, device=self.dev); gone = crash.clone(); got = crash.clone(); near = torch.zeros(self.n, device=self.dev)
        rate = st[:, 3] * (200 + 470 * st[:, 3] ** 2)
        rr = st[:, :2] * (200 + 470 * st[:, :2] ** 2)
        for _ in range(SUB):
            roll, pitch = torch.atan2(-self.R[:, 1], self.U[:, 1]) / D2R, self.F[:, 1].clamp(-1, 1).asin() / D2R
            wr, wp = (rr[:, 0], -rr[:, 1]) if self.acro else (((st[:, 0] * 55 - roll) * 9).clamp(-500, 500), ((-st[:, 1] * 55 - pitch) * 9).clamp(-500, 500))
            self.w = self.w + (torch.stack([wr, wp, rate], 1) - self.w) * min(1, h / 0.03); self.turn(self.w[:, 0] * D2R * h, self.w[:, 1] * D2R * h, self.w[:, 2] * D2R * h)
            self.T = spin(self.par, self.T, (st[:, 2] + 1) / 2, h)
            v = self.vel.norm(dim=1); old = self.pos; acc = self.U * 9.81 * pull(self.par, self.T, dot(self.vel, self.U))[:, None] - (k + q * v)[:, None] * self.vel; acc[:, 1] -= 9.81
            self.vel = self.vel + acc * h; self.pos = old + self.vel * h
            low = self.pos[:, 1] < 0.08; crash |= low & ((self.vel[:, 1] < -3.5) | (self.U[:, 1] < 0.5) | (self.vel[:, [0, 2]].norm(dim=1) > 6))
            self.pos[:, 1] = torch.where(low, torch.full_like(v, 0.08), self.pos[:, 1]); self.vel[:, 1] = torch.where(low, self.vel[:, 1].clamp_min(0), self.vel[:, 1]); fr = torch.where(low, math.exp(-6 * h), 1.0); self.vel[:, 0] *= fr; self.vel[:, 2] *= fr
            s, c = self.gates[..., 3].sin(), self.gates[..., 3].cos(); d = self.pos[:, None] - self.gates[..., :3]; w = d[..., 0] * s + d[..., 2] * c; uu = d[..., 0] * c - d[..., 2] * s; m = torch.maximum(uu.abs(), d[..., 1].abs())
            ok = torch.arange(MAXG, device=self.dev)[None] < self.cnt[:, None]; crash |= ((w.abs() < DEEP + rad[:, None]) & (m > IN - rad[:, None]) & (m < OUT + rad[:, None]) & ok).any(1)
            i = self.next[:, None]; wn, mn = w.gather(1, i)[:, 0], m.gather(1, i)[:, 0]; d0 = old - self.gate()[:, :3]; sn, cn = s.gather(1, i)[:, 0], c.gather(1, i)[:, 0]; w0 = d0[:, 0] * sn + d0[:, 2] * cn
            through = (w0 < 0) & (wn >= 0) & ~got & ~gone; good = through & (mn < IN) & ~crash; gone |= through & ~good; got |= good; near = torch.where(good, mn, near)
            nx = self.next + good.long(); self.end = good & ~self.isloop & (nx >= self.cnt) if _ == 0 else self.end | (good & ~self.isloop & (nx >= self.cnt)); self.next = torch.where(self.isloop, nx % self.cnt, nx.clamp_max(self.cnt - 1)); self.passed += good.long()
        d = self.gdist(); far = d > 45; prog = torch.where(got, torch.zeros_like(d), self.dist - d); self.dist = d; self.t += 1
        reward = prog + 3.0 * got - 10.0 * crash - 6.0 * (gone | far) - 0.03 - 0.04 * ((self.out - last)[:, [0, 1, 3]] ** 2).sum(1) * 10 - 0.5 * near * got
        done = crash | gone | far | self.end; trunc = self.t >= self.maxt; self.prev = a
        info = {'crash': crash, 'gone': gone | far, 'got': got, 'end': self.end, 'passed': self.passed.clone(), 't': self.t.clone(), 'kind': self.kind.clone()}
        m = self.render(); self.film = torch.cat([self.film[:, 1:], m[:, None]], 1); over = done | trunc; self.reset(over)
        return reward, done, over, info


def stick(rate):
    """stick for a turn rate in deg/s (the page: rate = v (200 + 470 v^2))"""
    v = rate / 200
    for _ in range(4):
        v = rate / (200 + 470 * v * v)
    return v


def soon(sim):
    """the same quads at the moment the next stick arrives: the sticks that are still on their way are flown first"""
    s = copy.copy(sim); s.pos, s.vel = sim.pos.clone(), sim.vel.clone(); k, q = s.par[:, 7:9].unbind(1); h = 1 / HZ / SUB; row = torch.arange(s.n, device=s.dev)
    for j in range(int(sim.delay.max())):
        on = j < sim.delay; st = sim.queue[row, (BACK - sim.delay + j).clamp_max(BACK - 1)]; old = [x.clone() for x in (s.R, s.U, s.F, s.w, s.T, s.pos, s.vel)]; rate, rr = st[:, 3] * (200 + 470 * st[:, 3] ** 2), st[:, :2] * (200 + 470 * st[:, :2] ** 2)
        for _ in range(SUB):
            roll, pitch = torch.atan2(-s.R[:, 1], s.U[:, 1]) / D2R, s.F[:, 1].clamp(-1, 1).asin() / D2R
            wr, wp = (rr[:, 0], -rr[:, 1]) if s.acro else (((st[:, 0] * 55 - roll) * 9).clamp(-500, 500), ((-st[:, 1] * 55 - pitch) * 9).clamp(-500, 500))
            s.w = s.w + (torch.stack([wr, wp, rate], 1) - s.w) * min(1, h / 0.03); s.turn(s.w[:, 0] * D2R * h, s.w[:, 1] * D2R * h, s.w[:, 2] * D2R * h)
            s.T = spin(s.par, s.T, (st[:, 2] + 1) / 2, h); acc = s.U * 9.81 * pull(s.par, s.T, dot(s.vel, s.U))[:, None] - (k + q * s.vel.norm(dim=1))[:, None] * s.vel; acc[:, 1] -= 9.81; s.vel = s.vel + acc * h; s.pos = s.pos + s.vel * h
        s.R, s.U, s.F, s.w, s.T, s.pos, s.vel = (torch.where(on.reshape(-1, *[1] * (x.dim() - 1)), x, o) for x, o in zip((s.R, s.U, s.F, s.w, s.T, s.pos, s.vel), old))
    return s


def teacher(sim, speed=5.0, look=0.35):
    """A pilot that knows where everything is; only used to give the network a start. Flies at the next gate, leans into the turn after it."""
    sim = soon(sim) if LATE else sim; g, g2 = sim.gate(), sim.gate(1); p = sim.pos; yaw = torch.atan2(sim.F[:, 0], sim.F[:, 2]); s, c = yaw.sin(), yaw.cos(); nrm = torch.stack([g[:, 3].sin(), 0 * yaw, g[:, 3].cos()], 1)
    rel = g[:, :3] - p; ahead = dot(rel, nrm); aim = g[:, :3] - nrm * (ahead * look).clamp(0, 4)[:, None]                  # come in along the gate's axis
    close = ahead < 1.2; aim = torch.where(close[:, None], g[:, :3] + nrm * 1.5, aim); d = aim - p; dist = d[:, [0, 2]].norm(dim=1).clamp_min(0.3)
    # nose: at the gate, shortly before it already towards the next one
    n = torch.where((ahead < 2.5)[:, None], g2[:, :3] - p, g[:, :3] - p); az = torch.atan2(n[:, 0] * c - n[:, 2] * s, n[:, 0] * s + n[:, 2] * c) / D2R
    turn = (torch.atan2((g2 - g)[:, 0], (g2 - g)[:, 2]) - g[:, 3]); turn = torch.atan2(turn.sin(), turn.cos()).abs()
    v = torch.as_tensor(speed, device=sim.dev) * (1 - 0.35 * turn.clamp(0, 1)) * (1 - az.abs() / 90).clamp(0.3, 1); vd = d[:, [0, 2]] / dist[:, None] * v[:, None]
    vf, vr = sim.vel[:, 0] * s + sim.vel[:, 2] * c, sim.vel[:, 0] * c - sim.vel[:, 2] * s; wf, wr = vd[:, 0] * s + vd[:, 1] * c, vd[:, 0] * c - vd[:, 1] * s
    k, q = sim.par[:, 7:9].unbind(1); dr = k + q * sim.vel.norm(dim=1)
    top = 28 if sim.acro else 55 * CAP                             # degrees it may tilt
    ele = ((3.0 * (wf - vf) + dr * wf) / 9.81).atan() / D2R / 55; ail = ((3.0 * (wr - vr) + dr * wr) / 9.81).atan() / D2R / 55; rud = 0.013 * az
    climb = (d[:, 1] / dist * v * 1.8).clamp(-2.5, 2.5); acc = (9.81 + 4 * (climb - sim.vel[:, 1])).clamp_min(0) / 9.81 / sim.U[:, 1].clamp_min(0.5); u = throttle(sim.par, acc)
    if sim.acro:                                                   # tilt wanted -> turn there
        roll, pitch = torch.atan2(-sim.R[:, 1], sim.U[:, 1]) / D2R, sim.F[:, 1].clamp(-1, 1).asin() / D2R
        ail, ele = stick((4.5 * ((ail * 55).clamp(-top, top) - roll)).clamp(-72, 72)), stick((4.5 * ((ele * 55).clamp(-top, top) + pitch)).clamp(-72, 72))
    return torch.stack([ail / CAP, ele / CAP, u * 2 - 1, rud / CAP], 1).clamp(-1, 1)


if __name__ == '__main__':                                       # how good is the teacher, how fast is the simulator?
    import sys, time
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 128; dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    for md, sp in (('angle', 4.0), ('angle', 6.0), ('angle', 8.0), ('acro', 4.0), ('acro', 6.0), ('acro', 8.0), ('acro', 9.5)):
        s = Sim(n, dev, seed=1, mode=md); t0 = time.time(); c = g = e = 0; steps = 240
        for _ in range(steps):
            r, done, over, i = s.step(teacher(s, sp)); c += int(i['crash'].sum()); g += int(i['got'].sum()); e += int(i['gone'].sum())
        print(f'{md} teacher {sp * 3.6:.0f} km/h: {g} gates, {c} crashes, {e} missed; {n * steps / (time.time() - t0):,.0f} steps/s on {dev}')
