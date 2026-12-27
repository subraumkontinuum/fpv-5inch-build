# Firmware update to Betaflight 2026.12

The update from 4.5.1 to **2026.12.2** (released 2026-12-10) adds **Altitude Hold** and **Position Hold**: let go of the sticks and the quad holds its height and position to about 1 m. All the hardware is already on board.

| Part | State |
|---|---|
| Barometer | on the Velox F7 SE |
| GPS | HGLRC M100, working (7–9 satellites) |
| Compass | QMC5883, soldered, not yet enabled |
| Firmware | 4.5.1 → **2026.12.2** |

New in 2026.12 compared with 2025.12: a Kalman-filter position and altitude estimate (GPS, baro, accelerometer), heading hold in Position Hold, and a faster GPS Rescue ([release notes](https://betaflight.com/docs/wiki/release/Betaflight-2026-12-Release-Notes)).

**Risks**

- **Flashing:** the last attempt failed in DFU (Code 43). A stuck board can always be recovered with the BOOT button (see Recovery).
- **No 1:1 restore:** the old `diff all` does not fit the new firmware. The configuration is rebuilt with [config/velox-5in/betaflight-2026.12-setup.txt](../config/velox-5in/betaflight-2026.12-setup.txt).
- **New serial settings:** since 2026.12 each function has its own port setting (`rx_uart`, `gps_uart` …) instead of the old `serial` lines.

Time: about 1 hour at the desk, then test flights on an open field.

## Preparation

- [ ] **Props off**, all four, for the whole session.
- [ ] **Backup:** connect, CLI, `diff all`, **Save to File**.
- [ ] **Chrome or Edge** with [app.betaflight.com](https://app.betaflight.com).
- [ ] **Good USB-C data cable**, directly to the PC (no hub), plus a spare.
- [ ] **Driver tool** in case Windows does not see the board in DFU mode: ImpulseRC Driver Fixer or Zadig.
- [ ] **Radio on**, to check receiver and switches afterwards.
- [ ] **No battery** while flashing; USB is enough.

## Flashing

1. Open the app, plug in the board, do **not** click Connect.
2. **Firmware Flasher** tab: board **TMOTORVELOXF7SE**, version **2026.12.2**, **Full chip erase** on.
3. Build options in addition to the defaults: **GPS**, **Magnetometer**, **Altitude Hold**, **Position Hold**, **LED Strip**; receiver **CRSF**, telemetry **CRSF**, VTX **SmartAudio**.
4. **Load Firmware [Online]**, wait for the build, then **Flash Firmware**.
5. The app reboots the board into DFU and flashes it. Done when it shows "Programming: SUCCESSFUL".

**If DFU does not work** ("No DFU device", unknown device, Code 43):

1. Unplug USB.
2. Hold the **BOOT button** on the board, plug in USB, release.
3. Device Manager must show **STM32 BOOTLOADER**. If it shows an error: run ImpulseRC Driver Fixer (or install **WinUSB** for "STM32 BOOTLOADER" with Zadig).
4. **Flash Firmware** again.

An aborted flash does not kill the board: the bootloader is fixed in the chip and the BOOT button always gets back in.

## Configuration after flashing

1. **Connect.** If the app offers defaults or presets: keep/cancel.
2. **Check the orientation (important):** on the **Setup** tab tilt the quad by hand; the 3D model must follow exactly. 4.5.1 used gyro alignment `CW180`; since 2025.12 there is only board alignment. If the model moves the wrong way: **Configuration** tab → Board Alignment **Yaw = 180** → Save. **Never fly with a wrong orientation**, the quad flips at once.
3. **Calibrate the accelerometer** on a level surface.
4. **Paste** [betaflight-2026.12-setup.txt](../config/velox-5in/betaflight-2026.12-setup.txt) into the CLI, Enter. The board saves and reboots.
5. **Check for `###ERROR###` lines**; those settings need a look, everything else was applied.
6. **Check the ports** with `peripherals`:

| UART | Function |
|---|---|
| UART1 | MSP (spare) |
| UART2 | VTX (SmartAudio) |
| UART3 | receiver RP3 (CRSF) |
| UART5 | GPS |
| UART6 | MSP (Bluetooth module) |

7. **Receiver tab:** all channels move correctly (AETR), sticks centred at 1500.
8. **Motors tab (props off, battery on):** spin each motor briefly; order and direction as before (props out); RPM values must show, otherwise bidirectional DShot is off.
9. **Modes tab:** SA = ARM, ANGLE always on, SC middle = turtle, SC down = beeper, SD = GPS Rescue.
10. **OSD:** element positions are reset by the update; place voltage, satellites, home arrow again and enable warnings (shows `POS HOLD FAIL`).
11. **VTX:** channel R4 (5769 MHz), 25 mW; if SmartAudio still does not answer, set it with the VTX button.

## Compass, Altitude Hold and Position Hold

**Compass**

1. **Mag** must be green in the sensor bar (`mag_hardware = AUTO` from the setup file). If grey: check SDA/SCL.
2. **Setup → Calibrate Magnetometer**, then turn and tilt the quad slowly in every direction for 30 s, away from metal, speakers and the PC.
3. **Cross-check with a phone compass:** within about 20°, also with the quad tilted 60° forward or back. A wrong compass can make the quad run away in Position Hold.

**Hover throttle:** the setup file sets `ap_hover_throttle = 1370`, the hover stick value from the blackbox log of 2026-12-24. Fine-tuned in the first test.

**Hold button:** the setup file puts **ALTHOLD and POS HOLD together on AUX5** (CH9, range 1700–2100), switched by the **SE button** on the radio. While hold is on, the dial S1 sets the height instead of the taming. Details and how to unlock it on the radio (GV3 = 1): [hold button SE](15-radio.md#hold-button-se-after-the-update-to-betaflight-202612).

**Good to know**

- The quad cannot be armed with ALTHOLD or POS HOLD on: arm, take off, then switch.
- POS HOLD needs a 3D GPS fix; wait a few minutes after plugging in.
- Position Hold switches itself off when the quad is more than 10 m from the start point.
- GPS Rescue takes priority over Position Hold.

## First test flights

Open field, little wind, spotter. First tests **line of sight**, no goggles. Fingers on disarm and SE.

1. **Normal hover (no hold):** 1–2 m, short moves. Must feel like before the update. If it shakes: land, stop, check the blackbox log.
2. **Wait for a GPS fix:** at least 8 satellites and home set.
3. **Unlock the button** (GV3 = 1), take off, hover at about 3 m, **dial to the middle**, press SE ("Position hold"):
    - drops when switched on → `ap_hover_throttle` +25
    - climbs when switched on → −25
    - repeat until switching is calm; if `ap_hover_throttle` changes a lot, also change the hold offset in `site-tools/edgetx_models.py` (offset = (hover − 1500) / 5)
4. **Let go of the right stick** at 3–5 m:
    - good: stays within about 1 m
    - **tilts, circles or runs away: press SE at once**, take over, land. Almost always the compass.
5. **Height with the dial:** a little right = climb, a little left = sink, middle = hold. Then **steering in hold:** move the right stick gently; brake before letting go.
6. **GPS Rescue** (only after 3–5 work): 30–50 m away at 20 m height, flip SD. It must climb, return and land. Take over any time with SD.

## Recovery

| Problem | Fix |
|---|---|
| Board does not connect after flashing | Hold BOOT, plug in USB, flash again |
| Windows does not see DFU (Code 43) | ImpulseRC Driver Fixer or Zadig → WinUSB for "STM32 BOOTLOADER" |
| Board hangs in the bootloader on reboot | As on 2026-12-24: check the GND connection |
| Many `###ERROR###` lines | Compare with the release notes, adjust the setup file |
| Flies worse on the new firmware | Back to 4.5: flash **4.5.5**, paste the old `diff all` |
| Position Hold runs away | press SE (hold off), recalibrate the compass, check its orientation |

---

<sub>← [Field cheat sheet](20-field-cheat-sheet.md) · [Overview](../README.md#how-this-repo-is-organised) · [Why these parts](22-why-these-parts.md) →</sub>
