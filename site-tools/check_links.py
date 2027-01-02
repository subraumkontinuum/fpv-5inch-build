#!/usr/bin/env python3
"""Relative links and pictures in the READMEs, CHANGELOG.md and docs/*.md point to files that exist, and #anchors to headings that exist (CI)."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def anchors(f):
    """heading anchors as GitHub makes them"""
    out, code = {}, False
    for line in f.read_text(encoding='utf-8').splitlines():
        if line.lstrip().startswith('```'):
            code = not code
        m = not code and re.match(r'#{1,6}\s+(.*?)\s*#*$', line)
        if m:
            t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', m.group(1)); t = re.sub(r'[^\w\- ]', '', t.replace('`', '').replace('*', '').lower()).replace(' ', '-')
            n = out.get(t, 0); out[t] = n + 1
            if n:
                out[f'{t}-{n}'] = 1
    return out


bad, seen = [], {}
for f in [ROOT / x for x in ('README.md', 'CHANGELOG.md', 'ai/README.md', 'tools/README.md', 'config/edgetx/README.md')] + sorted((ROOT / 'docs').glob('*.md')):
    if f.name in ('all-in-one.md', 'index.md'):              # generated from the others
        continue
    text = f.read_text(encoding='utf-8')
    for t, a in re.findall(r'\]\(([^)#\s]*)(#[^)\s]*)?\)', text) + [(t, '') for t in re.findall(r'<img src="([^"]+)"', text)]:
        if t.startswith(('http', 'mailto')) or not (t or a):
            continue
        g = (f.parent / t).resolve() if t else f
        if not g.exists():
            bad.append(f'{f.relative_to(ROOT)}: {t}')
        elif a and g.suffix == '.md':
            if g not in seen:
                seen[g] = anchors(g)
            if a[1:] not in seen[g]:
                bad.append(f'{f.relative_to(ROOT)}: no heading for {t}{a}')
one = (ROOT / 'docs/all-in-one.md').read_text(encoding='utf-8'); marks = set(re.findall(r'<a id="([^"]+)"', one)) | {'contents'}
bad += [f'docs/all-in-one.md: jump to #{a} leads nowhere' for a in sorted(set(re.findall(r'\]\(#([^)\s]+)\)', one)) - marks)]
print('\n'.join(bad) or 'links ok')
sys.exit(1 if bad else 0)
