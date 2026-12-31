# Usage: python site-tools/diagrams/manta.py  (run from the repo root, needs playwright)
# Own drawings of the Manta 5 SE V2 DC for docs/38-manta-assembly.md: docs/images/build/manta-exploded.png and manta-steps.png.
# Plate thickness, wheelbase, hole patterns and part counts are the maker's; outlines are schematic, taken from a photo of the Velox from above.
import asyncio
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/images/build'
INK, SOFT, PAPER, BLUE = '#17212B', '#51606E', '#F4F7F9', '#1564D6'
CARBON, PURPLE, BOARD, METAL, BLACK, RED, TEAL, ALU, YELLOW = '#39434D', '#7D43B8', '#1F6B4A', '#5A6672', '#2A3036', '#C4342B', '#19A7BD', '#B9C3CC', '#E3B51E'
AZ, EL = math.radians(145), math.radians(31)                     # looking from the front, from above


def flat(x, y, z):
    a = x * math.cos(AZ) - y * math.sin(AZ); b = x * math.sin(AZ) + y * math.cos(AZ)       # b: away from the eye
    return a, -(z * math.cos(EL) + b * math.sin(EL)), b


def tint(c, f):
    r = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#' + ''.join(f'{max(0, min(255, int(v * f if f <= 1 else v + (255 - v) * (f - 1)))):02x}' for v in r)


def pale(c):
    r = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; g = sum(r) / 3; return '#' + ''.join(f'{int(0.24 * (0.5 * v + 0.5 * g) + 0.76 * 232):02x}' for v in r)


def circle(x, y, r, n=28):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def mirror(p):
    return [(-x, y) for x, y in reversed(p)]


class Part:
    def __init__(self, name, poly, z, h, color, holes=(), order=0):
        self.name, self.poly, self.z, self.h, self.color, self.holes, self.order = name, poly, z, h, color, holes, order

    def draw(self, up=0.0, ghost=False):
        c = pale(self.color) if ghost else self.color; e = '#B9C3CC' if ghost else tint(self.color, 0.45); o = []; P = self.poly; z0, z1 = self.z + up, self.z + self.h + up
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0:
            P = P[::-1]
        side = []
        for a, b in zip(P, P[1:] + P[:1]):                       # walls that face the eye, far ones first
            nx, ny = b[1] - a[1], a[0] - b[0]; away = nx * math.sin(AZ) + ny * math.cos(AZ)
            if away < 0:
                q = [flat(*a, z0), flat(*b, z0), flat(*b, z1), flat(*a, z1)]; light = 0.62 + 0.22 * (nx * math.cos(AZ) - ny * math.sin(AZ)) / (math.hypot(nx, ny) or 1); side.append((q[0][2] + q[1][2], q, light))
        for _, q, light in sorted(side, key=lambda t: -t[0]):
            f = tint(c, 0.93 if ghost else light); o.append(f'<path d="M{" L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in q)} Z" fill="{f}" stroke="{f}" stroke-width=".4"/>')
        d = 'M' + ' L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in (flat(x, y, z1) for x, y in P)) + ' Z'
        for h in self.holes:
            d += ' M' + ' L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in (flat(x, y, z1) for x, y in h)) + ' Z'
        o.append(f'<path d="{d}" fill="{c if ghost else tint(c, 1.1)}" fill-rule="evenodd" stroke="{e}" stroke-width=".55" stroke-linejoin="round"/>'); return ''.join(o)


# ---- the parts, millimetres: x right, y to the front, z up -----------------------------------------------------------------------
MF, MR, HOLE = (90, 68), (90, -68), 1.6
right = [(0, 62), (12, 62), (17, 50), (21, 44), (21, 24), (17, 14), (17, 2), (21, -6), (21, -26), (17, -36), (17, -80), (12, -86), (0, -86)]
BODY = right + mirror(right)[1:-1]
stack = [(sx * 15.25, 10 + sy * 15.25) for sx in (-1, 1) for sy in (-1, 1)]; posts = [(sx * 15, y) for sx in (-1, 1) for y in (-24, -72)]


