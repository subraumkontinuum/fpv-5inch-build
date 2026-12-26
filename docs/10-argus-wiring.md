# Argus 5in: wiring

All peripherals connect directly to the Argus ECO F722, like on the [Velox](04-velox-wiring.md). The full schematic with connection list is in [hardware/argus-5in/wiring-diagram.html](../hardware/argus-5in/wiring-diagram.html).

![Argus system overview](images/argus-system-overview.png)

TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The plan below comes from the Betaflight target of the FC (**SPEDIXF722**, the firmware name Axisflying gives for the Argus ECO F722) and the Smurfs V2 manual. Pad names on the silkscreen can differ: check them on the board and confirm with `resource` ([Betaflight, step 2](11-argus-betaflight.md#2-read-the-fc-before-soldering)) before soldering.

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

## What the target tells us

| Item | SPEDIXF722 default |
|---|---|
| Serial RX | **UART2** (the receiver goes here) |
| UARTs | UART1, 2, 3, 4, 6 (TX + RX); UART5 RX only (ESC telemetry, not needed with bidirectional DShot) |
| I2C | I2C1: barometer and an external compass |
| Gyro / baro / blackbox | ICM-42688-P (SPI), DPS310, 16 MB flash |
| OSD | MAX7456 (analog OSD) |
| Voltage / current | ADC, current scale **200** by default (calibrate, step 8) |
| Extras | beeper, LED strip, camera control, PINIO1 (USER1 switch) |

## UART assignment (planned)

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

## Receiver RadioMaster RP3

Same receiver and wire colours as on the Velox.

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R2 |
| Green | RX | T2 |
| Red | 5V | 5V |
| Black | GND | G |

## GPS (under the GoPro mount)

Model not published; read the label. Check the wire colours against the label before soldering or plugging in.

| Signal | FC pad |
|---|---|
| GPS TX | R3 |
| GPS RX | T3 |
| VCC | 5V |
| GND | G |
| SDA (only with compass) | SDA |
| SCL (only with compass) | SCL |

## Video transmitter Axisflying Smurfs V2

Pins as marked on the VTX housing (Smurfs V2 manual).

| VTX pin | Signal | FC pad |
|---|---|---|
| DC | power, 7–36 V | 12V (or VBAT) |
| G | GND | G |
| R | IRC Tramp control | T4 |
| V | video in | VTX / VO (OSD video out) |

Antenna on before power (MMCX, push straight until it clicks). Load the Smurfs V2 VTX table in the Video Transmitter tab.

## Camera (analog, 1200 TVL)

| Signal | FC pad |
|---|---|
| VCC | 5V (check the camera's voltage range on its label) |
| GND | G |
| Video | CAM / VI |

## Power

![Frame top view: motor order and prop direction](images/frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60 in the rear mount, low-ESR capacitor at the ESC pads |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor; motor direction is set later in the ESC configurator or Betaflight |
| BEC | 5 V 3 A (receiver, GPS, camera), 12 V 2 A (VTX) |

After soldering: smoke stopper, then `resource` and `status` in the CLI, and enter the real pad names in the tables above.

---

<sub>← [Argus 5in: parts and build](09-argus-parts.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: Betaflight](11-argus-betaflight.md) →</sub>
