"""Fly a trained policy (or the hand-written baseline) on every track type and show how it does.

python evaluate.py runs/gates/best.zip          -> table + runs/gates/eval.png (flight paths seen from above, masks)
python evaluate.py baseline                       -> the simple "steer to the gate pixels" rule, for comparison
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from whoopsim.env import GateEnv, TRACKS  # noqa: E402


def baseline(obs):
    m = obs['mask'][-1]
    ys, xs = np.nonzero(m)
    if len(xs) < 5:
        return np.array([0, 0.15, 0.3], np.float32)
    nx = (xs.mean() - 32) / 32
    return np.array([0.0, 0.35 * max(0, 1 - 2 * abs(nx)), np.clip(1.5 * nx, -1, 1)], np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    ap.add_argument('--episodes', type=int, default=10, help='per track type')
    ap.add_argument('--axes', type=int, default=3)
    a = ap.parse_args()
    if a.model == 'baseline':
        act, out = baseline, Path(__file__).parent / 'runs' / 'baseline'
    else:
        from stable_baselines3 import PPO
        model = PPO.load(a.model, device='cpu')
        act, out = (lambda o: model.predict(o, deterministic=True)[0]), Path(a.model).parent
    out.mkdir(parents=True, exist_ok=True)
    env = GateEnv(axes=a.axes, seed=50_000)
    rows, show = [], []
    for kind in TRACKS:
        got, total, crash, times = 0, 0, 0, []
        for k in range(a.episodes):
            o, _ = env.reset(seed=50_000 + k, options={'track': kind})
            masks = []
            while True:
                o, r, t, tr, info = env.step(act(o))
                if len(masks) < 90 and env.t % 10 == 0:
                    masks.append(o['mask'][-1])
                if t or tr:
                    break
            got += info['passed']; total += info['gates'] * env.laps; crash += bool(info['crash'])
            if info['passed'] >= info['gates']:
                times.append(info['time'])
            if k == 0:
                show.append((kind, env.gates, np.array(env.track_xy), masks))
        rows.append((kind, got, total, crash, np.mean(times) if times else None))
    print(f'{"track":10} {"gates passed":>14} {"crashes":>8} {"lap time":>9}')
    for kind, got, total, crash, lap in rows:
        print(f'{kind:10} {got:>6} of {total:<5} {crash:>5}/{a.episodes} {("%.1f s" % lap) if lap else "–":>9}')
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(2, len(show), figsize=(3.2 * len(show), 6.4))
        for i, (kind, gates, xy, masks) in enumerate(show):
            a0 = ax[0, i]
            for g in gates:
                for e0, e1 in g.edges():
                    a0.plot([e0[0], e1[0]], [e0[1], e1[1]], color='#e83e8c', lw=1.5)
            a0.plot(xy[:, 0], xy[:, 1], color='#1f6feb', lw=1)
            a0.set_title(kind); a0.set_aspect('equal'); a0.tick_params(labelsize=7)
            if masks:
                ax[1, i].imshow(np.concatenate(masks[:4], axis=0), cmap='gray'); ax[1, i].set_title('what the network sees', fontsize=8)
            ax[1, i].axis('off')
        fig.tight_layout(); fig.savefig(out / 'eval.png', dpi=90)
        print(f'picture: {out / "eval.png"}')
    except ImportError:
        pass


if __name__ == '__main__':
    main()
