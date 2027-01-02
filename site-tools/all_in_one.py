"""Write docs/all-in-one.md: the whole project on one page, chapter by chapter as in the menu.

Usage: python site-tools/all_in_one.py   (run from the repo root; the website build runs it too)
Links between the docs become jumps inside this page, so nobody gets lost on single pages.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://subraumkontinuum.github.io/fpv-5inch-build/'
LINK = re.compile(r'\]\((\d\d)-[\w-]+\.md(?:#([^)\s]+))?\)')


def chapters():
    """[(chapter, [(title in the menu, file) ...]) ...] from the menu in mkdocs.yml"""
    out, nav = [('Overview', [])], False
    for l in (ROOT / 'mkdocs.yml').read_text(encoding='utf-8').splitlines():
        nav = nav or l.startswith('nav:')
        if not nav:
            continue
        if m := re.match(r'  - ([^:]+):\s*$', l):
            out.append((m[1].strip(), []))
        elif m := re.match(r'(\s+)- (.+): (\d\d-.*\.md)$', l):
            (out[0] if len(m[1]) == 2 else out[-1])[1].append((m[2], m[3]))
    return [c for c in out if c[1]]


def slug(h):
    h = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', h)
    return re.sub(r'[^\w\- ]', '', h.replace('`', '').replace('*', '').strip().lower()).replace(' ', '-')


def doc(f, wanted):
    """one doc, two heading levels down, with a mark (<a id>) at every heading that something links to"""
    n, out, code, seen = f[:2], [], False, {}
    md = re.sub(r'\n---\n\n<sub>.*?</sub>\s*$', '\n', (ROOT / 'docs' / f).read_text(encoding='utf-8'), flags=re.S)
    for l in md.splitlines():
        code ^= l.lstrip().startswith('```')
        m = None if code else re.match(r'(#{1,4}) (.*)$', l)
        if m:
            s = slug(m[2]); k = seen.get(s, 0); seen[s] = k + 1; s += f'-{k}' if k else ''
            if m[1] == '#' or f'{n}-{s}' in wanted:
                out += ['', f'<a id="{n}{"" if m[1] == "#" else "-" + s}"></a>', '']
            l = '##' + l
        elif not code:
            l = LINK.sub(lambda m: f'](#{m[1]}{"-" + m[2] if m[2] else ""})', re.sub(r'\]\(#([^)\s]+)\)', rf'](#{n}-\1)', l))
        out.append(l)
    return '\n'.join(out).strip() + f'\n\n<sub>[↑ contents](#contents) · [this chapter alone]({f})</sub>\n'


def build():
    C = chapters(); files = [f for _, d in C for _, f in d]; wanted = set()
    for f in files:
        t = (ROOT / 'docs' / f).read_text(encoding='utf-8')
        wanted |= {f'{a}-{b}' for a, b in LINK.findall(t) if b} | {f'{f[:2]}-{b}' for b in re.findall(r'\]\(#([^)\s]+)\)', t)}
    out = ['# The whole project on one page\n\n'
           'Everything in one place: open the tools right here, or read from the first screw to the flying AI without changing the page.\n\n'
           f'**Open now:** [watch the AI fly]({SITE}demo/ground-station.html?watch) · [fly yourself]({SITE}demo/ground-station.html?play) · [ground station]({SITE}demo/ground-station.html) · '
           '[downloads](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)\n\n'
           '## Contents\n\n| | |\n|---|---|\n' + '\n'.join(f'| **{c}** | ' + ' · '.join(f'[{t}](#{f[:2]})' for t, f in d) + ' |' for c, d in C) + '\n\n'
           '<sub>Written by `python site-tools/all_in_one.py` from the single docs. Change those, not this page.</sub>\n']
    for c, d in C:
        out.append(f'## {c}\n\n' + '\n\n'.join(doc(f, wanted) for _, f in d))
    (ROOT / 'docs' / 'all-in-one.md').write_text('\n---\n\n'.join(out), encoding='utf-8')
    return len(files)


if __name__ == '__main__':
    print(build(), 'docs on one page')
