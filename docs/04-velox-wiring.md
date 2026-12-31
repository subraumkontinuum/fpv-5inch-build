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

## Buzzer: JHE42B finder (lost-model beeper)

**First choice: JHEMCU JHE42B Finder** (bought 2026-09-30). It has its own small battery, charges from the FC and **keeps beeping when the flight battery is gone** (ejected in a crash or unplugged): 110 dB plus a white LED, 30 s after the FC loses power. 7.4 g, 25 × 17 × 17 mm.

| Finder wire | FC pad |
|---|---|
| green | **BZ−** |
| red | **5 V** (the BZ+ pad, or any 5 V pad) |
| black | **GND** |

Check the print next to the pads on your board before soldering. In the Betaflight target of the Velox F7 SE the beeper sits on pin PC13 and is inverted, the usual layout for a BZ+/BZ− pair: the FC switches BZ− to ground.

1. Tin the pads and the wire ends (the finder comes with a 3-pin 1.0 mm lead), solder each in 1–2 s, no bridge to neighbouring pads.
2. Mount the finder at the rear with double-sided tape or a zip tie, away from the props; the button must stay reachable.
3. Plug in a battery through the smoke stopper: **red LED on = charging, off = full.** Flip **SC down**: it beeps like a normal buzzer.
4. Unplug the battery: after **30 s** it starts the alarm on its own. **Hold the button for more than 2 s** to stop it. (Expect this after every flight once it is charged; unplug, then press the button.)
5. Paste [`config/velox-5in/buzzer.txt`](../config/velox-5in/buzzer.txt) in the CLI: signal loss, low battery, arming and GPS status beep; no beeping on USB at the desk.

**Use:** quad lost with the battery still in: flip **SC down**. Battery gone: the finder beeps by itself after 30 s. After a signal loss it also beeps once failsafe has disarmed the quad.

**Spare:** the 2-wire buzzer from the Manta kit (red to BZ+, black to BZ−) works as a plain buzzer, but goes silent without the flight battery. Keep it as a replacement.

## Notes

- SCL/SDA sit right next to the **BOOT button**. Keep solder and wires off the button, or the FC boots into the bootloader (red LED only).
- Solder ground connections cleanly. A loose GND was most likely the cause of the early USB dropouts.
- Do not remove the Bluetooth module. It uses UART6 and allows configuration from a phone.

---

<sub>← [Assembling the frame: Manta 5 SE V2 DC](38-manta-assembly.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox 5in: Betaflight configuration](05-velox-betaflight.md) →</sub>
