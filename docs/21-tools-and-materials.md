# Tools and materials

What you need on the bench to build and maintain a 5" quad like this one. Items marked **used here** are part of this build's [parts list](01-parts.md).

## Soldering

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

## Checking and safety

| Item | Why | Note |
|---|---|---|
| Multimeter with continuity beep | find shorts before the first power-up | |
| Smoke stopper | limits current on the first plug-in | **used here**: Vifly ShortSaver |
| LiPo charger with balance port | 6S charging and storage mode | **used here**: ISDT 608PD |
| LiPo bag or metal box | charging and storing packs | |

## Mechanical

| Item | Why | Note |
|---|---|---|
| Hex drivers 1.5 / 2.0 / 2.5 mm | frame and motor screws | |
| Nut driver or prop tool (M5 nyloc) | prop nuts | |
| Medium thread locker (blue) | motor screws into the arms | never on plastic |
| Battery straps and anti-slip pads | battery stays put in crashes | **used here**: Ethix straps |
| Zip ties, Kapton tape, double-sided foam tape | receiver, antennas, GPS mounting | |

## Software and computer

| Item | Why |
|---|---|
| Betaflight App (browser or desktop) | configuration, flashing, blackbox download |
| USB-C data cable (not charge-only) | many "no connection" problems are the cable |
| EdgeTX Companion | radio models on the PC ([radio profiles](10-radio-profiles.md)) |
| Python 3 with `tools/requirements.txt` | blackbox summary and video viewer |
| Flight simulator (Liftoff, Uncrashed, Velocidrone) | practise with the same rates |

---

<sub>← [Lessons learned](20-lessons-learned.md) · [Overview](../README.md#how-this-repo-is-organised) · [Glossary](22-glossary.md) →</sub>
