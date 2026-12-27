# Flight math

Flight time, top speed, thrust and power for this quad, calculated step by step. The weight is **measured**, hover speed and current come from the blackbox log of 2026-12-24, the rest are physics and rules of thumb. Every result is still an estimate.

Run the numbers for your own build with the calculator:

```bash
python tools/flight_calc.py --mass 676 --hover-rpm 9800
python tools/flight_calc.py --help
```

## Inputs

| Input | Value | Source |
|---|---|---|
| All-up weight (with battery) | **676 g** | **measured** on a scale |
| Without battery | **470 g** | **measured** 2026-12-27 (battery ≈ 206 g) |
| Battery | 6S, 1300 mAh, 100 C | parts list (check the label) |
| Motor | 1950 KV | parts list |
| Prop | 5.1" × 4.66" | parts list |
| Hover speed | **≈ 9,800 rpm** | **measured**: blackbox eRPM |
| Hover current | **≈ 6.5 A** | **derived** from the voltage drop (the current sensor is not calibrated) |

## 1. Voltage and energy

| | Formula | Result |
|---|---|---|
| Nominal voltage | 6 × 3.7 V | 22.2 V |
| Full voltage | 6 × 4.2 V | 25.2 V |
| Energy | 1.3 Ah × 22.2 V | **28.9 Wh** (far below the 100 Wh limit for flights) |
| Max pack current | 1.3 Ah × 100 C | **130 A** |

## 2. Motor speed

**No load:** KV × voltage = 1950 × 25.2 V = **49,140 rpm**.

**Under load:** the prop slows the motor down. For a 5" prop on 6S that is about two thirds of no-load speed: 49,140 × 0.67 ≈ **33,000 rpm** at full throttle.

**Measured in hover:** Betaflight logs `eRPM / 100`. The motor has 14 poles = 7 pole pairs:

> rpm = eRPM × 100 / 7 = 686 × 100 / 7 ≈ **9,800 rpm**

## 3. Thrust and thrust-to-weight

In hover the four motors carry the whole quad:

> hover thrust per motor = 676 g / 4 = **169 g**

Prop thrust grows with the **square** of the speed. So full throttle compared with hover:

> thrust-to-weight = (33,000 / 9,800)² ≈ **11 : 1**
>
> max thrust per motor ≈ 169 g × 11 ≈ **1.9 kg**

That is at the upper end of datasheet values for 2207 motors on 6S, so the loaded full-throttle speed is probably a bit below 33,000 rpm and the real ratio nearer 9–10 : 1. Note that the ratio does not depend on the weight: the hover speed was measured with the real weight. An 11 : 1 quad accelerates at roughly 10 g straight up. That is the "untamable monster" from the [first start](06-velox-taming-the-beast.md).

| Thrust-to-weight | Feel |
|---|---|
| 2–3 : 1 | camera drone, cinewhoop |
| 5–7 : 1 | relaxed freestyle |
| 8–12 : 1 | **this quad**: aggressive freestyle, racing |

## 4. Top speed

The **pitch speed** is how fast the prop would move through the air without slip:

> pitch speed = rpm / 60 × pitch = 33,000 / 60 × (4.66 × 0.0254 m) ≈ 65 m/s ≈ **234 km/h**

Real quads reach about 60–70 % of that because of drag and prop slip:

> top speed ≈ 234 × 0.65 ≈ **150 km/h**

> **Check your prop version.** The original Hurricane 51466 has 4.66" pitch. The **MCK V2** edition is sold with **3.6" pitch**. With 3.6" the pitch speed is ≈ 180 km/h and the top speed ≈ 120 km/h; the current draw is lower and the flight time a bit longer.

![Flight math: top speed per dial position and flight time by style](images/flight-math.png)

