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
import math, argparse
import collections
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
        self.ai = {'ail': 0.0, 'rud': 0.0, 'ele': 0.0, 'thr': None, 't': -1e9}
        self.thr_ref = None                    # pilot's throttle stick when the AI took the throttle
        self.thr_pilot = False                 # pilot moved the throttle stick: his until SB goes up
        self.blocked = {'ail': -1e9, 'rud': -1e9, 'ele': -1e9}
        self.lock = threading.Lock()
        self.ready = False                     # vJoy open and written (set by run)
        self.info = {'active': False, 'rud': 0.0, 'ele': 0.0, 'why': 'no data yet'}
        self.sent = collections.deque(maxlen=3000)      # (time, yaw stick) as it went to the game, for stick_lag.py

    def set_ai(self, rud, ele, now, ail=0, thr=None):
        """thr: throttle stick in % (-100 low .. 100 high), only in the simulator (vJoy); None = throttle stays the pilot's."""
        with self.lock:
            self.ai = {'ail': float(ail or 0), 'rud': float(rud or 0), 'ele': float(ele or 0),
                       'thr': None if thr is None else max(-100.0, min(100.0, float(thr))), 't': now}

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
        # throttle (simulator only): the AI sets it absolutely; moving the throttle stick by more than 15 % of its travel
        # from where it was when the AI took it, or SB up, gives it back to the pilot at once
        ti, thr_ai = self.map.get('thr', 2), ai.get('thr')
        added_thr = None
        if sb <= self.sb_on:
            self.thr_ref, self.thr_pilot = None, False
        elif ti < len(axes):
            if active and thr_ai is not None and not self.thr_pilot:
                if self.thr_ref is None:
                    self.thr_ref = axes[ti]
                if abs(axes[ti] - self.thr_ref) > 0.3:          # 15 % of the travel (-1..1)
                    self.thr_pilot = True
                    why = 'pilot has thr'
                else:
                    out[ti] = clamp(thr_ai / 100.0, 1.0)
                    added_thr = round(thr_ai)
            elif not active:
                self.thr_ref = None
        blocked = [n for n in ('ail', 'rud', 'ele') if now < self.blocked[n]] + (['thr'] if self.thr_pilot else [])
        self.info = {'ready': self.ready, 'sb': sb > self.sb_on, 'max': round(self.max * 100), 'blocked': blocked, 'thr': added_thr, 'active': active, 'ail': round(added.get('ail', 0) * 100), 'rud': round(added.get('rud', 0) * 100), 'ele': round(added.get('ele', 0) * 100), 'why': why}
        self._report('pilot thr' if why == 'pilot has thr' else 'pilot' if why.startswith('pilot') else why, now)
        return out

    def _report(self, why, now):
        """One line in the tool's window whenever the copilot's state changes (at most twice a second)."""
        last = getattr(self, '_last', None)
        if why != last and now - getattr(self, '_lastT', 0) > 0.5:
            self._last, self._lastT = why, now
            hint = {'steering': 'AI steers along', 'SB up': 'SB is up: flip SB down to let the AI steer',
                    'no copilot data': 'nothing from the page: copilot Start pressed and "steer for real" ticked?',
                    'pilot': 'you are steering (stick > 25 %): the AI waits until that stick is back in the middle',
                    'pilot thr': 'you moved the throttle stick: throttle is yours until SB goes up'}.get(why, why)
            print(f'\nai bridge: {hint}', flush=True)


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


def say(text):
    print(f'\nai bridge: {text}', flush=True)               # new line first: the window's status line has none


def _off(mixer, why):
    """Tell the page that nothing reaches the game, and why."""
    if mixer is not None:
        mixer.ready = False
        mixer.info = {'active': False, 'ready': False, 'rud': 0, 'ele': 0, 'why': why}


