# Argus 5in: Betaflight

Setup step by step until the Argus carries the same radio, switches, base configuration and OSD as the [Velox](05-velox-betaflight.md). Then the [first flight](12-argus-first-flight.md).

Props **off** for every step until the first hover.

## 1. Check and photograph the parts

- [ ] Photos of the parts, the FC pads and the VTX label, for this repo (`hardware/argus-5in/images/`).
- [ ] Check the motor direction markings; mount the HQProp R29 (5.1 × 2.9 × 3) props only at the very end, matching the markings.

## 2. Read the FC before soldering

1. USB-C to the PC, battery on (VTX and GPS need battery power), Betaflight App.
2. Note board target and Betaflight version from the top bar.
3. CLI: `diff all` → save as [`config/argus-5in/stock-diff.txt`](../config/argus-5in/).
4. CLI: `serial` and `resource` → save next to it. This gives the real UART map for the [wiring tables](10-argus-wiring.md#uart-assignment-planned).
5. Ports tab: screenshot.
6. **GPS and compass:** the GPS model is not named by Axisflying, Rotorama (not even in the German manual) or the review. Lift the GoPro mount and read the label; in the CLI, `status` shows the GPS chip (e.g. M10) and whether a magnetometer is detected (Setup tab sensor icons too). Note both in the [parts table](09-argus-parts.md#drone).

Never change anything before this baseline exists.

## 2a. Flash the latest Betaflight

The Argus gets the newest stable firmware with all features, including **Altitude Hold** and **Position Hold** for the [hold button](15-radio.md#hold-button-se-argus-only).

1. Check [betaflight.com/releases](https://betaflight.com/releases) for the latest stable version; on 2026-12-27 that is **2026.12.2**. Use the Betaflight App of the same version.
2. Board unplugged, **no battery**. Open the app, plug in USB, do **not** click Connect.
3. **Firmware Flasher:** board **SPEDIXF722** (the target from step 2), version **2026.12.2**, **Full chip erase** on.
4. Build options in addition to the defaults: **GPS**, **Magnetometer**, **Altitude Hold**, **Position Hold**, **Flight Plan**, **LED Strip**; receiver **CRSF**, telemetry **CRSF**, VTX **IRC Tramp**. If the build is too big for the F722, leave out LED Strip first, then Flight Plan.
5. **Load Firmware [Online]**, wait for the cloud build, **Flash Firmware**, until "Programming: SUCCESSFUL". No DFU device: [BOOT button and driver fix](21-firmware-update.md#flashing).
6. Connect. **Setup tab:** tilt the quad by hand; the 3D model must follow exactly. If not: Configuration → Board Alignment, fix, save. Never fly with a wrong orientation.
7. Ports: paste [`ports-planned.txt`](../config/argus-5in/ports-planned.txt) once `resource` confirms the pads, then check with `peripherals`.

The stock `diff all` from step 2 is only a record: **never paste it** into 2026.12, its format is older.

## 3. Receiver: same radio as the Velox

1. ExpressLRS **LBT** on the receiver (receivers often ship with FCC firmware, which cannot bind to the LBT Pocket). Check over the receiver's WiFi page; flash LBT if needed, same major version as the Pocket.
2. Bind: battery in and out three times until the LED blinks, then ELRS Lua → Bind on the Pocket ([radio setup, step 4](15-radio.md#step-4-expresslrs-and-binding)).
3. Receiver tab: channel map **AETR1234**, sticks centre ≈ 1500.
4. **Only one quad powered at a time** (Model Match is off).

## 4. Modes: the shared switch layout

| Mode | Channel | Range |
|---|---|---|
| ARM | AUX1 (SA) | down |
| ANGLE | AUX2 (SB) | whole range (always on) |
| FLIP OVER AFTER CRASH | AUX3 (SC) | middle |
| BEEPER | AUX3 (SC) | down |
| GPS RESCUE | AUX4 (SD) | down |

Delete any preset modes on other channels (e.g. LEDLOW, PREARM) so nothing surprising sits on a switch.

## 5. VTX and antenna

1. **Power 25 mW**, the legal limit in Germany. The VTX can send far more.
2. Channel: **R4 (5769 MHz)** when flying alone, **R2** if the Velox is on at the same time.
3. The Smurfs V2 is controlled over **IRC Tramp**, so channel and power can be set in the Betaflight OSD menu (stick command: throttle middle, yaw left, pitch up → VTX) or in the Video Transmitter tab. Set it on the bench at the **lowest** power; never power the VTX without an antenna. The VTX button works as a fallback.
4. Replace the Prism V2 antenna with the **included RHCP** antenna, so the Skydroid sees both quads with the same polarisation.

## 6. Base configuration (same as the Velox)

Paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) in the CLI, then [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt). Both quads then carry identical modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms and OSD, and both start **very tame** (50 % throttle, calm rates). Once the taming dial works, paste [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt); from then on speed and feel are changed only on the radio: the Argus model's dial starts at about 55 % throttle ([radio setup, step 8](15-radio.md#step-8-argus-and-simulator-models)). If the Argus hovers noticeably higher or lower on the stick than the Velox, adjust its dial range on the radio, not Betaflight.

## 7. Failsafe and GPS Rescue

- Failsafe stage 2: **GPS Rescue** (set by the base configuration).
- Outside: wait for a fix (the review needed about 2.5 minutes), check the home arrow.
- Hover throttle for the rescue from the first hover log.
- Test like on the Velox: armed without props, radio off → GPS Rescue / failsafe in the OSD.

## 8. Battery and current sensor

- Warning 3.5 V per cell, minimum 3.3 V.
- Current sensor: the review unit needed a different scale (400 → 250). Calibrate it the same way as the Velox: fly, recharge, compare ([flight math](24-flight-math.md#7-current-sensor-calibration)).

## 9. OSD and blackbox

- OSD: the [layout v2](../config/shared/osd-layout.txt) positions work on any analog FC; paste it and check the preview.

![OSD layout v2 preview](images/osd-preview.png)

- Blackbox: record, download and evaluate like on the Velox ([blackbox](05-velox-betaflight.md#blackbox-record-download-evaluate)). Only 16 MB: Keep the default rate (1/4, 2 kHz) so a few packs fit; download after every session.

---

<sub>← [Argus 5in: wiring](10-argus-wiring.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: first flight and taming dial](12-argus-first-flight.md) →</sub>
