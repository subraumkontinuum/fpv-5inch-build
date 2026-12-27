# Signal flow

How a stick movement becomes motor speed, and how the picture gets back to your eyes. Values come from the Velox's blackbox header and configuration; the Argus works the same way with its own parts.

## Overview

![All hardware and software, from the motors to the script and the screen](images/full-system.png)

*Everything in one picture: PC tools, the Pocket with EdgeTX and the [manoeuvre script](31-scripted-manoeuvres.md), the quad from receiver to motors, and the analog video path. Source: [`site-tools/diagrams/full_system.py`](../site-tools/diagrams/full_system.py).*

![System overview](images/system-overview.png)

*Coral = control, teal = video, purple = sensors and data, amber = power, gray = flight controller; dashed = telemetry and blackbox logs. Vector version: [system-overview.svg](images/system-overview.svg).*

The same flow with protocols:

```mermaid
flowchart LR
  subgraph Ground
    S[Sticks and switches] --> E[EdgeTX mixer<br/>Pocket]
    E --> TX[ELRS TX module<br/>2.4 GHz]
    VRX[Skydroid UVC<br/>5.8 GHz receiver] --> SCR[Phone / PC / Meta Quest]
  end
  subgraph Quad
    RX[RP3 receiver] -->|CRSF, UART| FC[Velox F7 SE<br/>Betaflight]
    GYRO[ICM-42688-P gyro<br/>8 kHz] --> FC
    BARO[DPS310 baro] -->|I2C| FC
    GPS[M100 GPS] -->|UART| FC
    MAG[QMC5883 compass] -->|I2C| FC
    FC -->|DShot600| ESC[V70A 4in1 ESC]
    ESC -->|bidirectional DShot: RPM| FC
    ESC --> M[4 × F60 Pro IV]
    CAM[L2 camera] -->|analog video| FC
    FC -->|video + OSD| VTX[Unify Pro32<br/>5.8 GHz]
    FC -->|SmartAudio| VTX
  end
  TX -.->|250 Hz, RC packets| RX
  RX -.->|telemetry: battery, GPS, LQ| TX
  VTX -.->|R4, 5769 MHz, 25 mW| VRX
```

## Control path, step by step

| # | Step | What happens | Time per step |
|---|---|---|---|
| 1 | Sticks | gimbals are read by the radio | about 1 ms |
| 2 | EdgeTX mixer | inputs (weight, expo), mixes, taming dial (GV1/GV2) applied | a few ms |
| 3 | ELRS link | one packet every 4 ms at 250 Hz | up to 4 ms |
| 4 | Receiver → FC | CRSF frame over UART at 420 kbaud | under 1 ms |
| 5 | RC smoothing | Betaflight smooths the 250 Hz steps for the 8 kHz loop | a few ms (cutoff ≈ 130 Hz) |
| 6 | Rates | stick position → desired rotation (Angle: desired tilt) | – |
| 7 | PID loop | compares desired vs. gyro, every 125 µs (8 kHz) | 0.125 ms |
| 8 | Mixer | turns roll/pitch/yaw/throttle into four motor values | – |
| 9 | DShot600 | digital command to the ESC | about 0.03 ms |
| 10 | ESC + motor | motor changes speed; mass of motor and prop dominates | 10–30 ms |

The electronics together take well under 10 ms. The **mechanical response of motor and prop** is the slowest part. That is why the PID tune and the filters matter more than the last millisecond of radio latency.

## Feedback loops inside the quad

| Loop | Source | Used for |
|---|---|---|
| Gyro → PID | ICM-42688-P, 8 kHz | stabilisation in every mode |
| Accelerometer | in the gyro chip | levelling in Angle mode |
| Bidirectional DShot → RPM filter | ESC reports motor RPM | removes motor noise from the gyro signal, exactly at the motor frequency |
| Dynamic notch | gyro spectrum, 100–600 Hz, 3 notches | removes frame resonances |
| Barometer | DPS310 | Altitude Hold |
| GPS + compass | M100-5883 | GPS Rescue, Position Hold, home arrow in the OSD |

## Telemetry back to the radio

ELRS sends data back between the RC packets: battery voltage, link quality (LQ), RSSI, GPS position and flight mode. The Pocket can speak warnings ("battery low", "telemetry lost") and stores the last GPS position. That position is how you find a crashed quad.

## Video path

| # | Step | Note |
|---|---|---|
| 1 | L2 camera | analog PAL/NTSC signal |
| 2 | FC OSD chip | overlays voltage, timer, satellites, warnings |
| 3 | Unify Pro32 VTX | transmits on R4 (5769 MHz), 25 mW |
| 4 | Skydroid UVC receiver | turns the analog signal into a USB webcam stream |
| 5 | Screen | phone, PC or Meta Quest (see [mixed reality](18-mixed-reality-quest.md)) |

Analog transmission itself has almost no delay. The USB digitising in the Skydroid adds at least one video frame (around 20–40 ms) plus the delay of the screen app. Goggles with a built-in analog receiver are faster.

## What to take from this

- **Taming on the radio (step 2)** changes the command before it leaves the radio. Betaflight never sees the full stick range. That is why both quads can share one radio with different dial ranges.
- **Rates and PIDs (steps 6–8)** live on the FC. They decide how the quad reacts.
- **Filters** protect the PID loop from noise. Without bidirectional DShot no RPM filter, and the motors get hot.
- **Failsafe**: if step 3 is lost, the FC triggers GPS Rescue after the failsafe delay.

---

<sub>← [Why these parts](22-why-these-parts.md) · [Overview](../README.md#how-this-repo-is-organised) · [Flight math](24-flight-math.md) →</sub>
