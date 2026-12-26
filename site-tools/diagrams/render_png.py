# Usage: python site-tools/diagrams/render_png.py docs/images/a.svg [...]   (needs: pip install playwright; playwright install chromium)
# Renders each SVG to a PNG next to it, 1600 px wide.
import sys, os
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    exe = os.environ.get('CHROME')
    b = p.chromium.launch(**({'executable_path': exe} if exe else {}))
    for f in sys.argv[1:]:
        f = os.path.abspath(f)
        pg = b.new_page(viewport={'width': 800, 'height': 600})
        pg.goto('file://' + f)
        w = pg.evaluate("document.documentElement.viewBox.baseVal.width")
        pg.set_viewport_size({'width': 1600, 'height': 1000})
        pg.evaluate("(()=>{const s=document.documentElement;const vb=s.viewBox.baseVal;s.setAttribute('width',1600);s.setAttribute('height',1600*vb.height/vb.width)})()")
        pg.locator('svg').screenshot(path=f[:-4] + '.png')
        pg.close()
        print('png', f[:-4] + '.png')
    b.close()
