# Velox 5in: Betaflight configuration

Firmware: Betaflight 4.5.1 (target TMOTORVELOXF7SE). Configurator: Betaflight App 2026.6 (desktop or app.betaflight.com in Chrome/Edge).

The setup is tuned for a beginner: always Angle, 30° tilt, no Airmode. Since 2026-12-27 the throttle and stick taming is on the radio's taming dial ([way C](16-tuning-betaflight-vs-radio.md)); everything else on this page stays in Betaflight. Why, the exact values and how to raise them step by step: [Taming the beast](06-velox-taming-the-beast.md). The full CLI backup is in [config/velox-5in/betaflight-4.5.1-diff.txt](../config/velox-5in/betaflight-4.5.1-diff.txt).

## Ports

| UART | Configuration/MSP | Serial RX | Sensor | Peripheral |
|---|---|---|---|---|
| USB VCP | on | | | |
| UART1 | on | | | |
| UART2 | | | | VTX (TBS SmartAudio) |
| UART3 | | on | | |
| UART5 | | | GPS 57600 | |
| UART6 | on (Bluetooth) | | | |

## Configuration

- Receiver: serial, CRSF
- ESC protocol: DShot600, bidirectional DShot on, 14 motor poles
- Motor direction reversed (props-out)
- Features on: GPS, telemetry, OSD, LED strip, channel forwarding, servo tilt
- **Airmode off**
- Gyro alignment CW 180°, accelerometer calibrated

## Sensors

| Sensor | Status |
|---|---|
| Gyro/accelerometer ICM-42688-P | on |
| Barometer DPS310 | on |
| Magnetometer (compass in the GPS) | connected; see below to enable |

### Enabling the compass

1. **Sensors** tab → turn on **Magnetometer** → save (reboots).
2. Check on the Setup tab that "MAG" is detected.
3. **Calibrate:** Setup → "Calibrate magnetometer", then rotate the quad in every direction for 30 seconds (away from metal and battery leads).
4. **Check alignment:** point the quad north; the heading on the Setup tab should read about 0°. Otherwise adjust the magnetometer alignment.
5. On Betaflight 4.5.1 the compass only adds a heading. It becomes useful with Position Hold in newer firmware (see the [roadmap](26-roadmap.md)).

A badly calibrated compass can disturb GPS Rescue. If in doubt, leave it off.

## Modes

| Mode | Channel | Range | Pocket switch |
|---|---|---|---|
| ARM | AUX1 | 1575–2100 | SA |
| ANGLE | AUX2 | 900–2100 (always on) | SB |
| GPS RESCUE | AUX4 | 1625–2100 | SD |
| FLIP OVER AFTER CRASH | AUX3 | 1300–1700 | SC middle |
| BEEPER | AUX3 | 1825–2100 | SC down |

HORIZON is removed. **SC must be up before takeoff**, otherwise turtle mode is active.

## Failsafe and GPS Rescue

| Setting | Value |
|---|---|
| Stage 2 procedure | GPS Rescue |
| Failsafe switch action | Stage 1 |
| Altitude mode | max altitude, initial climb 10 m |
| Minimum satellites | 8 |
| Arm without GPS fix | **on** (turn off after testing Rescue) |
| Rescue hover throttle | 1275 (log suggests 1190) |

## Rates and throttle (rate profile 1)

