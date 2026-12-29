#!/usr/bin/env python3
"""Picture for README and docs: the trained network (ai/models/policy.onnx) on the five courses, from above, and what it sees.

  python site-tools/network_plot.py            needs torch, onnxruntime, matplotlib
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import onnxruntime as ort
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ai'))
from gamesim import COURSES, NAMES, Sim  # noqa: E402

INK, MUTE, BG, AI, GATE = '#e8ecee', '#98a3a8', '#15191b', '#ff5cf0', '#f0701c'
TITLE = {'straight': 'Four in a row', 'slalom': 'Slalom', 'hills': 'Up and down (from the side)', 'oval': 'Oval', 'race': 'Race track'}
net = ort.InferenceSession(str(ROOT / 'ai/models/policy.onnx'))
runs = {}
for k in NAMES:
    s = Sim(1, randomise=False, course=k, craft='velox', seed=4, seconds=60); path, masks, passed, hit = [], [], 0, 0
    for i in range(60 * 30 - 1):
        m, v = s.obs(); path.append(s.pos[0].tolist()); masks.append(m[0, -1].numpy().copy())
        _, _, over, info = s.step(torch.from_numpy(net.run(None, {'mask': m.numpy().astype(np.float32), 'vec': v.numpy()})[0])); passed += int(info['got'][0]); hit += int(info['crash'][0] | info['gone'][0])
        if over[0] or COURSES[k][0] and passed > len(COURSES[k][1]):
            break
    runs[k] = (np.array(path), masks, passed, hit); print(k, passed, 'gates,', hit, 'lost,', round(len(path) / 30, 1), 's')

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK})
fig = plt.figure(figsize=(12, 6.6), facecolor=BG); grid = fig.add_gridspec(2, 1, height_ratios=[4.3, 1], hspace=0.22, left=0.03, right=0.97, top=0.9, bottom=0.03)
top = grid[0].subgridspec(1, 3, width_ratios=[1.25, 1, 1.45], wspace=0.08); left = top[0].subgridspec(3, 1, hspace=0.45)
axes = {k: fig.add_subplot(a) for k, a in zip(['straight', 'slalom', 'hills', 'oval', 'race'], [left[0], left[1], left[2], top[1], top[2]])}
for k, ax in axes.items():
    p, _, n, _ = runs[k]; ax.set_facecolor(BG); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(f'{TITLE[k]}: {n} gates', loc='left', color=INK, fontsize=10.5)
    flat = k in ('straight', 'slalom', 'hills'); xy = (lambda q: (q[..., 2], q[..., 1] if k == 'hills' else -q[..., 0])) if flat else (lambda q: (q[..., 0], q[..., 2]))
    ax.plot(*xy(p), color=AI, lw=2, solid_capstyle='round', zorder=3); ax.plot(*xy(p[0]), 'o', color=INK, ms=5, zorder=4)
    for x, y, z, yaw in COURSES[k][1]:
        a, b = (np.array([x, y - 1.1, z]), np.array([x, y + 1.1, z])) if k == 'hills' else (np.array([x - 1.1 * np.cos(yaw), y, z + 1.1 * np.sin(yaw)]), np.array([x + 1.1 * np.cos(yaw), y, z - 1.1 * np.sin(yaw)]))
        q = xy(np.stack([a, b])); ax.plot(*q, color=GATE, lw=4, solid_capstyle='butt', zorder=2)
    ax.margins(0.06)
strip = grid[1].subgridspec(1, 7, wspace=0.08); m = runs['race'][1]; t0 = 150
for i in range(7):
    ax = fig.add_subplot(strip[i]); ax.imshow(m[t0 + i * 9], cmap=matplotlib.colors.ListedColormap(['#22282b', AI]), interpolation='nearest', aspect=0.75); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    if i == 0:
        ax.set_title('All it sees of the race track: 64 × 48 points, gate colour or not (every 0.3 s)', loc='left', fontsize=10.5, color=INK)
fig.text(0.03, 0.955, 'The trained network flies all five courses', fontsize=14, fontweight='bold'); fig.text(0.97, 0.957, 'magenta: flight path    orange: gates    dot: start', fontsize=10, color=MUTE, ha='right')
fig.savefig(ROOT / 'docs/images/ai-network-flights.png', dpi=110, facecolor=BG)
