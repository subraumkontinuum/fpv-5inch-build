# 5" FPV drone – custom build (6S, analog, GPS, compass)

![Betaflight](https://img.shields.io/badge/Betaflight-4.5.1-yellow) ![ExpressLRS](https://img.shields.io/badge/ExpressLRS-2.4%20GHz-blue) ![Video](https://img.shields.io/badge/video-analog%205.8%20GHz-lightgrey) ![License: MIT](https://img.shields.io/badge/license-MIT-green) [![Docs](https://img.shields.io/badge/docs-website-orange)](https://subraumkontinuum.github.io/fpv-5inch-build/) ![Last commit](https://img.shields.io/github/last-commit/subraumkontinuum/fpv-5inch-build)

Complete build log of a 5" freestyle/racing quad, also as a **[docs website](https://subraumkontinuum.github.io/fpv-5inch-build/)**: parts, wiring, Betaflight configuration, taming a far too wild first setup, radio profiles for several quads, analog video (laptop, phone, Meta Quest), troubleshooting and roadmap.

**Status (2026-12-26):** ready to fly. The first start was far too radical, an untamable monster; it now runs a tamed beginner setup, always in Angle mode. See **[Taming the beast](docs/07-taming-the-beast.md)**. Taming stages are managed on the radio ([why](docs/11-tuning-betaflight-vs-radio.md)). A second quad (Axisflying Manta5 SE V2 DC) joins the fleet on the same radio, and the Skydroid feed is planned as mixed-reality FPV in a Meta Quest 2.

| | |
|---|---|
| Frame | AxisFlying Manta 5 SE V2 (X) |
| Stack | T-Motor Velox F7 SE + Velox V70A 8S 4in1 |
| Motors | T-Motor F60 Pro IV 1950 KV |
| Battery | 6S LiPo 1300 mAh, XT60 |
| Radio link | ExpressLRS 2.4 GHz (LBT): RadioMaster Pocket + RP3 |
| GPS | HGLRC M100-5883 with compass (I2C) |
| Video | TBS Unify Pro32 DP + HGLRC L2, analog 5.8 GHz |
| Ground station | Skydroid 5.8G OTG (UVC) for phone and PC |
| Firmware | Betaflight 4.5.1 (update to 2026.12 planned) |

![Wiring schematic](docs/images/wiring-schematic.png)

*Full schematic with connection list: [hardware/wiring-diagram.html](hardware/wiring-diagram.html) (open in a browser).*

## Build journey

| Date | Milestone |
|---|---|
| 2026-11-29 | Motors, ESC, FC and camera soldered |
| 2026-12-22 | Everything wired, Betaflight set up (modes, failsafe, GPS Rescue, VTX) |
| 2026-12-24 | First flight: far too wild. Tamed with beginner settings, calm hover the same day |
| 2026-12-24 | Published as this repo |
| 2026-12-25 | Object detection on the analog feed ([fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection)) |
| 2026-12-26 | Radio profiles for several quads, tuning on the radio, Meta Quest plan |

## Use this for your own build

1. Check the [parts list](docs/01-parts.md) and the [wiring](docs/02-wiring.md) against your own parts; pad names differ between flight controllers.
2. Do not paste the [CLI backup](config/betaflight-4.5.1-diff.txt) blindly: it is for this exact board and wiring. Use it as a reference for single settings.
3. Start tamed: [Taming the beast](docs/07-taming-the-beast.md) has the beginner values and the plan to raise them.
4. Before the first flight: [preflight checklist](docs/06-preflight-checklist.md) and [regulations](docs/09-regulations.md).
5. Tools: `pip install -r tools/requirements.txt`, then `python tools/bbl_summary.py <log.bbl>` for a blackbox summary or `python tools/fpv_view.py` for the analog feed on a PC.

## How this repo is organised

The docs follow the order of the build: build it, fly it safely, manage it from the radio, then grow it.

```mermaid
flowchart LR
    subgraph B[1 · Build]
        P[Parts] --> W[Wiring] --> BF[Betaflight] --> R[Radio] --> V[Video]
    end
    subgraph F[2 · First flights]
        C[Preflight checklist] --> T[Taming the beast] --> TS[Troubleshooting]
        RG[Regulations]
    end
    subgraph M[3 · Radio and tuning]
        RP[Radio profiles<br/>2 quads] --> TU[5 stages<br/>on the radio]
    end
    subgraph N[4 · Next steps]
        FW[Firmware 2026.12<br/>Position Hold] --> MR[Mixed reality<br/>Meta Quest] --> RM[Roadmap]
    end
    B --> F --> M --> N
```

### 1 · Build

| Doc | What is in it |
|---|---|
| [01 Parts](docs/01-parts.md) | every part with specs and where it was bought |
| [02 Wiring](docs/02-wiring.md) | pads, wire colours, solder bridges; [schematic](hardware/wiring-diagram.html), [pad photos](hardware/images/) |
| [03 Betaflight](docs/03-betaflight.md) | ports, modes, failsafe, GPS Rescue, OSD; [CLI backup](config/betaflight-4.5.1-diff.txt) |
| [04 Radio](docs/04-radio.md) | RadioMaster Pocket, switches, ELRS, simulator |
| [05 Video](docs/05-video.md) | VTX, camera, Skydroid ground station, phone/PC |

### 2 · First flights

| Doc | What is in it |
|---|---|
| [06 Preflight checklist](docs/06-preflight-checklist.md) | before every session |
| [07 Taming the beast](docs/07-taming-the-beast.md) | the wild first start and the beginner settings |
| [08 Troubleshooting](docs/08-troubleshooting.md) | problems, causes, fixes, blackbox findings |
| [09 Regulations](docs/09-regulations.md) | Germany/EU: A3, registration, insurance, 25 mW |

### 3 · Radio and tuning

| Doc | What is in it |
|---|---|
| [10 Radio profiles](docs/10-radio-profiles.md) | one Pocket, two quads, shared switches, binding; [EdgeTX models](config/edgetx/) |
| [11 Tuning: Betaflight or radio](docs/11-tuning-betaflight-vs-radio.md) | decision, three ways, five stages per quad |

### 4 · Next steps

| Doc | What is in it |
|---|---|
| [12 Firmware update 2026.12](docs/12-firmware-update.md) | Altitude/Position Hold; [setup file](config/betaflight-2026.12-setup.txt) |
| [13 Mixed reality (Meta Quest)](docs/13-mixed-reality-quest.md) | the Skydroid feed in a Quest 2 |
| [14 Roadmap](docs/14-roadmap.md) | open items |

### Reference

| Doc | What is in it |
|---|---|
| [15 Manuals and datasheets](docs/15-manuals.md) | links to the manual of every part, both quads |
| [16 Lessons learned](docs/16-lessons-learned.md) | every mistake and fix in one page |
| [17 Tools and materials](docs/17-tools-and-materials.md) | what you need on the bench |
| [18 Glossary](docs/18-glossary.md) | FPV terms explained for beginners |
| [19 Why these parts](docs/19-why-these-parts.md) | deep dive: KV, voltage, prop, ESC and battery choices with the numbers |
| [20 Signal flow](docs/20-signal-flow.md) | deep dive: from stick to motor and camera to screen, with timings |
| [21 Flight math](docs/21-flight-math.md) | deep dive: thrust-to-weight, top speed, power and flight time calculated; `tools/flight_calc.py` |

### Tools

| Tool | Use |
|---|---|
| [tools/bbl_summary.py](tools/bbl_summary.py) | blackbox log summary (hover point, voltages, current) |
| [tools/fpv_view.py](tools/fpv_view.py) | analog FPV feed on a PC with OpenCV |
| [tools/flight_calc.py](tools/flight_calc.py) | flight math: thrust-to-weight, top speed, flight time ([Flight math](docs/21-flight-math.md)) |

## Wiring at a glance

```
                 +---------------------------+
 RP3   TX  WH -> | R3                     P  | <- RD  VIN    VTX Unify Pro32
       RX  GN -> | T3                     G  | <- BK  GND
       5V  RD -> | 5V                     VO | <- YE  VIDEO
       GND BK -> | G                      G  | <- BK  GND
                 |                        T2 | <- GN  (SmartAudio, unused)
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
- Fly only in subcategory A3: far from people, with a spotter (see [regulations](docs/09-regulations.md)).

## License

[MIT](LICENSE). Use the docs, configs and scripts for your own builds. Fly at your own risk.
