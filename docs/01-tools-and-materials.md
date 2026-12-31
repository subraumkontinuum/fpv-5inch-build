# Tools and materials

What you need on the bench to build and maintain a 5" quad like this one. Items marked **used here** are part of the Velox [parts list](03-velox-parts.md).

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
| Smoke stopper | limits current on the first plug-in | **used here**: Vifly ShortSafer V2 (XT30/XT60) |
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

## Screws, nuts and sizes (both quads)

Both quads use the **Manta 5 SE V2 DC** frame, so the hardware is the same. Spare a few of each size in a small box; M3 screws get lost in every crash.

### Mounting patterns

| What | Pattern | Thread |
|---|---|---|
| Motors | 16 × 16 mm | M3 |
| Flight controller / ESC stack | 30.5 × 30.5 mm (also 20 × 20 mm) | M3 |
| VTX | 20 × 20 mm or 25.5 × 25.5 mm | M2 |
| FPV camera | micro size, 19 mm wide (14–20 mm fits) | M2 side screws |
| Prop shaft (F60 Pro IV and AE2505) | 5 mm | M5 |

### Frame hardware kit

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

### Motor screws: the one length that matters

The arms are **6 mm** thick. A motor screw may only reach about **3–4 mm** into the motor base; any longer and it touches the windings and burns the motor.

1. Screw it in by hand without the motor first: it should stick out of the arm by 3–4 mm, not more.
2. Turn the motor by hand after tightening: it must spin freely, without scraping.
3. **Medium (blue) threadlocker** on motor screws, which sit in metal. None on plastic, none on prop nuts.

### Nuts, stack and props

| Part | Size | Tool | Note |
|---|---|---|---|
| Prop nuts | **M5 nyloc** (lock nut) | 8 mm nut driver or prop wrench | replace when the nylon ring no longer grips |
| Stack nuts | M3 (nylon or aluminium) | 5.5 mm nut driver or fingers | only snug, the soft mounts must still damp |
| Stack | M3 × 28 + rubber grommets | 2.0 / 2.5 mm hex | FC arrow to the front; if mounted turned, set the board alignment in Betaflight |

### Hex sizes

| Screw | Head | Hex key |
|---|---|---|
| M2 | socket / button | 1.5 mm |
| M3 | button / countersunk | 2.0 mm |
| M3 | socket cap | 2.5 mm |
| M5 prop nut | hex | 8 mm |

### Connectors and other parts to keep spare

| Part | Size / type |
|---|---|
| Battery connector | XT60 (male on the quad) |
| VTX antenna | MMCX (Velox, TBS Airscrew); Argus antenna per its VTX |
| Battery straps | Ethix, two per quad |
| Props | Gemfan Hurricane 51466 (Velox), HQProp R29 (Argus): always both rotation directions |
| Heat shrink | 3, 5 and 10 mm |

## Software and computer

| Item | Why |
|---|---|
| Betaflight App (browser or desktop) | configuration, flashing, blackbox download |
| USB-C data cable (not charge-only) | many "no connection" problems are the cable |
| EdgeTX Companion | radio models on the PC ([radio profiles](15-radio.md#one-radio-two-quads)) |
| Python 3 with `tools/requirements.txt` | blackbox summary and video viewer |
| Flight simulator (Liftoff, Uncrashed, Velocidrone) | practise with the same rates |

---

<sub>← [Test results: what is measured, with pictures](37-test-results.md) · [Overview](../README.md#how-this-repo-is-organised) · [Regulations (Germany/EU)](02-regulations.md) →</sub>
