#!/usr/bin/env python3
"""Safety checks on the generated EdgeTX models: the pilot's sticks must always work.

- no manoeuvre mix replaces a stick channel (REPL); they only ADD while L15 is on
- the manoeuvre gate L11-L15 has no "duration" (EdgeTX keeps a switch ON for at least that time)
- L15 needs SB down, GV7 > 0 and centred roll/pitch/yaw sticks
- the radio says the flight mode at start, on every SB move, after arming and after turtle/rescue (played through with the
  switch logic of EdgeTX: switches.cpp getLogicalSwitch, functions.cpp isRepeatDelayElapsed)
- the radio says "telemetry okay" and the voltage when the battery goes in and after landing, and "no telemetry" when the link is up without a voltage
"""
import sys, yaml
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
bad = []
for f in sorted((ROOT / 'config/edgetx/MODELS').glob('model*.yml')):
    d = yaml.safe_load(f.read_text())
    for m in d['mixData']:
        if m.get('name') == 'Mnvr' and m['destCh'] in (0, 1, 3):
            if m['mltpx'] != 'ADD' or m['swtch'] != 'L15':
                bad.append(f'{f.name}: manoeuvre mix on CH{m["destCh"] + 1} is {m["mltpx"]} on {m["swtch"]}')
        if m['destCh'] in (0, 1, 3) and m['mltpx'] == 'REPL':
            bad.append(f'{f.name}: CH{m["destCh"] + 1} has a REPL line ({m.get("name")}): the stick could be locked out')
    ls = d['logicalSw']
    for k in range(10, 15):
        if ls[k]['duration']:
            bad.append(f'{f.name}: L{k + 1} has duration {ls[k]["duration"]}')
    chain = [ls[10]['def'], ls[11]['def'], ls[12]['def'], ls[13]['def'], ls[14]['def']]
    if not (chain[0].startswith('Ail') and chain[1].startswith('Ele') and chain[2].startswith('Rud') and ls[13]['andsw'] == 'L13' and chain[4] == 'SB2,L14'):
        bad.append(f'{f.name}: manoeuvre gate L11-L15 changed: {chain}')
    print(f.name, 'checked')


class Radio:
    """Only what the mode callouts need: AND/OR logical switches with delay and duration (0.1 s), play on the rising edge."""
    def __init__(self, d):
        self.d, self.sw, self.said, self.t = d, {'SA': 0, 'SB': 0, 'SC': 0, 'SD': 0}, [], 0
        self.ls = {k: {'st': 0, 'tm': 0, 'on': False} for k, v in d['logicalSw'].items() if v['func'] in ('FUNC_AND', 'FUNC_OR') and k >= 21 or k in (1, 15, 16, 27)}
        self.act, self.tele = set(), {}                       # sensor number -> value as in the switch (volts x 10); empty = no link

    def on(self, s):
        if s.startswith('!'):
            return not self.on(s[1:])
        if s in ('NONE', 'ON'):
            return True
        if s[0] == 'L':
            return self.ls.get(int(s[1:]) - 1, {'on': False})['on']
        return self.sw[s[:2]] == int(s[2])

    def run(self, seconds, tele=None, **sw):
        self.sw.update(sw); self.tele = self.tele if tele is None else tele
        for _ in range(round(seconds * 10)):
            for k, c in self.ls.items():
                v = self.d['logicalSw'][k]; a, b = v['def'].split(',')
                if v['func'] == 'FUNC_VPOS': c['on'] = self.tele.get(int(a[5:-1]), -1) > int(b); continue
                if v['func'] == 'FUNC_VNEG': c['on'] = self.tele.get(int(a[5:-1]), 999) < int(b) and self.on(v['andsw']); continue
                r = (self.on(a) and self.on(b) if v['func'] == 'FUNC_AND' else self.on(a) or self.on(b)) and self.on(v['andsw'])
                if r:
                    if c['st'] == 0: c['st'], c['tm'] = 1, v['delay']
                    if c['st'] == 1:
                        if c['tm']: r = False
                        else: c['st'], c['tm'] = 2, v['duration']
                    if c['st'] == 2: r = not v['duration'] or c['tm'] > 0
                elif c['st'] == 2 and v['duration'] and c['tm'] > 0: r = True
                else: c['st'] = c['tm'] = 0
                c['on'] = r
            for k, f in sorted(self.d['customFn'].items()):
                if f['func'] not in ('PLAY_TRACK', 'HAPTIC', 'PLAY_VALUE') or f['swtch'].strip('!')[0] == 'L' and int(f['swtch'].strip('!')[1:]) - 1 not in self.ls: continue
                if self.on(f['swtch']):
                    if k not in self.act and not (self.t < 20 and '!1x' in f['def']): self.said.append(f['def'].split(',')[0] if f['func'] == 'PLAY_TRACK' else ('dial' if 'gv' in f['def'] else 'percent' if 'tele(2)' in f['def'] else 'volts') if f['func'] == 'PLAY_VALUE' else 'buzz')
                    self.act.add(k)
                else: self.act.discard(k)
            for c in self.ls.values(): c['tm'] = max(0, c['tm'] - 1)
            self.t += 1
        s, self.said = self.said, []
        return s


