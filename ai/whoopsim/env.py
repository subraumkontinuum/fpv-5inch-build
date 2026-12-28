"""Gymnasium environment: fly a whoop through gates using only the gate mask.

Observation (dict):
  mask  uint8 (3, 48, 64): the last three gate masks (motion is in the difference)
  vec   float32 (12,):     previous action (4) + next-gate number one-hot (8)
No position, speed, attitude or gyro: only what the camera shows, like tAInyPilot.

Action: sticks -1..1. axes=3 (default): ail, ele, rud, throttle is the pilot's (a simulated pilot holds
the height of the next gate, with a human-like error). axes=4: the policy flies throttle too.

Reward: progress towards the next gate + 10 per gate passed - 10 for a crash - a little per step.
"""
import numpy as np
import gymnasium as gym
from gymnasium import spaces

from .dynamics import Whoop, WhoopParams
from .gates import make_track, seg_dist
from .camera import Camera, W, H

TRACKS = ('straight', 'slalom', 'oval', 'figure8', 'cube', 'random')
CTRL_HZ = 30
SUBSTEPS = 6


class GateEnv(gym.Env):
    metadata = {'render_modes': ['rgb_array'], 'render_fps': CTRL_HZ}

    def __init__(self, axes=3, tracks=TRACKS, randomise=True, max_seconds=30.0, laps=2, seed=None):
        self.axes, self.tracks, self.randomise, self.laps = axes, tracks, randomise, laps
        self.max_steps = int(max_seconds * CTRL_HZ)
        self.observation_space = spaces.Dict({
            'mask': spaces.Box(0, 255, (3, H, W), np.uint8),
            'vec': spaces.Box(-1, 1, (12,), np.float32)})
        self.action_space = spaces.Box(-1, 1, (axes,), np.float32)
        self._init_seed = seed
        self.rng = np.random.default_rng(seed)

    # ---- helpers
    def _sticks(self, a):
        a = np.clip(a, -1, 1)
        if self.axes == 4:
            return a
        g = self.gates[self.next % len(self.gates)]
        s = self.quad.s
        err = (g.centre[2] + self.pilot_bias) - s.pos[2]
        thr = self.quad.hover_throttle() + np.clip(1.2 * err - 0.5 * s.vel[2], -0.6, 0.6)     # simulated pilot on throttle
        return np.array([a[0], a[1], thr, a[2]])

    def _obs(self):
        m = self.cam.render(self.gates, self.quad.s, self.rng, noise=self.randomise)
        self.frames = [self.frames[1], self.frames[2], m]
        onehot = np.zeros(8, np.float32); onehot[self.next % len(self.gates) % 8] = 1
        prev = np.zeros(4, np.float32); prev[:len(self.prev)] = self.prev
        return {'mask': np.stack(self.frames), 'vec': np.concatenate([prev, onehot])}

    # ---- gym API
    def reset(self, seed=None, options=None):
        if seed is None and self._init_seed is not None:
            seed, self._init_seed = self._init_seed, None
        super().reset(seed=seed)
        self.rng = self.np_random
        kind = (options or {}).get('track') or self.rng.choice(self.tracks)
        self.kind = kind
        self.gates = make_track(kind, self.rng)
        self.quad = Whoop(WhoopParams.randomised(self.rng) if self.randomise else WhoopParams())
        self.cam = Camera.randomised(self.rng) if self.randomise else Camera()
        g0 = self.gates[0]
        s = self.quad.s
        s.pos = np.array([0.0, self.rng.uniform(-0.3, 0.3), g0.centre[2] + self.rng.uniform(-0.2, 0.2)])
        s.psi = float(np.arctan2(g0.centre[1] - s.pos[1], g0.centre[0] - s.pos[0]) + self.rng.uniform(-0.35, 0.35))
        s.motor = (self.quad.hover_throttle() + 1) / 2
        self.delay = int(self.rng.integers(1, 5)) if self.randomise else 2       # 33..133 ms from picture to sticks
        self.queue = [np.zeros(self.axes)] * self.delay
        self.pilot_bias = self.rng.uniform(-0.15, 0.15)
        self.next, self.passed, self.t = 0, 0, 0
        self.prev = np.zeros(self.axes, np.float32)
        self.frames = [np.zeros((H, W), np.uint8)] * 3
        self.dist = self._gate_dist()
        self.track_xy = [s.pos.copy()]
        for _ in range(2):
            self._obs()
        return self._obs(), {'track': kind}

    def _gate_dist(self):
        g = self.gates[self.next % len(self.gates)]
        return float(np.linalg.norm(self.quad.s.pos - g.centre))

    def step(self, action):
        action = np.asarray(action, np.float32)
        self.queue.append(action)
        a = self.queue.pop(0)                                  # what arrives now (latency)
        sticks = self._sticks(a)
        reward, crashed, why = 0.0, False, ''
        dt = 1.0 / CTRL_HZ / SUBSTEPS
        s = self.quad.s
        for _ in range(SUBSTEPS):
            p0 = s.pos.copy()
            self.quad.step(sticks, dt)
            g = self.gates[self.next % len(self.gates)]
            way = g.passage(p0, s.pos)
            if way == 1:
                self.passed += 1; self.next += 1; reward += 10.0
                self.dist = self._gate_dist()
            if s.pos[2] < 0.02:
                crashed, why = True, 'ground'
            for gg in self.gates:
                if np.linalg.norm(s.pos - gg.centre) < gg.size * 1.6:
                    if any(seg_dist(s.pos, e0, e1) < self.quad.p.radius for e0, e1 in gg.edges()):
                        crashed, why = True, 'hit a gate'
            if crashed:
                break
        d = self._gate_dist()
        reward += (self.dist - d) * 1.0                       # progress
        self.dist = d
        reward -= 0.01 + 0.02 * float(np.sum((action - self.prev) ** 2))
        self.prev = action
        self.t += 1
        self.track_xy.append(s.pos.copy())
        far = min(np.linalg.norm(s.pos - g.centre) for g in self.gates) > 12 or s.pos[2] > 5
        done_laps = self.passed >= self.laps * len(self.gates)
        if crashed:
            reward -= 10.0
        elif far:
            reward -= 5.0; why = 'left the track'
        term = crashed or far or done_laps
        trunc = self.t >= self.max_steps
        info = {'passed': self.passed, 'gates': len(self.gates), 'crash': why, 'time': self.t / CTRL_HZ, 'track': self.kind}
        return self._obs(), float(reward), bool(term), bool(trunc), info

    def render(self):
        m = self.frames[-1]
        return np.repeat(m[:, :, None], 3, axis=2)
