# Argus 5in (Manta5 SE V2 DC, kit build)

The **Argus 5in** is built from the parts of an Axisflying Manta5 SE V2 DC (delivered as a ready-built BNF with GPS) and assembled by hand as a kit. Like the **Velox 5in**, it is named after its flight controller stack, because both quads share the same Manta 5 SE V2 DC frame. (If your unit turns out to have a different FC, e.g. the H743 PRO of the review unit, the name follows the stack.) It comes pre-wired, so there is nothing to solder. This page covers what is inside, how it is wired, and the setup step by step until it flies with the same radio, switches and taming stages as the Velox.

## Specs and comparison

Shared radio, switches and stages: [radio profiles](11-radio-profiles.md). Data from the Rotorama manual ([English PDF](https://www.rotorama.com/assets/docs/1ea80aa729a646c830b89bde0de2021d/54171-1/manual-en_6b1c88c854562.pdf), the German edition has the same table) and [product page](https://www.rotorama.de/product/axisflying-manta5-se-elrs-s-gps) (≈ 264 €, December 2026).

| | Manta5 SE V2 DC | Velox 5in (self-built) |
|---|---|---|
| Frame | Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm carbon arms | **same frame** (Manta 5 SE V2 DC) |
| Motors | Axisflying AE2505, **1750 KV** | T-Motor F60 Pro IV 2207.5, 1950 KV |
| ESC | Argus ECO 60 A, 32-bit | Velox V70A |
| Flight controller | Argus ECO F722 | Velox F7 SE |
| Gyro / baro | ICM-42688-P / DPS310 | ICM-42688-P / DPS310 |
| UARTs / BEC | 5 UARTs, 5 V 3 A and 12 V 2 A | 6 UARTs |
| ESC current | 60 A continuous, 70 A peak, telemetry | 70 A continuous |
| Blackbox | 16 MB | 128 MB |
| VTX | Axisflying Smurfs V2, 25–1600 mW, **IRC Tramp** | TBS Unify Pro32 DP (SmartAudio) |
| VTX antenna | Prism V2 (an RHCP antenna is included) | TBS Airscrew RHCP |
| Camera | analog, 1200 TVL | HGLRC L2 |
| Receiver | ExpressLRS 2.4 GHz | RadioMaster RP3 |
| GPS | yes, under the GoPro mount | HGLRC M100-5883 with compass |
| Props | HQProp R29 (5.1 × 2.9 × 3) | Gemfan Hurricane 51466 |
| Weight without battery | **448 g** (a review unit weighed 471 g) | ≈ 446 g |
| Battery | 6S, 1050–1550 mAh recommended (XT60) | 6S 1300 mAh |
| Flight time (manufacturer) | 5–10 min | ≈ 9 min hover / 4 min freestyle (calculated) |

Both quads use the **same Manta 5 SE V2 DC frame**: arms, plates, printed parts and screws are spares for each other.

**The short version before the first flight** (details in the steps below):

1. **VTX to 25 mW.** The Smurfs V2 can send up to 1600 mW; only 25 mW is legal in Germany. Set it in the VTX tab (or OSD menu) and check it.
2. **Fit the included RHCP antenna**, so both quads match the Velox and the Skydroid (same polarisation, more range).
3. **Same channel only when flying alone.** Give it its own channel (e.g. R2) if both quads are ever on at the same time.
4. Bind to the Pocket, check modes and failsafe, set the throttle limit OFF and its own `thr_mid` from the first blackbox log ([radio setup, step 8](10-radio.md#step-8-argus-and-simulator-models)).
5. With 1750 KV it is about 10 % slower than the Velox; that is why its stages start at 55 % throttle.

## Legal status as delivered: not A3

The manual is explicit: no class mark, over 250 g, bought ready-built, so **not for the open category** (A3 is only for class-marked or privately built drones). Fly it through a **model flying club or association with an Article 16 authorisation** (in Germany e.g. DMFV or DAeC, which also include insurance) or in the specific category. Details: [regulations](02-regulations.md).

## Plan: build it yourself as a kit

The Argus is not flown as delivered. It is **taken apart completely and built again by hand, as a kit**, with its own parts: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors, camera, Smurfs V2 VTX, ELRS receiver and GPS. The spare Velox stack stays a spare.

| Step | What |
|---|---|
| 1 | Unbox, photograph, save the factory configuration (`diff all`, `serial`, `resource`; step 2 below) as a reference |
| 2 | **Take it apart:** props, top plate and GoPro mount, GPS, VTX and antenna, camera, receiver, stack, motors. Photograph every connection before unplugging or desoldering it |
| 3 | **Frame:** check the arms and plates, threadlocker on the motor screws |
| 4 | **Motors and stack:** mount the motors, solder the motor wires to the ESC, XT60 lead with capacitor, then the FC on its harness |
| 5 | **Peripherals:** receiver (CRSF), GPS (and compass, if fitted), VTX control (**IRC Tramp**), camera and VTX power at the right BEC voltage; fill in the wiring table below |
| 6 | **Smoke stopper** on the first power-up, then Betaflight from the factory diff: ports, modes, VTX table, motor direction |
| 7 | Setup steps 3–10 below: same radio, switches and five stages as the Velox |
| 8 | Document the build here: photos, wiring table, final `diff all` |

**Legal status:** after the kit build the Argus is listed as **privately built** and flown in A3, like the Velox. As delivered it stays out of the open category (see below). How a BNF rebuilt as a kit is classified is not officially defined; confirm it with the LBA or a model flying association (DMFV, DAeC) and note the answer here.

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
| VTX control | | **IRC Tramp** (manual) | Peripherals: VTX (IRC Tramp) |
| Spare / Bluetooth | | | |

## Setup step by step

Props **off** for every step until the first hover.

### 1. Unbox and photograph

- [ ] Photos of the quad, the FC pads and the VTX label, for this repo (`hardware/images/argus-5in/`).
- [ ] Check the motor direction markings; mount the HQProp R29 (5.1 × 2.9 × 3) props only at the very end, matching the markings.

### 2. Save the factory configuration first

1. USB-C to the PC, battery on (VTX and GPS need battery power), Betaflight App.
2. Note board target and Betaflight version from the top bar.
3. CLI: `diff all` → save as [`config/argus-5in/factory-diff.txt`](../config/argus-5in/).
4. CLI: `serial` and `resource` → save next to it. This gives the real UART map for the table above.
5. Ports tab: screenshot.
6. **GPS and compass:** the GPS model is not named by Axisflying, Rotorama (not even in the German manual) or the review. Lift the GoPro mount and read the label; in the CLI, `status` shows the GPS chip (e.g. M10) and whether a magnetometer is detected (Setup tab sensor icons too). Note both in the table above.

Never change anything before this backup exists.

### 3. Receiver: same radio as the Velox

1. ExpressLRS **LBT** on the receiver (BNF receivers often ship with FCC firmware, which cannot bind to the LBT Pocket). Check over the receiver's WiFi page; flash LBT if needed, same major version as the Pocket.
2. Bind: battery in and out three times until the LED blinks, then ELRS Lua → Bind on the Pocket ([radio setup, step 4](10-radio.md#step-4-expresslrs-and-binding)).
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
3. The Smurfs V2 is controlled over **IRC Tramp**, so channel and power can be set in the Betaflight OSD menu (stick command: throttle middle, yaw left, pitch up → VTX) or in the Video Transmitter tab. Set it on the bench at the **lowest** power; never power the VTX without an antenna. The VTX button works as a fallback.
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
- `thr_mid` comes from its own hover log (step 10); the Argus's radio stages start at 55 % throttle ([radio setup, step 8](10-radio.md#step-8-argus-and-simulator-models)).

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

1. Props on, matching the motor markings. Pocket model `Argus 5in`, **stage 1**.
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Set `thr_mid` to the hover point (`tools/bbl_summary.py`, `hover_stick`).
4. `diff all` again → `config/argus-5in/diff-tamed.txt`.

## Known points from the review

- **Camera:** 16:9 with a narrow field of view; awkward on 4:3 screens. The reviewer named a camera swap as the first upgrade.
- **Tune:** felt sloppy, with propwash in sharp turns. Fine for stage 1; tune later in Acro.
- **Filters:** logs were clean on mostly default filters; filtering could be reduced later.
- **Top speed:** about 140–150 km/h measured; flight time about 5 min (1100 mAh) to 7 min (1450 mAh) of mixed flying.

---

<sub>← [Velox 5in: lessons learned](08-velox-lessons-learned.md) · [Overview](../README.md#how-this-repo-is-organised) · [RadioMaster Pocket: complete setup](10-radio.md) →</sub>
