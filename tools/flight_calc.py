#!/usr/bin/env python3
"""Back-of-the-envelope flight math for a multirotor.

Defaults are this build (Velox 5", 6S, 1950 KV, 51466 props, 1300 mAh).
Measured: weight 676 g (470 g without battery), hover rpm from the blackbox logs of 2026-12-24
and 2026-12-27, hover current 5.2 A from the 2026-12-27 pack (charger mAh, calibrated sensor).

Usage:  python tools/flight_calc.py --mass 676 --hover-rpm 9900
"""
import argparse, math

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--mass", type=float, default=676, help="all-up weight with battery, g (measured: 676 g)")
p.add_argument("--cells", type=int, default=6)
p.add_argument("--kv", type=float, default=1950)
p.add_argument("--prop-diameter", type=float, default=5.1, help="inch")
p.add_argument("--prop-pitch", type=float, default=4.66, help="inch")
p.add_argument("--capacity", type=float, default=1300, help="mAh")
p.add_argument("--c-rating", type=float, default=100)
p.add_argument("--usable", type=float, default=0.8, help="usable share of capacity (land at ~3.5 V/cell)")
p.add_argument("--hover-rpm", type=float, default=9900, help="measured hover rpm (blackbox eRPM x100 / pole pairs)")
p.add_argument("--load-factor", type=float, default=0.67, help="loaded rpm / no-load rpm at full throttle")
p.add_argument("--hover-current", type=float, default=5.2, help="A, measured (pure hover, 2026-12-27)")
p.add_argument("--cruise-current", type=float, default=15, help="A, average when flying freestyle")
p.add_argument("--speed-efficiency", type=float, default=0.65, help="real top speed / pitch speed")
a = p.parse_args()

v_nom, v_full = a.cells * 3.7, a.cells * 4.2
rpm_noload = a.kv * v_full
rpm_max = rpm_noload * a.load_factor
hover_thrust = a.mass / 4
tw = (rpm_max / a.hover_rpm) ** 2            # thrust grows with rpm squared
max_thrust = hover_thrust * tw
pitch_speed = rpm_max / 60 * a.prop_pitch * 0.0254          # m/s
top_speed = pitch_speed * a.speed_efficiency
usable_mah = a.capacity * a.usable
energy_wh = a.capacity / 1000 * v_nom
max_pack_current = a.capacity / 1000 * a.c_rating

rows = [
    ("Battery voltage nominal / full", f"{v_nom:.1f} V / {v_full:.1f} V"),
    ("Energy in the pack", f"{energy_wh:.1f} Wh"),
    ("Pack current limit (capacity x C)", f"{max_pack_current:.0f} A"),
    ("No-load motor speed (KV x V full)", f"{rpm_noload:,.0f} rpm"),
    ("Loaded max speed (estimate)", f"{rpm_max:,.0f} rpm"),
    ("Hover thrust per motor", f"{hover_thrust:.0f} g"),
    ("Thrust-to-weight ratio", f"{tw:.1f} : 1"),
    ("Max thrust per motor (estimate)", f"{max_thrust:,.0f} g"),
    ("Hover power", f"{a.hover_current * v_nom:.0f} W"),
    ("Pitch speed (theoretical)", f"{pitch_speed * 3.6:.0f} km/h"),
    ("Top speed (estimate)", f"{top_speed * 3.6:.0f} km/h"),
    ("Flight time, hover", f"{usable_mah / 1000 / a.hover_current * 60:.1f} min"),
    ("Flight time, freestyle", f"{usable_mah / 1000 / a.cruise_current * 60:.1f} min"),
]
w = max(len(k) for k, _ in rows)
for k, v in rows:
    print(f"{k:<{w}}  {v}")
