"""Record how the Liftoff quad flies, so the AI can be trained on it. Start it with "Record Liftoff.bat".

It runs the vJoy bridge like "Liftoff AI.bat" (AI off, no page), saves every telemetry packet together with the sticks, and talks
the pilot through six short exercises. At the end it checks the recording and packs it: liftoff-recording-<date>.zip, same folder.
Ctrl+C stops earlier and keeps what is there. Spoken in English or German, whichever voice Windows has.
"""
import csv
import json
import math
import os
import queue
import subprocess
import sys
import threading
import time
import traceback
import zipfile

import stick_lag

HERE = os.path.dirname(os.path.abspath(__file__))
PUSH, FREE = 0.35, 0.12                       # stick counts as pushed / let go (the taming dial may cut the travel)
COLS = ('t step n ts px py pz q0 q1 q2 q3 vx vy vz g0 g1 g2 in_thr in_yaw in_pitch in_roll bat_pct bat_v '
        'rpm1 rpm2 rpm3 rpm4 s_t s_roll s_pitch s_thr s_yaw').split()
# name, how many, seconds a push has to last, English, German
STEPS = [
    ('hover', 20, 0, 'Hover at about 2 metres for 20 seconds. Hands calm.', 'Schweben, etwa 2 Meter hoch, 20 Sekunden. Sticks ruhig halten.'),
    ('throttle', 5, 0, 'Throttle, 5 times. Quickly full up, then all the way down, then catch it.', 'Gas, 5 mal. Kurz voll hoch, dann ganz runter, dann abfangen.'),
    ('pitch', 5, 0.4, 'Pitch, 5 times. Full forward, hold 1 second, let go. Next time full back.', 'Nick, 5 mal. Voll nach vorne, 1 Sekunde halten, loslassen. Beim nächsten Mal voll zurück.'),
    ('roll', 5, 0.4, 'Roll, 5 times. Full right, hold 1 second, let go. Next time full left.', 'Roll, 5 mal. Voll nach rechts, 1 Sekunde halten, loslassen. Beim nächsten Mal voll nach links.'),
    ('yaw', 3, 0.4, 'Yaw, 3 times. Full, hold 1 second, let go.', 'Gier, 3 mal. Voll, 1 Sekunde halten, loslassen.'),
    ('fast', 3, 2.5, 'Fast, 3 times. Full forward for 4 seconds, let go, and wait until it has rolled out.', 'Schnell, 3 mal. 4 Sekunden voll nach vorne, loslassen und ausrollen lassen.'),
]
WORDS = {'start': ('Take off when you are ready.', 'Abheben, wenn du bereit bist.'),
         'again': ('Reset. Once more: ', 'Neustart. Noch mal: '),
         'acro': ('That was Acro. Press A in Liftoff until it shows Level. Then once more: ', 'Das war Acro. Drück A in Liftoff, bis Level da steht. Dann noch mal: '),
         'skip': ('Never mind, next. ', 'Egal, weiter. '),
         'done': ('Done. Thank you. You can land.', 'Fertig. Danke. Du kannst landen.')}
STICK = {'pitch': 'ele', 'fast': 'ele', 'roll': 'ail', 'yaw': 'rud'}


