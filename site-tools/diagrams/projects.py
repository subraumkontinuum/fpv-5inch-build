# Usage: python site-tools/diagrams/projects.py [--check]  (run from the repo root; --check: only the order and the table in the docs)
# Needs: matplotlib pyyaml fonttools brotli. The ranking of docs/39-projects-compared.md, drawn from data/projects.yml; writes the points table into that page.
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
D = yaml.safe_load((ROOT / 'data/projects.yml').read_text(encoding='utf-8')); KEYS = [c[0] for c in D['criteria']]; TOP = 2 * (len(KEYS) + 1)
weight = lambda k: 2 if k == 'real' else 1
points = lambda p: sum((p[k] or 0) * weight(k) for k in KEYS); more = lambda p: sum(2 * weight(k) for k in KEYS if p[k] is None)
P = sorted(D['projects'], key=lambda p: (-points(p), -more(p), p['name'] == 'this project')); assert P == D['projects'], 'data/projects.yml is not in order of points'


def table():
    page = ROOT / 'docs/39-projects-compared.md'; s = page.read_text(encoding='utf-8'); sign = {2: '●', 1: '◐', 0: '○', None: '?'}
    rows = ['| | Project | ' + ' | '.join(c[1] for c in D['criteria']) + ' | points | |', '|---|---|' + ':-:|' * len(KEYS) + '---|---|']
    for i, p in enumerate(P):
        name = f"[{p['name']}]({p['source']})" if p['source'] else f"**{p['name']}**"
        rows.append(f"| {i + 1} | {name} | " + ' | '.join(sign[p[k]] for k in KEYS) + f" | {points(p)}" + (f" to {points(p) + more(p)}" if more(p) else '') + f" | {p['note']} |")
    new = re.sub(r'(<!-- table: site-tools/diagrams/projects.py -->\n).*?(<!-- end of table -->)', lambda m: m[1] + '\n'.join(rows) + '\n' + m[2], s, flags=re.S); return page, s, new


def draw():
    import results as R                                               # fonts and colours of the other charts
    plt = R.plt; fig, ax = plt.subplots(figsize=(12.4, 7.0)); n = len(P); x0 = len(KEYS) + 0.4; scale = 5.2 / TOP
    for i, p in enumerate(P):
        me = p['name'] == 'this project'; col = R.NEW if me else R.OLD
        ax.text(-0.95, i - 0.13, p['name'], ha='right', va='center', fontsize=14, color=R.NEW if me else R.INK); ax.text(-0.95, i + 0.25, p['who'], ha='right', va='center', fontsize=11, color=R.SOFT)
        for j, k in enumerate(KEYS):
            v = p[k]
            if v is None:
                ax.text(j, i, '?', ha='center', va='center', fontsize=14, color=R.SOFT); continue
            ax.add_patch(plt.Circle((j, i), 0.27, fc='white', ec=col, lw=1.6))
            if v == 2:
                ax.add_patch(plt.Circle((j, i), 0.27, fc=col, ec=col, lw=1.6))
            elif v == 1:
                from matplotlib.patches import Wedge
                ax.add_patch(Wedge((j, i), 0.27, 90, 270, fc=col, ec='none'))
        a, b = points(p), more(p); ax.barh(i, a * scale, 0.46, left=x0, color=col); b and ax.barh(i, b * scale, 0.46, left=x0 + a * scale, color=col, alpha=0.28); ax.text(x0 + (a + b) * scale + 0.12, i, f'{a}' + (f' to {a + b}' if b else ''), va='center', fontsize=13)
    for j, (k, name, _) in enumerate(D['criteria']):
        ax.text(j - 0.1, -0.72, name + (' (×2)' if k == 'real' else ''), rotation=38, ha='left', va='bottom', fontsize=12.5, color=R.INK)
    ax.text(x0, -0.78, f'points of {TOP}', fontsize=12.5, color=R.SOFT, va='bottom'); ax.axhline(-0.55, color=R.GRID, lw=1.2, xmin=0)
    ax.text(-4.9, n - 0.1, 'full = yes, half = partly, empty = no, ? = not said (pale bar: what it could be)', fontsize=12, color=R.SOFT, va='top')
    ax.set_xlim(-4.9, x0 + 6.4); ax.set_ylim(n + 0.2, -2.75); ax.set_aspect('equal'); ax.axis('off'); fig.subplots_adjust(0.01, 0.01, 0.99, 0.99); R.save(fig, 'projects-ranking.png')


if __name__ == '__main__':
    page, old, new = table()
    if '--check' in sys.argv:
        sys.exit(0 if old == new else 'the table in docs/39-projects-compared.md is not up to date: run site-tools/diagrams/projects.py')
    page.write_text(new, encoding='utf-8'); draw()
