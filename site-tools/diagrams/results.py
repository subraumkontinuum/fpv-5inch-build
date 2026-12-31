# Usage: python site-tools/diagrams/results.py  (run from the repo root)
# Needs: matplotlib pyyaml fonttools brotli. Charts of docs/37-test-results.md, drawn from data/results.yml. Grey = before or without, magenta = with (the colour of the AI everywhere).
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import yaml
from fontTools.ttLib import TTFont
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[2]
D = yaml.safe_load((ROOT / 'data/results.yml').read_text(encoding='utf-8'))
OLD, NEW, INK, SOFT, GRID = '#8D99A6', '#C5107F', '#17212B', '#51606E', '#E3E8ED'
for w in (500,):
    f = TTFont(ROOT / f'site-tools/diagrams/fonts/barlow-semi-condensed-latin-{w}-normal.woff2'); f.flavor = None
    t = Path(tempfile.gettempdir()) / f'barlow-{w}.ttf'; f.save(t); font_manager.fontManager.addfont(str(t))
FAMILY = font_manager.FontProperties(fname=str(Path(tempfile.gettempdir()) / 'barlow-500.ttf')).get_name()
plt.rcParams.update({'font.family': FAMILY, 'font.size': 13, 'font.weight': 500, 'text.color': INK})


def panel(ax, title, names, top, unit=''):
    ax.set_title(title, loc='left', fontsize=16, color=INK, pad=14, x=0)
    ax.set_yticks(range(len(names)), names, fontsize=13.5, color=INK); ax.invert_yaxis(); ax.set_xlim(0, top); ax.tick_params(length=0, colors=SOFT); ax.tick_params(axis='y', colors=INK, pad=8)
    ax.xaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]
    if unit:
        ax.set_xlabel(unit, fontsize=12, color=SOFT, loc='left')


def pair(ax, old, new, label, h=0.32):
    for i, (a, b) in enumerate(zip(old, new)):
        for v, y, c, k in ((a, i - h / 2 - 0.02, OLD, 0), (b, i + h / 2 + 0.02, NEW, 1)):
            lo, hi = v if isinstance(v, list) else (v, v)
            ax.barh(y, hi, h, color=c, alpha=0.4 if lo != hi else 1); lo != hi and ax.barh(y, lo, h, color=c)
            ax.text(hi + ax.get_xlim()[1] * 0.012, y, label(i, k, v), va='center', fontsize=12, color=INK)


def legend(fig, a, b):
    fig.text(0.012, 0.965, '■', color=OLD, fontsize=15, va='center', family='DejaVu Sans', fontweight=400); fig.text(0.032, 0.965, a, fontsize=13.5, va='center')
    x = 0.032 + 0.0078 * len(a) + 0.02; fig.text(x, 0.965, '■', color=NEW, fontsize=15, va='center', family='DejaVu Sans', fontweight=400); fig.text(x + 0.02, 0.965, b, fontsize=13.5, va='center')


def save(fig, name):
    fig.savefig(ROOT / 'docs/images' / name, dpi=130, facecolor='white'); plt.close(fig); print(name)


def memory():
    fig, ax = plt.subplots(1, 2, figsize=(12.4, 5.4)); G, M = D['gate_memory'], D['gate_memory_more']
    for a, d, t in ((ax[0], G, f"{G['flights']} unknown courses, 12 km/h"), (ax[1], M, f"More checks, {M['flights']} courses each")):
        R = d['rows']; panel(a, t, [r['name'] for r in R], d['flights'] * 1.32, 'flights without a mistake'); a.set_xticks(range(0, d['flights'] + 1, 4 if d['flights'] > 8 else 2))
        pair(a, [r['without']['clean'] for r in R], [r['with']['clean'] for r in R], lambda i, k, v, R=R, n=d['flights']: f"{v} of {n}" + (f", {R[i]['with' if k else 'without']['s']:.1f} s" if v else ''))
    legend(fig, 'without memory', 'with gate memory'); fig.tight_layout(rect=(0, 0, 1, 0.94), w_pad=3); save(fig, 'results-memory.png')


def late():
    fig, ax = plt.subplots(1, 2, figsize=(12.4, 5.0)); R = D['what_disturbs_a_network']['rows']; panel(ax[0], 'What throws the first network off', [r[0] for r in R], 118, 'flights lost, percent')
    for i, (_, v) in enumerate(R):
        lo, hi = v if isinstance(v, list) else (v, v); ax[0].barh(i, hi, 0.46, color=OLD, alpha=0.4 if lo != hi else 1); lo != hi and ax[0].barh(i, lo, 0.46, color=OLD)
        ax[0].text(hi + 1.5, i, f'{lo} to {hi} %' if lo != hi else f'{hi} %', va='center', fontsize=12)
    L = D['late_network']['rows']; panel(ax[1], 'The network that learned with delays', [r['name'] for r in L], 118, 'flights lost, percent'); pair(ax[1], [r['old'] for r in L], [r['new'] for r in L], lambda i, k, v: f'{v[0]} to {v[1]} %' if isinstance(v, list) else f'{v} %')
    legend(fig, 'first network', 'network for late sticks and pictures'); fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=3); save(fig, 'results-late-sticks.png')


def laps():
    fig, ax = plt.subplots(1, 2, figsize=(12.4, 4.4), width_ratios=(1.25, 1)); R = D['oval_lap']['rows']; panel(ax[0], 'One lap of the oval, seconds', [r['name'] for r in R], 52)
    for i, r in enumerate(R):
        a, b = r['angle'], r['acro']; ax[0].plot([b, a], [i, i], color=GRID, lw=5, zorder=1, solid_capstyle='round'); same = abs(a - b) < 1
        ax[0].scatter([a], [i], s=120, color=NEW if i else OLD, zorder=3); same or ax[0].scatter([b], [i], s=110, facecolor='white', edgecolor=NEW, linewidth=3, zorder=3)
        ax[0].text(a + 1.8, i, f'{a:.1f}' + (' in Angle and Acro' if a == b else f' in Angle, {b:.1f} in Acro' if same else ' in Angle'), va='center', fontsize=12.5); same or ax[0].text(b - 1.8, i, f'{b:.1f} in Acro', va='center', ha='right', fontsize=12.5)
    ax[0].set_ylim(len(R) - 0.5, -0.5); ax[0].set_xlim(0, 60)
    H = D['hold_position']['rows']; panel(ax[1], 'Hold position: centimetres off', [h['name'] for h in H], 56)
    for i, h in enumerate(H):
        ax[1].barh(i, h['most'], 0.24, color=NEW, alpha=0.3); ax[1].barh(i, h['mostly'], 0.24, color=NEW); ax[1].text(h['most'] + 0.8, i, f"mostly {h['mostly']}, at most {h['most']}", va='center', fontsize=12.5)
    ax[1].set_xlim(0, 74); ax[1].set_xticks([0, 10, 20, 30, 40]); fig.tight_layout(w_pad=3); save(fig, 'results-laps-hold.png')


if __name__ == '__main__':
    memory(); late(); laps()
