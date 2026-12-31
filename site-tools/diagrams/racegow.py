# Usage: python site-tools/diagrams/racegow.py  (run from the repo root)
# Needs: matplotlib pyyaml fonttools brotli and node. Draws the RaceGOW tracks of the built-in simulator with the line the page works out: docs/images/racegow-tracks.png.
import json
import subprocess
from pathlib import Path

import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.mplot3d.art3d import Line3DCollection

import results as R

html = (R.ROOT / 'tools/live_telemetry.html').read_text(encoding='utf-8'); a = html.index('<script id="gs-line">') + 21; b = html.index('const GOW ='); c = html.index('const ownTrack ='); u = 0.61
js = 'const window = {}, COURSES = {};\n' + html[a:html.index('</script>', a)] + '\n' + html[b:c] + f"""
const o = {{}}; for (const k in COURSES) {{ const G = LINE.build(COURSES[k].T, {u}), L = LINE.find(G); o[k] = {{name: COURSES[k].name, by: COURSES[k].by, pipes: G.pipes, pass: G.pass, P: L.P, v: L.v, T: L.T, len: L.len}}; }} console.log(JSON.stringify(o));"""
T = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
fig = R.plt.figure(figsize=(14.5, 6.2)); cmap = LinearSegmentedColormap.from_list('v', ['#F3A8D3', R.NEW, '#5E0039'])
view = {'gow-1': (24, -62), 'gow-2': (24, -128), 'gow-7': (30, -112)}
for i, (k, t) in enumerate(T.items()):
    ax = fig.add_axes([0.005 + i * 0.33, 0.05, 0.33, 0.80], projection='3d', computed_zorder=False); P = np.array(t['P'])[:, [0, 2, 1]]; v = np.array(t['v']); Q = np.vstack([P, P[:1]])
    ax.add_collection3d(Line3DCollection([[np.array(p)[[0, 2, 1]] for p in q] for q in t['pipes']], colors=R.INK, linewidths=4, capstyle='round', zorder=2))
    ax.add_collection3d(Line3DCollection(np.stack([Q[:-1], Q[1:]], 1), colors=cmap(np.clip((v - 0.8) / 3.4, 0, 1)), linewidths=2.4, zorder=3))
    ax.add_collection3d(Line3DCollection([[[x, y, 0], [x2, y2, 0]] for g in np.arange(-1.5, 1.6, 0.5) for x, y, x2, y2 in ((g, -1.5, g, 1.5), (-1.5, g, 1.5, g))], colors=R.GRID, linewidths=0.8, zorder=1))
    n = np.array(t['pass'][0]['c'])[[0, 2, 1]]; d = np.array(t['pass'][0]['n'])[[0, 2, 1]]; ax.quiver(*(n - 0.55 * d), *(0.4 * d), color=R.INK, lw=2, arrow_length_ratio=0.4, zorder=4)
    r = 1.15 if k != 'gow-7' else 1.75; ax.set_xlim(-r, r); ax.set_ylim(-r, r); ax.set_zlim(0, 2 * r * 0.72); ax.set_box_aspect((1, 1, 0.72), zoom=1.45); ax.view_init(*view[k]); ax.set_axis_off()
    x = 0.02 + i * 0.33; fig.text(x, 0.95, 'Track ' + k[4:], fontsize=20, color=R.INK); fig.text(x, 0.905, t['by'], fontsize=12.5, color=R.SOFT); fig.text(x, 0.035, f"{len(t['pass'])} openings, {t['len']:.0f} m a lap", fontsize=13.5, color=R.INK)
s = fig.add_axes([0.855, 0.965, 0.09, 0.018]); s.imshow(np.linspace(0, 1, 60)[None], aspect='auto', cmap=cmap); s.axis('off'); fig.text(0.848, 0.974, 'slow', ha='right', va='center', fontsize=12, color=R.SOFT); fig.text(0.952, 0.974, 'fast', va='center', fontsize=12, color=R.SOFT)
R.save(fig, 'racegow-tracks.png')
