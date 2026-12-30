"""The cube level of the built-in simulator, for training: Saqoosha's (tAInyPilot) tube cube, indoors, with the Meteor75.

61 cm between the pipe centres, lower bars 57 cm above the floor (his numbers). Pipe and joint thickness are assumed: 22 mm pipes, 6 cm joints.
Flight model, camera and telemetry come from gamesim.py. What is different: thin pipes instead of frames, tight turns, so the AI gets the full sticks
(simulator only), and instead of the number of the next gate it gets "pace notes", like a rally driver:
  vec[4] the next side leads into the cube (1) or out (0), vec[5] how far it still has to turn until then / 270 deg (right = plus),
  vec[6] the turn after that / 270 deg, vec[7] seconds since the last side / 2.
Where it is relative to the cube it has to see for itself.
"""
import math
import torch

import gamesim as G
from gamesim import D2R, H, HZ, SUB, TELE, W, stick

EDGE, LOW, PIPE, JOINT, FAST = 0.61, 0.57, 0.011, 0.03, 10.0             # FAST: stick change per second, 1 = full travel
A, MID = EDGE / 2, LOW + EDGE / 2
CAP = 1.0
FACE = {'S': (0, -A, 0), 'N': (0, A, 0), 'E': (A, 0, 0), 'W': (-A, 0, 0)}     # x, z
# a route: the sides in flying order (side, heading in degrees when passing), the turn to the next one (right = plus), and the line the teacher flies
ROUTES = {
    'cube-spin': ([('S', 0), ('E', 90)], [90, 270], None),
    'cube-weave': ([('S', 0), ('E', 90), ('N', 180), ('W', 270)], [90, -270, 90, -270], [(90, .28), (0, .32), (-270, .6), (0, .32)] * 2),
    'cube-clover': ([('S', 0), ('N', 0), ('E', 270), ('W', 270), ('N', 180), ('S', 180), ('W', 90), ('E', 90)], [0, 270] * 4, [(0, 1.7), (270, .85)] * 4),
}
NAMES = list(ROUTES)
COURSES = {k: (True, [(FACE[f][0], MID, FACE[f][1], h * D2R) for f, h in ROUTES[k][0]]) for k in NAMES}
FULL = {k: 24 for k in NAMES}                                              # gates for full marks
DS, NP = 0.02, 1300


def lift(a):
    """the throttle output of this network is a thrust: -1..1 -> 0 to 4.5 weights. The page turns it into a throttle for the quad and its battery"""
    return 4.5 * ((a.clamp(-1, 1) + 1) / 2) ** 1.4327


def unlift(T):
    return (T.clamp(0, 4.5) / 4.5) ** (1 / 1.4327) * 2 - 1


def line(kind):
    """the teacher's line: (points x z, heading, curvature 1/m, right = plus), one lap, every 2 cm"""
    segs = ROUTES[kind][2]
    if segs is None:                                                       # spin: one circle around the corner pipe between the two sides
        d, x0 = 0.35, -0.02; R = math.hypot(A + d - x0, d); x, z, h, segs = A + d - R, -A - d, 0.0, [(360, R)]
    else:
        x, z, h = (0.0, -0.28, 0.0) if kind == 'cube-weave' else (0.0, -0.85, 0.0)
    P = []
    for ang, r in segs:
        L = r if ang == 0 else abs(ang) * D2R * r; n = max(1, round(L / DS)); k = 0 if ang == 0 else math.copysign(1 / r, ang)
        for _ in range(n):
            P.append((x, z, h, k)); h2 = h + k * L / n; hm = (h + h2) / 2; x += math.sin(hm) * L / n; z += math.cos(hm) * L / n; h = h2
    return torch.tensor(P)


