# Changelog

Newest day first.

| Date | Change |
|---|---|
| 2026-12-31 | **What the AI sees** is now always in view and moves in every mode, with the AI on or off, on every course and in full screen. Before it was folded away, and stood still on the RaceGOW tracks; there it now shows the map the pilot flies by ([how](docs/30-ground-station.md#ai-control)) |
| 2026-12-31 | **Update tab:** radio files onto the SD card and settings into a quad straight from the browser, with backup, comparison after writing, log, one click back and a warning when the repo has something newer ([how](docs/30-ground-station.md#update-radio-and-quads-from-the-browser)). Versions in `config/releases.yml` |
| 2026-12-31 | **The radio speaks for every switch** in both directions, and gives a **crash alarm**, "not armed", "failsafe active" and "signal low" ([list](docs/15-radio.md#every-switch-says-what-it-does)) |
| 2026-12-31 | **RaceGOW tracks 1, 2 and 7** in the built-in simulator, openings of 61, 71 or 76 cm, with a line pilot (it knows the track and its place, no camera) as ghost; other tracks open as a file from the RaceGOW visualizer or TinyLaps ([how](docs/30-ground-station.md#racegow-tracks)) |
| 2026-12-31 | **Gyro display:** the quad in 3D and its turn rates; over USB straight from Betaflight about 90 times a second, over the radio from the angles ([how](docs/30-ground-station.md#gyro-and-3d-view)) |
| 2026-12-31 | **The radio says whether telemetry arrives:** "telemetry okay" and the voltage when the battery goes in and after landing, "no telemetry" when the battery warning cannot work ([callouts](docs/15-radio.md#does-telemetry-arrive)). |
| 2026-12-31 | **[AI drones compared](docs/39-projects-compared.md):** ten projects, nine questions, a ranking by technology |
| 2026-12-31 | Fixed: pitch of a real quad was upside down in the page (horizon, flight line, 3D). Betaflight counts nose down as plus, the page nose up. The simulators were always right |
| 2026-12-31 | **Assembly guide for the Manta frame** with own drawings (layer by layer, nine steps), photos of the Velox build and a table of which screw goes where ([guide](docs/38-manta-assembly.md)). The old screw table came from the previous kit version and is gone |
| 2026-12-31 | **Poster of the whole project:** [the whole loop](docs/35-system-map.md), from the stick to the motor and back through picture, browser and AI, as a line map with links and as a PDF in A2. Replaces the old overview picture |
| 2026-12-31 | **[Test results](docs/37-test-results.md):** every comparison with charts on one page, all numbers in `data/results.yml`; the faults found on the way in [lessons learned](docs/34-ai-pilot.md#lessons-learned) |
| 2026-12-31 | **Gate memory:** the page remembers where the gates stand and flies on without seeing them, leans against the wind and notices a wrong gate size. 58 of 60 flights over unknown courses clean, with wind, a broken picture and late sticks; before 32 ([numbers](docs/34-ai-pilot.md#gate-memory)) |
| 2026-12-31 | Built-in simulator: **Unknown course** (ten gates, different every time) and **trouble**: wind, a picture that breaks off, or both |
| 2026-12-31 | **Gate eye:** `ai/gate_eye.py` trains a network that finds gates of any colour, from drawn pictures alone; the first one flies grey gates the colour marker cannot see (**find gates of any colour**); the page saves pictures of Liftoff that label themselves ([how](docs/34-ai-pilot.md#the-gate-eye)) |
| 2026-12-30 | **Flight model from the real quads:** thrust, motor lag and battery sag measured in the blackbox logs, in the page's simulator and in the training ([numbers](docs/34-ai-pilot.md#the-flight-model)). The whoop hovers at 20 % instead of 35 % throttle. All networks still fly every course cleanly |
| 2026-12-30 | `tools/flight_model.py` measures the same from any log with motor rpm; battery display in the simulator; best three laps in a row |
| 2026-12-30 | **Hold position:** the page keeps a whoop in place from the camera picture alone, throttle stays with the pilot; with a room, draught and noisy picture in the simulator ([how](docs/30-ground-station.md#hold-position), [tests before the real flight](docs/34-ai-pilot.md#hold-position-on-the-whoop)) |
| 2026-12-30 | Warning: never ELRS telemetry ratio 1:4 with Betaflight 2025.12 to 2026.12.1 ([why](docs/15-radio.md#step-4-expresslrs-and-binding)) |
| 2026-12-30 | [Similar projects](docs/34-ai-pilot.md#similar-projects) and what to take from them |
| 2026-12-30 | **Network for late sticks and pictures** (`policy-late.onnx`), used for Liftoff: no gate touched with sticks 99 ms and pictures 66 ms late, where the old one lost every fourth flight. **AI delay** in the built-in simulator to try it |
| 2026-12-30 | Liftoff: gates taken, touched and missed counted by position, lap times, and how late the quad follows the sticks |
| 2026-12-30 | **Flight clip:** front window, gate vision, flight path and sticks in one video file ([how](docs/30-ground-station.md)) |
| 2026-12-30 | Plan for the network in Liftoff, in stages with a number each ([plan](docs/34-ai-pilot.md#plan-the-network-flies-liftoff-cleanly)) |
| 2026-12-29 | **First AI flight in Liftoff:** it takes the gates, not cleanly yet. [What was in the way and what comes next](docs/34-ai-pilot.md#first-ai-flight-in-liftoff-2026-12-29) |
| 2026-12-29 | **Fix:** vJoy stayed still although the bridge said READY: `pyvjoy` brings an old DLL (2.1.8) that does not fit driver 2.2.2. The bridge now loads the DLL of the installed driver and warns when the versions do not fit |
| 2026-12-29 | New: `tools/record_liftoff.py` saves every Liftoff telemetry packet, to measure the Liftoff quad for training |
| 2026-12-29 | **Gate flying rebuilt.** The old gate mode only knew gates with three or more coloured corners and never saw an ordinary coloured frame, so the AI did not fly. Now: frames, openings and corners, **Find gate** sets colour and tolerance by itself, real direction from camera tilt, FOV and attitude, speed / drift / climb control, straight on through the gate, then the next one, looks around when there is none. New closed-loop test bench in CI (0 gates before, all 12 on three tracks and laps on the oval now) |
| 2026-12-29 | **Ground station refreshed:** the picture is the stage, AI panel beside it with a list of what is still missing before it steers, read-outs under the picture, cards without data disappear, colours have one meaning each (magenta AI, blue pilot). About a quarter less load in the browser with the AI running; the track is sent piece by piece, one open connection for the AI, runs on behind the game window, lets go when the picture stands still |
| 2026-12-29 | Fix: the *Predicted flight path* card was mirrored for every course but north; space bar works in text fields again; two copies of the tool can no longer share the port on Windows |
| 2026-12-29 | **Built-in simulator** (button **Play**): fly gates in the browser with the Pocket as USB joystick, a gamepad or the keyboard, hand over to the AI with SB; five courses, Velox and Meteor75, Angle and Acro, lap times of you and the AI, ghost of the best run. Works on the website too. Test with a stand-in for the Pocket in CI |
| 2026-12-29 | AI: takes off quickly from the ground with the throttle stick down (also in Liftoff); changes to the nearer gate when it had caught one further away |
| 2026-12-29 | **Watch the AI:** one tap in the built-in simulator, made for the phone: take-off, course, landing, and again. The AI can land (button **Land**, also in Liftoff with *Throttle too*) |
| 2026-12-29 | **The AI gets better, two ways.** Built-in simulator: **Let the AI practise** changes how it flies a little on every try and keeps what was faster and clean twice in a row, with a curve of the lap times (first runs: four in a row 10.4 → 6.2 s, oval 44.3 → 29.4 s); works on the phone, values stay in the browser. And a **trained network** as second AI pilot: learned from scratch in `ai/gamesim.py` (the page's simulator again, for hundreds of quads at once), sees only the gate colour, flies all five courses without touching a gate (oval 27.6 s, race track 41.9 s) |
| 2026-12-29 | `ai/homelab.sh`: one command sets up, trains, measures and exports on the homelab, and continues after a break. The page counts the gates for the network, loads the network that comes with it by itself and lets it fly only in simulators. Tests compare the training simulator with the page's flight model |
| 2026-12-29 | Built-in simulator without a radio: **Hand over to the AI** button, key B, and Start / Stop hand over too; nothing asks for an SB switch that is not there |
| 2026-12-29 | README rewritten: shorter, starts with the flying AI (animation) and links to try it; new pictures of everything, now also of the simulator, practising, the phone and the network's flight paths ([`site-tools/network_plot.py`](site-tools/network_plot.py)). Ground station and AI guides tidied up. The section on the LLM (stage 6), lost on 2026-12-28, is back; the link check now looks at headings too |
| 2026-12-29 | Practising: when a direction works again, the next step is bigger (four in a row: 6.2 s after 6 kept steps instead of 8.1 s after 15) |
| 2026-12-29 | **The AI flies Acro** in the built-in simulator. Before, it gave tilt commands where Acro expects turn rates, and tumbled. The rules pilot now levels by itself and may lean up to 28° (practised: oval in 20.8 s), and there is an own trained network for Acro. Both fly all five courses without touching a gate; the AI also saves a quad handed over rolled by 65° |
| 2026-12-29 | Built-in simulator: after a crash you start behind the last gate, not below it (taking off hit its lower edge again), and the lap clock no longer jumps back (wrong lap times, error with the ghost). `./homelab.sh --mode acro` trains the Acro network |
| 2026-12-29 | [Lessons learned](docs/34-ai-pilot.md#lessons-learned) of the AI pilot in one place; Acro in roadmap, plan and training guide |
| 2026-12-29 | Credits: [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha) as the inspiration for the AI pilot, in the README and the AI guide |
| 2026-12-29 | **The cube:** Saqoosha's (tAInyPilot) tube cube in its real size as a level for the Meteor75, three routes, times in hundredths, a time to beat. Own training simulator (`ai/cubesim.py`, `./homelab.sh --world cube`) and network: 26 laps in a row without touching a pipe, 1.6 s each. Parts list for the real cube |
| 2026-12-29 | All networks: even steps of 1/60 s and a look exactly every 1/30 s, and they get their newest stick command back, not the one before |
| 2026-12-29 | **Meteor75 Pro II arrived, set up and flown.** Factory configuration saved, `setup.txt` compared with it line by line and with the Betaflight source; bound without flashing; Angle and Acro on SB, air mode only in Acro. Corrected on the way: it flies props out, no profile switch, spare mode slots emptied |
| 2026-12-29 | Meteor75, [two blackbox logs](docs/36-meteor75-flight-log-2026-12-29.md): it drifts because the gyro zero wanders while warming up, not because of a crooked level. Gyro zeroed at the first arming, trim 8 / −20 (to be confirmed). Battery alarms raised to 3.6 / 3.5 V (radio) and 3.50 / 3.30 V (OSD), current sensor estimated at scale 490 |
| 2026-12-29 | **The Pocket talks to the ground station.** The port was never busy, its Windows driver did not start: [fix with Zadig](docs/30-ground-station.md#windows-driver-for-the-pocket). New: `Check COM ports.bat` |
| 2026-12-29 | Video delay measured with the real quad: 59 ms in the ground station page. New: `Low latency video.bat` (ffplay); VLC is only for checking the picture |
| 2026-12-29 | **Repo streamlined:** plan and roadmap are one page; Meteor75 guide halved, its numbers moved to an own flight log; flight logs next to their aircraft in the menu; switch positions given as numbers; outdated and contradicting notes removed; the slow browser tests run only when the page or the AI changes; changelog sorted, newest day first |
| 2026-12-29 | Liftoff tracks for the AI, ready made: orange square gates on The Drawing Board (*ai-straight*, *ai-slalom*, *ai-oval*), generator and `Install Liftoff tracks.bat` |
| 2026-12-29 | `Liftoff AI.bat`: starts Liftoff, ground station, vJoy bridge and page without the desktop shortcut |
| 2026-12-29 | vJoy bridge: finds the Pocket again after it was unplugged or switched from Serial to Joystick, tries again when vJoy is busy, and the page says what is missing |
| 2026-12-29 | `Record Liftoff.bat`: a voice leads through six exercises, the recording for the training is checked and packed at the end |
| 2026-12-29 | **Ground station as a cockpit:** front window, lights, autopilot panel and displays with page keys on one screen without scrolling ([layout](docs/30-ground-station.md#what-the-live-tab-shows)) |
| 2026-12-29 | **The radio says every flight mode** (Angle, Acro, turtle, rescue) at start, on every switch move and after arming, and warns when the quad reports another one ([callouts](docs/15-radio.md#flight-mode-callouts)) |
| 2026-12-28 | **AI throttle in the simulator:** tick box next to *steer for real*; the AI holds and follows the height (or a 4-axis policy gives the throttle), through the vJoy bridge only, never to a real quad; throttle stick or SB up takes it back. Tested in the bridge and the page |
| 2026-12-28 | vJoy bridge says in its window why the AI steers or not (SB up, nothing from the page, pilot on the stick) |
| 2026-12-28 | **Fix:** macro replay flew roll and pitch too strong (recorded the raw stick, replayed after the stick-travel weight GV2: 1.7× at 60 % travel); now recorded as the quad got it, Lua test added. Page explains that manoeuvres start on the radio when the Pocket is a joystick (Liftoff) |
| 2026-12-28 | Lower delays: fast lane `/stream` pushes every new value to the page (up to 60/s instead of 5/s) for attitude, sticks, flight line over the video and HUD; the copilot runs on every new video frame (up to 30/s instead of 15/s); both rates shown and tested |
| 2026-12-28 | Flight line: 1–4 s marks that would sit on top of each other are left out, labels outlined for bright ground |
| 2026-12-28 | First Liftoff session on Windows: Pocket through the vJoy bridge, Liftoff telemetry and game picture in the page, flight line and prediction working (tests T1, T3) |
| 2026-12-28 | vJoy: clear hints when the device cannot be used, `--vjoy-test` moves the vJoy axes without the radio |
| 2026-12-28 | vJoy bridge picks the radio among other game controllers (not a gear shifter), lists what it sees, `--vjoy-input NAME` |
| 2026-12-28 | `Setup Liftoff AI.bat`: one-click Windows setup for Liftoff + AI copilot (packages, finds Liftoff in Steam, telemetry file, vJoy check, start script, desktop shortcut) |
| 2026-12-28 | `live_telemetry.py --liftoff` writes Liftoff's `TelemetryConfiguration.json` itself (Windows, macOS, Linux; old file kept as `.bak`) |
| 2026-12-28 | Ground station: **Game window** button (straight to the window picker, no camera prompt; tested with VelociDrone); the demo simulation stops as soon as a camera or game window runs (**NO SIM**) |
| 2026-12-28 | AI pilot: simulator test plan (Liftoff, Liftoff: Micro Drones, VelociDrone; tracks for the AI; tests T1–T7 with pass marks) |
| 2026-12-28 | AI pilot stages 3, 5, 6 built: `A` lines in `mnvr.lua` (Lua-tested) sent by the page or `/ai`; learned policy (`policy.onnx`) runs in the page on colour gate masks, roll axis added; control API (`/api/*`) and MCP server for LLM agents. `data/hangar.yml` as the single source of the aircraft tables. Tests on every push (GitHub Actions: models, Lua, bridge, simulator, tables, docs, links, page in a headless browser, API). Release packages (`make_release.py`) |
| 2026-12-28 | AI pilot plan: stage 6, an LLM on top (missions, targets from the picture, talking copilot, flight analysis) with a control API for Strata / Hermes Agent; roadmap entry |
| 2026-12-28 | Screenshots refreshed (speed card, AI copilot card, new shot of the copilot following a drawn toy car); README with the AI pilot, tools and folders |
| 2026-12-28 | AI copilot: object mode: draw a box around anything (an RC car), followed by its look with template matching, distance held by its size, found again when lost |
| 2026-12-28 | AI pilot: stage 2 vJoy bridge for Liftoff (`tools/ai_bridge.py`, `--vjoy`, POST /ai, safety tests), mini simulator and PPO training pipeline in `ai/` (whoop model, gates and tracks, 64 × 48 gate-mask camera, Gymnasium env, train / evaluate / ONNX export), new doc 34 with homelab setup |
| 2026-12-28 | Ground station: AI copilot stage 1 (dry run): colour marker and gate-corner detection in the FPV video, yaw/pitch it would steer, HUD overlay, pilot agreement, recorded in sessions; roadmap section 6 "AI pilot" |
| 2026-12-28 | Meteor75 Pro II (1S whoop) added: new doc 33 (inventory, rules, setup with ELRS LBT flash, 1S alarms, tuning, ISDT E625 charging), `config/meteor75-pro-ii/setup.txt`, Pocket model `model13.yml` (Meteor75, 1S alarms 3.4 / 3.3 V), hangar, glossary, regulations, ground station profile |
| 2026-12-28 | Ground station: home arrow, flight time left, voice warnings, distance and height limits, wind estimate (also used by the prediction), session recording with CSV/GPX/session export and the last 15 sessions kept, replay with timeline (sessions, CSV, blackbox logs with gyro attitude and GPS), prediction auto-tune, craft profiles, full-screen conformal HUD, night look, offline map (library and tiles kept, area download), installable app |
| 2026-12-28 | Liftoff simulator on the ground station: `live_telemetry.py --liftoff` reads Liftoff's UDP telemetry (attitude, speed, height, sticks, battery, rpm; quaternion order detected automatically), `config/liftoff/TelemetryConfiguration.json`, game window as video source; prediction uses attitude only in Acro/sim and reports its own 2 s error |
| 2026-12-28 | Flight line: the predicted 4 s path drawn in perspective in the primary flight display and over the FPV video (camera uptilt and FOV adjustable), with ground shadow and 1–4 s dots |
| 2026-12-28 | Flight path prediction on the ground station: flight path vector in the PFD, 4 s trend arrows on the speed and height tapes, predicted path card (heading-up, 1–4 s dots) and dashed path on the map; physics model from attitude plus sticks (LUA) |
| 2026-12-28 | Ground station dashboard: glass-cockpit primary flight display (horizon, roll scale, speed and height tapes with vertical speed, heading tape, mode/armed and attitude panes), caution strip across the top, ring gauges for battery and link; screenshots renewed |
| 2026-12-28 | Sticks and switches live on the ground station: `mnvr.lua` sends a `K` line (sticks, taming dial, SA–SD), the page shows two gimbals, switch chips and the dial; Python tool and Lua test harness updated |
| 2026-12-28 | Ground station redesign: dark cockpit theme (sticky header and tab bar, gradient cards, status pills with dots, monospace numbers, highlighted findings), new logo, attitude indicator with gradient sky/ground, roll scale and pointer, sparklines with area fill; tidier phone header; screenshots renewed |
| 2026-12-28 | Refresh: finder buzzer in README status, cheat sheet (lost quad) and preflight list (button after unplugging); kit buzzer marked as spare |
| 2026-12-28 | Velox: JHE42B finder buzzer becomes the planned buzzer (green BZ−, red 5 V, black GND; charging LED, 30 s alarm, button to stop); kit buzzer kept as spare |
| 2026-12-28 | Velox: optional buzzer guide (BZ+/BZ− wiring, test, `config/velox-5in/buzzer.txt`, limits) |
| 2026-12-28 | Refresh: README status, roadmap (buzzer option, measured hover throttle for GPS rescue), ShortSafer V2 name everywhere, weight balance numbers |
| 2026-12-28 | Hangar: 4 prop packs left; old ImmersionRC 600 mW 5.8 GHz transmitter listed (not legal to fly in the EU, has audio inputs) |
| 2026-12-28 | Hangar: spare parts on the shelf (kit buzzer and bracket, purple TPU spares, SMA–MMCX pigtail, silicone straps, props) |
| 2026-12-28 | Velox parts: full accessory list of the Manta 5 SE V2 DC kit (plates, printed parts, screws, analog/O4 Lite/O4 Pro/O3 extras) |
| 2026-12-28 | Velox parts: frame data from the Axisflying manual (226 mm, 177 g with printed parts, mounting sizes, plates); weight balance with the real frame and battery weights |
| 2026-12-28 | Velox parts: first FPV24 order (2026-09-28) with item numbers; exact variants in the parts table (F60 Pro IV V2, 130C packs, Ethix strap 4-pack, ShortSafer V2, ISDT 608PD data) |
| 2026-12-27 | Velox: base config, taming unlock and blackbox test settings on the quad; new `diff all` saved as `config/velox-5in/betaflight-4.5.1-diff.txt` |
| 2026-12-27 | Radio check on the Pocket passed: models, manoeuvre screen and callouts work |
| 2026-12-27 | Fix from the Pocket: play functions written as `param,repeat` (e.g. `gv(0),1x`); the 3-part form was read by EdgeTX 2.10.0 as "repeat every 1 s", so the arming callout repeated every second |
| 2026-12-27 | Pocket hardware setting: SA and SD were "Toggle" (momentary), set to 2POS; repeated arming callout fixed; noted in the EdgeTX README |
| 2026-12-27 | Fix from the first test on the Pocket: `mnvr.lua` no longer uses the `table` library (missing on black-and-white EdgeTX radios, "attempt to index field 'table'"); test harness hides it too. Battery and link alarms only while telemetry arrives (L16/L17) |
| 2026-12-27 | Manoeuvre doc: both ways to start (radio, PC page) side by side at the top |
| 2026-12-27 | Taming doc: made clear that the dial never switches to Acro; the mode column is a training plan |
| 2026-12-27 | Ground station demo on the docs website (`demo/ground-station.html`, simulated quad); default map position neutral |
| 2026-12-27 | Live page: FPV video from the Skydroid back in (button Video, camera choice, Bigger for full width) |
| 2026-12-27 | Screenshots on the main page: ground station (desktop and phone) and tuning report |
| 2026-12-27 | Project streamlined: README feature list and status, EdgeTX README with what is in each model (GVs, logical switches), roadmap regrouped (ground station / manoeuvres / Argus), manoeuvre doc with sounds, screen and troubleshooting, cheat sheet manoeuvre block, video page renamed |
| 2026-12-27 | 10 more tuning manoeuvres (31 in total): DOUBLET, 3-2-1-1, PRBS, MULTISTEP, RAMP, SNAP, FFTEST, CROSS, YAWSWEEP, WINDROSE; radio menu by group; `tools/tuning_report.py` (step and frequency response, coupling, noise, hints) with self-test |
| 2026-12-27 | Diagram of all hardware and software (since 2026-12-31: [the whole loop](docs/35-system-map.md)) in README, signal flow and hangar |
| 2026-12-27 | 15 more manoeuvres (21 in total): SWEEP, BRAKE, YAWSTEP, DRIFT, TRI, PENTA, STAR, NOSESQ, SLALOM, ZIGZAG, PENDUL, WAVE, YES, NO, MACRO-R; PC page groups them |
| 2026-12-27 | Live page: FPV video panel removed again (video stays in goggles, Quest or `fpv_view.py`) |
| 2026-12-27 | Manoeuvres from the PC page: USB-VCP = LUA link (`mnvr.lua` sends telemetry and status, takes start/stop/record), Manoeuvres card with SB permission, heartbeat stop after 0.5 s, Space/Esc = stop |
| 2026-12-27 | Scripted manoeuvres on the radio (`config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua`: step test, square, spin, circle, eight, macro), SB down to start, abort by SB or stick, 25 s limit; new docs 30 Ground station and 31 Scripted manoeuvres; footers generated by `site-tools/footers.py` |
| 2026-12-27 | Live telemetry page: optional FPV video from the Skydroid (USB OTG / UVC) with camera choice and fullscreen |
| 2026-12-27 | Live telemetry page reworked (`tools/live_telemetry.html`): status bar with armed timer, voltage per cell, link details, artificial horizon, map with home and distance, 2-minute charts, no-data warning |
| 2026-12-27 | `tools/live_telemetry.py`: live CRSF telemetry from the Pocket over USB (Telemetry Mirror), browser page with GPS map, CSV log |
| 2026-12-27 | Ground station: attitude indicator limited to 760 px wide, so it no longer fills a large screen; browser hint (Opera/Vivaldi/Brave can fail to open the port) |
| 2026-12-27 | Ground station: "Radio connection" card with step-by-step guide and a status log (port, data type, quad telemetry, SB, manoeuvres, plain-language fixes for a busy port, no data, pulled cable); replaces the old error pop-up |
| 2026-12-27 | **Safety fix, radio models:** after a manoeuvre only throttle worked, roll/pitch/yaw were dead for up to 25 s. Cause: L15 had a 25 s "duration" (in EdgeTX a minimum on-time) and the manoeuvre mixes replaced the sticks. Now the manoeuvre is added to the sticks, L15 has no duration, any stick movement cuts it at once; new check `site-tools/edgetx_models_test.py` |
| 2026-12-27 | Screenshots renewed with the tabbed page (live desktop and phone, blackbox, config check, battery logbook), made reproducible by `site-tools/screenshots.py`; on phones the values now come first |
| 2026-12-27 | Ground station gets four tabs: Blackbox (own .BBL decoder in JavaScript, checked frame by frame against `blackbox_decode`; analysis with warnings and charts), Config check (`diff all`), Batteries (pack logbook with export/backup), Latency (flash test with the Skydroid video, counter mode) |
| 2026-12-27 | Repo refreshed with the day's results: README features and status, cheat sheet and preflight list (battery warnings, armed = motors spin, brisk take-off, erase blackbox, note charger mAh), troubleshooting (swapped props, refused arming, serial port busy), lessons learned (current calibration, voltage under load, props, weights), hover throttle worded as flight-controller value |
| 2026-12-27 | Docs website online (GitHub Pages via GitHub Actions); charger settings and pack data in the hangar; roadmap: two-pack hover test next |
| 2026-12-27 | Flight math redone with the 2026-12-27 data: 470 g without battery, hover 9,900 rpm, motor output against voltage, measured 5.2 A / 117 W, ≈ 12 min pure hover, voltage-under-load note with the two radio warnings; current calibration section corrected (larger scale = smaller current; the old 530 estimate was the wrong direction and never set); `flight_calc.py` defaults and the flight-time chart updated |
| 2026-12-27 | Velox current sensor calibrated: 734 mAh recharged vs 343 mAh logged → `ibata_scale = 94` (was 200) |
| 2026-12-27 | Ground station map: satellite (Esri) and street map (CARTO) with a switch; OpenStreetMap's own tile servers refused the page when opened as a file |
| 2026-12-27 | Ground station runs without Python: in Chrome/Edge `live_telemetry.html` (opened as a file or on the docs website) connects to the Pocket over Web Serial (CRSF and LUA lines, manoeuvre commands with heartbeat, Save CSV); the page also works offline without the map library |
| 2026-12-27 | Telemetry checked on the Pocket with the Velox (RxBt, Curr, Capa, Bat%, RQly arrive); EdgeTX status updated |
| 2026-12-27 | Velox hover test evaluated: [flight log page](docs/32-velox-flight-log-2026-12-27.md) with charts (battery, motor balance, noise, tracking, first take-off); radio models get a second battery warning at 21.6 V for 3 s ("Battery low") and "Please land" + vibration at 21.0 V; `mnvr.lua` shows BATTERY LOW / PLEASE LAND |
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
