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

- [ ] Firmware update to Betaflight 2026.12 with Altitude Hold and Position Hold: [full guide](12-firmware-update.md), [setup file](../config/betaflight-2026.12-setup.txt)
- [ ] More power step by step: angle 30 → 40°, throttle 50 → 60 %
- [ ] Practise Acro in the simulator, then turn Airmode back on
- [ ] Maybe a tiny whoop (e.g. BetaFPV Meteor75 Pro, ELRS, analog) for indoor practice and the AR game
- [x] Object detection on the video feed on a laptop: [fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection)
- [ ] Move taming stages to the radio (EdgeTX flight modes + GVs), Betaflight throttle limit OFF ([plan](11-tuning-betaflight-vs-radio.md))
- [ ] Export `MODELS/*.yml` into `config/edgetx/`
- [ ] Set up the second quad (Axisflying Manta5 SE V2 DC) with its own radio model
- [ ] Mixed-reality FPV with the Meta Quest 2: test HDMI Link app, then sideloaded nExt Camera ([plan](13-mixed-reality-quest.md))
- [ ] Print a receiver mount for the Quest head strap
- [ ] Radio: two models (Velox 5in, Manta5 DC) with five stages each, button stepping locked while armed ([concept](11-tuning-betaflight-vs-radio.md#5-five-stages-per-model-stepped-with-a-button))


- [ ] Calibrate the current sensor (`ibata_scale`) for the V70A: charge a pack, compare charged mAh with the OSD counter, adjust; see [Why these parts](19-why-these-parts.md)
---

<sub>← [Mixed-reality FPV with a Meta Quest](13-mixed-reality-quest.md) · [Overview](../README.md#how-this-repo-is-organised) · [Manuals and datasheets](15-manuals.md) →</sub>