class Coach:
    """Which exercise is on, how often it was done. No hardware in here: tested in site-tools/record_liftoff_test.py."""

    def __init__(self, say=print):
        self.say, self.k, self.n, self.done = say, -1, 0, False
        self.counts = {s[0]: 0 for s in STEPS}
        self.t0 = self.since = self.free = self.last = self.t_last = None
        self.held = 0.0
        self.floor, self.hover, self.thr_up, self.tilts = None, [], False, []
        self.acro_told, self.finish = 0, None

    @property
    def step(self):
        return STEPS[self.k][0] if 0 <= self.k < len(STEPS) else 'start' if self.k < 0 else 'end'

    def _begin(self, t, first=''):
        self.n, self.t0, self.since, self.thr_up, self.tilts, self.free = 0, t, None, False, [], None
        self.held, self.finish = 0.0, None
        self.say((WORDS[first] if first else ('', '')), STEPS[self.k][3:5])

    def _next(self, t, first=''):
        self.k += 1
        if self.k == len(STEPS):
            self.done = True
            self.say(WORDS['done'], ('', ''))
        else:
            self._begin(t, first)

    def feed(self, t, ts, pos, speed, tilt, st):
        """t: seconds here, ts: the game's clock, st: sticks -1..1 as sent to the game {'ail','ele','thr','rud'}."""
        if self.done:
            return
        prev, self.last = self.last, (ts, pos)
        self.t_last, before = t, self.t_last if self.t_last is not None else t
        if prev and (ts < prev[0] - 0.5 or math.dist(pos, prev[1]) > 5):     # reset in the game
            self.floor = None
            if self.finish is not None:                                      # crashed after the last one: that exercise is done
                self._next(t)
            elif self.k >= 0:
                self._begin(t, 'again')
            if self.done:
                return
        self.floor = pos[1] if self.floor is None else min(self.floor, pos[1])
        up = pos[1] - self.floor > 0.7
        if self.k < 0:
            if prev is None:
                self.say(WORDS['start'], ('', ''))
            if up:
                self._next(t)
            return
        name, want, hold = STEPS[self.k][:3]
        if name == 'hover':
            if up and max(abs(st['ail']), abs(st['ele'])) < 0.5:              # a touch-down or a big correction only pauses the clock
                self.hover.append(st['thr'])
                self.held += t - before
            n = int(self.held)
            if n != self.n and n % 5 == 0 and n < want:
                self.say((f'{want - n}',) * 2, ('', ''))
            self.n = n
        elif name == 'throttle':
            mid = sorted(self.hover)[len(self.hover) // 2] if self.hover else -0.3
            if st['thr'] > min(0.9, mid + 0.3):
                self.thr_up = True
            elif self.thr_up and st['thr'] < max(-0.9, mid - 0.25):
                self.thr_up = False
                self._count()
        else:
            s = abs(st[STICK[name]])
            if s > PUSH:
                self.since = self.since if self.since is not None else t
                self.free = None
            elif s < FREE:
                if self.since is not None:
                    if t - self.since >= hold:
                        self._count(last=want)
                    self.since = None
                self.free = self.free if self.free is not None else t
                if name in ('pitch', 'roll') and 0.7 < t - self.free < 0.9 and self.n:
                    self.tilts.append(tilt)                                  # let go: level again (LEVEL) or still tilted (ACRO)?
        self.counts[name] = max(self.counts[name], self.n)
        if self.n >= want and self.finish is None:
            self.finish = t + (0 if name == 'hover' else 3 if name == 'fast' else 1.5)      # record the end of it too
        if self.finish is not None and t >= self.finish:
            if self.tilts and sorted(self.tilts)[len(self.tilts) // 2] > 15 and self.acro_told < 2:
                self.acro_told += 1
                self._begin(t, 'acro')
            else:
                self._next(t)
        elif t - self.t0 > 120:
            self._next(t, 'skip' if self.k + 1 < len(STEPS) else '')

    def _count(self, last=None):
        self.n += 1
        if self.n <= STEPS[self.k][1]:
            self.say((str(self.n),) * 2, ('', ''))


class Voice:
    """Windows speech in its own PowerShell; elsewhere, or without a voice, only the text on the screen."""
    PS = ("$ErrorActionPreference='Stop';[Console]::InputEncoding=[Text.Encoding]::UTF8;$s=New-Object -ComObject SAPI.SpVoice;"
          "$e=$s.GetVoices('Language=409');$d=$s.GetVoices('Language=407');"
          "if($e.Count){$s.Voice=$e.Item(0);'en'}elseif($d.Count){$s.Voice=$d.Item(0);'de'}else{'none'};"
          "while(($l=[Console]::In.ReadLine()) -ne $null){[void]$s.Speak($l,3)};[void]$s.WaitUntilDone(8000)")

    def __init__(self, quiet=False):
        self.lang, self.p, self.q = 'en', None, queue.Queue()
        if sys.platform == 'win32' and not quiet:
            try:
                self.p = subprocess.Popen(['powershell', '-NoProfile', '-Command', self.PS], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          stderr=subprocess.DEVNULL, encoding='utf-8')
                self.lang = {'de': 'de'}.get(self.p.stdout.readline().strip(), 'en')
            except OSError:
                self.p = None
        threading.Thread(target=self._loop, daemon=True).start()

    def __call__(self, a, b):
        i = self.lang == 'de'
        text = (a[i] + b[i]).strip()
        print(f'\n\n   >>> {text}\n', flush=True)
        self.q.put(text)

    def _loop(self):                                                          # speaking must never hold up the recording
        while True:
            text = self.q.get()
            try:
                if self.p:
                    self.p.stdin.write(text + '\n')
                    self.p.stdin.flush()
            except OSError:
                self.p = None

    def close(self):
        time.sleep(0.3)
        try:
            if self.p:
                self.p.stdin.close()
                self.p.wait(9)
        except (OSError, subprocess.TimeoutExpired):
            pass


def check(rows, coach):
    """[(ok, text)] about the recording. rows: dicts with the columns above as numbers, step as text."""
    out = []
    if len(rows) < 100:
        return [(False, f'only {len(rows)} packets: no telemetry from Liftoff. Restart Liftoff, fly, and start this again')]
    dt = sorted(b['t'] - a['t'] for a, b in zip(rows, rows[1:]))
    rate = 1 / max(1e-4, dt[len(dt) // 2])
    out.append((rate > 25, f'{len(rows)} packets, {rate:.0f} per second'))
    for name, want, *_ in STEPS:
        n = min(want, coach.counts[name])
        out.append((n >= want * 0.6, f'{name}: {n} of {want}' + (' seconds' if name == 'hover' else '')))
    top = {k: max(abs(r[k]) for r in rows) for k in ('s_roll', 's_pitch', 's_yaw')}
    out.append((min(top.values()) > 0.6, 'full sticks: ' + ', '.join(f'{k[2:]} {v * 100:.0f} %' for k, v in top.items())
                + ('' if min(top.values()) > 0.85 else ' (turn the dial on the Pocket fully right for 100 %)')))
    h = sorted(r['s_thr'] for r in rows if r['step'] == 'hover')
    tilt = max(r['tilt'] for r in rows if r['step'] in ('pitch', 'roll', 'fast')) if any(r['step'] in ('pitch', 'roll', 'fast') for r in rows) else 0
    v = max(math.hypot(r['vx'], r['vz']) for r in rows) * 3.6
    out.append((coach.acro_told < 2, f'LEVEL mode, biggest tilt {tilt:.0f} degrees' if coach.acro_told < 2 else 'looks like ACRO: press A in Liftoff until it shows LEVEL'))
    lag = max(filter(None, (stick_lag.lag_ms([(r['s_t'], r['s_yaw']) for r in y], [(r['t'], r[g]) for r in y]) for y in ([r for r in rows if r['step'] == 'yaw'],) for g in ('g0', 'g1', 'g2'))), key=lambda g: g[1], default=None)
    if lag:
        out.append((True, f'the quad follows the sticks after {lag[0]} ms'))
    if h:
        out.append((True, f'hover throttle {(h[len(h) // 2] + 1) * 50:.0f} %, top speed {v:.0f} km/h'))
    return out


def main(argv=()):
    os.chdir(HERE)
    sys.path.insert(0, HERE)
    import ai_bridge
    import live_telemetry as lt
    name = time.strftime('liftoff-recording-%Y%m%d-%H%M%S')
    voice = Voice()
    coach = Coach(voice)
    rows, raw, fmt_seen = [], [], []
    parse, mix = lt.liftoff_parse, ai_bridge.Mixer.mix
    sent = {'t': 0.0, 'ail': 0.0, 'ele': 0.0, 'thr': -1.0, 'rud': 0.0}

    def mix_and_keep(self, axes, now):
        out = mix(self, axes, now)
        if len(out) > max(self.map[k] for k in ('ail', 'ele', 'thr', 'rud')):
            sent.update({k: out[self.map[k]] for k in ('ail', 'ele', 'thr', 'rud')}, t=time.perf_counter())
        return out

    def parse_and_keep(data, fmt):
        v = parse(data, fmt)
        if len(raw) < 3:
            raw.append(data.hex())
            fmt_seen[:] = fmt
        if not all(len(v.get(k, ())) == n for k, n in (('Timestamp', 1), ('Position', 3), ('Attitude', 4), ('Velocity', 3), ('Gyro', 3), ('Input', 4))):
            return v
        t, s = time.perf_counter(), dict(sent)
        tilt = max(abs(lt.state.get('pitch') or 0), abs(lt.state.get('roll') or 0))
        coach.feed(t, v['Timestamp'][0], v['Position'], math.hypot(*v['Velocity']), tilt, s)
        rpm = (list(v.get('MotorRPM') or []) + [0] * 4)[:4]
        r = dict(zip(COLS, [t, coach.step, coach.n, v['Timestamp'][0], *v['Position'], *v['Attitude'], *v['Velocity'], *v['Gyro'], *v['Input'],
                            *(list(v.get('Battery') or [0, 0])[:2]), *rpm, s['t'], s['ail'], s['ele'], s['thr'], s['rud']]))
        r['tilt'] = tilt
        rows.append(r)
        if coach.done:
            raise KeyboardInterrupt
        return v

    def line():
        if not rows:
            return '   waiting for Liftoff: load ai-straight, LEVEL mode (key A)   '
        n = sum(1 for r in rows[-400:] if r['t'] > rows[-1]['t'] - 1)
        want = STEPS[coach.k][1] if 0 <= coach.k < len(STEPS) else 0
        fresh = time.perf_counter() - sent['t'] < 1
        return f'   {coach.k + 1}/{len(STEPS)} {coach.step:9}{coach.n:3}/{want:<3} {n:4} packets/s   sticks {"ok " if fresh else "MISSING"}   '

    lt.liftoff_parse, lt.status_line = parse_and_keep, line
    ai_bridge.Mixer.mix = mix_and_keep
    ai_bridge.Mixer.set_ai = lambda *a, **k: None                            # the AI has no say here
    ai_bridge.Mixer._report = lambda *a, **k: None
    sys.argv = ['live_telemetry.py', '--liftoff', '--vjoy', '--http', '0', *argv]
    try:
        lt.main()
    except KeyboardInterrupt:
        pass
    except OSError as e:
        print(f'\nCannot start ({e}). Close every other black window ("Liftoff AI") first, then start this again.')
        return None
    result = check(rows, coach)
    print('\n\nCheck of the recording')
    for ok, text in result:
        print(f'  {"OK    " if ok else "REPEAT"} {text}')
    path = None
    if rows:
        path = os.path.join(HERE, name + '.zip')
        with open(name + '.csv', 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(COLS)
            for r in rows:
                w.writerow([f'{r[c]:.6g}' if isinstance(r[c], float) and c not in ('t', 'ts', 's_t') else f'{r[c]:.5f}' if isinstance(r[c], float) else r[c] for c in COLS])
        info = {'format': fmt_seen, 'first_packets': raw, 'counts': coach.counts, 'check': result, 'columns': 's_* = sticks sent to vJoy, -1..1; in_* = Input from Liftoff'}
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            z.write(name + '.csv')
            z.writestr('info.json', json.dumps(info, indent=1))
        os.remove(name + '.csv')
        good = all(ok for ok, _ in result)
        print(f'\n{"GOOD. " if good else "Some parts are thin, see REPEAT above. "}Saved: {path}')
        if sys.platform == 'win32':
            subprocess.Popen(f'explorer /select,"{path}"')
    voice.close()
    return path


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Exception:
        traceback.print_exc()
    try:
        input('\nEnter to close')
    except (EOFError, KeyboardInterrupt):
        pass
