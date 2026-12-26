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
| **Flashing can fail on Windows drivers** | DFU device not recognised (Code 43); stayed on 4.5.1 | Fix drivers with ImpulseRC Driver Fixer or Zadig, use the BOOT button ([firmware update](17-firmware-update.md)) |
| **GPS needs the sky** | No fix indoors; 7–9 satellites outside | Test GPS outside; allow arming without fix only while testing |

## Flying

| Lesson | What happened | Do this |
|---|---|---|
| **A 6S 5" is not a trainer** | First start with default rates and full power: brutal acceleration, flips, partly in Acro | Start tamed: Angle always on, 50 % throttle, 30° tilt ([taming the beast](06-velox-taming-the-beast.md)) |
| **Airmode makes it hop on landing** | The quad bounced instead of settling | Airmode off until Acro is learned |
| **Set `thr_mid` to the real hover point** | The switch from hover to descent felt odd | Read the hover stick from a blackbox log (`tools/bbl_summary.py`) and set `thr_mid` to it (37 here) |
| **Land at 3.5 V per cell** | The first session flew a pack down to 2.9 V per cell | Flight timer on the radio (3:30) and a voltage alarm |
| **Don't trust an uncalibrated current sensor** | The log showed 246 mAh for a flight that took the pack to 3.2 V per cell | Calibrate `ibata_scale`; until then judge by voltage |
| **Fly the blackbox** | One log showed hover point, Acro phases and current peaks better than any feeling | Log every session and look at it |

## Process

- **Document as you go.** This repo was written during the build, not after; every fix above is findable again.
- **One change at a time.** Change a setting, hover, compare the blackbox. Several changes at once hide the cause.
- **Practise in the simulator** with the same rates as the real quad before raising the limits.

---

<sub>← [Velox 5in: troubleshooting and findings](07-velox-troubleshooting.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: parts, kit build, wiring and setup](09-argus-5in.md) →</sub>