With the [taming dial](16-tuning-betaflight-vs-radio.md#way-c-the-taming-dial-chosen) the throttle limits it further. Thrust drops with the square of the throttle; top speed drops roughly in line with it:

| Dial S1 | Throttle | Top speed (rough) |
|---|---|---|
| fully left | 50 % | ≈ 75 km/h |
| a quarter | ≈ 62 % | ≈ 95 km/h |
| middle | 75 % | ≈ 110 km/h |
| three quarters | ≈ 88 % | ≈ 130 km/h |
| fully right | 100 % | ≈ 150 km/h |

## 5. Hover current and power

The pack in the tamed flight started at **storage charge** (22.98 V = 3.83 V per cell ≈ 50 %) and ended at 3.18 V per cell (≈ empty). It delivered about half its capacity, ≈ 650 mAh, in 6 minutes of flight:

> average current ≈ 0.65 Ah / 0.1 h ≈ **6.5 A**
>
> hover power ≈ 6.5 A × 22.2 V ≈ **145 W** (≈ 215 W per kg)

**Second measurement, 2026-12-27, full pack:** 8.5 minutes of calm hover took **734 mAh** (charger) at about 22.5 V average:

> average current ≈ 0.734 Ah / 0.142 h ≈ **5.2 A**
>
> hover power ≈ 5.2 A × 22.5 V ≈ **117 W** (≈ 173 W per kg)

Lower than on 2026-12-24 because this was a pure hover without cruising. The same log calibrated the current sensor (`ibata_scale = 94`, [log](32-velox-flight-log-2026-12-27.md)).

Cross-check with prop theory: the ideal power to hold 169 g with a 5.1" prop is about 12 W per motor. Real props and motors reach roughly 40 % efficiency, so ≈ 30 W per motor, ≈ 120–150 W total. The measured value fits.

## 6. Flight time

Usable capacity: land at 3.5 V per cell, which leaves about 20 % in the pack.

> usable = 1300 mAh × 0.8 = **1040 mAh**
>
> flight time [min] = usable [Ah] / current [A] × 60

| Flying style | Average current | Flight time |
|---|---|---|
| Pure hover (measured 2026-12-27) | ≈ 5.2 A | **≈ 12 min** |
| Hover, calm cruising | ≈ 6.5 A | **≈ 9.5 min** |
| Relaxed freestyle | ≈ 15 A | **≈ 4 min** |
| Hard freestyle, punch-outs | ≈ 25 A | **≈ 2.5 min** |

Start with a **full** pack (4.2 V per cell). The flight on 2026-12-24 started at storage charge, so it was only about half as long as possible.

## 7. Current sensor calibration

The log counted only 246 mAh for the ≈ 650 mAh flight. The scale is off by about 650 / 246 ≈ 2.6:

> new `ibata_scale` = old × (real mAh / logged mAh) = 200 × 2.6 ≈ **530**

This is a first estimate. The proper way: fly a pack, charge it, and use the mAh the charger reports as "real mAh". Repeat once.

## 8. Range limits (rule of thumb)

| Link | Limit here |
|---|---|
| ELRS 2.4 GHz, 250 Hz, 100 mW | several kilometres line of sight; never the limit for line-of-sight flying |
| Analog video, 25 mW | a few hundred metres with good antennas; this is the real limit |
| Legal (A3) | visual line of sight, max 120 m height ([regulations](02-regulations.md)) |

## Summary

| Value | Result |
|---|---|
| Weight | 676 g |
| Thrust-to-weight | ≈ 9–11 : 1 |
| Max thrust per motor | ≈ 1.6–1.9 kg |
| Top speed | ≈ 150 km/h (dial fully left: ≈ 75 km/h) |
| Hover power | ≈ 145 W |
| Flight time | ≈ 9.5 min hover, ≈ 4 min freestyle |
| Energy | 28.9 Wh |

---

<sub>← [Signal flow](23-signal-flow.md) · [Overview](../README.md#how-this-repo-is-organised) · [Gyro noise and filters](25-noise-and-filters.md) →</sub>
