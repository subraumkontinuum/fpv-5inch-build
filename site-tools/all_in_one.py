"""Write docs/all-in-one.md: every numbered doc in menu order on one page.

Usage: python site-tools/all_in_one.py   (run from the repo root; the website build runs it too)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def nav_order():
    return [l.rsplit(':', 1)[1].strip() for l in (ROOT / 'mkdocs.yml').read_text(encoding='utf-8').splitlines()
            if re.match(r'\s+- .*: \d\d-.*\.md$', l)]


def slug(h):
    return re.sub(r'[^\w\- ]', '', h.strip().lower()).replace(' ', '-')


def build():
    order = nav_order()
    titles = [(ROOT / 'docs' / f).read_text(encoding='utf-8').splitlines()[0].lstrip('# ').strip() for f in order]
    toc = '\n'.join(f'{i:02d}. [{t}](#{slug(t)})' if False else f'- [{f[:2]} {t}](#{slug(t)})' for i, (f, t) in enumerate(zip(order, titles)))
    out = ['# The whole project on one page\n\n'
           'Every doc in menu order, from tools and regulations to the hangar. Scroll straight through, or jump from the list. '
           'Generated from `docs/` with `python site-tools/all_in_one.py`; edit the single docs, not this page.\n\n' + toc + '\n']
    for f in order:
        md = (ROOT / 'docs' / f).read_text(encoding='utf-8')
        md = re.sub(r'\n---\n\n<sub>.*?</sub>\s*$', '\n', md, flags=re.S)
        md = re.sub(r'^(#{1,5}) ', lambda m: '#' + m.group(1) + ' ', md, flags=re.M)   # H1 -> H2, H2 -> H3 ...
        md += f'\n<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page]({f})</sub>\n'
        out.append(md.strip() + '\n')
    (ROOT / 'docs' / 'all-in-one.md').write_text('\n---\n\n'.join(out), encoding='utf-8')
    return len(order)


if __name__ == '__main__':
    print(build(), 'docs on one page')
