#!/usr/bin/env python3
"""Put tools/live_telemetry.html together from its parts in tools/page/.

  python site-tools/build_page.py            write the page
  python site-tools/build_page.py --check    only look whether it is up to date (GitHub does that)

The ground station is one single file, so that it can be downloaded and opened with a double click. Written it is in parts:
page.html is the frame, and a line "@@ name" in it stands for the part with that name.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS, PAGE = ROOT / 'tools' / 'page', ROOT / 'tools' / 'live_telemetry.html'
NOTE = '<!-- Built from tools/page/ by site-tools/build_page.py. Change the parts, not this file. -->\n'


def build():
    used = []

    def part(m):
        used.append(m[1]); return (PARTS / m[1]).read_text(encoding='utf-8')
    page = re.sub(r'^@@ ([\w.-]+)\n', part, (PARTS / 'page.html').read_text(encoding='utf-8'), flags=re.M)
    extra = sorted({f.name for f in PARTS.iterdir()} - set(used) - {'page.html'})
    if extra or len(used) != len(set(used)):
        sys.exit(f'page.html does not use every part exactly once: {extra or used}')
    first, rest = page.split('\n', 1)
    return f'{first}\n{NOTE}{rest}'


if __name__ == '__main__':
    new, old = build(), PAGE.read_text(encoding='utf-8') if PAGE.is_file() else ''
    if '--check' in sys.argv:
        if new != old:
            sys.exit('tools/live_telemetry.html does not match tools/page/. Run: python site-tools/build_page.py (changes made in the page itself belong into the parts)')
        print('the page is up to date')
    elif new != old:
        PAGE.write_text(new, encoding='utf-8'); print(f'{PAGE.relative_to(ROOT)}: {len(new) // 1000} kB from {len(list(PARTS.iterdir()))} parts')
    else:
        print('the page is up to date')
