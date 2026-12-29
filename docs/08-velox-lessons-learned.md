# Velox 5in: lessons learned

Everything that went wrong or surprised us during the build and the first flights, in one place, with the fix. Details are in the linked docs.

## Build and wiring

| Lesson | What happened | Do this |
|---|---|---|
| **Ground is everything** | USB kept disconnecting, the FC hung in the bootloader (red LED only) after reboots | Check every GND joint first; a reflowed ground fixed it ([troubleshooting](07-velox-troubleshooting.md)) |
| **Solder bridges decide the voltage** | No camera picture until the camera pads were bridged to 5V; the VTX pads are bridged to 12V | Read the FC's voltage-select pads before powering anything ([wiring](04-velox-wiring.md)) |
| **Plan every wire up front** | The compass (SDA/SCL) was forgotten at first and added later | List I2C, UART and power for every part before soldering |
| **SmartAudio is optional** | VTX control never answered on T2, but picture and OSD worked | Set channel and power with the VTX button; leave the wire for later |
| **Smoke stopper on first power-up** | – | Always use one for the first battery plug-in after soldering |

## Betaflight and radio

| Lesson | What happened | Do this |
|---|---|---|
| **Radio off = fake mode states** | The Modes tab showed turtle as active because all channels sat at 1500 | Check modes only with the radio on and bound |
| **LBT and FCC do not mix** | – | Radio and receiver must run the same ELRS regulatory domain (here LBT, EU) |
| **Check motor direction in the Motors tab** | One motor spun the wrong way at first | Props off, spin each motor, fix direction in the ESC or with `yaw_motors_reversed` for props-out |
| **Flashing can fail on Windows drivers** | DFU device not recognised (Code 43); stayed on 4.5.1 | Fix drivers with ImpulseRC Driver Fixer or Zadig, use the BOOT button ([firmware update](21-firmware-update.md)) |
| **GPS needs the sky** | No fix indoors; 7–9 satellites outside | Test GPS outside; allow arming without fix only while testing |

## Flying

| Lesson | What happened | Do this |
|---|---|---|
| **A 6S 5" is not a trainer** | First start with default rates and full power: brutal acceleration, flips, partly in Acro | Start tamed: Angle always on, 50 % throttle, 30° tilt ([taming the beast](06-velox-taming-the-beast.md)) |
| **Airmode makes it hop on landing** | The quad bounced instead of settling | Airmode off until Acro is learned |
| **Set `thr_mid` to the real hover point** | The switch from hover to descent felt odd | Read the hover stick from a blackbox log (`tools/bbl_summary.py`) and set `thr_mid` to it (37 here) |
| **Land at 3.5 V per cell** | The first session flew a pack down to 2.9 V per cell | Flight timer on the radio (3:30) and a voltage alarm |
| **Calibrate the current sensor with the charger** | The log showed 246 mAh for a flight that took the pack to 3.2 V per cell; on 2026-12-27 it counted 343 mAh where the charger put back 734 | `ibata_scale` = old × logged / charged (200 → 94); a larger scale means a smaller current |
| **Voltage under load looks emptier than the pack is** | 3.60 V per cell in hover after 8.5 min, but only 56 % of the pack used | Two-stage warning on the radio; with a calibrated sensor land by mAh (≈ 1000) |
| **Check the props before every first flight** | Props on the wrong motors: the quad would not lift, motors drifted apart, the I-term ramped | Prop direction check on the preflight list; the log shows the signature |
| **The radio callout is not "armed"** | Arming was sometimes refused while the radio still spoke the dial value | Armed = motors spin at idle; otherwise read the arming flags |
| **An EdgeTX logical switch "duration" is a minimum on-time, not a limit** | The manoeuvre gate had duration 25 s meant as a cap; it held the switch on, the mixes replaced the sticks, and roll/pitch/yaw were dead after a manoeuvre (found in the simulator) | Manoeuvre values are now added to the sticks, the gate has no duration, and a test checks every model |
| **Weigh everything once** | 470 g + 206 g battery = 676 g, matched the scale | Real weights make the flight math trustworthy |
| **Fly the blackbox** | One log showed hover point, Acro phases and current peaks better than any feeling | Log every session and look at it |

## Process

- **Document as you go.** This repo was written during the build, not after; every fix above is findable again.
- **One change at a time.** Change a setting, hover, compare the blackbox. Several changes at once hide the cause.
- **Practise in the simulator** with the same rates as the real quad before raising the limits.

---

<sub>← [Velox 5in: troubleshooting and findings](07-velox-troubleshooting.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox flight log 2026-12-27: first hover test](32-velox-flight-log-2026-12-27.md) →</sub>
