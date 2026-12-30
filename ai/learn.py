"""Learn to fly the ground station's built-in simulator: copy a teacher first, then get faster by trial and error (PPO).

Homelab:        ./homelab.sh                         (sets everything up, trains, checks, exports; run it again and it continues)
By hand:        python learn.py --name race1          -> runs/race1/policy.onnx, load it in the page (AI control, mode "Learned policy")
Quick check:    python learn.py --name smoke --envs 32 --copy 2e4 --steps 1e4
Only measure:   python learn.py --name race1 --measure

Every saved model is measured on the five courses exactly as the page has them; best.pt / policy.onnx is the best one so far:
fewest crashes and misses first, also on changed courses with crooked starts ("hard"), then the fastest.
"""
import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

import gamesim as W                                              # the world it learns in; --world cube: cubesim

HERE = Path(__file__).parent
VEC = 18                                                         # numbers next to the pictures; 38 with --late


class Net(nn.Module):
    def __init__(self, state=0):
        super().__init__()
        c = lambda i, o, k: [nn.Conv2d(i, o, k, 2, k // 2), nn.ELU()]
        self.eye = nn.Sequential(*c(3, 16, 5), *c(16, 32, 3), *c(32, 32, 3), *c(32, 32, 3), nn.Flatten(), nn.Linear(32 * 3 * 4, 128), nn.ELU())
        self.act = nn.Sequential(nn.Linear(128 + VEC, 128), nn.ELU(), nn.Linear(128, 64), nn.ELU(), nn.Linear(64, 4))
        self.logstd = nn.Parameter(torch.full((4,), -1.6))
        self.val = nn.Sequential(nn.Linear(state, 128), nn.ELU(), nn.Linear(128, 128), nn.ELU(), nn.Linear(128, 1)) if state else None

    def forward(self, mask, vec):                                  # mask 0..255, vec as in gamesim.py -> sticks -1..1
        return torch.clamp(self.act(torch.cat([self.eye(mask / 255.0), vec], 1)), -1.0, 1.0)

    def mean(self, mask, vec):
        return self.act(torch.cat([self.eye(mask.float() / 255.0), vec], 1))


@torch.no_grad()
def measure(net, dev, n=4, seconds=45, craft='velox', mode='angle', late=None):
    """{course: (gates per flight, crashes + misses per flight, average speed m/s)} on the unchanged courses"""
    N = n * len(W.NAMES); s = W.Sim(N, dev, randomise=False, course=[k for k in W.NAMES for _ in range(n)], craft=craft, seed=7, seconds=seconds, mode=mode)
    if late or VEC > 18:                                           # (sticks, picture) late by so many looks of 33 ms: a different pair in each flight, or the one asked for
        pairs = torch.tensor([late] if late else [(1, 1), (2, 2), (3, 2), (4, 1)], device=s.dev)[torch.arange(N, device=s.dev) % (1 if late else 4)]; s.delay[:], s.plate[:] = pairs.unbind(1)
    live = torch.ones(N, dtype=torch.bool, device=s.dev); got, bad, dist, t = (torch.zeros(N, device=s.dev) for _ in range(4))
    for _ in range(seconds * 30 - 1):
        m, v = s.obs(); dist += s.vel.norm(dim=1) * live; t += live; _, _, over, i = s.step(net.mean(m, v)); got += i['got'] & live; bad += (i['crash'] | i['gone']) & live; live &= ~over
        if not live.any():
            break
    f = lambda x: x.reshape(-1, n).mean(1).tolist()
    return {k: x for k, x in zip(W.NAMES, zip(f(got), f(bad), f(dist / t.clamp_min(1))))}


@torch.no_grad()
def hard(net, dev, mode, n=64, seconds=8):
    """share of gates lost on changed courses with crooked starts, other craft and noise: the page is never exactly the training"""
    s = W.Sim(n, dev, seed=11, mode=mode, seconds=60); got = bad = 0
    for _ in range(seconds * 30):
        m, v = s.obs(); _, _, _, i = s.step(net.mean(m, v)); got += int(i['got'].sum()); bad += int((i['crash'] | i['gone']).sum())
    return bad / max(1, got + bad)


def a_file(mode):
    return 'policy-late.onnx' if VEC > 18 else 'policy-cube.onnx' if W.__name__ == 'cubesim' else 'policy-acro.onnx' if mode == 'acro' else 'policy.onnx'


def score(r):                                                     # speed counts only as far as the course was flown
    return sum(min(1, g / W.FULL[k]) * (10 + 0.8 * v) - 6 * b for k, (g, b, v) in r.items()) / len(r)


def show(r):
    return ', '.join(f'{k} {g:.1f} gates {b:.0%} lost {v * 3.6:.0f} km/h' for k, (g, b, v) in r.items())


def export(net, path):
    import numpy as np
    import onnxruntime as ort
    n = Net(); n.load_state_dict({k: v.cpu() for k, v in net.state_dict().items() if not k.startswith('val')}); n.eval()
    m, v = (torch.rand(1, 3, 48, 64) < 0.05).float() * 255, torch.zeros(1, VEC)
    torch.onnx.export(n, (m, v), str(path), input_names=['mask', 'vec'], output_names=['sticks'], opset_version=17, dynamo=False)
    d = np.abs(ort.InferenceSession(str(path)).run(None, {'mask': m.numpy(), 'vec': v.numpy()})[0] - n(m, v).detach().numpy()).max()
    assert d < 1e-4, f'export differs by {d}'


class Run:
    def __init__(self, a):
        self.a, self.dev, self.dir = a, a.device, HERE / 'runs' / a.name; self.dir.mkdir(parents=True, exist_ok=True)
        self.sim = W.Sim(a.envs, a.device, seed=a.seed, mode=a.mode); self.net = Net(self.sim.state().shape[1]).to(a.device); self.opt = torch.optim.Adam(self.net.parameters(), lr=7e-4)
        self.copied = self.flown = 0; self.best = -1e9; self.t0 = time.time(); last = self.dir / 'last.pt'
        if last.exists() and not a.fresh:
            c = torch.load(last, map_location=a.device, weights_only=True); self.net.load_state_dict(c['net']); self.opt.load_state_dict(c['opt']); self.copied, self.flown, self.best = c['copied'], c['flown'], c['best']
            print(f'continuing {a.name}: {self.copied:,} steps copied, {self.flown:,} steps flown')
        elif a.start:
            old = torch.load(a.start, map_location=a.device, weights_only=True)['net']; k = 'act.0.weight'; old[k] = torch.cat([old[k], torch.zeros(old[k].shape[0], self.net.act[0].in_features - old[k].shape[1], device=self.dev)], 1); self.net.load_state_dict({**self.net.state_dict(), **{k: v for k, v in old.items() if not k.startswith('val')}})
        self.off = torch.zeros(a.envs, dtype=torch.long, device=self.dev); self.blank = torch.zeros(a.envs, dtype=torch.bool, device=self.dev); self.shuffle(torch.ones(a.envs, dtype=torch.bool, device=self.dev))

    def shuffle(self, m):                                           # the page counts gates in the picture and can miscount: a third of the flights get a wrong or no number
        r = self.sim.rand(self.a.envs); self.off[m] = torch.where(r < 0.2, self.sim.randint(1, 8, self.a.envs), torch.zeros_like(self.off))[m]; self.blank[m] = (r > 0.87)[m]

    def obs(self):
        m, v = self.sim.obs()
        if a_file('') == 'policy-cube.onnx':                       # pace notes instead of a gate number
            return m, v
        one = v[:, 4:12]; i = (one.argmax(1) + self.off) % 8
        v = v.clone(); v[:, 4:12] = torch.nn.functional.one_hot(i, 8).float() * (~self.blank)[:, None]; return m, v

    def save(self, stage, **more):
        r = measure(self.net, self.dev, mode=self.a.mode); lost = hard(self.net, self.dev, self.a.mode); s = score(r) - 30 * lost; new = s > self.best; self.best = max(s, self.best)
        c = {'net': self.net.state_dict(), 'opt': self.opt.state_dict(), 'copied': self.copied, 'flown': self.flown, 'best': self.best}; torch.save(c, self.dir / 'last.tmp'); (self.dir / 'last.tmp').replace(self.dir / 'last.pt')
        if new:
            torch.save({'net': c['net']}, self.dir / 'best.pt'); export(self.net, self.dir / a_file(self.a.mode))
        row = {'minutes': round((time.time() - self.t0) / 60, 1), 'stage': stage, 'copied': self.copied, 'flown': self.flown, 'score': round(s, 2), **{k + x: round(v, 2) for k, t in r.items() for x, v in zip((' gates', ' lost', ' m/s'), t)}}
        f = self.dir / 'progress.csv'; head = not f.exists()
        with open(f, 'a', newline='') as h:
            w = csv.DictWriter(h, row); head and w.writeheader(); w.writerow(row)
        print(f"{row['minutes']:6.1f} min  {stage:4s} {self.copied + self.flown:>11,}  score {s:6.2f}{' *' if new else '  '} hard {lost:.1%} lost, {show(r)}  " + ' '.join(f'{k} {v:.3g}' for k, v in more.items()), flush=True); return s

    def copy(self):
        """the network flies, the teacher says what it would have done (DAgger)"""
        a, s, n = self.a, self.sim, self.a.envs; cap = max(256, min(int(1.5e5), int(a.copy)) // n); B = None; i = fill = 0; every = max(1, int(a.copy / n / 6)); chunk = 32; noise = torch.zeros(n, 4, device=self.dev)
        while self.copied < a.copy:
            with torch.no_grad():
                for _ in range(chunk):
                    m, v = self.obs(); want = W.teacher(s, a.teacher); own = self.copied / a.copy; p = self.net.mean(m, v)
                    if B is None:
                        B = [torch.zeros(cap, *x.shape, dtype=x.dtype, device='cpu' if n * cap > 4e5 else self.dev) for x in (m, v, want)]
                    for b, x in zip(B, (m, v, want)):
                        b[i % cap] = x
                    i += 1; fill = min(i, cap); noise = 0.9 * noise + 0.1 * torch.randn(n, 4, device=self.dev, generator=s.g) * 1.2
                    use = torch.arange(n, device=self.dev) < n * min(0.95, own * 3); _, _, over, _ = s.step(torch.where(use[:, None], p, want + noise)); self.shuffle(over); self.copied += n
            loss_ = 0; k = max(4, chunk * n // 512 * 2)
            for g in self.opt.param_groups:
                g['lr'] = 1e-3 * (1 - 0.8 * self.copied / a.copy)
            for _ in range(k):
                x, y = torch.randint(0, fill, (1024,)), torch.randint(0, n, (1024,)); m, v, w = (b[x.to(b.device), y.to(b.device)].to(self.dev) for b in B)
                loss = torch.nn.functional.smooth_l1_loss(self.net.mean(m, v), w, beta=0.1); self.opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(self.net.parameters(), 1.0); self.opt.step(); loss_ += loss.item() / k
            if (i // chunk) % max(1, every // chunk) == 0 or self.copied >= a.copy:
                self.save('copy', loss=loss_)

    def fly(self):
        """PPO: faster is better, a crash costs"""
        a, s, n, T = self.a, self.sim, self.a.envs, 48; g_, lam, last, low = 0.985, 0.95, time.time(), 0; self.cap = 3e-4
        for g in self.opt.param_groups:
            g['lr'] = a.lr
        warm = 12 if self.flown == 0 else 0                        # first learn to judge a flight, then change it
        while self.flown < a.steps:
            R = {k: [] for k in ('m', 'v', 's', 'a', 'lp', 'r', 'd', 'V')}; got = bad = 0
            with torch.no_grad():
                std = self.net.logstd.clamp(-3, -0.7).exp()
                for _ in range(T):
                    m, v = self.obs(); st = s.state(); mu = self.net.mean(m, v); act = mu + std * torch.randn(mu.shape, device=self.dev, generator=s.g); V = self.net.val(st)[:, 0]
                    lp = (-0.5 * ((act - mu) / std) ** 2 - std.log()).sum(1); r, done, over, i = s.step(act); self.shuffle(over); got += int(i['got'].sum()); bad += int((i['crash'] | i['gone']).sum())
                    r = r / 5 + torch.where(over & ~done, g_ * V, 0 * V)
                    for k, x in zip(R, (m, v, st, act, lp, r, over, V)):
                        R[k].append(x)
                nxt = self.net.val(s.state())[:, 0]; adv = torch.zeros(T, n, device=self.dev); e = torch.zeros(n, device=self.dev)
                for t in reversed(range(T)):
                    on = 1 - R['d'][t].float(); e = R['r'][t] + g_ * nxt * on - R['V'][t] + g_ * lam * on * e; adv[t] = e; nxt = R['V'][t]
                D = {k: torch.stack(x).flatten(0, 1) for k, x in R.items()}; adv = adv.flatten(); ret = adv + D['V']; adv = (adv - adv.mean()) / (adv.std() + 1e-6)
            self.flown += n * T; kl = 0.0; N = n * T; mb = max(512, N // 8)
            for ep in range(4):
                for ix in torch.randperm(N, device=self.dev).split(mb):
                    lv = (self.net.val(D['s'][ix])[:, 0] - ret[ix]).pow(2).mean(); loss = lv
                    if not warm:
                        mu, sd = self.net.mean(D['m'][ix], D['v'][ix]), self.net.logstd.clamp(-3, -0.7).exp(); lp = (-0.5 * ((D['a'][ix] - mu) / sd) ** 2 - sd.log()).sum(1); q = lp - D['lp'][ix]; ra = q.exp()
                        loss = loss * 0.5 - torch.min(ra * adv[ix], ra.clamp(0.85, 1.15) * adv[ix]).mean() - 0.001 * sd.log().sum(); kl = float((ra - 1 - q).mean())
                    self.opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(self.net.parameters(), 0.5); self.opt.step()
                if kl > 0.012:
                    break
            if not warm:                                             # step size follows how much the flying changed
                for g in self.opt.param_groups:
                    g['lr'] = float(min(self.cap, max(1e-5, g['lr'] * (0.8 if kl > 0.008 else 1.05 if kl < 0.003 else 1))))
            warm = max(0, warm - 1)
            if time.time() - last > a.every * 60 or self.flown >= a.steps:
                last = time.time(); s_ = self.save('fly', gates=got, lost=bad, kl=kl, std=float(std.mean())); low = low + 1 if s_ < self.best - 1 else 0
                if low > 2 and (self.dir / 'best.pt').exists():      # it unlearned something: back to the best one, smaller steps
                    keep = {k: v for k, v in torch.load(self.dir / 'best.pt', map_location=self.dev, weights_only=True)['net'].items() if not k.startswith('val')}; self.net.load_state_dict({**self.net.state_dict(), **keep}); self.cap = max(3e-5, self.cap / 2); low = 0
                    for g in self.opt.param_groups:
                        g['lr'] = min(g['lr'], self.cap)
                    print(f'back to the best network, smaller steps (at most {self.cap:.1g})', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); d = 'cuda' if torch.cuda.is_available() else 'cpu'; g = d == 'cuda'
    ap.add_argument('--name', default='game'); ap.add_argument('--envs', type=int, default=1024 if g else 64, help='quads flying at the same time')
    ap.add_argument('--copy', type=float, default=4e6 if g else 4e5, help='steps of copying the teacher'); ap.add_argument('--steps', type=float, default=2e8 if g else 0, help='steps of trial and error after that')
    ap.add_argument('--teacher', type=float, default=6.0, help='speed of the teacher, m/s'); ap.add_argument('--lr', type=float, default=1e-4); ap.add_argument('--every', type=float, default=5, help='minutes between two measurements')
    ap.add_argument('--device', default=d); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--fresh', action='store_true', help='start over'); ap.add_argument('--start', help='start from another best.pt'); ap.add_argument('--mode', choices=['angle', 'acro'], default='angle', help='flight mode it learns; the page loads models/policy.onnx in Angle and models/policy-acro.onnx in Acro'); ap.add_argument('--measure', action='store_true')
    ap.add_argument('--world', choices=['gates', 'cube'], default='gates', help='cube: the tube cube with the whoop (cubesim.py), result policy-cube.onnx')
    ap.add_argument('--late', action='store_true', help='picture and sticks arrive late, as with a game in another window; result policy-late.onnx')
    a = ap.parse_args(); torch.manual_seed(a.seed)
    if a.late:
        W.LATE, VEC = True, 38
    if a.world == 'cube':
        import cubesim as W
        a.teacher = a.teacher if a.teacher != 6.0 else 6.5
    run = Run(a)
    if a.measure:
        run.net.load_state_dict({**run.net.state_dict(), **torch.load(run.dir / 'best.pt', map_location=a.device, weights_only=True)['net']})
        for c in (('meteor',) if a.world == 'cube' else ('velox', 'meteor')):
            print(c + ':', show(measure(run.net, a.device, n=16, craft=c, mode=a.mode)))
    else:
        print(f'{a.name}: {a.envs} quads on {a.device}, {a.copy:,.0f} steps copying, then {a.steps:,.0f} steps on its own; stop with Ctrl+C, the same command continues', flush=True); run.copy(); run.fly(); print(f'done: {run.dir / a_file(a.mode)}')