def find_radio(pygame, stop, mixer=None, want=None):
    """Wait until the radio is there as a USB joystick; None when the tool stops."""
    listed = None
    while not stop.is_set():
        pygame.event.pump()
        sticks = [pygame.joystick.Joystick(k) for k in range(pygame.joystick.get_count())]
        for j in sticks:
            j.init()
        found = [(j.get_name(), j.get_numaxes()) for j in sticks]
        k = pick_joystick(found, want)
        if k is not None:
            return sticks[k]
        if found != listed:
            listed = found
            say('joysticks seen: ' + (', '.join(f'"{n}" ({a} axes)' for n, a in found) or 'none'))
            say('WAITING for the Pocket: plug it in and choose "USB Joystick (HID)" on its screen, not Serial'
                + (f' (looking for "{want}")' if want else ''))
            _off(mixer, 'no radio: Pocket on USB as "USB Joystick (HID)"')
        stop.wait(2)
        pygame.joystick.quit(); pygame.joystick.init()         # see newly plugged devices
    return None


def unplugged(pygame, js):
    """True when the radio was pulled off USB. Reading all events also keeps the queue from filling up."""
    kind = getattr(pygame, 'JOYDEVICEREMOVED', None)
    return any(e.type == kind and e.instance_id == js.get_instance_id() for e in pygame.event.get())


def run(mixer, stop, rate=250, show=False, device=1, want=None):
    """Hardware loop: Pocket via pygame -> mixer -> vJoy (Windows). Radio pulled off or plugged in later: it is found again."""
    import os
    os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
    try:
        import pygame
        if not show:
            import pyvjoy  # noqa: F401  (checked here, used below)
    except (ImportError, OSError, SystemExit) as e:             # pyvjoy leaves with SystemExit when its DLL does not load
        name = getattr(e, 'name', None)
        say(f'{name} missing. Windows: install the vJoy driver, then "pip install pygame pyvjoy".' if name else f'vJoy does not load: {e}')
        _off(mixer, f'{name} not installed' if name else 'vJoy does not load')
        return
    pygame.init()
    pygame.joystick.init()
    vj = usages = None
    bad_axes = set()
    last_print = 0
    while not stop.is_set():
        js = find_radio(pygame, stop, mixer, want)
        if js is None:
            return
        say(f'input {js.get_name()} ({js.get_numaxes()} axes, {js.get_numbuttons()} buttons)')
        told = False
        while not show and vj is None:
            vj, usages = open_vjoy(device, mixer, quiet=told)
            told = True
            if vj is None and stop.wait(3):                     # try again: an old window may have been closed
                return
        if not show:
            mixer.ready = True
            say(f'output vJoy device {device}. In Liftoff pick "vJoy Device" as controller. READY')
        while not stop.is_set():
            if unplugged(pygame, js):
                say('the radio is gone from USB')
                if not show:
                    for k, u in enumerate(usages[:8]):          # throttle down, the rest in the middle
                        if k not in bad_axes:
                            vj.set_axis(u, 1 if k == mixer.map['thr'] else 0x4000)
                pygame.joystick.quit(); pygame.joystick.init()
                break
            now = time.time()
            axes = [js.get_axis(k) for k in range(js.get_numaxes())]
            if show:
                if now - last_print > 0.2:
                    last_print = now
                    print('  '.join(f'{k}:{v:+.2f}' for k, v in enumerate(axes)), end='\r', flush=True)
            else:
                out = mixer.mix(axes, now)
                if len(out) > mixer.map['rud']:
                    mixer.sent.append((time.perf_counter(), out[mixer.map['rud']]))
                for k, v in enumerate(out[:8]):
                    if k in bad_axes:
                        continue
                    try:
                        vj.set_axis(usages[k], int((clamp(v, 1.0) + 1) / 2 * 0x7FFF) + 1)
                    except Exception as e:                      # axis switched off in "Configure vJoy"
                        bad_axes.add(k)
                        say(f'vJoy axis {k} not writable ({e.__class__.__name__}): tick all 8 axes in "Configure vJoy"')
                for b in range(min(js.get_numbuttons(), 32)):
                    vj.set_button(b + 1, js.get_button(b))
            time.sleep(1.0 / rate)


