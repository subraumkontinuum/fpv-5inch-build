# Argus 5in: parts, build, wiring and setup

The **Argus 5in** is built from parts: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors and GPS. Like the **Velox 5in**, it is named after its flight controller stack, because both quads share the same frame. This page covers the parts, the build, the wiring and the setup step by step until it flies with the same radio, switches and taming stages as the Velox.

## Specs and comparison

| | Velox 5in (self-built) | Argus 5in (self-built) |
|---|---|---|
| Frame | Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm carbon arms | **same frame** |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, **1750 KV** |
| ESC | Velox V70A | Argus ECO 60 A, 32-bit |
| Flight controller | Velox F7 SE | Argus ECO F722 |
| Gyro / baro | ICM-42688-P / DPS310 | ICM-42688-P / DPS310 |
| UARTs / BEC | 6 UARTs | 5 UARTs, 5 V 3 A and 12 V 2 A |
| ESC current | 70 A continuous | 60 A continuous, 70 A peak, telemetry |
| Blackbox | 128 MB | 16 MB |
| VTX | TBS Unify Pro32 DP (SmartAudio) | Axisflying Smurfs V2, 25–1600 mW, **IRC Tramp** |
| VTX antenna | TBS Airscrew RHCP | Prism V2 (an RHCP antenna is included) |
| Camera | HGLRC L2 | analog, 1200 TVL |
| Receiver | RadioMaster RP3 (ELRS 2.4 GHz) | **same:** RadioMaster RP3 (ELRS 2.4 GHz) |
| GPS | HGLRC M100-5883 with compass | under the GoPro mount, model not published (check the label) |
| Props | Gemfan Hurricane 51466 | HQProp R29 (5.1 × 2.9 × 3) |
| Weight without battery | ≈ 446 g | **448 g** (a review unit weighed 471 g) |
| Battery | 6S 1300 mAh | 6S, 1300–1800 mAh recommended (XT60) |
| Flight time (manufacturer) | ≈ 9 min hover / 4 min freestyle (calculated) | 5–10 min |

Both quads use the **same Manta 5 SE V2 DC frame**: arms, plates, printed parts and screws are spares for each other.

**The short version before the first flight** (details in the steps below):

