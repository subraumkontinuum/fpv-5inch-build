# Why these parts

The parts list says *what* is in the quad. This page explains *why*, with the numbers behind each choice. Use it to check your own build.

## The core idea: voltage, KV and prop belong together

A motor's **KV** is its speed per volt without load. Multiply it with the battery voltage and you get the no-load speed:

| | Voltage | × KV 1950 | No-load speed |
|---|---|---|---|
| 6S full | 25.2 V | × 1950 | ≈ 49,100 rpm |
| 6S nominal | 22.2 V | × 1950 | ≈ 43,300 rpm |
| 6S empty (3.5 V/cell) | 21.0 V | × 1950 | ≈ 41,000 rpm |

Under load a 5" prop reaches roughly 75–85 % of that. The rule of thumb for 5" freestyle:

| Battery | Typical KV | Why |
|---|---|---|
| 4S | 2300–2700 KV | lower voltage, more KV needed for the same speed |
| 6S | 1700–1950 KV | same speed with less current |

**Why 6S instead of 4S:** power is voltage × current. 6S delivers the same power with about two thirds of the current. Less current means less heat in the ESC and wires and less voltage sag. That is why 6S feels more punchy and consistent through the pack.

**Why 1950 KV (and not 1750):** 1950 KV is the aggressive end for 6S, good for punch and freestyle. The second quad (Manta5 SE V2 DC, AE2505 1750 KV) sits at the calm end, with about 10 % less top speed and smoother throttle. That makes it the better trainer.

## Prop: Gemfan Hurricane 51466

The name encodes the size: **5.1" diameter, 4.66" pitch, 3 blades**.

- **Diameter** is limited by the frame: 5" frames take up to about 5.1".
- **Pitch** is how far the prop would move per turn in a solid medium. More pitch means more top speed and more current.
- **3 blades** give more grip and smoother handling than 2 blades. 3-blade is the standard for freestyle.

A higher-pitch prop on 1950 KV / 6S quickly draws too much current. 4.3–4.7" pitch is the safe range.

## Motor: T-Motor F60 Pro IV, 2207.5

The stator size **2207.5** means 22 mm diameter, 7.5 mm height. That is the common size for 5" freestyle: big enough for 6S, light enough for agility. The 14 poles are set in Betaflight (`motor_poles = 14`) so the RPM filter calculates the correct speed.

## ESC: T-Motor Velox V70A 8S 4in1

| Check | Value | Verdict |
|---|---|---|
| Voltage rating | 8S (33.6 V) | 6S (25.2 V) has margin for spikes |
| Current per motor | 70 A continuous | a 2207 on 6S peaks at roughly 40–50 A per motor; plenty of headroom |
| Protocol | DShot600, bidirectional DShot | needed for the RPM filter |
| Low-ESR capacitor | at the XT60 | absorbs voltage spikes from motor braking; essential on 6S |

Headroom in the ESC is the cheapest insurance. A burned ESC usually takes the FC with it.

## Flight controller: T-Motor Velox F7 SE

| Feature | Why it matters here |
|---|---|
| STM32F722 (F7) | fast enough for the 8 kHz PID loop with filters and many UARTs |
| ICM-42688-P gyro | low noise, the current standard |
| DPS310 barometer | needed for Altitude Hold and Position Hold (Betaflight 2025.12+) |
| 6 UARTs | receiver, GPS, VTX (SmartAudio) and spares |
| I2C pads | compass of the GPS module |
| Same stack as the ESC | plug-in cable, matching mounting |

## Battery: CNHL Black Series 1300 mAh 6S

**Why 1300 mAh:** it is the usual compromise for 5" on 6S. Bigger packs (1500+) give more time but make the quad heavier and slower to react.

**Discharge rate (C):** the pack can deliver *capacity × C* continuously. Check the label of your pack. Example: 1300 mAh × 100 C = 130 A. Four motors at full throttle draw roughly 100–150 A for short bursts, so a 5" 6S pack should be rated 100 C or more.

**Flight time, measured:** in the tamed hover flight on 2026-12-24 the pack went from 22.98 V to 19.09 V (3.83 → 3.18 V per cell) in **about 6 minutes**, of which 6 minutes were in the air. That is already below the 3.5 V landing voltage: aim for **4–5 minutes** of calm flying, and 2–3 minutes when flying hard.

> **Note on current readings.** The logs show only about 2.3 A average in hover and 246 mAh for the whole flight. That is not plausible for a 6S pack that dropped to 3.2 V per cell (it must have delivered roughly 1000 mAh). The current sensor runs on the default scale (`ibata_scale = 200`, offset 0) and is not calibrated for the V70A. Until it is calibrated, trust the **voltage**, not the mAh counter. See the [roadmap](14-roadmap.md).

## Radio link: ExpressLRS 2.4 GHz at 250 Hz

| Choice | Why |
|---|---|
| ELRS instead of FrSky/Crossfire | open source, cheap, very low latency, long range |
| 2.4 GHz | small antennas; legal in the EU with LBT firmware |
| 250 Hz packet rate | good balance: a new stick update every 4 ms, still strong range. 500 Hz is lower latency but shorter range |

## Video: analog 5.8 GHz

| Choice | Why |
|---|---|
| Analog instead of digital (DJI, Walksnail, HDZero) | cheap, near-zero latency, works with the Skydroid UVC receiver and the Meta Quest plan |
| TBS Unify Pro32 | reliable VTX with SmartAudio, power up to 1 W (in Germany only 25 mW allowed) |
| RHCP antenna | circular polarisation handles reflections better than linear; the receiver must use the same polarisation |
| HGLRC L2 camera | small analog camera with good low-light behaviour |

## GPS: HGLRC M100-5883

M10 chip (many satellite systems at once, faster fix) plus a QMC5883 compass. The compass is optional for GPS Rescue. Position Hold in Betaflight 2025.12+ works much better with a compass, because the quad knows where it is pointing even when hovering.

## Summary

| Choice | Short reason |
|---|---|
| 6S | same power with less current |
| 1950 KV | aggressive end of the 6S range |
| 5.1 × 4.66 × 3 prop | standard freestyle prop, current stays in range |
| 2207.5 motor | standard 5" size |
| 70 A ESC | large headroom |
| F7 FC with baro | fast loop, alt/pos hold ready |
| 1300 mAh 100 C+ | weight vs. flight time |
| ELRS 250 Hz | low latency, good range |
| analog video | cheapest, lowest latency, works with the phone and Quest |

---

<sub>← [Glossary](18-glossary.md) · [Overview](../README.md#how-this-repo-is-organised) · [Signal flow](20-signal-flow.md) →</sub>
