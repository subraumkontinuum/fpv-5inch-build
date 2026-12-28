# Velox 5in: troubleshooting and findings

Most problems came from settings or a poor ground connection, not from faulty hardware.

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| USB drops, red LED only, Code 43 | FC stuck in bootloader after reboot; likely loose GND, possibly BOOT button pressed | Re-soldered GND; keep wires off the BOOT button; wait after reboot, battery first |
| Firmware flash fails | DFU device not recognised (Code 43) | Stayed on 4.5.1; test DFU detection before trying again |
| Zadig warning | driver replaced on the wrong device | Only "STM32 BOOTLOADER" (0483:DF11) gets WinUSB, never the normal COM port (0483:5740) |
| RXLOSS, no channels | receiver not bound or bound wrong | Reset RP3 via WiFi and rebound |
| Half-loaded tabs over Bluetooth | unstable BLE link | Do not save, reconnect; important changes over USB |
| Grey "UUUU" image | camera unpowered, OSD font missing | Camera bridge to 5V, font uploaded |
| GPS icon red, 0 satellites | tested indoors | 7–9 satellites outdoors; wiring is correct |
| Motors rev up without props | control loop (I-term, Airmode) with no load | Normal; test briefly on the ground, then disarm |
| Quad far too aggressive | partly flown in Acro (SB fully up), full power | Angle always on, throttle 50 %, angle 30°, center 40 ([details](06-velox-taming-the-beast.md)) |
| Bounces on landing | Airmode keeps regulating on the ground | Airmode off, disarm right after touchdown |
| Odd transition hover/descend | hover at ~37 % stick, curve center at 50 % | Throttle mid 0.37 |
| SmartAudio "Device ready: off" | green wire on T2 probably wrong | VTX set by button for now; fix: [step by step](#fixing-smartaudio-vtx-control-from-the-fc) |
| Drift while hovering | no position hold; indoor recirculation | Fly outdoors; calibrate accelerometer on a level surface |
| Does not lift off, motors drift far apart, roll I-term climbs in a straight line | props on the wrong motors (2026-12-27) | Disarm, check props against motor direction ([below](#checking-prop-direction)) |
| Arming callout, but motors do not spin | Betaflight refused to arm; the radio speaks on SA regardless | Look at the reason: Setup tab "Arming disable flags", or `FM` = `!ERR` in the radio telemetry; refused arms leave no blackbox log |
| mAh counter far too low | current scale 200 not matched to the V70A | Fixed 2026-12-27: `ibata_scale = 94` ([calibration](24-flight-math.md#7-current-sensor-calibration)) |
| Ground station page: "Failed to open serial port" | COM port held by another program, or the browser (Opera) | Use Edge or Chrome; close Betaflight App, Companion, slicers, Arduino IDE (also in the tray); replug. Still busy: find the program holding it ([connection problems](30-ground-station.md#connection-problems)) |

## Blackbox logs from 2026-12-24

Before/after comparison as a chart: see [Taming the beast](06-velox-taming-the-beast.md).

**First flights (old settings):** four flights partly or fully in Acro, current peaks up to 139 A logged (sensor not yet calibrated then), voltage sag to 3.1 V per cell.

**Second session (beginner settings):** 6.7 minutes continuously in Angle.

| Measurement | Result |
|---|---|
| Hover stick | 1365–1390 (~37 %) |
| Motor output at hover | ~19 % |
| Battery at start | 23.0 V = 3.83 V/cell (storage charge, about half full) |
| Battery at end | down to 17.5 V under load (2.9 V/cell, too low) |
| GPS | 7–9 satellites |
| Vibration | unremarkable |
| mAh counter | 246 mAh logged for ≈ 650 mAh used: current sensor read far too low (calibrated on 2026-12-27) |

Analysed with [tools/bbl_summary.py](../tools/bbl_summary.py).

## Fixing SmartAudio (VTX control from the FC)

**Status:** not working ("Device ready: off"). Channel and power are set with the VTX button, so flying is not affected. With SmartAudio working, the VTX channel and power can be changed from the OSD menu or the Betaflight app, and the VTX can start in pit mode on the bench.

**Most likely cause:** the wrong VTX wire is on T2. The Unify Pro32 DP has a 7-pin JST-GH harness; the pinout is a drawing in the [TBS manual](https://team-blacksheep.com/media/files/tbs-unify-pro32-manual.pdf), not printed on the cable. The green wire was assumed to be SmartAudio; the white wire is the other candidate.

**Step by step** (props off, battery for power, USB for the app):

1. **Find the SmartAudio pin in the manual.** Open the pinout drawing of the *PRO32 HV / DP* and note which harness position is SmartAudio. Follow that position to the wire colour on your harness.
2. **Only one wire on T2.** Desolder the current green wire from T2 and insulate it. Solder the SmartAudio wire (per step 1) to **T2** (UART2 TX). SmartAudio is a one-wire, half-duplex line: TX pad only, nothing on R2.
3. **Never connect the 5 V output** of the VTX harness to anything but the camera, and never two outputs to one pad.
4. **Betaflight Ports tab:** UART2 → Peripherals = **VTX (TBS SmartAudio)**, nothing else on UART2. Save.
5. **VTX table:** must be loaded (Video Transmitter tab, bands A, B, E, F, R; power level 25 mW). Already done on this quad.
6. **Power cycle with battery** (USB alone does not power the VTX). Wait 10 s, then open the **Video Transmitter** tab: *Device ready: yes* means it works.
7. **Test:** set R4 / 25 mW in the tab, save, check on the Skydroid that the picture stays on 5769 MHz.
8. **Still "off":** swap to the other candidate wire (only one on T2 at a time), repeat 4–7. If neither works, check the T2 joint with a multimeter (continuity from the pad to the VTX connector pin).
9. **Last resort:** keep using the button menu (hold 3 s for the menu; red LED = item: 1 channel, 2 band, 3 power; blue LED = value).

Do not change the VTX power above 25 mW; that is the legal limit in Germany.

## Checking prop direction

Props-out: front right and rear left spin clockwise ("R" props), front left and rear right counter-clockwise. **Blow test:** push a pen through the hub, label up, blow from above; the prop turns in its working direction.

---

<sub>← [Velox 5in: taming the beast](06-velox-taming-the-beast.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox 5in: lessons learned](08-velox-lessons-learned.md) →</sub>
