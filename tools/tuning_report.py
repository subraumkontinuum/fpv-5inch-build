#!/usr/bin/env python3
"""
Tuning report from a Betaflight blackbox log, made for the scripted tuning manoeuvres
(STEP, DOUBLET, 3-2-1-1, PRBS, MULTISTEP, RAMP, SNAP, FFTEST, CROSS, SWEEP, YAWSWEEP, ...).

Usage:
    python tools/tuning_report.py LOG.BBL [--decoder path/to/blackbox_decode] [--out report_dir]
    python tools/tuning_report.py LOG.01.csv            # already decoded

Best with config/shared/blackbox-test.txt (blackbox_sample_rate = 1/2, debug_mode = GYRO_SCALED).
Needs: pandas, numpy, scipy, matplotlib; blackbox_decode for .BBL files (see bbl_summary.py).

Per flight it writes report.md and three plots:
  - step response per axis (deconvolution of gyro against setpoint): rise time, overshoot, settling
  - frequency response (setpoint -> gyro): bandwidth and delay
  - tracking error, delay and cross-axis coupling while the manoeuvres run
  - gyro noise spectrum in calm hover, filtered and (with GYRO_SCALED) unfiltered
and a short list of hints. The hints are rules of thumb, not a tune: change one thing at a time.
"""
import argparse
import glob
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy import signal

AX = ['roll', 'pitch', 'yaw']


def decode(bbl, decoder):
    subprocess.run([decoder, bbl], check=True, capture_output=True)
    return sorted(glob.glob(os.path.splitext(bbl)[0] + '.[0-9][0-9].csv'))


def load(csv):
    d = pd.read_csv(csv, skipinitialspace=True)
    t = (d['time (us)'].to_numpy() - d['time (us)'].iloc[0]) / 1e6
    fs = 1 / np.median(np.diff(t))
    sp = np.stack([d[f'setpoint[{i}]'].to_numpy(float) for i in range(3)])
    gy = np.stack([d[f'gyroADC[{i}]'].to_numpy(float) for i in range(3)])
    rc = np.stack([d[f'rcCommand[{i}]'].to_numpy(float) for i in range(4)])
    raw = None
    if all(f'debug[{i}]' in d for i in range(3)) and d['debug[0]'].abs().max() > 0:
        raw = np.stack([d[f'debug[{i}]'].to_numpy(float) for i in range(3)])
    return t, fs, sp, gy, rc, raw


def active_mask(rc, fs):
    # manoeuvre time: any roll/pitch/yaw command away from centre, widened by 0.5 s on both sides
    a = (np.abs(rc[:3]) > 15).any(axis=0).astype(float)
    k = int(0.5 * fs)
    return np.convolve(a, np.ones(2 * k + 1), 'same') > 0


