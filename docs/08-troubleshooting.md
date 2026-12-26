# Troubleshooting and findings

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
| Quad far too aggressive | partly flown in Acro (SB fully up), full power | Angle always on, throttle 50 %, angle 30°, center 40 ([details](07-taming-the-beast.md)) |
| Bounces on landing | Airmode keeps regulating on the ground | Airmode off, disarm right after touchdown |
| Odd transition hover/descend | hover at ~37 % stick, curve center at 50 % | Throttle mid 0.37 |
| SmartAudio "Device ready: off" | green wire on T2 probably wrong | Not used; VTX set by button |
| Drift while hovering | no position hold; indoor recirculation | Fly outdoors; calibrate accelerometer on a level surface |

## Blackbox logs from 2026-12-24

Before/after comparison as a chart: see [Taming the beast](07-taming-the-beast.md).

**First flights (old settings):** four flights partly or fully in Acro, current peaks up to 139 A logged (sensor uncalibrated), voltage sag to 3.1 V per cell.

**Second session (beginner settings):** 6.7 minutes continuously in Angle.

| Measurement | Result |
|---|---|
| Hover stick | 1365–1390 (~37 %) |
| Motor output at hover | ~19 % |
| Battery at start | 23.0 V = 3.83 V/cell (storage charge, about half full) |
| Battery at end | down to 17.5 V under load (2.9 V/cell, too low) |
| GPS | 7–9 satellites |
| Vibration | unremarkable |
| mAh counter | 246 mAh logged for ≈ 650 mAh used: current sensor reads ≈ 2.6× too low |

Analysed with [tools/bbl_summary.py](../tools/bbl_summary.py).

## Checking prop direction

Props-out: front right and rear left spin clockwise ("R" props), front left and rear right counter-clockwise. **Blow test:** push a pen through the hub, label up, blow from above; the prop turns in its working direction.

---

<sub>← [Taming the beast: beginner settings](07-taming-the-beast.md) · [Overview](../README.md#how-this-repo-is-organised) · [Regulations (Germany/EU)](09-regulations.md) →</sub>
