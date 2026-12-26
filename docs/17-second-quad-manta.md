# Second quad: Manta5 SE V2 DC

The Axisflying Manta5 SE V2 DC is a ready-built (BNF) 5" with GPS. It comes pre-wired, so there is nothing to solder. This page covers what is inside, how it is wired, and the setup step by step until it flies with the same radio, switches and taming stages as the Velox.

Specs and comparison with the Velox: [parts, second quad](03-parts.md#second-quad-axisflying-manta5-se-v2-dc).

## Check the hardware first

The parts vary between batches and sources:

| Part | Rotorama spec / manual | Oscar Liang review unit |
|---|---|---|
| Flight controller | Argus ECO F722 (16 MB blackbox, DPS310 baro) | Axisflying H743 PRO, Betaflight 2025.12.1 |
| ESC | Argus ECO 60 A, 32-bit | BLHeli_32 v32.9 |
| VTX | Smurfs V2, 25–1600 mW | analog, 1.6 W |
| Receiver | ExpressLRS 2.4 GHz | ELRS 2.4 GHz, firmware 3.6.0 |
| Weight | 448 g | 471 g measured without battery |

So the first job is to find out what **this** unit has (step 2 below). Everything that depends on the board (UARTs, target, VTX protocol) is filled in from the quad itself, not from a datasheet.

## Wiring (factory)

```
6S battery ─XT60 (rear mount)─► Argus ECO 60A 4in1 ESC ─► 4 × AE2505 1750 KV
                                        │ harness
                                        ▼
                              Flight controller (F722 or H743)
                 ┌──────────────┬───────┴───────┬──────────────┐
           ELRS receiver   GPS module      VTX (analog)    camera (analog)
           CRSF, UART ?    UART ? (front,  SmartAudio/      1200 TVL,
                           under GoPro     Tramp, UART ?    in aluminium side plates
                           mount)
```

Fill in the port map from the quad (step 2):

| Device | UART / pad | Protocol | Betaflight Ports tab |
|---|---|---|---|
| ELRS receiver | | CRSF | Serial Rx |
| GPS | | UBLOX (baud preset) | GPS |
| VTX control | | SmartAudio or Tramp | Peripherals: VTX |
| Spare / Bluetooth | | | |

## Setup step by step

Props **off** for every step until the first hover.

### 1. Unbox and photograph

- [ ] Photos of the quad, the FC pads and the VTX label, for this repo (`hardware/images/manta5-dc/`).
- [ ] Check the motor direction markings; mount the HQProp R29 (5.1 × 2.9 × 3) props only at the very end, matching the markings.

### 2. Save the factory configuration first

1. USB-C to the PC, battery on (VTX and GPS need battery power), Betaflight App.
2. Note board target and Betaflight version from the top bar.
3. CLI: `diff all` → save as [`config/manta5-dc/factory-diff.txt`](../config/manta5-dc/).
4. CLI: `serial` and `resource` → save next to it. This gives the real UART map for the table above.
5. Ports tab: screenshot.

Never change anything before this backup exists.

### 3. Receiver: same radio as the Velox

1. ExpressLRS **LBT** on the receiver (BNF receivers often ship with FCC firmware, which cannot bind to the LBT Pocket). Check over the receiver's WiFi page; flash LBT if needed, same major version as the Pocket.
2. Bind: battery in and out three times until the LED blinks, then ELRS Lua → Bind on the Pocket ([radio setup, step 4](06-radio.md#step-4-expresslrs-and-binding)).
3. Receiver tab: channel map **AETR1234**, sticks centre ≈ 1500.
4. **Only one quad powered at a time** (Model Match is off).

### 4. Modes: the shared switch layout

| Mode | Channel | Range |
|---|---|---|
| ARM | AUX1 (SA) | down |
| ANGLE | AUX2 (SB) | whole range (always on) |
| FLIP OVER AFTER CRASH | AUX3 (SC) | middle |
| BEEPER | AUX3 (SC) | down |
| GPS RESCUE | AUX4 (SD) | down |

Delete factory modes on other channels (e.g. LEDLOW, PREARM) so nothing surprising sits on a switch.

### 5. VTX and antenna

1. **Power 25 mW**, the legal limit in Germany. The VTX can send far more.
2. Channel: **R4 (5769 MHz)** when flying alone, **R2** if the Velox is on at the same time.
3. Check that a VTX table is loaded; if VTX control does not answer, set it with the VTX button (same idea as the [SmartAudio fix](11-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc)).
4. Replace the Prism V2 antenna with the **included RHCP** antenna, so the Skydroid sees both quads with the same polarisation.

### 6. Beginner settings and radio stages

CLI, same values as the Velox once the stages live on the radio:

```
set angle_limit = 30
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
save
```

- Airmode **off** (Configuration tab).
- `thr_mid` comes from its own hover log (step 10); the Manta's radio stages start at 55 % throttle ([radio setup, step 8](06-radio.md#step-8-manta-and-simulator-models)).

### 7. Failsafe and GPS Rescue

- Failsafe stage 2: **GPS Rescue** (factory default on the review unit).
- Outside: wait for a fix (the review needed about 2.5 minutes), check the home arrow.
- Hover throttle for the rescue from the first hover log.
- Test like on the Velox: armed without props, radio off → GPS Rescue / failsafe in the OSD.

### 8. Battery and current sensor

- Warning 3.5 V per cell, minimum 3.3 V.
- Current sensor: the review unit needed a different scale (400 → 250). Calibrate it the same way as the Velox: fly, recharge, compare ([flight math](20-flight-math.md#7-current-sensor-calibration)).

### 9. OSD and blackbox

- OSD: the [layout v2](../config/osd-layout.txt) positions work on any analog FC; paste it and check the preview.
- Blackbox: only 16 MB. Keep the default rate (1/4, 2 kHz) so a few packs fit; download after every session.

### 10. First hover

1. Props on, matching the motor markings. Pocket model `Manta5 DC`, **stage 1**.
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Set `thr_mid` to the hover point (`tools/bbl_summary.py`, `hover_stick`).
4. `diff all` again → `config/manta5-dc/diff-tamed.txt`.

## Known points from the review

- **Camera:** 16:9 with a narrow field of view; awkward on 4:3 screens. The reviewer named a camera swap as the first upgrade.
- **Tune:** felt sloppy, with propwash in sharp turns. Fine for stage 1; tune later in Acro.
- **Filters:** logs were clean on mostly default filters; filtering could be reduced later.
- **Top speed:** about 140–150 km/h measured; flight time about 5 min (1100 mAh) to 7 min (1450 mAh) of mixed flying.

---

<sub>← [Mixed-reality FPV with a Meta Quest](16-mixed-reality-quest.md) · [Overview](../README.md#how-this-repo-is-organised) · [Why these parts](18-why-these-parts.md) →</sub>
