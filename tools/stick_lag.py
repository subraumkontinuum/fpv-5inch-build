"""How late does the quad follow the sticks? Compares the yaw stick sent to the game with the turn rate that comes back.

Used by live_telemetry.py --liftoff --vjoy (state['stick_lag'], in ms) and by record_liftoff.py. The number is the whole way there and
back: vJoy, the game reading its controller, the quad starting to turn, telemetry. Needs some yaw movement, otherwise None.
"""
import time
from bisect import bisect_right

STEP = 0.01                                                      # seconds between two compared points


def lag_ms(sticks, rates, most=0.3):
    """sticks, rates: [(time in s, value)] of the last seconds, same clock. (milliseconds, how alike 0..1), or None."""
    if len(sticks) < 20 or len(rates) < 20:
        return None
    t0, t1 = max(sticks[0][0], rates[0][0]) + most, min(sticks[-1][0], rates[-1][0])
    n = int((t1 - t0) / STEP)
    if n < 100:
        return None

    def at(rows, start, count):                                  # the value that held at each point in time
        ts = [r[0] for r in rows]
        return [rows[max(0, bisect_right(ts, start + i * STEP) - 1)][1] for i in range(count)]
    k = int(most / STEP)
    s, r = at(sticks, t0 - most, n + k), at(rates, t0, n)
    mr = sum(r) / n
    r = [x - mr for x in r]
    rr = sum(x * x for x in r)
    if rr <= 0 or max(s) - min(s) < 0.08:
        return None
    best = []
    for lag in range(k + 1):
        a = s[k - lag:k - lag + n]
        m = sum(a) / n
        aa = sum((x - m) ** 2 for x in a)
        best.append(abs(sum((x - m) * y for x, y in zip(a, r))) / (aa * rr) ** 0.5 if aa > 0 else 0.0)
    top = max(best)
    return (round(best.index(top) * STEP * 1000), top) if top > 0.7 else None


def watch(sticks, turns, state, stop, seconds=8, every=2):
    """in its own thread: keeps state['stick_lag'] up to date. turns: [(time, (rate, rate, rate))], the axis that fits the yaw stick counts"""
    while not stop.wait(every):
        since = time.perf_counter() - seconds
        s, r = [x for x in list(sticks) if x[0] > since], [x for x in list(turns) if x[0] > since]
        got = [g for g in (lag_ms(s, [(t, v[k]) for t, v in r]) for k in range(3)) if g]
        if got:
            ms, old = max(got, key=lambda g: g[1])[0], state.get('stick_lag')
            state['stick_lag'] = ms if old is None else round(0.7 * old + 0.3 * ms)
            if old is None:
                print(f'\nThe quad follows the sticks after {ms} ms')
