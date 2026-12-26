# 5" FPV hangar: Velox 5in and Argus 5in, two self-built quads

![Betaflight](https://img.shields.io/badge/Betaflight-4.5.1-yellow) ![ExpressLRS](https://img.shields.io/badge/ExpressLRS-2.4%20GHz-blue) ![Video](https://img.shields.io/badge/video-analog%205.8%20GHz-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green) [![Docs](https://img.shields.io/badge/docs-website-orange)](https://subraumkontinuum.github.io/fpv-5inch-build/) ![Last commit](https://img.shields.io/github/last-commit/subraumkontinuum/fpv-5inch-build)

Two 5" 6S FPV quads flown with **one radio, one switch layout and the same five taming stages**: the **Velox 5in**, built from parts, and the **Argus 5in**, built on the base of an Axisflying Manta5 SE V2 DC BNF and rebuilt with its own Velox stack. Both share the same Manta 5 SE V2 DC frame and are named after their flight controller stacks. Everything is documented, also as a **[docs website](https://subraumkontinuum.github.io/fpv-5inch-build/)**: wiring and Betaflight, taming a far too wild first setup, a step-by-step RadioMaster Pocket setup, analog video on laptop, phone and Meta Quest, deep dives with flight math and blackbox analysis.

## The two quads

| | **Velox 5in** | **Argus 5in** |
|---|---|---|
| Origin | **self-built** from parts | **self-built** on the base of an Axisflying Manta5 SE V2 DC BNF: rebuilt with its own Velox stack (in progress) |
| Frame | AxisFlying Manta 5 SE V2 DC (deadcat) | Manta 5 SE V2 DC (deadcat), same frame |
| Stack | T-Motor Velox F7 SE + Velox V70A | Argus ECO F722 + 60 A (varies by batch) |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, 1750 KV |
| Video | TBS Unify Pro32 DP + HGLRC L2, analog | Smurfs V2 + 1200 TVL, analog |
| GPS | HGLRC M100-5883 with compass | GPS under the GoPro mount (model not published) |
| Weight | **676 g** with battery, measured | 448 g without battery (spec) |
| Performance | ≈ 10 : 1 thrust-to-weight, ≈ 150 km/h | ≈ 140–150 km/h (review) |
| Taming stages | 50 → 100 % throttle | 55 → 100 % throttle |
| Legal (EU) | A3 (privately built, > 250 g) | A3 (privately built, > 250 g) after the rebuild¹ |
| Status | **flying**, stage 1 | arriving soon, then rebuild with the spare Velox stack |
| Docs | [parts](docs/03-velox-parts.md) · [wiring](docs/04-velox-wiring.md) · [Betaflight](docs/05-velox-betaflight.md) · [taming](docs/06-velox-taming-the-beast.md) | [specs, wiring and setup](docs/09-argus-5in.md) |

¹ Not before the rebuild: as delivered, the BNF has no class mark and is not for the open category. How a rebuilt BNF is classified is not officially defined; confirm with the LBA or a model flying association before the first A3 flight ([details](docs/09-argus-5in.md#plan-rebuild-as-a-self-build)).

**Shared by both:** RadioMaster Pocket (ExpressLRS 2.4 GHz LBT, [setup](docs/10-radio.md)), CNHL 6S 1300 mAh packs, Skydroid 5.8G OTG receiver for phone, PC and Meta Quest 2 ([video](docs/13-video.md), [Quest](docs/14-mixed-reality-quest.md)), [OSD layout](config/osd-layout.txt), [checklist](docs/15-preflight-checklist.md) and [cheat sheet](docs/16-field-cheat-sheet.md). All gear: [hangar](docs/25-hangar.md).

**Status (2026-12-26):** the Velox flies a tamed beginner setup, always in Angle mode, after a far too radical first start ([taming the beast](docs/06-velox-taming-the-beast.md)). Next: calibrate the current sensor and test GPS Rescue, move the taming stages to the radio, set up the Argus when it arrives, update to Betaflight 2026.12 with Position Hold, fly with the Meta Quest 2 as goggles.

![System overview: from battery and radio to the Meta Quest](docs/images/system-overview.png)

*Velox system overview: control (coral), video (teal), sensors and data (purple), power (amber); dashed = telemetry and logs. Details: [signal flow](docs/19-signal-flow.md).*

![Velox wiring schematic](docs/images/wiring-schematic.png)

*Velox schematic with connection list: [hardware/wiring-diagram.html](hardware/wiring-diagram.html) (open in a browser).*

## Journey

| Date | Milestone |
|---|---|
| 2026-11-29 | Velox: motors, ESC, FC and camera soldered |
| 2026-12-22 | Velox: everything wired, Betaflight set up (modes, failsafe, GPS Rescue, VTX) |
| 2026-12-24 | Velox: first flight far too wild, tamed the same day. Published as this repo |
| 2026-12-25 | Object detection on the analog feed ([fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection)) |
| 2026-12-26 | Pocket setup with five stages for both quads, OSD layout v2, deep dives, Argus 5in added. FPV feed running in the Meta Quest 2 |

## Use this for your own quad

1. Get the [tools](docs/01-tools-and-materials.md) together and sort out the [regulations](docs/02-regulations.md) (registration, insurance, competence certificate) before anything flies.
2. **Building from parts:** follow the Velox: [parts](docs/03-velox-parts.md), [wiring](docs/04-velox-wiring.md), [Betaflight](docs/05-velox-betaflight.md). Pad names differ between flight controllers; do not paste the [CLI backup](config/betaflight-4.5.1-diff.txt) blindly.
3. **Bought a BNF:** follow the [Argus 5in setup](docs/09-argus-5in.md): save the factory config first, then bind, modes, VTX, failsafe.
4. Start tamed: [taming the beast](docs/06-velox-taming-the-beast.md) and the [five radio stages](docs/10-radio.md#step-7-five-taming-stages).
5. Before every flight: [preflight checklist](docs/15-preflight-checklist.md); in the field: the printable [cheat sheet](docs/16-field-cheat-sheet.md).
6. Tools: `pip install -r tools/requirements.txt`, then `python tools/bbl_summary.py <log.bbl>` (blackbox summary), `python tools/flight_calc.py` (flight math), `python tools/fpv_view.py` (analog feed on a PC).

## How this repo is organised

```mermaid
flowchart LR
    P[0 · Before you start] --> V[1 · Velox, self-built] & M[2 · Argus 5in, BNF]
    V & M --> S[3 · Shared radio and video] --> F[4 · Flying] --> U[5 · Upgrades] --> D[6 · Deep dive] --> R[7 · Roadmap]
```

### 0 · Before you start

| Doc | What is in it |
|---|---|
| [01 Tools and materials](docs/01-tools-and-materials.md) | what you need on the bench |
| [02 Regulations](docs/02-regulations.md) | Germany/EU: A3, registration, insurance, 25 mW |

### 1 · Velox 5in (self-built)

| Doc | What is in it |
|---|---|
| [03 Parts](docs/03-velox-parts.md) | every part, weight breakdown against the scale |
| [04 Wiring](docs/04-velox-wiring.md) | pads, wire colours, solder bridges; [schematic](hardware/wiring-diagram.html), [pad photos](hardware/images/) |
| [05 Betaflight](docs/05-velox-betaflight.md) | ports, modes, failsafe, GPS Rescue, OSD; [CLI backup](config/betaflight-4.5.1-diff.txt) |
| [06 Taming the beast](docs/06-velox-taming-the-beast.md) | the wild first start, the beginner settings, blackbox before/after |
| [07 Troubleshooting](docs/07-velox-troubleshooting.md) | problems, causes, fixes, blackbox findings, SmartAudio fix |
| [08 Lessons learned](docs/08-velox-lessons-learned.md) | every mistake and fix in one page |

### 2 · Argus 5in (Manta5 SE V2 DC, BNF)

| Doc | What is in it |
|---|---|
| [09 Specs, wiring and setup](docs/09-argus-5in.md) | specs and comparison, factory wiring, setup step by step to the shared radio and stages; [configs](config/argus-5in/) |

### 3 · Shared radio and video

| Doc | What is in it |
|---|---|
| [10 Radio setup (Pocket)](docs/10-radio.md) | RadioMaster Pocket from scratch: models, switches, ELRS, alarms, five stages, simulator |
| [11 Radio profiles](docs/11-radio-profiles.md) | one Pocket, two quads, shared switches, binding; [EdgeTX models](config/edgetx/) |
| [12 Tuning: Betaflight or radio](docs/12-tuning-betaflight-vs-radio.md) | decision, three ways, five stages per quad |
| [13 Video and ground station](docs/13-video.md) | VTX, camera, Skydroid, phone/PC |
| [14 Mixed reality (Meta Quest)](docs/14-mixed-reality-quest.md) | the feed in a Quest 2, spectators, object detection alongside |

### 4 · Flying

| Doc | What is in it |
|---|---|
| [15 Preflight checklist](docs/15-preflight-checklist.md) | before every session |
| [16 Field cheat sheet](docs/16-field-cheat-sheet.md) | one printable page: switches, stages, voltages, emergency |

### 5 · Upgrades

| Doc | What is in it |
|---|---|
| [17 Firmware update 2026.12](docs/17-firmware-update.md) | Altitude/Position Hold; [setup file](config/betaflight-2026.12-setup.txt) |

### 6 · Deep dive (measured on the Velox)

| Doc | What is in it |
|---|---|
| [18 Why these parts](docs/18-why-these-parts.md) | KV, voltage, prop, ESC, battery and radio choices with the numbers |
| [19 Signal flow](docs/19-signal-flow.md) | from stick to motor and camera to screen, with timings |
| [20 Flight math](docs/20-flight-math.md) | thrust-to-weight, top speed, power, flight time; `tools/flight_calc.py` |
| [21 Noise and filters](docs/21-noise-and-filters.md) | gyro noise spectrum from the blackbox, what the filters remove |

### 7 · Outlook

| Doc | What is in it |
|---|---|
| [22 Roadmap](docs/22-roadmap.md) | open items by priority, software tool ideas |

### Reference

| Doc | What is in it |
|---|---|
| [23 Manuals and datasheets](docs/23-manuals.md) | links to the manual of every part, both quads |
| [24 Glossary](docs/24-glossary.md) | FPV terms explained for beginners |
| [25 Hangar](docs/25-hangar.md) | every aircraft, controller, goggle and charger, and what works with what |

### Tools

| Tool | Use |
|---|---|
| [tools/bbl_summary.py](tools/bbl_summary.py) | blackbox log summary (hover point, voltages, current) |
| [tools/flight_calc.py](tools/flight_calc.py) | flight math: thrust-to-weight, top speed, flight time |
| [tools/fpv_view.py](tools/fpv_view.py) | analog FPV feed on a PC with OpenCV |

## Velox wiring at a glance

```
                 +---------------------------+
 RP3   TX  WH -> | R3                     P  | <- RD  VIN    VTX Unify Pro32
       RX  GN -> | T3                     G  | <- BK  GND
       5V  RD -> | 5V                     VO | <- YE  VIDEO
       GND BK -> | G                      G  | <- BK  GND
                 |                        T2 | <- GN  (SmartAudio, to fix)
 GPS   TX  YE -> | R5    Velox F7 SE         |
       RX  GN -> | T5                     CP | <- RD  VCC    Camera L2
       VCC RD -> | 5V                     G  | <- BK  GND
       GND BK -> | G                      VI | <- YE  VIDEO
       SDA WH -> | SDA   (compass, I2C)      |
       SCL VT -> | SCL                       |
                 +------------+--------------+
                              | 8-pin harness
                 +------------+--------------+
 6S battery -XT60->| Velox V70A 4in1 ESC     | -> M1..M4 (props-out)
   + capacitor   +---------------------------+
```

Solder bridges on the FC: VTX voltage set to **12V**, camera voltage set to **5V**.

## Contributing

Questions about the build or errors in the docs: open an [issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues/new/choose). The docs website is built automatically from `docs/` with MkDocs Material on every push (`pip install "mkdocs<2" mkdocs-material`, then `mkdocs serve` for a local preview).

## Related projects

- [fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection): YOLO object detection and tracking on this quad's analog feed (browser and Python)
- [dji-drone-rtmp-object-detection](https://github.com/subraumkontinuum/dji-drone-rtmp-object-detection): the RTMP project it grew out of

## Safety

- Mount props only for flying; do all tests and configuration with props off.
- Plug in the **battery first**, then USB. The FC reboots after every save.
- Fly only in subcategory A3: far from people, with a spotter (see [regulations](docs/02-regulations.md)).

## License

[MIT](LICENSE). Use the docs, configs and scripts for your own builds. Fly at your own risk.