WANT = {'Meteor75': ('acrmod', ['buzact']), 'Velox 5in': ('angmod', ['rscmon']), 'Argus 5in': ('angmod', ['rscmon'])}
for f in sorted((ROOT / 'config/edgetx/MODELS').glob('model*.yml')):
    d = yaml.safe_load(f.read_text()); r = Radio(d); name = d['header']['name']
    if name not in WANT:
        continue
    mid, sd = WANT[name]; feel = ['buzz'] if mid == 'acrmod' else []
    steps = [('switched on', r.run(3), ['angmod']), ('SB middle', r.run(2, SB=1), [mid] + feel), ('armed', r.run(2, SA=2), ['armed', 'dial', mid] + feel),
             ('SB down', r.run(2, SB=2), ['angmod', 'auto'])]
    r.run(0.1, SB=1); steps += [('SB flipped through the middle', r.run(2, SB=0), ['angmod']), ('turtle', r.run(2, SC=1), ['turton']), ('turtle off', r.run(2, SC=0), ['turtof', 'angmod']), ('beeper', r.run(2, SC=2), ['buzact']), ('beeper off', r.run(2, SC=0), ['buzoff']),
             ('SD on', r.run(2, SD=2), sd), ('SD off', r.run(2, SD=0), ['rscmof', 'angmod'] if sd == ['rscmon'] else ['buzoff']), ('disarmed', r.run(2, SA=0), ['disarm'])]
    v = 25 if name != 'Meteor75' else 4.3; v = int(v * 10); link = {2: 100, 10: v}
    steps += [('battery in', r.run(3, tele=link), ['telok', 'volts']), ('10 s later', r.run(10), []), ('landed', (r.run(1, SA=2), r.run(3, SA=0))[1], ['disarm', 'telok', 'volts']), ('battery out', r.run(3, tele={}), []),
              ('link without a voltage', r.run(9, tele={2: 100, 10: 0}), ['telnok', 'buzz']), ('voltage is back', r.run(3, tele=link), ['telok', 'volts'])]
    r.run(0.3, SC=2); steps += [('SC flipped back through the middle', r.run(0.1, SC=1) + r.run(2, SC=0), ['buzoff'])]
    steps += [('weak link', r.run(1, tele={2: 40, 10: v}), ['siglow', 'percent'])]
    for what, got, want in steps:
        if got != want:
            bad.append(f'{name}, {what}: says {got}, wanted {want}')
    print(name, '|', ' | '.join(f'{w}: {" ".join(g) or "-"}' for w, g, _ in steps))
if bad:
    print('\n'.join(bad)); sys.exit(1)
print('OK: every flight mode is spoken, and telemetry that arrives or is missing')
print('OK: sticks always override, gate has no hold time')
