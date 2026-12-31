# FPV hangar: self-built quads, a browser ground station and an AI that flies

![Betaflight](https://img.shields.io/badge/Betaflight-4.5.1%20%7C%202026-yellow) ![EdgeTX](https://img.shields.io/badge/EdgeTX-2.10%20%2B%20Lua-purple) ![ExpressLRS](https://img.shields.io/badge/ExpressLRS-2.4%20GHz-blue) ![Video](https://img.shields.io/badge/video-analog%205.8%20GHz-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green) [![Docs](https://img.shields.io/badge/docs-website-orange)](https://subraumkontinuum.github.io/fpv-5inch-build/) ![Last commit](https://img.shields.io/github/last-commit/subraumkontinuum/fpv-5inch-build) [![Tests](https://github.com/subraumkontinuum/fpv-5inch-build/actions/workflows/tests.yml/badge.svg)](https://github.com/subraumkontinuum/fpv-5inch-build/actions/workflows/tests.yml) [![Release](https://img.shields.io/github/v/release/subraumkontinuum/fpv-5inch-build)](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)

Two self-built 5" 6S quads and a small whoop, all flying on one RadioMaster Pocket, documented from the first solder joint to the blackbox log. Around them grew a ground station that runs in the browser and an AI pilot that learned to fly through gates by itself.

[![The trained network flies the race track in the built-in simulator](docs/images/ai-network-flying.webp)](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch)

*The trained network on the race track. It sees only where the gate colour is, 64 × 48 points. Real recording from the built-in simulator, nothing to install:*

**[Watch the AI fly](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch)** · **[Fly yourself, also against the AI](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play)** (radio, gamepad or keyboard) · [Docs website](https://subraumkontinuum.github.io/fpv-5inch-build/) · [Downloads](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)

## What is in here

| Part | What you get |
|---|---|
| **Build** | parts with prices, [frame assembly with drawings and photos](docs/38-manta-assembly.md), wiring, Betaflight setup, troubleshooting and lessons learned for each quad |
| **Fly safely** | a very tame base setup, a stepless [taming dial](docs/16-tuning-betaflight-vs-radio.md) on the radio (50 → 100 %), [checklist](docs/19-preflight-checklist.md) and [field cheat sheet](docs/20-field-cheat-sheet.md) |
| **Radio** | ready-made [EdgeTX models](config/edgetx/README.md) that say every switch, whether telemetry arrives, when the battery is low, and give a crash alarm, and [31 manoeuvres](docs/31-scripted-manoeuvres.md) as a Lua script: tuning tests, figures, training |
| **Ground station** | [one browser page](docs/30-ground-station.md): flight display, the quad in 3D with its [live gyro](docs/30-ground-station.md#gyro-and-3d-view), predicted flight line over the video, map, HUD, recording and replay, [blackbox analysis with all flights so far](docs/30-ground-station.md#all-flights-in-one-list), config check, battery logbook. Data from the Pocket over USB or from Liftoff |
| **Update tab** | [radio and quads from the browser](docs/30-ground-station.md#update-radio-and-quads-from-the-browser): choose the SD card, Flash; compare and write a quad's settings over USB. With backup, log, way back and a warning when the repo has something newer |
| **Built-in simulator** | [in the same page](docs/30-ground-station.md#built-in-simulator): five courses, a cube and three [RaceGOW tracks](docs/30-ground-station.md#racegow-tracks) for the whoop, your own track as a file, two craft, lap times and a ghost to race |
| **DJI camera, object detection** | [the live picture of a DJI drone](docs/40-object-detection.md) in the same page, cars and people found and followed in any picture at one click, [videos counted](docs/40-object-detection.md#video-analysis) with statistics |
| **AI control** | [an AI that steers](docs/34-ai-pilot.md): follows a gate, a colour or an object you mark, remembers where the gates stand, gets faster by practising, or flies as a trained network. An LLM can give it orders over an API |
| **Numbers** | [all test results with charts](docs/37-test-results.md), [this and sixteen other AI drone projects compared](docs/39-projects-compared.md), [tuning report](docs/31-scripted-manoeuvres.md#tuning-report-from-the-blackbox) from the blackbox, flight logs of the [Velox](docs/32-velox-flight-log-2026-12-27.md) and the [Meteor75](docs/36-meteor75-flight-log-2026-12-29.md), [flight math](docs/24-flight-math.md), [noise and filters](docs/25-noise-and-filters.md) |
| **Video** | [analog 5.8 GHz](docs/17-video.md) on laptop, phone and [Meta Quest 2](docs/18-mixed-reality-quest.md), 59 ms from camera to browser |

### The whole loop on one poster

[![Line map of the whole project: from the stick through the radio to the motors, the picture back to the eyes and to the AI in the browser](docs/images/system-map.png)](docs/35-system-map.md)

Every part and what travels between them. [Explained station by station](docs/35-system-map.md) · [with links](https://subraumkontinuum.github.io/fpv-5inch-build/images/system-map.svg) · [PDF to print, A2](docs/system-map.pdf)

**The pilot always wins.** The AI steers only while the pilot allows it (switch SB, or key B in the simulator), at most 30 %, and any stick takes over at once. On a real quad the throttle stays with the pilot.

## The AI pilot

Inspired by [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha): his tiny whoop flies through gates by itself and races him. His videos are where the idea for this part came from.

![Page with the built-in simulator, the trained network is flying](docs/images/ground-station-game.png)

| Pilot | How it flies | Oval, Angle | Oval, Acro |
|---|---|---|---|
| **Rules** | finds the gates in the picture, remembers where they stand, flies through their middle | 40.8 s | 40.8 s |
| **Rules, practised** | the same, after it changed its own values a few times and kept what was faster and clean | **26.3 s** | **22.3 s** |
| **Trained network** | learned from a teacher in a simulator, half an hour on two CPU cores; nobody told it how to fly. One network for each flight mode | 28.8 s | 28.7 s |

![Flight paths of the trained network on all five courses and what it sees](docs/images/ai-network-flights.png)

| Practising: lap time over the tries | Also on the phone |
|---|---|
| ![Curve: lap time falls from 10.4 to 6.2 seconds](docs/images/ground-station-practise.png) | <img src="docs/images/ground-station-game-mobile.png" alt="Built-in simulator on a phone" width="260"> |

Practised after ten to twelve tries; every run learns differently. In Acro the AI may lean further, so it is faster. Everything here is the simulator.

**It remembers the gates.** The page keeps a map of every gate it has seen and flies on when one leaves the picture, when the picture breaks off or comes late, and leans against the wind. On 60 flights over courses it had never seen, with wind, a broken picture and late sticks, 58 were clean; without the memory 32 ([how and all numbers](docs/34-ai-pilot.md#gate-memory)).

![The same unknown course with wind, a broken and late picture: lost after three gates without memory, all ten with it](docs/images/ai-gate-memory.png)

**It finds its own place.** The whoop has no GPS and no height sensor. So the page works out where it is from the sticks that were sent and from the gates in the picture, 2 cm exact at the gate, even with a noisy analog picture. 114 of 120 flights over courses it had never seen were clean, without being told place, height or speed; in the simulator so far ([how and all numbers](docs/34-ai-pilot.md#own-place-from-the-picture)).

![One flight from above: where it really flew and where the filter believed it was](docs/images/ai-own-place.png)

**The cube.** Saqoosha's tube cube in its real size, for the Meteor75 indoors: 61 cm wide, in on one side and out on the next. The network flies it lap after lap without touching a pipe, **1.6 s** a lap ([try it](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=cube-spin), [how](docs/30-ground-station.md#the-cube)). Next: build it for real ([parts](docs/34-ai-pilot.md#building-the-real-cube)) and let the whoop fly.

![The network flies through the cube](docs/images/ai-cube-flying.webp)

**RaceGOW at home.** Three tracks of the living-room race for whoops, to fly by hand or against a ghost that knows the line; other tracks open as a file ([try track 2](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-2), [how](docs/30-ground-station.md#racegow-tracks)).

![RaceGOW tracks 1, 2 and 7 in 3D with the line through them](docs/images/racegow-tracks.png)

![The line pilot flies track 2, seen from the whoop](docs/images/racegow-flying.webp)

**Where does this stand among others?** [Seventeen AI drone projects compared](docs/39-projects-compared.md): ahead are those whose AI has flown for real. This one is 7th, the first of those in a simulator only; around the AI it offers more than the others.

Next: the first steering test on the real whoop with its props off, gates in Liftoff, longer training on the homelab GPU ([stages and safety rules](docs/34-ai-pilot.md), [lessons learned](docs/34-ai-pilot.md#lessons-learned), [train it yourself](docs/34-ai-pilot.md#training-on-the-homelab)).

## The ground station

![Head-up display over the simulator picture, with the predicted flight line](docs/images/ground-station-hud.png)

| Follow an object: draw a box, it stays on it | Blackbox log of a real hover test |
|---|---|
| ![The AI follows a marked toy car](docs/images/ground-station-ai-copilot.png) | ![Blackbox tab: findings, battery, motor balance, charts](docs/images/ground-station-blackbox.png) |

**Cars and people from above.** The page takes the stream of a DJI drone, finds and follows what is in the picture, and counts it in your own videos ([how](docs/40-object-detection.md), [try the example](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html)):

![City traffic from above with a box around every motorbike, car and pedestrian](docs/images/detection-traffic.webp)

**With your own radio:** open [`tools/live_telemetry.html`](tools/live_telemetry.html) or the [website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html) in Chrome or Edge, Pocket on USB, **Connect radio**. No Python needed; Windows needs a [driver fix](docs/30-ground-station.md#windows-driver-for-the-pocket) for the Pocket once. For Liftoff and other browsers: `python tools/live_telemetry.py` ([all ways](docs/30-ground-station.md)).

*The toy car is a drawn test video, everything else is a real run or a real log. All pictures are made by [`site-tools/screenshots.py`](site-tools/screenshots.py) and [`site-tools/network_plot.py`](site-tools/network_plot.py).*

## The quads

<!-- hangar:readme -->
| | **Velox 5in** | **Argus 5in** | **Meteor75 Pro II** |
|---|---|---|---|
| Origin | **self-built** from parts | **self-built** from parts | bought ready to fly (BNF) |
| Frame | AxisFlying Manta 5 SE V2 DC (deadcat) | Manta 5 SE V2 DC (deadcat), same frame | 75 mm whoop frame with ducts |
| Stack | T-Motor Velox F7 SE + Velox V70A | Argus ECO F722 + Argus ECO 60A | Matrix 1S 5IN1 II (FC, 12 A ESC, ELRS, VTX, OSD on one board) |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, 1750 KV | BETAFPV 1102 (2026), 21000 KV |
| Video | TBS Unify Pro32 DP + HGLRC L2, analog | Smurfs V2 + 1200 TVL, analog | onboard 25–400 mW VTX (run at 25 mW) + Air Camera, analog |
| GPS | HGLRC M100-5883 with compass | GPS under the GoPro mount (model not published) | none |
| Weight | **470 g** (measured) without battery, **676 g** (measured) ready to fly | 448 g (spec) without battery, ≈ 654 g (with the same 206 g pack) ready to fly | 28 g without battery, ≈ 45 g (680 mAh pack, estimate) ready to fly |
| Performance | ≈ 10 : 1 thrust-to-weight, ≈ 150 km/h, ≈ 12 min hover (measured) | ≈ 140–150 km/h (review) | ≈ 85 km/h, 6–11 min on 680 mAh (review / maker) |
| Taming dial (S1) | 50 → 100 % throttle | 55 → 100 % throttle | 50 → 100 % throttle |
| Legal (EU) | A3 (privately built, > 250 g) | A3 (privately built, > 250 g) | under 250 g with camera: registration and insurance ([rules](docs/33-meteor75-pro-ii.md#rules)) |
| Status | **flying**, tamed, hover test done | parts arriving soon | set up and first flights 2026-12-29 |
| Docs | [parts](docs/03-velox-parts.md) · [wiring](docs/04-velox-wiring.md) · [Betaflight](docs/05-velox-betaflight.md) · [taming](docs/06-velox-taming-the-beast.md) | [parts](docs/09-argus-parts.md) · [wiring](docs/10-argus-wiring.md) · [Betaflight](docs/11-argus-betaflight.md) · [first flight](docs/12-argus-first-flight.md) | [setup, radio, charging, tuning](docs/33-meteor75-pro-ii.md) |
<!-- /hangar:readme -->

All of them share the radio, one switch layout, the [base configuration](config/shared/base-both-quads.txt), the [OSD layout](config/shared/osd-layout.txt) and an analog video receiver (Skydroid) for phone, PC and Quest. After the setup, speed and feel are changed only on the radio. More: [hangar with comparison](docs/29-hangar.md#comparison).

| | Velox 5in | Argus 5in |
|---|---|---|
| System | ![Velox system overview](docs/images/system-overview.png) | ![Argus system overview](docs/images/argus-system-overview.png) |
| Wiring | ![Velox wiring schematic](docs/images/velox-wiring-schematic.png) | ![Argus wiring schematic, planned](docs/images/argus-wiring-schematic.png) |
| Connection list | [wiring-diagram.html](hardware/velox-5in/wiring-diagram.html) | [wiring-diagram.html](hardware/argus-5in/wiring-diagram.html) (planned) |

## Status (2026-12-31)

| | Now | Next |
|---|---|---|
| **Velox 5in** | flying, tamed, always in Angle; hover test done, current sensor calibrated | field day: GPS Rescue, tuning report |
| **Meteor75 Pro II** | arrived, set up and flown on the same day; Acro on a switch ([first pictures and numbers](docs/33-meteor75-pro-ii.md)) | check that the drift is gone, then Acro |
| **Argus 5in** | parts arriving | build on Betaflight 2026.12 with a hold button |
| **Ground station** | connected to the real Pocket, sticks live, video at 59 ms; radio and quads updated from the page; object detection and video analysis | telemetry of the whoop in flight, first stream from the DJI drone, first real update |
| **AI** | flies every course of the built-in simulator and holds a whoop in place from its camera picture and flies courses without being told its position; Liftoff connected. **Not flown on a real quad yet** | hold position: watch only, then props off, then hover |

In order, with everything that is open: [plan](docs/26-roadmap.md).

## Use this for your own quad

1. [Tools](docs/01-tools-and-materials.md) and [regulations](docs/02-regulations.md) first: registration, insurance, competence certificate.
2. **Build** along the six docs, parts → [frame](docs/38-manta-assembly.md) → wiring → Betaflight → first flight → troubleshooting → lessons: [Velox](docs/03-velox-parts.md) or [Argus](docs/09-argus-parts.md). Pad names differ between flight controllers; do not paste a CLI backup blindly.
3. **Start tamed:** [taming the beast](docs/06-velox-taming-the-beast.md), then the [taming dial](docs/15-radio.md#step-7-the-taming-dial-s1).
4. **Radio:** copy the [EdgeTX files](config/edgetx/README.md) to the SD card, try the [manoeuvres](docs/31-scripted-manoeuvres.md) in the simulator first.
5. **Before every flight:** the [checklist](docs/19-preflight-checklist.md).

## How this repo is organised

The docs follow the project from the workbench to the air. The same on the [website](https://subraumkontinuum.github.io/fpv-5inch-build/) or [on one long page](docs/all-in-one.md).

| Part | Docs |
|---|---|
| **Start** | [35 The whole loop (poster)](docs/35-system-map.md) · [37 Test results](docs/37-test-results.md) · [39 AI drones compared](docs/39-projects-compared.md) · [All docs on one page](docs/all-in-one.md) |
| **0 · Before you start** | [01 Tools, materials, screws](docs/01-tools-and-materials.md) · [02 Regulations](docs/02-regulations.md) |
| **1 · Velox 5in** | [03 Parts](docs/03-velox-parts.md) · [38 Frame assembly](docs/38-manta-assembly.md) · [04 Wiring](docs/04-velox-wiring.md) · [05 Betaflight](docs/05-velox-betaflight.md) · [06 Taming the beast](docs/06-velox-taming-the-beast.md) · [07 Troubleshooting](docs/07-velox-troubleshooting.md) · [08 Lessons learned](docs/08-velox-lessons-learned.md) · [32 Flight log](docs/32-velox-flight-log-2026-12-27.md) |
| **2 · Argus 5in** | [09 Parts](docs/09-argus-parts.md) · [10 Wiring](docs/10-argus-wiring.md) · [11 Betaflight](docs/11-argus-betaflight.md) · [12 First flight](docs/12-argus-first-flight.md) · [13 Troubleshooting](docs/13-argus-troubleshooting.md) · [14 Lessons learned](docs/14-argus-lessons-learned.md) |
| **2b · Meteor75 Pro II** | [33 Setup, flying, charging](docs/33-meteor75-pro-ii.md) · [36 Flight log](docs/36-meteor75-flight-log-2026-12-29.md) |
| **3 · Shared radio and video** | [15 Radio (Pocket)](docs/15-radio.md) · [16 Taming dial (radio)](docs/16-tuning-betaflight-vs-radio.md) · [17 Video](docs/17-video.md) · [18 Meta Quest](docs/18-mixed-reality-quest.md) |
| **4 · Flying** | [19 Preflight checklist](docs/19-preflight-checklist.md) · [20 Field cheat sheet](docs/20-field-cheat-sheet.md) |
| **5 · Upgrades and extras** | [21 Firmware 2026.12](docs/21-firmware-update.md) · [30 Ground station (PC)](docs/30-ground-station.md) · [31 Scripted manoeuvres](docs/31-scripted-manoeuvres.md) · [34 AI control](docs/34-ai-pilot.md) · [40 DJI camera, object detection](docs/40-object-detection.md) |
| **6 · Deep dive** | [22 Why these parts](docs/22-why-these-parts.md) · [23 Signal flow](docs/23-signal-flow.md) · [24 Flight math](docs/24-flight-math.md) · [25 Noise and filters](docs/25-noise-and-filters.md) |
| **7 · Outlook** | [26 Plan and open items](docs/26-roadmap.md) |
| **Reference** | [27 Manuals](docs/27-manuals.md) · [28 Glossary](docs/28-glossary.md) · [29 Hangar](docs/29-hangar.md) |

```
docs/                 the guide, also the website
config/               releases.yml: versions of radio files and quad settings · quads.yml · shared/ base setup, OSD, blackbox · velox-5in/ · argus-5in/ · meteor75-pro-ii/
                      edgetx/ Pocket models and manoeuvre script · liftoff/ telemetry file
data/                 hangar.yml: numbers of every aircraft · results.yml: numbers of every test · projects.yml: points of other projects; tables and charts are written from them
hardware/             wiring diagrams (HTML) and pad photos
tools/                ground station and PC tools
ai/                   training simulators, learning, the trained network
site-tools/           website, tests, generators, screenshots
```

### Tools

`pip install -r tools/requirements.txt`

| Tool | Use |
|---|---|
| [live_telemetry.html](tools/live_telemetry.html) | the ground station page, also alone in Chrome or Edge |
| [live_telemetry.py](tools/live_telemetry.py) | serves the page with data from the Pocket or Liftoff (`--liftoff`), writes a CSV log, `--vjoy` lets the AI steer Liftoff |
| [Setup Liftoff AI.bat](tools/setup_liftoff.ps1), Install Liftoff tracks.bat, Record Liftoff.bat, [Low latency video.bat](tools/low_latency_video.ps1), Check COM ports.bat | Windows, by double-click: set up Liftoff and the AI · tracks with orange gates for the AI · record the Liftoff quad for training · FPV picture alone without a buffer · why a port does not open |
| [Ground station.bat](docs/40-object-detection.md#the-camera-of-a-dji-drone) | double-click: the page with the DJI stream, needs only Python |
| [detect.py](tools/detect.py), [get_models.py](tools/get_models.py), [rtmp_server.py](tools/rtmp_server.py) | [object detection](docs/40-object-detection.md#command-line) without the page: receiver, files, RTSP, YouTube; picture for the Quest · fetch the models · take a stream |
| [ai/homelab.sh](ai/README.md) | trains the AI network: sets up, trains, measures, exports; run it again to continue |
| [ai_bridge.py](tools/ai_bridge.py), [mcp_server.py](tools/mcp_server.py) | Pocket + AI → virtual joystick; [LLM access](docs/34-ai-pilot.md#stage-6-an-llm-on-top) over MCP |
| [tuning_report.py](tools/tuning_report.py), [bbl_summary.py](tools/bbl_summary.py), [flight_model.py](tools/flight_model.py) | step and frequency response, hover point, voltages and current from a blackbox log; thrust, motor lag and battery sag for the simulators |
| [flight_calc.py](tools/flight_calc.py), [fpv_view.py](tools/fpv_view.py) | thrust-to-weight, top speed, flight time; analog video on a PC with OpenCV |

## Journey

| Date | Milestone |
|---|---|
| 2026-11-29 | Velox: motors, ESC, FC and camera soldered |
| 2026-12-22 | Velox: everything wired, Betaflight set up (modes, failsafe, GPS Rescue, VTX) |
| 2026-12-24 | Velox: first flight far too wild, tamed the same day. Published as this repo |
| 2026-12-25 | Object detection on the analog feed, at first as a project of its own |
| 2026-12-26 | Pocket setup with the taming dial for both quads, OSD layout v2, deep dives, Argus 5in added. FPV feed running in the Meta Quest 2 |
| 2026-12-27 | Ground station in the browser, 31 scripted manoeuvres on the radio, tuning report, Argus hold button and Betaflight 2026.12 plan |
| 2026-12-28 | First hover log analysed, current sensor calibrated; ground station with flight line, HUD, replay and Liftoff; Meteor75 Pro II chosen as the third quad; AI copilot, vJoy bridge, radio path and LLM access; tests on every push |
| 2026-12-29 | Built-in simulator in the page; the AI flies its five courses, practises on its own, and trained networks for Angle, Acro and the cube fly too. **Meteor75 arrives and flies the same day**, the Pocket talks to the page, video delay measured |
| 2026-12-30 | After the first AI flights in Liftoff: a network for late sticks, a memory for the gates, a flight model measured in the quads' own logs. The page holds a whoop in place from its camera picture (simulator) |
| 2026-12-31 | RaceGOW tracks, live gyro, radio and quads updated from the browser; the camera of the DJI drone and [object detection](docs/40-object-detection.md) move into this repo, every blackbox flight in one list; [seventeen projects compared](docs/39-projects-compared.md) |

Every change: [changelog](CHANGELOG.md).

## Contributing

Questions about the build or errors in the docs: open an [issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues/new/choose). Tests run on every push: [radio models and script, AI bridge, simulators, tables and links](.github/workflows/tests.yml); when the page or the AI changes also [the page in a headless browser](.github/workflows/ground-station.yml) (you, the AI and the network fly every course). The website is built from `docs/` with MkDocs Material (`pip install "mkdocs<2" mkdocs-material`, `mkdocs serve`).

## Credits

- **[groundbrain](https://github.com/starman-tech/groundbrain)** and **[vision-autopilot](https://github.com/premshyam/vision-autopilot)** for the idea of holding a whoop in place from its analog picture ([more projects](docs/34-ai-pilot.md#similar-projects)).
- **[Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha)** for the idea of the AI pilot: a small network that sees only the gates and learned to fly in a simulator. Thank you for the inspiration and the kind words! The code here is written from scratch, not taken from his project.
- **[RaceGOW](https://racegow.kwayzu.com/)** and the designers of its tracks (Sabj, AyyyKayyy), **GeddyV** for the [track visualizer](https://racegow.geddyv.lt/), [DanLeonti](https://github.com/DanLeonti/velocidrone-racegow6-track2) and [WebFPVSimulator](https://github.com/Mathew-Harvey/WebFPVSimulator) for publishing the layouts.

## Safety

- Mount props only for flying; do all tests and configuration with props off.
- Know your emergency stop: SA to 1000 ([which way is that?](docs/15-radio.md#switches-target-layout-every-model)).
- Plug in the **battery first**, then USB. The FC reboots after every save.
- 5" quads only in subcategory A3: far from people, with a spotter. The whoop flies indoors ([regulations](docs/02-regulations.md)).

## License

[MIT](LICENSE). Use the docs, configs and scripts for your own builds. Fly at your own risk.
