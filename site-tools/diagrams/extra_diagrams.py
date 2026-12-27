# Usage: python site-tools/diagrams/extra_diagrams.py  (run from the repo root)
# Writes SVG diagrams to docs/images/. PNGs: python site-tools/diagrams/render_png.py
import re
OUT = 'docs/images/'
R = {'coral': ('#FAECE7', '#993C1D', '#712B13'), 'teal': ('#E1F5EE', '#0F6E56', '#085041'),
     'purple': ('#EEEDFE', '#534AB7', '#3C3489'), 'amber': ('#FAEEDA', '#854F0B', '#633806'),
     'gray': ('#EFEFEF', '#5E5E5E', '#444444')}
INK, MUTE, LINE = '#2C2C2C', '#5E5E5E', '#727272'
FONT = 'Inter, Segoe UI, Helvetica, Arial, sans-serif'
DEFS = (f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M1 1 L9 5 L1 9" fill="none" stroke="{LINE}" stroke-width="1.5"/></marker></defs>')


def svg(name, w, h, title, body, bg='#FFFFFF'):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*2}" height="{h*2}" viewBox="0 0 {w} {h}" font-family="{FONT}">\n'
         f'{DEFS}\n<rect width="{w}" height="{h}" fill="{bg}"/>\n')
    if title:
        s += f'<text x="20" y="22" dominant-baseline="central" font-size="15" font-weight="600" fill="{INK}">{title}</text>\n'
    open(OUT + name + '.svg', 'w').write(s + '\n'.join(body) + '\n</svg>\n')


def t(x, y, s, size=12, c=MUTE, w=400, a='middle', extra=''):
    s = str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return f'<text x="{x}" y="{y}" text-anchor="{a}" dominant-baseline="central" font-size="{size}" font-weight="{w}" fill="{c}"{extra}>{s}</text>'


def box(x, y, w, title, sub, c, h=56):
    f, st, tx = R[c]
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{f}" stroke="{st}" stroke-width="1"/>',
            t(x + w / 2, y + 19, title, 14, tx, 600), t(x + w / 2, y + 39, sub, 12, st)]


def ln(x1, y1, x2, y2, d=False, arrow=True):
    da = ' stroke-dasharray="5 4"' if d else ''
    m = ' marker-end="url(#a)"' if arrow else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="1.5"{da}{m}/>'


def pa(d, dash=False):
    da = ' stroke-dasharray="5 4"' if dash else ''
    return f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.5"{da} marker-end="url(#a)"/>'


def cont(x, y, w, h, label):
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="#B3B3B3" stroke-width="1" stroke-dasharray="6 4"/>',
            t(x + 15, y + 18, label, 14, INK, 600, 'start')]


