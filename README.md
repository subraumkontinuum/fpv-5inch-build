# FPV hangar: self-built 5" quads, a whoop, a browser ground station and AI control

![Betaflight](https://img.shields.io/badge/Betaflight-4.5.1%20%7C%202026.12-yellow) ![EdgeTX](https://img.shields.io/badge/EdgeTX-2.10%20%2B%20Lua-purple) ![ExpressLRS](https://img.shields.io/badge/ExpressLRS-2.4%20GHz-blue) ![Video](https://img.shields.io/badge/video-analog%205.8%20GHz-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green) [![Docs](https://img.shields.io/badge/docs-website-orange)](https://subraumkontinuum.github.io/fpv-5inch-build/) ![Last commit](https://img.shields.io/github/last-commit/subraumkontinuum/fpv-5inch-build) [![Tests](https://github.com/subraumkontinuum/fpv-5inch-build/actions/workflows/tests.yml/badge.svg)](https://github.com/subraumkontinuum/fpv-5inch-build/actions/workflows/tests.yml) [![Release](https://img.shields.io/github/v/release/subraumkontinuum/fpv-5inch-build)](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)

A hobby FPV project documented from the workbench to the air: **two self-built 5" 6S quads** (Velox 5in, Argus 5in) and a **Meteor75 Pro II** 1S whoop, all flown with **one RadioMaster Pocket**, one switch layout and the same **taming dial**. Around them grew software: Lua manoeuvres on the radio, a **ground station in the browser**, and **AI control**: an AI that steers the quad (in the Liftoff simulator and on the real quad through the radio), on the way to a whoop that flies through gates by itself. The pilot can always take over.

Everything is in English, tested on every push, and also readable as a **[docs website](https://subraumkontinuum.github.io/fpv-5inch-build/)**. Downloads (ground station, radio SD card files, Betaflight configs) come with each [release](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest).

| Part | What you get |
|---|---|
| **Build** | parts with prices, wiring schematics, Betaflight setup, troubleshooting and lessons learned for each quad |
| **Fly safely** | a very tame base config, a stepless **taming dial** on the radio (50 → 100 %), preflight checklist and field cheat sheet |
| **Radio** | ready-made **EdgeTX models** for the Pocket (battery warnings, callouts) and a Lua script with **31 manoeuvres**: tuning tests, figures, training |
| **Ground station** | one browser page, from the Pocket over USB or the **Liftoff** simulator: flight display with predicted flight line, map, home arrow, voice, recording and **replay**, **HUD**, offline; blackbox analysis, config check, battery logbook, video latency ([how](docs/30-ground-station.md)) |
| **AI control** | the AI steers roll, pitch and yaw, three ways: a **copilot** that follows a colour marker, a gate or a marked object (an RC car) and gets faster by practising in the built-in simulator; a **trained network** that learned to fly from scratch and sees only the gate colour (one comes with the page, `ai/homelab.sh` trains better ones); and an **LLM agent** that gives commands over an API and MCP server (follow this, fly that manoeuvre, stop). Output to **Liftoff** through a virtual joystick or to the **real quad** through the radio. Always capped (30 %), only with SB down, throttle stays with the pilot, any stick takes over at once ([how](docs/34-ai-pilot.md)) |
| **Tuning and numbers** | blackbox test settings, a **tuning report** (step and frequency response), analysed [flight logs](docs/32-velox-flight-log-2026-12-27.md), flight math with measured hover current, noise and filters |
| **Video** | analog 5.8 GHz on laptop, phone and Meta Quest 2 |

**Where to start:** [what is planned and in which order](docs/35-plan.md) · [all docs on one page](docs/all-in-one.md) · [fly the built-in simulator, also against the AI](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play)

## Screenshots

**Ground station in the browser** ([how](docs/30-ground-station.md)): FPV video with the predicted flight line, flight display, live values, GPS map, sticks, charts and the manoeuvre card, here with the SQUARE manoeuvre running.

![Ground station: live telemetry page in the browser](docs/images/live-telemetry.png)

**Try it without a quad:** [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html) on the docs website simulates a quad (values, map, manoeuvres; the Video button uses your own webcam). For the real thing in Chrome or Edge: open [`tools/live_telemetry.html`](tools/live_telemetry.html) and press **Connect radio** with the Pocket on USB, no Python needed; or `python tools/live_telemetry.py --port COM5`, or `--liftoff` for the simulator ([ground station](docs/30-ground-station.md)).

| Full-screen HUD over the video | Same page on a phone |
|---|---|
| ![HUD over the FPV video](docs/images/ground-station-hud.png) | ![Ground station on a phone](docs/images/live-telemetry-mobile.png) |

| AI following a toy car (object mode, test picture) ([how](docs/30-ground-station.md#ai-control)) | Whoop simulator: flight paths and what the network sees ([AI pilot](docs/34-ai-pilot.md)) |
|---|---|
| ![AI following a marked toy car](docs/images/ground-station-ai-copilot.png) | ![Simulator: baseline flights and gate masks](docs/images/ai-baseline-eval.png) |

| Tuning report: step response ([how](docs/31-scripted-manoeuvres.md#tuning-report-from-the-blackbox)) | Tuning report: frequency response |
|---|---|
| ![Tuning report: step response](docs/images/tuning-report-step.png) | ![Tuning report: frequency response](docs/images/tuning-report-frequency.png) |

**Tools in the same page** ([what each tab does](docs/30-ground-station.md#more-tools-in-the-same-page)): blackbox analysis of a real log (hover test 2026-12-27, before the current calibration), config check of the Velox `diff all`, battery logbook.

![Blackbox tab: findings, flight and battery data, motor balance, charts](docs/images/ground-station-blackbox.png)

| Config check | Battery logbook |
|---|---|
| ![Config check with the Velox diff](docs/images/ground-station-config-check.png) | ![Battery logbook](docs/images/ground-station-batteries.png) |

*Live screenshots made with test data and a drawn test picture instead of the real camera; on the field the map shows satellite imagery or a street map. All screenshots are made by [`site-tools/screenshots.py`](site-tools/screenshots.py).*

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
| Status | **flying**, tamed, hover test done | parts arriving soon | chosen 2026-12-28, not here yet |
| Docs | [parts](docs/03-velox-parts.md) · [wiring](docs/04-velox-wiring.md) · [Betaflight](docs/05-velox-betaflight.md) · [taming](docs/06-velox-taming-the-beast.md) | [parts](docs/09-argus-parts.md) · [wiring](docs/10-argus-wiring.md) · [Betaflight](docs/11-argus-betaflight.md) · [first flight](docs/12-argus-first-flight.md) | [setup, radio, charging, tuning](docs/33-meteor75-pro-ii.md) |
<!-- /hangar:readme -->


**Shared by all:** RadioMaster Pocket (ExpressLRS 2.4 GHz LBT, [quick setup](docs/15-radio.md#quick-setup-hardly-touching-the-radio) with [ready-made models](config/edgetx/README.md)), CNHL 6S 1300 mAh packs, Skydroid 5.8G OTG receiver for phone, PC and Meta Quest 2 ([video](docs/17-video.md), [Quest](docs/18-mixed-reality-quest.md)), the same Betaflight base configuration ([`base-both-quads.txt`](config/shared/base-both-quads.txt)) and [OSD layout](config/shared/osd-layout.txt), very tame by default; once the taming dial works, speed and feel are changed only on the radio; [checklist](docs/19-preflight-checklist.md) and [cheat sheet](docs/20-field-cheat-sheet.md). All gear: [hangar](docs/29-hangar.md).

**Status (2026-12-28)**

- **Velox 5in:** flying, tamed, always in Angle; hover test done (8.5 min per pack, current sensor calibrated) ([log analysis](docs/32-velox-flight-log-2026-12-27.md))
- **Argus 5in:** parts arriving; build planned on Betaflight 2026.12 with a hold button
- **Meteor75 Pro II:** ordered with packs and charger; setup ready ([guide](docs/33-meteor75-pro-ii.md))
- **Ground station and AI control:** built and tested (copilot, learned network, LLM API); Liftoff runs through the vJoy bridge with telemetry and the game picture in the page, copilot steering is next; the direct USB link to the Pocket still reports the COM port as busy ([connection problems](docs/30-ground-station.md#connection-problems))
- **Next:** fix the port, test the copilot in Liftoff, train the network on the homelab, then the Meteor75 indoors ([plan](docs/35-plan.md))

| | Velox 5in | Argus 5in |
|---|---|---|
| System | ![Velox system overview](docs/images/system-overview.png) | ![Argus system overview](docs/images/argus-system-overview.png) |
| Wiring | ![Velox wiring schematic](docs/images/velox-wiring-schematic.png) | ![Argus wiring schematic, planned](docs/images/argus-wiring-schematic.png) |
| Schematic with connection list | [velox-5in/wiring-diagram.html](hardware/velox-5in/wiring-diagram.html) | [argus-5in/wiring-diagram.html](hardware/argus-5in/wiring-diagram.html) (planned) |

**All aircraft compared** (weight, speed, flight time, video, cost): [hangar](docs/29-hangar.md#comparison).

*Control coral, video teal, sensors and data purple, power amber; dashed = telemetry and logs ([signal flow](docs/23-signal-flow.md)). More pictures: [OSD](docs/05-velox-betaflight.md#osd), [switches](docs/15-radio.md#switches-target-layout-every-model), [taming dial](docs/16-tuning-betaflight-vs-radio.md#summary-and-decision), [frame top view](docs/04-velox-wiring.md#power), [video chain](docs/17-video.md#signal-chain), [hangar](docs/29-hangar.md).*

**New here? Scroll through [the whole project on one page](docs/all-in-one.md)**, every doc from top to bottom.

## Journey

| Date | Milestone |
|---|---|
| 2026-11-29 | Velox: motors, ESC, FC and camera soldered |
| 2026-12-22 | Velox: everything wired, Betaflight set up (modes, failsafe, GPS Rescue, VTX) |
| 2026-12-24 | Velox: first flight far too wild, tamed the same day. Published as this repo |
| 2026-12-25 | Object detection on the analog feed ([fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection)) |
| 2026-12-26 | Pocket setup with the taming dial for both quads, OSD layout v2, deep dives, Argus 5in added. FPV feed running in the Meta Quest 2 |
| 2026-12-27 | Ground station in the browser, 31 scripted manoeuvres on the radio, tuning report, Argus hold button and Betaflight 2026.12 plan |
| 2026-12-28 | First hover log analysed, current sensor calibrated, two-stage battery warning; ground station with flight line, HUD, replay and Liftoff; Meteor75 Pro II whoop chosen as the third quad; AI copilot (marker, gate, object), vJoy bridge for Liftoff, whoop simulator with PPO training; AI stages 3, 5, 6 built (radio path, policy in the page, LLM API with MCP), tests on every push, first release |

## Use this for your own quad

1. Get the [tools](docs/01-tools-and-materials.md) together and sort out the [regulations](docs/02-regulations.md) (registration, insurance, competence certificate) before anything flies.
2. **Build:** both quads have the same six docs, parts → wiring → Betaflight → first flight → troubleshooting → lessons: [Velox 03–08](docs/03-velox-parts.md) or [Argus 09–14](docs/09-argus-parts.md). Pad names differ between flight controllers; do not paste a CLI backup blindly.
3. Start tamed: [taming the beast](docs/06-velox-taming-the-beast.md) and the [taming dial](docs/15-radio.md#step-7-the-taming-dial-s1).
4. Before every flight: [preflight checklist](docs/19-preflight-checklist.md); in the field: the printable [cheat sheet](docs/20-field-cheat-sheet.md).
5. Radio: copy the [EdgeTX files](config/edgetx/README.md) to the Pocket's SD card; try the [manoeuvres](docs/31-scripted-manoeuvres.md) in the simulator first.
6. Tools: `pip install -r tools/requirements.txt`, then see the [tools table](#tools) below.

**Everything in one picture:**

![All hardware and software, from the motors to the script and the screen](docs/images/full-system.png)

## How this repo is organised

The docs follow the project from the workbench to the air. Each part also has its own menu section on the [docs website](https://subraumkontinuum.github.io/fpv-5inch-build/).

| Part | Docs |
|---|---|
| **Start** | [All docs on one page](docs/all-in-one.md) |
| **0 · Before you start** | [01 Tools, materials, screws](docs/01-tools-and-materials.md) · [02 Regulations](docs/02-regulations.md) |
| **1 · Velox 5in** | [03 Parts](docs/03-velox-parts.md) · [04 Wiring](docs/04-velox-wiring.md) · [05 Betaflight](docs/05-velox-betaflight.md) · [06 Taming the beast](docs/06-velox-taming-the-beast.md) · [07 Troubleshooting](docs/07-velox-troubleshooting.md) · [08 Lessons learned](docs/08-velox-lessons-learned.md) |
| **2 · Argus 5in** | [09 Parts](docs/09-argus-parts.md) · [10 Wiring](docs/10-argus-wiring.md) · [11 Betaflight](docs/11-argus-betaflight.md) · [12 First flight](docs/12-argus-first-flight.md) · [13 Troubleshooting](docs/13-argus-troubleshooting.md) · [14 Lessons learned](docs/14-argus-lessons-learned.md) |
| **2b · Meteor75 Pro II** | [33 Setup, radio, charging, tuning](docs/33-meteor75-pro-ii.md) |
| **3 · Shared radio and video** | [15 Radio (Pocket, both quads)](docs/15-radio.md) · [16 Taming dial (radio)](docs/16-tuning-betaflight-vs-radio.md) · [17 Video](docs/17-video.md) · [18 Meta Quest](docs/18-mixed-reality-quest.md) |
| **4 · Flying** | [19 Preflight checklist](docs/19-preflight-checklist.md) · [20 Field cheat sheet](docs/20-field-cheat-sheet.md) |
| **5 · Upgrades and extras** | [21 Firmware 2026.12](docs/21-firmware-update.md) · [30 Ground station (PC)](docs/30-ground-station.md) · [31 Scripted manoeuvres](docs/31-scripted-manoeuvres.md) · [32 Velox flight log 2026-12-27](docs/32-velox-flight-log-2026-12-27.md) · [34 AI control](docs/34-ai-pilot.md) |
| **6 · Deep dive** | [22 Why these parts](docs/22-why-these-parts.md) · [23 Signal flow](docs/23-signal-flow.md) · [24 Flight math](docs/24-flight-math.md) · [25 Noise and filters](docs/25-noise-and-filters.md) |
| **7 · Outlook** | [26 Roadmap](docs/26-roadmap.md) · [35 Plan: everything in order](docs/35-plan.md) |
| **Reference** | [27 Manuals](docs/27-manuals.md) · [28 Glossary](docs/28-glossary.md) · [29 Hangar](docs/29-hangar.md) |

### Repository layout

```
docs/                 the guide (01–35, all-in-one.md), also the website
config/
  shared/             base-both-quads.txt (very tame), radio-taming-unlock.txt, osd-layout.txt, blackbox-test.txt
  velox-5in/          CLI backup 4.5.1, setup file for 2026.12
  argus-5in/          planned ports (2026.12), hold modes, stock and final diff (after the build)
  meteor75-pro-ii/    CLI setup for the whoop (switch layout, 1S battery, failsafe)
data/hangar.yml       numbers of every aircraft; the comparison tables are written from it
  edgetx/             Pocket models (MODELS/), manoeuvre script (SCRIPTS/TELEMETRY/mnvr.lua)
  liftoff/            TelemetryConfiguration.json for the simulator
hardware/velox-5in/   wiring diagram (HTML) and pad photos
hardware/argus-5in/   wiring diagram (HTML, planned), build photos to come
ai/                   AI pilot: training simulators, learning (homelab.sh), trained network
tools/                bbl_summary.py, tuning_report.py, flight_calc.py, fpv_view.py, live_telemetry.py + .html (+ app manifest, sw.js, icons)
site-tools/           website build hook, EdgeTX model generator, footers, plot and diagram scripts
```

### Tools

| Tool | Use |
|---|---|
| [tools/bbl_summary.py](tools/bbl_summary.py) | blackbox log summary (hover point, voltages, current) |
| [tools/flight_calc.py](tools/flight_calc.py) | flight math: thrust-to-weight, top speed, flight time ([flight math](docs/24-flight-math.md)) |
| [tools/fpv_view.py](tools/fpv_view.py) | analog FPV feed on a PC with OpenCV |
| [tools/tuning_report.py](tools/tuning_report.py) | tuning report from a blackbox log: step and frequency response, coupling, noise, hints ([how](docs/31-scripted-manoeuvres.md#tuning-report-from-the-blackbox)) |
| [tools/live_telemetry.html](tools/live_telemetry.html) | ground-station page; opened directly in Chrome/Edge it connects to the Pocket itself (Web Serial), on the website it starts as a demo. Live tab, recording and replay, HUD; tabs for blackbox analysis, config check, battery logbook, video latency |
| [tools/live_telemetry.py](tools/live_telemetry.py) | serves the ground-station page with data from the Pocket over USB or from Liftoff (`--liftoff`), writes a CSV log; `--vjoy` starts the AI bridge ([how](docs/30-ground-station.md)) |
| [tools/setup_liftoff.ps1](tools/setup_liftoff.ps1) | Windows setup for Liftoff + AI copilot (double-click `Setup Liftoff AI.bat`): Python packages, Liftoff telemetry file, vJoy check, start script and desktop shortcut |
| [tools/mcp_server.py](tools/mcp_server.py) | AI pilot stage 6: MCP server for an LLM agent (Hermes with Strata, Claude): telemetry, copilot mode and target, manoeuvres; never the sticks ([how](docs/34-ai-pilot.md#stage-6-an-llm-on-top)) |
| [tools/ai_bridge.py](tools/ai_bridge.py) | AI pilot stage 2: Pocket joystick + copilot steering → vJoy for Liftoff, pilot always overriding ([how](docs/34-ai-pilot.md#stage-2-liftoff-with-the-vjoy-bridge)) |
| [ai/](ai/README.md) | two training simulators (the page's built-in one, a whoop), learning from a teacher and on its own (PPO), one command for the homelab, a trained network ([how](docs/34-ai-pilot.md#the-network-for-the-built-in-simulator)) |

## Contributing

Questions about the build or errors in the docs: open an [issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues/new/choose). The docs website is built automatically from `docs/` with MkDocs Material on every push (`pip install "mkdocs<2" mkdocs-material`, then `mkdocs serve` for a local preview).

**Tests** run on every push ([Tests](.github/workflows/tests.yml)): the radio models are generated and safe (sticks always override), the radio script with manoeuvres and AI lines (Lua), the AI bridge, the simulator, the aircraft tables against [`data/hangar.yml`](data/hangar.yml), docs and links, the ground station page in a headless browser (copilot, radio output, `policy.onnx`) and the control API with the MCP server.

**Downloads:** each [release](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest) has the ground station, the Pocket SD card files (with the callout sounds) and the Betaflight configs as ZIPs (`python site-tools/make_release.py`).

## Related projects

- [fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection): YOLO object detection and tracking on this quad's analog feed (browser and Python)
- [dji-drone-rtmp-object-detection](https://github.com/subraumkontinuum/dji-drone-rtmp-object-detection): the RTMP project it grew out of

## Safety

- Mount props only for flying; do all tests and configuration with props off.
- Plug in the **battery first**, then USB. The FC reboots after every save.
- Fly only in subcategory A3: far from people, with a spotter (see [regulations](docs/02-regulations.md)).

## License

[MIT](LICENSE). Use the docs, configs and scripts for your own builds. Fly at your own risk.
