"""Train the gate policy with PPO (stable-baselines3) in the mini simulator.

Homelab (20 threads, RTX 2000 Ada):   python train.py --envs 16 --steps 20e6 --device cuda
Quick check on any PC:                 python train.py --envs 2 --steps 3e4 --device cpu --name smoke

Writes runs/<name>/: checkpoints, best.zip (by gates passed in evaluation), TensorBoard logs.
Watch:  tensorboard --logdir runs
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback, CheckpointCallback
from stable_baselines3.common.vec_env import DummyVecEnv, SubprocVecEnv, VecMonitor

sys.path.insert(0, str(Path(__file__).parent))
from whoopsim.env import GateEnv, TRACKS  # noqa: E402


def make(axes, rank, seed):
    def f():
        return GateEnv(axes=axes, seed=seed + rank)
    return f


def evaluate(model, axes, episodes=24, seed=10_000):
    """mean gates passed per episode and crash rate, deterministic, randomised whoops"""
    env = GateEnv(axes=axes, seed=seed)
    passed, crashes = [], 0
    for k in range(episodes):
        o, _ = env.reset(seed=seed + k, options={'track': TRACKS[k % len(TRACKS)]})
        while True:
            a, _ = model.predict(o, deterministic=True)
            o, r, t, tr, info = env.step(a)
            if t or tr:
                break
        passed.append(info['passed']); crashes += bool(info['crash'])
    return float(np.mean(passed)), crashes / episodes


class EvalBest(BaseCallback):
    def __init__(self, out, axes, every):
        super().__init__()
        self.out, self.axes, self.every, self.best = out, axes, every, -1.0

    def _on_step(self):
        if self.n_calls % self.every == 0:
            g, c = evaluate(self.model, self.axes)
            self.logger.record('eval/gates_per_episode', g)
            self.logger.record('eval/crash_rate', c)
            print(f'  step {self.num_timesteps:>10,}: {g:.2f} gates per episode, {c:.0%} crashes')
            if g > self.best:
                self.best = g
                self.model.save(self.out / 'best')
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', default='gates')
    ap.add_argument('--envs', type=int, default=16)
    ap.add_argument('--steps', type=float, default=20e6)
    ap.add_argument('--axes', type=int, default=3, choices=(3, 4), help='3: pilot keeps throttle (simulated), 4: policy flies throttle too')
    ap.add_argument('--device', default='cuda' if torch.cuda.is_available() else 'cpu')
    ap.add_argument('--resume', help='continue from a saved model .zip')
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    out = Path(__file__).parent / 'runs' / a.name
    out.mkdir(parents=True, exist_ok=True)
    fns = [make(a.axes, k, a.seed * 1000) for k in range(a.envs)]
    venv = VecMonitor(SubprocVecEnv(fns) if a.envs > 1 else DummyVecEnv(fns))
    n_steps = 512
    if a.resume:
        model = PPO.load(a.resume, env=venv, device=a.device)
    else:
        model = PPO('MultiInputPolicy', venv, n_steps=n_steps, batch_size=min(4096, n_steps * a.envs), n_epochs=5,
                    learning_rate=3e-4, gamma=0.99, gae_lambda=0.95, clip_range=0.2, ent_coef=0.005,
                    policy_kwargs={'net_arch': {'pi': [256, 128], 'vf': [256, 128]}, 'normalize_images': True},
                    tensorboard_log=str(out), device=a.device, seed=a.seed, verbose=0)
    every = max(1, int(5e5 // a.envs)) if a.steps > 2e6 else max(1, int(a.steps // a.envs // 3))
    print(f'training {a.name}: {a.envs} envs, {a.steps:,.0f} steps, {a.axes} axes, device {a.device}')
    model.learn(int(a.steps), callback=[CheckpointCallback(max(1, int(2e6 // a.envs)), str(out / 'ckpt'), 'model'),
                                        EvalBest(out, a.axes, every)], progress_bar=False)
    model.save(out / 'last')
    print(f'saved {out / "last.zip"} and {out / "best.zip"}')


if __name__ == '__main__':
    main()