def legend(y, items, x=30, dashed=None):
    o = []
    for c, s in items:
        f, st, _ = R[c]
        o.append(f'<rect x="{x}" y="{y-7}" width="14" height="14" rx="3" fill="{f}" stroke="{st}"/>')
        o.append(t(x + 20, y, s, 12, '#444444', 400, 'start'))
        x += 20 + len(s) * 6.2 + 16
    if dashed:
        o.append(f'<line x1="{x}" y1="{y}" x2="{x+30}" y2="{y}" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        o.append(t(x + 38, y, dashed, 12, '#444444', 400, 'start'))
    return o


# ---------------------------------------------------------------- 1. OSD preview
def osd():
    cfg = open('config/shared/osd-layout.txt').read()
    pos = {k: int(v) for k, v in re.findall(r'set (osd_\w+_pos) = (\d+)', cfg)}
    sample = {'osd_link_quality_pos': 'LQ 9:100', 'osd_gps_sats_pos': 'SAT 14', 'osd_avg_cell_voltage_pos': '3.92V',
              'osd_mah_drawn_pos': '245mAh', 'osd_home_dir_pos': '↑', 'osd_home_dist_pos': '45m',
              'osd_altitude_pos': '12m', 'osd_gps_speed_pos': '38kmh', 'osd_crosshairs_pos': '-+-',
              'osd_throttle_pos': 'THR 50', 'osd_flymode_pos': 'ANGL', 'osd_tim_2_pos': '02:14',
              'osd_warnings_pos': 'LAND NOW'}
    name = {'osd_link_quality_pos': 'link quality', 'osd_gps_sats_pos': 'GPS satellites', 'osd_avg_cell_voltage_pos': 'cell voltage',
            'osd_mah_drawn_pos': 'mAh used', 'osd_home_dir_pos': 'home arrow', 'osd_home_dist_pos': 'home distance',
            'osd_altitude_pos': 'altitude', 'osd_gps_speed_pos': 'GPS speed', 'osd_crosshairs_pos': 'crosshair',
            'osd_throttle_pos': 'throttle = dial limit', 'osd_flymode_pos': 'flight mode', 'osd_tim_2_pos': 'armed time',
            'osd_warnings_pos': 'warnings'}
    cw, ch, X0, Y0 = 20, 26, 30, 50          # 30 x 13 character grid
    W, H = X0 * 2 + 30 * cw, Y0 + 13 * ch + 110
    o = [f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b7fa6"/>'
         f'<stop offset="0.55" stop-color="#a9bccf"/><stop offset="0.56" stop-color="#5d6b45"/><stop offset="1" stop-color="#3b4530"/></linearGradient>',
         f'<rect x="{X0}" y="{Y0}" width="{30*cw}" height="{13*ch}" rx="6" fill="url(#sky)"/>']
    for gx in range(31):
        o.append(f'<line x1="{X0+gx*cw}" y1="{Y0}" x2="{X0+gx*cw}" y2="{Y0+13*ch}" stroke="#ffffff" stroke-opacity="0.07"/>')
    for gy in range(14):
        o.append(f'<line x1="{X0}" y1="{Y0+gy*ch}" x2="{X0+30*cw}" y2="{Y0+gy*ch}" stroke="#ffffff" stroke-opacity="0.07"/>')
    o.append(f'<rect x="{X0+cw}" y="{Y0+ch}" width="{28*cw}" height="{11*ch}" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-dasharray="4 4"/>')
    for k, v in pos.items():
        if v < 2048 or k not in sample:
            continue
        x, y = (v - 2048) % 32, (v - 2048) // 32
        s = sample[k]
        col = '#ffd25a' if k == 'osd_warnings_pos' else '#ffffff'
        o.append(f'<text x="{X0+x*cw+2}" y="{Y0+y*ch+ch/2}" dominant-baseline="central" font-family="DejaVu Sans Mono, Consolas, monospace" '
                 f'font-size="17" font-weight="700" fill="{col}" stroke="#000" stroke-width="2.6" paint-order="stroke">{s}</text>')
    # caption list
    items = [name[k] for k in sample if k in pos]
    o.append(t(X0, Y0 + 13 * ch + 24, 'Dashed frame: one character margin (HDMI Link and some screens crop the edges). Sample values.', 12, MUTE, 400, 'start'))
    row1, row2 = ' · '.join(items[:7]), ' · '.join(items[7:])
    o.append(t(X0, Y0 + 13 * ch + 50, row1, 12, '#444444', 400, 'start'))
    o.append(t(X0, Y0 + 13 * ch + 70, row2, 12, '#444444', 400, 'start'))
    svg('osd-preview', W, H, 'OSD layout v2 (both quads): what the goggles show', o)


# ---------------------------------------------------------------- 2. Pocket switches
def pocket():
    W, H = 700, 470
    o = []
    # body
    o.append('<rect x="150" y="110" width="400" height="230" rx="60" fill="#EFEFEF" stroke="#5E5E5E" stroke-width="1.5"/>')
    o.append('<rect x="290" y="150" width="120" height="70" rx="6" fill="#2C2C2C"/>')
    o.append(t(350, 185, 'EdgeTX', 12, '#E1F5EE', 600))
    for cx in (225, 475):
        o.append(f'<circle cx="{cx}" cy="250" r="46" fill="#FFFFFF" stroke="#5E5E5E" stroke-width="1.5"/>')
        o.append(f'<circle cx="{cx}" cy="250" r="9" fill="#5E5E5E"/>')
    o.append(t(225, 312, 'throttle / yaw', 11))
    o.append(t(475, 312, 'pitch / roll', 11))
    # dial S1 (top right, next to SD)
    o.append('<circle cx="545" cy="125" r="13" fill="#FAEEDA" stroke="#854F0B" stroke-width="1.5"/>')
    o.append('<line x1="545" y1="125" x2="545" y2="114" stroke="#854F0B" stroke-width="2"/>')
    o.append(t(545, 152, 'S1', 11, '#633806', 600))
    o.extend(box(10, 360, 190, 'Dial S1: taming', 'left 50 % · right 100 %', 'amber', 60))
    o.append(pa('M 560 135 L 610 135 L 610 345 L 105 345 L 105 358'))
    # switches on top
    sw = [('SA', 210, '2-pos · CH5 / AUX1', 'ARM: down = armed', 'coral'),
          ('SB', 290, '3-pos · CH6 / AUX2', 'ANGLE, always on', 'teal'),
          ('SC', 410, '3-pos · CH7 / AUX3', 'mid turtle · down beeper', 'purple'),
          ('SD', 490, '2-pos · CH8 / AUX4', 'down = GPS Rescue', 'amber')]
    bx = [10, 185, 360, 535]
    for (n, x, ch_, fn, c), b in zip(sw, bx):
        f, st, tx = R[c]
        o.append(f'<rect x="{x-12}" y="96" width="24" height="18" rx="4" fill="{f}" stroke="{st}"/>')
        o.append(f'<line x1="{x}" y1="96" x2="{x}" y2="82" stroke="{st}" stroke-width="4" stroke-linecap="round"/>')
        o.append(t(x, 125, n, 11, tx, 600))
        o.append(f'<rect x="{b}" y="8" width="155" height="62" rx="8" fill="{f}" stroke="{st}"/>')
        o.append(t(b + 77, 24, n + ' · ' + ch_.split(' · ')[1], 13, tx, 600))
        o.append(t(b + 77, 42, fn, 11, st))
        o.append(t(b + 77, 58, ch_.split(' · ')[0], 11, st))
        o.append(ln(b + 77, 70, x, 80, False, False))
    o.extend(box(250, 360, 200, 'SE button (BF 2026.12)', 'hold on/off, dial = height', 'gray', 60))
    o.extend(box(490, 360, 200, 'Voice', 'dial %, battery, link, hold', 'gray', 60))
    o.append(t(350, 448, 'Schematic, not to scale. Same on Velox and Argus. Dial S1 works in flight (callout every 5 %); in hold it sets the height.', 11))
    svg('pocket-switches', W, H, '', o)


# ---------------------------------------------------------------- 4. Frame top view
def frame(quad='Argus 5in', gps='GPS', out='argus-frame-top-view', prop='prop'):
    W, H = 640, 690
    o = [t(320, 26, f'{quad} on the Manta 5 SE V2 DC (deadcat), top view: motor order and props', 15, INK, 600)]
    cx, cy = 320, 300
    mot = [('M4', 'front left', 'CCW', 170, 150), ('M2', 'front right', 'CW', 470, 150),
           ('M3', 'rear left', 'CW', 170, 450), ('M1', 'rear right', 'CCW', 470, 450)]
    for n, pos_, d, x, y in mot:
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{x}" y2="{y}" stroke="#2C2C2C" stroke-width="16" stroke-linecap="round"/>')
    o.append(f'<rect x="{cx-58}" y="{cy-110}" width="116" height="220" rx="16" fill="#3a3a3a" stroke="#2C2C2C"/>')
    o.append(f'<rect x="{cx-42}" y="{cy-42}" width="84" height="84" rx="6" fill="#EEEDFE" stroke="#534AB7"/>')
    o.append(t(cx, cy - 8, 'stack', 12, '#3C3489', 600))
    o.append(t(cx, cy + 10, 'FC + ESC', 11, '#534AB7'))
    o.append(f'<rect x="{cx-30}" y="{cy-140}" width="60" height="30" rx="5" fill="#E1F5EE" stroke="#0F6E56"/>')
    o.append(t(cx, cy - 125, 'camera', 11, '#085041', 600))
    if gps:
        o.append(f'<rect x="{cx-40}" y="{cy-102}" width="80" height="22" rx="4" fill="#FAEEDA" stroke="#854F0B"/>')
        o.append(t(cx, cy - 91, gps, 10, '#633806', 600))
    o.append(f'<rect x="{cx-22}" y="{cy+82}" width="44" height="22" rx="4" fill="#FAECE7" stroke="#993C1D"/>')
    o.append(t(cx, cy + 93, 'XT60', 10, '#712B13', 600))
    o.append(f'<line x1="{cx}" y1="{cy+110}" x2="{cx}" y2="{cy+150}" stroke="#0F6E56" stroke-width="3"/>')
    o.append(t(cx, cy + 162, 'VTX antenna (RHCP)', 11, '#0F6E56'))
    for n, pos_, d, x, y in mot:
        cw_ = d == 'CW'
        o.append(f'<circle cx="{x}" cy="{y}" r="62" fill="#E1F5EE" fill-opacity="0.35" stroke="#0F6E56" stroke-dasharray="4 4"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="22" fill="#5E5E5E"/>')
        o.append(t(x, y, n, 13, '#FFFFFF', 700))
        # arc arrow showing direction
        r = 48
        if cw_:
            o.append(f'<path d="M {x-r} {y} A {r} {r} 0 0 1 {x} {y-r}" fill="none" stroke="#993C1D" stroke-width="2.5" marker-end="url(#r)"/>')
        else:
            o.append(f'<path d="M {x+r} {y} A {r} {r} 0 0 0 {x} {y-r}" fill="none" stroke="#993C1D" stroke-width="2.5" marker-end="url(#r)"/>')
        ly = y - 92 if y < cy else y + 80
        o.append(t(x, ly, f'{n} · {pos_} · {d}', 12, INK, 600))
        lab = (f'{prop} with "R"' if cw_ else f'{prop} without "R"') if prop else ('CW prop' if cw_ else 'CCW prop')
        o.append(t(x, ly + 17, lab, 11, '#993C1D'))
    o.insert(0, '<defs><marker id="r" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M1 1 L9 5 L1 9 Z" fill="#993C1D"/></marker></defs>')
    o.append(f'<path d="M {cx} 70 L {cx} 48" stroke="{INK}" stroke-width="2" marker-end="url(#a)"/>')
    o.append(t(cx + 10, 62, 'front', 12, INK, 600, 'start'))
    o.append(t(320, 588, 'Props-out (Betaflight "motor direction is reversed" on). Schematic: the four motors sit on a square.', 11))
    o.append(f'<rect x="40" y="606" width="560" height="68" rx="8" fill="#FAEEDA" stroke="#854F0B"/>')
    o.append(t(320, 624, 'Blow test: pen through the hub, label up, blow from above', 12, '#633806', 600))
    o.append(t(320, 642, 'the prop spins in its working direction: it must match the arrow of its motor', 11, '#854F0B'))
    o.append(t(320, 660, 'In flight the props push the air down (thrust up). Thick, rounded blade edge leads, thin edge trails.', 11, '#854F0B'))
    svg(out, W, H, '', o)


# ---------------------------------------------------------------- 5. Argus system overview
def argus_overview():
    o = []
    o += cont(20, 40, 650, 360, 'Argus 5in, in the air')
    o += cont(20, 430, 650, 230, 'On the ground')
    o += box(30, 76, 145, '6S battery', 'XT60, capacitor', 'amber') + box(193, 76, 145, 'ESC + motors', 'Argus ECO 60A, AE2505', 'coral')
    o += box(356, 76, 145, 'Camera', 'analog 1200 TVL', 'teal') + box(519, 76, 145, 'GPS (+ compass?)', 'UART3 + I2C', 'purple')
    o += box(30, 196, 145, 'RP3 receiver', 'ELRS, UART2', 'coral') + box(193, 196, 145, 'Argus ECO F722', 'Gyro, baro, OSD', 'gray')
    o += box(356, 196, 145, 'VTX Smurfs V2', 'IRC Tramp, 25 mW', 'teal') + box(519, 196, 145, 'UART1 spare', 'MSP, Bluetooth', 'purple')
    o += box(193, 316, 145, 'Blackbox', '16 MB, via USB', 'purple') + box(519, 316, 145, 'Power out', '5 V 3 A / 12 V 2 A', 'amber')
    o += [ln(175, 104, 191, 104), ln(265, 196, 265, 134), ln(400, 132, 330, 194), pa('M 591 132 L 591 168 L 310 168 L 310 194'),
          ln(338, 224, 354, 224), ln(175, 216, 191, 216), ln(193, 238, 177, 238, True), ln(265, 252, 265, 314),
          pa('M 320 252 L 320 290 L 591 290 L 591 314')]
    o += box(30, 466, 145, 'Radio Pocket', 'EdgeTX, taming dial', 'coral') + box(356, 466, 145, 'Skydroid', 'USB-C OTG, UVC', 'teal')
    o += [ln(80, 466, 80, 254), ln(125, 254, 125, 464, True), ln(428, 252, 428, 464)]
    o += box(193, 586, 145, 'PC', 'OBS, YOLO, tools', 'teal') + box(356, 586, 145, 'Phone', 'UVC app', 'teal') + box(519, 586, 145, 'Meta Quest 2', 'HDMI Link app', 'teal')
    o += [ln(428, 522, 428, 584), pa('M 400 522 L 400 552 L 300 552 L 300 584'), pa('M 456 522 L 456 552 L 591 552 L 591 584'), ln(230, 372, 230, 584, True)]
    o += legend(690, [('coral', 'Control'), ('teal', 'Video'), ('purple', 'Sensors, data'), ('amber', 'Power'), ('gray', 'Flight controller')], dashed='Telemetry, logs')
    svg('argus-system-overview', 680, 720, 'Argus system overview: same radio, same ground station as the Velox', o)


# ---------------------------------------------------------------- 6. Video chain
def video():
    o = []
    o += box(20, 60, 150, 'Camera', 'analog, per quad', 'teal') + box(200, 60, 150, 'FC OSD', 'MAX7456 overlay', 'gray')
    o += box(380, 60, 150, 'VTX 5.8 GHz', '25 mW, RHCP', 'teal')
    o += [ln(170, 88, 198, 88), ln(350, 88, 378, 88)]
    o.append(t(565, 74, 'air', 12, '#0F6E56', 600))
    o += box(600, 60, 150, 'Skydroid', 'receiver, USB-C', 'teal')
    o += [ln(530, 88, 598, 88, True)]
    o.append(t(632, 138, 'USB OTG / UVC', 11, '#0F6E56', 400, 'end'))
    o += [pa('M 640 116 L 640 160 L 95 160 L 95 196'), pa('M 675 116 L 675 196'), pa('M 710 116 L 710 160 L 520 160 L 520 196')]
    o += box(20, 198, 150, 'Phone', 'UVC app', 'teal') + box(445, 198, 150, 'Meta Quest 2', 'HDMI Link app', 'teal')
    o += box(600, 198, 150, 'PC', 'OBS, ffmpeg, YOLO', 'teal')
    o += [pa('M 675 254 L 675 296')]
    o += box(600, 298, 150, 'Object detection', 'fpv_detect.py', 'purple')
    o += [pa('M 600 326 L 520 326 L 520 256', True)]
    rows = [('Phone', 'flying view', 'works, to measure'),
            ('Meta Quest 2', 'flying view, sound', 'tested: no noticeable delay'),
            ('PC / OBS', 'recording, spectators', 'to measure'),
            ('Detection → Quest browser', 'watching only', '≈ 100–200 ms extra')]
    y = 390
    o.append(t(20, y, 'Path', 12, INK, 600, 'start')); o.append(t(230, y, 'Use', 12, INK, 600, 'start')); o.append(t(420, y, 'Latency', 12, INK, 600, 'start'))
    for i, (a, b, c) in enumerate(rows):
        yy = y + 24 * (i + 1)
        o.append(f'<line x1="20" y1="{yy-12}" x2="750" y2="{yy-12}" stroke="#E5E5E5"/>')
        o += [t(20, yy, a, 12, '#444444', 400, 'start'), t(230, yy, b, 12, '#444444', 400, 'start'), t(420, yy, c, 12, '#444444', 400, 'start')]
    o.append(t(20, 510, 'Both quads send on 5.8 GHz: R4 alone, R2 + R4 when both fly. The pilot always watches the raw feed; detection is a second window.', 11, MUTE, 400, 'start'))
    svg('video-chain', 770, 530, 'Video chain: one analog feed, four screens', o)


# ---------------------------------------------------------------- 8. Hangar comparison
def hangar():
    cols = [('Velox 5in', 'coral', ['self-built 5" 6S FPV', '676 g with battery (measured)', '≈ 150 km/h (estimate)',
                                     '≈ 4 min freestyle, ≈ 9.5 min hover', 'ELRS, Pocket', 'analog → Skydroid / Quest', 'flying, tamed']),
            ('Argus 5in', 'purple', ['self-built 5" 6S FPV', '448 g without battery (spec)', '≈ 140–150 km/h (review)',
                                      'like the Velox (to measure)', 'ELRS, Pocket', 'analog → Skydroid / Quest', 'parts arriving soon']),
            ('DJI Mini 3 Pro', 'teal', ['camera drone, C0', 'under 249 g', '≈ 57 km/h (DJI spec)',
                                         'up to 34 min (DJI spec)', 'DJI RC / RC Motion 2', 'DJI O3 → RC / Goggles 2', 'flying'])]
    labels = ['Type', 'Weight', 'Top speed', 'Flight time', 'Control', 'Video', 'Status']
    W, H = 760, 375
    o = []
    for i, l in enumerate(labels):
        y = 110 + i * 38
        o.append(t(20, y, l, 12, INK, 600, 'start'))
        o.append(f'<line x1="20" y1="{y+19}" x2="{W-20}" y2="{y+19}" stroke="#ECECEC"/>')
    for j, (n, c, vals) in enumerate(cols):
        x = 130 + j * 210
        f, st, tx = R[c]
        o.append(f'<rect x="{x}" y="46" width="196" height="40" rx="8" fill="{f}" stroke="{st}"/>')
        o.append(t(x + 98, 66, n, 14, tx, 600))
        for i, v in enumerate(vals):
            o.append(t(x + 98, 110 + i * 38, v, 12, '#444444'))
    svg('hangar-comparison', W, H, 'Hangar: three aircraft at a glance', o)


if __name__ == '__main__':
    osd(); pocket(); frame('Velox 5in', None, 'velox-frame-top-view', '51466'); frame('Argus 5in', 'GPS', 'argus-frame-top-view', None); argus_overview(); video(); hangar()
    print('svg written')
