#!/usr/bin/env python3
"""What the Update tab of the ground station page installs: radio files and quad settings with versions and checksums.

  python site-tools/update_package.py DIR                       write the package (manifest.json, radio/...) into DIR; the website and the ZIP get it this way
  python site-tools/update_package.py --check                   every change of the files has an entry in config/releases.yml
  python site-tools/update_package.py --new radio "what is new" ["more"]     new version of today for the radio, or for a quad (id from config/quads.yml)
Spoken files are made by sounds.py while building (espeak-ng); they are never in the repo. Without espeak-ng the package comes without them.
"""
import hashlib, json, re, sys
from datetime import date
from pathlib import Path

import yaml

import sounds

ROOT = Path(__file__).resolve().parents[1]; CFG = ROOT / 'config'; REL = CFG / 'releases.yml'
RADIO = {f'MODELS/{p.name}': p for p in sorted((CFG / 'edgetx/MODELS').glob('model*.yml'))} | {'SCRIPTS/TELEMETRY/mnvr.lua': CFG / 'edgetx/SCRIPTS/TELEMETRY/mnvr.lua'}
QUADS = yaml.safe_load((CFG / 'quads.yml').read_text(encoding='utf-8')); sha = lambda b: hashlib.sha256(b).hexdigest(); text = lambda p: p.read_bytes().replace(b'\r\n', b'\n')


def lines(path):
    """the commands of a CLI file, each with the comment above it"""
    out, note = [], ''
    for s in path.read_text(encoding='utf-8').splitlines():
        s = s.strip()
        if s.startswith('#'):
            c = re.sub(r'\s+', ' ', s.lstrip('# ').strip(' -')); note = '' if s.startswith('# ---') else f'{note} {c}'.strip()
        elif not s:
            note = ''
        elif s not in ('save', 'batch start', 'batch end', 'defaults nosave'):
            out.append([re.sub(r'\s+', ' ', s), note]); note = ''
    return out


def hashes():
    h = {'radio': sha(b''.join(k.encode() + text(p) for k, p in RADIO.items()) + json.dumps(sounds.SAY).encode())[:12]}
    for q in QUADS:
        h[q['id']] = sha(json.dumps([[g['name'], [c for c, _ in lines(CFG / g['file'])]] for g in q['groups']]).encode())[:12]
    return h


def releases():
    return yaml.safe_load(REL.read_text(encoding='utf-8'))


def check():
    R, bad = releases(), []
    for k, h in hashes().items():
        if k not in R or str(R[k][0].get('hash')) != h:
            bad.append(f'{k}: files changed since version {R[k][0]["version"] if k in R else "-"}. python site-tools/update_package.py --new {k} "what is new"')
    return bad


def new(key, changes):
    """entry on top, or, on the same day, .2, .3 ..."""
    s, R = REL.read_text(encoding='utf-8'), releases(); day = date.today().strftime('%Y.%m.%d'); have = [str(r['version']) for r in R[key]]; v = day if day not in have else f"{day}.{max([1] + [int(x.rsplit('.', 1)[1]) for x in have if x.startswith(day + '.')]) + 1}"
    entry = f"  - version: {v}\n    hash: '{hashes()[key]}'\n    changes:\n" + ''.join(f'      - {json.dumps(c, ensure_ascii=False)}\n' for c in changes); REL.write_text(s.replace(f'\n{key}:\n', f'\n{key}:\n{entry}', 1), encoding='utf-8'); print(key, v)


def build(out):
    out = Path(out); R = releases(); H = hashes(); files = []; old = lambda k: [{'version': str(r['version']), 'changes': r['changes']} for r in R[k]]
    for name, data in [*((k, text(p)) for k, p in RADIO.items()), *((f'SOUNDS/en/{k}', b) for k, b in sounds.files().items())]:
        p = out / 'radio' / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data); m = re.search(rb'^  name: "(.*)"$', data, re.M) if name.startswith('MODELS') else None
        files.append({'path': name, 'size': len(data), 'sha256': sha(data)} | ({'model': m[1].decode()} if m else {}))
    M = {'schema': 1, 'built': date.today().isoformat(), 'radio': {'board': 'pocket', 'version': str(R['radio'][0]['version']), 'hash': H['radio'], 'history': old('radio'), 'files': files}, 'quads': []}
    for q in QUADS:
        M['quads'].append({k: q[k] for k in ('id', 'name', 'boards', 'guide')} | {'version': str(R[q['id']][0]['version']), 'hash': H[q['id']], 'history': old(q['id']), 'groups': [{k: g[k] for k in ('name', 'careful', 'extra') if k in g} | {'lines': lines(CFG / g['file'])} for g in q['groups']]})
    (out / 'manifest.json').write_text(json.dumps(M, ensure_ascii=False, indent=1), encoding='utf-8'); return M


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--check']:
        bad = check(); print('\n'.join(bad) or 'config/releases.yml is up to date'); sys.exit(bool(bad))
    elif a[:1] == ['--new'] and len(a) > 2:
        new(a[1], a[2:])
    elif len(a) == 1 and not a[0].startswith('-'):
        M = build(a[0]); print(M['radio']['version'], len(M['radio']['files']), 'files for the radio;', ', '.join(f"{q['id']} {q['version']}: {sum(len(g['lines']) for g in q['groups'])} lines" for q in M['quads']))
    else:
        sys.exit(__doc__)
