# Changelog

| Date | Change |
|---|---|
| 2026-12-27 | Live telemetry page: optional FPV video from the Skydroid (USB OTG / UVC) with camera choice and fullscreen |
| 2026-12-27 | Live telemetry page reworked (`tools/live_telemetry.html`): status bar with armed timer, voltage per cell, link details, artificial horizon, map with home and distance, 2-minute charts, no-data warning |
| 2026-12-27 | `tools/live_telemetry.py`: live CRSF telemetry from the Pocket over USB (Telemetry Mirror), browser page with GPS map, CSV log |
| 2026-12-27 | `config/shared/blackbox-test.txt` (blackbox 1/2, `debug_mode = GYRO_SCALED`) planned before every test flight, then erase the flash; in both hover tests and the blackbox guide |
| 2026-12-27 | Argus: flash the latest Betaflight (2026.12.2) with all features incl. Altitude/Position Hold; `ports-planned.txt` in the 2026.12 port format (`rx_uart`, `gps_uart`, `vtx_type = TRAMP`) |
| 2026-12-27 | Hold button SE, Argus only: press = Position + Altitude Hold (AUX5), dial sets the height; locked until GV3 = 1; `config/argus-5in/hold-modes.txt`; hold test in the Argus first flight |
| 2026-12-27 | CLI files: comments moved to their own lines (Betaflight CLI does not accept comments after a value) |
| 2026-12-26 | Review: warning about old radio models after the unlock; diagrams say taming dial instead of stages |
| 2026-12-26 | EdgeTX models installed on the Pocket; taming dial S1 works in the simulator |
| 2026-12-26 | EdgeTX models checked against the Pocket's own files (EdgeTX 2.10.0); telemetry sensors and battery/link alarms included |
| 2026-12-26 | Radio doc: quick setup hardly touching the radio (ready-made models + binding phrase) |
| 2026-12-26 | Taming dial works in flight (freeze optional); ready-made EdgeTX models for Velox, Argus and Sim in `config/edgetx/MODELS/` (`site-tools/edgetx_models.py`) |
| 2026-12-26 | Taming dial S1 instead of five stages: stepless 50–100 % (Argus 55–100 %), frozen while armed, with callouts; tuning doc leads with way C; unlock file renamed `radio-taming-unlock.txt` |
| 2026-12-26 | Shared base config very tame by default (50 % throttle, rates 4, `thr_mid` 37); new `radio-stages-unlock.txt` hands the taming to the radio |
| 2026-12-26 | Price estimates in both parts lists: Velox ≈ 470 € with two packs, Argus ≈ 370 € without packs |
| 2026-12-26 | `docs/all-in-one.md`: the whole project on one page, also on GitHub (`site-tools/all_in_one.py`) |
| 2026-12-26 | Repo streamlined: Argus docs 09–14 mirror the Velox docs 03–08, shared docs 15–29, config and hardware per quad, README with side-by-side pictures |
| 2026-12-26 | Argus 5in added as a second self-built quad on the same Manta 5 SE V2 DC frame: parts, planned wiring (SPEDIXF722 target, IRC Tramp), Betaflight, first flight, A3 note |
| 2026-12-26 | Diagrams: system overviews, wiring schematics, OSD preview, Pocket switches, stages, frame top view, video chain, flight math, hangar (`site-tools/diagrams/`) |
| 2026-12-26 | One radio for both quads: Pocket setup step by step, five taming stages on the radio, same Betaflight base and OSD layout v2 on both (`config/shared/`) |
| 2026-12-26 | Deep dives: why these parts, signal flow, flight math (676 g measured, `tools/flight_calc.py`), noise and filters; weight table; screws and tools; glossary |
| 2026-12-26 | Meta Quest 2: Skydroid feed with video and audio via HDMI Link, spectators, object detection in parallel; field cheat sheet; hangar with DJI Mini 3 Pro |
| 2026-12-25 | Docs: "Taming the beast" with the first-start story, beginner settings and a step-by-step plan to raise them |
| 2026-12-24 | Compass (SDA/SCL) connected; docs and wiring diagram updated |
| 2026-12-24 | SmartAudio dropped; VTX set by button |
| 2026-12-24 | Throttle mid 0.37 (hover point from blackbox), throttle expo 0.5 |
| 2026-12-24 | Beginner setup: Angle always on, Horizon removed, throttle 50 %, angle 30°, center 40, Airmode off, DShot beacon on |
| 2026-12-24 | First flights; camera and OSD working; GND issue fixed |
| 2026-12-23 | Arm test without props, motor direction fixed (props-out), OSD set up |
| 2026-12-22 | Betaflight base setup: ports, modes, failsafe/GPS Rescue, VTX table |
| 2026-11-29 | Hardware soldered: motors, ESC, FC, receiver, GPS, VTX, camera |
