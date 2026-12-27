"""Rewrite the prev/next footer of every doc in mkdocs nav order (for GitHub readers).

Usage: python site-tools/footers.py   (run from the repo root after changing the nav)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
SKIP = {'index.md', 'all-in-one.md'}
OVERVIEW = '[Overview](../README.md#how-this-repo-is-organised)'

nav = [f for f in re.findall(r':\s*([\w-]+\.md)\s*$', (ROOT / 'mkdocs.yml').read_text(encoding='utf-8'), re.M)
       if f not in SKIP]


def title(f):
    m = re.search(r'^# (.+)$', (DOCS / f).read_text(encoding='utf-8'), re.M)
    return m.group(1).strip()


for i, f in enumerate(nav):
    parts = []
    if i > 0:
        parts.append(f'← [{title(nav[i - 1])}]({nav[i - 1]})')
    parts.append(OVERVIEW)
    if i < len(nav) - 1:
        parts.append(f'[{title(nav[i + 1])}]({nav[i + 1]}) →')
    foot = '\n---\n\n<sub>' + ' · '.join(parts) + '</sub>\n'
    p = DOCS / f
    md = re.sub(r'\n---\n\n<sub>.*?</sub>\s*$', '', p.read_text(encoding='utf-8'), flags=re.S).rstrip('\n') + '\n'
    p.write_text(md + foot, encoding='utf-8')
print(len(nav), 'footers written')
