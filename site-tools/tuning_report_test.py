# Self-test for tools/tuning_report.py: builds a synthetic log with a known response and checks the numbers.
# Usage: python site-tools/tuning_report_test.py   (run from the repo root)
# Known system: 12 Hz, damping 0.5 -> about 16 % overshoot, about 24 ms rise; 5 % roll -> pitch coupling.
import os, subprocess, sys, tempfile
import numpy as np, pandas as pd
from scipy import signal
fs = 2000; T = 60; n = fs * T; t = np.arange(n) / fs
rng = np.random.default_rng(1)
rc = np.zeros((4, n)); rc[3] = 1400
def put(ax, t0, dur, v):
    rc[ax, int(t0*fs):int((t0+dur)*fs)] = v
# STEP-like and DOUBLET on roll and pitch, PRBS on roll, yaw steps; calm hover between
tt = 2
for ax in (0, 1):
    for k in range(4):
        put(ax, tt, .3, 100); put(ax, tt+1, .3, -100); tt += 2
    tt += 1
lfsr = 0x5A
for k in range(80):
    bit = ((lfsr >> 6) ^ (lfsr >> 5)) & 1; lfsr = ((lfsr << 1) | bit) & 0x7F
    put(0, tt + k*0.1, 0.1, 100 if lfsr & 1 else -100)
tt += 9
for k in range(4):
    put(2, tt, .3, 100); put(2, tt+1, .3, -100); tt += 2
sp = rc[:3] * 2.0
wn, z, delay = 2*np.pi*12, 0.5, int(0.006*fs)
b, a = signal.bilinear([wn**2], [1, 2*z*wn, wn**2], fs)
gy = np.stack([np.roll(signal.lfilter(b, a, s), delay) for s in sp])
gy[1] += 0.05 * gy[0]
noise = lambda amp: amp*np.sin(2*np.pi*180*t) + rng.normal(0, amp/3, n)
raw = gy + np.stack([noise(25) for _ in range(3)])
gyf = gy + np.stack([noise(2.5) for _ in range(3)])
d = {'time (us)': (t*1e6).astype(int)}
for i in range(4): d[f'rcCommand[{i}]'] = rc[i]
for i in range(3): d[f'setpoint[{i}]'] = sp[i]; d[f'gyroADC[{i}]'] = gyf[i]; d[f'debug[{i}]'] = raw[i]
tmp = tempfile.mkdtemp(); csv = os.path.join(tmp, "synth.01.csv"); pd.DataFrame(d).to_csv(csv, index=False)
sys.path.insert(0, "tools"); import tuning_report as tr
path, lines = tr.report(csv, os.path.join(tmp, "out"))
row = [l for l in lines if l.startswith("| roll")][0].split("|")
over, rise = float(row[3].split()[0]), float(row[2].split()[0])
print(row); assert 12 <= over <= 20 and 18 <= rise <= 30, "step response off"
print("tuning_report self-test passed")
