#!/usr/bin/env python3
"""Write the aircraft tables from data/hangar.yml into README.md and docs/29-hangar.md.

  python site-tools/hangar_tables.py           # update the files
  python site-tools/hangar_tables.py --check   # exit 1 if a table is out of date (CI)

The tables sit between <!-- hangar:NAME --> and <!-- /hangar:NAME --> markers.
"""
import argparse, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {'readme': ROOT / 'README.md', 'compare': ROOT / 'docs/29-hangar.md'}


def calc(c, what):
    k = c.get('calc') or {}
    if what == 'impact':                                   # kinetic energy at top speed: what hits whatever it hits
        if 'mass_kg' not in k or 'vmax_kmh' not in k:
            return '–'
        return f"≈ {round(0.5 * k['mass_kg'] * (k['vmax_kmh'] / 3.6) ** 2 / (10 if k['mass_kg'] > 0.3 else 1)) * (10 if k['mass_kg'] > 0.3 else 1)} J"
    if what == 'pack_share':
        if 'pack_g' not in k:
            return '–'
        share = round(k['pack_g'] / (k['mass_kg'] * 1000) * 100)
        return f'**{share} %**' if c.get('weight_takeoff', '').startswith('**') else f'≈ {share} %'
    raise KeyError(what)


def cell(c, spec):
    if spec.startswith('='):
        return calc(c, spec[1:])
    if '{' in spec:
        return spec.format(**{k: v for k, v in c.items() if isinstance(v, str)})
    return str(c.get(spec, '–'))


def readme_links(text):
    """links as seen from docs/ -> as seen from the repo root"""
    def fix(m):
        t = m.group(1)
        if t.startswith(('http', '#', 'mailto')):
            return m.group(0)
        return '](' + (t[3:] if t.startswith('../') else 'docs/' + t)
    return re.sub(r'\]\(([^)\s]+)', fix, text)


def render(name, data):
    t = data['tables'][name]
    crafts = [data['crafts'][k] for k in t['crafts']]
    lines = ['| | ' + ' | '.join(f"**{c['name']}**" for c in crafts) + ' |', '|---' * (len(crafts) + 1) + '|']
    for row in t['rows']:
        label = row[0]
        if len(row) == 1:
            lines.append(f'| {label} |' + ' |' * len(crafts))
        else:
            lines.append(f'| {label} | ' + ' | '.join(cell(c, row[1]) for c in crafts) + ' |')
    out = '\n'.join(lines)
    return readme_links(out) if name == 'readme' else out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    data = yaml.safe_load((ROOT / 'data/hangar.yml').read_text(encoding='utf-8'))
    stale = []
    for name, path in TARGETS.items():
        text = path.read_text(encoding='utf-8')
        pat = re.compile(rf'(<!-- hangar:{name} -->\n)(.*?)(\n<!-- /hangar:{name} -->)', re.S)
        if not pat.search(text):
            sys.exit(f'{path}: markers <!-- hangar:{name} --> missing')
        new = pat.sub(lambda m: m.group(1) + render(name, data) + m.group(3), text)
        if new != text:
            stale.append(str(path.relative_to(ROOT)))
            if not a.check:
                path.write_text(new, encoding='utf-8')
    if a.check and stale:
        sys.exit('out of date (run site-tools/hangar_tables.py): ' + ', '.join(stale))
    print('updated: ' + ', '.join(stale) if stale and not a.check else 'tables up to date')


if __name__ == '__main__':
    main()
