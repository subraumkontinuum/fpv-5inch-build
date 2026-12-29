# The whole project on one page

Every doc in menu order, from tools and regulations to the hangar. Scroll straight through, or jump from the list. Generated from `docs/` with `python site-tools/all_in_one.py`; edit the single docs, not this page.

- [01 Tools and materials](#tools-and-materials)
- [02 Regulations (Germany/EU)](#regulations-germanyeu)
- [03 Velox 5in: parts](#velox-5in-parts)
- [04 Velox 5in: wiring](#velox-5in-wiring)
- [05 Velox 5in: Betaflight configuration](#velox-5in-betaflight-configuration)
- [06 Velox 5in: taming the beast](#velox-5in-taming-the-beast)
- [07 Velox 5in: troubleshooting and findings](#velox-5in-troubleshooting-and-findings)
- [08 Velox 5in: lessons learned](#velox-5in-lessons-learned)
- [09 Argus 5in: parts and build](#argus-5in-parts-and-build)
- [10 Argus 5in: wiring](#argus-5in-wiring)
- [11 Argus 5in: Betaflight](#argus-5in-betaflight)
- [12 Argus 5in: first flight and taming dial](#argus-5in-first-flight-and-taming-dial)
- [13 Argus 5in: troubleshooting and findings](#argus-5in-troubleshooting-and-findings)
- [14 Argus 5in: lessons learned](#argus-5in-lessons-learned)
- [33 Meteor75 Pro II: 1S whoop for indoors and the garden](#meteor75-pro-ii-1s-whoop-for-indoors-and-the-garden)
- [15 Radio: one Pocket for both quads](#radio-one-pocket-for-both-quads)
- [16 Tuning: in Betaflight or on the radio?](#tuning-in-betaflight-or-on-the-radio)
- [17 Video](#video)
- [18 Mixed-reality FPV with a Meta Quest](#mixed-reality-fpv-with-a-meta-quest)
- [19 Preflight checklist](#preflight-checklist)
- [20 Field cheat sheet](#field-cheat-sheet)
- [21 Firmware update to Betaflight 2026.12](#firmware-update-to-betaflight-202612)
- [30 Ground station: live telemetry, video and log tools on the PC](#ground-station-live-telemetry-video-and-log-tools-on-the-pc)
- [31 Scripted manoeuvres from the radio](#scripted-manoeuvres-from-the-radio)
- [34 AI control: from copilot to a whoop that races by itself](#ai-control-from-copilot-to-a-whoop-that-races-by-itself)
- [32 Velox flight log 2026-12-27: first hover test](#velox-flight-log-2026-12-27-first-hover-test)
- [22 Why these parts](#why-these-parts)
- [23 Signal flow](#signal-flow)
- [24 Flight math](#flight-math)
- [25 Gyro noise and filters](#gyro-noise-and-filters)
- [26 Roadmap and open items](#roadmap-and-open-items)
- [35 Plan: everything in order](#plan-everything-in-order)
- [27 Manuals and datasheets](#manuals-and-datasheets)
- [28 Glossary](#glossary)
- [29 Hangar: all aircraft and gear](#hangar-all-aircraft-and-gear)

---

## Tools and materials

What you need on the bench to build and maintain a 5" quad like this one. Items marked **used here** are part of the Velox [parts list](03-velox-parts.md).

### Soldering

| Item | Why | Note |
|---|---|---|
| Soldering iron, 60 W or more, temperature controlled | the battery pads and XT60 need heat; small pads need control | e.g. a USB-C/DC pen iron |
| Fine conical or small chisel tip | UART and I2C pads | |
| Large chisel tip | battery lead and XT60 | |
| Solder 0.6–0.8 mm, leaded (Sn60/Pb40 or Sn63) | flows easier than lead-free on big pads | ventilate |
| Flux (no-clean, gel) | clean joints on old or oxidised pads | |
| Helping hands or a PCB holder | both hands free | |
| Heat shrink, assorted | insulate joints and unused wires (e.g. compass, VTX 5V out) | |
| Silicone wire 12–14 AWG and 26–30 AWG | battery lead and signal wires | |
| Low-ESR capacitor, 50 V for 6S | absorbs voltage spikes on the battery pads | usually included with the ESC |

### Checking and safety

| Item | Why | Note |
|---|---|---|
| Multimeter with continuity beep | find shorts before the first power-up | |
| Smoke stopper | limits current on the first plug-in | **used here**: Vifly ShortSafer V2 (XT30/XT60) |
| LiPo charger with balance port | 6S charging and storage mode | **used here**: ISDT 608PD |
| LiPo bag or metal box | charging and storing packs | |

### Mechanical

| Item | Why | Note |
|---|---|---|
| Hex drivers 1.5 / 2.0 / 2.5 mm | frame and motor screws | |
| Nut driver or prop tool (M5 nyloc) | prop nuts | |
| Medium thread locker (blue) | motor screws into the arms | never on plastic |
| Battery straps and anti-slip pads | battery stays put in crashes | **used here**: Ethix straps |
| Zip ties, Kapton tape, double-sided foam tape | receiver, antennas, GPS mounting | |

### Screws, nuts and sizes (both quads)

Both quads use the **Manta 5 SE V2 DC** frame, so the hardware is the same. Spare a few of each size in a small box; M3 screws get lost in every crash.

#### Mounting patterns

| What | Pattern | Thread |
|---|---|---|
| Motors | 16 × 16 mm | M3 |
| Flight controller / ESC stack | 30.5 × 30.5 mm (also 20 × 20 mm) | M3 |
| VTX | 20 × 20 mm or 25.5 × 25.5 mm | M2 |
| FPV camera | micro size, 19 mm wide (14–20 mm fits) | M2 side screws |
| Prop shaft (F60 Pro IV and AE2505) | 5 mm | M5 |

#### Frame hardware kit

As listed by a dealer for the Manta 5 SE DC frame kit ([source](https://rcdrone.top/products/axisflying-deadcat-manta-5-se-dc-frame-for-diy-fpv-dji-o4-pro)); check against your own bag:

| Screw | Qty | Used for |
|---|---|---|
| M2 × 6 | 4 | M2 parts (VTX, camera mount); see the kit manual |
| M2 × 10 | 4 | M2 parts; see the kit manual |
| M3 × 6 (incl. countersunk) | 8 | bottom plate to aluminium parts; top plate to standoffs |
| M3 × 9 | 8 | see the kit manual; check motor screw length (below) |
| M3 × 10 | 12 | used with washers; see the kit manual |
| M3 × 12 | 8 | middle plate, rear of the aluminium camera plates, printed buzzer part |
| M3 × 16 | 2 | bottom plate to aluminium standoffs |
| M3 × 28 | 4 | flight controller stack (with soft-mount grommets and nuts) |

#### Motor screws: the one length that matters

The arms are **6 mm** thick. A motor screw may only reach about **3–4 mm** into the motor base; any longer and it touches the windings and burns the motor.

1. Screw it in by hand without the motor first: it should stick out of the arm by 3–4 mm, not more.
2. Turn the motor by hand after tightening: it must spin freely, without scraping.
3. **Medium (blue) threadlocker** on motor screws, which sit in metal. None on plastic, none on prop nuts.

#### Nuts, stack and props

| Part | Size | Tool | Note |
|---|---|---|---|
| Prop nuts | **M5 nyloc** (lock nut) | 8 mm nut driver or prop wrench | replace when the nylon ring no longer grips |
| Stack nuts | M3 (nylon or aluminium) | 5.5 mm nut driver or fingers | only snug, the soft mounts must still damp |
| Stack | M3 × 28 + rubber grommets | 2.0 / 2.5 mm hex | FC arrow to the front; if mounted turned, set the board alignment in Betaflight |

#### Hex sizes

| Screw | Head | Hex key |
|---|---|---|
| M2 | socket / button | 1.5 mm |
| M3 | button / countersunk | 2.0 mm |
| M3 | socket cap | 2.5 mm |
| M5 prop nut | hex | 8 mm |

#### Connectors and other parts to keep spare

| Part | Size / type |
|---|---|
| Battery connector | XT60 (male on the quad) |
| VTX antenna | MMCX (Velox, TBS Airscrew); Argus antenna per its VTX |
| Battery straps | Ethix, two per quad |
| Props | Gemfan Hurricane 51466 (Velox), HQProp R29 (Argus): always both rotation directions |
| Heat shrink | 3, 5 and 10 mm |

### Software and computer

| Item | Why |
|---|---|
| Betaflight App (browser or desktop) | configuration, flashing, blackbox download |
| USB-C data cable (not charge-only) | many "no connection" problems are the cable |
| EdgeTX Companion | radio models on the PC ([radio profiles](15-radio.md#one-radio-two-quads)) |
| Python 3 with `tools/requirements.txt` | blackbox summary and video viewer |
| Flight simulator (Liftoff, Uncrashed, Velocidrone) | practise with the same rates |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](01-tools-and-materials.md)</sub>

---

## Regulations (Germany/EU)

Both 5" quads are privately built, over 250 g and without class mark, so both fly in open subcategory **A3**, far from people. The **Meteor75 Pro II** whoop (28 g, camera) is different: registration and insurance yes, but no A3 distances; see [its page](33-meteor75-pro-ii.md#rules).

> **Note on the Argus 5in:** it is built from the parts of an Axisflying Manta5 SE V2 DC. Sold fully assembled, that quad has no class mark and its manual places it outside the open category (A3 is only for class-marked or privately built drones, UAS.OPEN.040 of Regulation (EU) 2019/947). How a build from such parts is classified is not officially defined: have it confirmed by the LBA or a model flying association (DMFV, DAeC).

| Requirement | What to do |
|---|---|
| Registration | Register as an operator with the Luftfahrt-Bundesamt (LBA); put the e-ID legibly on the drone |
| Competency | EU proof of competency A1/A3 (online training and exam with the LBA) |
| Insurance | Drone liability insurance, or through a model aviation association |
| Subcategory A3 | No uninvolved people in the flight area; at least 150 m from residential, commercial and industrial areas |
| Altitude | max. 120 m above ground |
| FPV | A spotter next to you keeps the drone in sight |
| Geo zones | Check the location in the dipul map tool first; no flights over residential properties |
| Radio | VTX max. 25 mW; ELRS 2.4 GHz max. 100 mW |

### Sources

- [dipul: open category](https://dipul.bund.de/homepage/en/information/categorizing-drone-operations/open-category)
- [UAS operations: subcategories A1–A3](https://uas-operations.bund.de/homepage/en/information/categorizing-drone-operations/open-category/)
- [ADAC: licence, registration and marking (German)](https://www.adac.de/verkehr/recht/verkehrsvorschriften-deutschland/drohnen-fuehrerschein-registrierung/)
- [drohnen.de: EU drone law (German)](https://www.drohnen.de/20336/drohnen-gesetze-eu/)

Not legal advice. Check the current rules with the LBA and on dipul before flying.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](02-regulations.md)</sub>

---

## Velox 5in: parts

Most parts came from FPV24. The originally ordered Diatone Mamba M10 Pro GPS was replaced by the HGLRC M100-5883.

### Drone

| Part | Model | Qty | Function | Price (approx.) |
|---|---|---|---|---|
| Frame | AxisFlying Manta 5 SE V2 DC (deadcat) | 1 | 5" frame, same as the Argus 5in | ≈ 60 € |
| Flight controller | T-Motor Velox F7 SE | 1 | STM32F722, ICM-42688-P gyro, DPS310 barometer, Bluetooth module | ≈ 93 € (stack incl. ESC) |
| ESC | T-Motor Velox V70A 8S 4in1 | 1 | DShot600, bidirectional DShot | in the stack |
| Motors | T-Motor F60 Pro IV 1950 KV V2 (grey) | 4 | propulsion (14 poles) | ≈ 24–32 € each, ≈ 110 € |
| Props | Gemfan Hurricane MCK 51466-3 (V2, 3-blade, 5.1") | 6 packs | 2× CW ("R"), 2× CCW | ≈ 4 € per set of 4 |
| Receiver | RadioMaster RP3 ELRS | 1 | 2.4 GHz, CRSF, LBT 3.3.1 | ≈ 26 € |
| GPS + compass | HGLRC M100-5883 | 1 | M10 GPS, QMC5883 compass (I2C) | ≈ 17 € |
| Video transmitter | TBS Unify Pro32 DP + heat sink | 1 | analog 5.8 GHz, use max. 25 mW | ≈ 50 € |
| Antenna | TBS Airscrew RHCP, MMCX | 1 | VTX antenna | ≈ 25 € |
| Camera | HGLRC L2 | 1 | analog FPV camera | ≈ 22 € |
| Capacitor | low-ESR electrolytic | 1 | at the ESC's XT60 input | ≈ 1 € |
| Battery | CNHL Black Series 1300 mAh 6S 130C | 2 | XT60, 206 g measured | ≈ 28 € each, 56 € |
| Battery strap | Ethix Power Strap 230, green | 1 pack of 4 | battery mount | ≈ 5 € |
| **Total** | | | | **≈ 470 € (≈ 410 € without batteries)** |

*Prices: German shops (mostly FPV24 and Rotorama), December 2026, rounded; they change with sales and stock. Tools and the ground station are not included.*

### First order (FPV24, 2026-09-28)

The delivery note of the first build, as ordered. Video transmitter, antenna, camera and GPS came separately.

| Qty | Item no. | Item |
|---|---|---|
| 1 | A01020008 | Axisflying Manta 5 SE V2 Deadcat 5" frame kit |
| 2 | 1301306BK | CNHL Black Series 1300 mAh 22.2 V 130C 6S XT60 |
| 1 | ETHIX-PWR-STR-230-GREEN | Ethix Power Strap 230, 4 pcs, green |
| 6 | PMPC51466V2-3B | Gemfan Hurricane MCK 51466-3, 3-blade 5.1" |
| 1 | 10000011418 | ISDT 608PD charger 1–6S 240 W 10 A USB-C PD XT60 |
| 2 | 100639 | Panasonic NCR18650B 3400 mAh Li-ion cell |
| 1 | HP0157-0054-LBT-M2 | RadioMaster Pocket ELRS, transparent grey (LBT) |
| 1 | RP3-ELRS | RadioMaster RP3 ELRS 2.4 GHz nano receiver |
| 4 | TMF-191241K-F60IV-1950-G | T-Motor F60 Pro IV 1950 KV V2, grey |
| 1 | VELOX-F7-V70A-STACK | T-Motor Velox F7 SE + V70A 8S stack |
| 1 | SHORT-SAF-V2 | Vifly ShortSafer V2 smoke stopper XT30/XT60 |

### Ground station and accessories

| Part | Model | Function |
|---|---|---|
| Radio | RadioMaster Pocket ELRS (LBT), transparent grey | control, EdgeTX |
| Radio cells | Panasonic NCR18650B 3400 mAh, 2 pcs | radio power |
| Video receiver | Skydroid 5.8G OTG (UVC) | video on phone, tablet or PC |
| Charger | ISDT 608PD (1–6S, 240 W, 10 A, USB-C PD, XT60) | LiPo charging |
| Finder buzzer | JHEMCU JHE42B (own battery, 7.4 g) | lost-model beeper, to be fitted |
| Smoke stopper | Vifly ShortSafer V2 (XT30/XT60) | short-circuit protection on first power-up |
| Tool | 8 mm wrench | M5 prop lock nuts |

### Frame: Manta 5 SE V2 DC

From the Axisflying manual in the kit:

| | |
|---|---|
| Wheelbase | 226 mm |
| Props | max. 5.1" |
| Stack mounting | 20 × 20 mm (M3) and 30.5 × 30.5 mm (M3) |
| Max. stack height | 20 mm |
| Motor mounting | 16 × 16 mm, M3 |
| Camera width | 14–20 mm |
| VTX mounting | 20 mm and 25.5 mm (M2) |
| Carbon | T700 |
| Plates | top 2 mm, centre 3 mm, bottom 3 mm |
| Arms | 6 mm |
| Weight | 172 g + 5 g printed parts |

#### What is in the kit

| Carbon and frame parts | Qty | Printed and small parts | Qty |
|---|---|---|---|
| Top plate | 1 | GoPro mount | 1 |
| Middle plate | 1 | Beeper bracket | 1 |
| Bottom plate | 1 | GPS mount | 1 |
| Front arm | 2 | Receiver antenna mount | 1 |
| Rear arm | 2 | XT60 male insulator (XT60EW-M) | 1 |
| Protection plate | 1 | Cable sleeve | 4 |
| Camera mount, aluminium (L, R) | 1 + 1 | Buzzer | 1 |
| Foot pad, injection-moulded | 4 | Anti-slip silicone battery strap | 2 |
| Front side plate (L, R) | 1 + 1 | Custom power cable | 1 |
| Rear side plate (L, R) | 1 + 1 | AXIS Panda stickers | 2 |
| Battery anti-slip pad (L, R) | 1 + 1 | | |

| Screws and nuts | Qty |
|---|---|
| M2.5 × 8 countersunk | 2 |
| M3 nylon nut | 4 |
| M3 × 20 aluminium standoff | 4 |
| M3 × 8 button head with washer | 4 |
| M3 × 12 button head | 16 |
| M3 × 6 countersunk | 6 |
| M3 × 10 countersunk | 2 |
| M3 × 12 countersunk | 4 |
| M3 × 16 countersunk | 4 |
| M3 × 30 countersunk | 4 |
| M5 flange nut, stainless | 1 |
| M5 × 20 flat head, stainless | 1 |

**Analog / O4 Lite version** (this build, analog camera): universal 3D-printed tail, 2 O4 Lite camera spacers, 4 each of M2 × 5, M2 × 6 and M2 × 10 button head screws. The kit also lists extras for the DJI O4 Pro (tail, spacers, 4 damping columns, M2 screws) and O3 (tail, 2 spacers, 4 × M1.6 × 8, 4 × M2 × 5); those are not used here.

Useful leftovers: the kit's own **buzzer** (spare; the JHE42B finder is the one to fit), the **GPS mount** and two **silicone battery straps** (the build uses the Ethix straps).

### Weight

| | Weight |
|---|---|
| **Measured, with battery** | **676 g** |
| **Measured, without battery** (2026-12-27) | **470 g** |
| **Measured, battery** (6S 1300 mAh, 2026-12-27) | **206 g** |
| Expected from the parts | ≈ 649 g |

Above 250 g, so it needs LBA registration and may only fly in subcategory A3.

#### 1. Parts (manufacturer weights)

| Part | Model | Qty | Weight | Share | Source |
|---|---|---|---|---|---|
| Battery | CNHL Black 1300 mAh 6S 130C | 1 | **206 g** (measured; shop says 230 g) | 31 % | own scale, 2026-12-27 |
| Frame | Manta 5 SE V2 DC, incl. printed parts | 1 | **177 g** (172 + 5) | 26 % | Axisflying manual in the kit ([frame data](#frame-manta-5-se-v2-dc)) |
| Motors | T-Motor F60 Pro IV 1950 KV, incl. wires | 4 × 33.3 g | 133 g | 20 % | [GetFPV](https://www.getfpv.com/motors/mini-quad-motors/t-motor-f60-pro-iv-motor.html) |
| Props | Gemfan Hurricane 51466 | 4 × 4.1 g | 17 g | 2 % | [GetFPV](https://www.getfpv.com/gemfan-hurricane-51466-propeller-set-of-4.html) |
| ESC | T-Motor Velox V70A 4in1 | 1 | 12 g | 2 % | [Pyrodrone](https://pyrodrone.com/collections/new-products/products/t-motor-velox-f7-se-f722-flight-controller-velox-v70a-se-4-8s-am32-4in1-esc-stack-30x30mm) |
| VTX antenna | TBS Airscrew RHCP MMCX | 1 | 10 g | 1 % | [GetFPV](https://www.getfpv.com/fpv/antennas/tbs-airscrew-5-8ghz-mmcx-antenna-rhcp.html) |
| VTX | TBS Unify Pro32 DP | 1 | 9 g | 1 % | [TBS](https://team-blacksheep.com/products/prod:pro32_dp) |
| Flight controller | T-Motor Velox F7 SE | 1 | 8 g | 1 % | [Unmanned Tech](https://www.unmannedtechshop.co.uk/products/velox-f7-se-v70a-se-stack?fpv=18754) |
| GPS + compass | HGLRC M100-5883 | 1 | 8 g | 1 % | [RaceDayQuads](https://www.racedayquads.com/products/hglrc-m100-5883-gps-module-10th-gen?aff=4) |
| Camera | HGLRC L2 | 1 | 7 g | 1 % | [Rotorama](https://www.rotorama.com/product/hglrc-hglrc-l2-micro) |
| Receiver | RadioMaster RP3, incl. antennas | 1 | 5 g | 1 % | [RaceDayQuads](https://racedayquads.com/collections/all/products/radiomaster-rp3-2-4ghz-elrs-diversity-receiver) |
| **Sum** | | | **≈ 591 g** | | |

#### 2. Small parts (estimated)

| Item | Weight |
|---|---|
| XT60 with 12 AWG battery lead | ≈ 15 g |
| Motor and signal wires, solder | ≈ 12 g |
| Screws, M5 prop nuts | ≈ 10 g |
| Battery strap and anti-slip pad | ≈ 8 g |
| Zip ties, heat shrink, tape | ≈ 5 g |
| Low-ESR capacitor | ≈ 4 g |
| VTX heat sink | ≈ 4 g |
| **Sum** | **≈ 58 g** |

#### 3. Balance

| | Weight |
|---|---|
| Parts | ≈ 591 g |
| + small parts | ≈ 58 g |
| = expected | ≈ 649 g |
| **Measured** | **676 g** (470 g + 206 g battery) |
| Difference | ≈ 27 g |

Battery and frame are now real numbers, so the 27 g sit in the quad itself: wires, solder, screws and tape weigh more than estimated (the small-parts list is a guess).

#### What the numbers show

- **The battery is a third of the quad** (206 of 676 g, measured). It is the biggest lever on agility and flight time.
- **Frame and motors** are another 46 %. All electronics together (FC, ESC, VTX, receiver, GPS, camera) weigh only ≈ 48 g.
- **Easy savings:** shorter wires, no heat sink on the DP VTX (TBS says it needs none). A few grams each.
- **Argus 5in for comparison:** it weighs 448 g without battery (manufacturer), ≈ 678 g with the same pack: practically the same as the Velox ([comparison](09-argus-parts.md#specs-and-comparison)).


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](03-velox-parts.md)</sub>

---

## Velox 5in: wiring

All peripherals connect directly to the FC. TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The full schematic is in [hardware/velox-5in/wiring-diagram.html](../hardware/velox-5in/wiring-diagram.html).

![Velox wiring schematic](images/velox-wiring-schematic.png)

![Velox system overview](images/system-overview.png)

### UART assignment

| UART | Device | Pads |
|---|---|---|
| USB VCP | Configurator | USB-C |
| UART1 | MSP (spare, reserve for a USB-UART adapter) | T1 / R1 |
| UART2 | VTX SmartAudio (unused) | T2 |
| UART3 | ELRS receiver RP3 (CRSF) | T3 / R3 |
| UART5 | GPS | T5 / R5 |
| UART6 | Bluetooth module (MSP) | internal |
| I2C | compass inside the GPS | SDA / SCL |

### Wires per device

#### Receiver RadioMaster RP3

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R3 |
| Green | RX | T3 |
| Red | 5V | 5V |
| Black | GND | G |

#### GPS HGLRC M100-5883

| Wire | Signal | FC pad |
|---|---|---|
| Yellow | TX | R5 |
| Green | RX | T5 |
| Red | VCC | 5V |
| Black | GND | G |
| White | SDA (compass) | SDA |
| Purple | SCL (compass) | SCL |

![Compass pads](../hardware/velox-5in/images/fc-compass-pads.jpg)

#### Video transmitter TBS Unify Pro32 DP

| Wire | Signal | FC pad |
|---|---|---|
| Red (2-pin plug) | VIN 7–26 V | P (bridged to 12V) |
| Black (2-pin plug) | GND | G |
| Yellow (3-pin plug) | Video | VO |
| Black (3-pin plug) | GND | G |
| Green | assumed SmartAudio | T2 (unused) |
| White | SA/CRSF RX or CRSF TX | insulated |
| Red (3-pin plug) | 5V output | insulated |

SmartAudio does not respond ("Device ready: off"). White is probably the correct wire. Channel and power are set directly on the VTX for now; the fix is described in [Troubleshooting](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc).

#### Camera HGLRC L2

| Wire | Signal | FC pad (socket "CC CAM G P") |
|---|---|---|
| Red | VCC | CP |
| Black | GND | G |
| Yellow | Video | VI |

#### Power

![Frame top view: motor order and prop direction](images/velox-frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60, capacitor in parallel at the ESC |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor |

### Solder bridges

![Camera and VTX pads](../hardware/velox-5in/images/fc-camera-pads.jpg)

| Bridge | Location | Setting |
|---|---|---|
| VTX voltage | left, next to T2 R2 VO G P | middle + **12V** |
| Camera voltage | bottom right, above "CC CAM G P" | middle + **5V**, not BAT |

### Buzzer: JHE42B finder (lost-model beeper)

**First choice: JHEMCU JHE42B Finder** (bought 2026-09-30). It has its own small battery, charges from the FC and **keeps beeping when the flight battery is gone** (ejected in a crash or unplugged): 110 dB plus a white LED, 30 s after the FC loses power. 7.4 g, 25 × 17 × 17 mm.

| Finder wire | FC pad |
|---|---|
| green | **BZ−** |
| red | **5 V** (the BZ+ pad, or any 5 V pad) |
| black | **GND** |

Check the print next to the pads on your board before soldering. In the Betaflight target of the Velox F7 SE the beeper sits on pin PC13 and is inverted, the usual layout for a BZ+/BZ− pair: the FC switches BZ− to ground.

1. Tin the pads and the wire ends (the finder comes with a 3-pin 1.0 mm lead), solder each in 1–2 s, no bridge to neighbouring pads.
2. Mount the finder at the rear with double-sided tape or a zip tie, away from the props; the button must stay reachable.
3. Plug in a battery through the smoke stopper: **red LED on = charging, off = full.** Flip **SC down**: it beeps like a normal buzzer.
4. Unplug the battery: after **30 s** it starts the alarm on its own. **Hold the button for more than 2 s** to stop it. (Expect this after every flight once it is charged; unplug, then press the button.)
5. Paste [`config/velox-5in/buzzer.txt`](../config/velox-5in/buzzer.txt) in the CLI: signal loss, low battery, arming and GPS status beep; no beeping on USB at the desk.

**Use:** quad lost with the battery still in: flip **SC down**. Battery gone: the finder beeps by itself after 30 s. After a signal loss it also beeps once failsafe has disarmed the quad.

**Spare:** the 2-wire buzzer from the Manta kit (red to BZ+, black to BZ−) works as a plain buzzer, but goes silent without the flight battery. Keep it as a replacement.

### Notes

- SCL/SDA sit right next to the **BOOT button**. Keep solder and wires off the button, or the FC boots into the bootloader (red LED only).
- Solder ground connections cleanly. A loose GND was most likely the cause of the early USB dropouts.
- Do not remove the Bluetooth module. It uses UART6 and allows configuration from a phone.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](04-velox-wiring.md)</sub>

---

## Velox 5in: Betaflight configuration

Firmware: Betaflight 4.5.1 (target TMOTORVELOXF7SE). Configurator: Betaflight App 2026.6 (desktop or app.betaflight.com in Chrome/Edge).

The setup is tuned for a beginner: always Angle, 30° tilt, no Airmode. Since 2026-12-27 the throttle and stick taming is on the radio's taming dial ([way C](16-tuning-betaflight-vs-radio.md)); everything else on this page stays in Betaflight. Why, the exact values and how to raise them step by step: [Taming the beast](06-velox-taming-the-beast.md). The full CLI backup is in [config/velox-5in/betaflight-4.5.1-diff.txt](../config/velox-5in/betaflight-4.5.1-diff.txt).

### Ports

| UART | Configuration/MSP | Serial RX | Sensor | Peripheral |
|---|---|---|---|---|
| USB VCP | on | | | |
| UART1 | on | | | |
| UART2 | | | | VTX (TBS SmartAudio) |
| UART3 | | on | | |
| UART5 | | | GPS 57600 | |
| UART6 | on (Bluetooth) | | | |

### Configuration

- Receiver: serial, CRSF
- ESC protocol: DShot600, bidirectional DShot on, 14 motor poles
- Motor direction reversed (props-out)
- Features on: GPS, telemetry, OSD, LED strip, channel forwarding, servo tilt
- **Airmode off**
- Gyro alignment CW 180°, accelerometer calibrated

### Sensors

| Sensor | Status |
|---|---|
| Gyro/accelerometer ICM-42688-P | on |
| Barometer DPS310 | on |
| Magnetometer (compass in the GPS) | connected; see below to enable |

#### Enabling the compass

1. **Sensors** tab → turn on **Magnetometer** → save (reboots).
2. Check on the Setup tab that "MAG" is detected.
3. **Calibrate:** Setup → "Calibrate magnetometer", then rotate the quad in every direction for 30 seconds (away from metal and battery leads).
4. **Check alignment:** point the quad north; the heading on the Setup tab should read about 0°. Otherwise adjust the magnetometer alignment.
5. On Betaflight 4.5.1 the compass only adds a heading. It becomes useful with Position Hold in newer firmware (see the [roadmap](26-roadmap.md)).

A badly calibrated compass can disturb GPS Rescue. If in doubt, leave it off.

### Modes

| Mode | Channel | Range | Pocket switch |
|---|---|---|---|
| ARM | AUX1 | 1575–2100 | SA |
| ANGLE | AUX2 | 900–2100 (always on) | SB |
| GPS RESCUE | AUX4 | 1625–2100 | SD |
| FLIP OVER AFTER CRASH | AUX3 | 1300–1700 | SC middle |
| BEEPER | AUX3 | 1825–2100 | SC down |

HORIZON is removed. **SC must be up before takeoff**, otherwise turtle mode is active.

### Failsafe and GPS Rescue

| Setting | Value |
|---|---|
| Stage 2 procedure | GPS Rescue |
| Failsafe switch action | Stage 1 |
| Altitude mode | max altitude, initial climb 10 m |
| Minimum satellites | 8 |
| Arm without GPS fix | **on** (turn off after testing Rescue) |
| Rescue hover throttle | 1275 (log suggests 1190) |

### Rates and throttle (rate profile 1)

| Setting | Value |
|---|---|
| Rates type | Actual |
| Center sensitivity roll / pitch / yaw | 40 / 40 / 70 |
| Max rate | 670 °/s |
| Expo | 0 |
| Throttle limit | scale, **50 %** (OFF once the radio's taming dial is active) |
| Throttle mid | **0.37** (matched to hover point) |
| Throttle expo | **0.5** |

### PID profile 1

- PIDs and filters at defaults, all sliders 1.00
- Angle limit: **30°**
- Angle strength: 50

### Battery and current

| Setting | Value |
|---|---|
| Cell voltage min / max / warning | 3.3 / 4.3 / 3.5 V |
| Capacity | 1300 mAh |
| OSD capacity alarm | 1000 mAh |
| Voltage scale | 110 |
| Current scale | **94** since 2026-12-27 (was 200 and read about half; calibrated with the charger, see [flight math](24-flight-math.md#7-current-sensor-calibration)) |

### Blackbox: record, download, evaluate

Same on both quads (Velox 128 MB flash, Argus 16 MB). Log rate 1/4 (2 kHz), set by the [base configuration](../config/shared/base-both-quads.txt).

1. **Before the session:** battery on, USB. For a test flight paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) in the CLI first (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, `save`): 4 kHz with the raw gyro, for the [noise analysis](25-noise-and-filters.md). Then Blackbox tab → **Erase flash**, so the flash holds only the new flights.
2. **Fly.** Each arm–disarm becomes its own log inside the file.
3. **Download:** battery on, USB, Blackbox tab → **Activate Mass Storage Device**. The FC shows up as a USB drive; copy the `.BBL` file(s) to the PC, then eject the drive (the FC reboots). Fallback if the drive does not appear: **Save flash to file** (slower).
4. **Quick summary:** `python tools/bbl_summary.py LOG00001.BBL` gives hover throttle, voltages and current (needs `blackbox_decode`, see the tool's header). After [tuning manoeuvres](31-scripted-manoeuvres.md): `python tools/tuning_report.py LOG00001.BBL` for step response, frequency response and hints.
5. **Look at it:** open the file in the [Betaflight Blackbox Explorer](https://blackbox.betaflight.com/) (in the browser), or send it for evaluation together with start voltage, landing voltage and the mAh the charger put back.
6. **Erase flash** again once the file is safe on the PC.

### OSD

Font uploaded. Layout v2 (2026-12-26), ready to paste: [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt).

![OSD layout v2 preview](images/osd-preview.png)

```
|                              |
| LQ100        S12      3.92V  |
| 420mA                ^ 45m   |
| A12m                  32kh   |
|                              |
|                              |
|            -+-               |
|                              |
|                              |
| T38%                         |
| ANGL                  02:14  |
|         LAND NOW             |
|                              |
```

| Where | Element | Why |
|---|---|---|
| top row | link quality, GPS satellites, cell voltage | "is everything still fine?" at one glance |
| left | mAh, altitude, throttle | throttle doubles as **dial indicator**: with the radio scaling it tops out at the dial's value (50 % fully left) |
| right | home arrow and distance, speed, armed time | the way back and the clock |
| bottom | flight mode, warnings | |
| centre | crosshair only | free view |

Changes from layout v1: RSSI dBm hidden (duplicates link quality); altitude, GPS speed and throttle added; one character margin on every side, because the HDMI Link window in the Quest and some screens crop the edges.

**Alarms:** 3.5 V per cell warning, 3.3 V critical, link quality below 70, altitude above 100 m, distance above 300 m, armed time 4 min. The mAh value and the 1000 mAh alarm are meaningful only after the [current calibration](24-flight-math.md#7-current-sensor-calibration).

**Post-flight statistics** (OSD tab → Statistics, tick): minimum battery, maximum current, used mAh, maximum speed, maximum altitude, maximum distance, armed time, minimum link quality.

The layout uses rows 0–12 (NTSC height). With a PAL camera there are three more rows; the bottom elements then sit a little higher than the edge, which is fine.

### Video transmitter

VTX table with 5 bands (A, B, E, F, R) and one power level (25 mW). Set to R4 = 5769 MHz. Because SmartAudio does not respond, this does not reach the VTX. Channel and power are set with the button on the VTX.

### DShot beacon

No buzzer fitted. Beacon tone 1, **RX_LOST** and **RX_SET** on: the motors beep on signal loss and via the beeper switch (SC down). A JHE42B finder buzzer with its own battery is ready to fit ([wiring and settings](04-velox-wiring.md#buzzer-jhe42b-finder-lost-model-beeper)).

### Operating rules

- The FC reboots after every save. If only the red LED is lit afterwards, unplug everything and wait.
- Over Bluetooth, only change single values in the GUI. **Never save when fields are empty or show 0.**
- CLI, backups, blackbox download and flashing over USB only.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](05-velox-betaflight.md)</sub>

---

## Velox 5in: taming the beast

The first start went wrong in the most instructive way. Out of the box, a 5" quad on 6S is a race machine, not a trainer: about 10 : 1 thrust-to-weight and up to 150 km/h ([flight math](24-flight-math.md)). Seven settings turned it into something a beginner can hover, steer and land.

> **Where the limits live now:** this page documents the Betaflight values that tamed the quad on 2026-12-24. Since 2026-12-26 the throttle and stick limits are managed on the radio with the taming dial S1 ([way C](16-tuning-betaflight-vs-radio.md#way-c-the-taming-dial-chosen)); `angle_limit`, `thr_mid`, `thr_expo` and Airmode off stay in Betaflight (`thr_mid` then becomes 19). These tame values are also the default of the shared [base configuration](../config/shared/base-both-quads.txt) for both quads.

### The first start: an untamable monster

On 2026-12-24 the quad flew for the first time with Betaflight's default rates and full power. It was far too radical:

- **Brutal acceleration.** A touch of throttle shot it upwards. Full stick drew up to **139 A**, and the pack sagged to **3.1 V per cell**.
- **Partly in Acro.** With switch SB fully up the quad was in Acro mode: no self-levelling, so every small stick input kept it tilted until corrected.
- **Tilt and flip.** In Angle mode it could tilt to 60°, which on 6S means a sprint across the field within a second.
- **Bouncing landings.** Airmode kept the PID loop working on the ground, so the quad hopped instead of settling.
- **Shaky hands.** After the first packs the pilot's hands were shaking more than the quad.

Four flights, all short, none controlled. Verdict from the blackbox: a monster that does exactly what it is told, far too fast.

### What tamed it

| Setting | Default (4.5.1) | Beginner | What it does |
|---|---|---|---|
| ANGLE mode | on a switch | **always on** (AUX2 900–2100) | Self-levelling: let go of the right stick and it rights itself |
| HORIZON / Acro | on SB | **removed** | No way to fall into Acro by accident |
| `throttle_limit_type` / `throttle_limit_percent` | OFF / 100 | **SCALE / 50** | Full stick = half the power, spread over the whole stick travel |
| `angle_limit` | 60° | **30°** | Maximum tilt halved, so top speed is much lower |
| `roll_rc_rate` / `pitch_rc_rate` | 7 (70°/s centre) | **4 (40°/s)** | Calmer response around the stick centre |
| `thr_mid` | 50 | **37** | Throttle curve centred on the real hover point (37 % stick, from the blackbox) |
| `thr_expo` | 0 | **50** | Finer throttle around hover, less jumping up and down |
| Airmode | on | **off** | No bouncing on landing; motors idle when the throttle is down |

![Blackbox before and after](images/blackbox-before-after.png)

*Blackbox, 30 s each: the first start (orange) spikes to 60 % motor output and over 60 A (current reading uncalibrated), sagging the pack to 3.4 V per cell; the tamed quad (blue) hovers steadily at about 18 % motor output.*

Result on the next session: 6.7 minutes continuously in Angle, a steady hover at about 37 % stick and about 19 % motor output, and calm landings. Details are in [07-velox-troubleshooting.md](07-velox-troubleshooting.md).

### Copy-paste CLI (Betaflight 4.5)

Paste into the CLI tab and press Enter. The quad saves and reboots.

```
feature -AIRMODE
aux 1 1 1 900 2100 0 0
aux 2 0 0 900 900 0 0

profile 0
set angle_limit = 30

rateprofile 0
set thr_mid = 37
set thr_expo = 50
set roll_rc_rate = 4
set pitch_rc_rate = 4
set throttle_limit_type = SCALE
set throttle_limit_percent = 50

save
```

`aux 1` puts ANGLE on AUX2 over the full range, so it is always on. `aux 2` clears the old HORIZON slot. Check the Modes tab afterwards: ANGLE must be yellow whatever position SB is in.

`thr_mid` is specific to this quad. For another build, read the hover stick from a blackbox log ([tools/bbl_summary.py](../tools/bbl_summary.py) prints `hover_stick`) and set `thr_mid` to that percentage.

### Letting the beast out again, step by step

Turn the taming dial a little further only after a few relaxed packs at the current position. The dial S1 on the radio sets throttle and stick travel stepless ([setup](16-tuning-betaflight-vs-radio.md#way-c-the-taming-dial-chosen)); raise `angle_limit` in Betaflight alongside:

| Dial S1 | Throttle | Stick travel | `angle_limit` (Betaflight) | Mode plan (you change it in Betaflight) |
|---|---|---|---|---|
| fully left (now) | 50 % | 60 % | 30° | Angle always |
| a quarter | ≈ 62 % | 70 % | 40° | Angle always |
| middle | 75 % | 80 % | 50° | Angle always |
| three quarters | ≈ 88 % | 90 % | 60° | when ready: Angle on a switch, Acro practised in the simulator first |
| fully right | 100 % | 100 % | – | later: Acro with Airmode on, for freestyle |

**The dial never changes the flight mode.** It only scales throttle and stick travel. The quad stays in Angle at every dial position, also fully right, because Angle is always on in the [base configuration](../config/shared/base-both-quads.txt). The last column is the training plan: moving Angle onto a switch and switching Airmode on are deliberate changes in Betaflight, made only when you are ready.

`thr_expo` stays. `thr_mid` changes once, from 37 to **19**, when the throttle limit moves to the radio: Betaflight then sees the scaled signal ([why](16-tuning-betaflight-vs-radio.md#moving-from-the-current-setup-betaflight-limits-to-the-dial)).

### Lessons

- **A 6S 5" is not a trainer.** Start tamed and raise the limits, never the other way round.
- **Practise in a simulator first** (Liftoff, Uncrashed, Velocidrone), with the same rates as the real quad.
- **Know your disarm switch blind.** It is the only real emergency stop.
- **Land at 3.5 V per cell.** The first session went down to 2.9 V, which damages the pack.
- **Fly the blackbox.** One log showed the hover point, the Acro phases and the current peaks better than any feeling.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](06-velox-taming-the-beast.md)</sub>

---

## Velox 5in: troubleshooting and findings

Most problems came from settings or a poor ground connection, not from faulty hardware.

### Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| USB drops, red LED only, Code 43 | FC stuck in bootloader after reboot; likely loose GND, possibly BOOT button pressed | Re-soldered GND; keep wires off the BOOT button; wait after reboot, battery first |
| Firmware flash fails | DFU device not recognised (Code 43) | Stayed on 4.5.1; test DFU detection before trying again |
| Zadig warning | driver replaced on the wrong device | Only "STM32 BOOTLOADER" (0483:DF11) gets WinUSB, never the normal COM port (0483:5740) |
| RXLOSS, no channels | receiver not bound or bound wrong | Reset RP3 via WiFi and rebound |
| Half-loaded tabs over Bluetooth | unstable BLE link | Do not save, reconnect; important changes over USB |
| Grey "UUUU" image | camera unpowered, OSD font missing | Camera bridge to 5V, font uploaded |
| GPS icon red, 0 satellites | tested indoors | 7–9 satellites outdoors; wiring is correct |
| Motors rev up without props | control loop (I-term, Airmode) with no load | Normal; test briefly on the ground, then disarm |
| Quad far too aggressive | partly flown in Acro (SB fully up), full power | Angle always on, throttle 50 %, angle 30°, center 40 ([details](06-velox-taming-the-beast.md)) |
| Bounces on landing | Airmode keeps regulating on the ground | Airmode off, disarm right after touchdown |
| Odd transition hover/descend | hover at ~37 % stick, curve center at 50 % | Throttle mid 0.37 |
| SmartAudio "Device ready: off" | green wire on T2 probably wrong | VTX set by button for now; fix: [step by step](#fixing-smartaudio-vtx-control-from-the-fc) |
| Drift while hovering | no position hold; indoor recirculation | Fly outdoors; calibrate accelerometer on a level surface |
| Does not lift off, motors drift far apart, roll I-term climbs in a straight line | props on the wrong motors (2026-12-27) | Disarm, check props against motor direction ([below](#checking-prop-direction)) |
| Arming callout, but motors do not spin | Betaflight refused to arm; the radio speaks on SA regardless | Look at the reason: Setup tab "Arming disable flags", or `FM` = `!ERR` in the radio telemetry; refused arms leave no blackbox log |
| mAh counter far too low | current scale 200 not matched to the V70A | Fixed 2026-12-27: `ibata_scale = 94` ([calibration](24-flight-math.md#7-current-sensor-calibration)) |
| Ground station page: "Failed to open serial port" | COM port held by another program, or the browser (Opera) | Use Edge or Chrome; close Betaflight App, Companion, slicers, Arduino IDE (also in the tray); replug. Still busy: find the program holding it ([connection problems](30-ground-station.md#connection-problems)) |

### Blackbox logs from 2026-12-24

Before/after comparison as a chart: see [Taming the beast](06-velox-taming-the-beast.md).

**First flights (old settings):** four flights partly or fully in Acro, current peaks up to 139 A logged (sensor not yet calibrated then), voltage sag to 3.1 V per cell.

**Second session (beginner settings):** 6.7 minutes continuously in Angle.

| Measurement | Result |
|---|---|
| Hover stick | 1365–1390 (~37 %) |
| Motor output at hover | ~19 % |
| Battery at start | 23.0 V = 3.83 V/cell (storage charge, about half full) |
| Battery at end | down to 17.5 V under load (2.9 V/cell, too low) |
| GPS | 7–9 satellites |
| Vibration | unremarkable |
| mAh counter | 246 mAh logged for ≈ 650 mAh used: current sensor read far too low (calibrated on 2026-12-27) |

Analysed with [tools/bbl_summary.py](../tools/bbl_summary.py).

### Fixing SmartAudio (VTX control from the FC)

**Status:** not working ("Device ready: off"). Channel and power are set with the VTX button, so flying is not affected. With SmartAudio working, the VTX channel and power can be changed from the OSD menu or the Betaflight app, and the VTX can start in pit mode on the bench.

**Most likely cause:** the wrong VTX wire is on T2. The Unify Pro32 DP has a 7-pin JST-GH harness; the pinout is a drawing in the [TBS manual](https://team-blacksheep.com/media/files/tbs-unify-pro32-manual.pdf), not printed on the cable. The green wire was assumed to be SmartAudio; the white wire is the other candidate.

**Step by step** (props off, battery for power, USB for the app):

1. **Find the SmartAudio pin in the manual.** Open the pinout drawing of the *PRO32 HV / DP* and note which harness position is SmartAudio. Follow that position to the wire colour on your harness.
2. **Only one wire on T2.** Desolder the current green wire from T2 and insulate it. Solder the SmartAudio wire (per step 1) to **T2** (UART2 TX). SmartAudio is a one-wire, half-duplex line: TX pad only, nothing on R2.
3. **Never connect the 5 V output** of the VTX harness to anything but the camera, and never two outputs to one pad.
4. **Betaflight Ports tab:** UART2 → Peripherals = **VTX (TBS SmartAudio)**, nothing else on UART2. Save.
5. **VTX table:** must be loaded (Video Transmitter tab, bands A, B, E, F, R; power level 25 mW). Already done on this quad.
6. **Power cycle with battery** (USB alone does not power the VTX). Wait 10 s, then open the **Video Transmitter** tab: *Device ready: yes* means it works.
7. **Test:** set R4 / 25 mW in the tab, save, check on the Skydroid that the picture stays on 5769 MHz.
8. **Still "off":** swap to the other candidate wire (only one on T2 at a time), repeat 4–7. If neither works, check the T2 joint with a multimeter (continuity from the pad to the VTX connector pin).
9. **Last resort:** keep using the button menu (hold 3 s for the menu; red LED = item: 1 channel, 2 band, 3 power; blue LED = value).

Do not change the VTX power above 25 mW; that is the legal limit in Germany.

### Checking prop direction

Props-out: front right and rear left spin clockwise ("R" props), front left and rear right counter-clockwise. **Blow test:** push a pen through the hub, label up, blow from above; the prop turns in its working direction.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](07-velox-troubleshooting.md)</sub>

---

## Velox 5in: lessons learned

Everything that went wrong or surprised us during the build and the first flights, in one place, with the fix. Details are in the linked docs.

### Build and wiring

| Lesson | What happened | Do this |
|---|---|---|
| **Ground is everything** | USB kept disconnecting, the FC hung in the bootloader (red LED only) after reboots | Check every GND joint first; a reflowed ground fixed it ([troubleshooting](07-velox-troubleshooting.md)) |
| **Solder bridges decide the voltage** | No camera picture until the camera pads were bridged to 5V; the VTX pads are bridged to 12V | Read the FC's voltage-select pads before powering anything ([wiring](04-velox-wiring.md)) |
| **Plan every wire up front** | The compass (SDA/SCL) was forgotten at first and added later | List I2C, UART and power for every part before soldering |
| **SmartAudio is optional** | VTX control never answered on T2, but picture and OSD worked | Set channel and power with the VTX button; leave the wire for later |
| **Smoke stopper on first power-up** | – | Always use one for the first battery plug-in after soldering |

### Betaflight and radio

| Lesson | What happened | Do this |
|---|---|---|
| **Radio off = fake mode states** | The Modes tab showed turtle as active because all channels sat at 1500 | Check modes only with the radio on and bound |
| **LBT and FCC do not mix** | – | Radio and receiver must run the same ELRS regulatory domain (here LBT, EU) |
| **Check motor direction in the Motors tab** | One motor spun the wrong way at first | Props off, spin each motor, fix direction in the ESC or with `yaw_motors_reversed` for props-out |
| **Flashing can fail on Windows drivers** | DFU device not recognised (Code 43); stayed on 4.5.1 | Fix drivers with ImpulseRC Driver Fixer or Zadig, use the BOOT button ([firmware update](21-firmware-update.md)) |
| **GPS needs the sky** | No fix indoors; 7–9 satellites outside | Test GPS outside; allow arming without fix only while testing |

### Flying

| Lesson | What happened | Do this |
|---|---|---|
| **A 6S 5" is not a trainer** | First start with default rates and full power: brutal acceleration, flips, partly in Acro | Start tamed: Angle always on, 50 % throttle, 30° tilt ([taming the beast](06-velox-taming-the-beast.md)) |
| **Airmode makes it hop on landing** | The quad bounced instead of settling | Airmode off until Acro is learned |
| **Set `thr_mid` to the real hover point** | The switch from hover to descent felt odd | Read the hover stick from a blackbox log (`tools/bbl_summary.py`) and set `thr_mid` to it (37 here) |
| **Land at 3.5 V per cell** | The first session flew a pack down to 2.9 V per cell | Flight timer on the radio (3:30) and a voltage alarm |
| **Calibrate the current sensor with the charger** | The log showed 246 mAh for a flight that took the pack to 3.2 V per cell; on 2026-12-27 it counted 343 mAh where the charger put back 734 | `ibata_scale` = old × logged / charged (200 → 94); a larger scale means a smaller current |
| **Voltage under load looks emptier than the pack is** | 3.60 V per cell in hover after 8.5 min, but only 56 % of the pack used | Two-stage warning on the radio; with a calibrated sensor land by mAh (≈ 1000) |
| **Check the props before every first flight** | Props on the wrong motors: the quad would not lift, motors drifted apart, the I-term ramped | Prop direction check on the preflight list; the log shows the signature |
| **The radio callout is not "armed"** | Arming was sometimes refused while the radio still spoke the dial value | Armed = motors spin at idle; otherwise read the arming flags |
| **An EdgeTX logical switch "duration" is a minimum on-time, not a limit** | The manoeuvre gate had duration 25 s meant as a cap; it held the switch on, the mixes replaced the sticks, and roll/pitch/yaw were dead after a manoeuvre (found in the simulator) | Manoeuvre values are now added to the sticks, the gate has no duration, and a test checks every model |
| **Weigh everything once** | 470 g + 206 g battery = 676 g, matched the scale | Real weights make the flight math trustworthy |
| **Fly the blackbox** | One log showed hover point, Acro phases and current peaks better than any feeling | Log every session and look at it |

### Process

- **Document as you go.** This repo was written during the build, not after; every fix above is findable again.
- **One change at a time.** Change a setting, hover, compare the blackbox. Several changes at once hide the cause.
- **Practise in the simulator** with the same rates as the real quad before raising the limits.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](08-velox-lessons-learned.md)</sub>

---

## Argus 5in: parts and build

The **Argus 5in** is built from parts: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors and GPS. Like the **Velox 5in**, it is named after its flight controller stack, because both quads share the same frame. Next: [wiring](10-argus-wiring.md), [Betaflight](11-argus-betaflight.md), [first flight](12-argus-first-flight.md).

### Drone

| Part | Model | Qty | Function | Price (approx.) |
|---|---|---|---|---|
| Frame | Axisflying Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm arms | 1 | 5" frame, same as the Velox 5in | ≈ 60 € |
| Flight controller | Axisflying Argus ECO F722 | 1 | STM32F722, ICM-42688-P gyro, DPS310 barometer, 16 MB blackbox, target SPEDIXF722 | ≈ 85 € (stack incl. ESC) |
| ESC | Axisflying Argus ECO 60 A 4in1, 32-bit | 1 | DShot600, bidirectional DShot | in the stack |
| Motors | Axisflying AE2505 1750 KV | 4 | propulsion | ≈ 22 € each, ≈ 90 € |
| Props | HQProp R29 (5.1 × 2.9 × 3) | 4 + spares | 2× CW, 2× CCW | ≈ 4 € per set of 4 |
| Receiver | RadioMaster RP3 ELRS | 1 | 2.4 GHz, CRSF, LBT, same as the Velox | ≈ 26 € |
| GPS | GPS module under the GoPro mount (model on the label) | 1 | GPS Rescue, home arrow; compass if fitted (I2C) | ≈ 15–20 € |
| Video transmitter | Axisflying Smurfs V2 | 1 | analog 5.8 GHz, 25–1600 mW, IRC Tramp; use max. 25 mW | ≈ 50–55 € |
| Antenna | RHCP antenna (included), MMCX | 1 | VTX antenna, same polarisation as the Velox | ≈ 10 € |
| Camera | analog FPV camera, 1200 TVL | 1 | in aluminium side plates | ≈ 20 € |
| Capacitor | low-ESR electrolytic | 1 | at the ESC's XT60 input | ≈ 1 € |
| Mount | 3D-printed GoPro mount with GPS bay | 1 | front | printed, ≈ 0 € |
| Battery | 6S 1300–1800 mAh, XT60 | – | shared with the Velox (1300 mAh) | shared with the Velox |
| **Total** | | | | **≈ 370 € (without batteries)** |

*Prices: German and international shops (USD converted), December 2026, rounded; the stack, motors and VTX are often only sold abroad, so prices vary more; they change with sales and stock. Tools and the ground station are not included.*

The ground station (Pocket, Skydroid, charger) is shared with the Velox: [Velox parts](03-velox-parts.md#ground-station-and-accessories).

### Specs and comparison

| | Velox 5in (self-built) | Argus 5in (self-built) |
|---|---|---|
| Frame | Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm carbon arms | **same frame** |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, **1750 KV** |
| ESC | Velox V70A | Argus ECO 60 A, 32-bit |
| Flight controller | Velox F7 SE | Argus ECO F722 |
| Gyro / baro | ICM-42688-P / DPS310 | ICM-42688-P / DPS310 |
| UARTs / BEC | 6 UARTs | 5 UARTs, 5 V 3 A and 12 V 2 A |
| ESC current | 70 A continuous | 60 A continuous, 70 A peak, telemetry |
| Blackbox | 128 MB | 16 MB |
| VTX | TBS Unify Pro32 DP (SmartAudio) | Axisflying Smurfs V2, 25–1600 mW, **IRC Tramp** |
| VTX antenna | TBS Airscrew RHCP | Prism V2 (an RHCP antenna is included) |
| Camera | HGLRC L2 | analog, 1200 TVL |
| Receiver | RadioMaster RP3 (ELRS 2.4 GHz) | **same:** RadioMaster RP3 (ELRS 2.4 GHz) |
| GPS | HGLRC M100-5883 with compass | under the GoPro mount, model not published (check the label) |
| Props | Gemfan Hurricane 51466 | HQProp R29 (5.1 × 2.9 × 3) |
| Weight without battery | **470 g** (measured) | **448 g** (a review unit weighed 471 g) |
| Battery | 6S 1300 mAh | 6S, 1300–1800 mAh recommended (XT60) |
| Flight time (manufacturer) | ≈ 9 min hover / 4 min freestyle (calculated) | 5–10 min |

Both quads use the **same Manta 5 SE V2 DC frame**: arms, plates, printed parts and screws are spares for each other.

**The short version before the first flight** (details in [Betaflight](11-argus-betaflight.md)):

1. **VTX to 25 mW.** The Smurfs V2 can send up to 1600 mW; only 25 mW is legal in Germany. Set it in the VTX tab (or OSD menu) and check it.
2. **Fit the included RHCP antenna**, so both quads match the Velox and the Skydroid (same polarisation, more range).
3. **Same channel only when flying alone.** Give it its own channel (e.g. R2) if both quads are ever on at the same time.
4. Bind to the Pocket and paste the shared, very tame [base configuration](../config/shared/base-both-quads.txt): same modes, failsafe and feel as the Velox ([radio setup, step 8](15-radio.md#step-8-argus-and-simulator-models)).
5. With 1750 KV it is about 10 % slower than the Velox; that is why its taming dial starts at about 55 % throttle.

### Build

The Argus is **built by hand from parts**: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors, camera, Smurfs V2 VTX, RadioMaster RP3 receiver and GPS, the same way as the Velox.

| Step | What |
|---|---|
| 1 | **Parts check:** lay out all parts, compare with the [specs table](#specs-and-comparison), photograph them for this repo |
| 2 | **FC on USB first:** read target and version, save `diff all`, `serial`, `resource` as the stock baseline ([Betaflight, step 2](11-argus-betaflight.md#2-read-the-fc-before-soldering)) |
| 3 | **Frame:** assemble arms and plates, threadlocker on the frame screws ([screw list](01-tools-and-materials.md#frame-hardware-kit)) |
| 4 | **Motors and stack:** mount the motors, solder the motor wires to the ESC, XT60 lead with capacitor, then the FC on its harness |
| 5 | **Peripherals:** receiver (CRSF), GPS (and compass, if fitted), VTX control (**IRC Tramp**), camera and VTX power at the right BEC voltage; fill in the [wiring](10-argus-wiring.md) tables |
| 6 | **Smoke stopper** on the first power-up, then Betaflight: ports, modes, VTX table, motor direction |
| 7 | [Betaflight](11-argus-betaflight.md) steps 3–9, then the [first flight](12-argus-first-flight.md): same radio, switches and taming dial as the Velox |
| 8 | Document the build: photos (`hardware/argus-5in/images/`), real pads in the [wiring](10-argus-wiring.md) tables, final `diff all` |

### Check the hardware first

The parts vary between batches and sources:

| Part | Rotorama spec / manual | Oscar Liang review unit |
|---|---|---|
| Flight controller | Argus ECO F722 (16 MB blackbox, DPS310 baro) | Axisflying H743 PRO, Betaflight 2025.12.1 |
| ESC | Argus ECO 60 A, 32-bit | BLHeli_32 v32.9 |
| VTX | Smurfs V2, 25–1600 mW | analog, 1.6 W |
| Weight | 448 g | 471 g measured without battery |

So the first job is to find out what **these** parts are ([Betaflight, step 2](11-argus-betaflight.md#2-read-the-fc-before-soldering)). Everything that depends on the board (UARTs, target, VTX protocol) is filled in from the parts themselves, not from a datasheet. The receiver is the same RadioMaster RP3 as on the Velox.

### Legal status

Built from parts, the Argus counts as **privately built** and flies in **A3**, like the Velox ([regulations](02-regulations.md)). The Manta5 SE V2 DC it is built from has no class mark; sold fully assembled, its manual places it outside the open category. How a build from such parts is classified is not officially defined, so have it confirmed by the LBA or a model flying association (DMFV, DAeC) and note the answer here.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](09-argus-parts.md)</sub>

---

## Argus 5in: wiring

All peripherals connect directly to the Argus ECO F722, like on the [Velox](04-velox-wiring.md). TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The full schematic with connection list is in [hardware/argus-5in/wiring-diagram.html](../hardware/argus-5in/wiring-diagram.html).

The plan comes from the Betaflight target of the FC (**SPEDIXF722**, the firmware name Axisflying gives for the Argus ECO F722) and the Smurfs V2 manual. Pad names on the silkscreen can differ: check them on the board and confirm with `resource` ([Betaflight, step 2](11-argus-betaflight.md#2-read-the-fc-before-soldering)) before soldering.

![Argus wiring schematic (planned)](images/argus-wiring-schematic.png)

*Planned: dashed = not yet soldered, ? = wire colour from the part.*

![Argus system overview](images/argus-system-overview.png)

### What the target tells us

| Item | SPEDIXF722 default |
|---|---|
| Serial RX | **UART2** (the receiver goes here) |
| UARTs | UART1, 2, 3, 4, 6 (TX + RX); UART5 RX only (ESC telemetry, not needed with bidirectional DShot) |
| I2C | I2C1: barometer and an external compass |
| Gyro / baro / blackbox | ICM-42688-P (SPI), DPS310, 16 MB flash |
| OSD | MAX7456 (analog OSD) |
| Voltage / current | ADC, current scale **200** by default (calibrate, step 8) |
| Extras | beeper, LED strip, camera control, PINIO1 (USER1 switch) |

### UART assignment (planned)

| UART | Device | Pads | Betaflight Ports tab |
|---|---|---|---|
| USB VCP | Configurator | USB-C | MSP |
| UART1 | MSP spare (USB-UART adapter, Bluetooth) | T1 / R1 | MSP |
| UART2 | RadioMaster RP3 (CRSF) | T2 / R2 | Serial Rx |
| UART3 | GPS | T3 / R3 | Sensors: GPS |
| UART4 | Smurfs V2 VTX control | T4 | Peripherals: VTX (IRC Tramp) |
| UART6 | free (HD connector on many Axisflying FCs) | T6 / R6 | |
| I2C | compass in the GPS | SDA / SCL | |

The matching CLI lines are in [`config/argus-5in/ports-planned.txt`](../config/argus-5in/ports-planned.txt).

### Receiver RadioMaster RP3

Same receiver and wire colours as on the Velox.

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R2 |
| Green | RX | T2 |
| Red | 5V | 5V |
| Black | GND | G |

### GPS (under the GoPro mount)

Model not published; read the label. Check the wire colours against the label before soldering or plugging in.

| Signal | FC pad |
|---|---|
| GPS TX | R3 |
| GPS RX | T3 |
| VCC | 5V |
| GND | G |
| SDA (only with compass) | SDA |
| SCL (only with compass) | SCL |

### Video transmitter Axisflying Smurfs V2

Pins as marked on the VTX housing (Smurfs V2 manual).

| VTX pin | Signal | FC pad |
|---|---|---|
| DC | power, 7–36 V | 12V (or VBAT) |
| G | GND | G |
| R | IRC Tramp control | T4 |
| V | video in | VTX / VO (OSD video out) |

Antenna on before power (MMCX, push straight until it clicks). Load the Smurfs V2 VTX table in the Video Transmitter tab.

### Camera (analog, 1200 TVL)

| Signal | FC pad |
|---|---|
| VCC | 5V (check the camera's voltage range on its label) |
| GND | G |
| Video | CAM / VI |

### Power

![Frame top view: motor order and prop direction](images/argus-frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60 in the rear mount, low-ESR capacitor at the ESC pads |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor; motor direction is set later in the ESC configurator or Betaflight |
| BEC | 5 V 3 A (receiver, GPS, camera), 12 V 2 A (VTX) |

After soldering: smoke stopper, then `resource` and `status` in the CLI, and enter the real pad names in the tables above.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](10-argus-wiring.md)</sub>

---

## Argus 5in: Betaflight

Setup step by step until the Argus carries the same radio, switches, base configuration and OSD as the [Velox](05-velox-betaflight.md). Then the [first flight](12-argus-first-flight.md).

Props **off** for every step until the first hover.

### 1. Check and photograph the parts

- [ ] Photos of the parts, the FC pads and the VTX label, for this repo (`hardware/argus-5in/images/`).
- [ ] Check the motor direction markings; mount the HQProp R29 (5.1 × 2.9 × 3) props only at the very end, matching the markings.

### 2. Read the FC before soldering

1. USB-C to the PC, battery on (VTX and GPS need battery power), Betaflight App.
2. Note board target and Betaflight version from the top bar.
3. CLI: `diff all` → save as [`config/argus-5in/stock-diff.txt`](../config/argus-5in/).
4. CLI: `serial` and `resource` → save next to it. This gives the real UART map for the [wiring tables](10-argus-wiring.md#uart-assignment-planned).
5. Ports tab: screenshot.
6. **GPS and compass:** the GPS model is not named by Axisflying, Rotorama (not even in the German manual) or the review. Lift the GoPro mount and read the label; in the CLI, `status` shows the GPS chip (e.g. M10) and whether a magnetometer is detected (Setup tab sensor icons too). Note both in the [parts table](09-argus-parts.md#drone).

Never change anything before this baseline exists.

### 2a. Flash the latest Betaflight

The Argus gets the newest stable firmware with all features, including **Altitude Hold** and **Position Hold** for the [hold button](15-radio.md#hold-button-se-argus-only).

1. Check [betaflight.com/releases](https://betaflight.com/releases) for the latest stable version; on 2026-12-27 that is **2026.12.2**. Use the Betaflight App of the same version.
2. Board unplugged, **no battery**. Open the app, plug in USB, do **not** click Connect.
3. **Firmware Flasher:** board **SPEDIXF722** (the target from step 2), version **2026.12.2**, **Full chip erase** on.
4. Build options in addition to the defaults: **GPS**, **Magnetometer**, **Altitude Hold**, **Position Hold**, **Flight Plan**, **LED Strip**; receiver **CRSF**, telemetry **CRSF**, VTX **IRC Tramp**. If the build is too big for the F722, leave out LED Strip first, then Flight Plan.
5. **Load Firmware [Online]**, wait for the cloud build, **Flash Firmware**, until "Programming: SUCCESSFUL". No DFU device: [BOOT button and driver fix](21-firmware-update.md#flashing).
6. Connect. **Setup tab:** tilt the quad by hand; the 3D model must follow exactly. If not: Configuration → Board Alignment, fix, save. Never fly with a wrong orientation.
7. Ports: paste [`ports-planned.txt`](../config/argus-5in/ports-planned.txt) once `resource` confirms the pads, then check with `peripherals`.

The stock `diff all` from step 2 is only a record: **never paste it** into 2026.12, its format is older.

### 3. Receiver: same radio as the Velox

1. ExpressLRS **LBT** on the receiver (receivers often ship with FCC firmware, which cannot bind to the LBT Pocket). Check over the receiver's WiFi page; flash LBT if needed, same major version as the Pocket.
2. Bind: battery in and out three times until the LED blinks, then ELRS Lua → Bind on the Pocket ([radio setup, step 4](15-radio.md#step-4-expresslrs-and-binding)).
3. Receiver tab: channel map **AETR1234**, sticks centre ≈ 1500.
4. **Only one quad powered at a time** (Model Match is off).

### 4. Modes: the shared switch layout

| Mode | Channel | Range |
|---|---|---|
| ARM | AUX1 (SA) | down |
| ANGLE | AUX2 (SB) | whole range (always on) |
| FLIP OVER AFTER CRASH | AUX3 (SC) | middle |
| BEEPER | AUX3 (SC) | down |
| GPS RESCUE | AUX4 (SD) | down |

Delete any preset modes on other channels (e.g. LEDLOW, PREARM) so nothing surprising sits on a switch.

### 5. VTX and antenna

1. **Power 25 mW**, the legal limit in Germany. The VTX can send far more.
2. Channel: **R4 (5769 MHz)** when flying alone, **R2** if the Velox is on at the same time.
3. The Smurfs V2 is controlled over **IRC Tramp**, so channel and power can be set in the Betaflight OSD menu (stick command: throttle middle, yaw left, pitch up → VTX) or in the Video Transmitter tab. Set it on the bench at the **lowest** power; never power the VTX without an antenna. The VTX button works as a fallback.
4. Replace the Prism V2 antenna with the **included RHCP** antenna, so the Skydroid sees both quads with the same polarisation.

### 6. Base configuration (same as the Velox)

Paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) in the CLI, then [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt). Both quads then carry identical modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms and OSD, and both start **very tame** (50 % throttle, calm rates). Once the taming dial works, paste [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt); from then on speed and feel are changed only on the radio: the Argus model's dial starts at about 55 % throttle ([radio setup, step 8](15-radio.md#step-8-argus-and-simulator-models)). If the Argus hovers noticeably higher or lower on the stick than the Velox, adjust its dial range on the radio, not Betaflight.

### 7. Failsafe and GPS Rescue

- Failsafe stage 2: **GPS Rescue** (set by the base configuration).
- Outside: wait for a fix (the review needed about 2.5 minutes), check the home arrow.
- Hover throttle for the rescue from the first hover log.
- Test like on the Velox: armed without props, radio off → GPS Rescue / failsafe in the OSD.

### 8. Battery and current sensor

- Warning 3.5 V per cell, minimum 3.3 V.
- Current sensor: the review unit needed a different scale (400 → 250). Calibrate it the same way as the Velox: fly, recharge, compare ([flight math](24-flight-math.md#7-current-sensor-calibration)).

### 9. OSD and blackbox

- OSD: the [layout v2](../config/shared/osd-layout.txt) positions work on any analog FC; paste it and check the preview.

![OSD layout v2 preview](images/osd-preview.png)

- Blackbox: record, download and evaluate like on the Velox ([blackbox](05-velox-betaflight.md#blackbox-record-download-evaluate)). Only 16 MB: Keep the default rate (1/4, 2 kHz) so a few packs fit; download after every session.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](11-argus-betaflight.md)</sub>

---

## Argus 5in: first flight and taming dial

The Velox started untamed and had to be [tamed after the first start](06-velox-taming-the-beast.md). The Argus starts **tamed from the first second**: same Betaflight base, Angle always on, taming dial fully left.

### First hover

1. Props on, matching the motor markings. Pocket model `Argus 5in`, **taming dial fully left** (callout ≈ 55 %).
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Check the hover point (`tools/bbl_summary.py`, `hover_stick`); if it differs a lot from the Velox, shift the Argus dial range on the radio (input Dial, step 7b).
4. `diff all` again → `config/argus-5in/diff-tamed.txt`.

### 3-minute hover test

After the first short hover: fully charged pack, [`blackbox-test.txt`](../config/shared/blackbox-test.txt) pasted (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, save), blackbox flash erased, dial fully left, calm hover at 1–2 m for 3 minutes. Note start and landing voltage and the mAh the charger puts back, download the log ([blackbox](05-velox-betaflight.md#blackbox-record-download-evaluate)) and compare it with the Velox test ([roadmap](26-roadmap.md)).

### Dial plan

| Dial S1 | Argus throttle / stick | When to turn further |
|---|---|---|
| fully left | ≈ 55 % / 60 % | hover, slow circles, clean landings |
| a quarter | ≈ 66 % / 70 % | a full pack fully left without a scare |
| middle | ≈ 77 % / 80 % | figure eights, controlled climbs and descents |
| three quarters | ≈ 89 % / 90 % | steady line flying at speed |
| fully right | 100 % / 100 % | full power, only after the Velox has flown it |

Setup on the radio: [radio setup, step 7](15-radio.md#step-7-the-taming-dial-s1). Why the Argus starts higher: 1750 KV instead of 1950 KV, about 10 % less speed at the same throttle.

### Hold button test

Only after the 3-minute hover test, with GPS fix (8+ satellites), little wind, line of sight, spotter. Setup: [hold button SE](15-radio.md#hold-button-se-argus-only).

1. Hover at about 3 m, **dial to the middle** ("77 percent"), throttle stick at hover, press SE ("Position hold on").
2. Drops when switched on → `ap_hover_throttle` +25; climbs → −25; repeat until switching is calm.
3. Let go of the right stick: it should stay within about 1 m. **Tilts, circles or runs away: press SE at once**, take over, land; almost always the compass.
4. Dial a little right = climb, a little left = sink, middle = hold.
5. Before switching off: throttle stick near hover, then press SE ("Position hold off").

### Letting it out step by step

Same rules as the Velox ([taming the beast](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step)):

- A small turn of the dial per session at most; land and look at the blackbox before the next.
- In flight turn the dial only slowly and with height; listen to the callout before every arm.
- GPS Rescue tested before flying further than line-of-sight comfort ([preflight checklist](19-preflight-checklist.md)).
- Acro and Airmode only after the simulator, and on the Velox first.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](12-argus-first-flight.md)</sub>

---

## Argus 5in: troubleshooting and findings

Problems to expect with these parts, with the fix, plus what the review found. Real findings from the build go here as they happen, like on the [Velox](07-velox-troubleshooting.md).

### Problems and fixes

| Problem | Likely cause | Fix |
|---|---|---|
| Receiver does not bind to the Pocket | receiver on FCC firmware, Pocket on LBT | flash LBT on the RP3, same major version as the Pocket ([Betaflight, step 3](11-argus-betaflight.md#3-receiver-same-radio-as-the-velox)) |
| No receiver data in the Receiver tab | RP3 on the wrong UART or TX/RX not crossed | Serial Rx on UART2, RP3 TX → R2, RP3 RX → T2 ([wiring](10-argus-wiring.md)) |
| VTX tab: "Device ready: no" | Tramp wire on an RX pad, wrong UART or no VTX table | R wire to a UART **TX** pad, Ports tab: VTX (IRC Tramp), load the Smurfs V2 VTX table |
| No picture | camera or VTX not powered, video wires swapped | camera on 5V, VTX DC on 12V, camera → CAM pad, VTX V → VTX pad |
| No GPS fix | indoors, cold start | outside, wait up to a few minutes (the review needed about 2.5 min) |
| Magnetometer missing in `status` | GPS has no compass, or SDA/SCL swapped | SDA → SDA, SCL → SCL (not crossed); without compass, GPS Rescue still works |
| Motor spins the wrong way | ESC default direction | Motors tab with props off; props-out: set "motor direction is reversed" ([frame top view](10-argus-wiring.md#power)) |
| mAh in the OSD far too low | current scale not calibrated (target default 200) | calibrate like the Velox ([flight math](24-flight-math.md#7-current-sensor-calibration)) |

### Known points from the review

- **Camera:** 16:9 with a narrow field of view; awkward on 4:3 screens. The reviewer named a camera swap as the first upgrade.
- **Tune:** felt sloppy, with propwash in sharp turns. Fine with the dial fully left; tune later in Acro.
- **Filters:** logs were clean on mostly default filters; filtering could be reduced later.
- **Top speed:** about 140–150 km/h measured; flight time about 5 min (1100 mAh) to 7 min (1450 mAh) of mixed flying.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](13-argus-troubleshooting.md)</sub>

---

## Argus 5in: lessons learned

What the Velox taught, applied to the Argus before the first flight, and space for what the Argus itself teaches. Same sections as the [Velox lessons](08-velox-lessons-learned.md).

### Build and wiring

| Lesson from the Velox | Applied on the Argus |
|---|---|
| Ground is everything | every GND joint checked before the first power-up |
| Voltage select decides the voltage | BEC pads read first: VTX on 12V, camera, receiver and GPS on 5V |
| Plan every wire up front | full [wiring plan](10-argus-wiring.md) and schematic before soldering, compass included |
| Smoke stopper on first power-up | yes |

### Betaflight and radio

| Lesson from the Velox | Applied on the Argus |
|---|---|
| Radio off = fake mode states | modes checked only with the Pocket on and bound |
| LBT and FCC do not mix | RP3 checked for LBT before binding |
| Check motor direction in the Motors tab | props off, every motor, before the first hover |
| GPS needs the sky | GPS tested outside; arming without fix only while testing |

### Flying

| Lesson from the Velox | Applied on the Argus |
|---|---|
| A 6S 5" is not a trainer | starts tamed: shared base, Angle always on, taming dial fully left |
| Set `thr_mid` to the real hover point | very tame base (`thr_mid` 37 at 50 %, 19 after the radio unlock); hover checked in the first log |
| Land at 3.5 V per cell | same alarms and OSD as the Velox |
| Calibrate the current sensor after the first pack | `ibata_scale` = 200 × logged mAh / charger mAh; the Velox went from 200 to 94. Until then judge by voltage |

### Argus findings

| Lesson | What happened | Do this |
|---|---|---|
| – | to fill in after the build and the first flights | – |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](14-argus-lessons-learned.md)</sub>

---

## Meteor75 Pro II: 1S whoop for indoors and the garden

The third quad in the hangar: a **BETAFPV Meteor75 Pro II** (analog, ELRS 2.4 GHz), bought ready to fly (BNF), not built. 28 g, props in ducts, flown with the **same Pocket, the same switches and the same taming dial** as the two 5" quads. It is the practice quad: indoors in winter, in the garden, for the manoeuvres and for the ground station, with nothing that can really hurt.

**Status (2026-12-29):** arrived, **set up and flown the same day.** Tested: binding, modes, sticks and dial in Betaflight, video on the Skydroid (VLC), first flights. Open: it drifts to one side in Angle ([level calibration](#drifts-to-one-side)), blackbox log, Acro. The values below come from this quad's `diff all`, the manual, the [Oscar Liang review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/).

![Analog picture of the Meteor75 with the stock OSD: a white cat sits in front of the camera](images/meteor75-osd-cat.webp)

*First test picture (2026-12-29) through the Skydroid: channel R6 at 25 mW, signal −33 dBm, Angle mode. The test pilot is on the ground crew: out of the room before arming.*

### At a glance

| | Meteor75 Pro II |
|---|---|
| Type | 1S brushless tiny whoop, 75 mm class (80 mm wheelbase), BNF |
| Weight | 27.98 g without battery (manual), ≈ 41 g with a 480 mAh pack (review); with the 680 mAh pack ≈ 45 g (estimate) |
| Flight controller | **Matrix 1S 5IN1 II**: FC + 4 × 12 A ESC (Bluejay) + ELRS receiver + 5.8 GHz VTX + OSD on one board; STM32G473, 16 MB blackbox, target `BETAFPVG473_V2` |
| Gyro | varies by batch (ICM42688P, ICM42622, BMI270 or LSM6DSK320X): flash only BETAFPV's firmware for the gyro on the board |
| Motors | BETAFPV 1102 (2026), 21000 KV, 1.5 mm shaft, JST1.25 plugs, 66.6 g thrust each with GF 1811 |
| Props | Gemfan **1811** 3-blade (45 mm, 1.8" pitch, 1.5 mm hole), **props out** (`yaw_motors_reversed = ON` in the factory diff): seen from above, front left and rear right turn counter-clockwise, front right and rear left clockwise |
| Camera | Air Camera, 16:9, 173° field of view, fixed tilt |
| VTX | 5.8 GHz, 48 channels, 25 / 100 / 200 / 400 mW + pit mode; **factory R6 (5843 MHz) at 25 mW** |
| Receiver | onboard serial ELRS 2.4 GHz on UART3 (CRSF), firmware 3.5.x in the review unit |
| Battery | 1S LiHV, BT2.0 plug: LAVA II 480 / 580 / 680 mAh |
| Flight time | up to 11:30 with 680 mAh (manufacturer, calm flying); ≈ 6 min with 680 mAh flown hard (review) |
| Top speed | ≈ 85 km/h (review) |

Compared with the 5" quads: no GPS, no compass, no baro, no buzzer. The motors beep for "lost" (Betaflight beeper over the motors); a small buzzer can be soldered to the BZ+ / BZ− pads later.

### Inventory

| Item | Qty | Price | Note |
|---|---|---|---|
| BETAFPV Meteor75 Pro II, analog, ELRS 2.4 GHz (BNF) | 1 | 129.99 € | comes with spare props, screwdriver, canopy stickers, USB adapter (Type-C → SH1.0); **no battery** |
| BETAFPV LAVA II 1S 680 mAh LiHV 3.8 V 95C, BT2.0 (2.58 Wh) | 4 | – | the biggest pack the battery bay takes (16.1 × 6.3 mm bay); LiHV = charge to 4.35 V |
| ISDT E625 6-port 1S charger (BattGo) | 1 | – | see [charging](#charging-isdt-e625) |
| Gemfan 45 mm 3-blade props, 1.5 mm hole, 16 pcs (BETAFPV) | 1 pack | 13.99 € | fit the 1102 motors and the ducts, but they are the **1.5" pitch** props of the first Meteor75 Pro. The Pro II ships with **Gemfan 1811** (1.8" pitch): use those as the main spares (≈ 5 € for 12), the 45 mm/1.5" set as softer, quieter indoor props |

### Rules

28 g with a camera, so it is a drone under 250 g **with a camera**:

- **Registration:** needed (camera). Use the existing LBA operator e-ID; stick it on the Meteor too.
- **Insurance:** check that the drone liability insurance covers this aircraft as well.
- **Where:** outdoors the open category rules apply (max. 120 m, line of sight with a spotter when flying FPV, no flying over crowds). A BNF whoop bought new carries no C0 mark; how it is classified is the same open question as for the Argus, so ask the LBA or a club (DMFV, DAeC) before flying it near people. Indoors in your own rooms the EU drone regulation does not apply.
- **VTX:** **25 mW only** (EU limit for 5.8 GHz); the factory setting is already 25 mW.
- **Planned change:** the EU plans to lower some limits to 100 g; check dipul before the season. Details: [regulations](02-regulations.md).

### Setup step by step

All with **props off**, battery first, then USB (Type-C to SH1.0 adapter from the box).

**1. Back up the factory config.** Betaflight App → CLI → `diff all` → save as `config/meteor75-pro-ii/stock-diff.txt`. That file is the way back to the factory tune. **Done 2026-12-29** ([file](../config/meteor75-pro-ii/stock-diff.txt)):

| Factory value | Meaning |
|---|---|
| Betaflight 2026.6.1, `BETAFPVG473_V2` | newer than the reviewed unit (2025.12.5); do not flash anything |
| R6 (5843 MHz), power level 1 = 25 mW | already right for the EU. Stay on **R3 to R6**: the other raceband channels, band L and band E lie outside 5725–5875 MHz |
| `yaw_motors_reversed = ON` | props out |
| telemetry off | setup.txt switches it on, otherwise no battery warning on the radio |
| `small_angle = 180` | arms in any position, even upside down or in the hand: SA up before touching it |
| profile "GF 1811", rates 600 / 600 / 550 °/s, `thr_mid` 25, `thr_hover` 18 | kept |
| battery warning 3.45 V | 3.50 V with setup.txt |

**2. Receiver: LBT and binding phrase.** The Pocket and the RP3 receivers run ExpressLRS **LBT** with the binding phrase ([radio](15-radio.md#quick-setup-hardly-touching-the-radio)). A BNF whoop usually ships with FCC firmware, and LBT and FCC never bind. So flash the whoop's receiver once:

1. Plug the battery in, wait ≈ 60 s without a radio link: the receiver opens its **WiFi hotspot** (`ExpressLRS RX`, password `expresslrs`); the page at 10.0.0.1 shows the firmware and target.
2. **ExpressLRS Configurator:** target *BETAFPV 2.4 GHz AIO RX* (the one the WiFi page names), same **major version** as the Pocket (3.x), **Regulatory Domain LBT**, **same binding phrase** as the other quads. Flash via WiFi.
3. Pocket on, Meteor model selected, battery in: the receiver LED goes **solid green**. Without the phrase: plug the battery in and out three times quickly (LED double-blinks), then **ELRS Lua → Bind** on the Pocket, within 8 s.

The manual's own binding (three power cycles, or **Bind Receiver** in the Receiver tab of the Betaflight App) works without flashing only if the receiver already runs LBT. Trying it first costs a minute: solid green = done, otherwise flash. **On this quad it worked right away (2026-12-29), no flashing needed:** in the Receiver tab *Bind Receiver*, then *SYS → ExpressLRS → Bind* on the Pocket, all over USB without a battery.

**Do not fly on the factory modes:** there SB up is Angle, SB middle Horizon and **SB down Acro**, and turtle sits on SC down. Step 4 replaces them.

**3. Radio model.** Copy `MODELS/model13.yml` (**Meteor75**) from [`config/edgetx/`](../config/edgetx/README.md) to the Pocket's SD card. Same sticks, switches and taming dial as the 5" models, 1S battery alarms (below). Only one quad powered at a time (Model Match is off).

**4. Betaflight settings.** Paste [`config/meteor75-pro-ii/setup.txt`](../config/meteor75-pro-ii/setup.txt) in the CLI. It keeps BETAFPV's hardware and tune (ports, board alignment, motor direction, filters, PIDs, rates, OSD) and changes only:

| What | Setting | Why |
|---|---|---|
| Modes | ARM on SA (AUX1), **SB (AUX2): up = Angle, middle = Acro, down = Angle** (manoeuvres and the AI start there), turtle SC middle and beeper SC down (AUX3), beeper also on SD (AUX4) | same switch layout as the 5" quads, plus Acro: the whoop is the quad to learn it on; the manual's factory modes sit on the same AUX channels, the positions differ |
| Airmode | off in Angle, on in Acro (SB middle) | tame start and landing in Angle; in Acro the quad stays controllable at zero throttle |
| Angle limit | 35° (Angle only) | calm indoors; the dial's stick travel tames further |
| Failsafe | `DROP` after 1 s | no GPS: motors off. Indoors the safest end |
| Battery | warning 3.50 V, minimum 3.30 V per cell, LiHV max 4.40 V | sag under load is deep on 1S; the radio warns earlier (below) |
| Current | `ibata_scale = 490`, offset −600 kept | the factory scale (750) reads too little; see [current sensor](#current-sensor) |
| Blackbox | 1/4 rate, 16 MB flash | enough for several flights of tuning data |
| Craft name | `METEOR` | in the OSD and the logs |

**5. Video.** Video Transmitter tab: check **25 mW** and pick a channel that the Skydroid finds (factory R6 5843 MHz). Mount the antenna so it does not flap against the canopy (a dab of E6000 glue, per the review).

**6. Checks before the first flight** (props still off): Receiver tab, every stick and switch moves the right channel; arm with SA, the motors spin up softly; Motors tab, each motor in the right place and turning **props out** (front left and rear right counter-clockwise from above); OSD shows voltage and craft name. **Modes tab: SB up lights ANGLE, SB middle lights only AIR MODE, SB down lights ANGLE.**

**Which way is "up"?** Trust the number, not the word: depending on how the Pocket is held, up and down swap. Seen on the first day: with this Pocket as its pilot holds it, SB pointing **down** reads 1000 (Angle) and **up** reads 2000 (manoeuvres). Before every start **AUX 1 to AUX 4 all read 1000** (SA off, SB Angle, SC and SD normal) and all four levers point the same way. 2000 on AUX 1 is armed, 2000 on AUX 2 starts manoeuvres.

**7. Props on:** Gemfan 1811, each prop on the motor the manual shows (they are marked A/B). A swapped prop = flips at once on arming.

### Radio: alarms for 1S

The model `Meteor75` is the Velox model with 1S limits:

| Alarm | Threshold | What happens |
|---|---|---|
| Battery low | `RxBt` < **3.6 V** for 3 s | "Battery low" + voltage every 15 s, "BATTERY LOW" on the manoeuvre screen |
| Please land | `RxBt` < **3.5 V** for 2 s | "Please land" + voltage + vibration every 10 s, flashing "PLEASE LAND" |
| Link | `RQly` < 70 % | spoken LQ |

**Raised on 2026-12-29** (before: 3.4 / 3.3 V). The first log shows that this pack sags only ≈ 0.08 V while hovering, so the old limits spoke up only when the pack was nearly empty (3.52 V at rest). The callout itself works on this quad (heard on 2026-12-29 with the old limits).

A 1S pack sags hard on full throttle (the review saw 3.1–3.2 V on punches), so a short warning on a punch is normal; land when it stays. LiHV packs rest at ≈ 3.5–3.6 V per cell when empty enough.

### Drifts to one side

Some drift in Angle is normal: no GPS, no height sensor, and indoors the quad's own air pushes it away from walls. If it always slides the **same** way:

1. No battery, quad on a really level surface (spirit level), USB, Setup tab → **Calibrate accelerometer**, do not touch it.
2. Hover in the middle of the room at 1 m, **camera pointing away from you**, let go of roll and pitch.
3. Still sliding? Trim in the CLI, then `save` (10 = 1°; calibrate first, trim after):

| Slides (seen from the quad) | Trim |
|---|---|
| left | `set acc_trim_roll = 10` |
| right | `set acc_trim_roll = -10` |
| forwards | `set acc_trim_pitch = -10` |
| backwards | `set acc_trim_pitch = 10` |

More than about 30 (3°) is not a trim problem: look at the battery position, bent props and hair on the motor shafts.

#### First log (2026-12-29)

18 logs of this quad (259 s in the air, all Angle, one pack from 4.27 to 3.77 V) plus 11 factory test logs from before delivery:

| Finding | Value | Meaning |
|---|---|---|
| Average lean the pilot had to hold | roll **+1.9°** (right), pitch **−1.3°** (back) | it slides left and forwards; roll was the same in the factory flights (+1.9°) |
| Lean shown on the floor | roll 0°, pitch −2.2° | a new calibration would not cure the roll part, tried with trim ([steps](#trim-step-by-step-2026-12-29)); the second log then showed the real cause |
| Front motors against rear motors | +20 % command until log 25, +5 % after | nose heavy, probably the battery position; keep it further back |
| Front left motor (M4) | 8 % fewer rpm at the same command from log 25 on, after the crash in log 23 | check its prop and shaft (hair, bent blade, prop not fully seated) |
| Hover throttle | ≈ 1190 (19 %) | matches `thr_hover = 18` |
| Vibration | filtered gyro calm in steady hover | stock filters are fine |
| Flash | **full** (16 MB, ≈ 9 min at 1/4 rate) | download and erase after every two packs |

#### Trim, step by step (2026-12-29)

| `acc_trim_roll` | `acc_trim_pitch` | Result in the air |
|---|---|---|
| 0 | 0 | slides left (log: also a little forwards) |
| 15 | −10 | still left |
| 25 | −10 | right and forwards |
| 20 | −18 | suggested, then replaced by the result below |

#### Second log: the gyro drifts as it warms up

Second pack, 8.5 minutes in the air, trim 25 / −10. This time the pilot held **1.5° left and 3.8° back**, in the first log 2.1° right and 1.3° back. A crooked level reference would stay the same, so a fixed trim alone cannot cure it.

- **Cause (strong hint, correlation 0.8 over 17 flights):** the gyro's zero moves by up to ≈ 0.7 °/s after power-up. The self-levelling turns that into a wrong horizon, ≈ 0.6° of lean per 0.1 °/s. At the first take-off of a pack the resting gyro reads ≈ 0, later up to +0.8 or −0.3 °/s.
- **Remedy, to be tested:** let the board warm up, then zero the gyro at the first arming, and set the trim to what is left at zero gyro offset:

```
set gyro_cal_on_first_arm = ON
set acc_trim_roll = 8
set acc_trim_pitch = -20
save
```

- **New start routine:** battery in, quad **still on the ground** for 30–60 s, then arm. The first arming takes a second longer because the gyro is zeroed: do not touch the quad, throttle down.
- Front and rear motors now carry about the same load: the battery position is right.
- The front left motor still turns ≈ 5 % slower than the others at the same command: check prop and shaft.
- The last flight hovered at 3.57 V: land earlier (3.6 V).

#### Learned on the first day

- **Bound without flashing:** *Bind Receiver* in Betaflight, then *Bind* on the Pocket, over USB.
- **Throttle ends at ≈ 1500 with the dial fully left.** That is the 50 % limit, not a fault; hover needs only ≈ 19 %.
- **Check switches by number:** AUX 1 to 4 on 1000 before every start; "up" and "down" depend on how the radio is held.
- **A full blackbox stops recording**, it does not overwrite: ≈ 9 minutes, so save and erase after two packs.
- **Batteries:** the pack sags little in hover, so 3.5 V at rest is already empty. Land at 3.6 V.
- **Charger:** hold START/STOP until the voltage blinks, ADJUST changes it, START/STOP again for the current.
- **OSD (stock layout):** channel and power top left; signal, link quality, voltage and current bottom left; throttle, mode and timer bottom right. Link quality 100 % in the room.
- **Pets out of the room:** ducts do not keep out paws and tails.

### Current sensor

The E625 showed no charged mAh here, so the usual calibration (charger against log) does not work with it. Estimate instead: the second pack went from 4.28 V to 3.57 V in hover, roughly 590 of its 680 mAh, while the log counted 345 mAh at the factory scale of 750 with offset −600 mA. That gives a scale of ≈ 480; the [review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/) uses **490** on the same model. Good to about 10 %. If the next log agrees: capacity 680 and used mAh in the OSD.

### Angle and Acro

| SB | Mode | Sticks |
|---|---|---|
| up | **Angle** | stick = lean angle, centre = level |
| middle | **Acro** (with air mode) | stick = turn rate, centre = keeps its lean; nothing levels it |
| down | Angle | start of [manoeuvres](31-scripted-manoeuvres.md) and the AI |

- **Way back: SB up.** Angle levels the quad at once; it needs a little height for it, throttle stays with you.
- Arm, take off and land in Angle. First Acro in the [built-in simulator](30-ground-station.md#built-in-simulator) (choose Acro, craft Meteor75), then outdoors over grass or in a big room at 2 m.
- The dial's stick travel also lowers the Acro rates: fully left = 60 % of them.
- SB middle also starts the macro recording when **MACRO** is selected on the TELE screen. On the Meteor that recording is flown in Acro but replayed in Angle, so do not record macros on this quad.
- The 5" quads stay in Angle only.

### Tuning

1. **Fly the stock tune first** (profile "GF 1811", conservative). It is made for the stock props and is smoother in wind.
2. Blackbox is on (16 MB): fly two packs, check noise and motor temperature with the [Blackbox tab](30-ground-station.md#more-tools-in-the-same-page) or [`tools/tuning_report.py`](../tools/tuning_report.py).
3. Only then: the review raised the gains and lowered filtering for a snappier feel in calm air. Change one thing per flight, write it down here.
4. Other props (the 45 mm / 1.5" set): less thrust and speed, quieter; the stock tune flies them, check motor temperatures.

The [scripted manoeuvres](31-scripted-manoeuvres.md) work on this quad too (same radio script): the best place to try them, a calm garden or a big room, before any 5" quad.

### Charging (ISDT E625)

| | |
|---|---|
| Ports | 6 independent 1S ports, each **BT2.0 and PH2.0** (no adapter) |
| Power in | USB-C PD (9 / 12 / 15 / 20 V) or XT60, 8–30 V, max. 5 A. For six ports at once ≈ 60 W: a **65 W USB-C PD** charger. At the field a 6S pack on the XT60 works too (25.2 V full is inside 8–30 V) |
| Per port | up to 2.5 A and 10 W charging, discharge 8 W in total |
| Modes | LiPo 4.20 V, **LiHV 4.35 V**, storage 3.70 / 3.80 / 3.85 V |

**Settings for the LAVA II packs:** **LiHV (4.35 V)**, **0.7 A** (1C for 680 mAh; gentle and still ≈ 1 h), **storage 3.85 V** (BETAFPV's value) when the packs rest more than a day or two (the manual: never store full for more than 3 days). Never charge a normal LiPo in LiHV mode. The other way round is harmless: on 4.20 V the charger stops at ≈ 4.17 V, the pack is just not full. The display shows the limit under **SET**: it has to say 4.35 V. Note the mAh put back, as for the 6S packs: it calibrates the current sensor.

### Ground station

The page works with the Meteor like with the 5" quads (same radio script, same telemetry). Pick the profile **Meteor75** at the top: 1S, 680 mAh, 1S warnings, no distance limit. Without GPS there is no map, home arrow or predicted path; the flight display, battery, link, sticks, recording and the blackbox tab all work.

### Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| Does not bind, LED never solid green | FCC firmware on the receiver (the Pocket is LBT), or another binding phrase | flash LBT + the binding phrase via WiFi (step 2) |
| Will not arm | throttle not fully down, no link, or arming flags | Betaflight App → Setup tab shows the flag; Receiver tab: SA moves AUX1 |
| Flips at once on arming | props swapped or on the wrong motors | props out: front left and rear right counter-clockwise from above |
| No picture | goggles/Skydroid on another channel | scan on the Skydroid; VTX tab shows the channel |
| OSD empty | display port | CLI: `set osd_displayport_device = MAX7456`, `set vcd_video_system = NTSC`, `save` (BETAFPV's own hint for this board) |
| Short flight time | VTX above 25 mW, pack not charged to 4.35 V, full-throttle flying | 25 mW, LiHV mode, gentler throttle |
| Antenna rattles, jello | loose antenna hits the canopy | fix it with a dab of glue |

### Files

| File | Content |
|---|---|
| [`config/meteor75-pro-ii/setup.txt`](../config/meteor75-pro-ii/setup.txt) | CLI: switch layout, tame start, 1S battery, failsafe, blackbox |
| [`config/meteor75-pro-ii/betaflight-2026.6.1-diff.txt`](../config/meteor75-pro-ii/betaflight-2026.6.1-diff.txt) | current state: factory + setup.txt (2026-12-29) |
| [`config/meteor75-pro-ii/stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt) | factory `diff all` of this quad (2026-12-29), the way back to stock |
| [`config/edgetx/MODELS/model13.yml`](../config/edgetx/MODELS/model13.yml) | Pocket model "Meteor75" |

Sources: [manual (PDF)](https://www.rotorama.com/assets/docs/7a0a8b8354bc4d21b8dd0ad365f50894/45865-1/meteor75-pro-ii-manual-en_6ad5f8887f987.pdf), [Oscar Liang review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/), [Gemfan 1811](https://betafpv.com/products/gemfan-1811-3-blade-propellers-1-5mm-shaft), [1102 motors (2026)](https://betafpv.com/products/1102-brushless-motors-2026), [ISDT E625](https://www.isdt.co/e625.html?lang=en).

---


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](33-meteor75-pro-ii.md)</sub>

---

## Radio: one Pocket for both quads

The Pocket controls both quads via ExpressLRS 2.4 GHz. This page sets it up from scratch, step by step: radio, one model per quad, switches, telemetry alarms and the taming dial. Radio and receivers run **LBT firmware** (EU); LBT and FCC do not bind to each other.

Why the taming lives on the radio, and the alternatives: [Tuning: Betaflight or radio](16-tuning-betaflight-vs-radio.md).

**Time:** about 1–2 hours the first time. Props **off** on every quad for the whole session.

### One radio, two quads

Each quad gets its own model, but all models share the **same switch layout** and Betaflight carries the **same base configuration** on both ([`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt)). Speed and feel are changed only with the taming dial S1 on the radio.

| Model | Quad | Taming dial |
|---|---|---|
| `Velox 5in` | self-built, Velox F7 SE stack | 50 → 100 % throttle |
| `Argus 5in` | self-built, Argus ECO stack | 55 → 100 % throttle |
| `Sim` | Liftoff / Uncrashed / Velocidrone via USB joystick | optional |

**Third quad:** the Meteor75 Pro II whoop uses the same switches with its own model `Meteor75` (1S alarms); its receiver must be flashed to LBT with the binding phrase once ([how](33-meteor75-pro-ii.md#setup-step-by-step)).

**Binding is per receiver, not per model:** a receiver bound once connects to every model on the Pocket. **Model Match stays off**, so the rule is: **only one quad powered at a time.**

The dial works **also in flight** and announces its value on every 5 % change and when arming.

### Quick setup: hardly touching the radio

The ready-made models from [`config/edgetx/`](../config/edgetx/README.md) and a binding phrase. The point is **fewer clicks on the radio, so fewer mistakes**: every setting comes from a checked file instead of dozens of menu entries. It does not replace care: the files still have to be checked carefully on every quad before the first flight (step 5 below and the checklist at the end of this section).

1. **Pocket on, USB-C to the PC, choose "USB Storage (SD)".** The only choice on the radio.
2. **On the PC:** back up the `MODELS/` folder, copy `model10.yml` (Velox), `model11.yml` (Argus) and `model12.yml` (Sim) into it, eject the drive, unplug.
3. **On the radio, once:** MDL → model list → `Velox 5in`.
4. **Bind without menus, with a binding phrase:** flash the Pocket's internal module and both RP3 receivers with the ExpressLRS Configurator, all with the **same binding phrase** (e.g. `subraum-fpv`), **LBT** and the same major version. Radio and quad then connect by themselves on power-up: no bind button, no Lua script, for both quads.
5. **Check without the radio menu:** quad on USB, Betaflight Receiver tab, props off. Move sticks, switches and the dial S1: throttle down ≈ 1000 µs in every dial position.

**Careful check before the first flight, every quad, props off:**

- [ ] Right model selected on the radio (name on the main screen matches the quad)
- [ ] Betaflight Receiver tab: roll, pitch, yaw, throttle move the right bars in the right direction (AETR), centre ≈ 1500
- [ ] Throttle stick down ≈ 1000 µs in **every** dial position; dial left with stick up ≈ 1500 µs (50 %), dial right ≈ 2000 µs
- [ ] Modes tab with the radio on: SA arms, Angle always on, SC middle = turtle, SC down = beeper, SD = GPS Rescue
- [ ] Callouts heard: dial value every 5 %, value on arming
- [ ] Failsafe: radio off → RXLOSS within a second
- [ ] Only one quad powered at a time (both are bound to the same phrase)
- [ ] **Old models without the dial** (e.g. `POCKET`, `FPV DRONE`): after the unlock they would fly the quad **untamed at full power**. Delete them on the radio or move their files from `MODELS/` into `BACKUP/` on the SD card
- [ ] First hover with the dial **fully left**, low and calm

Everything else (switches, dial, callouts, timer, battery and link alarms) is already in the files. The telemetry sensors come from this Pocket's own model, so the alarms of step 6 work without "Discover new sensors".

The steps below explain every setting and are the way to build or fix the models by hand.

### Overview

| Step | What | Where |
|---|---|---|
| 1 | Firmware and radio basics | SYS menu |
| 2 | Create the model `Velox 5in` | MDL → Setup |
| 3 | Channels: sticks and switches | MDL → Inputs, Mixer |
| 4 | ExpressLRS settings and binding | ELRS Lua |
| 5 | Check in Betaflight | Receiver and Modes tabs |
| 6 | Telemetry, alarms, callouts | MDL → Telemetry, Logical switches, Special functions |
| 7 | Taming dial S1 | MDL → Inputs, Global variables, Logical switches, Special functions, Mixer |
| 8 | Copy the model for the Argus and the simulator | MDL → Model select |
| 9 | Final checks and backup | channel monitor, USB storage |

### Switches (target layout, every model)

![Pocket switch layout for both quads](images/pocket-switches.png)

*Same switches on every model. Schematic, not to scale.*

| Switch | Channel | Betaflight | Position → function |
|---|---|---|---|
| SA (2-pos) | CH5 = AUX1 | ARM | down = armed |
| SB (3-pos) | CH6 = AUX2 | ANGLE (always on) | down = start [manoeuvre](31-scripted-manoeuvres.md) (sticks centred), middle = record macro |
| SC (3-pos) | CH7 = AUX3 | TURTLE / BEEPER | up = nothing · middle = turtle · down = beeper |
| SD (2-pos) | CH8 = AUX4 | GPS RESCUE | down = GPS Rescue |
| dial S1 | – | – | taming: left = very tame (50 %), right = full (100 %); also in flight; in hold: height |
| SE (button) | CH9 = AUX5 | ALTHOLD + POS HOLD (Argus only) | press = hold on, press again = off ([hold button](#hold-button-se-argus-only)) |

Arm must sit on **CH5 (AUX1)**: ExpressLRS sends that channel with every packet, the others in turn.

### Step 1: Radio basics

1. **Cells:** two Panasonic NCR18650B, charge over USB-C until the radio shows full.
2. **Firmware (optional but recommended):** update EdgeTX with EdgeTX Buddy and the internal ELRS module with the ExpressLRS Configurator (**LBT**, same major version as the receivers, here 3.x). Back up the SD card first (step 9).
3. **SYS → Hardware → Calibration:** move both sticks through the full range, centre them, confirm. Do this once after every firmware update.
4. **SYS → Hardware → USB mode:** **Ask**, so the radio asks for Joystick / Storage / Serial on every USB plug-in.
5. **SYS → Radio setup:** default channel order **AETR**, voice language as preferred, radio battery alarm at the cell's low voltage.
6. **SYS → Hardware → Internal RF:** CRSF / ExpressLRS (default on the ELRS Pocket).

### Step 2: Create the model `Velox 5in`

**MDL → Model select → New model** (choose a blank model or the quad template), then **MDL → Setup:**

1. **Name:** `Velox 5in`.
2. **Internal RF:** **CRSF** (ExpressLRS). External RF: off.
3. **Timer 1:** mode **THs** (runs while throttle is above zero), start **3:30**, countdown, voice announcements every minute. Persistent: off.
4. **Throttle warning:** on (the radio refuses to start the model with throttle up).
5. **Switch warning:** SA **up**, SC **up**; SB and SD not checked.
6. **Trims:** set the trims to **zero** and turn the throttle trim **off** (in the trim settings of the model or of each flight mode; the menu place depends on the EdgeTX version). Roll, pitch and yaw trims also stay at zero; Betaflight handles levelling.

### Step 3: Channels

**MDL → Inputs** (defaults are fine for now; weights change in step 7):

| Input | Source | Weight | Expo |
|---|---|---|---|
| Ail | Ail | 100 | 0 |
| Ele | Ele | 100 | 0 |
| Thr | Thr | 100 | 0 |
| Rud | Rud | 100 | 0 |

Rates and expo stay in **Betaflight**. The radio only adds the taming dial.

**MDL → Mixer:**

| Channel | Source | Weight | Note |
|---|---|---|---|
| CH1 | [I] Ail | 100 | |
| CH2 | [I] Ele | 100 | |
| CH3 | [I] Thr | 100 | extended in step 7 |
| CH4 | [I] Rud | 100 | |
| CH5 | SA | 100 | ARM |
| CH6 | SB | 100 | ANGLE |
| CH7 | SC | 100 | turtle / beeper |
| CH8 | SD | 100 | GPS Rescue |

**MDL → Outputs:** leave all limits at −100 / +100 and subtrim 0. Betaflight expects 1000–2000 µs.

### Step 4: ExpressLRS and binding

**SYS → Tools → ExpressLRS** (Lua script):

| Setting | Value |
|---|---|
| Packet rate | **250 Hz** |
| Telem ratio | Std |
| Switch mode | Hybrid (wide also works) |
| Model Match | **off** (see [radio profiles](15-radio.md#one-radio-two-quads)) |
| TX power | **Dynamic**, max **100 mW** |

**Bind** (once per receiver, valid for every model):

1. Quad on a battery, props off.
2. Either use the **binding phrase** (easiest, see [quick setup](#quick-setup-hardly-touching-the-radio)): same phrase in the radio module and on the receiver, set with the ExpressLRS Configurator or the receiver's WiFi page, or plug the quad battery in and out three times so the RP3 LED double-blinks (bind mode), then **ELRS Lua → Bind**.
3. The RP3 LED turns solid: bound.

### Step 5: Check in Betaflight

USB to the PC, battery on the quad, props off.

1. **Receiver tab:** move every stick and switch. Roll, pitch, yaw, throttle move the right bars (channel map **AETR1234**); stick centre ≈ 1500, ends ≈ 1000 / 2000.
2. **Modes tab:** SA down = ARM yellow; ANGLE always yellow; SC middle = FLIP OVER AFTER CRASH, SC down = BEEPER; SD down = GPS RESCUE.
3. **Failsafe test:** switch the radio off. The Receiver tab must show **RXLOSS** / failsafe within a second. Radio on again, link back.

If a channel is reversed: fix it in **MDL → Outputs → Invert** for that channel, never in Betaflight.

### Step 6: Telemetry, alarms and callouts

**MDL → Telemetry → Discover new sensors** (quad on, linked). Betaflight sends, among others: `RxBt` (quad battery), `Curr`, `Capa`, `RQly` (link quality), `RSSI`, `Sats`, `GPS`, `FM` (flight mode).

**MDL → Logical switches:**

| Switch | Function | Values | Purpose |
|---|---|---|---|
| L01 | a<x | RxBt < 21.0 V, duration 2 s | quad battery low (3.5 V/cell) |
| L02 | a<x | RQly < 70 | link getting weak |
| L10 | AND | SA up (disarmed), second value empty | taming dial may change |

**MDL → Special functions:**

| Trigger | Action | Value |
|---|---|---|
| SA down | Play track | "armed" |
| SA up | Play track | "disarmed" |
| L01 | Play value | RxBt, repeat every 10 s |
| L02 | Play track | "telemetry low" / haptic |

Test: with the quad on the bench, pull the voltage alarm up to 25 V for a moment and check the voice warning, then set it back to 21.0 V.

### Step 7: The taming dial (S1)

The dial on the Pocket (S1) sets throttle and stick travel stepless, from very tame (left) to full (right). It works in flight too and announces its value. Concept and alternatives: [tuning, way C](16-tuning-betaflight-vs-radio.md#way-c-the-taming-dial-chosen).

![Taming dial](images/taming-dial.png)

**7a · Betaflight last:** the shared base is very tame on its own (50 % throttle, calm rates). Only when steps 7b–7g are done and the check in 7h passes, paste [`config/shared/radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) on each quad, so the limits do not multiply:

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
set thr_mid = 19
save
```

**7b · Dial inputs** (MDL → Inputs, two new lines; S1 left = −100, right = +100):

| Input | Source | Weight | Offset | Result |
|---|---|---|---|---|
| Dial | S1 | 25 (Argus 23) | 75 (Argus 77) | 50 … 100 (Argus ≈ 54 … 100) |
| DialS | S1 | 20 | 80 | 60 … 100 |

**7c · Global variables** (MDL → Global variables):

| GV | Name | Range | Use |
|---|---|---|---|
| GV1 | Thr | 50–100 | throttle scale in %, set by the dial |
| GV2 | Stk | 60–100 | stick travel roll/pitch in %, set by the dial |

**7d · Logical switches:**

| Switch | Function | Values | Purpose |
|---|---|---|---|
| L18 | \|Δ\| ≥ x | GV1, x = 5 | the dial moved by 5 % or more |

**7e · Special functions:**

| Trigger | Action | Value |
|---|---|---|
| ON | Adjust GV1 | source **[I] Dial** |
| ON | Adjust GV2 | source **[I] DialS** |
| L18 | Play value | GV1 ("65 percent") |
| SA down (arm) | Play value | GV1, the start value |

**Turning the dial in flight:** at the same stick position the power changes, so the quad climbs (dial right) or sinks (dial left). Turn it slowly, about 5 % at a time, with height and space, and correct with the throttle stick. Never near the ground and never during landing. Listen to the callout before every arm.

*Option, freeze while armed:* set the trigger of both Adjust functions to **L10** (SA up) instead of ON.

**7f · Throttle mix** (MDL → Mixer, CH3), three lines:

| Line | Source | Weight | Offset | Multiplex |
|---|---|---|---|---|
| 1 | [I] Thr | 100 | 100 | Add |
| 2 | MAX | **GV1** | 0 | **Multiply** |
| 3 | MAX | −100 | 0 | Add |

**7g · Stick travel** (MDL → Inputs): set the weight of **Ail** and **Ele** to **GV2**. Yaw stays at 100.

**7h · Check, props off:**

1. **MDL → Channel monitor**, throttle stick fully down: CH3 = **−100 in every dial position**. If not, the quad will not arm or has no idle; fix line 1–3 first.
2. Throttle stick fully up: CH3 = 0 with the dial fully left (50 %), +100 fully right.
3. Turn the dial: CH3 at full stick follows it, and every 5 % the radio announces the value.
4. Betaflight Receiver tab: stick down ≈ 1000 µs in every dial position.

### Hold button SE (Argus only)

Only in the **Argus model**; the Velox does not hold, its model has no hold button. **Locked** until the Argus flies and has [`hold-modes.txt`](../config/argus-5in/hold-modes.txt) pasted (ALTHOLD + POS HOLD on AUX5, Betaflight 2025.12 or newer).

| | SE not pressed (normal) | SE pressed once (hold) |
|---|---|---|
| Betaflight mode | Angle | **Position Hold + Altitude Hold** |
| Throttle stick | throttle, scaled by the dial | ignored |
| Dial S1 | taming 50 → 100 % | **height:** middle = hold, right = climb, left = sink |
| Right stick | flies | moves the quad; let go = it stays |
| Callout | "Position hold off" | "Position hold on" + vibration |

**How it behaves**

- **Switch on:** only while armed and with the **dial in the middle** (it says about "77 percent" there). Dial elsewhere: nothing happens, so the quad cannot shoot up or drop the moment hold starts.
- **Switch off:** press SE again, any time, dial anywhere. Disarming also switches it off, so the next arm is never blocked.
- **After switching off,** throttle is the stick again and the taming jumps to where the dial stands (spoken). Have the throttle stick near hover before pressing.
- **Without a GPS fix** only the height is held (OSD: `POS HOLD FAIL`); the quad drifts with the wind.
- In hold the taming is frozen; it follows the dial again after switching off.

**Unlock:** after the 3-minute hover test, put the Argus hover point into `ap_hover_throttle` (and the hold offset, see below), paste `hold-modes.txt`, then on the radio MDL → Global variables → **GV3 "Hld" = 1** (0 = button locked). First test: [Argus first flight](12-argus-first-flight.md#hold-button-test).

**Sounds:** `poshon.wav` and `poshof.wav` from the standard EdgeTX English voice pack, already on the Pocket's SD card.

**Technical:** sticky switch L03 (set by L04 = SE pressed + armed + dial middle L07 + unlocked L09, reset by L05 = SE pressed or disarmed) puts CH9 (AUX5) to +100 and replaces CH3 with the dial (weight 60, offset −26: middle = `ap_hover_throttle` 1370 µs, dial left stays above `min_check`; offset = (hover − 1500) / 5, set in `site-tools/edgetx_models.py`). Betaflight holds within `alt_hold_deadband = 30` % around hover, so the dial middle does not have to be exact.

### Step 8: Argus and simulator models

1. **MDL → Model select → Copy** `Velox 5in`, rename to `Argus 5in`.
2. Change the input **Dial** to weight 23, offset 77, so the Argus starts at about 55 %.
3. Same Betaflight base on the Argus: paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) (very tame), and the [unlock](../config/shared/radio-taming-unlock.txt) once its dial works. Differences in feel are handled with the dial range on the radio.
4. Copy again for `Sim`: Internal RF **off**, dial optional. Simulator use:
    1. Turn the Pocket **on first**, then plug in USB-C. With the radio off it only charges.
    2. Choose **USB Joystick (HID)**.
    3. In the simulator (Liftoff, Uncrashed, Velocidrone): select the radio, calibrate, assign axes, bind arm to SA.
    4. Use the same rates as Betaflight (Actual, centre 70 with the dial fully right, max 670).

**Only one quad powered at a time:** with Model Match off, every bound quad that is switched on listens to the radio.

### Live telemetry and manoeuvres

Live telemetry and map on the PC: [ground station](30-ground-station.md). 31 scripted manoeuvres (tuning tests, figures, training, fun, macro) from the radio: [scripted manoeuvres](31-scripted-manoeuvres.md).

### Step 9: Final checks and backup

- [ ] Channel monitor: throttle down = −100 in every dial position, in every model
- [ ] Betaflight Receiver and Modes tabs checked on each quad
- [ ] Failsafe test done (radio off → RXLOSS)
- [ ] Voice: armed/disarmed, dial value, battery and link alarms heard
- [ ] **Backup:** radio on, USB, **USB Storage (SD)**, copy `MODELS/` and `RADIO/radio.yml` to the PC (and into [`config/edgetx/`](../config/edgetx/) of this repo)
- [ ] Optional: open the backup in **EdgeTX Companion** to edit and simulate on the PC

Before the first flight with the dial: hover with the dial **fully left**, it must feel like the old Betaflight beginner setup. Then follow the [field cheat sheet](20-field-cheat-sheet.md).


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](15-radio.md)</sub>

---

## Tuning: in Betaflight or on the radio?

> **Final setup for both quads:** Betaflight carries the **same base configuration** on the Velox and the Argus ([`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt)): modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms, OSD. The base is **very tame by default** (50 % throttle, calm rates), so a quad is safe even before its radio setup exists. Once the taming dial works, [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) hands the taming to the radio. From then on **slower or faster is set with one dial on the Pocket (S1)**, stepless from 50 to 100 %, also in flight, with a spoken callout.

There are three ways to tame (and later un-tame) the quads: limits on the flight controller (A), five fixed stages on the radio (B), or one stepless dial on the radio (C). C is the chosen way; A and B are documented at the end.

### Summary and decision

**Decision: way C, the taming dial on the radio.** The S1 dial on the Pocket scales throttle and stick travel together, from very tame (dial left) to full power (dial right). It works **in flight too**, so the power can be raised bit by bit while flying. Every change of 5 % is announced, and the value is announced again when arming. Freezing it while armed is a one-line option. Each quad has its own radio model with its own range (the Argus starts a bit higher because of its 1750 KV motors). Betaflight carries the same base on both quads.

![Taming dial: throttle and stick travel per dial position](images/taming-dial.png)

| What | Where | Why |
|---|---|---|
| Taming (throttle scale, stick travel) | **Radio**: dial S1 → GV1 / GV2, live in flight (freeze optional) | stepless, one place for all quads, no quad needs to be connected |
| Range per quad (Velox from 50 %, Argus from 55 %) | **Radio**: the dial input of each quad's model | each model belongs to one quad |
| `thr_mid`, `thr_expo` | **Betaflight**, same base | 19 once the radio scales throttle |
| `angle_limit`, PIDs, filters | **Betaflight**, per quad | the radio cannot replace them |
| Modes, failsafe, GPS Rescue, VTX, OSD | **Betaflight**, per quad | quad functions |
| Betaflight throttle limit | **50 % in the base** (safe default), **OFF** after the unlock | with the dial active, the limits would otherwise multiply |
| Timers, callouts, alarms | **Radio** | radio functions |

| | A: Betaflight | B: Radio, five stages | **C: Radio, one dial (chosen)** |
|---|---|---|---|
| Where the limits live | flight controller, per quad | radio model, per quad | radio model, per quad |
| Edit comfortably | Betaflight app, quad connected | EdgeTX Companion or the radio | **turn the dial**, setup in Companion or on the radio |
| Steps | 3 stages | 5 stages (trim buttons) | **stepless**, also in flight |
| Backup | `diff all` | `MODELS/*.yml` | `MODELS/*.yml` |
| Blackbox shows the limit | yes | no, only the reduced stick input | no, only the reduced stick input |
| Someone else's radio | quad stays tamed | quad flies untamed | quad flies untamed |
| Needs a pot | no | no | yes: the Pocket has **S1** |

**Never limit the same thing twice.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active.

#### Editing on the PC: EdgeTX Companion

1. Install **EdgeTX Companion** (free, Windows/macOS/Linux) in the version matching the radio's EdgeTX.
2. Radio on, USB in, choose **USB Storage (SD)**.
3. Companion: **Read Models and Settings from Radio**. Save a copy as backup first.
4. Edit the model: Flight Modes, Global Variables, Inputs, Mixes, Special Functions, Timers. Companion's simulator shows the channel outputs live; check that throttle stick down gives −100 in every flight mode.
5. **Write Models and Settings to Radio**, unplug, select the model.
6. Props off: check the Betaflight Receiver tab before flying.

In the field, GV values can also be changed directly on the radio: MDL → Global Variables.

#### Moving from the current setup (Betaflight limits) to the dial

1. Radio first: set up the dial ([radio setup, step 7](15-radio.md#step-7-the-taming-dial-s1)).
2. Channel monitor and Receiver tab check, props off: throttle stick down = −100 in every dial position.
3. Then the Betaflight unlock: paste [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) (`throttle_limit_type = OFF`, `throttle_limit_percent = 100`, `roll_rc_rate = 7`, `pitch_rc_rate = 7`, `thr_mid = 19`). Keep `thr_expo` and `angle_limit`.

   **Why `thr_mid` changes:** Betaflight now receives the already scaled signal. Hover needs ≈ 18.5 % throttle; before, that was 37 % stick × 50 % limit. Now Betaflight sees ≈ 19 % at hover whatever the dial says, so the curve centre moves to 19. With the dial fully left the hover stick stays at about 37 %; further right it moves lower.
4. First hover with the dial fully left: it should feel like the old beginner setup.
5. Check `thr_mid` from the blackbox of that flight (`tools/bbl_summary.py`, `hover_stick`).

### Way C: the taming dial (chosen)

The radio sends a reduced signal; Betaflight runs with full limits. One dial sets how much.

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | Feels like |
|---|---|---|---|
| fully left | 50 % / 60 % | 55 % / 60 % | current beginner setup |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | a bit livelier |
| middle | 75 % / 80 % | ≈ 78 % / 80 % | confident cruising |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | almost full |
| fully right | 100 % / 100 % | 100 % / 100 % | full power |

The Argus range starts 5 % higher (lower KV), so both quads feel about the same at the same dial position.

#### 1. Betaflight to "full" (the unlock file)

Only once the dial is set up and checked; until then the very tame base stays. Same as [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt):

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
set thr_mid = 19
save
```

Keep `angle_limit` and `thr_expo`. `thr_mid` moves from 37 to 19 because Betaflight now sees the scaled throttle (see the migration steps above).

#### 2. Throttle scaled by the dial

Throttle must always reach the bottom (−100 % = 1000 µs), whatever the scale, otherwise the quad will not arm and has no idle. The formula is:

```latex
T_{out} = -100 + (T_{stick} + 100) \cdot k \qquad k = 0.5 \ldots 1.0
```

EdgeTX **MDL → Mixer**, throttle channel (CH3 with AETR order), three lines:

| Line | Source | Weight | Offset | Multiplex | Result |
|---|---|---|---|---|---|
| 1 | Thr | 100 | 100 | Add | 0 … 200 |
| 2 | MAX | **GV1** (set by the dial, 50–100) | 0 | **Multiply** | × 0.5 … 1.0 |
| 3 | MAX | −100 | 0 | Add | −100 … +100 |

GV1 follows the dial S1 at all times (step 4), also in flight.

**Check before every first flight with these mixes (props off):** EdgeTX channel monitor, throttle stick down: CH3 must read −100 in every dial position. Throttle stick up: CH3 follows the dial (left 0 = 50 %, right +100 = 100 %). Then in the Betaflight Receiver tab: stick down = about 1000.

#### 3. Stick travel from the dial

**MDL → Inputs:** Ail and Ele get weight **GV2** (60–100, also set by the dial). Yaw stays at 100. In Angle mode the reduced stick travel also limits the tilt (60 % stick ≈ 60 % of `angle_limit`); in Acro it limits the rotation rate.

#### 4. Live in flight, announced on change

| Element | Setting | Purpose |
|---|---|---|
| Input "Dial" | source S1, weight 25, offset 75 (Argus: 23 / 77) | dial left = 50 (Argus ≈ 55), right = 100 |
| Input "DialS" | source S1, weight 20, offset 80 | dial left = 60, right = 100 |
| SF: ON → Adjust GV1 | source [I] Dial | throttle scale follows the dial |
| SF: ON → Adjust GV2 | source [I] DialS | stick travel follows the dial |
| L18: \|Δ\| ≥ x | GV1, x = 5 | the dial moved by 5 % or more |
| SF: L18 → Play value | GV1 | spoken value, e.g. "65 percent" |
| SF: SA down → Play value | GV1 | announces the value when arming |

**Turning the dial in flight:** at the same stick position the power changes, so the quad climbs (dial right) or sinks (dial left). Turn it slowly, about 5 % at a time, with height and space, and correct with the throttle stick. Never near the ground and never during landing.

Before every arm, listen to the callout: a dial bumped in the bag means a different start value.

**Option: freeze while armed.** Set the trigger of both Adjust functions to **L10** (SA up = disarmed) instead of ON. Then the GVs keep their value in flight and follow the dial again after disarming; useful for the very first flights.

The clicks are in [radio setup, step 7](15-radio.md#step-7-the-taming-dial-s1).

#### 5. Learning plan

| Sessions | Dial position |
|---|---|
| first 5–10 packs | fully left |
| when hover and landing feel relaxed | a quarter turn |
| when forward flight and turns feel relaxed | half |
| later | three quarters, then right |

Raise it in small steps, in flight with height and space or on the ground between packs. Go back left at any time if it gets too lively. Mark the dial position with tape or a pen so it does not move by accident; the radio announces the value on every change and when arming.

#### 6. Optional: rates from the same dial in Betaflight

Instead of reducing stick travel on the radio, Betaflight can set the centre rate from the dial. Put S1 on its own channel (MDL → Mixer, **CH10** = AUX6, source S1, weight 100) and add an adjustment:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX6 | 900–2100 | Pitch & Roll RC Rate | AUX6 |

Centre 55, scale so that dial left gives 40 and dial right gives 70; check live on the PID Tuning tab (props off). Then leave the stick weight (GV2) at 100.

#### Limits of way C

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own radio model; someone else's radio flies the quad untamed.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.
- Some Pocket pots jitter; a jitter of 1–2 % does not matter, a worn pot can be replaced cheaply.

### Alternatives considered

Kept for reference; not set up on the quads.

#### Way B: five stages on the trim buttons

Five fixed stages per model, stepped with the throttle trim buttons, locked while armed. Same throttle mix and stick weight as way C, but GV1 / GV2 come from five flight modes instead of the dial.

##### 3. Rates and tilt on the radio: weight and expo

EdgeTX **MDL → Inputs**, for Ail and Ele two lines each, switched by the stage switch:

| Stage | Weight | Expo |
|---|---|---|
| tame | 60 % | 30 |
| normal | 100 % | 0 |

In Angle mode the reduced weight also limits the tilt angle (60 % stick ≈ 60 % of `angle_limit`). In Acro it limits the rotation rate.

##### 4. Several profiles inside one radio model: flight modes and global variables

EdgeTX can hold several profiles in **one** model: up to 9 **flight modes** (FM0–FM8), each with its own values for **global variables** (GV1–GV9). A switch selects the flight mode; the mixes read the GV values.

| Flight mode | Switch position | GV1 throttle scale | GV2 roll/pitch weight | Callout |
|---|---|---|---|---|
| FM0 "Tame" | low | 50 | 60 | "tame" |
| FM1 "Medium" | middle | 75 | 80 | "medium" |
| FM2 "Full" | high | 100 | 100 | "full" |

Setup:

1. **MDL → Flight Modes**: FM1 active on the switch middle position, FM2 on high; FM0 is the default (low). Give them names.
2. **MDL → Global Variables**: set GV1 and GV2 per flight mode as in the table.
3. **Throttle mix (step 2)**: line 2 source = MAX, weight = **GV1**, offset 0, Multiply. (MAX × GV1 % = 0.5 … 1.0.)
4. **Inputs (step 3)**: Ail and Ele one line each with weight = **GV2**.
5. **MDL → Special Functions**: on each flight mode, play its name, so the radio announces the stage.
6. The current flight mode name shows on the radio's main screen.

Each quad's model gets its own GV values (e.g. the Argus 1750 KV starts at 55 % instead of 50 %), all on the same switch. The same check applies: throttle stick down = −100 in every flight mode.

##### 5. Five stages per model, stepped with a button

The plan for the two quads: **one radio model per quad, five stages in each**, from tame to full power. The Pocket has no 5-position switch, so the stage is stepped up and down with the **throttle trim buttons** (unused in FPV) and locked while armed.

**Stage values**

| Stage | Velox 5in (1950 KV): throttle / stick | Argus 5in (1750 KV): throttle / stick | Feel |
|---|---|---|---|
| 1 | 50 % / 60 % | 55 % / 60 % | current beginner setup |
| 2 | 60 % / 70 % | 65 % / 70 % | a bit livelier |
| 3 | 70 % / 80 % | 75 % / 80 % | confident cruising |
| 4 | 85 % / 90 % | 90 % / 90 % | almost full |
| 5 | 100 % / 100 % | 100 % / 100 % | full power |

The Argus gets 5 % more throttle per stage (lower KV), so both quads feel about the same at the same stage.

**How it is built in EdgeTX** (per model)

| Element | Setting | Purpose |
|---|---|---|
| GV3 "Stage" | range 1–5, same value in all flight modes | the current stage, kept per model |
| L10 | SA up (disarmed) | stage may only change while disarmed |
| SF: button "up" AND L10 | Adjust GV3, increment +1 | step up |
| SF: button "down" AND L10 | Adjust GV3, increment −1 | step down |
| L11–L15 | GV3 == 1 … 5 | one logical switch per stage |
| FM1–FM4 | active on L12–L15 (FM0 = stage 1) | one flight mode per stage |
| GV1 / GV2 per flight mode | throttle scale / stick weight from the table | the values the mixes read |
| Throttle mix (step 2) | line 2: MAX × GV1, Multiply | throttle scaled, low stick stays −100 |
| Inputs Ail / Ele (step 3) | weight GV2 | stick travel per stage |
| SF: on GV3 change / on power-up | Play Value GV3 ("stage 3") | spoken stage, also after switching models |

**Rules**

- Stage changes are ignored while armed (L10). The quad never jumps in flight.
- Each model remembers its own stage; after power-up or a model change the radio announces it.
- Throttle stick down = −100 in every stage (channel monitor check after setting up).
- Betaflight throttle limit OFF on both quads; `thr_mid`, `angle_limit` and failsafe stay in Betaflight per quad.
- The trim buttons appear in the EdgeTX switch list as the throttle trim up/down; the exact label depends on the EdgeTX version.

##### Limits of way B

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own tuned radio model; moving a receiver to another quad takes the radio settings along unintentionally.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.

#### Way A: Betaflight rate profiles

Throttle limit, `thr_mid`, `thr_expo` and rates are stored per **rate profile**. Three profiles become three taming stages; a switch on the radio picks one.

##### 1. Create the profiles (CLI)

```
rateprofile 0
set throttle_limit_type = SCALE
set throttle_limit_percent = 50
set roll_rc_rate = 4
set pitch_rc_rate = 4
set thr_mid = 37
set thr_expo = 50

rateprofile 1
set throttle_limit_type = SCALE
set throttle_limit_percent = 65
set roll_rc_rate = 5
set pitch_rc_rate = 5
set thr_mid = 37
set thr_expo = 50

rateprofile 2
set throttle_limit_type = SCALE
set throttle_limit_percent = 80
set roll_rc_rate = 6
set pitch_rc_rate = 6
set thr_mid = 37
set thr_expo = 50

rateprofile 0
save
```

For the Argus (1750 KV), set `thr_mid` from its own blackbox hover point (expected 40–45).

##### 2. Free channel on the radio

1. EdgeTX: **MDL → Mixer**, a free channel, e.g. **CH9** (= AUX5 in Betaflight), source = a free 3-position switch, weight 100.
2. Betaflight **Receiver** tab: AUX5 must show about 1000 / 1500 / 2000 in the three positions.

##### 3. Assign the stage switch

Betaflight **Adjustments** tab, one row:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX5 | 900–2100 | Rate Profile Selection | AUX5 |

Low = profile 1 (50 %), middle = profile 2 (65 %), high = profile 3 (80 %).

##### 4. Show it in the OSD

Betaflight **OSD** tab: enable **Rate Profile**. The active stage is always visible in the goggles.

##### 5. Optional: stepless rates with a pot

Only if the radio has a pot. Adjustments tab, second row: when AUX6 is in range 900–2100, apply **Pitch & Roll RC Rate** via AUX6. The pot then sets the centre rate continuously, e.g. 40 to 70. This is safe in flight because it only changes steering, not power.

##### Limits of way A

- `angle_limit` (30°) belongs to the **PID profile** and does not change with the stage.
- Throttle cannot be set steplessly from a pot in Betaflight; only the three stages.

### Safety, all ways

- **Change the throttle limit in flight only slowly and with height.** The same stick position suddenly means more or less power, so the quad climbs or sinks. With ways A and B change stages only on the ground.
- After every change: props off, check the Receiver tab and the Modes tab, then a short hover at low height.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](16-tuning-betaflight-vs-radio.md)</sub>

---

## Video

The quad transmits analog video on 5.8 GHz. A Skydroid 5.8G OTG receiver acts as a USB webcam (UVC) on phones, tablets and PCs. Live telemetry and manoeuvre control on the PC are on the [ground station](30-ground-station.md) page.

### Signal chain

![Video chain: one analog feed, four screens](images/video-chain.png)

*One analog feed from either quad, shown on phone, Quest and PC; detection runs as a second window.*

```
Camera HGLRC L2 --(video)--> FC (AT7456 OSD chip) --(video + OSD)--> VTX Unify Pro32 --(5.8 GHz)--> Skydroid --(USB)--> phone / PC
```

### Setting up the VTX

- Power **25 mW** (EU limit). Without SmartAudio, set it with the button on the VTX; the LED blinks the level (button menu per the TBS manual).
- Channel: **R4 = 5769 MHz**, set with the VTX button. An earlier check showed 5865 MHz (band A, channel 1), so confirm the frequency on the receiver after every change.
- Never power the VTX without an antenna.

### Finding the channel on the Skydroid

Power the quad with a battery, then press the search button on the Skydroid. It locks onto the strongest signal.

### Phone or tablet

Plug the Skydroid in via USB-C (OTG) and open a UVC app such as Skydroid FPV, FPViewer or USB Camera.

### PC (Windows)

| Option | How |
|---|---|
| Windows Camera app | switch cameras until the Skydroid image appears |
| OBS Studio | source "Video Capture Device" → Skydroid |
| VLC | Media → Open Capture Device, mode DirectShow, caching 50 ms. Works (Meteor75, 2026-12-29), but the delay is clearly noticeable: **only to check the picture, not to fly** |
| [Ground station](30-ground-station.md#fpv-video-on-the-same-page) | **Camera** button; no player buffer, telemetry next to it. **Measured: 59 ms** (Meteor75 → Skydroid → Chrome, 2026-12-29) |
| ffplay (picture only, very little buffering) | double-click `Low latency video.bat`, [below](#smallest-delay-ffplay) |

#### Smallest delay: ffplay

The browser cannot start ffmpeg itself, so there is a starter: double-click [`tools/Low latency video.bat`](../tools/low_latency_video.ps1) (Windows; it needs the `.ps1` next to it, both are in the [tools folder](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools)). It finds ffmpeg or offers to install it with winget (asks first), lists the cameras and opens the chosen one without a player buffer. **F** = full screen, **Q** = close.

It shows the picture only; telemetry, recording and the AI need the ground station page. Close VLC, OBS and the camera in the browser first. To compare the ways: ground station → **Latency** → **Counter mode**, point the quad at the counter and photograph counter and picture together; the difference is the delay. ffplay is not measured yet; the ground station page in Chrome reached **59 ms** (median of 20 flashes, 47 to 78 ms, screen lag included).

By hand:

```
ffmpeg -list_devices true -f dshow -i dummy
ffplay -f dshow -fflags nobuffer -flags low_delay -i video="Skydroid"
```

### OpenCV

[tools/fpv_view.py](../tools/fpv_view.py) shows the feed with a frame-rate counter and is the starting point for object detection.

```
pip install opencv-python
python tools/fpv_view.py --device 1
```

### Meta Quest as goggles

Tested: the Skydroid plugged into a **Meta Quest 2** works with the official **Meta Quest HDMI Link** app (Store, no developer mode). On Android phones the app nExt Camera works too. Full guide and test plan: [18-mixed-reality-quest.md](18-mixed-reality-quest.md).


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](17-video.md)</sub>

---

## Mixed-reality FPV with a Meta Quest

Plan for using a **Meta Quest 2** as FPV goggles for the analog quads: the Skydroid 5.8 GHz UVC receiver plugs into the headset, the FPV feed floats as a virtual screen, and passthrough shows the real surroundings around it.

**Status (2026-12-26):** ✅ **works.** The Skydroid receiver plugged straight into the Quest 2 shows the FPV feed in the official **Meta Quest HDMI Link** app, without developer mode or sideloading. Picture **and sound** from the receiver come through, with no noticeable delay. Option B (nExt Camera) is no longer needed; it also works on an Android phone. Next: latency, range and the first hover in the headset (phases 2–4).

### Goal

| | |
|---|---|
| What | analog FPV feed as a movable, resizable window in the Quest, real world visible around it |
| Why | no extra goggles needed; quad, spotter and field stay visible during takeoff and landing; a large screen for cruising |
| Not the goal | racing: latency and weight are higher than with dedicated FPV goggles |

### Hardware

| Part | Have | Notes |
|---|---|---|
| Meta Quest 2 | yes | passthrough is greyscale and coarse; a Quest 3 would give colour passthrough |
| Skydroid 5.8G OTG receiver (UVC) | yes | appears as a USB camera |
| USB-C OTG cable, short | yes | from the receiver to the Quest's USB-C port |
| USB-C hub with power delivery | optional | to power the Quest and the receiver from a power bank for long sessions |
| Power bank (USB-C PD) | optional | Quest 2 runs about 2 h on its own battery, less with the receiver attached |
| Receiver mount for the head strap | to print | PETG on the i3 Mega S; keeps the receiver and antennas off the face |

### Software options

| Option | Install | Pros | Cons |
|---|---|---|---|
| **A: Meta Quest HDMI Link** (official) | Meta Store, no developer mode | official, panel app, works next to other apps; **tested: works** | – |
| **B: nExt Camera** (Android app) | sideload with developer mode | already proven with this receiver on the phone, low latency | needs developer mode and the APK |
| **C: Browser (detection page)** | none, Quest browser | runs browser pages on the feed | browser camera access to UVC devices on the Quest is unconfirmed |

Order of tests: A first (no setup effort), then B, then C as an experiment.

| Option | Result |
|---|---|
| A: Meta Quest HDMI Link | ✅ works with the Skydroid on the Quest 2 (2026-12-26): video and audio, delay not noticeable |
| B: nExt Camera | ✅ on an Android phone; not needed on the Quest |
| C: Browser | not tested |

#### Option A: Meta Quest HDMI Link, step by step (tested, works)

1. Quest on, charged above 50 %, latest system update installed.
2. In the headset: **Store** → search **"Meta Quest HDMI Link"** → install (free).
3. Plug the Skydroid receiver into the Quest's USB-C port (OTG cable).
4. Power up the quad (props off), so the receiver gets a picture.
5. Open **HDMI Link** from the Library. Allow camera/USB access when asked.
6. If the app finds no device: unplug and replug the receiver, restart the app. Still nothing → option A does not support this receiver; go to option B.
7. Picture visible → check the OSD is readable and note the result in this file.

#### Option B: sideloading nExt Camera, step by step

1. Meta Horizon app on the phone: **Devices → Headset settings → Developer mode** on (needs a Meta developer account, free).
2. Install **SideQuest** (or `adb`) on the PC, connect the Quest by USB, allow USB debugging in the headset.
3. Get the nExt Camera APK in a legitimate way, e.g. from the developer, or by exporting the app you installed on your own phone (`adb shell pm path pl.nextcamera`, then `adb pull`).
4. Install: drag the APK into SideQuest, or `adb install nextcamera.apk`.
5. In the Quest: **Library → Unknown sources → nExt Camera**.
6. Plug in the Skydroid, allow camera access, pick the USB camera.

### Setup in the headset

1. Turn on **passthrough** (double-tap the side of the headset, or quick settings).
2. Open the app; place the FPV window slightly below eye level, at a comfortable distance.
3. Two layouts to try:
   - **Mixed reality:** small window, lots of real world around it. Good for takeoff, landing, hovering.
   - **Cinema:** large window, close. Good for cruising.
4. Enable the boundary/guardian in stationary mode, so the headset does not interrupt while standing still.

### Test plan, step by step

#### Phase 1: bench (at home) ✅ picture works, 10-minute run still to do

1. Props off. Quad on a battery, VTX on 25 mW, channel R4.
2. Skydroid in the Quest, app open (option A or B).
3. Scan the receiver to R4 (button on the Skydroid) until the picture is clean.
4. Check: picture stable, OSD readable (voltage, satellites), no stutter when moving your head.
5. Leave it running 10 minutes: does the Quest or receiver get hot, how much Quest battery is used?

Done when: picture in the Quest, OSD readable, 10 minutes without drop-outs.

#### Phase 2: latency

1. Phone with a stopwatch that shows milliseconds, placed in front of the FPV camera.
2. Second phone films the stopwatch and, in the same shot, the Quest view (cast the Quest to a phone/TV, or film through the lens).
3. Take 5 stills from the video; latency = real stopwatch time − time shown in the Quest.
4. Repeat with the phone (nExt Camera) and the laptop (browser) for comparison.
5. Write the three averages into this file.

Done when: latency known for Quest, phone and laptop.

#### Phase 3: range (garden or field)

1. Quad on the ground, armed is not needed, VTX powered.
2. Walk away step by step: 10 m, 25 m, 50 m, 100 m.
3. At each distance turn around once: does the picture break up when the body blocks the receiver?
4. Try the receiver mounted on the head strap versus hanging on the cable.

Done when: the picture is clean at the planned flying distance in every direction.

#### Phase 4: hover (field, with spotter)

1. Taming dial fully left. Spotter next to you.
2. Headset on, passthrough on, small FPV window (mixed-reality layout).
3. Arm, take off to 2 m, hover 1 minute, land. Repeat 3–5 times.
4. Try switching between passthrough view and the FPV window during the hover.
5. After the pack: how did orientation, latency and comfort feel? Note it.

Done when: 1–2 packs of calm hovering with takeoff and landing in the headset.

#### Phase 5: normal flights (with spotter)

1. Same setup, a few packs of easy cruising, larger window (cinema layout) if preferred.
2. Watch Quest battery and temperature between packs.
3. Decide: keep the Quest as goggles, use it only for cruising, or not at all. Note the decision here.

### Printing the receiver mount

1. Search Printables/Thingiverse for a "Quest 2 strap mount" or design a simple clip (receiver size + strap width).
2. Material **PETG** (more heat- and impact-resistant than PLA), 3 walls, 30 % infill.
3. Mount the receiver at the back of the head strap or on the side, antennas pointing up, the short OTG cable along the strap.
4. Check the headset still sits balanced and the cable does not pull on the USB-C port.

### Safety and rules

- Passthrough is a camera image, not your own eyes: it does **not** count as visual line of sight. A **spotter** stays mandatory, as with any FPV flight (see [02-regulations.md](02-regulations.md)).
- Fly with the dial fully left for the first sessions in the headset.
- Know how to take the headset off quickly and where the disarm switch is, blind.
- Watch the Quest's battery: if it dies mid-flight the picture is gone. Start each session above 50 %, or use a power bank.
- The Quest 2 is not made for sun: direct sunlight on the lenses can burn the displays. Keep it covered when not on the head.

### Spectators: sharing the picture

Two ways to let others watch. For the pilot, only the headset view counts; never fly from a mirrored picture.

#### A: Cast from the Quest (shows the headset view)

| Target | How |
|---|---|
| Phone | Meta Horizon app → cast icon → choose the headset → Start. Phone with Bluetooth on, same Wi-Fi as the Quest |
| PC | browser → [horizon.meta.com/casting](https://horizon.meta.com/casting), log in with the same account; in the headset: camera icon → Cast → Computer. Same Wi-Fi |
| TV | Chromecast or a TV with casting built in: in the headset camera icon → Cast → choose the TV |

- **Delay:** casting adds noticeable latency. Fine for watching, not for flying.
- **In the field:** there is no Wi-Fi. A phone hotspot that both the Quest and the watching device join should work; test it at home first.
- **Not working:** same Wi-Fi on both devices, restart headset, phone and target, then the router ([Meta help](https://www.meta.com/help/quest/214966974548157/)).
- Whether the passthrough background appears in the cast or only the FPV window: to be tested.

#### B: A second analog receiver (best for the spotter)

Analog video is an open broadcast: any number of receivers on **R4 (5769 MHz)** see the same picture at the same time, with no Wi-Fi and no extra delay.

| Option | Use |
|---|---|
| Second Skydroid (or any 5.8 GHz UVC receiver) on a phone or tablet | spotter or spectators, same setup as [video](17-video.md) |
| Analog monitor or goggles with a 5.8 GHz receiver | stand-alone, no phone needed |

For the **spotter** this is the better choice: they see the live FPV picture and still keep the quad in sight.

#### Object detection while flying with the Quest

The Quest occupies the first Skydroid. For [object detection](https://github.com/subraumkontinuum/fpv-drone-object-detection) at the same time, a **second receiver on the laptop** is the clean setup:

```
VTX (R4, 5769 MHz) ──► Skydroid 1 ─ OTG ─► Meta Quest 2 (pilot, HDMI Link)
                   └─► Skydroid 2 ─ USB ─► laptop: YOLO detection (spotter / recording)
```

| | Second receiver on the laptop | Casting the Quest to the laptop |
|---|---|---|
| Picture | the original analog feed | re-encoded headset view, compressed |
| Delay | none extra | noticeable |
| Wi-Fi | not needed | needed (hotspot in the field) |
| OSD and passthrough in the image | OSD only | everything the pilot sees |

Detection runs on the raw feed and does not touch the pilot's view: `python fpv_detect.py --device <n> --model visdrone --http 8080` on the laptop. With `--http`, the annotated feed can also be opened in the **Quest browser** as a second window next to HDMI Link (≈ 100–200 ms more delay, for watching only): [guide](https://github.com/subraumkontinuum/fpv-drone-object-detection#watching-the-detection-in-a-meta-quest).

### Later

- **Recording:** Quest screen recording captures the FPV window together with the surroundings.
- **Quest 3:** colour passthrough would make the mixed-reality mode much more useful.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](18-mixed-reality-quest.md)</sub>

---

## Preflight checklist

Short version for the field, with switches, taming dial and emergency actions on one printable page: [field cheat sheet](20-field-cheat-sheet.md).

### At home

- [ ] Batteries fully charged (6 × 4.2 V = 25.2 V)
- [ ] Props undamaged; spare props and 8 mm wrench packed
- [ ] Radio charged, correct model selected
- [ ] Skydroid and phone charged
- [ ] Blackbox flash erased (Betaflight → Blackbox → Erase flash) for a test flight
- [ ] Battery position as last time (Velox: ≈ 1 cm further back than on 2026-12-27)

### At the field

- [ ] Location checked on the dipul map, nobody nearby, spotter present
- [ ] Light wind
- [ ] Radio on, **SA up (disarmed), SC up**
- [ ] Props on the right motors and tight: props-out, "R" props front right and rear left
- [ ] Plug in the battery, set the quad down level, do not move it (gyro calibration)
- [ ] Image on the Skydroid, OSD shows **ANGL**, cell voltage plausible
- [ ] GPS: wait for 8+ satellites (1–3 minutes)
- [ ] At least 5–10 m distance

### Flying

1. Throttle fully down, flip SA. **Motors spin at idle** = armed; if not, SA back and check the arming flags.
2. Raise throttle **briskly** to just above the hover point (stick ≈ 37 % with the dial fully left), so the quad leaves the ground at once.
3. Hover at 0.5–1 m first, then make small movements.
4. Landing: lower throttle slowly, hold a little just above the ground, touch down, **disarm immediately**.
5. Crash: **disarm immediately**. Upside down: SC middle (turtle).

### After the flight

- [ ] Land when the radio says "Battery low" (3.6 V per cell) at the latest, at once on "Please land" (3.5 V per cell), or at ≈ 1000 mAh
- [ ] Unplug the battery
- [ ] Touch the motors: warm is fine, hot means a problem
- [ ] Once the JHE42B finder is fitted: it starts beeping 30 s after unplugging; hold its button > 2 s
- [ ] Note the mAh the charger puts back (checks the current sensor)
- [ ] Download the blackbox log if it was a test flight
- [ ] Storage-charge batteries if you are not flying again soon


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](19-preflight-checklist.md)</sub>

---

## Field cheat sheet

One page for the radio bag. Print it (browser → Print, one A4 page) or keep it open on the phone.

### Switches (every model)

| Switch | Up | Middle | Down |
|---|---|---|---|
| **SA** | disarmed | – | **ARMED** |
| **SB** | Angle (stop manoeuvre) | record macro | **start manoeuvre** (sticks centred) |
| **SB on the Meteor75** | Angle | **Acro** | Angle, **start manoeuvre** |
| **SC** | **must be up to take off** | turtle (flip after crash) | beeper (find the quad) |
| **SD** | normal | – | GPS Rescue |

**Manoeuvres (TELE screen):** ENTER = group / manoeuvre / size, scroll = change. Hover at 3–5 m, centre the sticks, **SB down** = start ("start"). Stop: SB up or any stick. Throttle stays yours. With the PC page connected: SB down = ready, start on the page.

**SE button (Argus only, once unlocked):** dial to the middle ("77 percent"), press = **"Position hold on"**, dial = height (right climb, left sink). Press again = **"Position hold off"**, stick near hover first.

### Taming dial S1 (also in flight)

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | `angle_limit` |
|---|---|---|---|
| fully left | 50 % / 60 % | ≈ 55 % / 60 % | 30° |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | 40° |
| middle | 75 % / 80 % | ≈ 77 % / 80 % | 50° |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | 60° |
| fully right | 100 % / 100 % | 100 % / 100 % | – |

In flight: turn **slowly, about 5 % at a time, with height**; the quad climbs (right) or sinks (left) at the same stick. Never near the ground. The radio announces the value on every 5 % change and again when arming: **listen before every arm**. The OSD throttle value tops out at the dial's throttle %. Turn further only after a few relaxed packs.

### Battery (6S)

| | Pack | Per cell |
|---|---|---|
| Full | 25.2 V | 4.20 V |
| Storage | 22.8 V | 3.80 V |
| "Battery low" (radio) | 21.6 V under load | 3.60 V |
| **Land** ("Please land") | **21.0 V** | **3.50 V** |
| Never below | 19.8 V | 3.30 V |

Radio timer 3:30 (reminder), OSD alarm at 4:00 armed time. Expect ≈ 12 min pure hover, ≈ 9.5 min hover with cruising, ≈ 4 min freestyle with a full pack. The radio says "Battery low" and "Please land" by itself. The mAh counter is calibrated (Velox): land at ≈ 1000 mAh (`Capa` on the radio). Under load the voltage looks lower than the pack really is.

### Before takeoff

1. Spot checked (dipul), nobody around, **spotter** next to you, light wind.
2. Radio on, **correct model**, **SA up, SC up**. Only one quad powered.
3. Props tight, "R" props front right and rear left (props out).
4. Battery in, quad level and still (gyro calibration).
5. Picture on the Skydroid or in the Quest, OSD shows **ANGL**, link quality 100 and a plausible voltage.
6. Wait for **8+ satellites** (1–3 min), 5–10 m distance.

### In the air

- Arm with throttle fully down (any dial position). **Motors must spin at idle**; if not, it is not armed, the radio callout alone does not mean armed.
- Hover at stick ≈ 37 % with the dial fully left (≈ 18 % throttle at the flight controller).
- Take off **briskly** to 0.5–1 m; do not sit on the ground at half throttle. Then small moves.
- Land: throttle down slowly, touch down, **disarm at once**.

### Emergency

| Situation | Do |
|---|---|
| Anything goes wrong | **SA up (disarm)**. Props stop at once |
| Crash, quad upside down | disarm, then SC middle (turtle), throttle gently |
| Video lost | climb gently, line-of-sight to the quad or flip **SD** (GPS Rescue) |
| Radio link lost | the quad starts GPS Rescue on its own after the failsafe delay |
| Quad lost in the grass | SC down (beeper); last GPS position in the radio's telemetry screen; once the JHE42B finder is fitted it also beeps by itself 30 s after the pack is gone |
| Smoke or smell after a crash | disarm, unplug the battery, put it in the LiPo bag |

### Settings to know

| | Value |
|---|---|
| VTX | R4, 5769 MHz, **25 mW** |
| ELRS | 2.4 GHz LBT, 250 Hz, max 100 mW |
| Weight | 676 g, subcategory **A3**, e-ID on the quad |
| Limits | max 120 m height, visual line of sight via spotter, 150 m from homes |

### After the flight

- Battery out, motors only warm (hot = problem).
- Storage-charge packs that will not be flown in the next days.
- Blackbox worth keeping? Download it over USB at home.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](20-field-cheat-sheet.md)</sub>

---

## Firmware update to Betaflight 2026.12

The update from 4.5.1 to **2026.12.2** (released 2026-12-10) adds **Altitude Hold** and **Position Hold**: let go of the sticks and the quad holds its height and position to about 1 m. All the hardware is already on board.

| Part | State |
|---|---|
| Barometer | on the Velox F7 SE |
| GPS | HGLRC M100, working (7–9 satellites) |
| Compass | QMC5883, soldered, not yet enabled |
| Firmware | 4.5.1 → **2026.12.2** |

New in 2026.12 compared with 2025.12: a Kalman-filter position and altitude estimate (GPS, baro, accelerometer), heading hold in Position Hold, and a faster GPS Rescue ([release notes](https://betaflight.com/docs/wiki/release/Betaflight-2026-12-Release-Notes)).

**Risks**

- **Flashing:** the last attempt failed in DFU (Code 43). A stuck board can always be recovered with the BOOT button (see Recovery).
- **No 1:1 restore:** the old `diff all` does not fit the new firmware. The configuration is rebuilt with [config/velox-5in/betaflight-2026.12-setup.txt](../config/velox-5in/betaflight-2026.12-setup.txt).
- **New serial settings:** since 2026.12 each function has its own port setting (`rx_uart`, `gps_uart` …) instead of the old `serial` lines.

Time: about 1 hour at the desk, then test flights on an open field.

### Preparation

- [ ] **Props off**, all four, for the whole session.
- [ ] **Backup:** connect, CLI, `diff all`, **Save to File**.
- [ ] **Chrome or Edge** with [app.betaflight.com](https://app.betaflight.com).
- [ ] **Good USB-C data cable**, directly to the PC (no hub), plus a spare.
- [ ] **Driver tool** in case Windows does not see the board in DFU mode: ImpulseRC Driver Fixer or Zadig.
- [ ] **Radio on**, to check receiver and switches afterwards.
- [ ] **No battery** while flashing; USB is enough.

### Flashing

1. Open the app, plug in the board, do **not** click Connect.
2. **Firmware Flasher** tab: board **TMOTORVELOXF7SE**, version **2026.12.2**, **Full chip erase** on.
3. Build options in addition to the defaults: **GPS**, **Magnetometer**, **Altitude Hold**, **Position Hold**, **LED Strip**; receiver **CRSF**, telemetry **CRSF**, VTX **SmartAudio**.
4. **Load Firmware [Online]**, wait for the build, then **Flash Firmware**.
5. The app reboots the board into DFU and flashes it. Done when it shows "Programming: SUCCESSFUL".

**If DFU does not work** ("No DFU device", unknown device, Code 43):

1. Unplug USB.
2. Hold the **BOOT button** on the board, plug in USB, release.
3. Device Manager must show **STM32 BOOTLOADER**. If it shows an error: run ImpulseRC Driver Fixer (or install **WinUSB** for "STM32 BOOTLOADER" with Zadig).
4. **Flash Firmware** again.

An aborted flash does not kill the board: the bootloader is fixed in the chip and the BOOT button always gets back in.

### Configuration after flashing

1. **Connect.** If the app offers defaults or presets: keep/cancel.
2. **Check the orientation (important):** on the **Setup** tab tilt the quad by hand; the 3D model must follow exactly. 4.5.1 used gyro alignment `CW180`; since 2025.12 there is only board alignment. If the model moves the wrong way: **Configuration** tab → Board Alignment **Yaw = 180** → Save. **Never fly with a wrong orientation**, the quad flips at once.
3. **Calibrate the accelerometer** on a level surface.
4. **Paste** [betaflight-2026.12-setup.txt](../config/velox-5in/betaflight-2026.12-setup.txt) into the CLI, Enter. The board saves and reboots.
5. **Check for `###ERROR###` lines**; those settings need a look, everything else was applied.
6. **Check the ports** with `peripherals`:

| UART | Function |
|---|---|
| UART1 | MSP (spare) |
| UART2 | VTX (SmartAudio) |
| UART3 | receiver RP3 (CRSF) |
| UART5 | GPS |
| UART6 | MSP (Bluetooth module) |

7. **Receiver tab:** all channels move correctly (AETR), sticks centred at 1500.
8. **Motors tab (props off, battery on):** spin each motor briefly; order and direction as before (props out); RPM values must show, otherwise bidirectional DShot is off.
9. **Modes tab:** SA = ARM, ANGLE always on, SC middle = turtle, SC down = beeper, SD = GPS Rescue.
10. **OSD:** element positions are reset by the update; place voltage, satellites, home arrow again and enable warnings (shows `POS HOLD FAIL`).
11. **VTX:** channel R4 (5769 MHz), 25 mW; if SmartAudio still does not answer, set it with the VTX button.

### Compass, Altitude Hold and Position Hold

**Compass**

1. **Mag** must be green in the sensor bar (`mag_hardware = AUTO` from the setup file). If grey: check SDA/SCL.
2. **Setup → Calibrate Magnetometer**, then turn and tilt the quad slowly in every direction for 30 s, away from metal, speakers and the PC.
3. **Cross-check with a phone compass:** within about 20°, also with the quad tilted 60° forward or back. A wrong compass can make the quad run away in Position Hold.

**Hover throttle:** the setup file sets `ap_hover_throttle = 1370`, the hover stick value from the blackbox log of 2026-12-24. Fine-tuned in the first test.

**Switch (Modes tab):** SB (AUX2, 3-position) is free since Angle is always on:

| SB | Mode | Range |
|---|---|---|
| up | normal (Angle) | – |
| middle | **ALTHOLD** | 1300–2100 |
| down | **ALTHOLD + POS HOLD** | POS HOLD: 1700–2100 |

If taming is managed on the radio (see [16-tuning-betaflight-vs-radio.md](16-tuning-betaflight-vs-radio.md)), the taming dial (S1) stays as it is; Alt Hold and Pos Hold go on SB.

**Good to know**

- The quad cannot be armed with ALTHOLD or POS HOLD on: arm, take off, then switch.
- POS HOLD needs a 3D GPS fix; wait a few minutes after plugging in.
- Position Hold switches itself off when the quad is more than 10 m from the start point.
- GPS Rescue takes priority over Position Hold.

### First test flights

Open field, little wind, spotter. First tests **line of sight**, no goggles. Fingers on disarm and SB.

1. **Normal hover (SB up):** 1–2 m, short moves. Must feel like before the update. If it shakes: land, stop, check the blackbox log.
2. **Wait for a GPS fix:** at least 8 satellites and home set.
3. **Altitude Hold (SB middle)** at about 3 m, throttle stick at hover:
    - drops when switched on → `ap_hover_throttle` +25
    - climbs when switched on → −25
    - repeat until switching is calm
4. **Position Hold (SB down)** at 3–5 m, let go of the right stick:
    - good: stays within about 1 m
    - **tilts, circles or runs away: SB up at once**, take over, land. Almost always the compass.
5. **Steering in Position Hold:** move the sticks gently; brake before letting go.
6. **GPS Rescue** (only after 3–5 work): 30–50 m away at 20 m height, flip SD. It must climb, return and land. Take over any time with SD.

### Recovery

| Problem | Fix |
|---|---|
| Board does not connect after flashing | Hold BOOT, plug in USB, flash again |
| Windows does not see DFU (Code 43) | ImpulseRC Driver Fixer or Zadig → WinUSB for "STM32 BOOTLOADER" |
| Board hangs in the bootloader on reboot | As on 2026-12-24: check the GND connection |
| Many `###ERROR###` lines | Compare with the release notes, adjust the setup file |
| Flies worse on the new firmware | Back to 4.5: flash **4.5.5**, paste the old `diff all` |
| Position Hold runs away | SB up, recalibrate the compass, check its orientation |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](21-firmware-update.md)</sub>

---

## Ground station: live telemetry, video and log tools on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want: flight display, map, warnings, recording and replay, for bench checks, hover tests and spotters. Works for the Velox, the Argus and the Liftoff simulator.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). **Connect radio** switches it to the real Pocket (Chrome or Edge).

| Way | Needs | Good for |
|---|---|---|
| [Page alone](#without-python-open-the-page-directly) | Chrome or Edge, double-click on the file | the usual way, also on a laptop at the field |
| [Python tool](#with-python) | `pip install -r tools/requirements.txt` | any browser, CSV written continuously, raw capture and replay of the bytes |
| [Liftoff](#liftoff-simulator) | the Python tool with `--liftoff` | trying everything without a quad |

### Without Python: open the page directly

In **Chrome or Edge** the page talks to the Pocket itself over USB (Web Serial). No Python, no web server:

1. **Radio:** SYS → Hardware → **USB-VCP = LUA** (or Telemetry Mirror), Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
2. **Open the page:** double-click [`tools/live_telemetry.html`](../tools/live_telemetry.html), or use the [docs website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html).
3. **Connect radio** in the top bar, pick the Pocket in the list (usually "USB Serial Device (COMx)"). The browser remembers the permission.

The **Radio connection** card on the page has the same steps and a **status log** below them. It says in plain words what happens: port opened, first data, whether the radio sends *radio script (LUA)* or *Telemetry Mirror*, when quad telemetry arrives, SB position, manoeuvres started and ended, and what to do when something fails (port busy, no data after 3 s, no quad values, data stopped, cable pulled). **Save log** downloads it as a text file, handy for asking for help.

Everything works as with the Python tool, including manoeuvres from the page (with heartbeat). The session is recorded in the browser ([sessions](#sessions-recording-export-replay)). Firefox and Safari have no Web Serial, so there only the demo runs. Port busy? See [connection problems](#connection-problems).

### With Python

[`tools/live_telemetry.py`](../tools/live_telemetry.py) reads the radio and serves the same page at http://localhost:8080, for any browser. It writes a CSV log continuously (5 rows per second); `--raw` also saves the raw bytes, `--replay file.bin` plays them back.

1. **Radio:** SYS → Hardware → **USB-VCP = Telemetry Mirror** (telemetry only) or **LUA** (telemetry through the [manoeuvre script](31-scripted-manoeuvres.md), plus sticks and manoeuvres from the page). The tool detects which one.
2. **PC:** `pip install -r tools/requirements.txt`, Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
3. `python tools/live_telemetry.py --list` shows the port (Windows: `COMx`), then `python tools/live_telemetry.py --port COM5`. Other pack: `--cells 4`.
4. Open **http://localhost:8080**. Values come in as soon as the quad is powered and bound.

### What the Live tab shows

- **Top bar:** live, armed, flight mode, satellites, armed timer; craft profile, Voice, HUD, Night, video.
- **Caution strip:** data, battery, link, GPS, armed, manoeuvre, limits (green / amber / flashing red; battery 3.6 / 3.5 V per cell, LQ 70 / 50 %, 8 / 6 satellites).
- **Primary flight display** like in an aircraft: horizon with roll scale, speed tape (km/h) left, height tape with vertical speed right, heading tape, flight path vector, flight line, home arrow and wind.
- **Cards:** battery (ring, per cell, current, mAh, flight time left, lowest cell), link (LQ ring, RSSI, SNR, TX power), **speed** (km/h big, m/s, maximum), height, map (track, home, predicted path, limits circle), sticks and switches, predicted flight path, manoeuvres, last 2 minutes, session recording.

![Live telemetry page](images/live-telemetry.png)

*Live page with test data and a test picture as video (map: satellite or street map, switchable).*

![The same page on a phone: values on top, manoeuvre card further down](images/live-telemetry-mobile.png)

### Flight path prediction

Aircraft displays have three standard symbols for "where am I going", and the page draws all three live:

| Name | Where | What it shows |
|---|---|---|
| **Flight path vector** (velocity vector, "bird") | green symbol in the primary flight display | the direction the quad really moves: sideways drift (GPS course against the nose) and climb or sink angle. The orange aircraft symbol is where the nose points, the green bird is where it goes |
| **Trend vectors** | magenta arrows on the speed and height tapes | speed and height in 4 s if nothing changes |
| **Predicted track** | **Predicted flight path** card (heading-up, 40 m ahead, dots at 1–4 s) and a dashed magenta line on the map | the path of the next 4 s |
| **Flight line** | magenta line **in the primary flight display and over the FPV video**, dots at 1–4 s that get smaller with distance, plus its dashed shadow on the ground | the same 4 s path seen from the quad, in perspective: it curves as soon as a stick moves |

The prediction is simple physics, recalculated with every telemetry sample: in Angle mode the quad accelerates in the direction it tilts (g × tan of the tilt angle), air drag slows it down (default 0.25 per second, a 5" quad then tops out at ≈ 80 km/h at 30° tilt; drag pulls towards the **estimated wind**, so in a hover against the wind the path stays put instead of running upwind). The tilt comes from the attitude telemetry; with USB-VCP = LUA the **sticks** are added (target tilt = stick % × angle limit, default 55°, reached in ≈ 0.15 s; yaw stick turns the path). So the path bends **as soon as a stick moves**, before the quad has fully tilted, and stretches with speed.

Over the video the line needs the camera's **uptilt** and **field of view** (boxes under the video, default 25° and 120°, saved in the craft profile): with the right values the line sits where the quad will really fly. The checkbox switches it off.

**Auto-tune from flight** (button in the path card) fits drag, angle limit and response time to the recorded flight, or to the one being replayed, and saves them in the craft profile: it replays every sample, predicts 2 s ahead, compares with where the quad really was and keeps the values with the smallest median error. It needs about a minute of flight faster than 4 km/h with GPS; Liftoff works well for it. In Acro only drag is fitted (no stick-to-tilt rule there). On a generated test flight it brought the 2 s error from 3.1 m down to 1.0 m.

Limits: GPS speed and course update a few times per second and are only good above ≈ 1 m/s; in Acro the stick-to-tilt rule does not hold (the attitude part still works). **Check on the first flight with the page:** tilting forward must bend the path forward and to the right must bend it right. If a direction is mirrored, the sign of that attitude axis differs from the assumption: one line to flip, open an issue.

### Flying aids

| Aid | Where | What it does |
|---|---|---|
| **Home arrow** | bottom left in the flight display, bottom right in the HUD | points to the take-off point relative to the nose, with the distance (home = first position with 6+ satellites) |
| **Flight time left** | Battery card, HUD | used mAh against the pack in the profile (default 1300 mAh, land at 80 % used) at the average current of the last ≈ 20 s |
| **Wind (estimate)** | bottom right in the flight display | in slow, steady flight the tilt push equals the drag on the air speed, so wind = ground speed − push ÷ drag. Shown after ≈ 8 s of slow flight, with its direction (from) and an arrow relative to the nose. Arrives in the prediction automatically. A crooked accelerometer trim looks like wind; the estimate scales with the drag value, so run the auto-tune once |
| **Limits** | map (dashed red circle), caution strip **ZONE**, HUD | maximum distance and height from the profile (default 300 m and 120 m, 0 = off). Amber from 90 %, red outside |
| **Voice** | button **Voice** (top bar) | the PC speaks: armed / disarmed with flight time, battery low (below the warn voltage for 3 s), land now, link low / critical, GPS lost, telemetry lost, approaching / outside the limits, one minute left. Key **S** says height, distance, voltage per cell and time left. Works next to the radio's own callouts, which stay the main warning |

### Sessions: recording, export, replay

Everything that comes in is recorded in the browser, from the radio, the Python tool or Liftoff, 5 samples per second (card **Session recording**). The last 15 sessions are kept in the browser automatically (every 15 s and when the page closes); the demo is not kept.

- **Export:** **CSV** (same columns as the Python log plus the sticks), **GPX** (track with height and time for Google Earth or a map app) and **Session file** (for replay). The CSV button in the top bar saves the running session.
- **Replay:** a kept session (button in the list), **Replay a file …** (session file, CSV from this page or from `live_telemetry.py`), or a blackbox log (Blackbox tab → **Replay in Live**). Everything on the Live tab plays along: flight display, flight line, map, sticks, charts. Bar at the bottom: pause (space), speed 0.5–16×, slider, ±5 s with the arrow keys, Close goes back to live data.
- **Blackbox replay:** attitude is integrated from the gyro (gyro offset taken while still on the ground, so it drifts slowly), height from the baro, sticks from rcCommand, map and speed from the GPS frames if the log has them. North is found by lining up tilt with the GPS acceleration. Checked on the Velox logs of 2026-12-27: tilt and GPS acceleration agree (positive correlation on all three flights).

### Craft profiles, HUD, night look, offline

- **Profiles** (top bar): Velox 5in, Argus 5in, Liftoff (sim) and your own (**More** → **Edit craft profile** → Save as new). A profile holds cells, pack capacity and land-at %, warn and land voltage per cell, camera tilt and FOV, the prediction values and the limits. With Liftoff data the page switches to the Liftoff profile once by itself.
- **HUD** (top bar): full screen, the FPV video (or the simulator window) with a green head-up display over it that sits on the picture: horizon and pitch ladder where they are in the camera view (from camera tilt and FOV), nose mark, flight path vector, flight line, speed and height, heading, battery, time left, LQ, home arrow, big warnings (LAND NOW, LINK LOW, OUTSIDE LIMIT, NO TELEMETRY). Without video it draws its own sky and ground. For a second screen or spectators; Esc leaves.

  ![HUD over the picture of the built-in simulator](images/ground-station-hud.png)
- **Night look** (**More**): dim red look for the dark, the video keeps its colours.
- **Offline at the field:** the map library is kept in the browser after the first visit with internet, and every map tile once shown is kept too. **Save area offline** (map card) downloads the visible area and three zoom levels deeper (up to 3000 tiles) before you go. **Clear map cache** empties it.
- **Install as an app:** served by `live_telemetry.py` (http://localhost:8080) or opened from the docs website, Chrome and Edge offer **Install** in the address bar: the page then opens in its own window and also starts without internet.

### AI control

The panel next to the picture. It watches the FPV picture up to 30 times a second and flies towards what it finds: through gates, after a coloured marker, or after an object you mark. Magenta is always the AI, blue what the quad really gets.

1. **Game window** (Liftoff) or **Camera** (Skydroid).
2. **Find gate**: the page looks for a coloured frame and sets colour and tolerance by itself (one whole gate must be in the picture). By hand: **Pick colour**, then click the gate. For an object: **Mark object**, the picture stops, draw a box.
3. **Start**. The white line above the bars says what it is doing, brackets in the picture show the gate it flies to (magenta) and the one after it (white).
4. To let it fly: **Steer for real**, in the simulator also **Throttle too**, then **SB down**.

**The list in the panel shows what is still missing** between the AI and the quad: picture, target, AI running, steering, connection, Angle mode, SB, your sticks. The headline names the next step; green everywhere means it steers.

![AI flying through a gate (drawn stand-in for the game)](images/ground-station-ai-gates.png)

| Mode | What it does |
|---|---|
| **Fly through gates** | flies its speed vector through the middle of the gate, straight on for a moment, then to the next one. With all sticks (simulator) it stops and looks around when it sees no gate |
| **Follow a coloured marker** | turns towards it; **Hold this distance** also flies forward and back |
| **Follow an object** | follows the look of what you marked (an RC car), keeps it as big as it was |
| **Trained network** | a network that learned to fly by itself ([training](34-ai-pilot.md#the-network-for-the-built-in-simulator)); it counts the gates in the picture to know which one is next |

**How it sees a gate:** a patch of the colour with a hole and at least three sides; an opening closed all around by the colour (so gates that touch in the picture stay separate); or four corner markers. A gate cut off at the edge is completed from the side that is visible. **How it flies:** with the simulator's telemetry it turns the picture position into a real direction (camera tilt, FOV, pitch and roll taken out), then controls speed, sideways drift and climb. Without telemetry it only keeps the gate in the middle.

**Two settings must match the game:** camera tilt and FOV under the picture. In the bench 12° too little tilt still worked, 15° too much flew over every gate. A wide window sees little below the horizon: 15 to 20° tilt is easier for the AI than 30°. The sim quad must fly in **Angle** mode; the list says so when it does not level itself.

**Fine tuning** (open *What the AI sees*): the small picture shows everything that counts as target colour, in magenta. Straw or signs in magenta too? Lower **tolerance**. **Speed** 5 to 40 km/h, **max steering** up to 30 %.

**It lets go by itself** when the picture stands still for a second (game paused or minimised), without telemetry, or when you move a stick. The page may lie behind the game window: a timer of its own keeps the AI running.

![AI following a toy car marked with a box (test picture)](images/ground-station-ai-copilot.png)

**Tested as a loop** ([`site-tools/closed_loop_test.py`](../site-tools/closed_loop_test.py), on every push): the page flies a drawn stand-in with simple physics, orange gates over a straw-coloured field with bales. Straight, slalom and up-and-down tracks: 4 of 4 gates each; oval: 5 gates in 30 s at 12 km/h, 8 at 25 km/h; no frame touched. The version before flew through none of them: it looked for three coloured corners and did not see an ordinary frame. The stand-in is not Liftoff: motor lag, light and real scenery are missing. More: [AI control](34-ai-pilot.md).

### Built-in simulator

**Play** in the top bar: a small FPV simulator inside the page, to fly yourself and to test the AI. No Liftoff, no vJoy, no Python. It also runs on the website: [play](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play), [just watch](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch).

![Built-in simulator, the trained network flies the race track](images/ground-station-game.png)

| Button | What it does |
|---|---|
| **Hand over to the AI** (key **B**, SB on the radio) | the AI takes off if needed and flies; once more and you fly. **Start** and **Stop** in the AI panel do the same without a radio |
| **Watch the AI** | takes off, flies the course, lands, starts again; **Land** ends it. On a phone **Play** does this at once |
| **Let the AI practise** | the AI gets faster by trying ([below](#the-ai-practises)) |

**Flying yourself**

| With | How |
|---|---|
| **Pocket** | USB, choose **USB Joystick (HID)**, move a stick so the browser sees it. Throttle all the way down, then up. Roll, pitch, throttle, yaw and SB are known; other radios: **Set up sticks** asks for one stick after the other and remembers it |
| **Gamepad** | the left stick commands climb, button A hands over |
| **Keyboard** | W S height, A D turn, arrows tilt, **R** restart, **F** full screen |

The same rules as with the vJoy bridge: the AI steers at most 30 %, a stick you move is yours at once.

- **AI pilot:** *rules, practised* finds the gate and flies at it; *trained network* learned flying from scratch and sees only a 64 × 48 picture of the gate colour ([how](34-ai-pilot.md#the-network-for-the-built-in-simulator)). It needs the internet once (onnxruntime-web).
- **Courses:** four in a row, slalom, up and down, oval, race track with height changes. **Angle** or **Acro**, two craft: the Velox (measured hover throttle 18 %, 10 : 1 thrust) and the Meteor75 (from maker and review figures, hover throttle assumed).
- **Acro:** a stick is a turn rate and nothing levels by itself. The rules pilot turns to the tilt it wants (up to 28°) and stops there; the network has an own version that learned with turn rates. Keyboard: the arrows turn slower than in Angle, because there is no stick to feel.
- **After a crash** you start behind the last gate you passed; the lap clock goes on.
- **Lap times** for you and for the AI, best clean run per course and craft. The **ghost** flies that run next to you: race the AI's best lap, or your own.
- **Harder for the AI:** pink or blue gates, evening light, overcast, more speed under *What the AI sees*.

The AI gets only the picture and the telemetry, not the gate positions. Its sticks stay in the page: nothing goes to vJoy or a radio, and *Steer for real* is switched off again when you leave the game. The flight model is simple (thrust, drag, motor lag, gravity, contact with gates and ground); no propwash, wind or battery sag, so it is for practice and for testing the AI, not for tuning the quad.

**Tested** ([`site-tools/game_test.py`](../site-tools/game_test.py), on every push): with a stand-in for the Pocket (taking off, stick directions, handing over, taking back) and the AI on all five courses without touching a gate; also with the whoop, blue and pink gates, evening and overcast light, and at 25 km/h.

#### The cube

![The network flies through the cube](images/ground-station-cube.png)

The tube cube of [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha) in its real size, in a room, for the Meteor75: 61 cm between the pipe centres, lower bars 57 cm above the floor. These two numbers are his; the thickness of pipes (22 mm) and joints (6 cm) is estimated.

| Course | Route |
|---|---|
| **Cube: spin** | in at the front, out at the right side, around the corner and in again, always turning right. AI: 1.61 to 1.67 s a lap |
| **Cube: weave** | in and out through all four sides, with a loop to the left between them. AI: 3.5 s |
| **Cube: clover** | straight through, a loop to the right, crosswise through, eight sides a lap. AI: 7.8 s |

Open it directly: [cube](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=cube-spin).

- **Route** shows the line as light blue dots; the AI does not see them. Which sides he flies, and how fast, is not known yet, so the routes are our own.
- **To beat:** type in a lap time, the page shows how far you and the AI are from it. Times count in hundredths here.
- **The AI** has its own network and always flies Angle here. It gets full sticks instead of 30 %, because the turns need it; this exists only in this simulator. Your stick still takes over at once.
- Touching a pipe slowly bounces you off and the lap does not count; fast is a crash and you start again from the floor.

#### The AI practises

![Practising: lap time over the tries](images/ground-station-practise.png)

Before each try the AI changes a few of its own values a little: speed, how hard it corrects, how early it turns to the next gate. It keeps them only when the lap was faster **and** clean, **twice in a row**; when a direction works again, the next step is bigger. Touching a gate, missing one or losing the way ends the try.

- **Curve:** best lap over all tries. Grey dots are slower tries, ticks at the bottom failed ones.
- **As fast as possible** runs faster than real time if the machine can. Untick it to watch.
- The values are kept in this browser, for each course, craft and flight mode, and the rules pilot uses them from then on. **Forget all of it** goes back to the start.
- They stay in this simulator: in Liftoff and on a real quad the AI flies with the normal values.

### FPV video on the same page

**Camera** in the top bar shows the Skydroid picture (USB OTG, a normal USB camera, UVC), **Game window** a simulator; the flight line lies over it. The picture is the stage of the page; without one the flight display takes its place. Under it you choose another camera; the browser asks once for permission and remembers it. **Bigger** uses the whole page width, for a spotter. Close other apps using the receiver first (e.g. `fpv_view.py`, the camera app).

### Sticks and switches

With USB-VCP = LUA the **Sticks and switches** card shows what the radio does, live (5 times a second, from the manoeuvre script's `K` line):

- two gimbals (mode 2): left yaw and throttle (throttle also in % of the stick travel), right roll and pitch
- **SA** safe/ARMED, **SB** off/record/manoeuvre, **SC** turtle/beeper, **SD** rescue
- the **taming dial** in % (GV1)

Handy to check sticks, trims and switches without the quad, and to see later what the pilot did. With Telemetry Mirror the card stays empty: the mirror carries only telemetry, not the sticks.

### Manoeuvres from the page

With USB-VCP = LUA the **Manoeuvres** card starts, stops and records the [scripted manoeuvres](31-scripted-manoeuvres.md#start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.

### Liftoff simulator

The page also works with **Liftoff**: the game picture in the video panel, the sim's telemetry in all the cards. Good for trying the flight line, the prediction and the manoeuvres without a quad.

**Quick setup (Windows):** double-click [`tools/Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1). It installs the Python packages (pyserial, pygame, pyvjoy), finds Liftoff in the Steam libraries and its settings folder, writes the telemetry file, checks the vJoy driver (offers its download page), and writes **Start Liftoff AI.bat** plus a desktop shortcut **Liftoff AI**: that starts Liftoff, the tool (`--liftoff`, with `--vjoy` when vJoy is there) and opens the page. No admin rights needed.

**Telemetry.** Liftoff can stream telemetry over UDP. `live_telemetry.py --liftoff` writes the file it needs for this by itself (start Liftoff once before, so its folder exists; a different file already there is kept as `.bak`; `--no-liftoff-config` leaves it alone). Restart Liftoff afterwards. By hand: copy [`config/liftoff/TelemetryConfiguration.json`](../config/liftoff/TelemetryConfiguration.json) to

```
C:\Users\<you>\AppData\LocalLow\LuGus Studios\Liftoff\
```

(macOS: `~/Library/Application Support/LuGus Studios/Liftoff/`, Linux: `~/.config/unity3d/LuGus Studios/Liftoff/`). Liftoff reads it at every drone reset. Then:

```
python tools/live_telemetry.py --liftoff
```

and open **http://localhost:8080**. The tool turns the sim data into the same values as from the radio: attitude, speed, course, height (from the start point), vertical speed, sticks (Liftoff's own input), battery, motor rpm, and a position drawn on the map around a neutral point. Pass `--cells 4` for a 4S sim pack. If you change `StreamFormat`, give the same order with `--liftoff-format Timestamp,Position,...`.

**Picture.** Run Liftoff **windowed or borderless** (real fullscreen often captures black). In the page: button **Game window** in the top bar → in the browser's dialog the **Window** tab → Liftoff → **Share**. No camera permission is needed for this; if the browser asks for a camera anyway, close that and use **Game window**. Works on the docs website too: as soon as a picture runs, the simulated demo quad stops (pill **NO SIM**), so nothing moves that does not come from you; flight values then come only from the radio or `live_telemetry.py`. Reload the page for the demo again. After reloading the page, pick the window again. The flight line is drawn over the game picture; set **camera tilt** and **FOV** to the values of the sim quad's camera.

**What to try:** fly straight, then turn: the **"2 s prediction off by … m"** line in the Predicted flight path card says how far the prediction lands from where the quad really was 2 s later. That is the number to tune the model with.

**Good to know:**
- Liftoff is flown in Acro, so the prediction uses the attitude only (no stick-to-tilt rule).
- The radio is a joystick for the sim then, so the radio script's stick line is not available; the sticks on the page come from Liftoff.
- The field order and units come from community write-ups, not from an official spec. The quaternion order (X,Y,Z,W or W,X,Y,Z) is detected automatically from the first second on the ground. If something looks mirrored or scaled, tell me.
- Telemetry only flows for the drone Liftoff is simulating, not in replays or when spectating.

### More tools in the same page

The tabs at the top add four tools. They need no radio and no internet; everything stays in the browser.

| Tab | What it does |
|---|---|
| **Blackbox** | Drop a `.BBL` file (straight from the flash). The page lists all logs in it and analyses the one you click: flight and hover data, battery per cell, mAh, motor balance with a top view, I-term, lag and tracking, noise removed by the filters, plus charts (voltage/current/throttle, motors, gyro spectrum, stick against gyro) and plain-language warnings: nose-heavy, swapped props or a slow take-off, pack too deep, current sensor reading too low, motors saturating. **Add to battery log** carries the numbers into the Batteries tab. |
| **Config check** | Paste the output of `diff all` (or open the saved .txt). It lists modes, ports, features and key settings and warns about leftovers (duplicate modes, servo features on a quad), missing ARM, GPS rescue without a fix check, an uncalibrated current sensor and more. |
| **Batteries** | Logbook per pack: date, quad, flight time, start and resting voltage, mAh charged back, internal resistance from the charger. Shows cycles, total flight time, mAh per minute and a warning when the resistance rises. Stored in this browser; **Export CSV** and **Backup (JSON)** / **Restore** move it between computers. |
| **Latency** | Measures the video delay with the Skydroid: point the quad camera at the flashing square, press Start; the page finds each flash in the video and shows the median of 20. **Counter mode** shows a millisecond counter for the photo method instead. Includes the screen's own lag (≈ 5–20 ms). |

![Blackbox tab with the log of 2026-12-27](images/ground-station-blackbox.png)

*Blackbox tab with the hover log of 2026-12-27 (before the current calibration), the same findings as the [log page](32-velox-flight-log-2026-12-27.md).*

![Config check with the Velox diff](images/ground-station-config-check.png)

![Battery logbook with the first pack](images/ground-station-batteries.png)

The screenshots on this page come from [`site-tools/screenshots.py`](../site-tools/screenshots.py): a simulated Pocket, a drawn test picture as camera, the real log and diff.

The decoder was checked against `blackbox_decode`: identical values on the three main logs of 2026-12-27 (1 million frames each way). A 5-minute log takes about 2 seconds.

### Connection problems

| What you see | What to do |
|---|---|
| Pocket not in the port list | On the radio choose **USB Serial (VCP)** when plugging in (Joystick and Storage have no COM port); try another cable (charge-only cables exist). |
| "Failed to open serial port" / port busy | Another program holds the port. Close Betaflight App, EdgeTX Companion, slicers (Cura, PrusaSlicer scan all ports), Arduino IDE, an old `live_telemetry.py`, other tabs of this page; quit them in the tray next to the clock too. Use **Edge or Chrome**, not Opera, Vivaldi or Brave. Replug the radio. |
| **Port exists but its Windows driver does not start** (Device Manager: yellow mark, code 10; found on this PC on 2026-12-29) | Not busy at all. In serial mode EdgeTX describes itself in a way that makes Windows split the port into two halves, and neither starts. Fix below: [Windows driver for the Pocket](#windows-driver-for-the-pocket-code-10). [`tools/Check COM ports.bat`](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools) shows the state of every port by double-click. |
| Still busy | Check without the browser: close all browsers, then `python -m serial.tools.miniterm COM8 115200`. Opens: the port is free and the browser is the problem (use Edge, or the Python tool). "Access denied": find the program with Microsoft's **Process Explorer** (as administrator): Find → Find Handle or DLL → `USBSER`. |
| SB arrives, but sticks and the other switches stay still | An old `mnvr.lua` (before 2026-12-28) is on the radio. Copy the current one to `SCRIPTS/TELEMETRY/`, delete `mnvr.luac` there, restart the radio. |
| Port opens, no data | USB-VCP on the radio = LUA or Telemetry Mirror; with LUA the model needs the manoeuvre script on a telemetry screen. The status log says which step is missing. |

#### Windows driver for the Pocket (code 10)

Once per PC. In the Device Manager the Pocket shows up as **two** halves with yellow marks (*Radiomaster Pocket Serial Port* and *USB Serial Device (COMx)*) under one *USB Composite Device*. **Confirmed on Windows 11 on 2026-12-29:** after this the page connected at once.

1. Radio plugged in as **USB Serial (VCP)**, quad unplugged. Start [Zadig](https://zadig.akeo.ie) (no installation).
2. **Options:** tick *List All Devices*, **untick** *Ignore Hubs or Composite Parents* (otherwise only the halves appear).
3. Choose **Radiomaster Pocket Serial Port (Composite Parent)**. Check: USB ID **0483 5740** with no third field, driver *usbccgp*. Not *Interface 0* or *Interface 1*, and never another device: a keyboard or mouse would stop working.
4. Right of the arrow, step to **USB Serial (CDC)** (not WinUSB) → **Replace Driver**, confirm, wait for the success message.
5. Unplug and replug the radio, choose USB Serial, then **Connect radio** in Chrome or Edge.

Undo: uninstall the device in the Device Manager (tick *remove driver*) and replug.

The way without a download (Update driver → Have Disk → `C:\Windows\INF\usbser.inf`) was refused on this PC, with and without *Show compatible hardware*. Background: [uavoverhead.com](https://uavoverhead.com/help/usb-radiomaster-pocket-serial-driver), [EdgeTX pull request 8082](https://github.com/EdgeTX/edgetx/pull/8082).

### Good to know

- While USB-VCP runs, the radio is not a joystick for the simulator; for Liftoff the sticks come from the game instead.
- On the field the radio stays on the cable to the laptop: fine for bench and hover tests, less for flying around.
- Which values arrive depends on the quad: GPS only with a fix, height from the baro; Betaflight sends attitude and flight mode over CRSF by default.

### Files

| File | Content |
|---|---|
| [`tools/live_telemetry.py`](../tools/live_telemetry.py) | reads CRSF from the radio (or Liftoff's UDP telemetry with `--liftoff`), serves the page, writes the CSV log |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page: change layout or colours here without touching the Python |
| [`tools/manifest.webmanifest`](../tools/manifest.webmanifest), [`tools/sw.js`](../tools/sw.js), `tools/gs-icon-*.png` | install as an app and start offline (served by `live_telemetry.py` and the docs website) |
| [`tools/fpv_view.py`](../tools/fpv_view.py) | FPV picture alone in an OpenCV window (snapshots) |

Related: [video chain](17-video.md), [telemetry alarms on the radio](15-radio.md#step-6-telemetry-alarms-and-callouts), [scripted manoeuvres](31-scripted-manoeuvres.md).


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](30-ground-station.md)</sub>

---

## Scripted manoeuvres from the radio

A Lua script on the Pocket flies 31 short, repeatable manoeuvres: 15 tuning tests for the blackbox, figures, training patterns, a few fun moves and a recorded stick macro. [`tools/tuning_report.py`](../tools/tuning_report.py) turns the blackbox log of the tuning tests into a report. **No PC and no firmware change**: the script runs on the radio and its commands go out over ELRS like normal stick movements.

> **Status:** written and checked in a Lua test harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua): sequences, abort, record and replay). First tried in the simulator on 2026-12-27: that found the stick lock-out after a manoeuvre, fixed the same evening (see troubleshooting). **Try everything in the simulator first** (model `Sim`).

### Two ways to start

| | From the radio | From the PC page |
|---|---|---|
| Needs | the Pocket only | Pocket on USB with **USB-VCP = LUA**, `tools/live_telemetry.py`, browser |
| Choose | TELE screen: group, manoeuvre, size | radio screen or the Manoeuvres card on the page |
| Start | centre the sticks, **SB down** = runs at once | centre the sticks, **SB down** = ready, then **Start** on the page |
| Stop | SB up, or move a stick | SB up, move a stick, **Stop** / Space / Esc, or close the page (0.5 s) |
| Radio shows | state top right | **PC** + state top right |

The radio decides by itself: while the PC page is connected, SB down only gives permission and the start comes from the page; without the PC, SB down starts directly. Details: [start from the radio](#start-from-the-radio), [start from the PC page](#start-from-the-pc-page).

### Safety first

| Rule | How it is enforced |
|---|---|
| Throttle stays with the pilot | the script has no throttle output at all |
| Arming stays with the pilot | SA only, the script cannot arm |
| Angle mode only | Angle is always on in Betaflight ([base config](../config/shared/base-both-quads.txt)) |
| Small commands | size 10–40 % stick, hard limit 60 % in the script |
| Stop at once | **SB up** or **any stick moved** (roll, pitch or yaw > 10 %) |
| Stop even if the script hangs | the radio itself checks SB and the sticks (logical switches L11–L15), not only the script |
| Override | The manoeuvre is **added** to the sticks, never replaces them. Any stick out of the centre switches L15 off on the radio side, at once, also if the script hangs. Manoeuvres are at most 24 s. |

In the open category (A3) the pilot must be able to take over at any time; these manoeuvres are pilot-supervised, not autonomous. Fly them with height (3–5 m), in open space, line of sight.

### Manoeuvres

Numbers are the manoeuvre ids (used by the PC link); the radio and the PC page show them by group. Times include the 1 s settle at the start.

**Tuning (with the [blackbox test settings](../config/shared/blackbox-test.txt))**

| # | Name | What it does | Time |
|---|---|---|---|
| 1 | **STEP** | 4 roll steps (±size, 0.3 s each), then 4 pitch steps: step response | 18 s |
| 14 | **SWEEP** | roll, then pitch, swings faster and faster, 0.5 → 5 Hz, 9 s each: frequency response for PID tuning | 21.5 s |
| 15 | **BRAKE** | 2 s forward, hard brake (double size, max 60 %), 2 s to settle: braking and bounce-back | 6 s |
| 16 | **YAWSTEP** | 4 yaw steps each way | 9.5 s |
| 17 | **DRIFT** | 10 s hands off (sticks held centred by the script): with GPS the track shows the wind | 11.5 s |
| 22 | **DOUBLET** | 0.2 s + then 0.2 s −, 3 times per axis (roll, pitch): overshoot and ringing | 9 s |
| 23 | **3-2-1-1** | pulses of 0.45 / 0.3 / 0.15 / 0.15 s with changing sign, twice per axis: system identification | 10 s |
| 24 | **PRBS** | pseudo-random ± pattern, 0.1 s per bit, 8 s per axis, the same every time: frequency response | 19 s |
| 25 | **MULTISTEP** | steps at ¼, ¾ and 1½ × size: does it react the same to small and large inputs? | 13.5 s |
| 26 | **RAMP** | tilt slowly 0 → size → 0 → −size → 0, 2 s each: does the angle follow smoothly (I-term)? | 18.5 s |
| 27 | **SNAP** | +size to −size directly, 0.5 s each: bounce-back, D-term | 7.5 s |
| 28 | **FFTEST** | same tilt reached in 0.1 s and in 0.5 s, twice per axis: feedforward | 17.5 s |
| 29 | **CROSS** | 0.6 s steps on roll, then pitch, then yaw: how much the other axes move (coupling) | 19.5 s |
| 30 | **YAWSWEEP** | yaw swings faster and faster, 0.3 → 3 Hz in 12 s | 13.5 s |
| 31 | **WINDROSE** | turn 90°, 4 s still, four times: wind direction and strength from the GPS track | 23.5 s |

**Figures**

| # | Name | What it does | Time |
|---|---|---|---|
| 2 | **SQUARE** | 2 s forward, brake, right, back, left | 15.5 s |
| 7 | **TRI** | triangle, 3 legs of 2 s, brake after each | 11 s |
| 8 | **PENTA** | pentagon, 5 legs of 1.5 s | 15 s |
| 9 | **STAR** | five-point star (legs turn 144°) | 15 s |
| 10 | **NOSESQ** | square nose first: forward, brake, turn right 90°, four times | 20.5 s |
| 3 | **SPIN** | slow yaw right for 6 s | 7.5 s |
| 4 | **CIRCLE** | forward + yaw right for 8 s, brake | 10 s |
| 5 | **EIGHT** | circle right, then circle left, brake | 18 s |

**Training**

| # | Name | What it does | Time |
|---|---|---|---|
| 11 | **SLALOM** | forward with a smooth left/right roll, 3 swings | 8 s |
| 12 | **ZIGZAG** | forward, roll switches hard left/right every 1.2 s | 8 s |
| 13 | **PENDUL** | swings left/right in place, 4 times | 9.5 s |

**Fun**

| # | Name | What it does | Time |
|---|---|---|---|
| 18 | **WAVE** | 3 × quick roll left/right | 3.3 s |
| 19 | **YES** | nods 3 × (pitch) | 3.3 s |
| 20 | **NO** | shakes its head 3 × (yaw) | 3.3 s |

**Macro**

| # | Name | What it does | Time |
|---|---|---|---|
| 6 | **MACRO** | replays up to 20 s of your own sticks | as recorded |
| 21 | **MACRO-R** | the recording backwards with inverted sticks, so the quad roughly flies back; wind makes it inexact | as recorded |

Not included on purpose: flips and rolls (not possible in Angle, too risky automatically), anything with throttle (punch, climbs), cinematic moves (orbit, dronie, pan, spiral; maybe later).

In Angle mode the stick sets the tilt angle (size 20 % = a fifth of `angle_limit`), so wind moves the quad: the square will not be perfect. On the Argus with [Position Hold](15-radio.md#hold-button-se-argus-only) the sticks mean speed instead of tilt, which makes the shapes much cleaner.

Spin, circle and the 90° turns of NOSESQ depend on the yaw rate: change `YAW90` (NOSESQ) or the durations in the script if a turn is too short or too long. SWEEP and the fun moves are quick; start them with size 10–20.

### Install

1. Copy [`config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) to **`SCRIPTS/TELEMETRY/`** on the Pocket's SD card.
2. Copy the current models `model10.yml`–`model12.yml` from [`config/edgetx/MODELS/`](../config/edgetx/MODELS/) (they contain the mixes, switches and the telemetry screen).
3. On the radio: main screen → **TELE** (page key) shows the "Manoeuvres" screen. No error message = script loaded.

### Start from the radio

1. **Select:** on the Manoeuvres screen, **ENTER** moves between the three fields *group* (top left), *manoeuvre* (second line) and *size* (top right); scroll changes the selected one. Groups: TUNING, FIGURES, TRAINING, FUN, MACRO. Only while idle.
2. **Fly** in Angle to 3–5 m, hover, **centre roll, pitch and yaw** (throttle stays yours).
3. **SB down:** "start", the manoeuvre runs. Keep the throttle steady.
4. It ends by itself ("stop"), or flip **SB up**, or move a stick: you have the quad back at once.
5. To run it again: SB up, then down.

**Macro:** select MACRO, SB from up to **middle** = recording starts (beep), fly the move with roll, pitch and yaw, SB **up** = recording ends (up to 20 s). Then centre the sticks and **SB down** = replay. Throttle is not recorded; hold it as during the recording.

### Start from the PC page

The [ground station](30-ground-station.md) page has a **Manoeuvres** card: choose the manoeuvre and size, **Start**, **Stop**, **Record macro**, with progress and the SB state.

1. Radio: SYS → Hardware → **USB-VCP = LUA** (instead of Telemetry Mirror). The script then also sends the telemetry to the page, so all values stay live.
2. `python tools/live_telemetry.py --port COM5`, open http://localhost:8080. The footer shows "radio script (LUA)", the card shows "SB up".
3. Fly, hover, centre the sticks, **SB down**: the card shows **SB ready**, the radio says nothing and waits (while the PC is connected, SB down does not start by itself).
4. **Start** on the page. **Stop**: button, **Space** or **Esc** on the keyboard, SB up, or move a stick.

Extra rules for the PC link:

- No start without **SB down** and centred sticks; the radio refuses and beeps.
- The page sends a heartbeat every 0.2 s while it is open. If it stops for 0.5 s (browser closed, tool stopped, cable pulled), a run started from the PC ends.
- All radio-side limits stay: L15 with SB and the stick check.

### Tuning report from the blackbox

After a session with the tuning manoeuvres (paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) first):

```
python tools/tuning_report.py LOG00001.BBL
```

For every flight in the log it writes a folder `…-tuning/` with `report.md` and three plots:

| Part | What it shows | Best manoeuvres |
|---|---|---|
| Step response | rise time, overshoot, settling per axis (deconvolution of gyro against setpoint) | STEP, DOUBLET, 3-2-1-1, MULTISTEP, SNAP, CROSS |
| Frequency response | bandwidth (−3 dB) and phase delay, setpoint → gyro | SWEEP, YAWSWEEP, PRBS, 3-2-1-1 |
| Tracking | error and lag of gyro behind setpoint while manoeuvres run | all, RAMP and FFTEST in particular |
| Coupling | how much the other axes move while one is driven | CROSS |
| Noise | gyro spectrum in calm hover, filtered and unfiltered (GYRO_SCALED) | DRIFT, WINDROSE, any hover |
| Hints | rules of thumb (P, D, feedforward, filters, coupling); change one thing at a time | – |

![Example step response from the self-test](images/tuning-report-step.png)

![Example frequency response from the self-test](images/tuning-report-frequency.png)

*Example from the self-test ([`site-tools/tuning_report_test.py`](../site-tools/tuning_report_test.py)): a known system with 16 % overshoot is found again. DRIFT and WINDROSE are read from the GPS track on the map instead (wind).*

### Sounds and screen

| You hear | Meaning |
|---|---|
| "start" | manoeuvre runs |
| "stop" | manoeuvre finished, or stopped with SB / from the PC |
| low beep | refused: sticks not centred, SB not down, no recording yet, or aborted by a stick |
| short high beep | macro recording starts or ends |

The screen (TELE page) shows the group top left, size top right, the manoeuvre in the second line with its place in the group, a one-line description, then the state: elapsed time and commands while running, the last message while idle. **PC** in the top line means the PC page is connected; then SB down only arms, the start comes from the page.

| Without PC | With PC page (USB-VCP = LUA) |
|---|---|
| SB down starts the selected manoeuvre at once | SB down = ready; **Start** on the page |
| choose on the radio | choose on the radio or the page |
| SB up / stick = stop | SB up / stick / page **Stop** / Space / Esc = stop; page closed = stop after 0.5 s |

### Troubleshooting

| Problem | Fix |
|---|---|
| No Manoeuvres screen, or "Script error" | `mnvr.lua` exactly in `SCRIPTS/TELEMETRY/`; model from this repo (it has the telemetry screen); restart the radio |
| SB down does nothing | sticks not centred (low beep), PC connected (**PC** shown: start on the page), or a run already ended: SB up and down again |
| Manoeuvre stops at once | a stick is off-centre (more than 10 %): check the trims and stick calibration |
| Roll, pitch and yaw dead for up to 25 s after a manoeuvre, only throttle works | models before 2026-12-27 evening: L15 had a 25 s "duration", which in EdgeTX keeps the switch **on** for at least that time, and the mixes replaced the sticks. Copy the current models from `config/edgetx/MODELS/`; `site-tools/edgetx_models_test.py` checks this |
| Quad moves the wrong way | check the channel monitor: CH1/CH2/CH4 must move in the same direction as the sticks would |
| Turns too short or too long | change `YAW90` at the top of the script |
| Page shows "radio script not connected" | radio USB-VCP must be **LUA**, the Manoeuvres screen model must be active, tool started with the right port |
| In the simulator it flips or spins | set the simulator to Angle (self-level); leave CH6 unassigned |

### Simulator first

The `Sim` model has the same script and switches. In Liftoff, Velocidrone or similar: arm, take off, try each manoeuvre and every way to stop (SB up, stick, time). Only then on the Velox.

### How it works

```mermaid
flowchart LR
  S[mnvr.lua<br>telemetry script] -->|GV4 roll · GV5 pitch · GV6 yaw · GV7 active| L{L15<br>SB down · GV7 > 0<br>sticks centred}
  L -->|on| M[Mixes CH1 / CH2 / CH4<br>GV4-6 added to the sticks]
  L -->|off| P[pilot sticks]
  M --> E[ELRS] --> Q[Betaflight, Angle]
  P --> E
```

| Part | Content |
|---|---|
| Global variables | GV4 `Rol`, GV5 `Pit`, GV6 `Yaw` (percent stick), GV7 `Act` (1 = running) |
| L11–L13 | roll, pitch, yaw stick within ±10 % (chained) |
| L14 | GV7 > 0 and sticks centred |
| L15 | SB down and L14, **no duration** (an EdgeTX duration keeps a switch on for at least that long) |
| Mixes | CH1, CH2, CH4 each get an `ADD` line "Mnvr" with weight GV4/5/6, active on L15; the stick line stays |
| PC link | USB-VCP = LUA. Radio → PC 5×/s: `T,…` telemetry (20 sensors, empty = not discovered) `M,state,sel,size,elapsed,total,sb,msg` and `K,ail,ele,thr,rud,dial,sa,sb,sc,sd` (sticks in %, dial GV1 in %, switches −1/0/1). PC → radio: `H` heartbeat, `S,n,size` start, `R` record, `X` stop |

Everything is written by [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py); the script is plain Lua and can be read and changed in any editor.

### Ideas for later

- **Punch test** (1 s full throttle) for [flight math](24-flight-math.md): needs throttle, so only with explicit throttle limits and on the Argus.
- Manoeuvres driven by the [object detection](https://github.com/subraumkontinuum/fpv-drone-object-detection) on the PC (follow an object): the USB link and the heartbeat are already there; it would send stick commands instead of a manoeuvre number.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](31-scripted-manoeuvres.md)</sub>

---

## AI control: from copilot to a whoop that races by itself

The AI steers the quad itself, in the page's built-in simulator, in Liftoff (virtual joystick) or on the real quad (through the radio). There are three kinds of it:

| AI | How it works | Where |
|---|---|---|
| **Copilot** (rules) | finds a gate, a colour or a marked object in the picture and flies at it; [practises](30-ground-station.md#the-ai-practises) in the simulator | everywhere |
| **Trained network** | learned to fly from a teacher, sees only the gate colour ([how](#the-network-for-the-built-in-simulator)) | simulators only |
| **LLM agent** | gives orders (follow this, fly that manoeuvre, stop), never touches the sticks ([how](#stage-6-an-llm-on-top)) | through the page |

![Flight paths of the trained network on the five courses and what it sees](images/ai-network-flights.png)

**Goal:** the Meteor75 flies laps through gates on its own, the pilot can take over at any moment. The inspiration is **[Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha)**, an AI whoop that races a human. Its network sees only a **64 × 48 gate mask** and the number of the next gate, was trained by reinforcement learning in its own simulator and reacts within a few milliseconds.

| Stage | What | Status |
|---|---|---|
| 1 | **Copilot, dry run:** colour marker, gate corners or a marked object (an RC car) followed in the FPV video, steering shown | done ([ground station](30-ground-station.md#ai-control)) |
| 2 | **Liftoff:** the copilot steers for real, through a virtual joystick | running on Windows (bridge, telemetry, picture); gate flying rebuilt 2026-12-29 and flown in the bench, in Liftoff next ([test plan](#test-plan-in-a-simulator)) |
| 3 | **Real quad:** steering through the Pocket: `A` lines to `mnvr.lua`, added through the same L15 gate as the manoeuvres, ≈ 15 Hz | built and tested in the Lua harness; flying needs the COM port fixed |
| 4 | Faster link: own ELRS TX module on the PC, Pocket as safety switch | later |
| 5 | **Trained network** on gate masks | a first one flies all five courses of the built-in simulator; longer training on the homelab next |
| 6 | **LLM on top:** missions by voice or chat, targets picked from the picture, a talking copilot, flight analysis | control API and MCP server built ([below](#stage-6-an-llm-on-top)) |

### Safety rules (all stages)

- The copilot only **adds** to the pilot's sticks, at most **30 %**, and only while **SB is down**.
- **Throttle is the pilot's** on a real quad (stages 1–3). In the **simulator** the AI may fly the throttle too (tick box, vJoy bridge only); moving the throttle stick or SB up takes it back. The policy can learn throttle (`--axes 4`); on a real quad only for stage 4+.
- Silence for 0.3 s = no steering. An axis the pilot moves more than 25 % is the pilot's alone until it is back in the middle for 0.5 s.
- Indoors with the 28 g whoop first; never with the 5" quads.

### Stage 2: Liftoff with the vJoy bridge

```
Pocket (USB joystick) ──► live_telemetry.py --vjoy ──► vJoy (virtual joystick) ──► Liftoff
                                    ▲                                               │
       AI copilot in the page ──────┘ POST /ai           game window as video ◄────┘
```

Shortcut: [`Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1) in `tools/` does steps 2 and the Liftoff telemetry file, checks for vJoy and writes a start script with a desktop shortcut. Then only steps 1, 3, 5 and 6 are left.

1. **vJoy** driver for Windows (e.g. from github.com/BrunnerInnovation/vJoy), then *Configure vJoy*: device 1, 8 axes, 32 buttons.
2. `pip install pygame pyvjoy`
3. Mapping check: `python tools/live_telemetry.py --vjoy-show`. It picks the radio among other game controllers (a wheel's gear shifter, a gamepad); if it takes the wrong one or keeps waiting, it lists the joysticks it sees: name the radio with `--vjoy-input Pocket` (part of its name). Move each stick: by default CH1–CH4 are axes 0–3 and SB (CH6) is axis 5. Different? `--vjoy-map "rud=3,ele=1,sb=5"`. Forward on the right stick should make the pitch axis go **plus**, else add `--vjoy-invert ele`.
4. `python tools/live_telemetry.py --liftoff --vjoy` and open http://localhost:8080.
5. Liftoff: controller **vJoy Device**, calibrate and assign the axes like the Pocket before. The bridge must be running while you calibrate (vJoy only moves when it writes). Liftoff says *0 of 4 stick axes detected*? Look at the tool's window for a vJoy message, and try `python tools/live_telemetry.py --vjoy-test`: it moves the vJoy axes by themselves, without the radio, which Liftoff and *vJoy Monitor* must see.
6. Page: **Game window** → Liftoff, **Find gate**, **Start**, tick **Steer for real** (and **Throttle too**), **SB down**. The list in the panel shows what is still missing ([how](30-ground-station.md#ai-control)).

Tested here without Windows: mixing logic and the hardware loop with stand-ins for the Pocket and vJoy ([`site-tools/ai_bridge_test.py`](../site-tools/ai_bridge_test.py)): SB up, stale data, the 30 % cap, the pilot override and pass-through of throttle and buttons.

### Manoeuvres, macros and the copilot in Liftoff

- **Copilot:** page → `live_telemetry.py` → vJoy, added to the Pocket's sticks (roll, pitch, yaw; throttle stays yours). Fly the sim quad in **Angle** mode: the copilot gives tilt commands; in Acro the same stick is a rotation rate and the quad keeps rolling.
- **AI throttle (simulator only):** tick **AI throttle too (simulator)** next to *steer for real*. The AI then flies the throttle as well: it holds the height it had when it took over, moves that height with the target (target above the middle of the picture: climb) and learns the hover throttle; a policy trained with `--axes 4` gives the throttle itself. Take it back by **moving the throttle stick** (it stays yours until SB goes up) or **flipping SB up**. It only goes to the vJoy bridge, never to the radio: on a real quad the throttle stays the pilot's (stage 4 at the earliest).
- **Manoeuvres and macros** run in `mnvr.lua` on the radio and reach Liftoff through the USB joystick and the bridge. With the Pocket as joystick the PC cannot reach the script, so start them **on the radio** (manoeuvre screen, SB down); the page's Start button says so.
- **Macro replay** adds the recorded sticks after the radio's inputs, so the recording takes the stick travel of the taming dial (GV2) into account: what you flew is what replays (fixed 2026-12-28; before, roll and pitch replayed 1/GV2 times stronger, e.g. 1.7× at 60 % travel). Throttle is never replayed: hold it as during the recording.

### Delays in the chain

**Measured on the real chain (2026-12-29):** camera to browser **59 ms** (median; 47 to 78 ms, screen lag included). That lies inside the 33 to 133 ms the small whoop simulator trains with.

| Step | How often | Delay |
|---|---|---|
| Game picture → page (window capture) | game frame rate (60/s) | ≈ 1 frame |
| AI looks at the picture | on every new video frame, up to ≈ 30/s; 15/s when the page is hidden behind the game | ≈ 1 frame + ≈ 3 to 5 ms of work |
| AI → `live_telemetry.py` → vJoy | each result over one open connection; the bridge writes vJoy 250 times a second | < 5 ms |
| Liftoff telemetry → page | **fast lane** `/stream`: every new value, up to 60/s (was 5/s); attitude, sticks, flight line over the video and the HUD follow it | ≈ 1 screen frame |
| Cards, charts, map, recording | 5/s | (on purpose: steady charts and recordings) |

The page shows both rates in the AI panel under *What the AI sees* (*looks/s* and *telemetry …/s*). Checked in [`site-tools/api_test.py`](../site-tools/api_test.py) with 100 packets a second: 59 values/s in the page, the copilot at the video's frame rate.

### Test plan in a simulator

Before anything flies for real, each stage is tested in a simulator with gates. The picture comes from the game window (**Video → Screen or window (simulator)**), the copilot steers through the vJoy bridge.

**Which simulator**

| Simulator | Why | Link to the ground station |
|---|---|---|
| **Built-in** (button **Play**) | nothing to install, five courses, lap times of you and the AI, ghost ([how](30-ground-station.md#built-in-simulator)) | everything inside the page |
| **Liftoff** (5") | already set up; race tracks with gates, track editor | telemetry over UDP (`--liftoff`), window capture, vJoy |
| **Liftoff: Micro Drones** | indoor rooms and a whoop like the Meteor75, track editor | window capture, vJoy; UDP telemetry not checked yet |
| **VelociDrone** | many gate tracks; the simulator of the tAInyPilot videos | window capture, vJoy |

**Track for the AI.** In the track editor: square gates in **one strong colour** that is nowhere else in the picture (orange or pink), a plain dark or grey floor, good light. Three layouts, the same as in the mini simulator: **straight** (4 gates in a line, 3–4 m apart), **slalom** (offset left and right) and **oval**. Save them as *ai-straight*, *ai-slalom* and *ai-oval* so every test runs on the same track.

**Game settings.** Windowed or borderless (fullscreen often captures black), the window not minimised, camera angle and FOV of the sim quad written into the page profile (**camera tilt**, **FOV**), angle mode on the sim quad, as on the copilot's real quads.

**Tests, in this order.** Each one with **Record** on in the page, so the session can be replayed and compared.

| # | Test | How | Passed when |
|---|---|---|---|
| T1 | Picture | Video → window → Liftoff, flight line and HUD over the game | picture at ≥ 30 fps, horizon line sits on the game horizon |
| T2 | Seeing | **Fly through gates**, **Find gate**, steering **off**, fly *ai-straight* by hand | brackets sit on the gate in ≥ 90 % of the time it is in view, nothing else magenta in *What the AI sees* |
| T3 | Bridge | `--vjoy-show`, then Liftoff on vJoy, fly a lap by hand through the bridge | sticks feel the same as without the bridge, SB passes through |
| T4 | Steering along (without *Throttle too*) | Steering **on**, max 15 %, SB down, slow straight passes | copilot corrects towards the gate centre; any stick of yours takes over at once; SB up = off |
| T5 | All sticks | **Throttle too**, 12 km/h, max 30 %, *ai-straight*, then *ai-slalom* | more gates per lap than by hand at the same throttle, no pulls into the floor or walls |
| T6 | Trained network | mode **Trained network flies through gates**, steering off first, then on with **Throttle too** | steering in the bars matches the way to the next gate; then gates passed without touching one |
| T7 | LLM | Hermes with the MCP server: "follow the orange gate", "stop" | mode and target change within a second; it never gets steering for real |

When T4 and T5 pass in Liftoff: the same with the Meteor75 indoors (stage 3), steering at 15 % first, one gate, nothing breakable around.

### Stage 3: the real quad through the radio

With the radio on USB (USB-VCP = LUA) and **steer for real** ticked, the page (Web Serial) or `live_telemetry.py` (`POST /ai`) sends `A,<roll>,<pitch>,<yaw>` lines (% stick) about 15 times a second. [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) writes them into GV4–GV6 like a manoeuvre, so the model's mixes add them through the same gate L15: **SB down, sticks centred**. On the radio: at most 30 %, nothing with SB up, zero after 0.3 s without a line, a running manoeuvre has priority, the screen shows AI COPILOT. Tested in the Lua harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua), part 10).

### Stage 5: mini simulator and training

Folder [`ai/`](../ai/README.md):

| File | What |
|---|---|
| `whoopsim/dynamics.py` | whoop in Angle mode: stick → tilt (time constant), thrust, drag, yaw rate; Meteor75 values, randomised per flight (mass, thrust, drag, angle limit, response) |
| `whoopsim/gates.py` | square gates and tube cubes; tracks: straight, slalom, oval, figure 8, cube loop, random |
| `whoopsim/camera.py` | renders only the **gate mask, 64 × 48**: fisheye or game lens, random camera tilt and field of view, missing pieces, specks, lost frames |
| `whoopsim/env.py` | Gymnasium environment: input the last 3 masks + previous sticks + next gate; output sticks; 30 per second with 33–133 ms delay; reward = progress + 10 per gate − 10 per crash |
| `train.py` | PPO (stable-baselines3), many simulators in parallel, keeps the best model by gates passed |
| `evaluate.py` | flies every track type, table + picture (flight paths from above, what the network sees) |
| `export_onnx.py` | network → `policy.onnx` for the browser (onnxruntime-web) or any PC |

Checked here: the environment passes Gymnasium's checks, ≈ 500 steps per second per CPU core, a 30,000-step training run, evaluation and ONNX export (ONNX gives the same sticks as the trained model, difference < 1e-7). The simple rule "steer towards the gate pixels" passes some gates on straight tracks and the cube, hardly any on slalom and oval: that is what the network has to beat.

![Baseline: flight paths from above and the gate masks](images/ai-baseline-eval.png)

#### The network for the built-in simulator

[`ai/gamesim.py`](../ai/gamesim.py) is the page's built-in simulator once more, for training: same courses, gates, flight model, camera and 30 % limit, but hundreds of quads at the same time on the graphics card. A test compares the two on every push (8 s of flight, at most 5 cm apart). [`ai/learn.py`](../ai/learn.py) trains in two steps:

1. **Copying:** a teacher that knows where every gate is flies along; the network sees only the gate mask and learns to do the same. The network soon flies itself and the teacher corrects it, so it also learns to get out of its own mistakes.
2. **On its own (PPO):** points for progress and gates, minus points for touching something. Now it may become faster than the teacher.

| The network gets | |
|---|---|
| picture | the last three gate masks, 64 × 48 |
| next gate | its number (modulo 8), counted in the page: a gate gets big and is gone = flown through |
| telemetry | pitch, roll, climb, speed ahead and sideways, height |
| its last sticks | |

It gives roll, pitch, throttle and yaw. Half of the training flights are on changed courses (mirrored, stretched, gates moved and turned), with other weights, thrust, delay and camera angle, and in a third of them the gate number is wrong or missing, so a miscount does not throw it off. There are also things of the gate colour that are no gates. The first network had never seen any: on the race track it left the course after gate 5 and flew to the red barn.

**Acro** has its own network (`policy-acro.onnx`): the same input, but its sticks are turn rates and nothing levels by itself. It started with the eyes of the Angle network and copied a teacher that turns to the tilt it wants, 2 million steps in an hour and a quarter on two CPU cores. The first version was faster (oval 24.2 s), but touched gates in the slalom; the one in the page had a calmer teacher at the end: all five courses without touching a gate, oval 28.7 s. On changed courses with crooked starts it loses 1.6 % of the gates, the faster one lost 5 to 6 %. The training now counts such hard flights when it picks the best network.

#### The network for the cube

[`ai/cubesim.py`](../ai/cubesim.py) is the [cube](30-ground-station.md#the-cube) for training. The task is different: thin pipes instead of frames, only 23 cm of room on each side of the whoop, and turns so tight that the cube is out of the picture for half of every loop.

- **It sees** the pipes as a mask, 64 × 48 as before. The page and the training simulator draw the same picture; compared pose by pose, more than 90 % of the points match within one point.
- **Pace notes** instead of a gate number, like a rally driver gets them: does the next side lead in or out, how far is there still to turn, what comes after it, how long ago was the last side. The simulator tells it when a side was passed. On the real whoop this has to come from the picture and the gyro: still to build.
- **The teacher** flies a line through the cube, leans into the curve a little early and keeps the nose turned inwards, so the cube comes back into view sooner.
- **Result** after about 2 million steps (an hour on two CPU cores): 26 laps of *spin* in a row in 45 s, *weave* and *clover* clean as well. On hard flights (crooked starts close to a pipe, other weights and delays) it still loses 5 % of the sides.
- **Faster:** the teacher can do *spin* in 1.5 s, trying on its own (PPO) may do better. That is a job for the GPU.
- `./homelab.sh --world cube` trains it, result `runs/cube/policy-cube.onnx`.

#### Building the real cube

| Part | What |
|---|---|
| 12 pipes | light PVC or carbon tube, cut so that the pipe centres end up **61 cm** apart (61 cm minus what the joint adds, measure one joint first) |
| 8 joints | printed; Saqoosha offers his for free on the tAInyPilot Discord |
| Stand | lower bars **57 cm** above the floor: four legs, or hung from the ceiling |
| Colour | one strong colour that is nowhere else in the room, pink works well. The network here was trained on coloured pipes and joints, so tape or paint the pipes too |

Then in this order: fly the simulator level by hand, fly the real cube by hand, compare the lap times, tune the simulator until they match, train again, and only then let the AI steer. The way out of trouble stays the same: SB up or any stick.

#### Training on the homelab

1. **Container** on `pve` (Proxmox): Ubuntu 24.04, 8 cores, 16 GB RAM, 30 GB disk, e.g. CT 106 `whoop-ai`.
2. **GPU into the container:** copy the NVIDIA lines (`lxc.cgroup2.devices.allow`, `lxc.mount.entry` for `/dev/nvidia*`) from the Strata container's config (`/etc/pve/lxc/103.conf`) into `/etc/pve/lxc/106.conf`, start the container, install the same NVIDIA driver **without kernel module** (`./NVIDIA-Linux-x86_64-<version>.run --no-kernel-module`), check with `nvidia-smi`.
3. **Start** (in `tmux`, so it goes on when you close the window):
   ```bash
   apt install -y git python3-venv tmux
   git clone https://github.com/subraumkontinuum/fpv-5inch-build && cd fpv-5inch-build/ai
   tmux new -s ai ./homelab.sh
   ```
   The script installs what it needs, says which GPU it found and how much memory is free, trains, measures and exports. Every five minutes a line with gates, crashes and speed on all five courses; `*` = best so far, saved at once. Stop with Ctrl+C whenever you like: the same command continues.
4. **Try it:** `runs/game/policy.onnx` is there after the first line already. In the page: **Play**, AI pilot **trained network**, **Load policy.onnx** in the AI panel, key B.
   For Acro: `./homelab.sh --mode acro`, the result is `runs/acro/policy-acro.onnx`.
5. **Keep it:** copy it to `ai/models/policy.onnx` and push. Then the website, the Python tool and the ZIP bring it along and the page loads it by itself.

Strata (CT 103) uses both GPUs. If less than 4 GB are free the script says so: stop Strata while training, or `./homelab.sh --envs 256`. How fast it is on the RTX 2000 Ada is not measured yet; the script shows it.

**The network that comes with the page** was trained on two CPU cores: about 0.9 million steps of copying, half an hour. It flies all five courses in the page without touching a gate, at about 17 km/h. Step 2 (on its own) was only tried for ten minutes there: it stayed clean, but got hardly faster. Whether it clearly beats the teacher is what the homelab run has to show; the 30 % stick limit caps the speed at roughly 20 km/h anyway. If it unlearns something, the script goes back to the best network by itself.

**The whoop network** (`train.py`, the table above) is the second track: small gates, fisheye, for the Meteor75 later. `python train.py --envs 16 --steps 20e6 --device cuda`, `python evaluate.py runs/gates/best.zip`, `python export_onnx.py runs/gates/best.zip`. The page recognises which of the two networks it gets.

**In the page:** AI pilot **trained network**. The page builds the 64 × 48 mask from the gate colour (*What the AI sees* shows it), runs the network about 30 times a second (onnxruntime-web, loaded once from the internet) and steers through the same paths and limits as the copilot. The network for the built-in simulator flies with all sticks, so the page lets it steer only in simulators (built-in, Liftoff), never a real quad. *Gates per lap* tells the counter when a lap starts again; the built-in simulator sets it by itself.

### Lessons learned

| What went wrong | Why | What helped |
|---|---|---|
| The network left the race track after gate 5 | the red barn counts as gate colour, and in training everything of that colour was a gate | things of the gate colour that are no gates, in every training |
| The AI tumbled in Acro | it gave tilt commands, Acro expects turn rates | the rules pilot turns to the tilt it wants; an own network for Acro |
| The best Acro network of the training touched gates in the page | it was picked on five clean courses, where the fastest wins | a calmer teacher at the end, and hard flights (changed courses, crooked starts) count when picking |
| The network flew worse on a slow computer | pictures came further apart than in training | fixed step of 1/30 s: a slow machine flies slower, not worse |
| Learning alone (PPO) suddenly lost the race track | steps too big | smaller steps, and back to the best network when it stays worse |
| Practising crept forward in tiny steps | the first good direction was tiny and was repeated as it was | when a direction works again, the next step is bigger |
| The cube network touched pipes in the page, never in training | the page told it its last stick command one step late (33 ms, 8 cm of flight), and its looks came 25 to 40 ms apart instead of 33 | logged what it sees in the page, compared it number by number with the training, fixed both: 26 clean laps |
| A crash was followed by the next one | the restart was below the gate, taking off hit its lower edge | restart behind the gate |

- **Copying a teacher is cheap:** half an hour on two CPU cores was enough for all five courses. Learning alone brought hardly anything in ten minutes; whether it does on a GPU is open.
- **The limits set the speed:** in Angle 30 % stick means about 16° of tilt, so about 20 km/h is the end. In Acro the rules pilot may lean up to 28°, that is why it gets faster there (oval 20.8 s against 29.4 s).
- **Good numbers in training prove little.** Every network has to fly in the page before it is kept. For that the training simulator must be the same as the page: a test compares both flight models, Angle and Acro.
- **Practising depends on luck:** the oval ended between 20.8 and 38 s after five to seven tries. Let it run longer, or start again with *Forget all of it*.
- **Still only a simulator:** no wind, propwash, video noise or battery sag. Nothing of this has flown in Liftoff or on a real quad yet.

### Stage 6: an LLM on top

A language model answers in seconds, flying needs milliseconds. So the LLM sits **above** the copilot and never at the sticks: it decides *what* to do, the copilot and the trained network decide *how*.

| Use | What the LLM does | Through |
|---|---|---|
| Missions by voice or chat | "follow the red car", "three laps through the gate", "a SQUARE at 20 %" → picks the copilot mode, the target or the manoeuvre | copilot settings, manoeuvre commands |
| Targets from the picture | a vision model describes the FPV picture ("red car bottom left") and sets the box for object mode, no marking by hand | object mode (`trackStart`) |
| Talking copilot | reads the telemetry and says what matters: "battery drops faster than last flight", "wind from the left, you drift" | live data, voice |
| After the flight | explains a session or a blackbox log in plain words, with tuning suggestions | sessions, blackbox tab, `tuning_report.py` |

**Rules stay the same:** the LLM never sets sticks itself. Everything goes through the existing paths: SB switch, at most 30 % added, the pilot overrides at any time, throttle stays with the pilot.

**Homelab:** Strata (CT 103) offers an OpenAI-compatible endpoint, and Hermes Agent can call tools. The ground station has a **control API** for it:

| Call | What |
|---|---|
| `GET /api/state` | telemetry, copilot state, session summary |
| `POST /api/copilot` | mode (marker, gate, object), target box, start / stop |
| `POST /api/manoeuvre` | start / stop a manoeuvre (as today's `/cmd`) |
| `GET /api/session` | the recorded session for analysis |

Endpoints in `live_telemetry.py`; the page applies copilot commands within 0.2 s and reports back. There is no call for the sticks, and "steer for real" stays the pilot's tick box (and SB on the radio).

**MCP server** [`tools/mcp_server.py`](../tools/mcp_server.py) with the tools `get_state`, `set_copilot`, `start_manoeuvre`, `stop_manoeuvre`, `get_session`:

```bash
pip install mcp
python tools/live_telemetry.py --port COM5 --bind 0.0.0.0        # page + API, reachable in the LAN
FPV_GS_URL=http://<pc>:8080 python tools/mcp_server.py --http 8765  # for Hermes Agent on the homelab
```

Tested ([`site-tools/api_test.py`](../site-tools/api_test.py)): state, session, refused bad commands, the five MCP tools and none for the sticks, and an MCP `set_copilot(box=…, action='start')` that makes the page follow a toy car while steering for real stays off.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](34-ai-pilot.md)</sub>

---

## Velox flight log 2026-12-27: first hover test

First hover test of the Velox after the radio refresh and the three CLI blocks (base, unlock, blackbox test). One battery, three hovers in angle mode, about 8.5 minutes in the air. Blackbox at 1/2 rate (≈3.9 kHz), `debug_mode = GYRO_SCALED`. The charts come from logs 12 and 46–48 of that day.

### Result in short

| Topic | Finding | Action |
|---|---|---|
| Stability | calm hover, no oscillation, filtered gyro noise very low | nothing |
| Hover throttle | ≈ 18 % at the flight controller (stick ≈ 36 % with the dial fully left), motors ≈ 23 % – lots of reserve | fine for a 6S 5"; dial can go further right later |
| Centre of gravity | front motors work ≈ 20 % harder than rear, pitch I-term sits at −35 all the time | move the battery ≈ 1 cm back |
| Battery | 4.07 → 3.60 V per cell under load after 8.5 min hover | land at 3.5 V/cell under load; radio now warns at 3.6 V |
| Current sensor | log shows only 343 mAh for the whole pack, ≈ 2.5 A in hover (real: 6–10 A) | charger put back 734 mAh → `ibata_scale = 200 × 343 ÷ 734 ≈ 94` (was 200); check with the next pack |
| First take-off try | props were mounted on the wrong motors: no lift, roll I-term wound up to −280, right motors ran away | fixed on site; check prop direction before every first flight |
| "Motors did not start" | every time it armed (31 short arms), all four motors ran at idle | refused arms leave no log; read the arming warning in the OSD or Betaflight |

### Battery, current and throttle

![Voltage per cell, current and throttle over the whole pack](images/logs/velox-2026-12-27-1-battery.png)

The voltage falls evenly from 4.07 to 3.60 V per cell under hover load. The short dips are throttle punches. Before this change the radio only spoke below 21.0 V (3.5 V/cell) for 2 s, which the hover never reached. It now has two stages (see [EdgeTX README](../config/edgetx/README.md)):

- **21.6 V (3.6 V/cell) for 3 s:** "Battery low" and the voltage every 15 s, "BATTERY LOW" on the manoeuvre screen – start heading home.
- **21.0 V (3.5 V/cell) for 2 s:** "Please land", the voltage and vibration every 10 s, flashing "PLEASE LAND" on the screen – land now.

The current trace is far too low. The charger put **734 mAh** back in, the log counted 343 mAh, so the sensor read about half: `ibata_scale` goes from 200 to 200 × 343 ÷ 734 ≈ **94**. That means about 5 A average in hover and roughly 60 % of the pack used in 8.5 minutes, although the voltage already said 3.6 V per cell.

### Motor balance

![Motor output over time and median per motor in hover](images/logs/velox-2026-12-27-2-motors.png)

M2 and M4 (front) sit at 25.5 %, M1 and M3 (rear) at 22 and 19 %. The quad is nose-heavy, and the pitch I-term holds it level the whole time. Moving the battery back takes that load off the I-term, so the quad will feel the same in both pitch directions.

### Gyro noise

![Gyro noise spectrum, unfiltered and filtered, per axis](images/logs/velox-2026-12-27-3-noise.png)

The grey line is the raw gyro and the blue line is what the PID loop sees. The motor peak sits at about 165 Hz in hover, with a frame/prop hump around 500 Hz. After the filters almost nothing is left, so the filters are, if anything, a bit stronger than needed. Leave them for now. Once the quad flies in acro, the gyro filter slider can go up one step for less delay.

### Stick input against response

![Setpoint versus gyro for roll and pitch](images/logs/velox-2026-12-27-4-tracking.png)

The quad follows the small hover corrections closely with a few milliseconds of lag. The step response below comes from [tuning_report.py](../tools/tuning_report.py): roll rises in 30 ms with 16 % overshoot, pitch in 35 ms with 17 %. Both are healthy for a stock tune. The yaw value is not meaningful because there was almost no yaw input in a hover. Better numbers need the scripted [tuning manoeuvres](31-scripted-manoeuvres.md) in angle mode.

![Step response roll, pitch, yaw](images/logs/velox-2026-12-27-step.png)

### First take-off try

![Motors and roll I-term during the first take-off attempt](images/logs/velox-2026-12-27-5-first-takeoff.png)

The props were mounted on the wrong motors for this first try, so the quad could not lift off. The motors pushed against each other, the quad sat still (roll gyro ≈ 0), and the PID loop kept trying to correct: the roll I-term grew in a straight line to −280, the right motors climbed to 70 % and the left ones dropped to 10 %. It was disarmed in time, the props were swapped, and every flight after that was normal.

This is what swapped props look like in a log: throttle up, no movement on the gyro, motors drifting far apart, I-term in a straight line. Check the prop direction against the motor direction before every first flight ([pre-flight checklist](19-preflight-checklist.md)).

### Next

- [x] Current sensor: 734 mAh recharged, `set ibata_scale = 94`, saved and checked with `get ibata_scale` (verify: next log mAh ≈ next charger mAh)
- [ ] Battery ≈ 1 cm back, then check motor balance in the next log
- [ ] Tuning manoeuvres from the radio (TUNING group) for a real step response


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](32-velox-flight-log-2026-12-27.md)</sub>

---

## Why these parts

The Velox parts list says *what* is in the self-built quad. This page explains *why*, with the numbers behind each choice. Use it to check your own build.

### The core idea: voltage, KV and prop belong together

A motor's **KV** is its speed per volt without load. Multiply it with the battery voltage and you get the no-load speed:

| | Voltage | × KV 1950 | No-load speed |
|---|---|---|---|
| 6S full | 25.2 V | × 1950 | ≈ 49,100 rpm |
| 6S nominal | 22.2 V | × 1950 | ≈ 43,300 rpm |
| 6S empty (3.5 V/cell) | 21.0 V | × 1950 | ≈ 41,000 rpm |

Under load a 5" prop reaches roughly 75–85 % of that. The rule of thumb for 5" freestyle:

| Battery | Typical KV | Why |
|---|---|---|
| 4S | 2300–2700 KV | lower voltage, more KV needed for the same speed |
| 6S | 1700–1950 KV | same speed with less current |

**Why 6S instead of 4S:** power is voltage × current. 6S delivers the same power with about two thirds of the current. Less current means less heat in the ESC and wires and less voltage sag. That is why 6S feels more punchy and consistent through the pack.

**Why 1950 KV (and not 1750):** 1950 KV is the aggressive end for 6S, good for punch and freestyle. The Manta5 SE V2 DC (AE2505 1750 KV) sits at the calm end, with about 10 % less top speed and smoother throttle. That makes it the better trainer.

### Prop: Gemfan Hurricane 51466

The name encodes the size: **5.1" diameter, 4.66" pitch, 3 blades**.

- **Diameter** is limited by the frame: 5" frames take up to about 5.1".
- **Pitch** is how far the prop would move per turn in a solid medium. More pitch means more top speed and more current.
- **3 blades** give more grip and smoother handling than 2 blades. 3-blade is the standard for freestyle.

A higher-pitch prop on 1950 KV / 6S quickly draws too much current. 4.3–4.7" pitch is the safe range.

### Motor: T-Motor F60 Pro IV, 2207.5

The stator size **2207.5** means 22 mm diameter, 7.5 mm height. That is the common size for 5" freestyle: big enough for 6S, light enough for agility. The 14 poles are set in Betaflight (`motor_poles = 14`) so the RPM filter calculates the correct speed.

### ESC: T-Motor Velox V70A 8S 4in1

| Check | Value | Verdict |
|---|---|---|
| Voltage rating | 8S (33.6 V) | 6S (25.2 V) has margin for spikes |
| Current per motor | 70 A continuous | a 2207 on 6S peaks at roughly 40–50 A per motor; plenty of headroom |
| Protocol | DShot600, bidirectional DShot | needed for the RPM filter |
| Low-ESR capacitor | at the XT60 | absorbs voltage spikes from motor braking; essential on 6S |

Headroom in the ESC is the cheapest insurance. A burned ESC usually takes the FC with it.

### Flight controller: T-Motor Velox F7 SE

| Feature | Why it matters here |
|---|---|
| STM32F722 (F7) | fast enough for the 8 kHz PID loop with filters and many UARTs |
| ICM-42688-P gyro | low noise, the current standard |
| DPS310 barometer | needed for Altitude Hold and Position Hold (Betaflight 2025.12+) |
| 6 UARTs | receiver, GPS, VTX (SmartAudio) and spares |
| I2C pads | compass of the GPS module |
| Same stack as the ESC | plug-in cable, matching mounting |

### Battery: CNHL Black Series 1300 mAh 6S

**Why 1300 mAh:** it is the usual compromise for 5" on 6S. Bigger packs (1500+) give more time but make the quad heavier and slower to react.

**Discharge rate (C):** the pack can deliver *capacity × C* continuously. Check the label of your pack. Example: 1300 mAh × 100 C = 130 A. Four motors at full throttle draw roughly 100–150 A for short bursts, so a 5" 6S pack should be rated 100 C or more.

**Flight time:** about 12 minutes of pure hover (measured), 9.5 with some cruising, or 4 minutes of freestyle with a full pack. The calculation is in [Flight math](24-flight-math.md).

> **Note on current readings.** The first logs showed only about 2.3 A in hover and 246 mAh for a whole flight, not plausible for a pack that dropped to 3.2 V per cell. The sensor ran on the default scale (`ibata_scale = 200`). It was calibrated on 2026-12-27 with the charger: 734 mAh recharged against 343 logged gave `ibata_scale = 94`. Real hover current: ≈ 5.2 A ([flight math](24-flight-math.md#5-hover-current-and-power)).

### Radio link: ExpressLRS 2.4 GHz at 250 Hz

| Choice | Why |
|---|---|
| ELRS instead of FrSky/Crossfire | open source, cheap, very low latency, long range |
| 2.4 GHz | small antennas; legal in the EU with LBT firmware |
| 250 Hz packet rate | good balance: a new stick update every 4 ms, still strong range. 500 Hz is lower latency but shorter range |

### Video: analog 5.8 GHz

| Choice | Why |
|---|---|
| Analog instead of digital (DJI, Walksnail, HDZero) | cheap, near-zero latency, works with the Skydroid UVC receiver and the Meta Quest plan |
| TBS Unify Pro32 | reliable VTX with SmartAudio, power up to 1 W (in Germany only 25 mW allowed) |
| RHCP antenna | circular polarisation handles reflections better than linear; the receiver must use the same polarisation |
| HGLRC L2 camera | small analog camera with good low-light behaviour |

### GPS: HGLRC M100-5883

M10 chip (many satellite systems at once, faster fix) plus a QMC5883 compass. The compass is optional for GPS Rescue. Position Hold in Betaflight 2025.12+ works much better with a compass, because the quad knows where it is pointing even when hovering.

### Summary

| Choice | Short reason |
|---|---|
| 6S | same power with less current |
| 1950 KV | aggressive end of the 6S range |
| 5.1 × 4.66 × 3 prop | standard freestyle prop, current stays in range |
| 2207.5 motor | standard 5" size |
| 70 A ESC | large headroom |
| F7 FC with baro | fast loop, alt/pos hold ready |
| 1300 mAh 100 C+ | weight vs. flight time |
| ELRS 250 Hz | low latency, good range |
| analog video | cheapest, lowest latency, works with the phone and Quest |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](22-why-these-parts.md)</sub>

---

## Signal flow

How a stick movement becomes motor speed, and how the picture gets back to your eyes. Values come from the Velox's blackbox header and configuration; the Argus works the same way with its own parts.

### Overview

![All hardware and software, from the motors to the script and the screen](images/full-system.png)

*Everything in one picture: PC tools, the Pocket with EdgeTX and the [manoeuvre script](31-scripted-manoeuvres.md), the quad from receiver to motors, and the analog video path. Source: [`site-tools/diagrams/full_system.py`](../site-tools/diagrams/full_system.py).*

![System overview](images/system-overview.png)

*Coral = control, teal = video, purple = sensors and data, amber = power, gray = flight controller; dashed = telemetry and blackbox logs. Vector version: [system-overview.svg](images/system-overview.svg).*

The same flow with protocols:

```mermaid
flowchart LR
  subgraph Ground
    S[Sticks and switches] --> E[EdgeTX mixer<br/>Pocket]
    E --> TX[ELRS TX module<br/>2.4 GHz]
    VRX[Skydroid UVC<br/>5.8 GHz receiver] --> SCR[Phone / PC / Meta Quest]
  end
  subgraph Quad
    RX[RP3 receiver] -->|CRSF, UART| FC[Velox F7 SE<br/>Betaflight]
    GYRO[ICM-42688-P gyro<br/>8 kHz] --> FC
    BARO[DPS310 baro] -->|I2C| FC
    GPS[M100 GPS] -->|UART| FC
    MAG[QMC5883 compass] -->|I2C| FC
    FC -->|DShot600| ESC[V70A 4in1 ESC]
    ESC -->|bidirectional DShot: RPM| FC
    ESC --> M[4 × F60 Pro IV]
    CAM[L2 camera] -->|analog video| FC
    FC -->|video + OSD| VTX[Unify Pro32<br/>5.8 GHz]
    FC -->|SmartAudio| VTX
  end
  TX -.->|250 Hz, RC packets| RX
  RX -.->|telemetry: battery, GPS, LQ| TX
  VTX -.->|R4, 5769 MHz, 25 mW| VRX
```

### Control path, step by step

| # | Step | What happens | Time per step |
|---|---|---|---|
| 1 | Sticks | gimbals are read by the radio | about 1 ms |
| 2 | EdgeTX mixer | inputs (weight, expo), mixes, taming dial (GV1/GV2) applied | a few ms |
| 3 | ELRS link | one packet every 4 ms at 250 Hz | up to 4 ms |
| 4 | Receiver → FC | CRSF frame over UART at 420 kbaud | under 1 ms |
| 5 | RC smoothing | Betaflight smooths the 250 Hz steps for the 8 kHz loop | a few ms (cutoff ≈ 130 Hz) |
| 6 | Rates | stick position → desired rotation (Angle: desired tilt) | – |
| 7 | PID loop | compares desired vs. gyro, every 125 µs (8 kHz) | 0.125 ms |
| 8 | Mixer | turns roll/pitch/yaw/throttle into four motor values | – |
| 9 | DShot600 | digital command to the ESC | about 0.03 ms |
| 10 | ESC + motor | motor changes speed; mass of motor and prop dominates | 10–30 ms |

The electronics together take well under 10 ms. The **mechanical response of motor and prop** is the slowest part. That is why the PID tune and the filters matter more than the last millisecond of radio latency.

### Feedback loops inside the quad

| Loop | Source | Used for |
|---|---|---|
| Gyro → PID | ICM-42688-P, 8 kHz | stabilisation in every mode |
| Accelerometer | in the gyro chip | levelling in Angle mode |
| Bidirectional DShot → RPM filter | ESC reports motor RPM | removes motor noise from the gyro signal, exactly at the motor frequency |
| Dynamic notch | gyro spectrum, 100–600 Hz, 3 notches | removes frame resonances |
| Barometer | DPS310 | Altitude Hold |
| GPS + compass | M100-5883 | GPS Rescue, Position Hold, home arrow in the OSD |

### Telemetry back to the radio

ELRS sends data back between the RC packets: battery voltage, link quality (LQ), RSSI, GPS position and flight mode. The Pocket can speak warnings ("battery low", "telemetry lost") and stores the last GPS position. That position is how you find a crashed quad.

### Video path

| # | Step | Note |
|---|---|---|
| 1 | L2 camera | analog PAL/NTSC signal |
| 2 | FC OSD chip | overlays voltage, timer, satellites, warnings |
| 3 | Unify Pro32 VTX | transmits on R4 (5769 MHz), 25 mW |
| 4 | Skydroid UVC receiver | turns the analog signal into a USB webcam stream |
| 5 | Screen | phone, PC or Meta Quest (see [mixed reality](18-mixed-reality-quest.md)) |

Analog transmission itself has almost no delay. The USB digitising in the Skydroid adds at least one video frame (around 20–40 ms) plus the delay of the screen app. Goggles with a built-in analog receiver are faster.

### What to take from this

- **Taming on the radio (step 2)** changes the command before it leaves the radio. Betaflight never sees the full stick range. That is why both quads can share one radio with different dial ranges.
- **Rates and PIDs (steps 6–8)** live on the FC. They decide how the quad reacts.
- **Filters** protect the PID loop from noise. Without bidirectional DShot no RPM filter, and the motors get hot.
- **Failsafe**: if step 3 is lost, the FC triggers GPS Rescue after the failsafe delay.


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](23-signal-flow.md)</sub>

---

## Flight math

Flight time, top speed, thrust and power for this quad, calculated step by step. The weights are **measured**, hover speed comes from the blackbox logs of 2026-12-24 and 2026-12-27, hover current from a full pack on 2026-12-27 (charger mAh, calibrated current sensor). The rest are physics and rules of thumb. Every result is still an estimate.

Run the numbers for your own build with the calculator:

```bash
python tools/flight_calc.py --mass 676 --hover-rpm 9900
python tools/flight_calc.py --help
```

### Inputs

| Input | Value | Source |
|---|---|---|
| All-up weight (with battery) | **676 g** | **measured** on a scale |
| Without battery | **470 g** | **measured** 2026-12-27 |
| Battery | **206 g** | **measured** 2026-12-27 (470 + 206 = 676 g, matches the scale) |
| Battery | 6S, 1300 mAh, 100 C | parts list (check the label) |
| Motor | 1950 KV | parts list |
| Prop | 5.1" × 4.66" | parts list |
| Hover speed | **≈ 9,900 rpm** | **measured**: blackbox eRPM (9,800 on 2026-12-24, 9,840–9,950 on 2026-12-27) |
| Hover throttle | ≈ 17–18 % at the flight controller (stick ≈ 36 % with the dial fully left), motors ≈ 21–23 % | **measured** 2026-12-27 (`thr_mid = 19`, throttle limit off) |
| Hover current | **≈ 5.2 A** | **measured** 2026-12-27: 734 mAh recharged after 8.5 min hover |

### 1. Voltage and energy

| | Formula | Result |
|---|---|---|
| Nominal voltage | 6 × 3.7 V | 22.2 V |
| Full voltage | 6 × 4.2 V | 25.2 V |
| Energy | 1.3 Ah × 22.2 V | **28.9 Wh** (far below the 100 Wh limit for flights) |
| Max pack current | 1.3 Ah × 100 C | **130 A** |

### 2. Motor speed

**No load:** KV × voltage = 1950 × 25.2 V = **49,140 rpm**.

**Under load:** the prop slows the motor down. For a 5" prop on 6S that is about two thirds of no-load speed: 49,140 × 0.67 ≈ **33,000 rpm** at full throttle.

**Measured in hover:** Betaflight logs `eRPM / 100`. The motor has 14 poles = 7 pole pairs:

> rpm = eRPM × 100 / 7 = 690 × 100 / 7 ≈ **9,900 rpm**

Both hover logs agree: 9,800 rpm on 2026-12-24, 9,840–9,950 rpm in the three hovers of 2026-12-27. The speed depends only on the weight, not on the battery voltage.

**Motor output against voltage:** to keep these 9,900 rpm, the motors need more output as the pack sags. Output × voltage stays nearly the same:

| Hover (2026-12-27) | Pack voltage | Motor output | Output × voltage |
|---|---|---|---|
| 1st | 23.9 V | 21.5 % | 5.13 |
| 2nd | 23.0 V | 22.1 % | 5.08 |
| 3rd | 22.0 V | 23.0 % | 5.06 |

That is why the throttle stick has to creep up a little during a pack.

### 3. Thrust and thrust-to-weight

In hover the four motors carry the whole quad:

> hover thrust per motor = 676 g / 4 = **169 g**

Prop thrust grows with the **square** of the speed. So full throttle compared with hover:

> thrust-to-weight = (33,000 / 9,900)² ≈ **11 : 1**
>
> max thrust per motor ≈ 169 g × 11 ≈ **1.9 kg**

That is at the upper end of datasheet values for 2207 motors on 6S, so the loaded full-throttle speed is probably a bit below 33,000 rpm and the real ratio nearer 9–10 : 1. Note that the ratio does not depend on the weight: the hover speed was measured with the real weight. An 11 : 1 quad accelerates at roughly 10 g straight up. That is the "untamable monster" from the [first start](06-velox-taming-the-beast.md).

| Thrust-to-weight | Feel |
|---|---|
| 2–3 : 1 | camera drone, cinewhoop |
| 5–7 : 1 | relaxed freestyle |
| 8–12 : 1 | **this quad**: aggressive freestyle, racing |

### 4. Top speed

The **pitch speed** is how fast the prop would move through the air without slip:

> pitch speed = rpm / 60 × pitch = 33,000 / 60 × (4.66 × 0.0254 m) ≈ 65 m/s ≈ **234 km/h**

Real quads reach about 60–70 % of that because of drag and prop slip:

> top speed ≈ 234 × 0.65 ≈ **150 km/h**

> **Check your prop version.** The original Hurricane 51466 has 4.66" pitch. The **MCK V2** edition is sold with **3.6" pitch**. With 3.6" the pitch speed is ≈ 180 km/h and the top speed ≈ 120 km/h; the current draw is lower and the flight time a bit longer.

![Flight math: top speed per dial position and flight time by style](images/flight-math.png)

With the [taming dial](16-tuning-betaflight-vs-radio.md#way-c-the-taming-dial-chosen) the throttle limits it further. Thrust drops with the square of the throttle; top speed drops roughly in line with it:

| Dial S1 | Throttle | Top speed (rough) |
|---|---|---|
| fully left | 50 % | ≈ 75 km/h |
| a quarter | ≈ 62 % | ≈ 95 km/h |
| middle | 75 % | ≈ 110 km/h |
| three quarters | ≈ 88 % | ≈ 130 km/h |
| fully right | 100 % | ≈ 150 km/h |

### 5. Hover current and power

**Full pack, pure hover, 2026-12-27** (the reference): 8.5 minutes of calm hover, then the charger put back **734 mAh**. Average voltage under load ≈ 22.5 V:

> average current ≈ 0.734 Ah / 0.142 h ≈ **5.2 A**
>
> hover power ≈ 5.2 A × 22.5 V ≈ **117 W** (≈ 173 W per kg)

**Earlier estimate, 2026-12-24:** a storage-charged pack (3.83 V per cell) flown down to 3.18 V per cell in 6 minutes with some cruising, ≈ 650 mAh from the voltage curve: ≈ 6.5 A, ≈ 145 W. Higher because the quad also flew around, and less exact because the mAh were guessed from the voltage.

Cross-check with prop theory: the ideal power to hold 169 g with a 5.1" prop is about 12 W per motor. Real props and motors reach roughly 40 % efficiency, so ≈ 30 W per motor, ≈ 120 W total. The measured 117 W fits well.

### 6. Flight time

Usable capacity: land at 3.5 V per cell, which leaves about 20 % in the pack.

> usable = 1300 mAh × 0.8 = **1040 mAh**
>
> flight time [min] = usable [Ah] / current [A] × 60

| Flying style | Average current | Flight time |
|---|---|---|
| Pure hover (measured 2026-12-27) | ≈ 5.2 A | **≈ 12 min** |
| Hover with calm cruising | ≈ 6.5 A | **≈ 9.5 min** |
| Relaxed freestyle | ≈ 15 A | **≈ 4 min** |
| Hard freestyle, punch-outs | ≈ 25 A | **≈ 2.5 min** |

Start with a **full** pack (4.2 V per cell). The flight on 2026-12-24 started at storage charge, so it was only about half as long as possible.

**Voltage under load says less than it seems.** On 2026-12-27 the pack read 3.60 V per cell under hover load after 8.5 minutes, which sounds nearly empty, but only 734 of 1300 mAh (56 %) were used. At rest it came back to 3.64 V. Under hover load a 6S pack sits ≈ 0.1–0.2 V per cell below its resting voltage, more under punches. So the radio warns twice ([battery warnings](../config/edgetx/README.md)):

| Warning | Under load | Meaning |
|---|---|---|
| "Battery low" | 21.6 V (3.6 V per cell) for 3 s | about half the pack used in hover: head back |
| "Please land" | 21.0 V (3.5 V per cell) for 2 s | land now |

With the calibrated current sensor the used mAh (`Capa` on the radio) are now the more exact gauge: land at ≈ 1000 mAh.

### 7. Current sensor calibration

Betaflight computes the current as sensor voltage ÷ `ibata_scale`. A **larger** scale gives a **smaller** current. If the log shows too few mAh, the scale has to go **down**:

> new `ibata_scale` = old × (logged mAh / real mAh)

**Velox, 2026-12-27:** the log counted 343 mAh, the charger put back 734 mAh:

> new `ibata_scale` = 200 × 343 / 734 ≈ **94**

Set and checked on the flight controller (`get ibata_scale` → 94). Check it once more after the next pack: the mAh on the radio (`Capa`) should match the charger within ≈ 5 %. If not, repeat the formula with the new numbers.

> **Correction:** an earlier version of this page estimated 530 from the 2026-12-24 flight. That was the wrong direction (scale up instead of down) and was never set on the quad.

### 8. Range limits (rule of thumb)

| Link | Limit here |
|---|---|
| ELRS 2.4 GHz, 250 Hz, 100 mW | several kilometres line of sight; never the limit for line-of-sight flying |
| Analog video, 25 mW | a few hundred metres with good antennas; this is the real limit |
| Legal (A3) | visual line of sight, max 120 m height ([regulations](02-regulations.md)) |

### Summary

| Value | Result |
|---|---|
| Weight | 676 g (470 g without battery) |
| Thrust-to-weight | ≈ 9–11 : 1 |
| Max thrust per motor | ≈ 1.6–1.9 kg |
| Top speed | ≈ 150 km/h (dial fully left: ≈ 75 km/h) |
| Hover current and power | ≈ 5.2 A, ≈ 117 W (measured) |
| Flight time | ≈ 12 min pure hover, ≈ 9.5 min hover with cruising, ≈ 4 min freestyle |
| Hover throttle | ≈ 18 % at the flight controller (stick ≈ 36 % dial fully left), motors ≈ 22 % |
| Current sensor | `ibata_scale = 94` (calibrated) |
| Energy | 28.9 Wh |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](24-flight-math.md)</sub>

---

## Gyro noise and filters

How clean is the build, and are the Betaflight filters doing their job? Measured from the blackbox logs of 2026-12-24, both flights. The plots are made with [`site-tools/noise_plots.py`](../site-tools/noise_plots.py).

### Short answer

- **The build is mechanically clean.** Raw gyro noise above 80 Hz in hover is only **3–4 °/s RMS** on roll and pitch. No loose screws, no bent props, no frame resonance standing out.
- **The noise that is there comes from the motors and props**, exactly at the motor frequency and its harmonics.
- **The filters remove it.** After filtering, the noise drops by **10–25 dB**; the signal the PID loop sees is nearly flat.
- **Nothing to change now.** Default PIDs and filters stay. Filter tuning only makes sense later, in Acro, with stronger flying.

### The spectrum in hover

![Gyro noise spectrum in hover](images/gyro-noise-spectrum.png)

*Orange = raw gyro, blue = after the filters. Dashed lines = motor rotation frequency (1×) and its harmonics, from the bidirectional DShot RPM data.*

| Axis | Main raw peak | Raw noise > 80 Hz | Filtered | Reduction |
|---|---|---|---|---|
| Roll | ≈ 470 Hz | 3.0 °/s | 0.7 °/s | 13 dB |
| Pitch | ≈ 145 Hz | 3.1 °/s | 1.0 °/s | 10 dB |
| Yaw | ≈ 515 Hz | 4.2 °/s | 0.3 °/s | 25 dB |

How to read it:

| Peak | Cause |
|---|---|
| **≈ 163–165 Hz (1× motor)** | each motor turns ≈ 9,800–9,900 rpm in hover (logs of 2026-12-24 and 2026-12-27); small imbalance of motor or prop shows up at the rotation frequency |
| **≈ 490 Hz (3× motor)** | the **blade-pass frequency**: a 3-blade prop passes the arm three times per turn. This is normally the biggest peak on 3-blade quads |
| below 20 Hz | real movement of the quad (the pilot's stick inputs), not noise; the filters must leave it alone, and they do |

### Noise against throttle

![Gyro noise vs motor output](images/gyro-noise-vs-throttle.png)

*Raw gyro (roll + pitch) from both flights, binned by motor output. Darker = more noise.*

The noise bands move up with the motor speed, along the dashed harmonic lines. Noise that follows the motors is exactly what the **RPM filter** is built for: it reads each motor's speed over bidirectional DShot and places notch filters right on 1×, 2× and 3×. A frame resonance would instead stay at a fixed frequency (a horizontal band); there is none here.

### The filter chain on this quad

Betaflight 4.5.1 defaults, read from the log header:

| Filter | Setting | Role |
|---|---|---|
| RPM filter | 3 harmonics, Q 500, min 100 Hz | removes motor noise at its exact frequency |
| Dynamic notch | 3 notches, 100–600 Hz, Q 300 | catches remaining peaks (frame, props) |
| Gyro lowpass 1 | dynamic 250–500 Hz | general smoothing |
| Gyro lowpass 2 | 500 Hz | general smoothing |
| D-term lowpass | dynamic 75–150 Hz, then 150 Hz | protects the D term, which amplifies noise |

More filtering means more delay. The flat blue curve shows there is room to **filter less** later (gyro filter slider above 1.0), which makes the quad feel more direct. Only do that in Acro, step by step, checking motor temperature after each pack.

### Better logs for the next analysis

The logs were recorded at 2 kHz, so only noise up to 1 kHz is visible. For the next session:

```
set blackbox_sample_rate = 1/2
set debug_mode = GYRO_SCALED
save
```

That gives 4 kHz logging (up to 2 kHz visible) and stores the raw gyro on every axis. The 128 MB flash still holds well over an hour.

### Next steps

| When | What |
|---|---|
| now | nothing; the build is clean |
| after every crash | compare a new hover log with this one: a new peak = bent prop, loose screw or damaged motor bell |
| when flying Acro | PID step response in Blackbox Explorer or PIDtoolbox, then try the filter slider at 1.2 |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](25-noise-and-filters.md)</sub>

---

## Roadmap and open items

None of these block flying. Ordered by priority. **In which order and in which sessions:** [plan](35-plan.md).

### 1 · Now: safety and calibration

- [x] **3-minute hover test, Velox** (done 2026-12-27, 8.5 min, [log analysis](32-velox-flight-log-2026-12-27.md)): fully charged pack (note the start voltage), paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, save), then erase the blackbox flash ([how](05-velox-betaflight.md#blackbox-record-download-evaluate)), dial fully left in Angle, calm hover at 1–2 m for 3 minutes. Afterwards note the landing voltage and motor temperature, recharge and note the **mAh the charger puts back**, download the `.BBL` via mass storage and evaluate it: hover throttle and `thr_mid`, hover current and real flight time, `ibata_scale`, voltage sag, gyro noise ([flight math](24-flight-math.md), [noise and filters](25-noise-and-filters.md))
- [ ] Check or set VTX power to 25 mW with the button on the VTX
- [ ] Always start with a **fully charged** pack and land at ≈ 3.5 V per cell
- [x] Calibrate the current sensor: fly a pack, recharge it, compare the charger's mAh with the OSD (Velox 2026-12-27: 734 mAh recharged vs 343 logged → `ibata_scale = 94`; check once more with the next pack) ([flight math](24-flight-math.md#7-current-sensor-calibration))
- [ ] Test GPS Rescue at 20–30 m (hover throttle `gps_rescue_throttle_hover = 1190`, the hover log of 2026-12-27 shows ≈ 1180), then `set gps_rescue_allow_arming_without_fix = OFF`
- [ ] Enable Galileo on the GPS tab; enable, calibrate and check the compass
- [ ] Fix SmartAudio: SmartAudio wire from the TBS pinout onto T2 ([step by step](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc))
- [ ] Check the Skydroid antenna polarisation; use RHCP to match the VTX antenna
- [ ] RP3 antennas at 90° to each other, away from the carbon frame
- [ ] Paste OSD layout v2 ([`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt)), tick the post-flight statistics
- [x] Fresh backup over USB: `diff all` → `config/velox-5in/betaflight-4.5.1-diff.txt` (2026-12-27)
- [x] Velox: base configuration, taming unlock and blackbox test settings pasted (2026-12-27)
- [ ] Fit the JHE42B finder buzzer (own battery, beeps when the pack is gone) ([wiring and CLI](04-velox-wiring.md#buzzer-jhe42b-finder-lost-model-beeper))
- [ ] Watch that the FC always boots cleanly after the GND fix; otherwise warranty claim with FPV24

### 2 · Radio: two quads, one taming dial

- [x] Pocket SD card read: EdgeTX 2.10.0, pot S1 (P1) present, telemetry sensors taken over into [`config/edgetx/`](../config/edgetx/README.md)
- [x] Ready-made models from [`config/edgetx/`](../config/edgetx/README.md) installed; taming dial tested in the simulator
- [x] Old models without the taming dial replaced on the Pocket (2026-12-27, all overwritten by the ready-made ones)
- [x] Velox model checked on the quad (channel monitor, Receiver tab, callouts) and the [unlock](../config/shared/radio-taming-unlock.txt) pasted (2026-12-27)
- [ ] Same check for the Argus model once the Argus flies ([step-by-step guide](15-radio.md#step-7-the-taming-dial-s1))
- [x] Velox: [base configuration](../config/shared/base-both-quads.txt), unlock and blackbox test settings pasted (2026-12-27); Argus follows after its build
- [x] Arming callout, two-stage battery warning ("Battery low" / "Please land"), link alarm in every model; telemetry checked on the Pocket (2026-12-27)
- [x] Models live in [`config/edgetx/`](../config/edgetx/), generated by `site-tools/edgetx_models.py`

### 3 · Ground station, manoeuvres, tuning

- [x] **Ground station on the real Pocket** connected over USB (2026-12-29, after the [driver fix](30-ground-station.md#windows-driver-for-the-pocket-code-10)): radio script (LUA) answers at once
- [x] Sticks and switches live on the page (2026-12-29, needs the current `mnvr.lua` on the radio)
- [ ] Same with the quad powered: voltage and link live on the page
- [ ] Velox: two packs of hover down to "Battery low", battery 1 cm further back, blackbox downloaded and erased between packs; check motor balance, the battery warnings, and radio `Capa` against the charger mAh (`ibata_scale = 94`)
- [ ] **Simulator first:** retest the manoeuvres with the fixed models (sticks override at once, all sticks work afterwards), also one started from the PC page; then Liftoff with the ground station (`--liftoff`, game window as video), check the flight line, run **Auto-tune from flight** ([manoeuvres](31-scripted-manoeuvres.md), [Liftoff](30-ground-station.md#liftoff-simulator))
- [ ] **First flight with the ground station open** (USB-VCP = LUA): **Save area offline** at home first; on site check that the flight line bends the right way (forward/back, left/right), try Voice, the limits circle and the home arrow; afterwards replay the session
- [ ] STEP and DOUBLET on the Velox with the blackbox test settings, then the first [tuning report](31-scripted-manoeuvres.md#tuning-report-from-the-blackbox) from a real log; adjust `YAW90` so NOSESQ and WINDROSE turn 90°
- [x] Docs website online: GitHub Pages via GitHub Actions since 2026-12-27, builds on every push (`https://subraumkontinuum.github.io/fpv-5inch-build/`)
- [x] Radio updated: models and `mnvr.lua` on the Pocket, manoeuvre screen and callouts checked (2026-12-27)
- [x] Ground station 2026-12-28: flight line, flying aids, sessions and replay, auto-tune, profiles, HUD, offline, Liftoff ([ground station](30-ground-station.md))

### 4 · Argus 5in

- [ ] Build the Argus from parts ([plan](09-argus-parts.md#build)); ask LBA / DMFV whether it then counts as privately built (A3)
- [ ] Set up the Argus: flash the latest Betaflight (2026.12.2, all features, [step 2a](11-argus-betaflight.md#2a-flash-the-latest-betaflight)), ports, VTX to 25 mW, RHCP antenna, bind, shared base configuration ([setup guide](11-argus-betaflight.md))
- [ ] First hover, then the **3-minute hover test** like the Velox (incl. [`blackbox-test.txt`](../config/shared/blackbox-test.txt) and erasing the flash); compare both logs (hover throttle, current, flight time, noise)
- [ ] **Hold button SE:** set `ap_hover_throttle` from the hover test, paste [`hold-modes.txt`](../config/argus-5in/hold-modes.txt), GV3 = 1, [test](12-argus-first-flight.md#hold-button-test)

### 4b · Meteor75 Pro II

- [x] Arrived (2026-12-29) with LAVA II 680 mAh packs and the ISDT E625
- [x] Factory `diff all` saved as [`stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt) (2026-12-29, Betaflight 2026.6.1)
- [x] Receiver bound to the Pocket without flashing, model `Meteor75` on the radio (2026-12-29)
- [x] [`setup.txt`](../config/meteor75-pro-ii/setup.txt) pasted; Modes and Receiver tabs checked; VTX R6 25 mW, picture on the Skydroid (2026-12-29)
- [ ] E625: LiHV 4.35 V, 0.7 A, storage 3.85 V; 65 W USB-C PD supply; buy Gemfan 1811 spares
- [x] First flights on the stock tune (2026-12-29)
- [x] First blackbox read (2026-12-29, [result](33-meteor75-pro-ii.md#first-log-2026-12-29))
- [ ] Test `gyro_cal_on_first_arm = ON` with trim 8 / −20 and 30–60 s warm-up ([why](33-meteor75-pro-ii.md#second-log-the-gyro-drifts-as-it-warms-up)); check the front left prop
- [x] Battery callouts heard ("Battery low" and "Please land"), OSD limits 3.50 / 3.30 V set (2026-12-29)
- [ ] `ibata_scale = 490`: check against the next log, then capacity 680 and mAh in the OSD
- [ ] Calibrate the current sensor with the charger's mAh; then try the manoeuvres on it ([guide](33-meteor75-pro-ii.md))

### 5 · Velox firmware (optional)

- [ ] Maybe later: Velox to Betaflight 2026.12 ([guide](21-firmware-update.md), [setup file](../config/velox-5in/betaflight-2026.12-setup.txt)); hold modes are planned for the Argus only

### 5b · AI pilot

Goal: the Meteor75 flies laps through gates by itself, the pilot can take over at any moment (inspired by [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha)).

- [x] **Stage 1, dry run:** colour marker and gate corners found in the video, steering shown in the card and HUD, recorded with the session ([AI copilot](30-ground-station.md#ai-control))
- [x] Stage 1 object mode: draw a box around anything (an RC car), followed by its look
- [ ] Simulator tracks *ai-straight*, *ai-slalom*, *ai-oval* in the Liftoff track editor (one strong gate colour, plain floor)
- [x] Liftoff on Windows set up (2026-12-28): `Setup Liftoff AI.bat`, vJoy bridge with the Pocket as USB joystick, Liftoff telemetry in the page, game window as video, flight line and 2 s prediction running; **T1** (picture) and **T3** (bridge) passed
- [ ] Simulator tests T2, T4–T7 ([test plan](34-ai-pilot.md#test-plan-in-a-simulator)), each one recorded; the sim quad in Angle mode for the copilot
- [ ] Stage 1 on real video: Skydroid picture (an RC car; pink markers: tape or 3D-printed corners on a gate from tubes); check **pilot agrees** while flying by hand
- [x] **Stage 2, Liftoff, built:** vJoy bridge (`live_telemetry.py --liftoff --vjoy`), tested with stand-ins ([AI pilot](34-ai-pilot.md#stage-2-liftoff-with-the-vjoy-bridge))
- [x] Stage 2 on Windows: vJoy installed, mapping checked (`--vjoy-show`), Liftoff flown through the bridge (2026-12-28)
- [x] Gate flying rebuilt and flown in the closed-loop bench (2026-12-29)
- [ ] Copilot steering along in Liftoff with SB down (tests T4–T5)
- [x] **Stage 3 built:** `A` lines in `mnvr.lua` (added through L15, capped, zero after 0.3 s), sent by the page or `live_telemetry.py` ([how](34-ai-pilot.md#stage-3-the-real-quad-through-the-radio))
- [ ] Stage 3 flying: Meteor75 indoors, slow gate passes first (needs the COM port fixed)
- [ ] **Stage 4, faster:** own ELRS TX module on the PC (CRSF at 50+ Hz) with the Pocket as safety switch; a trained gate detector instead of colour (collect frames, label, small network in the browser); lap timer and laps against the human pilot
- **Stage 5, trained network** (the way tAInyPilot races): a small network, trained by reinforcement learning in the own simulator, sees only a 64 × 48 gate mask and the next gate's number and gives the sticks. Trained on the homelab GPU, then flown in Liftoff or VelociDrone through the window capture (test T6), then on the whoop
- [x] Mini simulator, Gymnasium environment, PPO training, evaluation, ONNX export ([AI pilot](34-ai-pilot.md#stage-5-mini-simulator-and-training))
- [ ] Train on the homelab (CT `whoop-ai`, `ai/homelab.sh`), race it against the practised AI in the built-in simulator, then Liftoff (test T6)
- [x] First trained network comes with the page and flies all five courses (2026-12-29), with a gate counter
- [x] The AI practises in the built-in simulator: keeps what was faster and clean
- [x] Acro in the built-in simulator: rules pilot and an own trained network, all five courses without touching a gate (2026-12-29) ([lessons](34-ai-pilot.md#lessons-learned))
- [ ] Acro network on the homelab (`./homelab.sh --mode acro`): faster than 28.7 s on the oval and still clean in the slalom
- [x] The cube of Saqoosha (tAInyPilot) in its real size as a simulator level, with an own network: *spin* in 1.6 s a lap (2026-12-29)
- [ ] His route and lap time: ask, enter as **to beat**, adjust the route
- [ ] Build the [real cube](34-ai-pilot.md#building-the-real-cube), fly it by hand, match the simulator to it, train again
- [ ] Know from picture and gyro which side was passed (the simulator tells it now), before the cube network can fly the real whoop
- [ ] Wind, propwash and video noise in the simulator and the training, before anything flies for real
- [x] **Stage 6 built:** control API and MCP server ([how](34-ai-pilot.md#stage-6-an-llm-on-top)); policy player in the page (stage 5)
- [ ] Stage 6 in use: Hermes Agent with Strata connected to the MCP server; missions by voice, targets from the picture, talking copilot, flight analysis

### 6 · Flying skills

- [ ] Turn the taming dial further step by step, `angle_limit` alongside ([plan](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step))
- [ ] Practise Acro in the simulator, then Airmode back on
- [x] Tiny whoop for indoor practice: Meteor75 Pro II ordered (section 4b)
- [ ] Simulator in the Quest 2: DVR Simulator (Pocket over USB-C OTG, data cable needed) or a PC simulator streamed via Air Link / Virtual Desktop
- [ ] Later in Acro: gyro filter slider to 1.2 ([noise and filters](25-noise-and-filters.md))

### 7 · Extras

- [ ] Meta Quest 2: measure latency and range, first hover in the headset with a spotter ([plan, phases 2–4](18-mixed-reality-quest.md#test-plan-step-by-step))
- [ ] Print a receiver mount for the Quest head strap
- [ ] Second 5.8 GHz UVC receiver for the laptop: object detection while flying with the Quest ([setup](18-mixed-reality-quest.md#object-detection-while-flying-with-the-quest))
- [ ] Full-throttle punch with blackbox on, to measure the real top speed and thrust ([flight math](24-flight-math.md))
- [ ] Photos of the finished quad and a flight video for this README
- [x] Weigh the battery alone: 206 g, quad without battery 470 g (2026-12-27)
- [ ] Save about 10 g: shorter wires, no heat sink on the DP VTX

### 8 · Software tools (ideas)

- [x] EdgeTX model generator: [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py)
- [x] Tuning report from the blackbox: [`tools/tuning_report.py`](../tools/tuning_report.py)
- [x] Blackbox page in the browser: drop a log, get hover point, sag, current, noise spectrum and warnings (Blackbox tab of the [ground station](30-ground-station.md#more-tools-in-the-same-page), 2026-12-27)
- [ ] Flight map from the blackbox GPS track, coloured by altitude or speed
- [x] Betaflight config checker: paste `diff all`, get warnings (throttle limit, `thr_mid`, UARTs, failsafe) (Config check tab)
- [x] Video latency measured with the Latency tab (Meteor75, Skydroid, Chrome, 2026-12-29): **59 ms** median, 47 to 78 ms
- [x] Latency meter: flash test and millisecond counter, read back from the Skydroid (Latency tab, tried with the real quad)
- [x] Battery and flight log: cycles, flight time, end voltage, internal resistance per pack (Batteries tab)
- [ ] Object detection with GPS position per detection

### Done

- [x] Build, wiring, Betaflight setup (2026-12-22)
- [x] First flights and taming (2026-12-24)
- [x] Skydroid feed in the Meta Quest 2 with the HDMI Link app (2026-12-26)
- [x] Object detection on the video feed: [fpv-drone-object-detection](https://github.com/subraumkontinuum/fpv-drone-object-detection)
- [x] Radio concept for two quads, deep-dive docs, weight and flight math (2026-12-26)


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](26-roadmap.md)</sub>

---

## Plan: everything in order

The [roadmap](26-roadmap.md) lists what is open. This page puts it into **sessions in a sensible order**: what blocks what, where it happens, how long it takes, what to have ready, and when it counts as done. Tick the boxes in the roadmap as you go.

### What blocks what

```mermaid
flowchart LR
  A[A · COM port fixed] --> B[B · Liftoff set up<br>tests T1–T3]
  B --> C[C · Copilot in Liftoff<br>tests T4–T5]
  D[D · Homelab training] --> D2[policy.onnx<br>test T6]
  C --> D2
  E[E · Meteor75 on the bench] --> F[F · Meteor75 indoors]
  A --> F
  C --> G[G · AI on the Meteor75<br>stage 3]
  F --> G
  D2 --> G2[Trained network on the Meteor75]
  G --> G2
  A --> H[H · Velox field day]
  I[I · Velox bench jobs] --> H
  H --> J[J · Argus build and first flight]
  A --> K[K · LLM over MCP<br>test T7]
  D --> K
```

**Critical path:** A → B → C → G. The COM port is the one thing that holds back the most; do it first.

### Suggested order

| Week | Sessions |
|---|---|
| 1 | **A** (1 h) · **D** started, runs overnight · **I** bench jobs on the Velox · **B** |
| 2 | **C** · **E** when the Meteor75 arrives · **F** first packs indoors · **H** Velox field day on a calm day |
| 3 | **G** AI on the Meteor75 · **D2/T6** with the trained network · **K** LLM |
| later | **J** Argus · stage 4 (own ELRS module) · Quest · Acro · firmware 2026.12 on the Velox |

Weather decides H; everything else is indoors or at the PC and can move freely.

### A · Radio talks to the PC (≈ 1 h, PC)

Needs: Pocket, USB-C data cable, Windows PC.

1. Pocket: *SYS → Hardware → USB-VCP = LUA*. Plug in, choose **USB Serial (VCP)**.
2. [Driver fix](30-ground-station.md#windows-driver-for-the-pocket-code-10) if the port has a yellow mark. Close every browser. `python -m serial.tools.miniterm COM8 115200`: lines with `T,` scroll = the port works, the browser was holding it.
3. "Access denied": Process Explorer → *Find handle* `USBSER` → close that program. Then open the page in **Edge**.
4. Page: **Connect radio**, telemetry and the manoeuvre screen react. Start one manoeuvre from the page **in the radio simulator** (props off / not bound) and stop it with a stick.

Done when: page connects twice in a row after replugging; a manoeuvre starts from the page and a stick stops it. → roadmap 3, [connection problems](30-ground-station.md#connection-problems)

### B · Liftoff set up (≈ 2 h, PC)

Needs: A done (or the Pocket as a plain USB joystick), Liftoff, vJoy.

1. Liftoff telemetry: copy `TelemetryConfiguration.json` ([how](30-ground-station.md#liftoff-simulator)), `python tools/live_telemetry.py --liftoff`, open http://localhost:8080.
2. Track editor: build **ai-straight**, **ai-slalom**, **ai-oval** (one strong gate colour, plain floor; [test plan](34-ai-pilot.md#test-plan-in-a-simulator)).
3. Liftoff windowed or borderless; page **Video → Screen or window** → Liftoff; camera tilt and FOV of the sim quad into the profile.
4. **T1** picture, **T2** seeing (steering off, fly by hand, watch *pilot agrees*).
5. vJoy installed and configured, `pip install pygame pyvjoy`, `--vjoy-show`, then Liftoff on **vJoy Device**: **T3**.

Done when: T1–T3 passed and recorded as sessions. **Status 2026-12-28:** set up with `Setup Liftoff AI.bat`, T1 and T3 passed; tracks and T2 next.

### C · Copilot steers in Liftoff (≈ 2 h, PC)

1. `python tools/live_telemetry.py --liftoff --vjoy`, page: **steer for real**, max **15 %**, SB down: **T4** on ai-straight.
2. Every stick and SB up take over at once? Then max **30 %**: **T5** on ai-slalom.
3. Same evening: the manoeuvres in Liftoff and **Auto-tune from flight** for the flight line ([manoeuvres](31-scripted-manoeuvres.md)).

Done when: T4 and T5 passed; the flight line bends the right way.

### D · Training on the homelab (≈ 1 h work, then overnight)

1. CT 106 `whoop-ai` with the GPU lines from CT 103 ([setup](34-ai-pilot.md#training-on-the-homelab)).
2. `./homelab.sh` in `ai/`, in `tmux`; the next morning look at the last lines (gates and crashes per course).
3. `runs/game/policy.onnx` into the built-in simulator (AI pilot **trained network**), race it against the practised AI; good: copy to `ai/models/policy.onnx` and push.
   The same for Acro: `./homelab.sh --mode acro`, result `runs/acro/policy-acro.onnx`.
4. **T6** in Liftoff (after C): steering off first, then on.

Done when: the network flies all five courses without touching a gate and passes gates in Liftoff.

### E · Meteor75 on the bench (≈ 1.5 h, at home, props off)

Needs: Meteor75, E625 + 65 W USB-C PD supply, LAVA packs, Pocket.

1. ~~Betaflight: factory `diff all`~~ done 2026-12-29 ([file](../config/meteor75-pro-ii/stock-diff.txt)).
2. ~~Bind, model **Meteor75** (model 13) on the Pocket~~ done 2026-12-29, no flashing needed.
3. ~~Paste [`setup.txt`](../config/meteor75-pro-ii/setup.txt), check the tabs, picture on the Skydroid~~ done 2026-12-29.
4. E625: LiHV 4.35 V, 0.7 A, storage 3.85 V.

Done when: arms on the bench with SA, all switches as on the 5" quads (SB middle = Acro on this one), picture on the Skydroid. → [Meteor75 guide](33-meteor75-pro-ii.md)

### F · Meteor75 indoors (≈ 1 h, a free room)

1. First packs on the stock tune, Angle; note flight time and land at 3.6 V ("Please land" at 3.5 V).
2. Recharge, compare the charger's mAh with `Capa` → current sensor scale.
3. One manoeuvre from the radio, then one from the page (A done).
4. Build a real gate: tubes or a hula hoop with **pink corners** (tape or printed on the Anycubic).

Done when: three packs flown, current sensor calibrated, one manoeuvre from the page.

### G · AI on the Meteor75 (≈ 1 h, indoors)

Needs: A, C, F. Nothing breakable around, a spotter if possible.

1. Copilot dry run on the Skydroid picture: gate or pink corners found, *pilot agrees*.
2. **Steer for real** through the radio (stage 3), max **15 %**, SB down, slow straight passes through one gate.
3. Then 30 %, then two gates; later the trained network (after D).

Done when: three passes in a row with the copilot helping, every takeover clean.

### H · Velox field day (half a day, calm weather)

At home before: VTX 25 mW (button), RHCP antenna on the Skydroid, OSD layout v2, Galileo on, compass calibrated, **Save area offline** in the page, packs full.

1. Two hover packs down to "Battery low", battery 1 cm further back; blackbox downloaded between packs.
2. Ground station open (USB-VCP = LUA): flight line, Voice, limits circle, home arrow; replay at home.
3. GPS Rescue at 20–30 m, then `gps_rescue_allow_arming_without_fix = OFF`.
4. STEP and DOUBLET with the blackbox test settings → first [tuning report](31-scripted-manoeuvres.md#tuning-report-from-the-blackbox).

Done when: rescue worked, tuning report made, `ibata_scale` confirmed with a second pack.

### I · Velox bench jobs (≈ 2 h, soldering)

SmartAudio wire onto T2 ([steps](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc)), JHE42B finder buzzer, RP3 antennas at 90°, shorter wires (≈ 10 g). Done when: VTX power changes from the OSD menu, buzzer beeps with the pack unplugged.

### J · Argus (several evenings)

Build → Betaflight 2026.12 → shared base configuration → first hover → 3-minute hover test → hold button SE ([build plan](09-argus-parts.md#build), [setup](11-argus-betaflight.md), [first flight](12-argus-first-flight.md)). Ask LBA / DMFV about the privately-built status before the first flight outside.

### K · LLM over MCP (≈ 1 h, PC + homelab)

Needs: A (or Liftoff), Strata and Hermes running. `live_telemetry.py --bind 0.0.0.0`, `mcp_server.py --http 8765` with `FPV_GS_URL`, add it to Hermes; **T7**: "follow the orange gate", "stop", "how was the last flight?". Done when: mode and target change within a second and steering for real stays your tick box.

### Still to build in the repo

- [ ] Liftoff: Micro Drones UDP telemetry check (if it has the same telemetry file as Liftoff)
- [ ] Session comparison: two recorded sessions side by side (T2 by hand vs T5 with the copilot)
- [ ] Release on GitHub with the three ZIPs (`gh release create` on the PC)


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](35-plan.md)</sub>

---

## Manuals and datasheets

Links to the manuals of every part. The PDFs are **linked, not copied** into this repo: they are the manufacturers' copyrighted documents, and the links always point to the current version.

Prefer the manufacturer's own page; dealer copies (Rotorama, xcopter) are listed where the manufacturer has no direct PDF.

### Velox 5in (self-built)

| Part | Manual / datasheet | Source |
|---|---|---|
| Flight controller T-Motor Velox F7 SE | [product page with specs and pinout](https://uav-en.tmotor.com/2024/ZZ_0313/1179.html) | T-Motor |
| ESC T-Motor Velox V70A 8S 4in1 | [specs (stack page)](https://pyrodrone.com/products/t-motor-velox-f7-se-f722-flight-controller-velox-v70a-se-4-8s-am32-4in1-esc-stack-30x30mm) | Pyrodrone (dealer) |
| Motors T-Motor F60 Pro IV 1950 KV | [specs](https://www.getfpv.com/motors/mini-quad-motors/t-motor-f60-pro-iv-motor.html) | GetFPV (dealer) |
| Frame Axisflying Manta 5 SE V2 DC | [user manual (EN, PDF)](https://www.rotorama.com/assets/docs/1ea80aa729a646c830b89bde0de2021d/54171-1/manual-en_6b1c88c854562.pdf) | Rotorama (manual of the same frame) |
| VTX TBS Unify Pro32 DP | [manual (PDF)](https://team-blacksheep.com/media/files/tbs-unify-pro32-manual.pdf) | Team BlackSheep |
| VTX control protocol | [SmartAudio specification (PDF)](https://www.team-blacksheep.com/media/files/tbs_smartaudio_rev09.pdf) | Team BlackSheep |
| GPS HGLRC M100-5883 | [instruction manual (wiring, Betaflight, INAV)](https://manuals.plus/ae/1005006160735318) | manuals.plus copy |
| Camera HGLRC L2 | [specs](https://www.rotorama.com/product/hglrc-hglrc-l2-micro) | Rotorama (dealer) |
| Receiver RadioMaster RP3 | [quick start guide (PDF)](https://xcopter.com/download/RP3_Quick_Start_Guide.pdf) | xcopter (dealer copy) |

### Radio and ground station

| Part | Manual / datasheet | Source |
|---|---|---|
| RadioMaster Pocket | [user manual (PDF)](https://xcopter.com/download/Pocket_User_Manual.pdf), latest at [radiomasterrc.com](https://www.radiomasterrc.com) | xcopter / RadioMaster |
| EdgeTX (radio firmware) | [edgetx.org](https://edgetx.org) | EdgeTX |
| ExpressLRS (radio link) | [expresslrs.org](https://www.expresslrs.org) | ExpressLRS |
| Skydroid 5.8G OTG receiver | – (to add) | |

### Argus 5in (self-built, Manta5 SE V2 DC parts)

| Part | Manual / datasheet | Source |
|---|---|---|
| Manta5 SE V2 DC parts and setup | [user manual (EN, PDF)](https://www.rotorama.com/assets/docs/1ea80aa729a646c830b89bde0de2021d/54171-1/manual-en_6b1c88c854562.pdf) | Rotorama |
| Review with component details | [Oscar Liang: Manta 5 SE V2](https://oscarliang.com/axisflying-manta-5-se-v2/) | review |

### Software

| Software | Docs |
|---|---|
| Betaflight | [betaflight.com/docs](https://betaflight.com/docs/wiki), [2026.12 release notes](https://betaflight.com/docs/wiki/release/Betaflight-2026-12-Release-Notes) |
| Betaflight App | [app.betaflight.com](https://app.betaflight.com) |
| TBS Agent (VTX updates) | linked in the Unify Pro32 manual |

Missing links are marked "to add". If you have the official PDF link for one of them, open a [docs issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues/new/choose).


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](27-manuals.md)</sub>

---

## Glossary

Short explanations of the FPV terms used in these docs.

| Term | Meaning |
|---|---|
| **5"** | propeller size in inches; a "5-inch" quad uses 5" props on a frame of about 220–240 mm |
| **1S** | one cell (3.7 V nominal, 4.2 V full, 4.35 V for LiHV); tiny whoops like the Meteor75 |
| **6S** | a LiPo pack with 6 cells in series (22.2 V nominal, 25.2 V full) |
| **Acro** | flight mode without self-levelling: the sticks set rotation speed; the quad stays tilted when you let go |
| **Airmode** | keeps the PID controller active at zero throttle; needed for Acro flips, causes hopping on landing for beginners |
| **Angle mode** | self-levelling mode: the sticks set the tilt angle; let go and the quad levels out |
| **AUX channel** | extra radio channel (AUX1 = channel 5 …) used for switches like arm and modes |
| **Arm / disarm** | switch the motors live / off; disarm is the emergency stop |
| **Bidirectional DShot** | the ESC reports motor RPM back to the FC; enables the RPM filter |
| **Binding** | pairing a receiver with a radio |
| **Blackbox** | flight data log on the FC (gyro, sticks, motors, voltage, current) |
| **BNF** | Bind-N-Fly: a ready-built quad without radio, bound to your own radio |
| **BT2.0** | small 1S battery plug from BETAFPV (whoops); the E625 charger also takes PH2.0 |
| **CLI** | Betaflight's command line; `diff all` prints every changed setting as a backup |
| **CRSF** | the serial protocol between ELRS/Crossfire receivers and the FC |
| **DFU** | the STM32 bootloader mode used to flash firmware |
| **DShot** | digital protocol between FC and ESC (DShot300, DShot600) |
| **DVR** | video recorder in the goggles or ground receiver |
| **ELRS (ExpressLRS)** | open-source long-range radio link, here on 2.4 GHz |
| **EdgeTX** | open-source firmware of the RadioMaster radio |
| **ESC** | electronic speed controller; drives the motors ("4in1" = four in one board) |
| **Failsafe** | what the quad does when the radio link is lost (here: GPS Rescue) |
| **FC** | flight controller; the board running Betaflight |
| **GV / flight mode (EdgeTX)** | global variables and radio-side profiles; GV1/GV2 hold the taming dial's throttle scale and stick travel |
| **GPS Rescue** | Betaflight function that flies the quad back to the start point |
| **KV** | motor speed constant: RPM per volt without load; higher KV = more aggressive |
| **LBT / FCC** | regulatory variants of ELRS firmware (EU / US); radio and receiver must match |
| **LiHV** | high-voltage LiPo, charged to 4.35 V per cell instead of 4.20 V; charge only in LiHV mode (Meteor75 packs) |
| **LiPo** | lithium-polymer battery; never discharge below about 3.3 V per cell |
| **OSD** | on-screen display: voltage, satellites and warnings overlaid on the video |
| **PID** | the control loop that keeps the quad where the sticks say |
| **Position Hold / Altitude Hold** | Betaflight modes (2025.12+) that hold position and height with GPS and baro |
| **Props in / props out** | direction the front props turn; the Velox flies props out |
| **Rates** | how fast the quad rotates for a given stick deflection (centre rate, max rate) |
| **SmartAudio** | TBS protocol to set VTX channel and power from the FC |
| **Spotter** | a second person watching the quad; required when flying with goggles |
| **Tiny whoop** | small quad with props inside ducts, 65–75 mm class, flown on 1S; safe indoors (the Meteor75 Pro II) |
| **Turtle mode** | flips a crashed quad back over by spinning two motors backwards |
| **UART** | serial port on the FC (R/T pads), one device per UART |
| **UVC** | USB Video Class; the Skydroid receiver shows up as a normal webcam |
| **VTX** | video transmitter (5.8 GHz analog here, max 25 mW in Germany) |
| **`thr_mid` / `thr_expo`** | throttle curve centre and expo; centred on the hover point |


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](28-glossary.md)</sub>

---

## Hangar: all aircraft and gear

Everything in the inventory, what works with what, and which doc covers it.

![Hangar: the aircraft at a glance](images/hangar-comparison.png)

*Picture without the Meteor75 Pro II, which joined on 2026-12-28.*

![All hardware and software in one picture](images/full-system.png)

*How the gear connects: details in [signal flow](23-signal-flow.md).*

### Comparison

All aircraft side by side. **Measured** values are marked; the rest are manufacturer or review figures. The table is written from [`data/hangar.yml`](../data/hangar.yml) (`python site-tools/hangar_tables.py`); change numbers there, and the README table follows.

<!-- hangar:compare -->
| | **Velox 5in** | **Argus 5in** | **Meteor75 Pro II** | **DJI Mini 3 Pro** |
|---|---|---|---|---|
| **Basics** | | | | |
| Type | 5" FPV freestyle, self-built | 5" FPV freestyle, self-built | 1S tiny whoop, BNF | camera drone |
| Size (motor to motor, diagonal) | 226 mm | 226 mm (same frame) | 80 mm | 247 mm |
| Props | Gemfan 51466, 5.1" 3-blade | HQProp R29, 5.1" 3-blade | Gemfan 1811, 45 mm 3-blade, **in ducts** | DJI folding props |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, 1750 KV | BETAFPV 1102 (2026), 21000 KV | DJI |
| Cost | ≈ 410 € without batteries | ≈ 370 € without batteries | 129.99 € | – |
| **Weight and power** | | | | |
| Weight without battery | **470 g** (measured) | 448 g (spec) | 28 g | – |
| Take-off weight | **676 g** (measured) | ≈ 654 g (with the same 206 g pack) | ≈ 45 g (680 mAh pack, estimate) | < 249 g |
| Battery | 6S 1300 mAh LiPo, 22.2 V, XT60 | 6S 1300 mAh LiPo, 22.2 V, XT60 | 1S 680 mAh LiHV, 3.8 V, BT2.0 | DJI Intelligent Flight Battery |
| Pack energy | 28.9 Wh | 28.9 Wh | 2.58 Wh | – |
| Battery share of take-off weight | **30 %** | ≈ 31 % | – | – |
| ESC | 70 A per motor | 60 A (70 A peak) | 12 A (18 A peak) | – |
| Thrust-to-weight | ≈ 10–11 : 1 | – | 6.3 : 1 (with 580 mAh) | – |
| Hover | **≈ 18 % throttle, 5.2 A, 117 W** (measured), ≈ 173 W per kg | – | – | – |
| **Flying** | | | | |
| Top speed | ≈ 150 km/h (≈ 120 km/h with 3.6" props) | ≈ 140–150 km/h | ≈ 85 km/h | 57 km/h (S mode, 16 m/s) |
| Energy at top speed (½ m v²) | ≈ 590 J | ≈ 530 J | ≈ 13 J | ≈ 32 J |
| Flight time | **8.5 min hover used 734 mAh** (measured); ≈ 12 min pure hover, ≈ 4 min freestyle (calculated) | 5–10 min | 6 min hard, up to 11:30 calm | ≈ 30 min hover |
| Self-levelling / hold | Angle mode | Angle mode, position + altitude hold (planned) | Angle or Acro (SB) | GPS hold, obstacle sensing |
| GPS / return home | GPS + compass, GPS Rescue | GPS, GPS Rescue (planned) | none | GPS, return to home |
| Where | open field, A3 | open field, A3 | indoors, garden | almost anywhere (C0) |
| **Electronics** | | | | |
| Flight controller | Velox F7 SE (F722), 128 MB blackbox | Argus ECO F722, 16 MB blackbox | Matrix 1S 5IN1 II (G473), 16 MB blackbox | DJI |
| Camera | HGLRC L2, analog | 1200 TVL, analog | Air Camera 16:9, 173°, analog | gimbal camera, 4K |
| Video link | analog 5.8 GHz, 25 mW → Skydroid | analog 5.8 GHz, 25 mW → Skydroid | analog 5.8 GHz, 25 mW → Skydroid | DJI O3 digital, 1080p live, ≈ 120 ms |
| Control | Pocket, ELRS 2.4 GHz (RP3) | Pocket, ELRS 2.4 GHz (RP3) | Pocket, ELRS 2.4 GHz (onboard) | DJI RC / RC Motion 2 |
| Lost-model help | JHE42B finder buzzer (to fit), GPS position in the OSD and radio | GPS position | motor beeps | DJI Fly app, last position |
| **Status** | flying | parts arriving | first flights done | flying |
| Docs | [parts](03-velox-parts.md), [flight math](24-flight-math.md) | [parts](09-argus-parts.md) | [Meteor75 Pro II](33-meteor75-pro-ii.md) | DJI |
<!-- /hangar:compare -->

*Energy at top speed* is what hits whatever the quad hits: the 5" quads carry about 20 times the Mini's and about 45 times the whoop's. That is why the 5" quads only fly in A3, far from people, and why the whoop is the one for indoors.

Sources: Velox measured on 2026-12-27, energy computed from take-off weight and top speed ([log](32-velox-flight-log-2026-12-27.md), [flight math](24-flight-math.md)); Argus from its [parts page](09-argus-parts.md); Meteor from its [page](33-meteor75-pro-ii.md); DJI from the [Mini 3 Pro specs](https://www.dji.com/support/product/mini-3-pro).

### Aircraft

| Aircraft | Type | Control | Video | Status | Docs |
|---|---|---|---|---|---|
| **Velox 5in** | self-built 5" 6S FPV with GPS, 676 g | RadioMaster Pocket (ELRS) | analog 5.8 GHz → Skydroid | flying, tamed (dial fully left) | this repo |
| **Argus 5in** | self-built 5" 6S FPV with GPS (Manta5 SE V2 DC parts), 448 g dry | RadioMaster Pocket (ELRS) | analog 5.8 GHz → Skydroid | parts arriving soon | [Argus docs 09–14](09-argus-parts.md) |
| **Meteor75 Pro II** | BETAFPV 1S brushless whoop (BNF, analog, ELRS), 28 g dry, 75 mm class | RadioMaster Pocket (ELRS), model `Meteor75` | analog 5.8 GHz, 25 mW → Skydroid | set up and first flights 2026-12-29 | [Meteor75 Pro II](33-meteor75-pro-ii.md) |
| **DJI Mini 3 Pro** | camera drone, under 250 g class (C0), camo skin | DJI RC (with screen) or DJI RC Motion 2 | DJI O3 digital → DJI RC / DJI Goggles 2 | flying | DJI |

### Controllers

| Controller | For | Note |
|---|---|---|
| RadioMaster Pocket (ELRS 2.4 GHz, LBT) | Velox, Argus, Meteor75, PC/Quest simulators | [setup guide](15-radio.md); the Meteor's receiver needs LBT + the binding phrase once ([how](33-meteor75-pro-ii.md#setup-step-by-step)) |
| DJI RC (screen) | DJI Mini 3 Pro | normal camera flying, all intelligent modes |
| DJI RC Motion 2 | DJI Mini 3 Pro with DJI Goggles 2 | motion control; the only controller that works when the Mini flies with the goggles |

### Goggles and screens

| Device | Shows | Note |
|---|---|---|
| DJI Goggles 2 | DJI digital video only (Mini 3 Pro) | **cannot receive analog**; no hack known for Goggles 2 |
| Meta Quest 2 | analog FPV via Skydroid + HDMI Link app | [mixed reality](18-mixed-reality-quest.md), tested |
| Phone / laptop | analog FPV via Skydroid (UVC) | [video](17-video.md), object detection |

### Ground station, power, workshop

| Item | Note |
|---|---|
| Skydroid 5.8G OTG receiver (UVC) | analog receiver for phone, PC, Quest |
| CNHL Black 1300 mAh 6S packs (XT60) | Velox and Argus; 206 g measured; ≈ 12 min pure hover, ≈ 734 mAh after 8.5 min hover |
| LAVA II 1S 680 mAh LiHV 95C (BT2.0), 4 pcs | Meteor75; 2.58 Wh each, charge to 4.35 V |
| ISDT E625 6-port 1S charger (BT2.0 + PH2.0) | Meteor packs: **LiHV**, 0.7 A, storage 3.85 V; power from a 65 W USB-C PD charger or a 6S pack on XT60 ([charging](33-meteor75-pro-ii.md#charging-isdt-e625)) |
| ISDT 608PD charger | CHARGE, LiPo, 6S, 4.20 V per cell, 1.0–1.3 A (1.3 A = 1C), always with the balance lead; STORAGE (3.85 V per cell) when the pack rests for days; note the recharged mAh, they calibrate the current sensor |
| Vifly ShortSafer V2 (smoke stopper, XT30/XT60) | first power-up after soldering |
| Hard case for the DJI set | Mini 3 Pro, DJI RC, Goggles 2, RC Motion 2 |
| Anycubic i3 Mega S (3D printer) | printed parts, e.g. the receiver mount for the Quest |

### Spare parts on the shelf

What is left over from the first build (photos 2026-12-28):

| Part | From | Use later |
|---|---|---|
| JHEMCU JHE42B finder buzzer (own battery, 110 dB, LED) | Amazon, 2026-09-30, ≈ 10 € | **to fit on the Velox** ([how](04-velox-wiring.md#buzzer-jhe42b-finder-lost-model-beeper)) |
| Buzzer with black 3D-printed bracket | Manta 5 SE V2 DC kit | spare plain buzzer; the JHE42B finder is the one to fit ([how](04-velox-wiring.md#buzzer-jhe42b-finder-lost-model-beeper)) |
| Purple TPU parts (Axisflying bag): camera side plates and tails for the DJI versions, antenna and GoPro mounts | Manta kit | spares for crashes; GoPro mount if a camera goes on top |
| SMA-female (panel mount) to MMCX pigtail, ≈ 8 cm | bag of the TBS Airscrew RHCP MMCX | lets an SMA antenna sit in the rear of the frame instead of the MMCX antenna on the VTX |
| 2 anti-slip silicone battery straps | Manta kit | spare straps (the build uses Ethix) |
| Gemfan 51466-3 props | 6 packs ordered | **4 packs left** (2026-12-28) |
| Gemfan 45 mm 3-blade props, 1.5 mm hole, 16 pcs | for the Meteor75 | 1.5" pitch (first Meteor75 Pro); softer spares. Main spares for the Pro II: Gemfan **1811** ([why](33-meteor75-pro-ii.md#inventory)) |
| Screws and nuts left from the kit | Manta kit | spares; M5 flange nut and M5 × 20 for repairs |
| ImmersionRC 5.8 GHz 600 mW A/V transmitter, with SMA whip antenna and cable | older stock | **not for flying in the EU**: 600 mW is far above the 25 mW allowed for 5.8 GHz ([regulations](02-regulations.md)). Pins: GND, BATT, AUDR, AUDL, VID, GND, 5V out; the two audio inputs make it the only part here that could send sound. Better not switch it on at all: with an antenna it transmits the full 600 mW, and without one (or a dummy load) the output stage can burn out |

### What works with what

| | Velox / Argus (analog, ELRS) | DJI Mini 3 Pro (DJI O3) |
|---|---|---|
| RadioMaster Pocket | ✅ | ❌ |
| DJI RC | ❌ | ✅ |
| DJI RC Motion 2 | ❌ | ✅ only together with the Goggles 2 |
| DJI Goggles 2 | ❌ (no analog) | ✅ with RC Motion 2 |
| Skydroid → Quest / phone / PC | ✅ | ❌ |

**Rules for the DJI set with goggles:** update drone, goggles and RC Motion 2 to the latest firmware before linking; intelligent modes (QuickShots, MasterShots, panorama) only with the DJI RC. Flying with goggles always needs a spotter who keeps the drone in sight ([regulations](02-regulations.md)).


<sub>[↑ back to the list](#the-whole-project-on-one-page) · [single page](29-hangar.md)</sub>