def step_response(sp, gy, fs, mask, win_s=2.0, length_s=0.5):
    # Wiener deconvolution on overlapping windows with enough setpoint movement (as in PIDtoolbox)
    n = int(win_s * fs)
    m = int(length_s * fs)
    resp = []
    for s0 in range(0, len(sp) - n, n // 2):
        seg = slice(s0, s0 + n)
        if mask[seg].mean() < 0.5 or np.ptp(sp[seg]) < 40:
            continue
        w = np.hanning(n)
        X, Y = np.fft.rfft(sp[seg] * w), np.fft.rfft(gy[seg] * w)
        H = Y * np.conj(X) / (np.abs(X) ** 2 + 1e-4 * np.max(np.abs(X) ** 2))
        st = np.cumsum(np.fft.irfft(H, n)[:m])
        if 0.5 < st[-m // 4:].mean() < 1.5:
            resp.append(st)
    if not resp:
        return None
    r = np.mean(resp, axis=0)
    t = np.arange(m) / fs
    final = r[int(0.3 * fs):].mean()
    rn = r / final
    i10, i90 = np.argmax(rn >= 0.1), np.argmax(rn >= 0.9)
    outside = np.where(np.abs(rn - 1) > 0.05)[0]
    return {'t': t, 'r': r, 'windows': len(resp), 'rise_ms': (i90 - i10) / fs * 1000,
            'overshoot_pct': max(0.0, (rn.max() - 1) * 100), 'settle_ms': (outside[-1] + 1) / fs * 1000 if len(outside) else 0.0,
            'gain': final}


def freq_response(sp, gy, fs, mask):
    x, y = sp[mask], gy[mask]
    if len(x) < fs * 3 or np.std(x) < 5:
        return None
    nper = int(min(len(x) // 4, 2 * fs))
    f, pxy = signal.csd(x, y, fs, nperseg=nper)
    _, pxx = signal.welch(x, fs, nperseg=nper)
    _, coh = signal.coherence(x, y, fs, nperseg=nper)
    H = pxy / pxx
    sel = (f > 0.5) & (f < 100)
    f, H, coh = f[sel], H[sel], coh[sel]
    mag = np.abs(H)
    ref = np.median(mag[f < 3]) if (f < 3).any() else mag[0]
    good = coh > 0.6
    below = np.where(good & (mag < 0.707 * ref) & (f > 2))[0]
    bw = float(f[below[0]]) if len(below) else None
    ph = np.unwrap(np.angle(H))
    lo = good & (f > 2) & (f < 20)
    delay = float(-np.polyfit(2 * np.pi * f[lo], ph[lo], 1)[0] * 1000) if lo.sum() > 3 else None
    return {'f': f, 'mag': mag / ref, 'coh': coh, 'bw_hz': bw, 'delay_ms': delay}


def tracking(sp, gy, fs, mask):
    x, y = sp[mask], gy[mask]
    if len(x) < fs or np.std(x) < 5:
        return None
    err = np.sqrt(np.mean((y - x) ** 2)) / np.sqrt(np.mean(x ** 2)) * 100
    lag = signal.correlation_lags(len(y), len(x))
    c = signal.correlate(y - y.mean(), x - x.mean())
    keep = (lag >= 0) & (lag < 0.1 * fs)
    return {'err_pct': err, 'lag_ms': lag[keep][np.argmax(c[keep])] / fs * 1000}


def coupling(sp, gy, fs, mask):
    # while one axis is driven and the others are commanded ~0: how much do the others move?
    out = {}
    for i in range(3):
        drv = mask & (np.abs(sp[i]) > 50)
        for j in range(3):
            if i == j:
                continue
            q = drv & (np.abs(sp[j]) < 10)
            if q.sum() > 0.5 * fs:
                out[(AX[i], AX[j])] = np.sqrt(np.mean(gy[j][q] ** 2)) / np.sqrt(np.mean(gy[i][q] ** 2)) * 100
    return out


def noise(gy, raw, rc, fs, mask):
    calm = (~mask) & (rc[3] > 1150)
    if calm.sum() < fs * 2:
        return None
    res = {}
    for name, src in (('filtered', gy), ('unfiltered', raw)):
        if src is None:
            continue
        f, p = signal.welch(src[:, calm], fs, nperseg=int(min(calm.sum() // 2, fs)), axis=1)
        res[name] = (f, p)
    f, p = res['filtered']
    hi = f > 50
    peak = [float(f[hi][np.argmax(p[i][hi])]) for i in range(3)]
    res['peak_hz'] = peak
    if 'unfiltered' in res:
        fu, pu = res['unfiltered']
        res['reduction_db'] = [float(10 * np.log10(pu[i][fu > 100].sum() / max(p[i][f > 100].sum(), 1e-12))) for i in range(3)]
    return res


def hints(st, fr, tr, cp, nz):
    h = []
    for a in AX:
        s = st.get(a)
        if s:
            if s['overshoot_pct'] > 20:
                h.append(f'{a}: overshoot {s["overshoot_pct"]:.0f} %: lower P a little or raise D (one step, retest).')
            elif s['overshoot_pct'] < 3 and s['rise_ms'] > 60:
                h.append(f'{a}: slow and no overshoot (rise {s["rise_ms"]:.0f} ms): raise P or feedforward a little.')
            if s['settle_ms'] > 250:
                h.append(f'{a}: settles slowly ({s["settle_ms"]:.0f} ms): check I-term and bounce-back (SNAP), maybe more D.')
        t = tr.get(a)
        if t and t['lag_ms'] > 25:
            h.append(f'{a}: gyro lags the setpoint by {t["lag_ms"]:.0f} ms: filters may be too strong (check the noise plot first).')
    for (i, j), v in cp.items():
        if v > 25:
            h.append(f'coupling {i} -> {j} {v:.0f} %: check centre of gravity, props and motor screws.')
    if nz and 'reduction_db' in nz and min(nz['reduction_db'][:2]) < 10:
        h.append('filters remove little noise on roll/pitch: fine if motors stay cool; otherwise see docs/25-noise-and-filters.md.')
    return h or ['nothing stands out: the tune looks healthy for these manoeuvres.']


def plots(out, st, fr, nz):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    col = {'roll': '#D85A30', 'pitch': '#1D9E75', 'yaw': '#534AB7'}
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for a, s in st.items():
        if s:
            ax.plot(s['t'] * 1000, s['r'] / s['gain'], color=col[a], lw=2, label=f'{a} ({s["windows"]} windows)')
    ax.axhline(1, color='#888', lw=0.8, ls='--')
    ax.set(xlabel='time after the input (ms)', ylabel='gyro / setpoint', title='Step response', ylim=(0, 1.6))
    ax.legend(frameon=False); ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(os.path.join(out, 'step.png'), dpi=130)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for a, r in fr.items():
        if r:
            ax.semilogx(r['f'], 20 * np.log10(r['mag']), color=col[a], lw=2, label=a)
    ax.axhline(-3, color='#888', lw=0.8, ls='--')
    ax.set(xlabel='frequency (Hz)', ylabel='gain (dB)', title='Frequency response, setpoint to gyro', ylim=(-20, 10))
    ax.legend(frameon=False); ax.grid(alpha=0.3, which='both'); fig.tight_layout(); fig.savefig(os.path.join(out, 'frequency.png'), dpi=130)
    if nz:
        fig, ax = plt.subplots(figsize=(7, 3.6))
        for name, ls in (('unfiltered', ':'), ('filtered', '-')):
            if name in nz:
                f, p = nz[name]
                for i, a in enumerate(AX[:2]):
                    ax.semilogy(f, p[i], color=col[a], ls=ls, lw=1.5, label=f'{a} {name}')
        ax.set(xlabel='frequency (Hz)', ylabel='power', title='Gyro noise in calm hover', xlim=(0, min(nz['filtered'][0][-1], 600)))
        ax.legend(frameon=False, ncol=2); ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(os.path.join(out, 'noise.png'), dpi=130)
    plt.close('all')


def fmt(v, f='{:.0f}'):
    return '–' if v is None else f.format(v)


def report(csv, out):
    t, fs, sp, gy, rc, raw = load(csv)
    mask = active_mask(rc, fs)
    st = {a: step_response(sp[i], gy[i], fs, mask) for i, a in enumerate(AX)}
    fr = {a: freq_response(sp[i], gy[i], fs, mask) for i, a in enumerate(AX)}
    tr = {a: tracking(sp[i], gy[i], fs, mask) for i, a in enumerate(AX)}
    cp = coupling(sp, gy, fs, mask)
    nz = noise(gy, raw, rc, fs, mask)
    os.makedirs(out, exist_ok=True)
    plots(out, st, fr, nz)
    L = [f'# Tuning report: {os.path.basename(csv)}', '',
         f'{t[-1]:.0f} s, logged at {fs:.0f} Hz, manoeuvres active {mask.mean() * 100:.0f} % of the time'
         + ('' if raw is not None else ' (no GYRO_SCALED debug: unfiltered noise not available)') + '.', '',
         '| Axis | Rise 10–90 % | Overshoot | Settling ±5 % | Bandwidth −3 dB | Phase delay 2–20 Hz | Tracking error | Lag |',
         '|---|---|---|---|---|---|---|---|']
    for a in AX:
        s, f, r = st[a] or {}, fr[a] or {}, tr[a] or {}
        L.append(f'| {a} | {fmt(s.get("rise_ms"))} ms | {fmt(s.get("overshoot_pct"))} % | {fmt(s.get("settle_ms"))} ms | '
                 f'{fmt(f.get("bw_hz"), "{:.1f}")} Hz | {fmt(f.get("delay_ms"), "{:.1f}")} ms | {fmt(r.get("err_pct"))} % | {fmt(r.get("lag_ms"), "{:.1f}")} ms |')
    if cp:
        L += ['', '**Coupling** (movement of the other axis while one is driven): '
              + ', '.join(f'{i} → {j} {v:.0f} %' for (i, j), v in cp.items())]
    if nz:
        L += ['', '**Noise in calm hover:** highest peak above 50 Hz: '
              + ', '.join(f'{a} {p:.0f} Hz' for a, p in zip(AX, nz['peak_hz']))
              + ('; filters remove ' + ', '.join(f'{a} {v:.0f} dB' for a, v in zip(AX, nz['reduction_db'])) if 'reduction_db' in nz else '')]
    L += ['', '## Hints', ''] + [f'- {x}' for x in hints(st, fr, tr, cp, nz)]
    L += ['', '![Step response](step.png)', '', '![Frequency response](frequency.png)'] + (['', '![Noise](noise.png)'] if nz else [])
    path = os.path.join(out, 'report.md')
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    return path, L


def main():
    ap = argparse.ArgumentParser(description='Tuning report from a blackbox log (scripted manoeuvres)')
    ap.add_argument('log', help='.BBL/.BFL or decoded .csv')
    ap.add_argument('--decoder', default='blackbox_decode')
    ap.add_argument('--out', help='output folder (default: next to the log)')
    a = ap.parse_args()
    csvs = [a.log] if a.log.lower().endswith('.csv') else decode(a.log, a.decoder)
    if not csvs:
        sys.exit('no flights found in the log')
    for c in csvs:
        out = a.out or os.path.splitext(c)[0] + '-tuning'
        if a.out and len(csvs) > 1:
            out = os.path.join(a.out, os.path.basename(os.path.splitext(c)[0]))
        path, lines = report(c, out)
        print('\n'.join(lines[:12]))
        print('...\nwritten:', path)


if __name__ == '__main__':
    main()