| Setting | Value |
|---|---|
| Rates type | Actual |
| Center sensitivity roll / pitch / yaw | 40 / 40 / 70 |
| Max rate | 670 °/s |
| Expo | 0 |
| Throttle limit | scale, **50 %** (OFF once the radio's taming dial is active) |
| Throttle mid | **0.37** (matched to hover point) |
| Throttle expo | **0.5** |

## PID profile 1

- PIDs and filters at defaults, all sliders 1.00
- Angle limit: **30°**
- Angle strength: 50

## Battery and current

| Setting | Value |
|---|---|
| Cell voltage min / max / warning | 3.3 / 4.3 / 3.5 V |
| Capacity | 1300 mAh |
| OSD capacity alarm | 1000 mAh |
| Voltage scale | 110 |
| Current scale | **94** since 2026-12-27 (was 200 and read about half; calibrated with the charger, see [flight math](24-flight-math.md#7-current-sensor-calibration)) |

## Blackbox: record, download, evaluate

Same on both quads (Velox 128 MB flash, Argus 16 MB). Log rate 1/4 (2 kHz), set by the [base configuration](../config/shared/base-both-quads.txt).

1. **Before the session:** battery on, USB. For a test flight paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) in the CLI first (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, `save`): 4 kHz with the raw gyro, for the [noise analysis](25-noise-and-filters.md). Then Blackbox tab → **Erase flash**, so the flash holds only the new flights.
2. **Fly.** Each arm–disarm becomes its own log inside the file.
3. **Download:** battery on, USB, Blackbox tab → **Activate Mass Storage Device**. The FC shows up as a USB drive; copy the `.BBL` file(s) to the PC, then eject the drive (the FC reboots). Fallback if the drive does not appear: **Save flash to file** (slower).
4. **Quick summary:** `python tools/bbl_summary.py LOG00001.BBL` gives hover throttle, voltages and current (needs `blackbox_decode`, see the tool's header). After [tuning manoeuvres](31-scripted-manoeuvres.md): `python tools/tuning_report.py LOG00001.BBL` for step response, frequency response and hints.
5. **Look at it:** open the file in the [Betaflight Blackbox Explorer](https://blackbox.betaflight.com/) (in the browser), or send it for evaluation together with start voltage, landing voltage and the mAh the charger put back.
6. **Erase flash** again once the file is safe on the PC.

## OSD

Font uploaded. Layout v2 (2026-12-26), ready to paste: [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt).

![OSD layout v2 preview](images/osd-preview.png)

```
|                              |
| LQ100        S12      3.92V  |
| 420mA                ^ 45m   |
| A12m                  32kh   |
|                              |
|                              |
|            -+-               |
|                              |
|                              |
| T38%                         |
| ANGL                  02:14  |
|         LAND NOW             |
|                              |
```

| Where | Element | Why |
|---|---|---|
| top row | link quality, GPS satellites, cell voltage | "is everything still fine?" at one glance |
| left | mAh, altitude, throttle | throttle doubles as **dial indicator**: with the radio scaling it tops out at the dial's value (50 % fully left) |
| right | home arrow and distance, speed, armed time | the way back and the clock |
| bottom | flight mode, warnings | |
| centre | crosshair only | free view |

Changes from layout v1: RSSI dBm hidden (duplicates link quality); altitude, GPS speed and throttle added; one character margin on every side, because the HDMI Link window in the Quest and some screens crop the edges.

**Alarms:** 3.5 V per cell warning, 3.3 V critical, link quality below 70, altitude above 100 m, distance above 300 m, armed time 4 min. The mAh value and the 1000 mAh alarm are meaningful only after the [current calibration](24-flight-math.md#7-current-sensor-calibration).

**Post-flight statistics** (OSD tab → Statistics, tick): minimum battery, maximum current, used mAh, maximum speed, maximum altitude, maximum distance, armed time, minimum link quality.

The layout uses rows 0–12 (NTSC height). With a PAL camera there are three more rows; the bottom elements then sit a little higher than the edge, which is fine.

## Video transmitter

VTX table with 5 bands (A, B, E, F, R) and one power level (25 mW). Set to R4 = 5769 MHz. Because SmartAudio does not respond, this does not reach the VTX. Channel and power are set with the button on the VTX.

## DShot beacon

No buzzer fitted. Beacon tone 1, **RX_LOST** and **RX_SET** on: the motors beep on signal loss and via the beeper switch (SC down). A JHE42B finder buzzer with its own battery is ready to fit ([wiring and settings](04-velox-wiring.md#buzzer-jhe42b-finder-lost-model-beeper)).

## Operating rules

- The FC reboots after every save. If only the red LED is lit afterwards, unplug everything and wait.
- Over Bluetooth, only change single values in the GUI. **Never save when fields are empty or show 0.**
- CLI, backups, blackbox download and flashing over USB only.

---

<sub>← [Velox 5in: wiring](04-velox-wiring.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox 5in: taming the beast](06-velox-taming-the-beast.md) →</sub>