def pipes():
    c = [(sx * A, MID + sy * A, sz * A) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    e = [(a, b) for i, a in enumerate(c) for b in c[i + 1:] if sum(abs(p - q) > 1e-6 for p, q in zip(a, b)) == 1]
    return torch.tensor([p for p, _ in e]), torch.tensor([q for _, q in e]), torch.tensor(c)


class Cube(G.Sim):
    def __init__(self, n, device='cpu', randomise=True, course=None, craft='meteor', seed=0, seconds=30, noise=True, mode='angle'):
        dev = torch.device(device); self.pa, self.pb, self.pc = (t.to(dev) for t in pipes()); L = [line(k) for k in NAMES]
        self.lines, self.llen = torch.zeros(len(NAMES), NP, 4, device=dev), torch.tensor([len(x) for x in L], device=dev)
        for i, x in enumerate(L):
            k = x[:, 3]; w = 7; ks = torch.stack([k.roll(j) for j in range(-w, w + 1)]).mean(0); x = x.clone(); x[:, 3] = ks; self.lines[i, :len(x)] = x
        self.turns = torch.zeros(len(NAMES), 8, device=dev); self.fy = torch.zeros(len(NAMES), 8, 4, device=dev); self.fc = torch.tensor([len(COURSES[k][1]) for k in NAMES], device=dev); self.entry = torch.zeros(len(NAMES), dtype=torch.long, device=dev)
        for i, k in enumerate(NAMES):
            self.turns[i, :len(ROUTES[k][1])] = torch.tensor(ROUTES[k][1], dtype=torch.float32) * D2R; self.fy[i, :len(COURSES[k][1])] = torch.tensor(COURSES[k][1])
            x = L[i]; inside = (x[:, 0].abs() < A) & (x[:, 1].abs() < A); first = (inside & ~inside.roll(1)) & (x[:, 1] < -A + 0.05); self.entry[i] = int(first.nonzero()[0]) if first.any() else 0
        # straight in from the start: joins the line where it leads north in front of the cube
        self.join = torch.stack([((torch.remainder(x[:, 2] + math.pi, 2 * math.pi) - math.pi).abs() + 9 * (x[:, 1] > -A - 0.02) + 9 * (x[:, 0].abs() > 0.2)).argmin() for x in L]).to(dev); self.appr = torch.ones(n, dtype=torch.bool, device=dev)
        self.lap = torch.zeros(n, device=dev); self.pi = torch.zeros(n, dtype=torch.long, device=dev); self.wind = torch.zeros(n, device=dev); self.yaw0 = torch.zeros(n, device=dev); self.since = torch.zeros(n, device=dev); self.bias = torch.zeros(n, device=dev); self.fresh = torch.ones(n, dtype=torch.bool, device=dev); self.pipe = torch.full((n,), PIPE, device=dev)
        base = G.NAMES, G.COURSES; G.NAMES, G.COURSES = NAMES, COURSES
        try:
            super().__init__(n, device, randomise, course, craft, seed, seconds, noise, mode)
        finally:
            G.NAMES, G.COURSES = base

    def yaw(self):
        return torch.atan2(self.F[:, 0], self.F[:, 2])

    def reset(self, m):
        k = int(m.sum())
        if not k:
            return
        rnd, dev = self.randomise, self.dev; ar = torch.arange(k, device=dev); kind = self.randint(0, len(NAMES), k) if self.course is None else self.fixed[m]
        self.kind[m] = kind; self.cnt[m] = self.fc[kind]; self.isloop[m] = True; self.gates[m, :8] = self.fy[kind]
        cr = torch.tensor(G.CRAFT['meteor'], device=dev).expand(k, G.NPAR)
        self.par[m] = cr * G.spread(self.rand, k) if rnd else cr
        self.tilt[m] = (20 + (self.rand(k, lo=-3, hi=3) if rnd else 0)) * D2R; self.fov[m] = (120 + (self.rand(k, lo=-4, hi=4) if rnd else 0)) * D2R; self.delay[m] = self.randint(1, 3, k) if rnd else torch.ones(k, dtype=torch.long, device=dev)
        # start: on the floor 1.6 m in front of the cube, or (training) somewhere on the line, not exactly on it
        yaw = torch.zeros(k, device=dev); pos = torch.tensor([0, 0.08, -A - 1.6], device=dev).repeat(k, 1); vel = torch.zeros(k, 3, device=dev); mid = torch.zeros(k, dtype=torch.bool, device=dev); pi = self.join[kind]; nx = torch.zeros(k, dtype=torch.long, device=dev)
        if rnd:
            pos = pos + self.rand(k, 3, lo=-0.3, hi=0.3) * torch.tensor([1.0, 0, 1.0], device=dev); yaw = self.rand(k, lo=-0.25, hi=0.25); mid = self.rand(k) < 0.7; j = (self.rand(k) * self.llen[kind]).long(); q = self.lines[kind, j]
            off = self.rand(k, 3, lo=-1, hi=1) * torch.tensor([0.12, 0.12, 0.12], device=dev); p2 = torch.stack([q[:, 0], torch.full((k,), MID, device=dev), q[:, 1]], 1) + off; sp = self.rand(k, lo=0.2, hi=2.4)
            clear = self.gap(p2) > 0.1; mid &= clear; y2 = q[:, 2] + self.rand(k, lo=-0.3, hi=0.3)
            pos = torch.where(mid[:, None], p2, pos); yaw = torch.where(mid, y2, yaw); vel = torch.where(mid[:, None], torch.stack([q[:, 2].sin() * sp, 0 * sp, q[:, 2].cos() * sp], 1), vel); pi = torch.where(mid, j, pi)
            # next side from there: walk along the line until the path crosses one
            nx = torch.where(mid, self.nextface(kind, j), nx)
        self.pos[m], self.vel[m], self.next[m], self.pi[m] = pos, vel, nx, pi
        s, c, o = yaw.sin(), yaw.cos(), torch.zeros(k, device=dev); self.F[m], self.R[m], self.U[m] = torch.stack([s, o, c], 1), torch.stack([c, o, -s], 1), torch.stack([o, o + 1, o], 1)
        self.w[m] = 0; self.T[m] = torch.where(mid, o + 1, o); st = torch.stack([o, o, torch.where(mid, o + unlift(torch.ones(1, device=dev)), o - 1), o], 1); self.prev[m] = st; self.out[m] = st; self.queue[m] = st[:, None].expand(-1, G.BACK, -1)
        # turn already done since the last side
        last = (nx - 1) % self.cnt[m]; ly = self.fy[kind, last, 3]; tr = self.turns[kind, last]; ny = self.fy[kind, nx, 3]; rest = torch.remainder(ny - yaw + math.pi, 2 * math.pi) - math.pi
        lh = self.lines[kind, pi, 2]; full = torch.round((self.todo(kind, pi, nx) - rest) / (2 * math.pi)) * 2 * math.pi; self.wind[m] = torch.where(mid, tr - (rest + full), o); self.yaw0[m] = yaw; self.since[m] = torch.where(mid, self.rand(k, lo=0, hi=1.0), o); self.fresh[m] = ~mid; self.appr[m] = ~mid
        self.pipe[m] = self.rand(k, lo=0.008, hi=0.015) if rnd else torch.full((k,), PIPE, device=dev)
        self.bias[m] = self.rand(k, lo=-0.1, hi=0.1) if rnd else o
        self.passed[m] = 0; self.t[m] = 0; self.lapt[m] = -1; r = self.render(); self.film[m] = r[m][:, None].expand(-1, G.FILM, -1, -1)

    def nextface(self, kind, j):
        """index of the side the line crosses next after point j"""
        out = torch.zeros_like(j); left = torch.full_like(j, 10 ** 6)
        for i in range(8):
            at = self.cross[kind, i]; d = torch.remainder(at - j, self.llen[kind]); ok = (i < self.fc[kind]) & (d < left); out = torch.where(ok, torch.full_like(out, i), out); left = torch.where(ok, d, left)
        return out

    def todo(self, kind, j, nx):
        """signed heading change along the line from point j to the next side"""
        at = self.cross[kind, nx]; h, lap = self.lines[kind, j, 2], self.lines[kind, self.llen[kind] - 1, 2]; total = torch.round(lap / (2 * math.pi)) * 2 * math.pi
        return self.lines[kind, at, 2] - h + torch.where(at < j, total, torch.zeros_like(h))

    @property
    def cross(self):
        if not hasattr(self, '_cross'):
            C = torch.zeros(len(NAMES), 8, dtype=torch.long, device=self.dev)
            for i, k in enumerate(NAMES):
                x = self.lines[i, :self.llen[i]]; b = 0
                for q, (gx, _, gz, hd) in enumerate(COURSES[k][1]):
                    w = (x[:, 0] - gx) * math.sin(hd) + (x[:, 1] - gz) * math.cos(hd); u = (x[:, 0] - gx) * math.cos(hd) - (x[:, 1] - gz) * math.sin(hd); hit = ((w >= 0) & (w.roll(1) < 0) & (u.abs() < A)).nonzero()[:, 0]; assert len(hit) == 1, (k, q, hit); C[i, q] = hit[0]
            self._cross = C
        return self._cross

    def gdist(self):
        return torch.zeros(self.n, device=self.dev)

    def gap(self, p):
        """distance to the nearest pipe or joint surface"""
        d = self.pb - self.pa; L2 = (d * d).sum(1); r = p[:, None] - self.pa[None]; t = ((r * d).sum(2) / L2).clamp(0, 1); g = (r - t[..., None] * d).norm(dim=2).min(1)[0] - PIPE
        return torch.minimum(g, (p[:, None] - self.pc[None]).norm(dim=2).min(1)[0] - JOINT * 1.15)

    def render(self):
        ct, st = self.tilt.cos()[:, None], self.tilt.sin()[:, None]; k = (self.fov / 2).tan()[:, None]; f, u, eye = self.F * ct + self.U * st, self.U * ct - self.F * st, self.pos + self.up3
        M = torch.stack([self.R, u, f], 2); fx, fy = W / 2 / k, H / 2 / (k * 9 / 16); near = 0.05
        a, b = (self.pa[None] - eye[:, None]) @ M, (self.pb[None] - eye[:, None]) @ M; za, zb = a[..., 2], b[..., 2]; ok = (za > near) | (zb > near)
        ta = ((near - za) / (zb - za + 1e-9)).clamp(0, 1); a2 = torch.where((za < near)[..., None], a + (b - a) * ta[..., None], a); b2 = torch.where((zb < near)[..., None], a + (b - a) * ta[..., None], b)
        ia, ib = 1 / a2[..., 2].clamp_min(near), 1 / b2[..., 2].clamp_min(near); ua, va, ub, vb = a2[..., 0] * ia * fx, a2[..., 1] * ia * fy, b2[..., 0] * ib * fx, b2[..., 1] * ib * fy
        px, py = self.pix[:, 1] * W / 2, self.pix[:, 2] * H / 2; dx, dy = ub - ua, vb - va; L2 = (dx * dx + dy * dy).clamp_min(1e-6)
        rx, ry = px[None, :, None] - ua[:, None], py[None, :, None] - va[:, None]; t = ((rx * dx[:, None] + ry * dy[:, None]) / L2[:, None]).clamp(0, 1); d2 = (rx - t * dx[:, None]) ** 2 + (ry - t * dy[:, None]) ** 2
        fat = (self.rand(self.n, 1, 1, lo=0.5, hi=0.95) if self.noise and self.randomise else 0.72); thick = (self.pipe[:, None, None] if self.noise and self.randomise else PIPE)          # cells a pipe spills over, measured in the page; real pipes may be thinner or thicker
        rad = thick * (ia[:, None] + t * (ib - ia)[:, None]) * fx[..., None] + fat; hit = ((d2 < rad * rad) & ok[:, None]).any(2)
        c = (self.pc[None] - eye[:, None]) @ M; z = c[..., 2]; iz = 1 / z.clamp_min(near); hit |= (((px[None, :, None] - (c[..., 0] * iz * fx)[:, None]).abs() < (JOINT * iz * fx)[:, None] + 0.55) & ((py[None, :, None] - (c[..., 1] * iz * fy)[:, None]).abs() < (JOINT * iz * fy)[:, None] + 0.55) & (z > near)[:, None]).any(2)
        out = hit.reshape(self.n, H, W)
        if self.noise:
            out &= self.rand(self.n, H, W) > 0.12 * self.rand(self.n, 1, 1); out |= self.rand(self.n, H, W) < 0.004 * (self.rand(self.n, 1, 1) < 0.3)
        return out.to(torch.uint8) * 255

    def notes(self):
        i, last = torch.arange(self.n, device=self.dev), (self.next - 1) % self.cnt; tr = torch.where(self.fresh, torch.zeros_like(self.wind), self.turns[self.kind, last]); rest = tr - self.wind + self.bias
        z = torch.zeros_like(rest); return torch.stack([(self.next % 2 == 0).float(), rest / (1.5 * math.pi), self.turns[self.kind, self.next] / (1.5 * math.pi), (self.since / 2).clamp_max(1), z, z, z, z], 1)

    def obs(self):
        return self.mask, torch.cat([self.out, self.notes(), (self.tele() * TELE.to(self.dev)).clamp(-3, 3)], 1)

    def state(self):
        q = self.lines[self.kind, self.pi]; o = torch.nn.functional.one_hot(self.kind, len(NAMES)).float()
        return torch.cat([self.tele() * TELE.to(self.dev), self.out, self.notes()[:, :4], self.pos, self.vel, self.F, self.R, q[:, :2], o, G.brief(self.par)], 1)

    def step(self, action):
        a = action.clamp(-1, 1); last = self.out; lim = torch.tensor([FAST / HZ, FAST / HZ, 9, FAST / HZ], device=self.dev); self.out = last + (a - last).clamp(-lim, lim)
        self.queue = torch.cat([self.queue[:, 1:], self.out[:, None]], 1); st = self.queue[torch.arange(self.n, device=self.dev), G.BACK - 1 - self.delay]
        k, q, rad = self.par[:, 7:10].unbind(1); h = 1 / HZ / SUB; usual = torch.tensor(G.CRAFT['meteor'], device=self.dev).repeat(self.n, 1); usual[:, 10] = self.par[:, 10]; gas = G.throttle(usual, lift(st[:, 2])); crash = torch.zeros(self.n, dtype=torch.bool, device=self.dev); got = crash.clone(); rate = st[:, 3] * (200 + 470 * st[:, 3] ** 2); y0 = self.yaw()
        ar = torch.arange(self.n, device=self.dev)
        for _ in range(SUB):
            roll, pitch = torch.atan2(-self.R[:, 1], self.U[:, 1]) / D2R, self.F[:, 1].clamp(-1, 1).asin() / D2R; wr, wp = ((st[:, 0] * 55 - roll) * 9).clamp(-500, 500), ((-st[:, 1] * 55 - pitch) * 9).clamp(-500, 500)
            self.w = self.w + (torch.stack([wr, wp, rate], 1) - self.w) * min(1, h / 0.03); self.turn(self.w[:, 0] * D2R * h, self.w[:, 1] * D2R * h, self.w[:, 2] * D2R * h)
            self.T = G.spin(self.par, self.T, gas, h); v = self.vel.norm(dim=1); old = self.pos; acc = self.U * 9.81 * G.pull(self.par, self.T, (self.vel * self.U).sum(1))[:, None] - (k + q * v)[:, None] * self.vel; acc[:, 1] -= 9.81; self.vel = self.vel + acc * h; self.pos = old + self.vel * h
            low = self.pos[:, 1] < 0.08; crash |= low & ((self.vel[:, 1] < -3.5) | (self.U[:, 1] < 0.5) | (self.vel[:, [0, 2]].norm(dim=1) > 6)); self.pos[:, 1] = torch.where(low, torch.full_like(v, 0.08), self.pos[:, 1]); self.vel[:, 1] = torch.where(low, self.vel[:, 1].clamp_min(0), self.vel[:, 1])
            crash |= self.gap(self.pos) < rad; g = self.gates[ar, self.next]; s, c = g[:, 3].sin(), g[:, 3].cos(); d, d0 = self.pos - g[:, :3], old - g[:, :3]; w, w0 = d[:, 0] * s + d[:, 2] * c, d0[:, 0] * s + d0[:, 2] * c; uu = d[:, 0] * c - d[:, 2] * s
            good = (w0 < 0) & (w >= 0) & (torch.maximum(uu.abs(), d[:, 1].abs()) < A) & ~crash; got |= good; self.next = torch.where(good, (self.next + 1) % self.cnt, self.next); self.passed += good.long()
            self.wind = torch.where(good, torch.remainder(self.yaw() - g[:, 3] + math.pi, 2 * math.pi) - math.pi, self.wind); self.since = torch.where(good, torch.zeros_like(self.since), self.since + h); self.fresh &= ~good; y0 = torch.where(good, self.yaw(), y0)
        self.wind += torch.remainder(self.yaw() - y0 + math.pi, 2 * math.pi) - math.pi; self.wind = torch.where(self.fresh, -(torch.remainder(self.gates[:, 0, 3] - self.yaw() + math.pi, 2 * math.pi) - math.pi), self.wind); self.t += 1
        old = self.pi; self.appr &= self.pos[:, 2] < self.lines[self.kind, self.join[self.kind], 1]; self.pi = torch.where(self.appr, old, self.track(self.pos)); go = torch.remainder(self.pi - old + 200, self.llen[self.kind]) - 200
        far = (self.pos[:, [0, 2]].norm(dim=1) > 2.8) | (self.pos[:, 1] > 2.2) | (self.since > 6); gone = far & ~crash
        reward = go * DS * 1.5 + 0.5 * got - 10.0 * crash - 6.0 * gone - 0.05 - 0.01 * ((self.out - last)[:, [0, 1, 3]] ** 2).sum(1) * 10; done = crash | gone; trunc = self.t >= self.maxt; self.prev = a
        info = {'crash': crash, 'gone': gone, 'got': got, 'end': torch.zeros_like(crash), 'passed': self.passed.clone(), 't': self.t.clone(), 'kind': self.kind.clone()}
        m = self.render(); self.film = torch.cat([self.film[:, 1:], m[:, None]], 1); over = done | trunc; self.reset(over); return reward, done, over, info

    def track(self, p, back=6, ahead=22):
        """nearest point of the line, near where it was"""
        n = self.llen[self.kind]; ix = torch.remainder(self.pi[:, None] + torch.arange(-back, ahead, device=self.dev)[None], n[:, None]); q = self.lines[self.kind[:, None], ix]; d = (q[..., 0] - p[:, :1]) ** 2 + (q[..., 1] - p[:, 2:]) ** 2
        return ix.gather(1, d.min(1, keepdim=True)[1])[:, 0]


Sim, LEAD = Cube, 0.08


def teacher(sim, speed=7.0):
    """Flies the line; speed = sideways acceleration it dares, m/s2. Knows everything; only used to give the network a start."""
    n, dt = sim.llen[sim.kind], 0.05 + 0.033 * sim.delay; p = sim.pos + sim.vel * dt[:, None]; J = sim.join[sim.kind]; way = sim.lines[sim.kind, J, 1] - p[:, 2]; ap = sim.appr & (way > 0); pi = torch.where(ap, J, sim.track(p)); at = lambda m: sim.lines[sim.kind, torch.remainder(pi + m, n)]
    q = at(0); hd, kap = torch.where(ap, 0 * way, q[:, 2]), torch.where(ap, 0 * way, q[:, 3]); q = torch.where((ap & (way > 0))[:, None], torch.stack([q[:, 0], p[:, 2], q[:, 2], q[:, 3]], 1), q); T, N = torch.stack([hd.sin(), hd.cos()], 1), torch.stack([hd.cos(), -hd.sin()], 1); e = q[:, :2] - p[:, [0, 2]]
    kmax = torch.stack([at(m)[:, 3].abs() for m in (0, 6, 12, 18)]).max(0)[0]; v = (speed / kmax.clamp_min(0.35)).sqrt().clamp_max(3.2); v = torch.where(ap, (v * v + 5 * way.clamp_min(0)).sqrt().clamp_max(1.7), v) * (1 - 1.6 * (e.norm(dim=1) - 0.12)).clamp(0.3, 1)
    v = torch.where(sim.pos[:, 1] < 0.8, v * ((sim.pos[:, 1] - 0.2) / 0.55).clamp(0.05, 1), v)
    pull = 3.5 * e; pull = pull * (1.0 / pull.norm(dim=1).clamp_min(1.0))[:, None]; want = T * v[:, None] + pull; vel = sim.vel[:, [0, 2]]; k, dq = sim.par[:, 7:9].unbind(1); dr = k + dq * sim.vel.norm(dim=1)
    lead = torch.where(ap, 0 * way, at((v * LEAD / DS).long())[:, 3])                                    # tilting takes time: lean for the curve a little ahead
    acc = N * (v * v * lead)[:, None] + 5 * (want - vel) + dr[:, None] * want; cl = (3.5 * (MID - sim.pos[:, 1])).clamp(-1, 1.2); az = 6 * (cl - sim.vel[:, 1])
    yaw = sim.yaw() + sim.w[:, 2] * D2R * dt; s, c = yaw.sin(), yaw.cos(); up = (9.81 + az).clamp_min(4); fw, ri = acc[:, 0] * s + acc[:, 1] * c, acc[:, 0] * c - acc[:, 1] * s; ele, ail = (fw / up).atan() / D2R / 55, (ri / up).atan() / D2R / 55
    m = 9; l = at(m); l = torch.where((ap & (way > 0.18))[:, None], 0 * l, l); nose = l[:, 2] + (l[:, 3] * 25 * D2R).clamp(-35 * D2R, 35 * D2R); err = torch.remainder(nose - yaw + math.pi, 2 * math.pi) - math.pi; rud = stick((v * l[:, 3] / D2R + 5 * err / D2R).clamp(-420, 420))
    u = (unlift((9.81 + az).clamp_min(0) / 9.81 / sim.U[:, 1].clamp_min(0.5)) + 1) / 2; return torch.stack([ail.clamp(-0.98, 0.98), ele.clamp(-0.98, 0.98), u * 2 - 1, rud], 1).clamp(-1, 1)


if __name__ == '__main__':                                       # how good is the teacher on each route, how fast is a lap?
    import sys, time
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    for k in NAMES:
        for sp in (4.0, 7.0, 10.0):
            s = Cube(n, course=k, randomise=False, seed=1, seconds=60); t0 = time.time(); c = g = e = 0
            for _ in range(450):
                r, done, over, i = s.step(teacher(s, sp)); c += int(i['crash'].sum()); g += int(i['got'].sum()); e += int(i['gone'].sum())
            r2 = Cube(n * 2, course=k, seed=2, seconds=60); c2 = g2 = e2 = 0
            for _ in range(240):
                _, _, _, i = r2.step(teacher(r2, sp)); c2 += int(i['crash'].sum()); g2 += int(i['got'].sum()); e2 += int(i['gone'].sum())
            print(f'{k:12s} {sp:4.0f} m/s2: {g} sides, {c} crashes, {e} lost, lap {15 * n * len(ROUTES[k][0]) / max(1, g):.2f} s | hard: {g2} sides, {c2} crashes, {e2} lost; {n * 450 / (time.time() - t0):,.0f} steps/s')
