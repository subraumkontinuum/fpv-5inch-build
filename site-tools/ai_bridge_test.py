"""Safety checks of the AI bridge mixer (tools/ai_bridge.py): the pilot always wins."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
from ai_bridge import Mixer

def axes(ail=0, ele=0, thr=-1, rud=0, sa=1, sb=1):
    return [ail, ele, thr, rud, sa, sb, 0.2, -0.3]

m = Mixer(max_pct=30)
t = 100.0
out = m.mix(axes(sb=-1), t); assert out == axes(sb=-1), 'no data, SB up: pass through'
m.set_ai(50, -10, t)
out = m.mix(axes(sb=-1), t); assert out[3] == 0 and out[1] == 0, 'SB up: copilot ignored'
out = m.mix(axes(), t + 0.01); assert abs(out[3] - 0.30) < 1e-9 and abs(out[1] + 0.10) < 1e-9, 'SB down: added, capped at 30 %'
assert out[2] == -1 and out[6:] == [0.2, -0.3], 'throttle and other channels untouched'
out = m.mix(axes(), t + 0.35); assert out[3] == 0 and out[1] == 0, 'copilot silent for 0.3 s: nothing added'
m.set_ai(50, 20, t + 1)
out = m.mix(axes(rud=0.6), t + 1.0); assert out[3] == 0.6 and abs(out[1] - 0.2) < 1e-9, 'pilot on yaw: yaw is the pilot\'s, pitch still added'
m.set_ai(50, 20, t + 1.2)
out = m.mix(axes(rud=0.0), t + 1.2); assert out[3] == 0.0, 'yaw stays with the pilot for 0.5 s after centring'
m.set_ai(50, 20, t + 1.6)
out = m.mix(axes(rud=0.0), t + 1.6); assert abs(out[3] - 0.3) < 1e-9, 'yaw back to the copilot after 0.5 s centred'
m.set_ai(100, 0, t + 2)
out = m.mix(axes(rud=0.2), t + 2); assert out[3] <= 1.0 and abs(out[3] - 0.5) < 1e-9, 'small pilot input plus copilot'
m2 = Mixer(max_pct=30, invert=['ele']); m2.set_ai(0, 20, t)
assert abs(m2.mix(axes(), t)[1] + 0.2) < 1e-9, 'invert option'
print('OK: AI bridge adds only with SB down and fresh data, capped, throttle untouched, pilot overrides')

# hardware loop with stand-ins for pygame (Pocket) and pyvjoy (virtual joystick)
import threading, time, types
from ai_bridge import run
events, plugged = [], [True]
pg = types.ModuleType('pygame'); pg.init = lambda: None; pg.JOYDEVICEREMOVED = 1542
pg.event = types.SimpleNamespace(pump=lambda: None, get=lambda: [events.pop() for _ in range(len(events))])
class Joy:
    def __init__(self, k): pass
    def init(self): pass
    def get_name(self): return 'RadioMaster Pocket Joystick'
    def get_numaxes(self): return 8
    def get_numbuttons(self): return 2
    def get_axis(self, k): return axes(rud=0.1)[k]
    def get_button(self, b): return b == 1
    def get_instance_id(self): return 7
pg.joystick = types.SimpleNamespace(init=lambda: None, quit=lambda: None, get_count=lambda: int(plugged[0]), Joystick=Joy)
written = {}
vj = types.ModuleType('pyvjoy')
for i, n in enumerate(['X', 'Y', 'Z', 'RX', 'RY', 'RZ', 'SL0', 'SL1']): setattr(vj, 'HID_USAGE_' + n, i)
class Dev:
    def __init__(self, d): pass
    def set_axis(self, u, v): written[u] = v
    def set_button(self, b, v): written['b%d' % b] = v
vj.VJoyDevice = Dev
sys.modules['pygame'], sys.modules['pyvjoy'] = pg, vj
m3 = Mixer(max_pct=30); stop = threading.Event()
th = threading.Thread(target=run, args=(m3, stop), daemon=True); th.start()
for _ in range(20): m3.set_ai(40, 0, time.time()); time.sleep(0.01)
stop.set(); th.join(1)
v = lambda x: (x - 1) / 0x7FFF * 2 - 1
assert abs(v(written[3]) - 0.4) < 0.01, ('yaw = pilot 0.1 + copilot 0.3 on vJoy', v(written[3]))
assert abs(v(written[2]) + 1) < 0.01 and written['b2'] is True, 'throttle and buttons copied'
print('OK: hardware loop writes Pocket + copilot to vJoy')

# the Pocket is pulled off USB and plugged in again (e.g. from Serial to Joystick); an old window holds vJoy at first
tries = []
class Busy(Dev):
    def __init__(self, d):
        tries.append(d)
        if len(tries) < 3: raise RuntimeError('device busy')
vj.VJoyDevice = Busy
class Stop(threading.Event):                                    # the pauses of 2 and 3 s last 0.02 s here
    def wait(self, t=None): return super().wait(0.02)
m4 = Mixer(); stop = Stop(); written.clear()
th = threading.Thread(target=run, args=(m4, stop), daemon=True); th.start()
time.sleep(0.2); assert len(tries) == 3 and m4.ready and written[3], 'vJoy opened at the third try'
plugged[0] = False; events.append(types.SimpleNamespace(type=1542, instance_id=7)); time.sleep(0.15)
assert not m4.ready and m4.info['ready'] is False and 'USB' in m4.info['why'], ('page is told', m4.info)
assert written[2] == 1 and written[3] == 0x4000, ('throttle down, yaw in the middle', written)
plugged[0] = True; time.sleep(0.2)
assert m4.ready and abs(v(written[3]) - 0.1) < 0.01, 'found again after plugging in'
stop.set(); th.join(1); assert not th.is_alive()
print('OK: radio plugged in again and a busy vJoy are handled')

# the radio is picked among other game controllers (a gear shifter, a gamepad), never vJoy itself
from ai_bridge import pick_joystick as pick
assert pick([('T500 RS Gear Shift', 2), ('RadioMaster Pocket Joystick', 8)]) == 1
assert pick([('T500 RS Gear Shift', 2), ('vJoy Device', 8), ('STM32 Joystick', 8)]) == 2
assert pick([('T500 RS Gear Shift', 2)]) is None
assert pick([('Xbox Controller', 6), ('Foo', 8)], 'foo') == 1
print('OK: the radio is picked, not a gear shifter or vJoy')

# AI throttle (simulator only): absolute, pilot takes it back by moving the throttle stick or SB up
from ai_bridge import Mixer
m = Mixer()
base = [0.0, 0.0, -0.2, 0.0, 1.0, 1.0, 0.0, 0.0]          # throttle stick at -0.2, SB down
m.set_ai(0, 0, 10.0, 0, thr=10); o = m.mix(list(base), 10.01)
assert abs(o[2] - 0.10) < 1e-6 and m.info['thr'] == 10, ('AI sets the throttle', o[2], m.info)
m.set_ai(0, 0, 10.1, 0); o = m.mix(list(base), 10.11)
assert abs(o[2] + 0.2) < 1e-6, 'no thr from the page: pilot throttle'
m.set_ai(0, 0, 10.2, 0, thr=30); o = m.mix(list(base), 10.21); assert abs(o[2] - 0.30) < 1e-6
moved = list(base); moved[2] = 0.2                            # pilot pushes throttle by 20 % of the travel
m.set_ai(0, 0, 10.3, 0, thr=30); o = m.mix(moved, 10.31)
assert abs(o[2] - 0.2) < 1e-6 and m.info['thr'] is None, 'throttle stick moved: pilot has it'
m.set_ai(0, 0, 10.4, 0, thr=30); o = m.mix(list(base), 10.41)
assert abs(o[2] + 0.2) < 1e-6, 'stays with the pilot until SB goes up'
up = list(base); up[5] = -1.0; m.mix(up, 10.5)
m.set_ai(0, 0, 10.6, 0, thr=30); o = m.mix(list(base), 10.61)
assert abs(o[2] - 0.30) < 1e-6, 'after SB up and down again the AI may take it'
up[2] = -0.2; m.set_ai(0, 0, 10.7, 0, thr=30); o = m.mix(up, 10.71)
assert abs(o[2] + 0.2) < 1e-6, 'SB up: pilot throttle at once'
m.set_ai(0, 0, 10.8, 0, thr=30); o = m.mix(list(base), 11.5)
assert abs(o[2] + 0.2) < 1e-6, 'stale AI data: pilot throttle'
print('OK: AI throttle in the sim, the pilot takes it back with the throttle stick or SB')

# the DLL of the installed vJoy driver replaces the old one of pyvjoy, and a misfit is noticed
from ai_bridge import match_driver
def fake_dll(ver, drv=0x222):
    def match(a, b): a._obj.value, b._obj.value = ver, drv; return int(ver == drv)
    return types.SimpleNamespace(DriverMatch=match)
sdk = types.SimpleNamespace(_vj=fake_dll(0x218))
assert match_driver(sdk) == (False, '218', '222'), 'old DLL of pyvjoy with a new driver is noticed'
assert match_driver(sdk, 'vJoyInterface.dll', load=lambda p: fake_dll(0x222)) == (True, '222', '222'), 'DLL of the driver is used'
print('OK: vJoy DLL and driver are matched')
