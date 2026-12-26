# A to Z: the whole project in one path

Everything from an empty desk to flying both quads, in the order it is done. Each step says what to do and where the details are. Work through it top to bottom; the same path applies to the Velox 5in and the Argus 5in. On the [docs website](https://subraumkontinuum.github.io/fpv-5inch-build/all-in-one/) every page is also on one long page, for reading or printing.

## A · Rules first

1. Register as an operator with the LBA, get the EU proof of competency A1/A3 and drone liability insurance ([regulations](02-regulations.md)).
2. Both quads are privately built and weigh more than 250 g: fly in **subcategory A3**, at least 150 m from built-up areas, with a spotter, max. 120 m; check the spot on the dipul map.
3. VTX at **25 mW**, the legal limit in Germany.

## B · Tools and materials

Soldering station, smoke stopper, multimeter, hex drivers, threadlocker, heat shrink, XT60, low-ESR capacitor: [tools, materials, screws](01-tools-and-materials.md).

## C · Parts

| | Velox 5in | Argus 5in |
|---|---|---|
| Parts list | [03 Parts](03-velox-parts.md) | [09 Parts and build](09-argus-parts.md) |
| Same on both | frame Manta 5 SE V2 DC, RadioMaster RP3 receiver, 6S packs, Pocket, Skydroid | |

## D · Plan every wire before soldering

1. Read the FC pinout and the voltage-select pads (VTX 12 V, camera 5 V).
2. List every UART, I2C and power wire: receiver, GPS and compass, VTX control, camera.
3. Wiring: [Velox](04-velox-wiring.md) · [Argus](10-argus-wiring.md), schematics in `hardware/`.

![Velox wiring schematic](images/velox-wiring-schematic.png)

## E · Build and solder

1. Frame: arms and plates, threadlocker on the frame screws.
2. Motors on the arms, motor wires to the ESC, XT60 lead with the capacitor.
3. FC on its harness, then receiver, GPS, VTX and camera.
4. **Every GND joint checked.** First battery only through a **smoke stopper**.

## F · Betaflight

1. Battery first, then USB. Save `diff all` before changing anything.
2. Ports: receiver as Serial Rx, GPS, VTX control (Velox: SmartAudio, set by button for now; Argus: IRC Tramp).
3. Motor direction **props-out** in the Motors tab, props off ([frame top view](04-velox-wiring.md#power)).
4. Paste the shared base: [`base-both-quads.txt`](../config/shared/base-both-quads.txt), then the [OSD layout](../config/shared/osd-layout.txt).
5. Details: [Velox Betaflight](05-velox-betaflight.md) · [Argus Betaflight](11-argus-betaflight.md).

## G · Radio

1. Pocket and receivers on ExpressLRS **LBT**; one model per quad, Model Match off, only one quad powered.
2. Switches: SA arm, SB Angle, SC turtle and beeper, SD GPS Rescue.
3. Five taming stages on the throttle trim: max throttle and stick travel per stage.
4. Step by step: [radio setup](15-radio.md); why on the radio: [stages](16-tuning-betaflight-vs-radio.md).

![Pocket switch layout](images/pocket-switches.png)

## H · Video

1. VTX: 25 mW, RHCP antenna, channel R4 (R2 + R4 when both fly).
2. Skydroid receiver on phone, PC or Meta Quest 2 (HDMI Link app): [video](17-video.md), [Meta Quest](18-mixed-reality-quest.md).

## I · Bench checks, props still off

1. Receiver tab: sticks move the right channels, centre 1500.
2. Modes: arm, Angle, turtle, beeper and GPS Rescue switch where expected (radio on).
3. Failsafe: radio off while armed without props, the OSD must show failsafe.
4. VTX picture and OSD on the Skydroid.

## J · Props on

Props-out: on the Velox the "R" props go front right and rear left. Blow test if unsure: label up, blow from above, the prop spins in its working direction.

![Velox frame top view](images/velox-frame-top-view.png)

## K · First flight, stage 1

1. [Preflight checklist](19-preflight-checklist.md), [field cheat sheet](20-field-cheat-sheet.md) in the pocket.
2. Outside, GPS fix, stage 1, Angle always on. Hover at 1 m for a minute, land.
3. What happens without taming: [taming the beast](06-velox-taming-the-beast.md). Argus: [first flight](12-argus-first-flight.md).

## L · Land at 3.5 V per cell

Timer and voltage alarm on the radio; mAh only after the current sensor is calibrated ([flight math](24-flight-math.md)).

## M · Read the blackbox

Download after every session; `python tools/bbl_summary.py <log.bbl>` gives the hover point and voltages. Filters and noise: [noise and filters](25-noise-and-filters.md).

## N · Fix what showed up

[Velox troubleshooting](07-velox-troubleshooting.md) · [Argus troubleshooting](13-argus-troubleshooting.md) · [Velox lessons](08-velox-lessons-learned.md) · [Argus lessons](14-argus-lessons-learned.md).

## O · Raise the stages

One stage per session at most, only after a clean pack in the stage below; stage changes only on the ground.

## P · Test GPS Rescue

Outside with a good fix, at height, a safe distance away: flip SD and watch it come back. Then switch off arming without a fix.

## Q · Second quad

Same path from **C** for the Argus: [parts](09-argus-parts.md), [wiring](10-argus-wiring.md), [Betaflight](11-argus-betaflight.md), [first flight](12-argus-first-flight.md). Same radio, switches, base config and OSD.

## R · Upgrades

Betaflight 2026.12 with Altitude Hold and Position Hold: [firmware update](21-firmware-update.md). More ideas: [roadmap](26-roadmap.md).

## S · Understand why

[Why these parts](22-why-these-parts.md) · [signal flow](23-signal-flow.md) · [flight math](24-flight-math.md) · [noise and filters](25-noise-and-filters.md).

## T to Z · Look things up

[Manuals](27-manuals.md) · [glossary](28-glossary.md) · [hangar with all gear](29-hangar.md).

---

<sub>[Overview](../README.md#how-this-repo-is-organised) · [Tools and materials](01-tools-and-materials.md) →</sub>
