"""AI pilot, stage 2: the copilot steers in Liftoff through a virtual joystick.
(Stage 3, the real quad, goes through the radio instead: live_telemetry.py sends A lines to mnvr.lua.)

    Pocket (USB joystick) ──► this bridge ──► vJoy (virtual joystick) ──► Liftoff
                                  ▲
           copilot in the page ───┘  POST /ai {"rud": %, "ele": %}

The bridge copies every channel of the Pocket to vJoy and ADDS the copilot's roll, pitch and yaw, so the
pilot always flies and can override at any time:
  * only while SB is down (channel 6) and the copilot sent something in the last 0.3 s,
  * at most --ai-max % (default 30), throttle is never touched,
  * an axis the pilot moves more than 25 % is left to the pilot alone until it is back in the middle for 0.5 s.

Windows setup (once):
  1. vJoy driver (github.com/BrunnerInnovation/vJoy or jshafer817/vJoy), "Configure vJoy": device 1, 8 axes, 32 buttons.
  2. pip install pygame pyvjoy
  3. python tools/live_telemetry.py --liftoff --vjoy        (--vjoy-show first: which axis moves with which stick)
  4. Liftoff: controller = vJoy Device, calibrate and map the axes like the Pocket before.

Run alone for a mapping check:  python tools/ai_bridge.py --show
"""
import argparse
import threading
import time

# pygame axis index of each channel; EdgeTX "Classic" USB joystick: CH1..CH8 -> X, Y, Z, rX, rY, rZ, slider, dial
DEFAULT_MAP = {'ail': 0, 'ele': 1, 'thr': 2, 'rud': 3, 'sa': 4, 'sb': 5}


def clamp(v, a):
    return max(-a, min(a, v))


class Mixer:
    """Pure mixing logic (no hardware), tested in site-tools/ai_bridge_test.py."""

    def __init__(self, axis_map=None, max_pct=30.0, timeout=0.3, override=0.25, resume=0.5, sb_on=0.5, invert=()):
        self.map = dict(DEFAULT_MAP, **(axis_map or {}))
        self.max = max_pct / 100.0
        self.timeout, self.override, self.resume, self.sb_on = timeout, override, resume, sb_on
        self.invert = set(invert)              # copilot axes whose joystick axis runs the other way
        self.ai = {'ail': 0.0, 'rud': 0.0, 'ele': 0.0, 't': -1e9}
        self.blocked = {'ail': -1e9, 'rud': -1e9, 'ele': -1e9}
        self.lock = threading.Lock()
        self.info = {'active': False, 'rud': 0.0, 'ele': 0.0, 'why': 'no data yet'}

    def set_ai(self, rud, ele, now, ail=0):
        with self.lock:
            self.ai = {'ail': float(ail or 0), 'rud': float(rud or 0), 'ele': float(ele or 0), 't': now}

    def mix(self, axes, now):
        """axes: list of -1..1 from the Pocket. Returns the list for vJoy."""
        out = list(axes)
        with self.lock:
            ai = dict(self.ai)
        sb = axes[self.map['sb']] if len(axes) > self.map['sb'] else -1
        fresh = now - ai['t'] < self.timeout
        active = sb > self.sb_on and fresh
        why = 'steering' if active else ('SB up' if sb <= self.sb_on else 'no copilot data')
        added = {}
        for name in ('ail', 'rud', 'ele'):
            i = self.map[name]
            if i >= len(axes):
                continue
            pilot = axes[i]
            if abs(pilot) > self.override:
                self.blocked[name] = now + self.resume      # pilot is steering this axis
            add = 0.0
            if active and now >= self.blocked[name]:
                add = clamp(ai[name] / 100.0, self.max) * (-1 if name in self.invert else 1)
            elif active:
                why = f'pilot has {name}'
            added[name] = add
            out[i] = clamp(pilot + add, 1.0)
        self.info = {'active': active, 'ail': round(added.get('ail', 0) * 100), 'rud': round(added.get('rud', 0) * 100), 'ele': round(added.get('ele', 0) * 100), 'why': why}
        return out


RADIO_NAMES = ('radiomaster', 'pocket', 'edgetx', 'opentx', 'frsky', 'jumper', 'betafpv', 'tbs', 'tango', 'boxer', 'zorro', 'taranis', 'radio')


def pick_joystick(names_axes, want=None):
    """Index of the radio among the joysticks [(name, axes), ...]: the name given with --vjoy-input,
    else a known radio name, else the first with at least 4 axes. Never vJoy itself. None = not there."""
    cand = [(k, n, a) for k, (n, a) in enumerate(names_axes) if 'vjoy' not in n.lower()]
    if want:
        return next((k for k, n, a in cand if want.lower() in n.lower()), None)
    return next((k for k, n, a in cand if any(r in n.lower() for r in RADIO_NAMES)), None) \
        if any(any(r in n.lower() for r in RADIO_NAMES) for k, n, a in cand) \
        else next((k for k, n, a in cand if a >= 4), None)


