# Changelog

| Date | Change |
|---|---|
| 2026-12-26 | Argus docs split like the Velox: 09 parts and build, 10 wiring, 11 Betaflight, 12 first flight and stages, 13 troubleshooting, 14 lessons learned; shared docs renumbered 15–29 |
| 2026-12-26 | New images: OSD preview, Pocket switches, taming stages chart, frame top view, Argus system overview, video chain, flight math charts, hangar comparison (`site-tools/diagrams/extra_diagrams.py`, `charts.py`, `render_png.py`) |
| 2026-12-26 | Argus wiring diagram (HTML + PNG, planned), `hardware/argus-5in/`; Velox schematic renamed to velox-wiring-schematic.png |
| 2026-12-26 | Argus wiring: plan from the SPEDIXF722 target and the Smurfs V2 manual (UARTs, wires per device, power), `config/argus-5in/ports-planned.txt` |
| 2026-12-26 | Rebuilt and streamlined: radio profiles merged into the radio doc, tuning doc leads with the chosen way, docs renumbered 01–24, config split into shared / velox-5in / argus-5in, hardware per quad, compact README with repository layout |
| 2026-12-26 | Same Betaflight base config on both quads (`config/base-both-quads.txt`); speed and feel only via the radio stages |
| 2026-12-26 | Tools: screws, nuts, mounting patterns, hex sizes and spares for both quads |
| 2026-12-26 | Argus described as self-built everywhere (hangar, radio profiles, manuals, regulations) |
| 2026-12-26 | Argus presented like the Velox: self-built, A3, docs row parts · kit build · wiring · Betaflight |
| 2026-12-26 | Argus: taken apart and built again by hand as a kit with its own Argus ECO stack (replaces the Velox-stack plan) |
| 2026-12-26 | Both quads listed as self-built; Argus A3 after the rebuild with its own stack (classification to confirm) |
| 2026-12-26 | Argus: plan to rebuild as a self-build with the spare Velox stack; legal status to be confirmed |
| 2026-12-26 | Quads named after their stacks: Velox 5in and Argus 5in (Manta5 SE V2 DC BNF); doc and config folder renamed |
| 2026-12-26 | Manta5 DC from the German manual: not for the open category (club with Art. 16 authorisation or specific category), VTX IRC Tramp, 5 UARTs, BEC and ESC data |
| 2026-12-26 | Velox frame corrected to Manta 5 SE V2 DC (deadcat, same frame as the Manta5 DC) |
| 2026-12-26 | Repo restructured as a two-quad hangar: Velox (self-built) and Manta5 DC (BNF) as equal builds with shared radio, video and flying docs; Velox docs prefixed `velox-`, Manta specs moved into its own doc |
| 2026-12-26 | New doc 17 Second quad (Manta5 DC): hardware check, factory wiring, setup step by step; `config/manta5-dc/`; docs 17–24 renumbered 18–25 |
| 2026-12-26 | New doc 24 Hangar: all aircraft and gear (incl. DJI Mini 3 Pro set) and a compatibility matrix |
| 2026-12-26 | Parts: second quad Manta5 SE V2 DC with specs, comparison and first-flight checklist |
| 2026-12-26 | Docs reordered and renumbered 01–23: tools and regulations first, cheat sheet and lessons learned with the first flights, roadmap at the end |
| 2026-12-26 | Polish pass 2: README intro, status and journey; radio concept points to the setup guide; stage buttons and timers consistent; Quest options updated; AR game references removed |
| 2026-12-26 | Roadmap: simulator in the Quest, antenna and weight tweaks, software tool ideas |
| 2026-12-26 | OSD layout v2 with altitude, speed, throttle (stage indicator), alarms and margins: `config/osd-layout.txt` |
| 2026-12-26 | Quest page: object detection in parallel with a second receiver on the laptop |
| 2026-12-26 | Quest page: sharing the picture with spectators (casting, second analog receiver) |
| 2026-12-26 | Pocket setup guide rewritten step by step (models, ELRS, alarms, five stages); new doc 18 Noise and filters (gyro spectrum from the blackbox); SmartAudio fix guide; reference docs renumbered 19–23 |
| 2026-12-26 | System overview diagram (power, control, telemetry, sensors, blackbox, video to the Meta Quest) in README and Signal flow |
| 2026-12-26 | Quest 2: video and audio come through without noticeable delay |
| 2026-12-26 | Meta Quest 2: Skydroid feed tested and working with the HDMI Link app |
| 2026-12-26 | Field cheat sheet: switches, stages, voltages, emergency on one printable page |
| 2026-12-26 | Polish pass: deep dive renumbered 15–17, reference 18–21; consistent taming stages (radio), `thr_mid = 19` for radio scaling, UART table, current-sensor figures, roadmap by priority, README with weight and performance |
| 2026-12-26 | Weight section restructured: parts, small parts, balance against the scale |
| 2026-12-26 | Weight breakdown of every part with sources; note on the MCK V2 prop pitch |
| 2026-12-26 | Measured weight 676 g in parts list, flight math and calculator |
| 2026-12-26 | Flight math page and `tools/flight_calc.py`; corrected flight-time and current figures (log started at storage charge) |
| 2026-12-26 | Deep dive: Why these parts, Signal flow; current sensor calibration added to roadmap |
| 2026-12-26 | Lessons learned, tools and materials, glossary; blackbox before/after chart in Taming the beast |
| 2026-12-26 | Reference: links to the manuals of all parts and the second quad |
| 2026-12-26 | Repo restructured as a flow: docs renumbered in build order (build → first flights → radio and tuning → next steps), flow diagram, grouped contents, prev/next links on every doc |
| 2026-12-26 | Concept: five taming stages per radio model for both quads, stepped with buttons, locked while armed |
| 2026-12-26 | Docs website (MkDocs Material, GitHub Pages), issue templates, badges |
| 2026-12-26 | Repo polish: schematic image, build journey and how-to-use sections in the README, firmware update guide and 2026.12 setup file, tools requirements, wiring diagram fully English |
| 2026-12-26 | Plan: mixed-reality FPV with a Meta Quest 2; nExt Camera confirmed working with the Skydroid on a phone |
| 2026-12-26 | Docs: learning dial entirely on the radio (throttle + stick travel from one pot) |
| 2026-12-26 | Decision: taming stages managed on the radio (way B); summary, Companion workflow and migration steps documented |
| 2026-12-26 | Docs: way B with EdgeTX flight modes and global variables (several profiles per model) |
| 2026-12-26 | Docs: way C, one stepless dial (slow first, faster bit by bit) with learning plan |
| 2026-12-26 | Docs: both tuning ways in full (Betaflight rate profiles, chosen; EdgeTX mixes as alternative) |
| 2026-12-26 | Docs: radio model profiles (one Pocket, several quads, binding, shared switches, taming via rate profiles) |
| 2026-12-25 | Docs: "Taming the beast" with the first-start story, beginner settings and a step-by-step plan to raise them |
| 2026-12-24 | Compass (SDA/SCL) connected; docs and wiring diagram updated |
| 2026-12-24 | SmartAudio dropped; VTX set by button |
| 2026-12-24 | Throttle mid 0.37 (hover point from blackbox), throttle expo 0.5 |
| 2026-12-24 | Beginner setup: Angle always on, Horizon removed, throttle 50 %, angle 30°, center 40, Airmode off, DShot beacon on |
| 2026-12-24 | First flights; camera and OSD working; GND issue fixed |
| 2026-12-23 | Arm test without props, motor direction fixed (props-out), OSD set up |
| 2026-12-22 | Betaflight base setup: ports, modes, failsafe/GPS Rescue, VTX table |
| 2026-11-29 | Hardware soldered: motors, ESC, FC, receiver, GPS, VTX, camera |
