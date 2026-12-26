# 5" FPV hangar: Velox 5in and Argus 5in, two self-built quads

![Betaflight](https://img.shields.io/badge/Betaflight-4.5.1-yellow) ![ExpressLRS](https://img.shields.io/badge/ExpressLRS-2.4%20GHz-blue) ![Video](https://img.shields.io/badge/video-analog%205.8%20GHz-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green) [![Docs](https://img.shields.io/badge/docs-website-orange)](https://subraumkontinuum.github.io/fpv-5inch-build/) ![Last commit](https://img.shields.io/github/last-commit/subraumkontinuum/fpv-5inch-build)

Two 5" 6S FPV quads flown with **one radio, one switch layout and the same five taming stages**: the **Velox 5in** and the **Argus 5in**, both built from parts. Both share the same Manta 5 SE V2 DC frame and are named after their flight controller stacks. Everything is documented, also as a **[docs website](https://subraumkontinuum.github.io/fpv-5inch-build/)**: wiring and Betaflight, taming a far too wild first setup, a step-by-step RadioMaster Pocket setup, analog video on laptop, phone and Meta Quest, deep dives with flight math and blackbox analysis.

## The two quads

| | **Velox 5in** | **Argus 5in** |
|---|---|---|
| Origin | **self-built** from parts | **self-built** from parts |
| Frame | AxisFlying Manta 5 SE V2 DC (deadcat) | Manta 5 SE V2 DC (deadcat), same frame |
| Stack | T-Motor Velox F7 SE + Velox V70A | Argus ECO F722 + 60 A (varies by batch) |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, 1750 KV |
| Video | TBS Unify Pro32 DP + HGLRC L2, analog | Smurfs V2 + 1200 TVL, analog |
| GPS | HGLRC M100-5883 with compass | GPS under the GoPro mount (model not published) |
| Weight | **676 g** with battery, measured | 448 g without battery (spec) |
| Performance | ≈ 10 : 1 thrust-to-weight, ≈ 150 km/h | ≈ 140–150 km/h (review) |
| Taming stages | 50 → 100 % throttle | 55 → 100 % throttle |
| Legal (EU) | A3 (privately built, > 250 g) | A3 (privately built, > 250 g) |
| Status | **flying**, stage 1 | parts arriving soon |
| Docs | [parts](docs/03-velox-parts.md) · [wiring](docs/04-velox-wiring.md) · [Betaflight](docs/05-velox-betaflight.md) · [taming](docs/06-velox-taming-the-beast.md) | [parts](docs/09-argus-parts.md) · [wiring](docs/10-argus-wiring.md) · [Betaflight](docs/11-argus-betaflight.md) · [first flight](docs/12-argus-first-flight.md) |


**Shared by both:** RadioMaster Pocket (ExpressLRS 2.4 GHz LBT, [setup](docs/15-radio.md)), CNHL 6S 1300 mAh packs, Skydroid 5.8G OTG receiver for phone, PC and Meta Quest 2 ([video](docs/17-video.md), [Quest](docs/18-mixed-reality-quest.md)), the same Betaflight base configuration ([`base-both-quads.txt`](config/shared/base-both-quads.txt)) and [OSD layout](config/shared/osd-layout.txt), so speed and feel are changed only on the radio; [checklist](docs/19-preflight-checklist.md) and [cheat sheet](docs/20-field-cheat-sheet.md). All gear: [hangar](docs/29-hangar.md).

**Status (2026-12-26):** the Velox flies a tamed beginner setup, always in Angle mode, after a far too radical first start ([taming the beast](docs/06-velox-taming-the-beast.md)). Next: calibrate the current sensor and test GPS Rescue, move the taming stages to the radio, set up the Argus when it arrives, update to Betaflight 2026.12 with Position Hold, fly with the Meta Quest 2 as goggles.

![System overview: from battery and radio to the Meta Quest](docs/images/system-overview.png)

*Velox system overview: control (coral), video (teal), sensors and data (purple), power (amber); dashed = telemetry and logs. Details: [signal flow](docs/23-signal-flow.md).*

![Argus system overview](docs/images/argus-system-overview.png)

*Argus system overview: same radio, switches and ground station; different stack, VTX (IRC Tramp) and UART plan.*

![Velox wiring schematic](docs/images/velox-wiring-schematic.png)

*Velox schematic with connection list: [hardware/velox-5in/wiring-diagram.html](hardware/velox-5in/wiring-diagram.html) (open in a browser).*

![Argus wiring schematic (planned)](docs/images/argus-wiring-schematic.png)

*Argus schematic, planned before the build (dashed): [hardware/argus-5in/wiring-diagram.html](hardware/argus-5in/wiring-diagram.html). Pads are confirmed with `resource` when the parts arrive.*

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
2. **Building from parts:** follow the Velox: [parts](docs/03-velox-parts.md), [wiring](docs/04-velox-wiring.md), [Betaflight](docs/05-velox-betaflight.md). Pad names differ between flight controllers; do not paste the [CLI backup](config/velox-5in/betaflight-4.5.1-diff.txt) blindly.
3. **Building the Argus:** follow the Argus docs 09–14: [parts and build](docs/09-argus-parts.md#build), [wiring](docs/10-argus-wiring.md), [Betaflight](docs/11-argus-betaflight.md), [first flight](docs/12-argus-first-flight.md).
4. Start tamed: [taming the beast](docs/06-velox-taming-the-beast.md) and the [five radio stages](docs/15-radio.md#step-7-five-taming-stages).
5. Before every flight: [preflight checklist](docs/19-preflight-checklist.md); in the field: the printable [cheat sheet](docs/20-field-cheat-sheet.md).
6. Tools: `pip install -r tools/requirements.txt`, then `python tools/bbl_summary.py <log.bbl>` (blackbox summary), `python tools/flight_calc.py` (flight math), `python tools/fpv_view.py` (analog feed on a PC).

## How this repo is organised

The docs follow the project from the workbench to the air. Each part also has its own menu section on the [docs website](https://subraumkontinuum.github.io/fpv-5inch-build/).

| Part | Docs |
|---|---|
| **0 · Before you start** | [01 Tools, materials, screws](docs/01-tools-and-materials.md) · [02 Regulations](docs/02-regulations.md) |
| **1 · Velox 5in** | [03 Parts](docs/03-velox-parts.md) · [04 Wiring](docs/04-velox-wiring.md) · [05 Betaflight](docs/05-velox-betaflight.md) · [06 Taming the beast](docs/06-velox-taming-the-beast.md) · [07 Troubleshooting](docs/07-velox-troubleshooting.md) · [08 Lessons learned](docs/08-velox-lessons-learned.md) |
| **2 · Argus 5in** | [09 Parts](docs/09-argus-parts.md) · [10 Wiring](docs/10-argus-wiring.md) · [11 Betaflight](docs/11-argus-betaflight.md) · [12 First flight](docs/12-argus-first-flight.md) · [13 Troubleshooting](docs/13-argus-troubleshooting.md) · [14 Lessons learned](docs/14-argus-lessons-learned.md) |
| **3 · Shared radio and video** | [15 Radio (Pocket, both quads)](docs/15-radio.md) · [16 Stages (Betaflight or radio)](docs/16-tuning-betaflight-vs-radio.md) · [17 Video](docs/17-video.md) · [18 Meta Quest](docs/18-mixed-reality-quest.md) |
| **4 · Flying** | [19 Preflight checklist](docs/19-preflight-checklist.md) · [20 Field cheat sheet](docs/20-field-cheat-sheet.md) |
| **5 · Upgrades** | [21 Firmware 2026.12](docs/21-firmware-update.md) |
| **6 · Deep dive** | [22 Why these parts](docs/22-why-these-parts.md) · [23 Signal flow](docs/23-signal-flow.md) · [24 Flight math](docs/24-flight-math.md) · [25 Noise and filters](docs/25-noise-and-filters.md) |
| **7 · Outlook** | [26 Roadmap](docs/26-roadmap.md) |
| **Reference** | [27 Manuals](docs/27-manuals.md) · [28 Glossary](docs/28-glossary.md) · [29 Hangar](docs/29-hangar.md) |

### Repository layout

```
docs/                 the guide (01–29), also the website
config/
  shared/             base-both-quads.txt (Betaflight, both quads), osd-layout.txt
  velox-5in/          CLI backup 4.5.1, setup file for 2026.12
  argus-5in/          planned ports, stock and final diff (after the build)
  edgetx/             Pocket models and radio settings
hardware/velox-5in/   wiring diagram (HTML) and pad photos
hardware/argus-5in/   wiring diagram (HTML, planned), build photos to come
tools/                bbl_summary.py, flight_calc.py, fpv_view.py
site-tools/           website build hook, plot and diagram scripts
```

### Tools

| Tool | Use |
|---|---|
| [tools/bbl_summary.py](tools/bbl_summary.py) | blackbox log summary (hover point, voltages, current) |
| [tools/flight_calc.py](tools/flight_calc.py) | flight math: thrust-to-weight, top speed, flight time ([flight math](docs/24-flight-math.md)) |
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
