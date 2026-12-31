# Hangar: all aircraft and gear

Everything in the inventory, what works with what, and which doc covers it.

![Hangar: the aircraft at a glance](images/hangar-comparison.png)

*Picture without the Meteor75 Pro II, which joined on 2026-12-28.*

[![Line map of the whole project](images/system-map.png)](35-system-map.md)

*How the gear connects: [the whole loop](35-system-map.md), details in [signal flow](23-signal-flow.md).*

## Comparison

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

## Aircraft

| Aircraft | Type | Control | Video | Status | Docs |
|---|---|---|---|---|---|
| **Velox 5in** | self-built 5" 6S FPV with GPS, 676 g | RadioMaster Pocket (ELRS) | analog 5.8 GHz → Skydroid | flying, tamed (dial fully left) | this repo |
| **Argus 5in** | self-built 5" 6S FPV with GPS (Manta5 SE V2 DC parts), 448 g dry | RadioMaster Pocket (ELRS) | analog 5.8 GHz → Skydroid | parts arriving soon | [Argus docs 09–14](09-argus-parts.md) |
| **Meteor75 Pro II** | BETAFPV 1S brushless whoop (BNF, analog, ELRS), 28 g dry, 75 mm class | RadioMaster Pocket (ELRS), model `Meteor75` | analog 5.8 GHz, 25 mW → Skydroid | set up and first flights 2026-12-29 | [Meteor75 Pro II](33-meteor75-pro-ii.md) |
| **DJI Mini 3 Pro** | camera drone, under 250 g class (C0), camo skin | DJI RC (with screen) or DJI RC Motion 2 | DJI O3 digital → DJI RC / DJI Goggles 2 | flying | DJI |

## Controllers

| Controller | For | Note |
|---|---|---|
| RadioMaster Pocket (ELRS 2.4 GHz, LBT) | Velox, Argus, Meteor75, PC/Quest simulators | [setup guide](15-radio.md), one model per quad |
| DJI RC (screen) | DJI Mini 3 Pro | normal camera flying, all intelligent modes |
| DJI RC Motion 2 | DJI Mini 3 Pro with DJI Goggles 2 | motion control; the only controller that works when the Mini flies with the goggles |

## Goggles and screens

| Device | Shows | Note |
|---|---|---|
| DJI Goggles 2 | DJI digital video only (Mini 3 Pro) | **cannot receive analog**; no hack known for Goggles 2 |
| Meta Quest 2 | analog FPV via Skydroid + HDMI Link app | [mixed reality](18-mixed-reality-quest.md), tested |
| Phone / laptop | analog FPV via Skydroid (UVC) | [video](17-video.md), [object detection](40-object-detection.md) |

## Ground station, power, workshop

| Item | Note |
|---|---|
| Skydroid 5.8G OTG receiver (UVC) | analog receiver for phone, PC, Quest |
| CNHL Black 1300 mAh 6S packs (XT60) | Velox and Argus; 206 g measured; ≈ 12 min pure hover, ≈ 734 mAh after 8.5 min hover |
| LAVA II 1S 680 mAh LiHV 95C (BT2.0), 4 pcs | Meteor75; 2.58 Wh each, charge to 4.35 V |
| ISDT E625 6-port 1S charger (BT2.0 + PH2.0) | Meteor packs: **LiHV**, 0.7 A, storage 3.85 V; power from a 65 W USB-C PD charger or a 6S pack on XT60 ([charging](33-meteor75-pro-ii.md#battery-and-charging)); shows no charged mAh here |
| ISDT 608PD charger | CHARGE, LiPo, 6S, 4.20 V per cell, 1.0–1.3 A (1.3 A = 1C), always with the balance lead; STORAGE (3.85 V per cell) when the pack rests for days; note the recharged mAh, they calibrate the current sensor |
| Vifly ShortSafer V2 (smoke stopper, XT30/XT60) | first power-up after soldering |
| Hard case for the DJI set | Mini 3 Pro, DJI RC, Goggles 2, RC Motion 2 |
| Anycubic i3 Mega S (3D printer) | printed parts, e.g. the receiver mount for the Quest |

## Spare parts on the shelf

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

## What works with what

| | Velox / Argus (analog, ELRS) | DJI Mini 3 Pro (DJI O3) |
|---|---|---|
| RadioMaster Pocket | ✅ | ❌ |
| DJI RC | ❌ | ✅ |
| DJI RC Motion 2 | ❌ | ✅ only together with the Goggles 2 |
| DJI Goggles 2 | ❌ (no analog) | ✅ with RC Motion 2 |
| Skydroid → Quest / phone / PC | ✅ | ❌ |

**Rules for the DJI set with goggles:** update drone, goggles and RC Motion 2 to the latest firmware before linking; intelligent modes (QuickShots, MasterShots, panorama) only with the DJI RC. Flying with goggles always needs a spotter who keeps the drone in sight ([regulations](02-regulations.md)).

---

<sub>← [Glossary](28-glossary.md) · [Overview](../README.md#how-this-repo-is-organised)</sub>
