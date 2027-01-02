# FPV hangar: self-built quads, a browser ground station and an AI that flies

![Betaflight](https://img.shields.io/badge/Betaflight-4.5.1%20%7C%202026-yellow) ![EdgeTX](https://img.shields.io/badge/EdgeTX-2.10%20%2B%20Lua-purple) ![ExpressLRS](https://img.shields.io/badge/ExpressLRS-2.4%20GHz-blue) ![Video](https://img.shields.io/badge/video-analog%205.8%20GHz-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green) [![Docs](https://img.shields.io/badge/docs-website-orange)](https://subraumkontinuum.github.io/fpv-5inch-build/) ![Last commit](https://img.shields.io/github/last-commit/subraumkontinuum/fpv-5inch-build) [![Tests](https://github.com/subraumkontinuum/fpv-5inch-build/actions/workflows/tests.yml/badge.svg)](https://github.com/subraumkontinuum/fpv-5inch-build/actions/workflows/tests.yml) [![Release](https://img.shields.io/github/v/release/subraumkontinuum/fpv-5inch-build)](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)

Two self-built 5" 6S quads and a small whoop, all flying on one RadioMaster Pocket, documented from the first solder joint to the blackbox log. Around them grew a ground station that runs in the browser and an AI pilot that learned to fly through gates by itself.

[![The trained network flies the race track in the built-in simulator](docs/images/ai-network-flying.webp)](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch)

*The trained network on the race track. It sees only where the gate colour is, 64 × 48 points. Nothing to install:*

**[Watch the AI fly](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch)** · **[Fly yourself, also against the AI](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play)** (radio, gamepad or keyboard) · **[Everything on one page](https://subraumkontinuum.github.io/fpv-5inch-build/all-in-one/)** · [Docs website](https://subraumkontinuum.github.io/fpv-5inch-build/) · [Downloads](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)

## What is in here

| Part | What you get |
|---|---|
| **Build** | parts with prices, [frame assembly with drawings and photos](docs/38-manta-assembly.md), wiring, Betaflight setup, troubleshooting and lessons learned for each quad |
| **Fly safely** | a very tame base setup, a stepless [taming dial](docs/16-tuning-betaflight-vs-radio.md) on the radio, [checklist](docs/19-preflight-checklist.md) and [field cheat sheet](docs/20-field-cheat-sheet.md) |
| **Radio** | ready-made [EdgeTX models](config/edgetx/README.md) that say every switch and warn by voice, and [31 manoeuvres](docs/31-scripted-manoeuvres.md) as a Lua script: tuning tests, figures, training |
| **Ground station** | [one browser page](docs/30-ground-station.md): flight display, flight line over the video, live gyro in 3D, map, recording and replay, [blackbox analysis](docs/30-ground-station.md#all-flights-in-one-list), battery logbook, and an [Update tab](docs/30-ground-station.md#update-radio-and-quads-from-the-browser) that brings new settings onto radio and quads, with backup and a way back |
| **Simulator** | [in the same page](docs/41-simulator.md): race courses, a cube, [RaceGOW tracks](docs/41-simulator.md#racegow-tracks), lap times and a ghost to race. The page also works with [Liftoff](docs/42-liftoff.md) |
| **AI pilot** | [flies through gates](docs/34-ai-pilot.md), follows an object you mark, holds a whoop in place, practises, or flies as a trained network. An LLM can give it orders |
| **Quest** | [one button](docs/18-mixed-reality-quest.md#the-button-quest) puts the picture of the page into the headset: simulator, Liftoff, camera or DJI, as big as you like, your room stays visible |
| **DJI camera** | [the live picture of a DJI drone](docs/40-object-detection.md) in the same page; cars and people found, followed and counted |
| **Numbers** | [all test results](docs/37-test-results.md), [seventeen AI drone projects compared](docs/39-projects-compared.md), flight logs of the [Velox](docs/32-velox-flight-log-2026-12-27.md) and the [Meteor75](docs/36-meteor75-flight-log-2026-12-29.md), [flight math](docs/24-flight-math.md) |

[![Line map of the whole project: from the stick through the radio to the motors, the picture back to the eyes and to the AI in the browser](docs/images/system-map.png)](docs/35-system-map.md)

*The whole loop: every part and what travels between them. [Explained station by station](docs/35-system-map.md) · [PDF to print, A2](docs/system-map.pdf)*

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

All of them share the radio, one switch layout, the [base configuration](config/shared/base-both-quads.txt) and an analog receiver (Skydroid) for phone, PC and [Meta Quest 2](docs/18-mixed-reality-quest.md). After the setup, speed and feel are changed only on the radio. More: [hangar with comparison](docs/29-hangar.md#comparison).

## The AI pilot

**The pilot always wins.** The AI steers only while the pilot allows it (switch SB), at most 30 %, and any stick takes over at once. On a real quad the throttle stays with the pilot, trained networks do not steer and people are not followed ([safety net](docs/44-safety-net.md)). So far everything here happened in the simulator.

| Pilot | How it flies | Oval, Angle | Oval, Acro |
|---|---|---|---|
| **Rules** | finds the gates in the picture, remembers where they stand, flies through their middle | 40.8 s | 40.8 s |
| **Rules, practised** | the same, after it changed its own values a few times and kept what was faster and clean | **26.3 s** | **22.3 s** |
| **Trained network** | learned from a teacher in a simulator, half an hour on two CPU cores | 28.8 s | 28.7 s |

- **It remembers the gates.** With wind, a broken and a late picture 58 of 60 flights over unknown courses were clean; without the memory 32 ([numbers](docs/43-ai-technology.md#gate-memory)).
- **It finds its own place.** The whoop has no GPS and no height sensor, so the page works out where it is from the sticks that were sent and the gates in the picture: 114 of 120 flights clean. It also finds out how its camera sits and how much the lens bends lines ([numbers](docs/43-ai-technology.md#own-place-from-the-picture)).

![One flight from above: where it really flew and where the filter believed it was](docs/images/ai-own-place.png)

| The cube, 61 cm wide: **1.6 s** a lap ([try it](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=cube-spin)) | RaceGOW track 2 in the living room ([try it](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-2)) |
|---|---|
| ![The network flies through the cube](docs/images/ai-cube-flying.webp) | ![The line pilot flies track 2, seen from the whoop](docs/images/racegow-flying.webp) |

Among [seventeen AI drone projects](docs/39-projects-compared.md) this one is 7th, the first of those in a simulator only; ahead are those whose AI has flown for real. [How it works](docs/43-ai-technology.md) · [train it yourself](docs/43-ai-technology.md#training-on-the-homelab)

## The ground station

![Head-up display over the simulator picture, with the predicted flight line](docs/images/ground-station-hud.png)

| Follow an object: draw a box, it stays on it | Traffic from above, found and counted |
|---|---|
| ![The AI follows a marked toy car (drawn test video)](docs/images/ground-station-ai-copilot.png) | ![City traffic from above with a box around every motorbike, car and pedestrian](docs/images/detection-traffic.webp) |

**With your own radio:** open the [page](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html) in Chrome or Edge, Pocket on USB, **Connect radio**. No Python needed; Windows needs a [driver fix](docs/30-ground-station.md#windows-driver-for-the-pocket) once. Everything else: [ground station](docs/30-ground-station.md), [all tools](tools/README.md).

## Status (2027-01-02)

| | Now | Next |
|---|---|---|
| **Velox 5in** | flying, tamed, always in Angle; current sensor calibrated | field day: GPS Rescue, tuning report |
| **Meteor75 Pro II** | flying since 2026-12-29 in Angle; [Acro](docs/33-meteor75-pro-ii.md#acro-the-new-settings) is set up | write the new settings, check that the drift is gone, first Acro |
| **Argus 5in** | parts arriving | build |
| **Ground station** | connected to the real Pocket, video at 59 ms | telemetry of the whoop in flight, first real update, first DJI stream |
| **AI** | flies every course of the simulator, also without being told where it is; first flights in Liftoff; can [ride along](docs/34-ai-pilot.md#ride-along) on the real whoop | radio test, one recorded ride through a cardboard frame |

Everything that is open, in order, and what was done when: [plan](docs/26-roadmap.md). Every change: [changelog](CHANGELOG.md).

## Use this for your own quad

1. [Tools](docs/01-tools-and-materials.md) and [regulations](docs/02-regulations.md) first: registration, insurance, competence certificate.
2. **Build:** parts → [frame](docs/38-manta-assembly.md) → wiring → Betaflight → first flight, for the [Velox](docs/03-velox-parts.md) or the [Argus](docs/09-argus-parts.md). Pad names differ between flight controllers; do not paste a CLI backup blindly.
3. **Start tamed:** [taming the beast](docs/06-velox-taming-the-beast.md), then the [taming dial](docs/15-radio.md#step-7-the-taming-dial-s1).
4. **Radio:** copy the [EdgeTX files](config/edgetx/README.md) to the SD card, try the [manoeuvres](docs/31-scripted-manoeuvres.md) in the simulator first.
5. **Before every flight:** the [checklist](docs/19-preflight-checklist.md).

## How this repo is organised

The same on the [website](https://subraumkontinuum.github.io/fpv-5inch-build/), or all of it [on one page](https://subraumkontinuum.github.io/fpv-5inch-build/all-in-one/) ([on GitHub](docs/all-in-one.md)).

| Part | Docs |
|---|---|
| **Start** | [35 The whole loop (poster)](docs/35-system-map.md) · [37 Test results](docs/37-test-results.md) · [39 AI drones compared](docs/39-projects-compared.md) · [26 Plan and open items](docs/26-roadmap.md) |
| **0 · Before you start** | [01 Tools, materials, screws](docs/01-tools-and-materials.md) · [02 Regulations](docs/02-regulations.md) |
| **1 · Velox 5in** | [03 Parts](docs/03-velox-parts.md) · [38 Frame assembly](docs/38-manta-assembly.md) · [04 Wiring](docs/04-velox-wiring.md) · [05 Betaflight](docs/05-velox-betaflight.md) · [06 Taming the beast](docs/06-velox-taming-the-beast.md) · [07 Troubleshooting](docs/07-velox-troubleshooting.md) · [08 Lessons learned](docs/08-velox-lessons-learned.md) · [32 Flight log](docs/32-velox-flight-log-2026-12-27.md) |
| **2 · Argus 5in** | [09 Parts](docs/09-argus-parts.md) · [10 Wiring](docs/10-argus-wiring.md) · [11 Betaflight](docs/11-argus-betaflight.md) · [12 First flight](docs/12-argus-first-flight.md) · [13 Troubleshooting](docs/13-argus-troubleshooting.md) · [14 Lessons learned](docs/14-argus-lessons-learned.md) |
| **3 · Meteor75 Pro II** | [33 Setup, flying, charging](docs/33-meteor75-pro-ii.md) · [36 Flight log](docs/36-meteor75-flight-log-2026-12-29.md) |
| **4 · Radio and video** | [15 Radio (Pocket)](docs/15-radio.md) · [16 Taming dial](docs/16-tuning-betaflight-vs-radio.md) · [31 Scripted manoeuvres](docs/31-scripted-manoeuvres.md) · [17 Video](docs/17-video.md) · [18 Meta Quest](docs/18-mixed-reality-quest.md) |
| **5 · Flying** | [19 Preflight checklist](docs/19-preflight-checklist.md) · [20 Field cheat sheet](docs/20-field-cheat-sheet.md) · [21 Firmware 2026.12](docs/21-firmware-update.md) |
| **6 · Ground station** | [30 The page](docs/30-ground-station.md) · [41 Built-in simulator](docs/41-simulator.md) · [42 Liftoff](docs/42-liftoff.md) · [40 DJI camera, object detection](docs/40-object-detection.md) |
| **7 · AI pilot** | [34 AI control](docs/34-ai-pilot.md) · [44 Safety net](docs/44-safety-net.md) · [43 How it sees, remembers and learns](docs/43-ai-technology.md) |
| **8 · Deep dive** | [22 Why these parts](docs/22-why-these-parts.md) · [23 Signal flow](docs/23-signal-flow.md) · [24 Flight math](docs/24-flight-math.md) · [25 Noise and filters](docs/25-noise-and-filters.md) |
| **Reference** | [27 Manuals](docs/27-manuals.md) · [28 Glossary](docs/28-glossary.md) · [29 Hangar](docs/29-hangar.md) |

| Folder | What |
|---|---|
| `docs/` | the guide, also the website |
| [`config/`](config) | Betaflight setups and backups, EdgeTX models and script, Liftoff telemetry |
| [`tools/`](tools/README.md) | ground station and PC tools |
| [`ai/`](ai/README.md) | training simulators, learning, the trained networks |
| [`data/`](data) | numbers of every aircraft, test and project; tables and charts are written from them |
| `hardware/` | wiring diagrams ([Velox](hardware/velox-5in/wiring-diagram.html), [Argus](hardware/argus-5in/wiring-diagram.html), planned) and pad photos |
| `site-tools/` | website, tests, generators, screenshots |

## Contributing

Questions or errors: open an [issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues/new/choose). [Tests](.github/workflows/tests.yml) run on every push; when the page or the AI changes, [a headless browser](.github/workflows/ground-station.yml) lets you, the AI and the network fly every course. The pictures come from [`site-tools/screenshots.py`](site-tools/screenshots.py), the website from MkDocs Material.

## Credits

- **[Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha)** for the idea of the AI pilot: a small network that sees only the gates and learned to fly in a simulator. Thank you for the inspiration and the kind words!
- **[groundbrain](https://github.com/starman-tech/groundbrain)** and **[vision-autopilot](https://github.com/premshyam/vision-autopilot)** for the idea of holding a whoop in place from its analog picture, **[IO-dronez](https://github.com/harveymoon/IO-dronez)** and **[autonomous-drone](https://github.com/benjaminrisbey/autonomous-drone)** for the filter that finds its own place ([more](docs/39-projects-compared.md#worth-copying)). Ideas only: the code here is written from scratch.
- **[RaceGOW](https://racegow.kwayzu.com/)** and the designers of its tracks (Sabj, AyyyKayyy), **GeddyV** for the [track visualizer](https://racegow.geddyv.lt/), [DanLeonti](https://github.com/DanLeonti/velocidrone-racegow6-track2) and [WebFPVSimulator](https://github.com/Mathew-Harvey/WebFPVSimulator) for publishing the layouts.

## Safety

All locks, their tests, their gaps and what is left out on purpose: **[safety net](docs/44-safety-net.md)**.

- Mount props only for flying; do all tests and configuration with props off.
- Know your emergency stop: SA to 1000 ([which way is that?](docs/15-radio.md#switches-target-layout-every-model)).
- Plug in the **battery first**, then USB. The FC reboots after every save.
- 5" quads only in subcategory A3: far from people, with a spotter. The whoop flies indoors ([regulations](docs/02-regulations.md)).

## License

[MIT](LICENSE). Use the docs, configs and scripts for your own builds. Fly at your own risk.
