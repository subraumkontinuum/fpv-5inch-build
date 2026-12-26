# Roadmap and open items

None of these block flying. The first three matter most.

## Next

- [ ] Check or set VTX power to 25 mW with the button on the VTX
- [ ] Pocket: timer (THs, 3:30), switch warning, armed/disarmed callout
- [ ] Always fully charge batteries, land at ~3.5 V/cell
- [ ] Enable Galileo on the GPS tab
- [ ] GPS Rescue hover throttle: `set gps_rescue_throttle_hover = 1190`
- [ ] Test GPS Rescue at 20–30 m, then `set gps_rescue_allow_arming_without_fix = OFF`
- [ ] Enable, calibrate and check the compass in Betaflight
- [ ] Calibrate the current sensor: compare mAh recharged (charger) with Betaflight mAh, adjust the current scale
- [ ] Optional: angle strength 65, `set dyn_idle_min_rpm = 20`
- [ ] New backup over USB: `diff all` → replace `config/betaflight-4.5.1-diff.txt`
- [ ] Watch whether the FC always boots cleanly after the GND fix; otherwise warranty claim with FPV24

## Later

- [ ] Firmware update to Betaflight 2025.12 or newer with ALTITUDE_HOLD and POSITION_HOLD
  1. Check USB stability (save and reboot several times, blue LED comes back every time)
  2. Save a `diff all`
  3. Test DFU detection: Device Manager must show "STM32 BOOTLOADER" without errors
  4. Flash with build options CRSF, GPS, OSD (analog), VTX, telemetry, magnetometer, Altitude Hold, Position Hold
  5. Reconfigure everything, calibrate the compass, set hover throttle
- [ ] More power step by step: angle 30 → 40°, throttle 50 → 60 %
- [ ] Practise Acro in the simulator, then turn Airmode back on
- [ ] Maybe a tiny whoop with an AIO camera for indoor practice
- [ ] OpenCV object detection on the video feed on a laptop
- [ ] Move taming stages to the radio (EdgeTX flight modes + GVs), Betaflight throttle limit OFF ([plan](12-tuning-betaflight-vs-radio.md))
- [ ] Export `MODELS/*.yml` into `config/edgetx/`
- [ ] Set up the second quad (Axisflying Manta5 SE V2 DC) with its own radio model
- [ ] Mixed-reality FPV with the Meta Quest 2: test HDMI Link app, then sideloaded nExt Camera ([plan](13-mixed-reality-quest.md))
- [ ] Print a receiver mount for the Quest head strap
