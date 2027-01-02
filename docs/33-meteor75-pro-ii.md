# Meteor75 Pro II: 1S whoop for indoors and the garden

The third quad in the hangar: a **BETAFPV Meteor75 Pro II** (analog, ELRS 2.4 GHz), bought ready to fly. 28 g, props in ducts, flown with the same Pocket, switches and taming dial as the 5" quads. It is the practice quad: indoors in winter, for Acro, for the manoeuvres and for the AI, with nothing that can really hurt.

**Status (2026-12-29):** set up and flying. Tested: binding, modes, battery callouts, video. Next: check that the [drift](#drift-in-angle) is gone, write the [new settings](#acro-the-new-settings), then the first Acro. Numbers of the first day: [flight log](36-meteor75-flight-log-2026-12-29.md).

![Analog picture of the Meteor75 with the stock OSD: a white cat sits in front of the camera](images/meteor75-osd-cat.webp)

*First test picture through the Skydroid. Top left channel and power (R6, 25 mW); bottom left signal, link quality, voltage, current; bottom right throttle, mode, timer. The test pilot leaves the room before arming: ducts do not keep out paws and tails.*

## Every flight

1. **Switches:** AUX 1 to 4 all on **1000**, all four levers the same way ([which way is up?](15-radio.md#switches-target-layout-every-model)). Dial fully left.
2. Battery in, seated like last time. The radio says **"telemetry okay"** and the voltage; without it the battery warning cannot work ([callouts](15-radio.md#does-telemetry-arrive)). Quad on the floor, leave it **still for 30–60 s** (the gyro warms up).
3. Arm with throttle down and listen: "armed", the dial value, **"angle mode"**. Do not touch it yet: the first arming takes a second longer, the gyro is zeroed.
4. Take off and land in Angle. **SA off before you touch the quad:** it arms in any position, even in the hand.
5. After a crash the radio says **"crash alarm"**: SA off first, then go there. "Battery low" (3.6 V): land. After two packs save and erase the blackbox.

## Angle and Acro

| SB | Mode | Sticks |
|---|---|---|
| 1000 | **Angle** | stick = lean angle, centre = level |
| 1500 (middle) | **Acro** with air mode | stick = turn rate, centre = keeps its lean; nothing levels it |
| 2000 | Angle | start of [manoeuvres](31-scripted-manoeuvres.md) and the AI |

- **The radio says it:** "angle mode" or "acro mode" (with a vibration) on every SB move and again after arming; "switch warning" when the quad reports another mode than the switch ([callouts](15-radio.md#flight-mode-callouts)).
- **Way back: SB to Angle.** It levels at once and needs a little height for it; the throttle stays with you.
- The dial also lowers the Acro rates: fully left = 60 % of the stick. Throttle then ends at ≈ 1500 (50 %); hover needs 19 %.
- **Not flown yet:** in all logs of this quad SB was never in the middle.

### Acro: the new settings

Version 2027.01.02 of [`setup.txt`](../config/meteor75-pro-ii/setup.txt): quad on USB, **Update** tab of the [ground station](30-ground-station.md#quad), *Check the quad*, look at the list, *Write*. It saves a backup first.

| | Angle (SB up) and AI (SB down) | **Acro (SB middle)** |
|---|---|---|
| Rate profile, chosen by SB | 0 and 2, the same | **1** |
| Roll and pitch, middle / end | 70 / 600 °/s, factory | **100 / 750 °/s, expo 0.2** |
| Yaw, middle / end | 70 / 550 °/s, factory | 100 / 600 °/s |
| Half stick | about 10° of tilt | 182 °/s |
| Full stick, dial fully left | about 15° | about 250 °/s |
| Full stick, dial fully right | 35° | a flip in half a second |

- **Angle does not change at all.** The AI and the manoeuvres count on that curve, so profile 2 must stay equal to 0.
- **Air mode from 15 % throttle** (factory 25 %). Air mode gives control at zero throttle and starts once the throttle has been above this value. This quad hovers at about 26 % of the stick, so 25 % was a matter of luck.
- **Props off after writing:** in the Receiver and Modes tab move SB once through all three positions; in the PID tab the rate profile has to follow it: 1, 2, 3.

**First Acro, in this order:**

1. [Simulator](41-simulator.md#acro-with-the-whoop), course *Room*, SB middle: it has exactly these rates. Until you can hover in one corner for a minute and stop after every move.
2. Outdoors over grass without wind, dial fully left. Take off in Angle, climb to 3 m, SB to the middle, hover. **Lost it? SB up:** it levels by itself. Practise that first.
3. Flips only when that works every time, from 5 m and with more dial.
- Do not record macros on this quad: SB middle would record in Acro, the replay flies in Angle.

## Drift in Angle

Some drift is normal: no GPS, no height sensor, and indoors its own air pushes it away from walls. If it always slides the **same** way:

1. **Warm up and zero the gyro** as in [every flight](#every-flight) (`gyro_cal_on_first_arm = ON`). On this quad the wandering gyro was the main cause ([how it was found](36-meteor75-flight-log-2026-12-29.md#why-it-drifts)).
2. Look at the props (bent, hair on the shaft, not fully seated) and the battery position.
3. What is left is trim, in steps of 5, then `save` (10 = 1°). Judge it with the **camera pointing away from you**:

| Slides (seen from the quad) | Change |
|---|---|
| left / right | `acc_trim_roll` up / down |
| forwards / backwards | `acc_trim_pitch` down / up |

Set on this quad: **roll 8, pitch −20**, to be confirmed with the next log. Do not calibrate the accelerometer afterwards, that moves the reference. More than 30 is not a trim problem.

## Setup step by step

All with **props off**. Done on this quad on 2026-12-29; for a new one or after a reset.

**1. Back up the factory config.** Betaflight App → CLI → `diff all` → save. Here: [`stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt), the way back to stock. Do not flash: only BETAFPV's own firmware knows the gyro on this board.

**2. Radio model.** Copy `MODELS/model13.yml` (**Meteor75**) and `SCRIPTS/TELEMETRY/mnvr.lua` from [`config/edgetx/`](../config/edgetx/README.md) to the Pocket's SD card.

**3. Bind.** Over USB, no battery needed: Betaflight → Receiver → **Bind Receiver**, right after it on the Pocket *SYS → ExpressLRS → Bind*. LED solid green = bound. This quad came with matching firmware. If one never binds, its receiver runs FCC instead of LBT: plug in the battery, wait 60 s for its WiFi (`ExpressLRS RX`, password `expresslrs`), and flash target *BETAFPV 2.4 GHz AIO RX* with the same major version as the Pocket and **Regulatory Domain LBT**.

**Telemetry ratio: Std, never 1:4.** With the Meteor75 model selected, look at *SYS → ExpressLRS → Telem Ratio*. Its Betaflight (2026.6.1) can ignore the throttle after arming at 1:4 ([why](15-radio.md#step-4-expresslrs-and-binding)). After any change there: props off, arm, throttle up slowly, the motors must follow at once.

**4. Settings.** Paste [`setup.txt`](../config/meteor75-pro-ii/setup.txt) in the CLI. It keeps BETAFPV's tune, motor direction and OSD and changes only:

| What | Setting | Why |
|---|---|---|
| Modes | ARM on SA; Angle / Acro / Angle on SB; turtle SC middle, beeper SC 2000 and SD | same layout as the 5" quads, plus Acro. On the factory modes one end of SB is Acro: do not fly on them |
| Air mode | only in Acro, from 15 % throttle on | tame take-off and landing in Angle, control at zero throttle in Acro |
| Rates | SB picks the profile: [Acro has its own](#acro-the-new-settings) | Acro can be livelier without touching Angle |
| Angle limit | 35° | calm indoors. Full stick only: the rate curve bends it, half stick is about 10°, 30 % about 4° ([measured](43-ai-technology.md#what-a-stick-does)) |
| Telemetry | on (factory: off) | without it no battery callout on the radio |
| Failsafe | `DROP` after 1 s | no GPS: motors off |
| Battery | warning 3.50 V, minimum 3.30 V, max 4.40 V | the pack sags little in hover, 3.5 V is already nearly empty |
| Current | `ibata_scale = 490` | the factory scale reads too little ([why](36-meteor75-flight-log-2026-12-29.md#current-sensor)) |
| Gyro | `gyro_cal_on_first_arm = ON` | against the drift |
| Blackbox | 1/4 rate | ≈ 9 minutes in 16 MB |

**5. Check in Betaflight.** Receiver: sticks move the right bars, centre 1500, throttle down 1000. Modes: SB lights ANGLE, then only AIR MODE, then ANGLE. Video Transmitter: R6 (5843 MHz), 25 mW.

**6. Check with the battery.** Picture on the Skydroid; arm: all four motors run softly; SA off stops them. Only 2–3 minutes on the bench, the board gets hot without airflow.

**7. Props on:** Gemfan 1811, **props out**. From above, front left and rear right turn counter-clockwise, front right and rear left clockwise. A swapped prop flips it at once.

## Battery and charging

| | LAVA II 680 mAh |
|---|---|
| Charge (E625) | **LiHV 4.35 V, 0.7 A.** The display must say 4.35 V under **SET**; on 4.20 V the pack is just not full |
| Radio | "Battery low" below **3.6 V** for 3 s, "Please land" with vibration below **3.5 V** for 2 s, spoken link quality below 70 % |
| Empty | 3.5 V at rest |
| Storage | **3.85 V** when they rest longer than 2–3 days |

**Set the E625:** hold START/STOP until the voltage blinks, ADJUST changes it, START/STOP again for the current, short START/STOP starts. Six 1S ports (BT2.0 and PH2.0), powered by a 65 W USB-C PD charger or a 6S pack on the XT60. **Never charge a normal LiPo in LiHV mode.** Stay in the room.

## At a glance

| | Meteor75 Pro II |
|---|---|
| Weight | 28 g without battery, ≈ 45 g with the 680 mAh pack (estimate) |
| Flight controller | Matrix 1S 5IN1 II (`BETAFPVG473_V2`): FC, 4 × 12 A ESC, ELRS receiver, VTX and OSD on one board, 16 MB blackbox, Betaflight 2026.6.1 |
| Motors, props | BETAFPV 1102 (2026), 21000 KV; Gemfan 1811 3-blade, 1.5 mm shaft |
| Camera, video | Air Camera 16:9, 173°; 5.8 GHz, 25 to 400 mW, **run at 25 mW on R6** |
| Flight time | 8.5 minutes of indoor flying (measured); up to 11:30 (maker), ≈ 6 minutes flown hard (review) |
| Top speed | ≈ 85 km/h (review) |
| Missing | GPS, compass, baro, buzzer. The motors beep instead; pads BZ+ / BZ− for a small buzzer |

**Channel:** stay on **R3 to R6**. The other raceband channels, band E and band L lie outside the allowed 5725–5875 MHz.

## Inventory

| Item | Price | Note |
|---|---|---|
| Meteor75 Pro II, analog, ELRS (BNF) | 129.99 € | with spare props, screwdriver, USB adapter (Type-C to SH1.0) |
| 4 × LAVA II 1S 680 mAh LiHV, BT2.0 | – | the biggest pack that fits the bay |
| ISDT E625 charger | – | [charging](#battery-and-charging) |
| Gemfan 45 mm props, 16 pcs | 13.99 € | 1.5" pitch, softer and quieter spares. Main spares: **Gemfan 1811** (≈ 5 € for 12) |

## Rules

A drone under 250 g **with a camera**:

- **Registration** needed: the existing LBA operator e-ID goes on the Meteor too. **Insurance:** check that it covers this aircraft.
- **Outdoors** the open category applies: max. 120 m, spotter when flying FPV, no crowds. It carries no C0 mark; ask the LBA or a club (DMFV, DAeC) how it is classified before flying near people. Indoors at home the EU drone regulation does not apply.
- **25 mW** on 5.8 GHz. The EU plans to lower some limits to 100 g; check dipul before the season ([regulations](02-regulations.md)).

## Tuning

Stock tune first (profile "GF 1811"): calm in the first log, no reason to change it. Later, one thing per flight: the review raised gains and lowered filtering for a snappier feel in calm air. Logs: [Blackbox tab](30-ground-station.md#more-tools-in-the-same-page) or [`tuning_report.py`](../tools/tuning_report.py). On the [ground station](30-ground-station.md) pick the profile **Meteor75**; without GPS there is no map and no predicted path, everything else works.

## Troubleshooting

| Problem | Fix |
|---|---|
| Will not arm | throttle fully down, SC on 1000; the reason stands in the OSD and in the Setup tab. USB plugged in also blocks it |
| Flips at once | a prop is on the wrong motor ([step 7](#setup-step-by-step)) |
| Slides to one side | [drift](#drift-in-angle) |
| OSD on grey, no camera picture | only USB is connected: the camera needs the battery |
| `CRASHFLIP SW` and `AIR` in the OSD | the Pocket is off; without a link the switches count as "middle" |
| No picture | search button on the Skydroid (it shows 5847 MHz for R6) |
| OSD empty | `set osd_displayport_device = MAX7456`, `set vcd_video_system = NTSC`, `save` |
| Blackbox log missing | flash full: erase it |
| Antenna rattles, picture shakes | a dab of glue |

## Files

| File | Content |
|---|---|
| [`setup.txt`](../config/meteor75-pro-ii/setup.txt) | the settings above, to paste |
| [`betaflight-2026.6.1-diff.txt`](../config/meteor75-pro-ii/betaflight-2026.6.1-diff.txt) | read out after pasting it (2026-12-29) |
| [`stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt) | factory configuration |
| [`model13.yml`](../config/edgetx/MODELS/model13.yml) | Pocket model |

Sources: [manual (PDF)](https://www.rotorama.com/assets/docs/7a0a8b8354bc4d21b8dd0ad365f50894/45865-1/meteor75-pro-ii-manual-en_6ad5f8887f987.pdf), [Oscar Liang review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/), [Gemfan 1811](https://betafpv.com/products/gemfan-1811-3-blade-propellers-1-5mm-shaft), [1102 motors](https://betafpv.com/products/1102-brushless-motors-2026), [ISDT E625](https://www.isdt.co/e625.html?lang=en).

---

<sub>← [Argus 5in: lessons learned](14-argus-lessons-learned.md) · [Overview](../README.md#how-this-repo-is-organised) · [Meteor75 flight log 2026-12-29: first day](36-meteor75-flight-log-2026-12-29.md) →</sub>