def arm(root, motor, side):
    (x0, y0), (x1, y1) = root, motor; a = math.atan2(y1 - y0, x1 - x0); c, s = math.cos(a), math.sin(a); L = math.hypot(x1 - x0, y1 - y0)
    shape = [(-7, -13), (6, -13), (18, -7.5), (L - 13, -5.5)] + [(L + 14 * math.cos(t), 14 * math.sin(t)) for t in [math.radians(v) for v in range(-150, 151, 15)]] + [(L - 13, 5.5), (18, 7.5), (6, 13), (-7, 13)]
    at = lambda u, v: (side * (x0 + u * c - v * s), y0 + u * s + v * c); holes = [circle(*at(L + 8 * i, 8 * j), 1.7, 10) for i in (-1, 1) for j in (-1, 1)] + [circle(*at(L, 0), 3.6, 12)]
    return [at(*p) for p in shape], holes


def cyl(name, x, y, r, z, h, c, **k):
    return Part(name, circle(x, y, r), z, h, c, **k)


def box(name, x, y, w, d, z, h, c, **k):
    return Part(name, [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)], z, h, c, **k)


arms = [Part('arm', *(lambda p: (p[0], 3, 6, CARBON, p[1]))(arm(r, m, s))) for r, m in (((13, -16), MR), ((13, 34), MF)) for s in (1, -1)]
bottom = [Part('bottom', BODY, 0, 3, CARBON, [circle(*p, HOLE, 10) for p in stack + posts])]; middle = [Part('middle', BODY, 9, 3, CARBON, [circle(*p, HOLE, 10) for p in stack + posts])]
standoffs = [cyl('post', x, y, 2.7, 12, 20, METAL) for x, y in posts]; cam = [Part('cam', [(s * 12, 26), (s * 17.5, 26), (s * 17.5, 84), (s * 12, 84)], 12, 20, PURPLE) for s in (1, -1)]
motors = [cyl('motor', s * x, y, 13.6, 9, 17, METAL) for x, y in (MR, MF) for s in (1, -1)]; feet = [cyl('foot', s * x, y, 14.5, 0, 3, PURPLE) for x, y in (MR, MF) for s in (1, -1)]
shafts = [cyl('shaft', s * x, y, 3, 26, 8, ALU) for x, y in (MR, MF) for s in (1, -1)]
esc = [box('esc', 0, 10, 41, 45, 15, 3.5, BOARD)] + [cyl('grommet', *p, 3.4, 18.5, 3.5, YELLOW) for p in stack]; fc = [box('fc', 0, 10, 37, 37, 22, 2.5, BLACK), box('chip', 0, 8, 11, 11, 24.5, 1.4, METAL)] + [cyl('nut', *p, 3.3, 24.5, 3.2, '#20252A') for p in stack]
vtx = [box('vtx', 0, -48, 25, 34, 13, 7, ALU)]; xt = [box('xt60', 0, -84, 17, 12, 13, 9, YELLOW)]; camera = [box('camera', 0, 70, 20, 17, 13, 19, BLACK)]
lens = [Part('lens', circle(0, 85, 6.5), 17, 9, '#11161B')]
sides = [Part('side', [(s * 19.5, -20), (s * 21, -20), (s * 21, 24), (s * 19.5, 24)], 12, 20, PURPLE) for s in (1, -1)]
topright = [(0, 44), (13, 44), (18, 36), (18, -72), (13, -86), (0, -86)]; top = [Part('top', topright + mirror(topright)[1:-1], 32, 2, CARBON, [circle(*p, HOLE, 10) for p in posts] + [[(-12, y), (12, y), (12, y + 4), (-12, y + 4)] for y in (14, -50)])]
gps = [box('gps', 0, 50, 26, 22, 34, 8, BLACK)]; pad = [box('pad', 0, -18, 30, 60, 34, 1.5, PURPLE)]; battery = [box('battery', 0, -18, 38, 76, 36, 40, BLACK), box('strap', 0, -40, 39, 14, 36, 41, '#2E7D4F'), box('mid', 0, -18, 38, 30, 36, 40, BLACK), box('strap', 0, 4, 39, 14, 36, 41, '#2E7D4F'), box('nose', 0, 15.5, 38, 9, 36, 40, BLACK)]


