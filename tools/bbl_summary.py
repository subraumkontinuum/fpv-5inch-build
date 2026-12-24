#!/usr/bin/env python3
"""
Summarise Betaflight blackbox logs.

Requires blackbox_decode from https://github.com/betaflight/blackbox-tools
(git clone ... && make obj/blackbox_decode) and pandas.

Usage:
    python bbl_summary.py LOG.BBL [--decoder path/to/blackbox_decode]

Prints per flight: duration, flight modes, throttle, voltage, current and hover point.
"""
import argparse
import glob
import os
import subprocess
import sys

import pandas as pd

MOTORS = ["motor[0]", "motor[1]", "motor[2]", "motor[3]"]


def decode(bbl, decoder):
    # writes CSV files next to the log
    subprocess.run([decoder, bbl], check=True, capture_output=True)
    base = os.path.splitext(bbl)[0]
    return sorted(glob.glob(base + ".[0-9][0-9].csv"))


def summarize(csv):
    d = pd.read_csv(csv, skipinitialspace=True)
    if len(d) < 200:
        return None
    t = (d["time (us)"] - d["time (us)"].iloc[0]) / 1e6
    rc = d["rcCommand[3]"]
    v = d["vbatLatest (V)"]
    az = d["accSmooth[2]"] / 2048  # 1.0 = 1 g
    airborne = d["setpoint[3]"] > 20
    hover = airborne & ((az - 1).abs() < 0.05)
    modes = d["flightModeFlags (flags)"].astype(str).value_counts(normalize=True).round(2).to_dict()
    return {
        "file": os.path.basename(csv),
        "duration_s": round(float(t.iloc[-1]), 1),
        "modes": modes,
        "throttle_max": int(rc.max()),
        "hover_stick": int(rc[hover].median()) if hover.any() else None,
        "v_start": round(float(v.iloc[:200].mean()), 2),
        "v_min": round(float(v.min()), 2),
        "v_min_cell": round(float(v.min()) / 6, 2),
        "current_max_A": round(float(d["amperageLatest (A)"].max()), 1),
        "motor_saturation": round(float((d[MOTORS].max(axis=1) >= 2040).mean()), 3),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bbl")
    ap.add_argument("--decoder", default="blackbox_decode")
    a = ap.parse_args()
    for csv in decode(a.bbl, a.decoder):
        s = summarize(csv)
        if s:
            print(s)


if __name__ == "__main__":
    sys.exit(main())
