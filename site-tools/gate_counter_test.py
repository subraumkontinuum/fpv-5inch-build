"""tools/gate_counter.py with made-up flights through our Liftoff tracks: every gate, one touched, one missed, a reset, any zero point."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import gate_counter as G

D = G.load()


def flight(name, laps=1, off=None, stop=None, shift=(0, 0, 0)):
    """positions 60 times a second at 6 m/s, start on the pad, straight from gate to gate; off = {gate: metres to the side}"""
    s = D['tracks'][name]; way, k = [(s['spawn'][0], 1.6, s['spawn'][1])], 0
    for lap in range(laps):
        for gx, gz, yaw in s['gates']:
            a, o = math.radians(yaw), (off or {}).get(k, 0.3); k += 1
            for d in (-2.5, 2.5):
                way.append((gx + math.sin(a) * d + math.cos(a) * o, 2.2, gz + math.cos(a) * d - math.sin(a) * o))
    if laps > 1 or s['loop']:
        gx, gz, yaw = s['gates'][0]; way += [(gx, 2.2, gz - 2), (gx, 2.2, gz + 3)]
    t, out = 0.0, []
    for a, b in zip(way, way[1:]):
        n = max(1, round(math.dist(a, b) / 0.1))
        out += [(t + i / 60, [a[j] + (b[j] - a[j]) * i / n + shift[j] for j in range(3)]) for i in range(n)]; t += n / 60
    return out[:stop]


def count(*flights):
    c = G.Counter(); said = []
    for f in flights:
        said += [x for x in (c.feed(t, p) for t, p in f) if x]
    return c.info(), said


for name in D['tracks']:
    for shift in ((0, 0, 0), (120, -1.6, -40)):                     # the game's zero point is the track's, or somewhere else
        i, said = count(flight(name, shift=shift)); n = len(D['tracks'][name]['gates'])
        assert i['track'] == name and i['taken'] == n + D['tracks'][name]['loop'] and i['touched'] == i['missed'] == 0 and i['clean'] == 1, (name, shift, i, said)
print('ok: all tracks recognised, every gate counted, lap time taken')
i, said = count(flight('ai-oval', laps=2, off={3: 1.7, 8: 4.0})); assert (i['touched'], i['missed'], i['laps'], i['clean']) == (1, 1, 2, 0), i
print('ok: touched and missed gates')
i, said = count(flight('ai-slalom', stop=520), flight('ai-slalom')); assert i['resets'] == 1 and i['clean'] == 1 and any('reset before gate' in x for x in said), (i, said)
print('ok: reset;', '; '.join(said))

# tools/stick_lag.py: a quad that follows its yaw stick 80 ms later, with a slow start, noise and uneven packets
import random
import stick_lag
random.seed(1)
for late in (0.03, 0.08, 0.15):
    f = lambda t: 0.3 * math.sin(2.1 * t) + 0.2 * math.sin(5.3 * t + 1)
    s = [(i * 0.004, f(i * 0.004)) for i in range(2000)]; r, x, t = [], 0.0, 0.0
    while t < 8:
        dt = random.uniform(0.008, 0.02); t += dt; x += (200 * f(t - late) - x) * min(1, dt / 0.02); r.append((t, x + random.gauss(0, 3)))
    ms, alike = stick_lag.lag_ms(s, r); assert late * 1000 <= ms <= late * 1000 + 40, (late, ms, alike)
    print(f'ok: {late * 1000:.0f} ms and 20 ms of slow start measured as {ms} ms')
assert stick_lag.lag_ms([(i * 0.004, 0.0) for i in range(2000)], r) is None; print('ok: no yaw, no number')
