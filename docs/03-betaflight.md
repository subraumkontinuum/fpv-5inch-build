# Betaflight configuration

Firmware: Betaflight 4.5.1 (target TMOTORVELOXF7SE). Configurator: Betaflight App 2026.6 (desktop or app.betaflight.com in Chrome/Edge).

The setup is tuned for a beginner: always Angle, 50 % throttle, 30° tilt, no Airmode. The throttle limit is moving from Betaflight to the radio ([way B](11-tuning-betaflight-vs-radio.md)); everything else on this page stays in Betaflight. Why, the exact values and how to raise them step by step: [Taming the beast](07-taming-the-beast.md). The full CLI backup is in [config/betaflight-4.5.1-diff.txt](../config/betaflight-4.5.1-diff.txt).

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
5. On Betaflight 4.5.1 the compass only adds a heading. It becomes useful with Position Hold in newer firmware (see the [roadmap](14-roadmap.md)).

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
| Throttle limit | scale, **50 %** (OFF once the radio stages are active) |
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
| Current scale | 200 (reads about 2.6× too low; first estimate 530, see [flight math](17-flight-math.md#7-current-sensor-calibration)) |

## OSD

Font uploaded. Elements: RSSI dBm, link quality, average cell voltage, mAh drawn, timer 2, GPS satellites, home direction, home distance, flight mode, warnings, crosshairs. Elements sit at the edges; the center stays clear.

## Video transmitter

VTX table with 5 bands (A, B, E, F, R) and one power level (25 mW). Set to R4 = 5769 MHz. Because SmartAudio does not respond, this does not reach the VTX. Channel and power are set with the button on the VTX.

## DShot beacon

No buzzer fitted. Beacon tone 1, **RX_LOST** and **RX_SET** on: the motors beep on signal loss and via the beeper switch (SC down).

## Operating rules

- The FC reboots after every save. If only the red LED is lit afterwards, unplug everything and wait.
- Over Bluetooth, only change single values in the GUI. **Never save when fields are empty or show 0.**
- CLI, backups, blackbox download and flashing over USB only.

---

<sub>← [Wiring](02-wiring.md) · [Overview](../README.md#how-this-repo-is-organised) · [RadioMaster Pocket: complete setup](04-radio.md) →</sub>
