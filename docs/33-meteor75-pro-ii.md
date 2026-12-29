# Meteor75 Pro II: 1S whoop for indoors and the garden

The third quad in the hangar: a **BETAFPV Meteor75 Pro II** (analog, ELRS 2.4 GHz), bought ready to fly (BNF), not built. 28 g, props in ducts, flown with the **same Pocket, the same switches and the same taming dial** as the two 5" quads. It is the practice quad: indoors in winter, in the garden, for the manoeuvres and for the ground station, with nothing that can really hurt.

**Status (2026-12-29):** arrived, **set up and flown the same day.** Tested: binding, modes, sticks and dial in Betaflight, video on the Skydroid (VLC), first flights. Open: it drifts to one side in Angle ([level calibration](#drifts-to-one-side)), blackbox log, Acro. The values below come from this quad's `diff all`, the manual, the [Oscar Liang review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/).

![Analog picture of the Meteor75 with the stock OSD: a white cat sits in front of the camera](images/meteor75-osd-cat.webp)

*First test picture (2026-12-29) through the Skydroid: channel R6 at 25 mW, signal −33 dBm, Angle mode. The test pilot is on the ground crew: out of the room before arming.*

## At a glance

| | Meteor75 Pro II |
|---|---|
| Type | 1S brushless tiny whoop, 75 mm class (80 mm wheelbase), BNF |
| Weight | 27.98 g without battery (manual), ≈ 41 g with a 480 mAh pack (review); with the 680 mAh pack ≈ 45 g (estimate) |
| Flight controller | **Matrix 1S 5IN1 II**: FC + 4 × 12 A ESC (Bluejay) + ELRS receiver + 5.8 GHz VTX + OSD on one board; STM32G473, 16 MB blackbox, target `BETAFPVG473_V2` |
| Gyro | varies by batch (ICM42688P, ICM42622, BMI270 or LSM6DSK320X): flash only BETAFPV's firmware for the gyro on the board |
| Motors | BETAFPV 1102 (2026), 21000 KV, 1.5 mm shaft, JST1.25 plugs, 66.6 g thrust each with GF 1811 |
| Props | Gemfan **1811** 3-blade (45 mm, 1.8" pitch, 1.5 mm hole), **props out** (`yaw_motors_reversed = ON` in the factory diff): seen from above, front left and rear right turn counter-clockwise, front right and rear left clockwise |
| Camera | Air Camera, 16:9, 173° field of view, fixed tilt |
| VTX | 5.8 GHz, 48 channels, 25 / 100 / 200 / 400 mW + pit mode; **factory R6 (5843 MHz) at 25 mW** |
| Receiver | onboard serial ELRS 2.4 GHz on UART3 (CRSF), firmware 3.5.x in the review unit |
| Battery | 1S LiHV, BT2.0 plug: LAVA II 480 / 580 / 680 mAh |
| Flight time | up to 11:30 with 680 mAh (manufacturer, calm flying); ≈ 6 min with 680 mAh flown hard (review) |
| Top speed | ≈ 85 km/h (review) |

Compared with the 5" quads: no GPS, no compass, no baro, no buzzer. The motors beep for "lost" (Betaflight beeper over the motors); a small buzzer can be soldered to the BZ+ / BZ− pads later.

## Inventory

| Item | Qty | Price | Note |
|---|---|---|---|
| BETAFPV Meteor75 Pro II, analog, ELRS 2.4 GHz (BNF) | 1 | 129.99 € | comes with spare props, screwdriver, canopy stickers, USB adapter (Type-C → SH1.0); **no battery** |
| BETAFPV LAVA II 1S 680 mAh LiHV 3.8 V 95C, BT2.0 (2.58 Wh) | 4 | – | the biggest pack the battery bay takes (16.1 × 6.3 mm bay); LiHV = charge to 4.35 V |
| ISDT E625 6-port 1S charger (BattGo) | 1 | – | see [charging](#charging-isdt-e625) |
| Gemfan 45 mm 3-blade props, 1.5 mm hole, 16 pcs (BETAFPV) | 1 pack | 13.99 € | fit the 1102 motors and the ducts, but they are the **1.5" pitch** props of the first Meteor75 Pro. The Pro II ships with **Gemfan 1811** (1.8" pitch): use those as the main spares (≈ 5 € for 12), the 45 mm/1.5" set as softer, quieter indoor props |

## Rules

28 g with a camera, so it is a drone under 250 g **with a camera**:

- **Registration:** needed (camera). Use the existing LBA operator e-ID; stick it on the Meteor too.
- **Insurance:** check that the drone liability insurance covers this aircraft as well.
- **Where:** outdoors the open category rules apply (max. 120 m, line of sight with a spotter when flying FPV, no flying over crowds). A BNF whoop bought new carries no C0 mark; how it is classified is the same open question as for the Argus, so ask the LBA or a club (DMFV, DAeC) before flying it near people. Indoors in your own rooms the EU drone regulation does not apply.
- **VTX:** **25 mW only** (EU limit for 5.8 GHz); the factory setting is already 25 mW.
- **Planned change:** the EU plans to lower some limits to 100 g; check dipul before the season. Details: [regulations](02-regulations.md).

## Setup step by step

All with **props off**, battery first, then USB (Type-C to SH1.0 adapter from the box).

**1. Back up the factory config.** Betaflight App → CLI → `diff all` → save as `config/meteor75-pro-ii/stock-diff.txt`. That file is the way back to the factory tune. **Done 2026-12-29** ([file](../config/meteor75-pro-ii/stock-diff.txt)):

| Factory value | Meaning |
|---|---|
| Betaflight 2026.6.1, `BETAFPVG473_V2` | newer than the reviewed unit (2025.12.5); do not flash anything |
| R6 (5843 MHz), power level 1 = 25 mW | already right for the EU. Stay on **R3 to R6**: the other raceband channels, band L and band E lie outside 5725–5875 MHz |
| `yaw_motors_reversed = ON` | props out |
| telemetry off | setup.txt switches it on, otherwise no battery warning on the radio |
| `small_angle = 180` | arms in any position, even upside down or in the hand: SA up before touching it |
| profile "GF 1811", rates 600 / 600 / 550 °/s, `thr_mid` 25, `thr_hover` 18 | kept |
| battery warning 3.45 V | 3.50 V with setup.txt |

**2. Receiver: LBT and binding phrase.** The Pocket and the RP3 receivers run ExpressLRS **LBT** with the binding phrase ([radio](15-radio.md#quick-setup-hardly-touching-the-radio)). A BNF whoop usually ships with FCC firmware, and LBT and FCC never bind. So flash the whoop's receiver once:

1. Plug the battery in, wait ≈ 60 s without a radio link: the receiver opens its **WiFi hotspot** (`ExpressLRS RX`, password `expresslrs`); the page at 10.0.0.1 shows the firmware and target.
2. **ExpressLRS Configurator:** target *BETAFPV 2.4 GHz AIO RX* (the one the WiFi page names), same **major version** as the Pocket (3.x), **Regulatory Domain LBT**, **same binding phrase** as the other quads. Flash via WiFi.
3. Pocket on, Meteor model selected, battery in: the receiver LED goes **solid green**. Without the phrase: plug the battery in and out three times quickly (LED double-blinks), then **ELRS Lua → Bind** on the Pocket, within 8 s.

The manual's own binding (three power cycles, or **Bind Receiver** in the Receiver tab of the Betaflight App) works without flashing only if the receiver already runs LBT. Trying it first costs a minute: solid green = done, otherwise flash. **On this quad it worked right away (2026-12-29), no flashing needed:** in the Receiver tab *Bind Receiver*, then *SYS → ExpressLRS → Bind* on the Pocket, all over USB without a battery.

**Do not fly on the factory modes:** there SB up is Angle, SB middle Horizon and **SB down Acro**, and turtle sits on SC down. Step 4 replaces them.

**3. Radio model.** Copy `MODELS/model13.yml` (**Meteor75**) from [`config/edgetx/`](../config/edgetx/README.md) to the Pocket's SD card. Same sticks, switches and taming dial as the 5" models, 1S battery alarms (below). Only one quad powered at a time (Model Match is off).

**4. Betaflight settings.** Paste [`config/meteor75-pro-ii/setup.txt`](../config/meteor75-pro-ii/setup.txt) in the CLI. It keeps BETAFPV's hardware and tune (ports, board alignment, motor direction, filters, PIDs, rates, OSD) and changes only:

| What | Setting | Why |
|---|---|---|
| Modes | ARM on SA (AUX1), **SB (AUX2): up = Angle, middle = Acro, down = Angle** (manoeuvres and the AI start there), turtle SC middle and beeper SC down (AUX3), beeper also on SD (AUX4) | same switch layout as the 5" quads, plus Acro: the whoop is the quad to learn it on; the manual's factory modes sit on the same AUX channels, the positions differ |
| Airmode | off in Angle, on in Acro (SB middle) | tame start and landing in Angle; in Acro the quad stays controllable at zero throttle |
| Angle limit | 35° (Angle only) | calm indoors; the dial's stick travel tames further |
| Failsafe | `DROP` after 1 s | no GPS: motors off. Indoors the safest end |
| Battery | warning 3.50 V, minimum 3.30 V per cell, LiHV max 4.40 V | sag under load is deep on 1S; the radio warns earlier (below) |
| Current | `ibata_scale = 490`, offset −600 kept | the factory scale (750) reads too little; see [current sensor](#current-sensor) |
| Blackbox | 1/4 rate, 16 MB flash | enough for several flights of tuning data |
| Craft name | `METEOR` | in the OSD and the logs |

**5. Video.** Video Transmitter tab: check **25 mW** and pick a channel that the Skydroid finds (factory R6 5843 MHz). Mount the antenna so it does not flap against the canopy (a dab of E6000 glue, per the review).

**6. Checks before the first flight** (props still off): Receiver tab, every stick and switch moves the right channel; arm with SA, the motors spin up softly; Motors tab, each motor in the right place and turning **props out** (front left and rear right counter-clockwise from above); OSD shows voltage and craft name. **Modes tab: SB up lights ANGLE, SB middle lights only AIR MODE, SB down lights ANGLE.**

**Which way is "up"?** Trust the number, not the word: depending on how the Pocket is held, up and down swap. Seen on the first day: with this Pocket as its pilot holds it, SB pointing **down** reads 1000 (Angle) and **up** reads 2000 (manoeuvres). Before every start **AUX 1 to AUX 4 all read 1000** (SA off, SB Angle, SC and SD normal) and all four levers point the same way. 2000 on AUX 1 is armed, 2000 on AUX 2 starts manoeuvres.

**7. Props on:** Gemfan 1811, each prop on the motor the manual shows (they are marked A/B). A swapped prop = flips at once on arming.

## Radio: alarms for 1S

The model `Meteor75` is the Velox model with 1S limits:

| Alarm | Threshold | What happens |
|---|---|---|
| Battery low | `RxBt` < **3.6 V** for 3 s | "Battery low" + voltage every 15 s, "BATTERY LOW" on the manoeuvre screen |
| Please land | `RxBt` < **3.5 V** for 2 s | "Please land" + voltage + vibration every 10 s, flashing "PLEASE LAND" |
| Link | `RQly` < 70 % | spoken LQ |

**Raised on 2026-12-29** (before: 3.4 / 3.3 V). The first log shows that this pack sags only ≈ 0.08 V while hovering, so the old limits spoke up only when the pack was nearly empty (3.52 V at rest). The callout itself works on this quad (heard on 2026-12-29 with the old limits).

A 1S pack sags hard on full throttle (the review saw 3.1–3.2 V on punches), so a short warning on a punch is normal; land when it stays. LiHV packs rest at ≈ 3.5–3.6 V per cell when empty enough.

## Drifts to one side

Some drift in Angle is normal: no GPS, no height sensor, and indoors the quad's own air pushes it away from walls. If it always slides the **same** way:

1. No battery, quad on a really level surface (spirit level), USB, Setup tab → **Calibrate accelerometer**, do not touch it.
2. Hover in the middle of the room at 1 m, **camera pointing away from you**, let go of roll and pitch.
3. Still sliding? Trim in the CLI, then `save` (10 = 1°; calibrate first, trim after):

| Slides (seen from the quad) | Trim |
|---|---|
| left | `set acc_trim_roll = 10` |
| right | `set acc_trim_roll = -10` |
| forwards | `set acc_trim_pitch = -10` |
| backwards | `set acc_trim_pitch = 10` |

More than about 30 (3°) is not a trim problem: look at the battery position, bent props and hair on the motor shafts.

### First log (2026-12-29)

18 logs of this quad (259 s in the air, all Angle, one pack from 4.27 to 3.77 V) plus 11 factory test logs from before delivery:

| Finding | Value | Meaning |
|---|---|---|
| Average lean the pilot had to hold | roll **+1.9°** (right), pitch **−1.3°** (back) | it slides left and forwards; roll was the same in the factory flights (+1.9°) |
| Lean shown on the floor | roll 0°, pitch −2.2° | a new calibration would not cure the roll part, tried with trim ([steps](#trim-step-by-step-2026-12-29)); the second log then showed the real cause |
| Front motors against rear motors | +20 % command until log 25, +5 % after | nose heavy, probably the battery position; keep it further back |
| Front left motor (M4) | 8 % fewer rpm at the same command from log 25 on, after the crash in log 23 | check its prop and shaft (hair, bent blade, prop not fully seated) |
| Hover throttle | ≈ 1190 (19 %) | matches `thr_hover = 18` |
| Vibration | filtered gyro calm in steady hover | stock filters are fine |
| Flash | **full** (16 MB, ≈ 9 min at 1/4 rate) | download and erase after every two packs |

### Trim, step by step (2026-12-29)

| `acc_trim_roll` | `acc_trim_pitch` | Result in the air |
|---|---|---|
| 0 | 0 | slides left (log: also a little forwards) |
| 15 | −10 | still left |
| 25 | −10 | right and forwards |
| 20 | −18 | suggested, then replaced by the result below |

### Second log: the gyro drifts as it warms up

Second pack, 8.5 minutes in the air, trim 25 / −10. This time the pilot held **1.5° left and 3.8° back**, in the first log 2.1° right and 1.3° back. A crooked level reference would stay the same, so a fixed trim alone cannot cure it.

- **Cause (strong hint, correlation 0.8 over 17 flights):** the gyro's zero moves by up to ≈ 0.7 °/s after power-up. The self-levelling turns that into a wrong horizon, ≈ 0.6° of lean per 0.1 °/s. At the first take-off of a pack the resting gyro reads ≈ 0, later up to +0.8 or −0.3 °/s.
- **Remedy, to be tested:** let the board warm up, then zero the gyro at the first arming, and set the trim to what is left at zero gyro offset:

```
set gyro_cal_on_first_arm = ON
set acc_trim_roll = 8
set acc_trim_pitch = -20
save
```

- **New start routine:** battery in, quad **still on the ground** for 30–60 s, then arm. The first arming takes a second longer because the gyro is zeroed: do not touch the quad, throttle down.
- Front and rear motors now carry about the same load: the battery position is right.
- The front left motor still turns ≈ 5 % slower than the others at the same command: check prop and shaft.
- The last flight hovered at 3.57 V: land earlier (3.6 V).

### Learned on the first day

- **Bound without flashing:** *Bind Receiver* in Betaflight, then *Bind* on the Pocket, over USB.
- **Throttle ends at ≈ 1500 with the dial fully left.** That is the 50 % limit, not a fault; hover needs only ≈ 19 %.
- **Check switches by number:** AUX 1 to 4 on 1000 before every start; "up" and "down" depend on how the radio is held.
- **A full blackbox stops recording**, it does not overwrite: ≈ 9 minutes, so save and erase after two packs.
- **Batteries:** the pack sags little in hover, so 3.5 V at rest is already empty. Land at 3.6 V.
- **Charger:** hold START/STOP until the voltage blinks, ADJUST changes it, START/STOP again for the current.
- **OSD (stock layout):** channel and power top left; signal, link quality, voltage and current bottom left; throttle, mode and timer bottom right. Link quality 100 % in the room.
- **Pets out of the room:** ducts do not keep out paws and tails.

## Current sensor

The E625 showed no charged mAh here, so the usual calibration (charger against log) does not work with it. Estimate instead: the second pack went from 4.28 V to 3.57 V in hover, roughly 590 of its 680 mAh, while the log counted 345 mAh at the factory scale of 750 with offset −600 mA. That gives a scale of ≈ 480; the [review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/) uses **490** on the same model. Good to about 10 %. If the next log agrees: capacity 680 and used mAh in the OSD.

## Angle and Acro

| SB | Mode | Sticks |
|---|---|---|
| up | **Angle** | stick = lean angle, centre = level |
| middle | **Acro** (with air mode) | stick = turn rate, centre = keeps its lean; nothing levels it |
| down | Angle | start of [manoeuvres](31-scripted-manoeuvres.md) and the AI |

- **Way back: SB up.** Angle levels the quad at once; it needs a little height for it, throttle stays with you.
- Arm, take off and land in Angle. First Acro in the [built-in simulator](30-ground-station.md#built-in-simulator) (choose Acro, craft Meteor75), then outdoors over grass or in a big room at 2 m.
- The dial's stick travel also lowers the Acro rates: fully left = 60 % of them.
- SB middle also starts the macro recording when **MACRO** is selected on the TELE screen. On the Meteor that recording is flown in Acro but replayed in Angle, so do not record macros on this quad.
- The 5" quads stay in Angle only.

## Tuning

1. **Fly the stock tune first** (profile "GF 1811", conservative). It is made for the stock props and is smoother in wind.
2. Blackbox is on (16 MB): fly two packs, check noise and motor temperature with the [Blackbox tab](30-ground-station.md#more-tools-in-the-same-page) or [`tools/tuning_report.py`](../tools/tuning_report.py).
3. Only then: the review raised the gains and lowered filtering for a snappier feel in calm air. Change one thing per flight, write it down here.
4. Other props (the 45 mm / 1.5" set): less thrust and speed, quieter; the stock tune flies them, check motor temperatures.

The [scripted manoeuvres](31-scripted-manoeuvres.md) work on this quad too (same radio script): the best place to try them, a calm garden or a big room, before any 5" quad.

## Charging (ISDT E625)

| | |
|---|---|
| Ports | 6 independent 1S ports, each **BT2.0 and PH2.0** (no adapter) |
| Power in | USB-C PD (9 / 12 / 15 / 20 V) or XT60, 8–30 V, max. 5 A. For six ports at once ≈ 60 W: a **65 W USB-C PD** charger. At the field a 6S pack on the XT60 works too (25.2 V full is inside 8–30 V) |
| Per port | up to 2.5 A and 10 W charging, discharge 8 W in total |
| Modes | LiPo 4.20 V, **LiHV 4.35 V**, storage 3.70 / 3.80 / 3.85 V |

**Settings for the LAVA II packs:** **LiHV (4.35 V)**, **0.7 A** (1C for 680 mAh; gentle and still ≈ 1 h), **storage 3.85 V** (BETAFPV's value) when the packs rest more than a day or two (the manual: never store full for more than 3 days). Never charge a normal LiPo in LiHV mode. The other way round is harmless: on 4.20 V the charger stops at ≈ 4.17 V, the pack is just not full. The display shows the limit under **SET**: it has to say 4.35 V. Note the mAh put back, as for the 6S packs: it calibrates the current sensor.

## Ground station

The page works with the Meteor like with the 5" quads (same radio script, same telemetry). Pick the profile **Meteor75** at the top: 1S, 680 mAh, 1S warnings, no distance limit. Without GPS there is no map, home arrow or predicted path; the flight display, battery, link, sticks, recording and the blackbox tab all work.

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| Does not bind, LED never solid green | FCC firmware on the receiver (the Pocket is LBT), or another binding phrase | flash LBT + the binding phrase via WiFi (step 2) |
| Will not arm | throttle not fully down, no link, or arming flags | Betaflight App → Setup tab shows the flag; Receiver tab: SA moves AUX1 |
| Flips at once on arming | props swapped or on the wrong motors | props out: front left and rear right counter-clockwise from above |
| No picture | goggles/Skydroid on another channel | scan on the Skydroid; VTX tab shows the channel |
| OSD empty | display port | CLI: `set osd_displayport_device = MAX7456`, `set vcd_video_system = NTSC`, `save` (BETAFPV's own hint for this board) |
| Short flight time | VTX above 25 mW, pack not charged to 4.35 V, full-throttle flying | 25 mW, LiHV mode, gentler throttle |
| Antenna rattles, jello | loose antenna hits the canopy | fix it with a dab of glue |

## Files

| File | Content |
|---|---|
| [`config/meteor75-pro-ii/setup.txt`](../config/meteor75-pro-ii/setup.txt) | CLI: switch layout, tame start, 1S battery, failsafe, blackbox |
| [`config/meteor75-pro-ii/betaflight-2026.6.1-diff.txt`](../config/meteor75-pro-ii/betaflight-2026.6.1-diff.txt) | current state: factory + setup.txt (2026-12-29) |
| [`config/meteor75-pro-ii/stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt) | factory `diff all` of this quad (2026-12-29), the way back to stock |
| [`config/edgetx/MODELS/model13.yml`](../config/edgetx/MODELS/model13.yml) | Pocket model "Meteor75" |

Sources: [manual (PDF)](https://www.rotorama.com/assets/docs/7a0a8b8354bc4d21b8dd0ad365f50894/45865-1/meteor75-pro-ii-manual-en_6ad5f8887f987.pdf), [Oscar Liang review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/), [Gemfan 1811](https://betafpv.com/products/gemfan-1811-3-blade-propellers-1-5mm-shaft), [1102 motors (2026)](https://betafpv.com/products/1102-brushless-motors-2026), [ISDT E625](https://www.isdt.co/e625.html?lang=en).

---

---

<sub>← [Argus 5in: lessons learned](14-argus-lessons-learned.md) · [Overview](../README.md#how-this-repo-is-organised) · [Radio: one Pocket for both quads](15-radio.md) →</sub>
