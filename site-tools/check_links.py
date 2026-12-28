#!/usr/bin/env python3
"""Relative links in README.md and docs/*.md point to files that exist (CI)."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
bad = []
for f in [ROOT / 'README.md'] + sorted((ROOT / 'docs').glob('*.md')):
    if f.name == 'all-in-one.md':
        continue
    for m in re.finditer(r'\]\(([^)#\s]+)(#[^)\s]*)?\)', f.read_text(encoding='utf-8')):
        t = m.group(1)
        if t.startswith(('http', 'mailto')):
            continue
        if not (f.parent / t).resolve().exists():
            bad.append(f'{f.relative_to(ROOT)}: {t}')
print('\n'.join(bad) or 'links ok')
sys.exit(1 if bad else 0)
