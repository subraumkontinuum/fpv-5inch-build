# Velox 5in: wiring

All peripherals connect directly to the FC. TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The full schematic is in [hardware/velox-5in/wiring-diagram.html](../hardware/velox-5in/wiring-diagram.html).

![Velox wiring schematic](images/velox-wiring-schematic.png)

![Velox system overview](images/system-overview.png)

## UART assignment

| UART | Device | Pads |
|---|---|---|
| USB VCP | Configurator | USB-C |
| UART1 | MSP (spare, reserve for a USB-UART adapter) | T1 / R1 |
| UART2 | VTX SmartAudio (unused) | T2 |
| UART3 | ELRS receiver RP3 (CRSF) | T3 / R3 |
| UART5 | GPS | T5 / R5 |
| UART6 | Bluetooth module (MSP) | internal |
| I2C | compass inside the GPS | SDA / SCL |

## Wires per device

### Receiver RadioMaster RP3

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R3 |
| Green | RX | T3 |
| Red | 5V | 5V |
| Black | GND | G |

### GPS HGLRC M100-5883

| Wire | Signal | FC pad |
|---|---|---|
| Yellow | TX | R5 |
| Green | RX | T5 |
| Red | VCC | 5V |
| Black | GND | G |
| White | SDA (compass) | SDA |
| Purple | SCL (compass) | SCL |

![Compass pads](../hardware/velox-5in/images/fc-compass-pads.jpg)

### Video transmitter TBS Unify Pro32 DP

| Wire | Signal | FC pad |
|---|---|---|
| Red (2-pin plug) | VIN 7–26 V | P (bridged to 12V) |
| Black (2-pin plug) | GND | G |
| Yellow (3-pin plug) | Video | VO |
| Black (3-pin plug) | GND | G |
| Green | assumed SmartAudio | T2 (unused) |
| White | SA/CRSF RX or CRSF TX | insulated |
| Red (3-pin plug) | 5V output | insulated |

SmartAudio does not respond ("Device ready: off"). White is probably the correct wire. Channel and power are set directly on the VTX for now; the fix is described in [Troubleshooting](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc).

### Camera HGLRC L2

| Wire | Signal | FC pad (socket "CC CAM G P") |
|---|---|---|
| Red | VCC | CP |
| Black | GND | G |
| Yellow | Video | VI |

### Power

![Frame top view: motor order and prop direction](images/velox-frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60, capacitor in parallel at the ESC |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor |

## Solder bridges

![Camera and VTX pads](../hardware/velox-5in/images/fc-camera-pads.jpg)

| Bridge | Location | Setting |
|---|---|---|
| VTX voltage | left, next to T2 R2 VO G P | middle + **12V** |
| Camera voltage | bottom right, above "CC CAM G P" | middle + **5V**, not BAT |

## Optional: buzzer (lost-model beeper)

The Manta kit comes with a small buzzer and a printed bracket ([spares](29-hangar.md#spare-parts-on-the-shelf)). After a crash in tall grass it beeps you to the quad, much louder than the motor beacon.

| Buzzer wire | FC pad | Note |
|---|---|---|
| red (+) | **BZ+** | 5 V |
| black (−) | **BZ−** | the FC switches this side to ground |

Check the print next to the pads on your board before soldering. In the Betaflight target of the Velox F7 SE the beeper sits on pin PC13 and is inverted, the usual layout for a BZ+/BZ− pair. If a board only has **BZ−**, take + from any 5 V pad.

1. Tin both pads, tin the wire ends, solder each in 1–2 s; no bridge to the neighbouring pads.
2. Mount the buzzer in the printed bracket at the rear, away from the props.
3. Test with the battery through the smoke stopper (the buzzer may stay quiet on USB power alone): flip **SC down** (beeper switch), it beeps.
4. Paste [`config/velox-5in/buzzer.txt`](../config/velox-5in/buzzer.txt) in the CLI: signal loss, low battery, arming, GPS status beep; no beeping on USB at the desk.

**Use:** quad lost, battery still in: flip **SC down**, walk towards the sound. After a signal loss it beeps by itself once failsafe has disarmed it. **Limit:** it gets its power from the flight battery. If the pack flies off in the crash, it stays silent; only a self-powered finder (with its own small cell) helps then.

## Notes

- SCL/SDA sit right next to the **BOOT button**. Keep solder and wires off the button, or the FC boots into the bootloader (red LED only).
- Solder ground connections cleanly. A loose GND was most likely the cause of the early USB dropouts.
- Do not remove the Bluetooth module. It uses UART6 and allows configuration from a phone.

---

<sub>← [Velox 5in: parts](03-velox-parts.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox 5in: Betaflight configuration](05-velox-betaflight.md) →</sub>
