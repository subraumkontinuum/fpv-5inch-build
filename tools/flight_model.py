#!/usr/bin/env python3
"""
The flight model of a quad, measured in its own blackbox logs: thrust, motor lag, battery sag. The numbers go into the
simulators (CRAFT in tools/live_telemetry.html and ai/gamesim.py).

Needs motor rpm in the log (bidirectional DShot, field eRPM), blackbox_decode (see bbl_summary.py), pandas and scipy.
Bench runs without props are noticed and left out: there the motors turn and the accelerometer stays at 1 g.

    python tools/flight_model.py LOG.BBL [MORE.BBL ...] --cells 1 [--decoder path/to/blackbox_decode] [--skip-below 15]

How: in a flight without fast turns the accelerometer shows the thrust in weights, and it follows rpm squared. With that the rpm
gives the thrust at every moment, also in turns. Then two fits: rpm from motor command and voltage with a lag, and voltage from thrust.
"""
import argparse
import glob
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

WANT = ('time', 'eRPM', 'motor[', 'gyroADC', 'accSmooth', 'vbat', 'rcCommand[3]')


smooth = lambda x, n=16: np.convolve(x, np.ones(n) / n, 'same')


def flights(files, decoder, shortest):
    """every flight as arrays with 400 values a second"""
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            link = os.path.join(tmp, os.path.basename(f)); os.symlink(os.path.abspath(f), link)
            subprocess.run([decoder, link], check=False, capture_output=True)
        for csv in sorted(glob.glob(tmp + '/*.csv')):
            try:
                d = pd.read_csv(csv, skipinitialspace=True, low_memory=False, usecols=lambda c: c.startswith(WANT))
            except (pd.errors.EmptyDataError, ValueError):
                continue
            if len(d) < 1000 or 'eRPM[0]' not in d:
                continue
            t = (d['time (us)'].to_numpy() - d['time (us)'].iloc[0]) / 1e6; k = max(1, round(len(d) / t[-1] / 400))
            col = lambda n: d[next(c for c in d if c.startswith(n))].astype(float).rolling(4 * k, center=True, min_periods=1).mean().to_numpy()[::k]
            four = lambda n: np.stack([col(f'{n}[{i}]') for i in range(4)], 1); acc = [col(f'accSmooth[{i}]') / 2048 for i in range(3)]
            o = dict(t=t[::k], rpm=four('eRPM') / 1000, motor=four('motor') / 2047, az=acc[2], side=np.hypot(acc[0], acc[1]), volt=col('vbat'), thr=(col('rcCommand[3]') - 1000) / 1000, gyro=np.abs(np.stack([col(f'gyroADC[{i}]') for i in range(3)], 1)).max(1))
            if t[-1] < shortest or (o['thr'] > 0.1).mean() < 0.3:
                continue
            r2, az, on = smooth((o['rpm'] ** 2).mean(1), 40), smooth(o['az'], 40), o['thr'] > 0.1; slope = np.polyfit(r2[on], np.clip(az[on], 0, 6), 1)[0] * np.median(r2[on])
            if slope < 0.4:                                       # 1 in the air, 0 on the bench
                print(f'flight {os.path.basename(csv)[-7:-4].strip(".")}: left out: the thrust does not follow the motors (props off, or only a calm hover)'); continue
            yield os.path.basename(csv)[-7:-4], o


