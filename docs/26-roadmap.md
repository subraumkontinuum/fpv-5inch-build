# Roadmap and open items

None of these block flying. Ordered by priority.

## 1 · Now: safety and calibration

- [x] **3-minute hover test, Velox** (done 2026-12-27, 8.5 min, [log analysis](32-velox-flight-log-2026-12-27.md)): fully charged pack (note the start voltage), paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, save), then erase the blackbox flash ([how](05-velox-betaflight.md#blackbox-record-download-evaluate)), dial fully left in Angle, calm hover at 1–2 m for 3 minutes. Afterwards note the landing voltage and motor temperature, recharge and note the **mAh the charger puts back**, download the `.BBL` via mass storage and evaluate it: hover throttle and `thr_mid`, hover current and real flight time, `ibata_scale`, voltage sag, gyro noise ([flight math](24-flight-math.md), [noise and filters](25-noise-and-filters.md))
- [ ] Check or set VTX power to 25 mW with the button on the VTX
- [ ] Always start with a **fully charged** pack and land at ≈ 3.5 V per cell
- [x] Calibrate the current sensor: fly a pack, recharge it, compare the charger's mAh with the OSD (Velox 2026-12-27: 734 mAh recharged vs 343 logged → `ibata_scale = 94`; check once more with the next pack) ([flight math](24-flight-math.md#7-current-sensor-calibration))
- [ ] Test GPS Rescue at 20–30 m (hover throttle `gps_rescue_throttle_hover = 1190`), then `set gps_rescue_allow_arming_without_fix = OFF`
- [ ] Enable Galileo on the GPS tab; enable, calibrate and check the compass
- [ ] Fix SmartAudio: SmartAudio wire from the TBS pinout onto T2 ([step by step](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc))
- [ ] Check the Skydroid antenna polarisation; use RHCP to match the VTX antenna
- [ ] RP3 antennas at 90° to each other, away from the carbon frame
- [ ] Paste OSD layout v2 ([`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt)), tick the post-flight statistics
- [x] Fresh backup over USB: `diff all` → `config/velox-5in/betaflight-4.5.1-diff.txt` (2026-12-27)
- [x] Velox: base configuration, taming unlock and blackbox test settings pasted (2026-12-27)
- [ ] Watch that the FC always boots cleanly after the GND fix; otherwise warranty claim with FPV24

## 2 · Radio: two quads, one taming dial

- [x] Pocket SD card read: EdgeTX 2.10.0, pot S1 (P1) present, telemetry sensors taken over into [`config/edgetx/`](../config/edgetx/README.md)
- [x] Ready-made models from [`config/edgetx/`](../config/edgetx/README.md) installed; taming dial tested in the simulator
- [ ] Delete the old models without the taming dial (`POCKET`, `FPV DRONE`, `DELTA`, `HELI`) on the radio, before the Betaflight unlock
- [ ] Check the Velox and Argus models on the quads (channel monitor, Receiver tab, callouts), then paste the [unlock](../config/shared/radio-taming-unlock.txt) (also in flight, with callouts) ([step-by-step guide](15-radio.md#step-7-the-taming-dial-s1))
- [ ] Betaflight on both quads: paste the shared, very tame [base configuration](../config/shared/base-both-quads.txt); once the taming dial works, the [unlock](../config/shared/radio-taming-unlock.txt) (throttle limit OFF, `thr_mid = 19`)
- [ ] Switch warning, armed/disarmed callout, timer and alarms in every model ([radio](15-radio.md#step-6-telemetry-alarms-and-callouts))
- [ ] Export the finished models into [`config/edgetx/`](../config/edgetx/)

## 3 · Ground station, manoeuvres, tuning

- [ ] Velox follow-ups from the log: battery ≈ 1 cm back ([log](32-velox-flight-log-2026-12-27.md#next))
- [x] Docs website online: GitHub Pages switched to GitHub Actions on 2026-12-27, builds on every push (`https://subraumkontinuum.github.io/fpv-5inch-build/`)
- [ ] Velox: two packs of hover down to "Battery low", battery 1 cm further back, blackbox downloaded and erased between packs; check motor balance, the battery warnings, and radio `Capa` against the charger mAh (`ibata_scale = 94`)
- [ ] Ground station without Python on the real Pocket: first try on 2026-12-27 failed with "Failed to open serial port" on COM8 (port held by another program or an old Chrome window); retry after closing Chrome completely, or in Edge ([how](30-ground-station.md#without-python-open-the-page-directly))
- [ ] Try the [live telemetry](30-ground-station.md) during a Velox flight (radio USB-VCP = LUA, page in Chrome/Edge or via Python)
- [x] Radio updated: models and `mnvr.lua` on the Pocket, manoeuvre screen and callouts checked (2026-12-27)
- [ ] Manoeuvres: try them in the simulator (model `Sim`), then STEP and DOUBLET on the Velox with the blackbox test settings ([guide](31-scripted-manoeuvres.md))
- [ ] Start a manoeuvre from the PC page (USB-VCP = LUA) in the simulator
- [ ] First [tuning report](31-scripted-manoeuvres.md#tuning-report-from-the-blackbox) from a real log; adjust `YAW90` so NOSESQ and WINDROSE turn 90°

## 4 · Argus 5in

- [ ] Build the Argus from parts ([plan](09-argus-parts.md#build)); ask LBA / DMFV whether it then counts as privately built (A3)
- [ ] Set up the Argus: flash the latest Betaflight (2026.12.2, all features, [step 2a](11-argus-betaflight.md#2a-flash-the-latest-betaflight)), ports, VTX to 25 mW, RHCP antenna, bind, shared base configuration ([setup guide](11-argus-betaflight.md))
- [ ] First hover, then the **3-minute hover test** like the Velox (incl. [`blackbox-test.txt`](../config/shared/blackbox-test.txt) and erasing the flash); compare both logs (hover throttle, current, flight time, noise)
- [ ] **Hold button SE:** set `ap_hover_throttle` from the hover test, paste [`hold-modes.txt`](../config/argus-5in/hold-modes.txt), GV3 = 1, [test](12-argus-first-flight.md#hold-button-test)

## 5 · Velox firmware (optional)

- [ ] Maybe later: Velox to Betaflight 2026.12 ([guide](21-firmware-update.md), [setup file](../config/velox-5in/betaflight-2026.12-setup.txt)); hold modes are planned for the Argus only

## 6 · Flying skills

- [ ] Turn the taming dial further step by step, `angle_limit` alongside ([plan](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step))
- [ ] Practise Acro in the simulator, then Airmode back on
- [ ] Maybe a tiny whoop (e.g. BetaFPV Meteor75 Pro, ELRS, analog) for indoor practice
- [ ] Simulator in the Quest 2: DVR Simulator (Pocket over USB-C OTG, data cable needed) or a PC simulator streamed via Air Link / Virtual Desktop
- [ ] Later in Acro: gyro filter slider to 1.2 ([noise and filters](25-noise-and-filters.md))

## 7 · Extras

- [ ] Meta Quest 2: measure latency and range, first hover in the headset with a spotter ([plan, phases 2–4](18-mixed-reality-quest.md#test-plan-step-by-step))
- [ ] Print a receiver mount for the Quest head strap
- [ ] Second 5.8 GHz UVC receiver for the laptop: object detection while flying with the Quest ([setup](18-mixed-reality-quest.md#object-detection-while-flying-with-the-quest))
- [ ] Full-throttle punch with blackbox on, to measure the real top speed and thrust ([flight math](24-flight-math.md))
- [ ] Photos of the finished quad and a flight video for this README
- [ ] Weigh the battery alone
- [ ] Save about 10 g: shorter wires, no heat sink on the DP VTX

## 8 · Software tools (ideas)

- [x] EdgeTX model generator: [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py)
- [x] Tuning report from the blackbox: [`tools/tuning_report.py`](../tools/tuning_report.py)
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

<sub>← [Gyro noise and filters](25-noise-and-filters.md) · [Overview](../README.md#how-this-repo-is-organised) · [Manuals and datasheets](27-manuals.md) →</sub>