def run(mixer, stop, rate=250, show=False, device=1, want=None):
    """Hardware loop: Pocket via pygame -> mixer -> vJoy (Windows)."""
    import os
    os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
    try:
        import pygame
        if not show:
            import pyvjoy  # noqa: F401  (checked here, used below)
    except ImportError as e:
        print(f'ai bridge: {e.name} missing. Windows: install the vJoy driver, then "pip install pygame pyvjoy".')
        if mixer is not None:
            mixer.info = {'active': False, 'rud': 0, 'ele': 0, 'why': f'{e.name} not installed'}
        return
    pygame.init()
    pygame.joystick.init()
    js = None
    listed = None
    while not stop.is_set() and js is None:
        pygame.event.pump()
        sticks = [pygame.joystick.Joystick(k) for k in range(pygame.joystick.get_count())]
        for j in sticks:
            j.init()
        found = [(j.get_name(), j.get_numaxes()) for j in sticks]
        k = pick_joystick(found, want)
        if k is not None:
            js = sticks[k]
        else:
            if found != listed:
                listed = found
                print('ai bridge: joysticks seen: ' + (', '.join(f'"{n}" ({a} axes)' for n, a in found) or 'none'))
                print('ai bridge: waiting for the Pocket as USB joystick (radio: USB Joystick (HID)) …'
                      + (f' looking for "{want}"' if want else ' or name it: --vjoy-input "part of the name"'))
            time.sleep(2)
            pygame.joystick.quit(); pygame.joystick.init()     # see newly plugged devices
    if js is None:
        return
    print(f'ai bridge: input {js.get_name()} ({js.get_numaxes()} axes, {js.get_numbuttons()} buttons)')
    vj = None
    if not show:
        import pyvjoy
        vj = pyvjoy.VJoyDevice(device)
        usages = [pyvjoy.HID_USAGE_X, pyvjoy.HID_USAGE_Y, pyvjoy.HID_USAGE_Z, pyvjoy.HID_USAGE_RX,
                  pyvjoy.HID_USAGE_RY, pyvjoy.HID_USAGE_RZ, pyvjoy.HID_USAGE_SL0, pyvjoy.HID_USAGE_SL1]
        print(f'ai bridge: output vJoy device {device}. In Liftoff pick "vJoy Device" as controller.')
    last_print = 0
    while not stop.is_set():
        pygame.event.pump()
        now = time.time()
        axes = [js.get_axis(k) for k in range(js.get_numaxes())]
        if show:
            if now - last_print > 0.2:
                last_print = now
                print('  '.join(f'{k}:{v:+.2f}' for k, v in enumerate(axes)), end='\r', flush=True)
        else:
            out = mixer.mix(axes, now)
            for k, v in enumerate(out[:8]):
                vj.set_axis(usages[k], int((clamp(v, 1.0) + 1) / 2 * 0x7FFF) + 1)
            for b in range(min(js.get_numbuttons(), 32)):
                vj.set_button(b + 1, js.get_button(b))
        time.sleep(1.0 / rate)


def mixer_from_args(a):
    m = {}
    for part in (a.vjoy_map or '').split(','):
        if '=' in part:
            k, v = part.split('=')
            m[k.strip()] = int(v)
    return Mixer(m, max_pct=a.ai_max, invert=[x for x in (a.vjoy_invert or '').split(',') if x])


def add_args(ap):
    ap.add_argument('--vjoy', action='store_true', help='AI pilot stage 2: Pocket joystick + copilot -> vJoy for Liftoff (Windows)')
    ap.add_argument('--vjoy-input', metavar='NAME', help='part of the radio\'s joystick name, if another game controller is picked (e.g. "Pocket")')
    ap.add_argument('--vjoy-show', action='store_true', help='only print the Pocket joystick axes (mapping check)')
    ap.add_argument('--vjoy-map', help='axis index per channel, e.g. "rud=3,ele=1,sb=5" (default EdgeTX classic)')
    ap.add_argument('--vjoy-invert', help='copilot axes to invert, e.g. "ele" if forward is negative on your joystick')
    ap.add_argument('--ai-max', type=float, default=30, help='most the copilot may add, in %% (default 30)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='AI bridge: Pocket joystick + copilot -> vJoy (see the docstring)')
    add_args(ap)
    ap.add_argument('--show', action='store_true', help='print the joystick axes only')
    a = ap.parse_args()
    stop = threading.Event()
    try:
        run(mixer_from_args(a), stop, show=a.show or a.vjoy_show, want=a.vjoy_input)
    except KeyboardInterrupt:
        stop.set()