def lagged(want, dt, y, up, down):
    out = np.empty_like(want); a, b = 1 - np.exp(-dt / up), 1 - np.exp(-dt / down)
    for j in range(len(want)):
        e = want[j] - y; y += e * (a[j] if e > 0 else b[j]); out[j] = y
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('bbl', nargs='+'); ap.add_argument('--cells', type=int, required=True); ap.add_argument('--decoder', default='blackbox_decode'); ap.add_argument('--skip-below', type=float, default=15, help='seconds: shorter flights are left out')
    a = ap.parse_args(); L = list(flights(a.bbl, a.decoder, a.skip_below))
    if not L:
        sys.exit('no usable flight: rpm in the log? long enough? (--skip-below)')
    X, Y, G, M = [], [], [], []
    for _, o in L:                                                  # 1: thrust in weights = k rpm^2
        r2 = smooth((o['rpm'] ** 2).mean(1)); az = smooth(o['az']); ok = (o['thr'] > 0.05) & (smooth(o['gyro']) < 60) & (smooth(o['side']) < 0.25) & (az > 0.5) & (az < 8) & (r2 > 0.05); X.append(r2[ok]); Y.append(az[ok]); G.append(smooth(o['thr'])[ok]); M.append(smooth(o['motor'].mean(1))[ok])
    X, Y, G, M = map(np.concatenate, (X, Y, G, M)); k = np.median(Y / X); T = k * X
    print(f'{len(L)} flights, {sum(o["t"][-1] for _, o in L):.0f} s\n\nthrust from rpm   accelerometer   throttle')
    for lo, hi in zip((0.6, 0.8, 0.95, 1.05, 1.2, 1.5, 2, 2.5, 3, 4), (0.8, 0.95, 1.05, 1.2, 1.5, 2, 2.5, 3, 4, 6)):
        s = (T > lo) & (T <= hi)
        if s.sum() > 80:
            print(f'{np.median(T[s]):8.2f} weights {np.median(Y[s]):10.2f} {np.median(G[s]) * 100:14.0f} %')
    slope, share = np.polyfit(G[G > 0.1], M[G > 0.1], 1)             # motor command = idle share + rest of the throttle
    hover = np.median(G[np.abs(T - 1) < 0.05])

    part = [dict(o, rpm=o['rpm'][::2], motor=o['motor'][::2], volt=o['volt'][::2], t=o['t'][::2], thr=o['thr'][::2]) for _, o in L]; part = [{q: v[:16000] for q, v in o.items()} for o in part]      # 2: rpm from motor command and voltage, two motors are enough

    def off(p):
        full, ex, up, down = p; e = []
        for o in part:
            dt = np.diff(o['t'], prepend=o['t'][0] - 0.005)
            for i in (0, 3):
                want = np.sqrt(full / k) * np.maximum(o['motor'][:, i], 0.02) ** (ex / 2) * o['volt'] / a.cells / 4
                e.append(((lagged(want, dt, o['rpm'][0, i], abs(up) + 1e-3, abs(down) + 1e-3) - o['rpm'][:, i]) * (o['thr'] > 0.05))[::4])
        return np.concatenate(e) * np.sqrt(k)
    f = least_squares(off, [12, 1.9, 0.03, 0.03], loss='soft_l1', f_scale=0.05, max_nfev=25); full, ex, up, down = f.x

    rows = []                                                       # 3: volts per cell = resting volts (falling) - sag * thrust^1.5
    for _, o in L:
        w = (o['t'] > 1) & (o['t'] < o['t'][-1] - 0.5); rows.append((o['t'][w][::8] / 60, np.maximum(smooth(k * (o['rpm'] ** 2).mean(1), 20)[w][::8], 0) ** 1.5, smooth(o['volt'], 20)[w][::8] / a.cells))
    volts = lambda p: np.concatenate([p[1 + 2 * n] + p[2 + 2 * n] * t - p[0] * x - v for n, (t, x, v) in enumerate(rows)])
    s = least_squares(volts, [0.06] + [4.0, -0.1] * len(rows), loss='soft_l1', f_scale=0.03).x
    top = 3.0
    for _ in range(30):
        top = 0.5 * (top + full * (max(2.4, 4 - s[0] * top ** 1.5) / 4) ** 2)
    print(f"""
full  {full:6.1f}   thrust in weights at full throttle and 4 V per cell, if the battery did not sag
ex    {ex:6.2f}   exponent
idle  {share:6.3f}   motor command at zero throttle
sag   {s[0]:6.3f}   volts per cell lost in a hover, grows with thrust^1.5 (fit off by {np.std(volts(s)):.3f} V)
up    {abs(up):6.3f}   seconds the motors need to speed up, down {abs(down):.3f}
rpm fit off by {np.sqrt(np.mean(off(f.x) ** 2)) * 100:.1f} % of the hover rpm

hover at {hover * 100:.0f} % throttle; full throttle with sag at 4.0 V: about {top:.1f} weights (highest thrust in the logs: {np.quantile(T, 0.9999):.1f})""")


if __name__ == '__main__':
    main()
