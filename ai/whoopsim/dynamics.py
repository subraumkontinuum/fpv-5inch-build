"""Whoop flight model in Angle mode (Betaflight-like), simple and fast.

World frame: x, y horizontal, z up (metres). Heading psi: 0 = +x, counter-clockwise positive.
Sticks are -1..1 like the radio: ail + = roll right, ele + = stick forward (nose down),
thr -1 = idle .. +1 = full, rud + = yaw right.
"""
from dataclasses import dataclass, field
import numpy as np

G = 9.81


@dataclass
class WhoopParams:
    mass: float = 0.045          # kg, Meteor75 Pro II with a 680 mAh pack (estimate)
    thrust_max: float = 2.6      # N, 4 x 66.6 g with GF 1811 props (maker)
    drag: float = 0.6            # 1/s, linear drag of a ducted whoop
    drag_quad: float = 0.02      # 1/m, quadratic part at speed
    angle_limit: float = 55.0    # deg, Betaflight angle_limit
    tilt_tau: float = 0.08       # s, how fast the attitude follows the stick
    motor_tau: float = 0.03      # s
    yaw_rate: float = 300.0      # deg/s at full yaw stick
    radius: float = 0.045        # m, for collisions (prop guard)

    @staticmethod
    def randomised(rng):
        """Domain randomisation: the policy has to fly any whoop that roughly looks like this one."""
        p = WhoopParams()
        p.mass *= rng.uniform(0.85, 1.15)
        p.thrust_max *= rng.uniform(0.85, 1.15)
        p.drag = rng.uniform(0.35, 0.95)
        p.drag_quad = rng.uniform(0.0, 0.05)
        p.angle_limit = rng.uniform(45, 65)
        p.tilt_tau = rng.uniform(0.05, 0.13)
        p.motor_tau = rng.uniform(0.02, 0.05)
        p.yaw_rate = rng.uniform(220, 380)
        return p


@dataclass
class WhoopState:
    pos: np.ndarray = field(default_factory=lambda: np.zeros(3))
    vel: np.ndarray = field(default_factory=lambda: np.zeros(3))
    psi: float = 0.0             # heading, rad
    pitch: float = 0.0           # deg, nose DOWN positive (forward tilt)
    roll: float = 0.0            # deg, right wing down positive
    motor: float = 0.0           # 0..1 thrust fraction

    def forward(self):
        return np.array([np.cos(self.psi), np.sin(self.psi), 0.0])

    def right(self):
        return np.array([np.sin(self.psi), -np.cos(self.psi), 0.0])

    def thrust_axis(self):
        z = self.forward() * np.tan(np.radians(self.pitch)) + self.right() * np.tan(np.radians(self.roll)) + np.array([0, 0, 1.0])
        return z / np.linalg.norm(z)


class Whoop:
    def __init__(self, params=None):
        self.p = params or WhoopParams()
        self.s = WhoopState()

    def hover_throttle(self):
        """stick value (-1..1) that holds height when level"""
        u = self.p.mass * G / self.p.thrust_max
        return float(np.clip(u * 2 - 1, -1, 1))

    def step(self, sticks, dt):
        ail, ele, thr, rud = [float(np.clip(v, -1, 1)) for v in sticks]
        p, s = self.p, self.s
        f = min(1.0, dt / p.tilt_tau)
        s.pitch += (ele * p.angle_limit - s.pitch) * f
        s.roll += (ail * p.angle_limit - s.roll) * f
        s.psi -= np.radians(rud * p.yaw_rate) * dt                 # yaw right = clockwise from above
        s.motor += ((thr + 1) / 2 - s.motor) * min(1.0, dt / p.motor_tau)
        acc = s.thrust_axis() * (s.motor * p.thrust_max / p.mass) + np.array([0, 0, -G])
        acc -= s.vel * (p.drag + p.drag_quad * np.linalg.norm(s.vel))
        s.vel = s.vel + acc * dt
        s.pos = s.pos + s.vel * dt
