# RadioMaster Pocket

The Pocket controls the quad via ExpressLRS 2.4 GHz. Radio and receiver both run **LBT firmware** (EU); LBT and FCC do not bind to each other.

One model per quad with an identical switch layout, binding across models and taming from the radio: [Radio model profiles](10-radio-profiles.md).

## Switches

| Switch | Channel | Position → function |
|---|---|---|
| SA (2-pos) | AUX1 | down = armed |
| SB (3-pos) | AUX2 | every position = Angle |
| SC (3-pos) | AUX3 | up = nothing · middle = turtle · down = beeper |
| SD (2-pos) | AUX4 | down = GPS Rescue |

## ELRS

| Setting | Value |
|---|---|
| Receiver firmware | LBT 3.3.1 |
| Protocol | CRSF, 420000 baud |
| Packet rate | 250 Hz |
| Binding | classic bind mode |
| Reset the RP3 | via its WiFi menu (radio → ELRS Lua → WiFi) |

## Recommended settings

- [ ] **Switch warning:** MDL → Setup → Switch Warning: SA up, SC up
- [ ] **Armed/disarmed callout:** MDL → Special Functions: SA down → Play Track "armed", SA up → "disarmed"
- [ ] **Flight timer:** Timer 1, mode THs, countdown 3:30
- [ ] **Battery alarm via telemetry:** Telemetry → Discover new; logical switch L01 `a<x`, RxBt, 21.0 V, duration 2 s → special function Play Value RxBt every 10 s
- [ ] **Link warning:** logical switch RQly < 70 → sound
- [ ] **TX power:** ELRS Lua → TX Power Dynamic, max 100 mW
- [ ] **Calibrate sticks:** SYS → Hardware → Calibration
- [ ] **Back up the model:** SD card or EdgeTX Companion

Rates and expo live in Betaflight. The radio only adds the taming stages (throttle scale and stick travel), see [radio profiles](10-radio-profiles.md). Never limit the same thing in both places.

## Simulator (Liftoff, Uncrashed, Tryp)

1. Turn the Pocket **on first**, then plug in USB-C. With the radio off it only starts charging.
2. Choose "USB Joystick (HID)". If no prompt appears: SYS → Hardware → USB Mode = Ask.
3. In the simulator, select the radio as controller, calibrate, assign axes (throttle, yaw, pitch, roll) and invert if needed.
4. Bind arm to SA.
5. Practise Angle first, later Acro with the same rates as in Betaflight (Actual, center 40, max 670).

---

<sub>← [Betaflight configuration](03-betaflight.md) · [Overview](../README.md#how-this-repo-is-organised) · [Video and ground station](05-video.md) →</sub>
