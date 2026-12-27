# Usage: python site-tools/diagrams/full_system.py  (run from the repo root)
# Writes docs/images/full-system.svg: all hardware and software, from motors to the manoeuvre script and the PC page.
# PNG: python site-tools/diagrams/render_png.py docs/images/full-system.svg
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from extra_diagrams import R, INK, MUTE, LINE, svg, t, box, ln

W, H = 690, 960
B2 = ' marker-start="url(#a)" marker-end="url(#a)"'


def both(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="1.5"{B2}/>'


def cont(x, y, w, h, label, c=None):
    if c:
        f, st, tx = R[c]
        return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{f}" fill-opacity="0.45" stroke="{st}" stroke-width="1"/>',
                t(x + 14, y + 22, label, 14, tx, 600, 'start')]
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" stroke="{LINE}" stroke-width="1" stroke-dasharray="5 4"/>',
            t(x + 14, y + 22, label, 14, INK, 600, 'start')]


Y0 = 56
o = [t(20, 22, 'From the motors to the script and the screen: all hardware and software', 15, INK, 600, 'start')]
Y = lambda i: Y0 + 30 + 90 * i   # row tops
o += cont(20, Y0, 190, 376, 'PC')
for i, (a, b) in enumerate([('Browser page', 'values, manoeuvres'), ('live_telemetry.py', 'USB serial, CSV'),
                            ('Betaflight App', 'USB-C to the FC'), ('Simulator', 'Pocket as joystick')]):
    o += box(30, Y(i) + 10, 170, a, b, 'gray')
o.append(both(115, Y(0) + 68, 115, Y(1) + 8))
o += cont(240, Y0, 200, 466, 'RadioMaster Pocket', 'purple')
for i, (a, b) in enumerate([('Gimbals, switches', 'sticks, SA-SE, S1'), ('EdgeTX 2.10', 'SD: models, mnvr.lua'),
                            ('ELRS module', 'internal, 2.4 GHz'), ('Speaker, haptic', 'callouts, alarms'),
                            ('Radio battery', 'USB-C charging')]):
    o += box(252, Y(i) + 10, 176, a, b, 'purple')
o.append(ln(340, Y(0) + 68, 340, Y(1) + 8))
o.append(both(340, Y(1) + 68, 340, Y(2) + 8))
o.append(both(202, Y(1) + 38, 250, Y(1) + 38)); o.append(t(226, Y(1) + 26, 'USB', 12))
o.append(f'<path d="M 430 {Y(2)+38} L 451 {Y(2)+38} L 451 {Y(0)+38} L 482 {Y(0)+38}" fill="none" stroke="{LINE}" stroke-width="1.5"{B2}/>')
o += cont(462, Y0, 218, 836, 'Quad: Velox, Argus', 'teal')
rows = [('RP3 receiver', 'ELRS, CRSF UART', 'teal'), ('Flight controller', 'F7 SE / ECO F722', 'teal'),
        ('On-board sensors', 'gyro, baro, blackbox', 'teal'), ('GPS + compass', 'M10, UART + I2C', 'teal'),
        ('Camera', 'analog, into FC OSD', 'coral'), ('VTX', '25 mW, RHCP antenna', 'coral'),
        ('Battery 6S', '1300 mAh, XT60', 'teal'), ('ESC 4 in 1', 'V70A / 60A, DShot', 'teal'),
        ('Motors', '4x, props-out', 'teal')]
for i, (a, b, c) in enumerate(rows):
    o += box(484, Y(i) + 10, 170, a, b, c)
o.append(both(569, Y(0) + 68, 569, Y(1) + 8))
o.append(ln(569, Y(6) + 68, 569, Y(7) + 8))
o.append(ln(569, Y(7) + 68, 569, Y(8) + 8))
bus = Y(1) + 38
o.append(f'<path d="M 654 {bus} L 666 {bus} L 666 {Y(7)+38} L 654 {Y(7)+38}" fill="none" stroke="{MUTE}" stroke-width="1.5"/>')
for i in (2, 3, 4, 5):
    o.append(f'<line x1="654" y1="{Y(i)+38}" x2="666" y2="{Y(i)+38}" stroke="{MUTE}" stroke-width="1.5"/>')
o += box(252, Y(5) + 10, 176, 'Skydroid receiver', '5.8 GHz, USB OTG', 'coral')
o += box(252, Y(6) + 10, 176, 'Quest 2, phone', 'same receiver, OTG', 'coral')
o += box(30, Y(5) + 10, 170, 'fpv_view.py', 'video on the PC', 'coral')
o.append(ln(482, Y(5) + 38, 432, Y(5) + 38)); o.append(t(445, Y(5) + 26, '5.8G', 12))
o.append(ln(340, Y(5) + 68, 340, Y(6) + 8))
o.append(ln(250, Y(5) + 38, 204, Y(5) + 38)); o.append(t(226, Y(5) + 26, 'OTG', 12))
ly = Y0 + 836 + 26
x = 20
for c, lab in [('purple', 'radio'), ('teal', 'quad'), ('coral', 'video'), ('gray', 'PC')]:
    f, st, _ = R[c]
    o.append(f'<rect x="{x}" y="{ly-6}" width="12" height="12" rx="2" fill="{f}" stroke="{st}"/>')
    o.append(t(x + 18, ly, lab, 12, MUTE, 400, 'start'))
    x += 66
o.append(t(20, ly + 24, 'Line on the right edge = wired to the flight controller. Two arrow heads = commands out, telemetry back.', 12, MUTE, 400, 'start'))
svg('full-system', W, H, '', o)
print('svg written')
