# Argus 5in: lessons learned

What the Velox taught, applied to the Argus before the first flight, and space for what the Argus itself teaches. Same sections as the [Velox lessons](08-velox-lessons-learned.md).

## Build and wiring

| Lesson from the Velox | Applied on the Argus |
|---|---|
| Ground is everything | every GND joint checked before the first power-up |
| Voltage select decides the voltage | BEC pads read first: VTX on 12V, camera, receiver and GPS on 5V |
| Plan every wire up front | full [wiring plan](10-argus-wiring.md) and schematic before soldering, compass included |
| Smoke stopper on first power-up | yes |

## Betaflight and radio

| Lesson from the Velox | Applied on the Argus |
|---|---|
| Radio off = fake mode states | modes checked only with the Pocket on and bound |
| LBT and FCC do not mix | RP3 checked for LBT before binding |
| Check motor direction in the Motors tab | props off, every motor, before the first hover |
| GPS needs the sky | GPS tested outside; arming without fix only while testing |

## Flying

| Lesson from the Velox | Applied on the Argus |
|---|---|
| A 6S 5" is not a trainer | starts tamed: shared base, Angle always on, taming dial fully left |
| Set `thr_mid` to the real hover point | very tame base (`thr_mid` 37 at 50 %, 19 after the radio unlock); hover checked in the first log |
| Land at 3.5 V per cell | same alarms and OSD as the Velox |
| Calibrate the current sensor after the first pack | `ibata_scale` = 200 × logged mAh / charger mAh; the Velox went from 200 to 94. Until then judge by voltage |

## Argus findings

| Lesson | What happened | Do this |
|---|---|---|
| – | to fill in after the build and the first flights | – |

---

<sub>← [Argus 5in: troubleshooting and findings](13-argus-troubleshooting.md) · [Overview](../README.md#how-this-repo-is-organised) · [Meteor75 Pro II: 1S whoop for indoors and the garden](33-meteor75-pro-ii.md) →</sub>