1. **VTX to 25 mW.** The Smurfs V2 can send up to 1600 mW; only 25 mW is legal in Germany. Set it in the VTX tab (or OSD menu) and check it.
2. **Fit the included RHCP antenna**, so both quads match the Velox and the Skydroid (same polarisation, more range).
3. **Same channel only when flying alone.** Give it its own channel (e.g. R2) if both quads are ever on at the same time.
4. Bind to the Pocket and paste the shared [base configuration](../config/shared/base-both-quads.txt): same modes, failsafe and feel as the Velox ([radio setup, step 8](10-radio.md#step-8-argus-and-simulator-models)).
5. With 1750 KV it is about 10 % slower than the Velox; that is why its stages start at 55 % throttle.

## Build

The Argus is **built by hand from parts**: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors, camera, Smurfs V2 VTX, RadioMaster RP3 receiver and GPS, the same way as the Velox.

| Step | What |
|---|---|
| 1 | **Parts check:** lay out all parts, compare with the [specs table](#specs-and-comparison), photograph them for this repo |
| 2 | **FC on USB first:** read target and version, save `diff all`, `serial`, `resource` as the stock baseline (setup step 2 below) |
| 3 | **Frame:** assemble arms and plates, threadlocker on the frame screws ([screw list](01-tools-and-materials.md#frame-hardware-kit)) |
| 4 | **Motors and stack:** mount the motors, solder the motor wires to the ESC, XT60 lead with capacitor, then the FC on its harness |
| 5 | **Peripherals:** receiver (CRSF), GPS (and compass, if fitted), VTX control (**IRC Tramp**), camera and VTX power at the right BEC voltage; fill in the wiring table below |
| 6 | **Smoke stopper** on the first power-up, then Betaflight: ports, modes, VTX table, motor direction |
| 7 | Setup steps 3–10 below: same radio, switches and five stages as the Velox |
| 8 | Document the build here: photos, wiring table, final `diff all` |

## Legal status

Built from parts, the Argus counts as **privately built** and flies in **A3**, like the Velox ([regulations](02-regulations.md)). The Manta5 SE V2 DC it is built from has no class mark; sold fully assembled, its manual places it outside the open category. How a build from such parts is classified is not officially defined, so have it confirmed by the LBA or a model flying association (DMFV, DAeC) and note the answer here.

## Check the hardware first

The parts vary between batches and sources:

| Part | Rotorama spec / manual | Oscar Liang review unit |
|---|---|---|
| Flight controller | Argus ECO F722 (16 MB blackbox, DPS310 baro) | Axisflying H743 PRO, Betaflight 2025.12.1 |
| ESC | Argus ECO 60 A, 32-bit | BLHeli_32 v32.9 |
| VTX | Smurfs V2, 25–1600 mW | analog, 1.6 W |
| Weight | 448 g | 471 g measured without battery |

So the first job is to find out what **these** parts are (step 2 below). Everything that depends on the board (UARTs, target, VTX protocol) is filled in from the parts themselves, not from a datasheet. The receiver is the same RadioMaster RP3 as on the Velox.

## Wiring

![Argus system overview](images/argus-system-overview.png)

All peripherals connect directly to the Argus ECO F722, like on the Velox. TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The plan below comes from the Betaflight target of the FC (**SPEDIXF722**, the firmware name Axisflying gives for the Argus ECO F722) and the Smurfs V2 manual. Pad names on the silkscreen can differ: check them on the board and confirm with `resource` (setup step 2) before soldering.

![Argus wiring schematic (planned)](images/argus-wiring-schematic.png)

*Planned schematic (dashed = not yet soldered, ? = wire colour from the part). Interactive version with connection list: [hardware/argus-5in/wiring-diagram.html](../hardware/argus-5in/wiring-diagram.html) (open in a browser).*

```
6S battery ─XT60─┬─ capacitor
                 ▼
     Argus ECO 60A 4in1 ESC ──► M1–M4: 4 × AE2505 1750 KV
                 │ 8-pin harness (VBAT, GND, current, M1–M4)
                 ▼
     Argus ECO F722 (target SPEDIXF722, ICM-42688-P, DPS310, 16 MB)
      ├─ UART2 ── RadioMaster RP3 (CRSF)            5V
      ├─ UART3 ── GPS (UBLOX)                       5V
      ├─ I2C ──── compass in the GPS (if fitted)
      ├─ UART4 TX ─ Smurfs V2 "R" (IRC Tramp)
      ├─ 12V ──── Smurfs V2 "DC" (7–36 V)
      ├─ VTX video out ─ Smurfs V2 "V"
      ├─ CAM video in ── 1200 TVL camera, power from 5V
      └─ UART1 ── MSP spare (USB-UART / Bluetooth)
```

### What the target tells us

| Item | SPEDIXF722 default |
|---|---|
| Serial RX | **UART2** (the receiver goes here) |
| UARTs | UART1, 2, 3, 4, 6 (TX + RX); UART5 RX only (ESC telemetry, not needed with bidirectional DShot) |
| I2C | I2C1: barometer and an external compass |
| Gyro / baro / blackbox | ICM-42688-P (SPI), DPS310, 16 MB flash |
| OSD | MAX7456 (analog OSD) |
| Voltage / current | ADC, current scale **200** by default (calibrate, step 8) |
| Extras | beeper, LED strip, camera control, PINIO1 (USER1 switch) |

### UART assignment (planned)

| UART | Device | Pads | Betaflight Ports tab |
|---|---|---|---|
| USB VCP | Configurator | USB-C | MSP |
| UART1 | MSP spare (USB-UART adapter, Bluetooth) | T1 / R1 | MSP |
| UART2 | RadioMaster RP3 (CRSF) | T2 / R2 | Serial Rx |
| UART3 | GPS | T3 / R3 | Sensors: GPS |
| UART4 | Smurfs V2 VTX control | T4 | Peripherals: VTX (IRC Tramp) |
| UART6 | free (HD connector on many Axisflying FCs) | T6 / R6 | |
| I2C | compass in the GPS | SDA / SCL | |

The matching CLI lines are in [`config/argus-5in/ports-planned.txt`](../config/argus-5in/ports-planned.txt).

### Receiver RadioMaster RP3

Same receiver and wire colours as on the Velox.

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R2 |
| Green | RX | T2 |
| Red | 5V | 5V |
| Black | GND | G |

### GPS (under the GoPro mount)

Model not published; read the label. Check the wire colours against the label before soldering or plugging in.

| Signal | FC pad |
|---|---|
| GPS TX | R3 |
| GPS RX | T3 |
| VCC | 5V |
| GND | G |
| SDA (only with compass) | SDA |
| SCL (only with compass) | SCL |

### Video transmitter Axisflying Smurfs V2

Pins as marked on the VTX housing (Smurfs V2 manual).

| VTX pin | Signal | FC pad |
|---|---|---|
| DC | power, 7–36 V | 12V (or VBAT) |
| G | GND | G |
| R | IRC Tramp control | T4 |
| V | video in | VTX / VO (OSD video out) |

Antenna on before power (MMCX, push straight until it clicks). Load the Smurfs V2 VTX table in the Video Transmitter tab.

### Camera (analog, 1200 TVL)

| Signal | FC pad |
|---|---|
| VCC | 5V (check the camera's voltage range on its label) |
| GND | G |
| Video | CAM / VI |

### Power

![Frame top view: motor order and prop direction](images/frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60 in the rear mount, low-ESR capacitor at the ESC pads |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor; motor direction is set later in the ESC configurator or Betaflight |
| BEC | 5 V 3 A (receiver, GPS, camera), 12 V 2 A (VTX) |

After soldering: smoke stopper, then `resource` and `status` in the CLI, and enter the real pad names in the tables above.

## Betaflight and setup

Props **off** for every step until the first hover.

### 1. Check and photograph the parts

- [ ] Photos of the parts, the FC pads and the VTX label, for this repo (`hardware/argus-5in/images/`).
- [ ] Check the motor direction markings; mount the HQProp R29 (5.1 × 2.9 × 3) props only at the very end, matching the markings.

### 2. Read the FC before soldering

1. USB-C to the PC, battery on (VTX and GPS need battery power), Betaflight App.
2. Note board target and Betaflight version from the top bar.
3. CLI: `diff all` → save as [`config/argus-5in/stock-diff.txt`](../config/argus-5in/).
4. CLI: `serial` and `resource` → save next to it. This gives the real UART map for the table above.
5. Ports tab: screenshot.
6. **GPS and compass:** the GPS model is not named by Axisflying, Rotorama (not even in the German manual) or the review. Lift the GoPro mount and read the label; in the CLI, `status` shows the GPS chip (e.g. M10) and whether a magnetometer is detected (Setup tab sensor icons too). Note both in the table above.

Never change anything before this baseline exists.

### 3. Receiver: same radio as the Velox

1. ExpressLRS **LBT** on the receiver (receivers often ship with FCC firmware, which cannot bind to the LBT Pocket). Check over the receiver's WiFi page; flash LBT if needed, same major version as the Pocket.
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

Delete any preset modes on other channels (e.g. LEDLOW, PREARM) so nothing surprising sits on a switch.

### 5. VTX and antenna

1. **Power 25 mW**, the legal limit in Germany. The VTX can send far more.
2. Channel: **R4 (5769 MHz)** when flying alone, **R2** if the Velox is on at the same time.
3. The Smurfs V2 is controlled over **IRC Tramp**, so channel and power can be set in the Betaflight OSD menu (stick command: throttle middle, yaw left, pitch up → VTX) or in the Video Transmitter tab. Set it on the bench at the **lowest** power; never power the VTX without an antenna. The VTX button works as a fallback.
4. Replace the Prism V2 antenna with the **included RHCP** antenna, so the Skydroid sees both quads with the same polarisation.

### 6. Base configuration (same as the Velox)

Paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) in the CLI, then [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt). Both quads then carry identical modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms and OSD. Speed and feel are changed only on the radio: the Argus model's stages start at 55 % throttle ([radio setup, step 8](10-radio.md#step-8-argus-and-simulator-models)). If the Argus hovers noticeably higher or lower on the stick than the Velox, adjust its stage values on the radio, not Betaflight.

### 7. Failsafe and GPS Rescue

- Failsafe stage 2: **GPS Rescue** (set by the base configuration).
- Outside: wait for a fix (the review needed about 2.5 minutes), check the home arrow.
- Hover throttle for the rescue from the first hover log.
- Test like on the Velox: armed without props, radio off → GPS Rescue / failsafe in the OSD.

### 8. Battery and current sensor

- Warning 3.5 V per cell, minimum 3.3 V.
- Current sensor: the review unit needed a different scale (400 → 250). Calibrate it the same way as the Velox: fly, recharge, compare ([flight math](19-flight-math.md#7-current-sensor-calibration)).

### 9. OSD and blackbox

- OSD: the [layout v2](../config/shared/osd-layout.txt) positions work on any analog FC; paste it and check the preview.

![OSD layout v2 preview](images/osd-preview.png)

- Blackbox: only 16 MB. Keep the default rate (1/4, 2 kHz) so a few packs fit; download after every session.

### 10. First hover

1. Props on, matching the motor markings. Pocket model `Argus 5in`, **stage 1**.
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Check the hover point (`tools/bbl_summary.py`, `hover_stick`); if it differs a lot from the Velox, shift the Argus stage values on the radio.
4. `diff all` again → `config/argus-5in/diff-tamed.txt`.

## Known points from the review

- **Camera:** 16:9 with a narrow field of view; awkward on 4:3 screens. The reviewer named a camera swap as the first upgrade.
- **Tune:** felt sloppy, with propwash in sharp turns. Fine for stage 1; tune later in Acro.
- **Filters:** logs were clean on mostly default filters; filtering could be reduced later.
- **Top speed:** about 140–150 km/h measured; flight time about 5 min (1100 mAh) to 7 min (1450 mAh) of mixed flying.

---

<sub>← [Velox 5in: lessons learned](08-velox-lessons-learned.md) · [Overview](../README.md#how-this-repo-is-organised) · [Radio: one Pocket for both quads](10-radio.md) →</sub>