def installed_dll():
    """vJoyInterface.dll that came with the installed driver, or None."""
    import os
    import sys
    arch = 'x64' if sys.maxsize > 2 ** 32 else 'x86'
    for var in ('ProgramW6432', 'ProgramFiles', 'ProgramFiles(x86)'):
        p = os.path.join(os.environ.get(var) or '', 'vJoy', arch, 'vJoyInterface.dll')
        if os.environ.get(var) and os.path.isfile(p):
            return p
    return None


def match_driver(sdk, dll=None, load=None):
    """pyvjoy brings its own vJoyInterface.dll (2.1.8). With a newer driver (2.2.2) it opens the device and reports every
    write as good, but no axis moves. So use the DLL of the installed driver. Returns (fits, dll version, driver version)."""
    import ctypes
    if dll:
        try:
            sdk._vj = (load or ctypes.cdll.LoadLibrary)(dll)
        except OSError as e:
            say(f'{dll} does not load ({e}), using the one of pyvjoy')
    a, b = ctypes.c_ushort(), ctypes.c_ushort()
    fits = bool(sdk._vj.DriverMatch(ctypes.byref(a), ctypes.byref(b)))
    return fits, f'{a.value:x}', f'{b.value:x}'


def open_vjoy(device, mixer=None, quiet=False):
    """vJoy device and its 8 axis usages, or (None, None) with a hint why."""
    try:
        import pyvjoy
        if hasattr(pyvjoy, '_sdk'):
            fits, dll, drv = match_driver(pyvjoy._sdk, installed_dll())
            if not fits and not quiet:
                say(f'WARNING: vJoy DLL {dll} and driver {drv} do not fit, the axes may stay still. Check with --vjoy-test and joy.cpl; '
                    'reinstall vJoy if they do not move')
        vj = pyvjoy.VJoyDevice(device)
    except Exception as e:
        why = e.__class__.__name__
        if not quiet:
            say(f'cannot use vJoy device {device} ({why}: {e}). Trying again every 3 s.')
            print('  - no other program may hold device %d: close old black windows of this tool' % device)
            print('  - "Configure vJoy": device %d ticked (Enable vJoy), 8 axes, then Apply' % device)
            print('  - driver and pyvjoy fit: vJoy 2.1.9 / 2.2.x from github.com/BrunnerInnovation/vJoy')
        _off(mixer, f'vJoy: {why}, close old black windows')
        return None, None
    usages = [pyvjoy.HID_USAGE_X, pyvjoy.HID_USAGE_Y, pyvjoy.HID_USAGE_Z, pyvjoy.HID_USAGE_RX,
              pyvjoy.HID_USAGE_RY, pyvjoy.HID_USAGE_RZ, pyvjoy.HID_USAGE_SL0, pyvjoy.HID_USAGE_SL1]
    return vj, usages


def vjoy_test(device=1, stop=None, seconds=3.0):
    """Move each vJoy axis end to end in turn, without the radio: shows in "vJoy Monitor" and in Liftoff's calibration."""
    vj, usages = open_vjoy(device)
    if vj is None:
        return False
    print(f'vJoy test: moving the 8 axes of device {device} one after another, Ctrl+C to stop')
    k = 0
    while stop is None or not stop.is_set():
        t0 = time.time()
        print(f'  axis {k} ({["X", "Y", "Z", "rX", "rY", "rZ", "slider", "dial"][k]})', flush=True)
        while time.time() - t0 < seconds:
            v = math.sin((time.time() - t0) / seconds * 2 * math.pi)
            for i, u in enumerate(usages):
                try:
                    vj.set_axis(u, int(((v if i == k else 0.0) + 1) / 2 * 0x7FFF) + 1)
                except Exception:
                    pass
            time.sleep(0.02)
        k = (k + 1) % 8
    return True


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
    ap.add_argument('--vjoy-test', action='store_true', help='move the vJoy axes by themselves (no radio): check that Liftoff and "vJoy Monitor" see them')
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
