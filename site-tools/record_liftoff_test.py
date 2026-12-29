"""End-to-end test of tools/record_liftoff.py without Windows: a simulated Liftoff (UDP packets) and a simulated pilot who does what
the voice asks for, through the real bridge loop with stand-ins for pygame and pyvjoy. Then the same pilot in ACRO, and a reset."""
import json, math, os, random, socket, struct, sys, threading, time, types, zipfile
from pathlib import Path
TOOLS = Path(__file__).resolve().parent.parent / 'tools'
sys.path.insert(0, str(TOOLS))
import ai_bridge, live_telemetry as lt
import record_liftoff as R
ORIGINAL = lt.liftoff_parse, lt.status_line, ai_bridge.Mixer.mix

FAST = 12.0                                                    # the test runs 12 times faster than real life
real_time, real_perf, real_sleep = time.time, time.perf_counter, time.sleep
T0, P0 = real_time(), real_perf()
time.time = lambda: T0 + (real_time() - T0) * FAST
time.perf_counter = lambda: P0 + (real_perf() - P0) * FAST
time.sleep = lambda s: real_sleep(s / FAST)

sticks = [0.0, 0.0, -1.0, 0.0, 1.0, -1.0, 0.0, 0.0]            # roll, pitch, throttle, yaw, SA, SB, ...
seen = []                                                      # what reached "vJoy"
pg = types.ModuleType('pygame'); pg.init = lambda: None; pg.event = types.SimpleNamespace(pump=lambda: None, get=lambda: [])
Joy = type('Joy', (), {'__init__': lambda s, k: None, 'init': lambda s: None, 'get_name': lambda s: 'Radiomaster Pocket Joystick', 'get_numaxes': lambda s: 8,
                       'get_numbuttons': lambda s: 2, 'get_axis': lambda s, k: sticks[k], 'get_button': lambda s, b: False, 'get_instance_id': lambda s: 1})
pg.joystick = types.SimpleNamespace(init=lambda: None, quit=lambda: None, get_count=lambda: 1, Joystick=Joy)
vj = types.ModuleType('pyvjoy')
for i, n in enumerate(['X', 'Y', 'Z', 'RX', 'RY', 'RZ', 'SL0', 'SL1']): setattr(vj, 'HID_USAGE_' + n, i)
vj.VJoyDevice = type('Dev', (), {'__init__': lambda s, d: None, 'set_axis': lambda s, u, v: seen.append(u), 'set_button': lambda s, b, v: None})
sys.modules['pygame'], sys.modules['pyvjoy'] = pg, vj
coaches = []
Real = R.Coach
class Spy(Real):
    def __init__(self, say): super().__init__(say); coaches.append(self)
R.Coach = Spy


def world(stop, acro=False, reset_at=None):
    """Simple quad plus pilot; packets 100 times a second to UDP 9001, as Liftoff sends them."""
    sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    pos, vel, roll, pitch, yaw, ts, last, phase, did, was = [5.0, 1.6, 0.0], [0.0] * 3, 0.0, 0.0, 0.0, 0.0, time.perf_counter(), 0.0, False, ''
    while not stop.is_set():
        real_sleep(0.01 / FAST)
        now = time.perf_counter(); dt = min(0.05, now - last); last = now; ts += dt
        c = coaches[-1] if coaches else None
        step = c.step if c else 'start'
        if step != was: was, phase = step, 0.0
        phase += dt
        level = acro and c and c.acro_told                     # the pilot switches to LEVEL once he is told
        hold = max(-1, min(1, -0.4 + 0.5 * (3 - pos[1]) - 0.4 * vel[1])) if step != 'start' or phase > 2 else -1.0
        r = p = y = 0.0
        k = int(phase // 4); on = phase % 4
        if phase > 2 or step != 'start':
            if step == 'throttle': hold = 1.0 if on < 0.5 else -1.0 if on < 1.0 else hold
            if step == 'pitch' and on < 1: p = (-1) ** k
            if step == 'roll' and on < 1: r = (-1) ** k
            if step == 'yaw' and on < 1: y = 1.0
            if step == 'fast' and phase % 9 < 4: p = 1.0
        sticks[0], sticks[1], sticks[2], sticks[3] = r, p, hold, y
        rate = 1 - math.exp(-dt / 0.12)
        if acro and not level: roll += r * 200 * dt * 0.3; pitch += p * 200 * dt * 0.3
        else: roll += (r * 45 - roll) * rate; pitch += (p * 45 - pitch) * rate
        yaw += y * 200 * dt
        a = 9.81 * (hold + 1) / 0.6 * (1 if (acro and not level) else 1)
        ax, az = a * math.sin(math.radians(roll)), a * math.sin(math.radians(pitch))
        ay = a * math.cos(math.radians(roll)) * math.cos(math.radians(pitch)) - 9.81
        vel = [vel[0] + (ax - 0.5 * vel[0]) * dt, vel[1] + (ay - 0.3 * vel[1]) * dt, vel[2] + (az - 0.5 * vel[2]) * dt]
        pos = [pos[i] + vel[i] * dt for i in range(3)]
        if pos[1] < 1.6: pos[1], vel = 1.6, [0.0] * 3
        if reset_at and not did and step == reset_at and phase > 5: did, pos, vel, ts = True, [5.0, 1.6, 0.0], [0.0] * 3, 0.0
        cr, sr, cp, sp = math.cos(math.radians(roll) / 2), math.sin(math.radians(roll) / 2), math.cos(math.radians(pitch) / 2), math.sin(math.radians(pitch) / 2)
        q = [sp * cr, 0.0, -sr * cp, cp * cr]
        sk.sendto(struct.pack('<20f', ts, *pos, *q, *vel, 0, 0, 0, (hold + 1) / 2, y, p, r, 0.9, 15.8) + bytes([4]) + struct.pack('<4f', *[9000.0] * 4), ('127.0.0.1', 9001))
    sk.close()


def fly(**k):
    lt.liftoff_parse, lt.status_line, ai_bridge.Mixer.mix = ORIGINAL
    coaches.clear()
    stop = threading.Event()
    th = threading.Thread(target=world, args=(stop,), kwargs=k, daemon=True); th.start()
    path = R.main()
    stop.set(); th.join()
    z = zipfile.ZipFile(path); info = json.loads(z.read('info.json')); rows = z.read(z.namelist()[0]).decode().splitlines()
    z.close(); os.remove(path)
    return info, rows, coaches[-1]


before = set(TOOLS.glob('telemetry-*.csv'))
try:
    info, rows, c = fly()
    assert all(ok for ok, _ in info['check']), info['check']
    assert c.acro_told == 0 and len(rows) > 3000 and rows[0].startswith('t,step,n,ts,px')
    assert {r.split(',')[1] for r in rows[1:]} >= {s[0] for s in R.STEPS}, 'every exercise is marked in the file'
    print('OK: whole recording flown, all checks good')
    info, rows, c = fly(acro=True, reset_at='roll')
    assert c.acro_told == 1 and all(ok for ok, _ in info['check']), (c.acro_told, info['check'])
    print('OK: ACRO is noticed, a reset repeats the exercise')
finally:
    for f in set(TOOLS.glob('telemetry-*.csv')) - before: f.unlink()
