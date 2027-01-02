#!/usr/bin/env python3
"""What does a stick do on the real quad? Lays Betaflight's own curve over a flight: in Angle mode the tilt follows the rate curve, not the stick.

  blackbox_decode LOG.BBL                      -> LOG.01.csv, LOG.02.csv ...
  python tools/stick_curve.py LOG.07.csv --limit 35 --rate 70 600 --yaw 70 550

--limit = angle_limit, --rate = roll_rc_rate x 10 and roll_srate x 10 (rates_type ACTUAL, expo 0), --yaw the same for yaw. Prints how far the tilt is from the curve and from a straight line.
The page uses the result (script gs-feel): docs/43-ai-technology.md#what-a-stick-does
"""
import argparse
import csv

import numpy as np

NEED = ['time (us)', 'rcCommand[0]', 'rcCommand[1]', 'rcCommand[2]', 'rcCommand[3]', 'gyroADC[2]', 'imuQuaternion[0]', 'imuQuaternion[1]', 'imuQuaternion[2]']


def curve(v, mid, end):
    return v * mid + (end - mid) * v * np.abs(v)


def follow(target, dt, quick, lag):
    """The tilt as a quad gets there: a turn rate that grows with what is missing, and comes a moment late."""
    s = w = 0.0
    out = np.empty(len(target))
    for i, t in enumerate(target):
        w += (np.clip((t - s) * quick, -500, 500) - w) * min(1, dt / lag); s += w * dt; out[i] = s
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('csv', nargs='+'); ap.add_argument('--limit', type=float, default=35); ap.add_argument('--rate', type=float, nargs=2, default=[70, 600]); ap.add_argument('--yaw', type=float, nargs=2, default=[70, 550]); ap.add_argument('--gas', type=float, default=1120, help='flying above this throttle')
    a = ap.parse_args()
    for f in a.csv:
        with open(f) as h:
            head = [c.strip() for c in next(csv.reader(h))]
        d = np.genfromtxt(f, delimiter=',', skip_header=1, usecols=[head.index(n) for n in NEED], invalid_raise=False); d = d[~np.isnan(d).any(1)]
        t = (d[:, 0] - d[0, 0]) / 1e6; dt = 1 / 400; T = np.arange(0, t[-1], dt); at = lambda v: np.interp(T, t, v)
        x, y, z = (d[:, 6 + k] / 32767 for k in range(3)); w = np.sqrt(np.clip(1 - x * x - y * y - z * z, 0, 1))
        tilt = at(np.degrees(np.arctan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y)))), at(np.degrees(np.arcsin(np.clip(2 * (w * y - z * x), -1, 1))))
        fly = (at(d[:, 4]) > a.gas) & (T > 2)
        if fly.sum() < 2000:
            continue
        line = [f'{f.split("/")[-1][-28:]:28s} {fly.sum() * dt:4.0f} s']
        for name, k, ang in (('roll', 1, tilt[0]), ('pitch', 2, tilt[1])):
            v = at(d[:, k]) / 500; best = min(((follow(a.limit * curve(v, *a.rate) / a.rate[1], dt, q, g), q, g) for q in (9, 12, 14, 16, 20) for g in (0.03, 0.05)), key=lambda c: np.std((c[0] - ang)[fly])); s, o = np.polyfit(best[0][fly], ang[fly], 1)
            straight = follow(a.limit * v, dt, best[1], best[2]); line.append(f'{name}: curve {np.std((best[0] - ang)[fly]):.1f} deg beside it (x {s:.2f}, trim {o:+.1f}), straight line {np.std((straight - ang)[fly]):.1f}')
        r, g = curve(at(d[:, 3]) / 500, *a.yaw), at(d[:, 5]); big = fly & (np.abs(r) > 20); line.append(f'yaw x {np.polyfit(r[big], g[big], 1)[0]:.2f}' if big.sum() > 200 else 'yaw: not used'); print(' | '.join(line))
    v = 0.3; print(f'30 % stick: {a.limit * curve(v, *a.rate) / a.rate[1]:.1f} of {a.limit:.0f} degrees, not {a.limit * v:.1f}')


if __name__ == '__main__':
    main()
