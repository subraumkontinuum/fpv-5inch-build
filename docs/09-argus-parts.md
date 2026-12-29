# Argus 5in: parts and build

The **Argus 5in** is built from parts: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors and GPS. Like the **Velox 5in**, it is named after its flight controller stack, because both quads share the same frame. Next: [wiring](10-argus-wiring.md), [Betaflight](11-argus-betaflight.md), [first flight](12-argus-first-flight.md).

## Drone

| Part | Model | Qty | Function | Price (approx.) |
|---|---|---|---|---|
| Frame | Axisflying Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm arms | 1 | 5" frame, same as the Velox 5in | ≈ 60 € |
| Flight controller | Axisflying Argus ECO F722 | 1 | STM32F722, ICM-42688-P gyro, DPS310 barometer, 16 MB blackbox, target SPEDIXF722 | ≈ 85 € (stack incl. ESC) |
| ESC | Axisflying Argus ECO 60 A 4in1, 32-bit | 1 | DShot600, bidirectional DShot | in the stack |
| Motors | Axisflying AE2505 1750 KV | 4 | propulsion | ≈ 22 € each, ≈ 90 € |
| Props | HQProp R29 (5.1 × 2.9 × 3) | 4 + spares | 2× CW, 2× CCW | ≈ 4 € per set of 4 |
| Receiver | RadioMaster RP3 ELRS | 1 | 2.4 GHz, CRSF, LBT, same as the Velox | ≈ 26 € |
| GPS | GPS module under the GoPro mount (model on the label) | 1 | GPS Rescue, home arrow; compass if fitted (I2C) | ≈ 15–20 € |
| Video transmitter | Axisflying Smurfs V2 | 1 | analog 5.8 GHz, 25–1600 mW, IRC Tramp; use max. 25 mW | ≈ 50–55 € |
| Antenna | RHCP antenna (included), MMCX | 1 | VTX antenna, same polarisation as the Velox | ≈ 10 € |
| Camera | analog FPV camera, 1200 TVL | 1 | in aluminium side plates | ≈ 20 € |
| Capacitor | low-ESR electrolytic | 1 | at the ESC's XT60 input | ≈ 1 € |
| Mount | 3D-printed GoPro mount with GPS bay | 1 | front | printed, ≈ 0 € |
| Battery | 6S 1300–1800 mAh, XT60 | – | shared with the Velox (1300 mAh) | shared with the Velox |
| **Total** | | | | **≈ 370 € (without batteries)** |

*Prices: German and international shops (USD converted), December 2026, rounded; the stack, motors and VTX are often only sold abroad, so prices vary more; they change with sales and stock. Tools and the ground station are not included.*

The ground station (Pocket, Skydroid, charger) is shared with the Velox: [Velox parts](03-velox-parts.md#ground-station-and-accessories).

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
| Weight without battery | **470 g** (measured) | **448 g** (a review unit weighed 471 g) |
| Battery | 6S 1300 mAh | 6S, 1300–1800 mAh recommended (XT60) |
| Flight time (manufacturer) | ≈ 9 min hover / 4 min freestyle (calculated) | 5–10 min |

Both quads use the **same Manta 5 SE V2 DC frame**: arms, plates, printed parts and screws are spares for each other.

**The short version before the first flight** (details in [Betaflight](11-argus-betaflight.md)):

1. **VTX to 25 mW.** The Smurfs V2 can send up to 1600 mW; only 25 mW is legal in Germany. Set it in the VTX tab (or OSD menu) and check it.
2. **Fit the included RHCP antenna**, so both quads match the Velox and the Skydroid (same polarisation, more range).
3. **Same channel only when flying alone.** Give it its own channel (e.g. R2) if both quads are ever on at the same time.
4. Bind to the Pocket and paste the shared, very tame [base configuration](../config/shared/base-both-quads.txt): same modes, failsafe and feel as the Velox ([radio setup, step 8](15-radio.md#step-8-argus-and-simulator-models)).
5. With 1750 KV it is about 10 % slower than the Velox; that is why its taming dial starts at about 55 % throttle.

## Build

The Argus is **built by hand from parts**: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors, camera, Smurfs V2 VTX, RadioMaster RP3 receiver and GPS, the same way as the Velox.

| Step | What |
|---|---|
| 1 | **Parts check:** lay out all parts, compare with the [specs table](#specs-and-comparison), photograph them for this repo |
| 2 | **FC on USB first:** read target and version, save `diff all`, `serial`, `resource` as the stock baseline ([Betaflight, step 2](11-argus-betaflight.md#2-read-the-fc-before-soldering)) |
| 3 | **Frame:** assemble arms and plates, threadlocker on the frame screws ([screw list](01-tools-and-materials.md#frame-hardware-kit)) |
| 4 | **Motors and stack:** mount the motors, solder the motor wires to the ESC, XT60 lead with capacitor, then the FC on its harness |
| 5 | **Peripherals:** receiver (CRSF), GPS (and compass, if fitted), VTX control (**IRC Tramp**), camera and VTX power at the right BEC voltage; fill in the [wiring](10-argus-wiring.md) tables |
| 6 | **Smoke stopper** on the first power-up, then Betaflight: ports, modes, VTX table, motor direction |
| 7 | [Betaflight](11-argus-betaflight.md) steps 3–9, then the [first flight](12-argus-first-flight.md): same radio, switches and taming dial as the Velox |
| 8 | Document the build: photos (`hardware/argus-5in/images/`), real pads in the [wiring](10-argus-wiring.md) tables, final `diff all` |

## Check the hardware first

The parts vary between batches and sources:

| Part | Rotorama spec / manual | Oscar Liang review unit |
|---|---|---|
| Flight controller | Argus ECO F722 (16 MB blackbox, DPS310 baro) | Axisflying H743 PRO, Betaflight 2025.12.1 |
| ESC | Argus ECO 60 A, 32-bit | BLHeli_32 v32.9 |
| VTX | Smurfs V2, 25–1600 mW | analog, 1.6 W |
| Weight | 448 g | 471 g measured without battery |

So the first job is to find out what **these** parts are ([Betaflight, step 2](11-argus-betaflight.md#2-read-the-fc-before-soldering)). Everything that depends on the board (UARTs, target, VTX protocol) is filled in from the parts themselves, not from a datasheet. The receiver is the same RadioMaster RP3 as on the Velox.

## Legal status

Built from parts, the Argus counts as **privately built** and flies in **A3**, like the Velox ([regulations](02-regulations.md)). The Manta5 SE V2 DC it is built from has no class mark; sold fully assembled, its manual places it outside the open category. How a build from such parts is classified is not officially defined, so have it confirmed by the LBA or a model flying association (DMFV, DAeC) and note the answer here.

---

<sub>← [Velox flight log 2026-12-27: first hover test](32-velox-flight-log-2026-12-27.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: wiring](10-argus-wiring.md) →</sub>
