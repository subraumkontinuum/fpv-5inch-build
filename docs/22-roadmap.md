# Roadmap and open items

None of these block flying. Ordered by priority.

## 1 · Now: safety and calibration

- [ ] Check or set VTX power to 25 mW with the button on the VTX
- [ ] Always start with a **fully charged** pack and land at ≈ 3.5 V per cell
- [ ] Calibrate the current sensor: fly a pack, recharge it, compare the charger's mAh with the OSD; first estimate `ibata_scale = 530` ([flight math](20-flight-math.md#7-current-sensor-calibration))
- [ ] Test GPS Rescue at 20–30 m (hover throttle `gps_rescue_throttle_hover = 1190`), then `set gps_rescue_allow_arming_without_fix = OFF`
- [ ] Enable Galileo on the GPS tab; enable, calibrate and check the compass
- [ ] Blackbox at 4 kHz with raw gyro: `blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED` ([noise and filters](21-noise-and-filters.md))
- [ ] Fix SmartAudio: SmartAudio wire from the TBS pinout onto T2 ([step by step](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc))
- [ ] Check the Skydroid antenna polarisation; use RHCP to match the VTX antenna
- [ ] RP3 antennas at 90° to each other, away from the carbon frame
- [ ] Paste OSD layout v2 ([`config/osd-layout.txt`](../config/osd-layout.txt)), tick the post-flight statistics
- [ ] Fresh backup over USB: `diff all` → replace `config/betaflight-4.5.1-diff.txt`
- [ ] Watch that the FC always boots cleanly after the GND fix; otherwise warranty claim with FPV24

## 2 · Radio: two quads, five stages

- [ ] Upload `MODELS/*.yml` and `RADIO/radio.yml`; check which buttons are free and whether the Pocket has a pot
- [ ] Set up the Pocket and both models with five stages each ([step-by-step guide](10-radio.md))
- [ ] Betaflight: throttle limit OFF, `thr_mid = 19` ([migration](12-tuning-betaflight-vs-radio.md#moving-from-the-current-setup-betaflight-limits-to-way-b))
- [ ] Switch warning, armed/disarmed callout, timer and alarms in every model ([radio](10-radio.md#step-6-telemetry-alarms-and-callouts))
- [ ] Export the finished models into [`config/edgetx/`](../config/edgetx/)

## 3 · Argus 5in

- [ ] Build the Argus again by hand as a kit from its own parts ([plan](09-argus-5in.md#plan-build-it-yourself-as-a-kit)); ask LBA / DMFV whether it then counts as privately built (A3)

- [ ] Set up the Axisflying Manta5 SE V2 DC: VTX to 25 mW, RHCP antenna, bind, Betaflight check, own `thr_mid` from its first blackbox log ([setup guide](09-argus-5in.md))

## 4 · Firmware and new modes

- [ ] Update to Betaflight 2026.12 with Altitude Hold and Position Hold ([guide](17-firmware-update.md), [setup file](../config/betaflight-2026.12-setup.txt))

## 5 · Flying skills

- [ ] Raise the stages one by one, `angle_limit` alongside ([plan](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step))
- [ ] Practise Acro in the simulator, then Airmode back on
- [ ] Maybe a tiny whoop (e.g. BetaFPV Meteor75 Pro, ELRS, analog) for indoor practice
- [ ] Simulator in the Quest 2: DVR Simulator (Pocket over USB-C OTG, data cable needed) or a PC simulator streamed via Air Link / Virtual Desktop
- [ ] Later in Acro: gyro filter slider to 1.2 ([noise and filters](21-noise-and-filters.md))

## 6 · Extras

- [ ] Meta Quest 2: measure latency and range, first hover in the headset with a spotter ([plan, phases 2–4](14-mixed-reality-quest.md#test-plan-step-by-step))
- [ ] Print a receiver mount for the Quest head strap
- [ ] Second 5.8 GHz UVC receiver for the laptop: object detection while flying with the Quest ([setup](14-mixed-reality-quest.md#object-detection-while-flying-with-the-quest))
- [ ] Full-throttle punch with blackbox on, to measure the real top speed and thrust ([flight math](20-flight-math.md))
- [ ] Photos of the finished quad and a flight video for this README
- [ ] Check prop version (MCK V2 = 3.6" pitch); weigh the battery alone
- [ ] Save about 10 g: shorter wires, no heat sink on the DP VTX

## 7 · Software tools (ideas)

- [ ] EdgeTX model generator: both models with five stages from a small config file, instead of clicking
- [ ] Blackbox page in the browser: drop a log, get hover point, sag, current, noise spectrum and warnings
- [ ] Flight map from the blackbox GPS track, coloured by altitude or speed
- [ ] Betaflight config checker: paste `diff all`, get warnings (throttle limit, `thr_mid`, UARTs, failsafe)
- [ ] Latency meter: millisecond counter on the PC, filmed by the quad camera, read back from the Skydroid
- [ ] Battery and flight log: cycles, flight time, end voltage, internal resistance per pack
- [ ] Object detection with GPS position per detection

## Done

- [x] Build, wiring, Betaflight setup (2026-12-22)
- [x] First flights and taming (2026-12-24)
- [x] Skydroid feed in the Meta Quest 2 with the HDMI Link app (2026-12-26)
- [x] Object detection on the video feed: [fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection)
- [x] Radio concept for two quads, deep-dive docs, weight and flight math (2026-12-26)

---

<sub>← [Gyro noise and filters](21-noise-and-filters.md) · [Overview](../README.md#how-this-repo-is-organised) · [Manuals and datasheets](23-manuals.md) →</sub>
