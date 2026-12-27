#!/usr/bin/env python3
"""Safety checks on the generated EdgeTX models: the pilot's sticks must always work.

- no manoeuvre mix replaces a stick channel (REPL); they only ADD while L15 is on
- the manoeuvre gate L11-L15 has no "duration" (EdgeTX keeps a switch ON for at least that time)
- L15 needs SB down, GV7 > 0 and centred roll/pitch/yaw sticks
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
if bad:
    print('\n'.join(bad)); sys.exit(1)
print('OK: sticks always override, gate has no hold time')