def prop(x, y, z, turn):
    o = []
    for k in range(3):
        a = turn + k * 2 * math.pi / 3; pts = [(4, -4), (22, -9), (48, -7), (64, 1), (46, 5), (20, 5), (4, 4)]; o.append(Part('blade', [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in pts], z, 1.4, TEAL))
    return o + [cyl('hub', x, y, 6, z - 1, 5, TEAL), cyl('nut', x, y, 4.4, z + 4, 6, BLUE)]


props = [p for i, (x, y) in enumerate((MR, MF)) for s in (1, -1) for p in prop(s * x, y, 28, 0.35 + i * 1.1 + (s < 0) * 0.7)]


def text(x, y, s, size=9, color=INK, w=700, anchor='start'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{color}" text-anchor="{anchor}">{s.replace("&", "&amp;")}</text>'


def screw(x, y, z0, z1, color=BLUE):
    a, b = flat(x, y, z0), flat(x, y, z1); return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{color}" stroke-width="2"/><ellipse cx="{a[0]:.1f}" cy="{a[1]:.1f}" rx="3.4" ry="1.9" fill="{color}"/>'


def notes(items, x, anchor, lo, hi):
    """labels in one column, in the order of their points so that the thin lines do not cross, pushed apart until none overlap"""
    items = sorted(items, key=lambda t: t[0][1]); need = [13 + 9.6 * len(t[2]) + 7 for t in items]; ys = [t[0][1] for t in items]
    for _ in range(200):
        for i in range(len(ys) - 1):
            d = ys[i] + need[i] - ys[i + 1]
            if d > 0:
                ys[i] -= d / 2; ys[i + 1] += d / 2
        ys[0] = max(ys[0], lo); ys[-1] = min(ys[-1], hi - need[-1] + 13)
    k, o = 1 if anchor == 'start' else -1, ''
    for (p, head, sub), y in zip(items, ys):
        o += f'<path d="M{p[0]:.1f} {p[1]:.1f} L{x - 18 * k:.1f} {y - 3:.1f} H{x - 4 * k:.1f}" stroke="{SOFT}" stroke-width=".7" fill="none"/><circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="1.6" fill="{SOFT}"/>' + text(x, y, head, 10.4, INK, 700, anchor) + ''.join(text(x, y + 9.6 * (i + 1), t, 8.2, SOFT, 500, anchor) for i, t in enumerate(sub))
    return o


def group(layers):
    """[(parts, up, ghost)] from the bottom to the top; within a layer the far ones first"""
    o = ''
    for parts, up, ghost in layers:
        far = lambda p: -sum(flat(x, y, 0)[2] for x, y in p.poly) / len(p.poly) + p.z * 0.001
        for p in (parts if parts and parts[0].name in ('blade', 'battery', 'esc', 'fc') else sorted(parts, key=far)):
            o += p.draw(up, ghost)
    return o


def exploded():
    U = dict(foot=-78, bottom=-46, arm=0, motor=26, middle=40, post=78, esc=104, fc=138, top=208); o = ''
    line = lambda x, y, a, b: (lambda p, q: f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{BLUE}" stroke-width=".8" stroke-dasharray="2 2.4"/>')(flat(x, y, a), flat(x, y, b)); M4 = [(k * x, y) for x, y in (MR, MF) for k in (1, -1)]
    o += group([(feet, U['foot'], False)]) + ''.join(line(*m, U['foot'] + 3, 3) for m in M4) + group([(bottom, U['bottom'], False)]) + ''.join(line(*p, U['bottom'] + 3, 3) for p in posts)
    o += group([(arms, U['arm'], False)]) + ''.join(line(*m, 9, U['motor'] + 9) for m in M4) + group([(motors + shafts, U['motor'], False)]) + ''.join(line(*p, 9, U['middle'] + 9) for p in posts) + group([(middle, U['middle'], False)]) + ''.join(line(*p, U['middle'] + 12, U['post'] + 12) for p in posts)
    o += group([(xt, U['post'], False), (standoffs[2:] + standoffs[:0], U['post'], False), (vtx, U['post'], False), (standoffs, U['post'], False)]) + ''.join(line(*p, U['middle'] + 12, U['esc'] + 15) for p in stack) + group([(esc, U['esc'], False)]) + ''.join(line(*p, U['esc'] + 22, U['fc'] + 22) for p in stack) + group([(fc, U['fc'], False), (camera, U['post'] - 14, False), (lens, U['post'] - 14, False), (cam, U['post'] - 14, False)])
    o += ''.join(line(*p, U['post'] + 32, U['top'] + 32) for p in posts) + group([(top, U['top'], False), (pad, U['top'], False), (gps, U['top'], False)]); A = flat
    left = [(A(-10, -60, U['top'] + 34), 'Top plate, 2 mm', ['4 × M3 × 6 countersunk into the standoffs,', 'battery pad on top, straps through the slots']), (A(-18, 10, U['fc'] + 23), 'Flight controller', ['arrow to the front, nylon nuts only snug']), (A(-20, 8, U['esc'] + 17), 'ESC', ['4 × M3 × 30 from below, 30.5 × 30.5 mm,', 'rubber grommets under and over it']), (A(15, 84, U['post'] + 8), 'Camera plates', ['aluminium, left and right']), (A(0, 86, U['post'] + 8), 'Camera', ['14 to 20 mm wide']), (A(62, 57, 9), 'Front arms, 6 mm', ['almost straight out: that is the deadcat,', 'no props in the picture'])]
    right = [(A(-8, 44, U['top'] + 42), 'GPS and GoPro mount', ['the GPS needs a free view of the sky']), (A(-8, -48, U['post'] + 20), 'Video transmitter', ['M2 holes 20 × 20 and 25.5 × 25.5 mm']), (A(-15, -72, U['post'] + 28), '4 standoffs, 20 mm', ['make the room for the stack']), (A(-14, -70, U['middle'] + 11), 'Middle plate, 3 mm', []), (A(-90, -68, U['motor'] + 24), 'Motors', ['16 × 16 mm, 4 × M3 × 12 each']), (A(-58, -45, 9), 'Rear arms, 6 mm', ['swept back']), (A(-12, -80, U['bottom'] + 3), 'Bottom plate, 3 mm', ['4 × M3 × 16 countersunk from below,', 'through both plates into the standoffs']), (A(-90, -68, U['foot'] + 2), 'Foot pads', ['under the arm, held by the motor screws'])]
    L = [t for t in left + right if t[0][0] < 6]; R = [t for t in left + right if t[0][0] >= 6]; o += notes(L, -186, 'end', -262, 160) + notes(R, 186, 'start', -262, 172)
    f, g = flat(0, 150, -46), flat(0, 112, -46); a = math.degrees(math.atan2(f[1] - g[1], f[0] - g[0])); o += f'<path d="M{g[0]:.1f} {g[1]:.1f} L{f[0]:.1f} {f[1]:.1f}" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/><path d="M-8 -5 L0 0 L-8 5" transform="translate({f[0]:.1f} {f[1]:.1f}) rotate({a:.0f})" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' + text(f[0] - 4, f[1] + 14, 'front', 10.4, INK, 700, 'middle')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-350 -320 700 474" width="1750" height="1185"><rect x="-350" y="-320" width="700" height="474" fill="{PAPER}"/>' + text(-326, -286, 'Manta 5 SE V2 DC, layer by layer', 20) + text(-326, -271, 'Schematic drawing. Thickness, holes and counts from the maker.', 9.4, SOFT, 500) + o + '</svg>'


def panel(x, y, n, title, lines, body, zoom=1.02, down=138):
    W, H = 330, 262
    return f'<g transform="translate({x} {y})"><rect width="{W}" height="{H}" rx="4" fill="#fff"/><circle cx="24" cy="25" r="12.5" fill="{INK}"/>' + text(24, 29.6, str(n), 13.5, '#fff', 700, 'middle') + text(44, 30, title, 14.5) + ''.join(text(24, H - 9 - 11.5 * (len(lines) - 1 - i), s, 9.4, SOFT, 500) for i, s in enumerate(lines)) + f'<g transform="translate({W / 2} {down}) scale({zoom})">{body}</g></g>'


def steps():
    base = [(bottom, 0, True), (arms, 0, True)]; frame = base + [(middle, 0, True)]; s = []
    s.append(('Arms onto the bottom plate', ['Logo side down. Front arms almost straight out, rear arms', 'swept back. Put all screws in by hand first.'], group([(bottom, 0, False), (arms, 16, False)])))
    s.append(('Middle plate and standoffs', ['4 × M3 × 16 countersunk from below: 3 + 6 + 3 mm of carbon', 'leave 4 mm for the thread of the standoff.'], group(base + [(middle, 14, False), (standoffs, 26, False)]) + ''.join(screw(*p, -30, -14) for p in posts)))
    s.append(('Camera plates, buzzer', ['Aluminium plates left and right at the front. Buzzer and its', 'bracket now, later it is out of reach.'], group(frame + [(standoffs, 0, True), (cam, 10, False)])))
    s.append(('Motors with foot pads', ['Pad under the arm, 4 × M3 × 12 from below, blue threadlocker.', 'Check the length first (see text). Wires towards the body.'], group([(feet, -22, False)]) + ''.join(screw(sx * (x + 8 * i), y + 8 * j, -36, -26) for x, y in (MR, MF) for sx in (1, -1) for i in (-1, 1) for j in (-1, 1)) + group(frame + [(standoffs + cam, 0, True), (motors + shafts, 12, False)])))
    s.append(('ESC, then everything on it', ['4 × M3 × 30 from below, grommets, ESC. Solder the motors,', 'battery lead and capacitor before the next board goes on.'], group(frame + [(motors + shafts, 0, True), (standoffs + xt, 0, True), (esc, 12, False), (cam, 0, True)])))
    s.append(('Video transmitter and socket', ['Video transmitter with heat sink behind the stack, battery', 'socket at the tail (the 2 × M2.5 × 8). Antenna on before power.'], group(frame + [(motors + shafts, 0, True), (xt + vtx, 10, False), (standoffs, 0, True), (esc, 0, True), (cam, 0, True)])))
    s.append(('Flight controller and camera', ['Arrow to the front, plug in the harness, nylon nuts only snug.', 'Camera between the plates, tilt it later.'], group(frame + [(motors + shafts, 0, True), (xt + vtx + standoffs, 0, True), (esc, 0, True), (fc, 10, False), (cam, 0, True), (camera + lens, 0, False)])))
    s.append(('Top plate, GPS, side plates', ['First power-up with the smoke stopper, then close it:', '4 × M3 × 6 countersunk. GPS on top at the front, nothing over it.'], group(frame + [(motors + shafts, 0, True), (xt + standoffs, 0, True), (cam + camera + lens, 0, True), (sides, 0, False), (top, 12, False), (pad, 12, False), (gps, 12, False)])))
    s.append(('Battery, and props last', ['Props only for flying. Front left and rear right turn', 'counter-clockwise (props out). Battery centred, both straps tight.'], group(frame + [(motors + shafts, 0, True), (cam + camera + lens, 0, True), (sides, 0, True), (top, 0, True), (gps, 0, True), (battery, 0, False), (props, 0, False)]), 0.8, 152))
    W, H = 3 * 330 + 4 * 14, 3 * 262 + 4 * 14
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 1.7:.0f}" height="{H * 1.7:.0f}"><rect width="{W}" height="{H}" fill="#DFE6EB"/>' + ''.join(panel(14 + (i % 3) * 344, 14 + (i // 3) * 276, i + 1, *p) for i, p in enumerate(s)) + '</svg>'


async def shoot():
    from playwright.async_api import async_playwright
    f = ROOT / 'site-tools/diagrams/fonts'; face = ''.join(f"@font-face{{font-family:B;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode((f / f'barlow-semi-condensed-latin-{w}-normal.woff2').read_bytes()).decode()})}}" for w in (500, 700))
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page()
        for name, svg in (('manta-exploded', exploded()), ('manta-steps', steps())):
            w, h = (int(float(svg.split(k + '="')[1].split('"')[0])) for k in (' width', ' height')); await g.set_viewport_size({'width': w, 'height': h}); await g.set_content(f'<style>{face}body{{margin:0}}svg{{display:block;font-family:B}}</style>{svg}'); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(200); await g.screenshot(path=str(OUT / f'{name}.png')); print(name, w, h)
        await b.close()


if __name__ == '__main__':
    asyncio.run(shoot())
