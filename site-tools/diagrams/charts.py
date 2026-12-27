# Usage: python site-tools/diagrams/charts.py  (run from the repo root)
# Taming stages (values from docs/15-radio.md step 7d) and flight math (docs/24-flight-math.md).
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT = 'docs/images/'
VELOX, ARGUS, TXT, SEC, GRID = '#993C1D', '#534AB7', '#2C2C2C', '#5E5E5E', '#ECECEC'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})


def style(a):
    for s in ['top', 'right']:
        a.spines[s].set_visible(False)
    for s in ['left', 'bottom']:
        a.spines[s].set_color('#cccccc')
    a.tick_params(colors=SEC, labelsize=9)
    a.grid(axis='y', color=GRID, lw=0.8)
    a.set_axisbelow(True)


stages = [1, 2, 3, 4, 5]
thr = {'Velox': [50, 60, 70, 85, 100], 'Argus': [55, 65, 75, 90, 100]}
stk = [60, 70, 80, 90, 100]

# --- taming dial (docs/15-radio.md step 7: Velox input weight 25 offset 75, Argus 23/77, stick 20/80)
import numpy as np
d = np.linspace(-100, 100, 201)
fig, ax = plt.subplots(1, 2, figsize=(10, 4), dpi=160)
ax[0].plot((d + 100) / 2, 25 * d / 100 + 75, color=VELOX, lw=2.2, label='Velox (50 → 100 %)')
ax[0].plot((d + 100) / 2, 23 * d / 100 + 77, color=ARGUS, lw=2.2, label='Argus (≈ 55 → 100 %)')
ax[0].set_title('Max throttle (GV1)', loc='left', color=TXT, fontsize=11, fontweight='bold')
ax[0].set_ylabel('% of full throttle', color=SEC, fontsize=9)
ax[0].legend(frameon=False, fontsize=9, loc='upper left')
ax[1].plot((d + 100) / 2, 20 * d / 100 + 80, color='#0F6E56', lw=2.2, label='both quads (60 → 100 %)')
ax[1].set_title('Stick travel roll/pitch (GV2)', loc='left', color=TXT, fontsize=11, fontweight='bold')
ax[1].set_ylabel('% of full stick', color=SEC, fontsize=9)
ax[1].legend(frameon=False, fontsize=9, loc='upper left')
for a in ax:
    style(a)
    a.set_xticks([0, 25, 50, 75, 100])
    a.set_xticklabels(['fully left', '¼', 'middle', '¾', 'fully right'])
    a.set_xlabel('dial S1', color=SEC, fontsize=9)
    a.set_ylim(0, 112)
fig.suptitle('Taming dial S1 on the radio: stepless, also in flight, announced every 5 %', x=0.01, ha='left', color=TXT, fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(OUT + 'taming-dial.png', facecolor='white')
plt.close()

# --- flight math (Velox, measured 676 g)
fig, ax = plt.subplots(1, 2, figsize=(10, 4), dpi=160)
speed = [75, 95, 110, 130, 150]
ax[0].bar(stages, speed, 0.6, color=VELOX)
for s, v in zip(stages, speed):
    ax[0].text(s, v + 3, f'≈ {v}', ha='center', color=TXT, fontsize=8)
ax[0].set_xticks(stages)
ax[0].set_xticklabels(['fully left\n50 %', '¼\n≈ 62 %', 'middle\n75 %', '¾\n≈ 88 %', 'fully right\n100 %'])
ax[0].set_ylabel('km/h', color=SEC, fontsize=9)
ax[0].set_ylim(0, 170)
ax[0].set_title('Velox top speed per dial position (estimate)', loc='left', color=TXT, fontsize=11, fontweight='bold')
styles = ['Pure hover\n(measured)', 'Hover +\ncruising', 'Relaxed\nfreestyle', 'Hard\nfreestyle']
amps = [5.2, 6.5, 15, 25]
mins = [12, 9.5, 4, 2.5]
ax[1].bar(range(4), mins, 0.55, color=['#0F6E56', '#0F6E56', '#854F0B', VELOX])
for i, (m, a_) in enumerate(zip(mins, amps)):
    ax[1].text(i, m + 0.25, f'≈ {m} min\n{a_} A', ha='center', color=TXT, fontsize=8)
ax[1].set_xticks(range(4))
ax[1].set_xticklabels(styles)
ax[1].set_ylabel('minutes (1300 mAh, 80 % usable)', color=SEC, fontsize=9)
ax[1].set_ylim(0, 14.5)
ax[1].set_title('Velox flight time by flying style', loc='left', color=TXT, fontsize=11, fontweight='bold')
for a in ax:
    style(a)
fig.suptitle('Flight math, Velox 5in (676 g, 470 g dry, 6S 1300 mAh, 1950 KV); the Argus will be measured the same way', x=0.01, ha='left', color=TXT, fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(OUT + 'flight-math.png', facecolor='white')
plt.close()
print('charts written')
