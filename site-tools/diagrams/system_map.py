# Usage: python site-tools/diagrams/system_map.py  (run from the repo root, needs playwright)
# The poster of the whole project as a line map: docs/images/system-map.svg, .png and docs/system-map.pdf (A2).
# A line = what travels (sticks, picture, telemetry, AI ...), a station = a part or a piece of software. Stations are links to the docs.
import asyncio
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = 'https://subraumkontinuum.github.io/fpv-5inch-build/'
W, H = 2400, 1697
INK, SOFT, PAPER = '#17212B', '#51606E', '#F4F7F9'
BLUE, MAG, ORANGE, GREEN, VIOLET, GRAPH, AMBER = '#1564D6', '#D1128B', '#EE7410', '#0F8F57', '#7B4DDB', '#4B5561', '#C99A00'
CMD, AIR, HUM, CPT, AI, SIM, LIF, LRN = 330, 580, 800, 985, 1165, 1330, 1465, 1600      # rows
o = []


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text(x, y, s, size=15, color=SOFT, weight=500, anchor='start', extra=''):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def way(points, r=26):
    """polyline with rounded corners"""
    d = f'M{points[0][0]} {points[0][1]}'
    for a, b, c in zip(points, points[1:], points[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        q = min(r, la / 2, lc / 2)
        p1 = [b[i] + (a[i] - b[i]) * q / la for i in (0, 1)]
        p2 = [b[i] + (c[i] - b[i]) * q / lc for i in (0, 1)]
        d += f' L{p1[0]:.1f} {p1[1]:.1f} Q{b[0]} {b[1]} {p2[0]:.1f} {p2[1]:.1f}'
    return d + f' L{points[-1][0]} {points[-1][1]}'


def line(color, *points, w=10, dash=None):
    o.append(f'<path d="{way(points)}" fill="none" stroke="{PAPER}" stroke-width="{w + 5}" stroke-linecap="butt"/>' if not dash else '')
    o.append(f'<path d="{way(points)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}"' if dash else ' stroke-linecap="round"') + '/>')


def heads(*marks):
    """white arrow heads on a line: (x, y, direction in degrees, 0 = right)"""
    for x, y, a in marks:
        o.append(f'<path d="M-4 -4.2 L2.6 0 L-4 4.2" transform="translate({x} {y}) rotate({a})" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def radio(x1, y1, x2, y2, color):
    """a stretch through the air: waves instead of a cable"""
    n = 5
    a = math.degrees(math.atan2(y2 - y1, x2 - x1))
    for i in range(n):
        f = (i + 0.5) / n
        o.append(f'<path d="M-5 -11 Q7 0 -5 11" transform="translate({x1 + (x2 - x1) * f:.1f} {y1 + (y2 - y1) * f:.1f}) rotate({a})" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')


def zone(x, y, w, h, fill, head=None, hx=None, hy=None, c=22):
    d = f'M{x + c} {y} H{x + w - c} L{x + w} {y + c} V{y + h - c} L{x + w - c} {y + h} H{x + c} L{x} {y + h - c} V{y + c} Z'
    o.append(f'<path d="{d}" fill="{fill}"/>')
    if head:
        text(hx or x + 24, hy or y + 36, head, 21, INK, 700)


def station(x, y, name, facts, link, where='above', state='real', wide=0, tall=0, size=19):
    """state: real = works on the real thing, sim = in simulators so far, built = built, not tried yet"""
    lines, dx, anchor = len(facts), 0, 'middle'
    if where == 'above':
        ty = y - 24 - tall - 17 * lines
    elif where == 'below':
        ty = y + 37 + tall
    else:
        side, _, up = where.partition('-')
        dx, anchor = (22 + wide, 'start') if side == 'right' else (-22 - wide, 'end')
        ty = y - 24 - 17 * lines if up == 'up' else y + 32 if up == 'down' else y + 6 - 8.5 * lines
    o.append(f'<a href="{SITE}{link}" target="_top">')
    o.append(f'<rect x="{x - 11 - wide}" y="{y - 11 - tall}" width="{22 + 2 * wide}" height="{22 + 2 * tall}" rx="11" fill="#fff" stroke="{INK}" stroke-width="4.5"' + (' stroke-dasharray="4.4 3.6"' if state == 'built' else '') + '/>')
    if state == 'real':
        o.append(f'<rect x="{x - 4.5 - wide}" y="{y - 4.5 - tall}" width="{9 + 2 * wide}" height="{9 + 2 * tall}" rx="4.5" fill="{INK}"/>')
    text(x + dx, ty, name, size, INK, 700, anchor)
    for i, f in enumerate(facts):
        text(x + dx, ty + 18 + 17 * i, f, 14.5, SOFT, 500, anchor)
    o.append('</a>')


def quad(x, y, mm, ducts, arms):
    """top view, to scale: 0.42 units per millimetre"""
    d, r = mm * 0.42 / 2 / math.sqrt(2), (130 if not ducts else 45) * 0.42 / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(f'<line x1="{x}" y1="{y}" x2="{x + sx * d:.1f}" y2="{y + sy * d:.1f}" stroke="{INK}" stroke-width="{arms}" stroke-linecap="round"/>')
            o.append(f'<circle cx="{x + sx * d:.1f}" cy="{y + sy * d:.1f}" r="{r:.1f}" fill="{BLUE}" fill-opacity=".13" stroke="{INK}" stroke-width="{3 if ducts else 1.2}"/>')
    b = mm * 0.07
    o.append(f'<rect x="{x - b / 2:.1f}" y="{y - b * 0.9:.1f}" width="{b:.1f}" height="{b * 1.8:.1f}" rx="3" fill="{INK}"/>')


# ---- zones -------------------------------------------------------------------------------------------------------------------
o.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
zone(262, 175, 630, 520, '#E3E6F6', 'In the hands: RadioMaster Pocket')
zone(930, 90, 1420, 605, '#D9E9F4', 'In the air: three quads, one chain')
zone(640, 878, 1710, 652, '#E6EAEE', 'On the PC')
zone(1082, 896, 1250, 500, '#FBE9F3', 'In the browser: one page, nothing to install')
zone(1082, 1546, 1268, 138, '#ECE7DA')

# ---- lines, from the back to the front -----------------------------------------------------------------------------------------
line(GRAPH, (1310, CMD), (1060, AIR), (1040, AIR), (1040, 1562), (1078, LRN), (1922, LRN), (1960, 1562), (1960, AI), w=8)
line(GRAPH, (1960, 1300), (1905, 1245), (1520, 1245), (1440, AI), w=8)
heads((1040, 860, 90), (1300, LRN, 0), (1530, LRN, 0), (1750, LRN, 0), (1960, 1440, -90), (1700, 1245, 180))
line(AMBER, (1580, 170), (1580, CMD), w=8)
heads((1580, 250, 90))
line(VIOLET, (1180, AI), (1180, 1290), (1220, SIM), (2184, SIM), (2223, 1291), (2223, AI))
line(VIOLET, (827, AI), (827, 1418), (868, 1459), (2198, 1459), (2237, 1420), (2237, AI))
heads((1180, 1220, 90), (1400, SIM, 0), (1950, SIM, 0), (827, 1250, 90), (1100, 1459, 0), (1800, 1459, 0), (2237, 1380, -90))
line(ORANGE, (1620, AIR), (2230, AIR), (2230, 648))
line(ORANGE, (1960, 925), (2230, 925), w=8, dash='11 7')
line(ORANGE, (2230, CPT), (2040, CPT), w=8)
line(ORANGE, (2230, 736), (2230, AI))
line(ORANGE, (2230, HUM), (200, HUM), (150, 750), (150, AIR))
heads((1770, AIR, 0), (2080, AIR, 0), (2230, 1070, 90), (2140, CPT, 180), (1500, HUM, 180), (800, HUM, 180))
line(GREEN, (1310, AIR), (1310, 337), (978, 337))
line(GREEN, (850, 337), (567, 337), (567, 1104), (621, 1158), (820, 1158), (867, 1158), (1040, CPT), (1750, CPT))
line(GREEN, (1310, CMD), (1430, 450), (1780, 450), (1910, AIR), w=8)
line(GREEN, (560, AIR), (150, AIR), w=8)
line(GREEN, (1300, 1472), (862, 1472), (813, 1423), (813, AI), w=8)
heads((1310, 470, -90), (1180, 337, 180), (670, 337, 180), (567, 950, 90), (950, 1075, -45), (1380, CPT, 0), (1625, CPT, 0), (1600, 450, 0), (455, AIR, 180), (250, AIR, 180), (980, 1472, 180), (813, 1340, -90))
line(MAG, (2230, AI), (820, AI))
line(MAG, (800, 1172), (615, 1172), (553, 1110), (553, 342), w=10, dash='15 8')
line(MAG, (930, 1245), (1360, 1245), (1440, AI), w=7, dash='11 7')
heads((2100, AI, 180), (1830, AI, 180), (1570, AI, 180), (1310, AI, 180), (1010, AI, 180))
line(BLUE, (150, AIR), (150, 374), (200, 324), (850, 324))
line(BLUE, (978, 324), (1850, 324))
heads((150, 450, -90), (455, 324, 0), (690, 324, 0), (1180, 324, 0), (1450, 324, 0), (1720, 324, 0))
radio(864, 316, 964, 316, BLUE)
radio(964, 345, 864, 345, GREEN)
radio(2230, 660, 2230, 724, ORANGE)
text(914, 292, '2.4 GHz', 16, INK, 700, 'middle')
text(2208, 706, '5.8 GHz, 25 mW', 16, INK, 700, 'end')
o.append(f'<path d="M1850 346 C1850 470 1730 500 1640 562" fill="none" stroke="{INK}" stroke-width="2.6" stroke-dasharray="1 8" stroke-linecap="round"/><path d="M1652 547 L1638 563 L1659 561" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
text(1874, 372, 'the quad moves: the gyro', 14.5, INK)
text(1874, 389, 'feels it, the camera sees it', 14.5, INK)

# ---- stations -----------------------------------------------------------------------------------------------------------------
station(350, 324, 'Sticks, switches, dial', ['SA arms, SB picks the mode', 'S1 tames the throttle'], '15-radio/#switches-target-layout-every-model')
station(560, CMD, 'EdgeTX mixer', ['one model per quad;', 'the AI gets in only by SB'], '15-radio/', tall=5, wide=5)
station(780, CMD, 'ELRS transmitter', ['250 packets a second,', 'one every 4 ms'], '15-radio/#step-4-expresslrs-and-binding', tall=5)
station(560, AIR, 'Script and telemetry', ['mnvr.lua: 31 manoeuvres, macros,', 'AI commands; telemetry to the PC'], '31-scripted-manoeuvres/', 'right', wide=5)
station(350, AIR, 'Speaker', ['battery, flight mode, link'], '15-radio/#step-6-telemetry-alarms-and-callouts', 'below')
station(1040, CMD, 'Receiver', ['RP3; on board', 'in the whoop'], '23-signal-flow/', tall=5)
station(1310, CMD, 'Flight controller', ['Betaflight: modes, rates, PID, filters;', 'every 0.125 ms on the Velox'], '05-velox-betaflight/', tall=5, wide=5)
station(1580, 324, 'ESC', ['DShot in, motor speed back;', '4 × 70 A, whoop 4 × 12 A'], '04-velox-wiring/', 'below')
station(1850, 324, 'Motors and props', ['5.1 inch open, whoop in ducts;', 'speed up in 24 ms, whoop 40 ms'], '34-ai-pilot/#the-flight-model')
station(1580, 170, 'Battery', ['5 inch: 6S 1300 mAh', 'whoop: 1S 680 mAh, up to 4.35 V'], '33-meteor75-pro-ii/#battery-and-charging', 'right')
station(1310, AIR, 'Sensors', ['gyro, accelerometer; on the 5 inch', 'also GPS, compass, barometer'], '23-signal-flow/#feedback-loops-inside-the-quad', 'below')
station(1040, AIR, 'Blackbox', ['records every', 'flight on board'], '25-noise-and-filters/', 'right-down')
station(1620, AIR, 'Camera', ['analog: hardly any delay'], '17-video/', 'below')
station(1910, AIR, 'OSD', ['the flight controller writes battery,', 'mode and timer into the picture'], '05-velox-betaflight/', 'below')
station(2230, AIR, 'Video transmitter', ['analog,', 'Velox R4, whoop R6'], '17-video/#setting-up-the-vtx')
station(2230, HUM, 'Skydroid receiver', ['turns up as a normal', 'USB camera'], '17-video/#finding-the-channel-on-the-skydroid', 'left-up')
station(1700, HUM, 'Phone, tablet, PC', ['the picture on any screen,', 'on the page with flight line and HUD'], '17-video/')
station(1300, HUM, 'Meta Quest 2', ['as goggles,', 'the room stays visible'], '18-mixed-reality-quest/')
station(820, AI, 'Bridge', ['live_telemetry.py or', 'the browser itself'], '30-ground-station/', 'left-up', tall=5, wide=6)
station(820, SIM, 'vJoy', ['a joystick made', 'of software'], '34-ai-pilot/#stage-2-liftoff-with-the-vjoy-bridge', 'left', wide=6)
station(1300, LIF, 'Liftoff', ['own tracks with orange gates; sends place and attitude'], '30-ground-station/#liftoff-simulator', 'below', tall=5, size=19)
station(930, 1245, 'LLM', ['orders over MCP,', 'never the sticks'], '34-ai-pilot/#stage-6-an-llm-on-top', 'below', 'built')
station(1250, CPT, 'Cockpit', ['flight display, battery,', 'warnings, HUD, voice'], '30-ground-station/#what-the-live-tab-shows', 'below')
station(1500, CPT, 'Flight line and map', ['where it will be in a moment,', 'way home, limits'], '30-ground-station/#flight-path-prediction', 'below')
station(1750, CPT, 'Recording', ['replay, CSV, GPX,', 'flight clip'], '30-ground-station/#sessions-recording-export-replay', 'below')
station(1960, 925, 'DJI drone', ['streams over the phone', 'and Wi-Fi (RTMP)'], '40-object-detection/#the-camera-of-a-dji-drone', 'left', 'built')
station(2040, CPT, 'Finds and counts', ['cars and people, live', 'and in your own videos'], '40-object-detection/', 'below')
station(2230, AI, 'Picture', ['camera, game', 'or simulator'], '30-ground-station/#fpv-video-on-the-same-page', 'left-up', wide=6)
station(1960, AI, 'Sees', ['a colour, a marked object,', 'gates of any colour'], '34-ai-pilot/#the-gate-eye', state='sim')
station(1700, AI, 'Remembers', ['where it is and where the gates', 'stand, the wind, a picture to hold'], '34-ai-pilot/#gate-memory', state='sim')
station(1440, AI, 'Decides', ['rules, trained networks,', 'hold position'], '34-ai-pilot/', state='sim')
station(1180, AI, 'Limits', ['at most 30 % stick,', 'your stick or SB wins'], '34-ai-pilot/#safety-rules-all-stages', state='sim')
station(1700, SIM, 'Built-in simulator', ['five courses, RaceGOW tracks, a room, the cube;', 'wind, a broken picture, late sticks'], '30-ground-station/#built-in-simulator')
station(1180, LRN, 'Reading the logs', ['all flights in the', 'Blackbox tab'], '31-scripted-manoeuvres/#tuning-report-from-the-blackbox', 'below')
station(1410, LRN, 'Flight model', ['thrust, motor lag, battery sag', 'from 24 minutes of real flight'], '34-ai-pilot/#the-flight-model', 'below')
station(1640, LRN, 'Training', ['copies a teacher in three', 'simulators, then on its own'], '34-ai-pilot/#stage-5-mini-simulator-and-training', 'below')
station(1860, LRN, 'Networks', ['Angle, Acro, cube,', 'late sticks, gate eye'], '34-ai-pilot/#the-network-for-the-built-in-simulator', 'below', 'sim')
text(1990, 1600, 'Where the AI learns', 21, INK, 700)
text(1990, 1624, 'So far on two CPU cores,', 15)
text(1990, 1643, 'next on the homelab GPU.', 15)
text(2040, 1447, 'game window', 15, INK, 500, 'middle')
text(700, 1496, 'place, attitude, sticks over UDP', 15, INK)

# the pilot
o.append(f'<a href="{SITE}34-ai-pilot/#safety-rules-all-stages" target="_top"><circle cx="150" cy="{AIR}" r="54" fill="{BLUE}" stroke="{PAPER}" stroke-width="7"/>')
text(150, AIR + 9, 'Pilot', 29, '#fff', 700, 'middle')
o.append('</a>')
text(88, 480, 'hands', 16, INK, 700, 'middle')
text(88, 690, 'eyes', 16, INK, 700, 'middle')
text(236, 564, 'ears', 16, INK, 700, 'middle')
text(592, 736, 'Not flown on a real quad yet:', 15.5, MAG, 700)
text(592, 755, 'the first test comes with the props off', 15.5, MAG)

# the three quads, to scale
quad(2032, 180, 226, False, 6)
quad(2172, 180, 226, False, 6)
quad(2288, 180, 75, True, 3)
for x, n, a, _ in ((2032, 'Velox 5in', '676 g, flying', ''), (2172, 'Argus 5in', 'parts arriving', ''), (2288, 'Meteor75', '45 g, flying', '')):
    text(x, 270, n, 17, INK, 700, 'middle')
    text(x, 288, a, 14.5, SOFT, 500, 'middle')

# ---- title and legend ----------------------------------------------------------------------------------------------------------
text(56, 100, 'The whole loop', 82, INK, 700, extra=' letter-spacing="-1"')
text(60, 140, 'From the stick to the motor, and back through the picture.', 25, SOFT)
y = 925
text(60, y, 'What travels on the lines', 21, INK, 700)
for i, (c, n, d) in enumerate([(BLUE, 'Sticks', 'what the pilot commands'), (ORANGE, 'Picture', 'from the camera to the eyes and the AI'), (GREEN, 'Telemetry', 'what the quad reports back'), (MAG, 'AI', 'sees, remembers, decides, steers'),
                               (VIOLET, 'Simulators', 'the same loop without a real quad'), (GRAPH, 'Learning', 'from flight logs to networks'), (AMBER, 'Power', 'from the battery to the motors')]):
    yy = y + 32 + 30 * i
    o.append(f'<line x1="66" y1="{yy - 5}" x2="112" y2="{yy - 5}" stroke="{c}" stroke-width="10" stroke-linecap="round"/>')
    text(130, yy, n, 17, INK, 700)
    text(222, yy, d, 15.5)
y = 1190
text(60, y, 'How far each part is', 21, INK, 700)
for i, (st, n) in enumerate([('real', 'works, on the real thing'), ('sim', 'works in simulators'), ('built', 'built, not tried yet (dashed lines too)')]):
    yy = y + 30 + 29 * i
    o.append(f'<circle cx="77" cy="{yy - 5}" r="10" fill="#fff" stroke="{INK}" stroke-width="4"' + (' stroke-dasharray="4 3.2"' if st == 'built' else '') + '/>' + (f'<circle cx="77" cy="{yy - 5}" r="4" fill="{INK}"/>' if st == 'real' else ''))
    text(130, yy, n, 16.5, INK)
y = 1345
text(60, y, 'Once around the AI loop on the real quad', 21, INK, 700)
x, k = 60, 2.72
for i, (c, ms, n, d) in enumerate([(ORANGE, 59, 'camera to browser', '59 ms, measured'), (MAG, 5, 'AI looks and decides', '5 ms, with the gate eye 18 ms'), (GRAPH, 66, 'waits for the next line to the radio', 'up to 66 ms'),
                                   (BLUE, 4, 'radio link', '4 ms'), (AMBER, 40, 'motors change speed', '24 to 40 ms, measured')]):
    yy = y + 24 + 46 * i
    o.append(f'<rect x="{x}" y="{yy}" width="{ms * k:.1f}" height="11" rx="2" fill="{c}"' + (' fill-opacity=".45"' if ms == 66 else '') + '/>')
    left = x < 260
    text(x if left else min(x + ms * k, 533), yy + 28, f'{n}: {d}', 15, INK, 500, 'start' if left else 'end')
    x += ms * k
text(60, y + 270, 'Together 0.1 to 0.17 seconds. Hold position held with 0.2 in the simulator.', 15.5, SOFT)
text(60, 1662, 'github.com/subraumkontinuum/fpv-5inch-build', 17, INK, 700)
text(60, 1682, 'As of 2026-12-31. On the website every station is a link.', 14.5)


def main():
    f = ROOT / 'site-tools/diagrams/fonts'
    face = ''.join(f"@font-face{{font-family:'Barlow Semi Condensed';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode((f / f'barlow-semi-condensed-latin-{w}-normal.woff2').read_bytes()).decode()}) format('woff2')}}" for w in (500, 700))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d" font-family="\'Barlow Semi Condensed\',\'Arial Narrow\',Arial,sans-serif">'
           '<title id="t">The whole loop: every part of the project and what travels between them</title><desc id="d">Line map. Sticks go from the pilot through the radio to the motors; the picture comes back from the camera to the eyes and to the AI in the browser; the AI steers through the bridge into the simulators, later into the radio.</desc>'
           f'<style>{face} a{{cursor:pointer}} a:hover text{{text-decoration:underline}}</style>\n' + '\n'.join(s for s in o if s) + '\n</svg>\n')
    (ROOT / 'docs/images/system-map.svg').write_text(svg, encoding='utf-8')

    async def shoot():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.launch(); g = await b.new_page(viewport={'width': W, 'height': H})
            await g.set_content(f'<style>@page{{size:594mm 420mm;margin:0}}body{{margin:0}}svg{{display:block;width:100vw;height:auto}}</style>{svg}'); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(300)
            await g.screenshot(path=str(ROOT / 'docs/images/system-map.png'))
            await g.pdf(path=str(ROOT / 'docs/system-map.pdf'), width='594mm', height='420mm', print_background=True, page_ranges='1'); await b.close()
    asyncio.run(shoot())


if __name__ == '__main__':
    main()
    print('docs/images/system-map.svg, .png, docs/system-map.pdf')
