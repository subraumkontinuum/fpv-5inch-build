# Gyro noise and filters

How clean is the build, and are the Betaflight filters doing their job? Measured from the blackbox logs of 2026-12-24, both flights. The plots are made with [`site-tools/noise_plots.py`](../site-tools/noise_plots.py).

## Short answer

- **The build is mechanically clean.** Raw gyro noise above 80 Hz in hover is only **3–4 °/s RMS** on roll and pitch. No loose screws, no bent props, no frame resonance standing out.
- **The noise that is there comes from the motors and props**, exactly at the motor frequency and its harmonics.
- **The filters remove it.** After filtering, the noise drops by **10–25 dB**; the signal the PID loop sees is nearly flat.
- **Nothing to change now.** Default PIDs and filters stay. Filter tuning only makes sense later, in Acro, with stronger flying.

## The spectrum in hover

![Gyro noise spectrum in hover](images/gyro-noise-spectrum.png)

*Orange = raw gyro, blue = after the filters. Dashed lines = motor rotation frequency (1×) and its harmonics, from the bidirectional DShot RPM data.*

| Axis | Main raw peak | Raw noise > 80 Hz | Filtered | Reduction |
|---|---|---|---|---|
| Roll | ≈ 470 Hz | 3.0 °/s | 0.7 °/s | 13 dB |
| Pitch | ≈ 145 Hz | 3.1 °/s | 1.0 °/s | 10 dB |
| Yaw | ≈ 515 Hz | 4.2 °/s | 0.3 °/s | 25 dB |

How to read it:

| Peak | Cause |
|---|---|
| **≈ 163–165 Hz (1× motor)** | each motor turns ≈ 9,800–9,900 rpm in hover (logs of 2026-12-24 and 2026-12-27); small imbalance of motor or prop shows up at the rotation frequency |
| **≈ 490 Hz (3× motor)** | the **blade-pass frequency**: a 3-blade prop passes the arm three times per turn. This is normally the biggest peak on 3-blade quads |
| below 20 Hz | real movement of the quad (the pilot's stick inputs), not noise; the filters must leave it alone, and they do |

## Noise against throttle

![Gyro noise vs motor output](images/gyro-noise-vs-throttle.png)

*Raw gyro (roll + pitch) from both flights, binned by motor output. Darker = more noise.*

The noise bands move up with the motor speed, along the dashed harmonic lines. Noise that follows the motors is exactly what the **RPM filter** is built for: it reads each motor's speed over bidirectional DShot and places notch filters right on 1×, 2× and 3×. A frame resonance would instead stay at a fixed frequency (a horizontal band); there is none here.

## The filter chain on this quad

Betaflight 4.5.1 defaults, read from the log header:

| Filter | Setting | Role |
|---|---|---|
| RPM filter | 3 harmonics, Q 500, min 100 Hz | removes motor noise at its exact frequency |
| Dynamic notch | 3 notches, 100–600 Hz, Q 300 | catches remaining peaks (frame, props) |
| Gyro lowpass 1 | dynamic 250–500 Hz | general smoothing |
| Gyro lowpass 2 | 500 Hz | general smoothing |
| D-term lowpass | dynamic 75–150 Hz, then 150 Hz | protects the D term, which amplifies noise |

More filtering means more delay. The flat blue curve shows there is room to **filter less** later (gyro filter slider above 1.0), which makes the quad feel more direct. Only do that in Acro, step by step, checking motor temperature after each pack.

## Better logs for the next analysis

The logs were recorded at 2 kHz, so only noise up to 1 kHz is visible. For the next session:

```
set blackbox_sample_rate = 1/2
set debug_mode = GYRO_SCALED
save
```

That gives 4 kHz logging (up to 2 kHz visible) and stores the raw gyro on every axis. The 128 MB flash still holds well over an hour.

## Next steps

| When | What |
|---|---|
| now | nothing; the build is clean |
| after every crash | compare a new hover log with this one: a new peak = bent prop, loose screw or damaged motor bell |
| when flying Acro | PID step response in Blackbox Explorer or PIDtoolbox, then try the filter slider at 1.2 |

---

<sub>← [Flight math](24-flight-math.md) · [Overview](../README.md#how-this-repo-is-organised) · [Roadmap and open items](26-roadmap.md) →</sub>
