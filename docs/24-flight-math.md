# Flight math

Flight time, top speed, thrust and power for this quad, calculated step by step. The weights are **measured**, hover speed comes from the blackbox logs of 2026-12-24 and 2026-12-27, hover current from a full pack on 2026-12-27 (charger mAh, calibrated current sensor). The rest are physics and rules of thumb. Every result is still an estimate.

Run the numbers for your own build with the calculator:

```bash
python tools/flight_calc.py --mass 676 --hover-rpm 9900
python tools/flight_calc.py --help
```

## Inputs

| Input | Value | Source |
|---|---|---|
| All-up weight (with battery) | **676 g** | **measured** on a scale |
| Without battery | **470 g** | **measured** 2026-12-27 |
| Battery | **206 g** | **measured** 2026-12-27 (470 + 206 = 676 g, matches the scale) |
| Battery | 6S, 1300 mAh, 100 C | parts list (check the label) |
| Motor | 1950 KV | parts list |
| Prop | 5.1" × 4.66" | parts list |
| Hover speed | **≈ 9,900 rpm** | **measured**: blackbox eRPM (9,800 on 2026-12-24, 9,840–9,950 on 2026-12-27) |
| Hover throttle | ≈ 17–18 % at the flight controller (stick ≈ 36 % with the dial fully left), motors ≈ 21–23 % | **measured** 2026-12-27 (`thr_mid = 19`, throttle limit off) |
| Hover current | **≈ 5.2 A** | **measured** 2026-12-27: 734 mAh recharged after 8.5 min hover |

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

> rpm = eRPM × 100 / 7 = 690 × 100 / 7 ≈ **9,900 rpm**

Both hover logs agree: 9,800 rpm on 2026-12-24, 9,840–9,950 rpm in the three hovers of 2026-12-27. The speed depends only on the weight, not on the battery voltage.

**Motor output against voltage:** to keep these 9,900 rpm, the motors need more output as the pack sags. Output × voltage stays nearly the same:

| Hover (2026-12-27) | Pack voltage | Motor output | Output × voltage |
|---|---|---|---|
| 1st | 23.9 V | 21.5 % | 5.13 |
| 2nd | 23.0 V | 22.1 % | 5.08 |
| 3rd | 22.0 V | 23.0 % | 5.06 |

That is why the throttle stick has to creep up a little during a pack.

## 3. Thrust and thrust-to-weight

In hover the four motors carry the whole quad:

> hover thrust per motor = 676 g / 4 = **169 g**

Prop thrust grows with the **square** of the speed. So full throttle compared with hover:

> thrust-to-weight = (33,000 / 9,900)² ≈ **11 : 1**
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

**Full pack, pure hover, 2026-12-27** (the reference): 8.5 minutes of calm hover, then the charger put back **734 mAh**. Average voltage under load ≈ 22.5 V:

> average current ≈ 0.734 Ah / 0.142 h ≈ **5.2 A**
>
> hover power ≈ 5.2 A × 22.5 V ≈ **117 W** (≈ 173 W per kg)

**Earlier estimate, 2026-12-24:** a storage-charged pack (3.83 V per cell) flown down to 3.18 V per cell in 6 minutes with some cruising, ≈ 650 mAh from the voltage curve: ≈ 6.5 A, ≈ 145 W. Higher because the quad also flew around, and less exact because the mAh were guessed from the voltage.

Cross-check with prop theory: the ideal power to hold 169 g with a 5.1" prop is about 12 W per motor. Real props and motors reach roughly 40 % efficiency, so ≈ 30 W per motor, ≈ 120 W total. The measured 117 W fits well.

## 6. Flight time

Usable capacity: land at 3.5 V per cell, which leaves about 20 % in the pack.

> usable = 1300 mAh × 0.8 = **1040 mAh**
>
> flight time [min] = usable [Ah] / current [A] × 60

| Flying style | Average current | Flight time |
|---|---|---|
| Pure hover (measured 2026-12-27) | ≈ 5.2 A | **≈ 12 min** |
| Hover with calm cruising | ≈ 6.5 A | **≈ 9.5 min** |
| Relaxed freestyle | ≈ 15 A | **≈ 4 min** |
| Hard freestyle, punch-outs | ≈ 25 A | **≈ 2.5 min** |

Start with a **full** pack (4.2 V per cell). The flight on 2026-12-24 started at storage charge, so it was only about half as long as possible.

**Voltage under load says less than it seems.** On 2026-12-27 the pack read 3.60 V per cell under hover load after 8.5 minutes, which sounds nearly empty, but only 734 of 1300 mAh (56 %) were used. At rest it came back to 3.64 V. Under hover load a 6S pack sits ≈ 0.1–0.2 V per cell below its resting voltage, more under punches. So the radio warns twice ([battery warnings](../config/edgetx/README.md)):

| Warning | Under load | Meaning |
|---|---|---|
| "Battery low" | 21.6 V (3.6 V per cell) for 3 s | about half the pack used in hover: head back |
| "Please land" | 21.0 V (3.5 V per cell) for 2 s | land now |

With the calibrated current sensor the used mAh (`Capa` on the radio) are now the more exact gauge: land at ≈ 1000 mAh.

## 7. Current sensor calibration

Betaflight computes the current as sensor voltage ÷ `ibata_scale`. A **larger** scale gives a **smaller** current. If the log shows too few mAh, the scale has to go **down**:

> new `ibata_scale` = old × (logged mAh / real mAh)

**Velox, 2026-12-27:** the log counted 343 mAh, the charger put back 734 mAh:

> new `ibata_scale` = 200 × 343 / 734 ≈ **94**

Set and checked on the flight controller (`get ibata_scale` → 94). Check it once more after the next pack: the mAh on the radio (`Capa`) should match the charger within ≈ 5 %. If not, repeat the formula with the new numbers.

**No mAh on the charger** (ISDT E625, Meteor75): estimate from the voltage and compare with a review ([example](36-meteor75-flight-log-2026-12-29.md#current-sensor)).

> **Correction:** an earlier version of this page estimated 530 from the 2026-12-24 flight. That was the wrong direction (scale up instead of down) and was never set on the quad.

## 8. Range limits (rule of thumb)

| Link | Limit here |
|---|---|
| ELRS 2.4 GHz, 250 Hz, 100 mW | several kilometres line of sight; never the limit for line-of-sight flying |
| Analog video, 25 mW | a few hundred metres with good antennas; this is the real limit |
| Legal (A3) | visual line of sight, max 120 m height ([regulations](02-regulations.md)) |

## Summary

| Value | Result |
|---|---|
| Weight | 676 g (470 g without battery) |
| Thrust-to-weight | ≈ 9–11 : 1 |
| Max thrust per motor | ≈ 1.6–1.9 kg |
| Top speed | ≈ 150 km/h (dial fully left: ≈ 75 km/h) |
| Hover current and power | ≈ 5.2 A, ≈ 117 W (measured) |
| Flight time | ≈ 12 min pure hover, ≈ 9.5 min hover with cruising, ≈ 4 min freestyle |
| Hover throttle | ≈ 18 % at the flight controller (stick ≈ 36 % dial fully left), motors ≈ 22 % |
| Current sensor | `ibata_scale = 94` (calibrated) |
| Energy | 28.9 Wh |

---

<sub>← [Signal flow](23-signal-flow.md) · [Overview](../README.md#how-this-repo-is-organised) · [Gyro noise and filters](25-noise-and-filters.md) →</sub>
