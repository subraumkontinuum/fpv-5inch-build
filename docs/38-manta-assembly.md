# Assembling the frame: Manta 5 SE V2 DC

The frame of the Velox and the Argus, from the bag of parts to the finished quad, with drawings and with photos of the Velox build. Parts and screw counts: [what is in the kit](03-velox-parts.md#what-is-in-the-kit).

![All layers of the frame pulled apart: foot pads, bottom plate, arms, motors, middle plate, standoffs, camera plates, ESC, flight controller, video transmitter, top plate](images/build/manta-exploded.png)

> **The printed plan in the kit comes first.** It shows every hole with the screws in colours. The drawings here are our own and simplified: they show the order and the layers, not the exact outline. Where a screw goes is marked below as *maker's text* or *worked out*.

## Before you start

- **Tools:** hex 1.5, 2.0 and 2.5 mm, 8 mm for the prop nuts, blue threadlocker, soldering iron ([list](01-tools-and-materials.md)).
- **Sort the screws by length first** and lay the kit out next to its list. There are hardly any spares.
- **Carbon conducts.** Nothing with bare metal may touch a plate or an arm: tape under the solder joints, sleeves over the motor wires.
- **All screws by hand first,** tighten only when everything sits, crosswise.
- **Threadlocker** only metal in metal: motors, standoffs, aluminium. Never on plastic or nylon.

## Nine steps

![Nine drawings: arms, middle plate and standoffs, camera plates, motors, ESC, video transmitter, flight controller and camera, top plate, battery and props. New parts are coloured](images/build/manta-steps.png)

### 1 to 3: the frame

1. **Arms onto the bottom plate,** logo side down. The two front arms go almost straight out to the sides, the two rear arms are swept back. That is the deadcat: the props stay out of the camera picture.
2. **Middle plate** on top, then the four 20 mm **standoffs** at the back, screwed from below through both plates.
3. **Aluminium camera plates** left and right at the front, and the **buzzer** with its printed bracket. It sits inside, later you do not get there any more.

Before you tighten: all four arms without play, plates flush, nothing under tension.

### 4: motors and foot pads

| | |
|---|---|
| ![Motor on the arm, the wires run in a black sleeve to the body](images/build/velox-motor-on-arm.jpg) | ![Purple foot pad under the motor at the end of the arm](images/build/velox-foot-pad.jpg) |
| *Wires towards the body, in the sleeve from the kit (there are four)* | *The purple pad sits under the arm and protects the end of it* |

**Check the screw length before the first motor goes on.** The screw comes from below through the pad and the 6 mm arm, and only **3 to 4 mm** may go into the motor. Longer screws cut into the windings and kill it.

- The kit has 16 × M3 × 12. 12 mm minus 6 mm arm leaves 6 mm: that only fits **with** the foot pad in between.
- Hold pad, arm and screw together and measure what sticks out.
- Without pads take M3 × 9 or M3 × 10.
- After tightening turn every motor by hand: free, no scraping.

### 5: ESC and all heavy soldering

![Stack from above: the flight controller is folded forward, under it the ESC on its four long screws with yellow grommets, purple camera plates at the front](images/build/velox-esc-under-fc.jpg)

*Velox: long screws from below, yellow grommets, ESC. The flight controller is still upside down on its harness.*

Four long screws from below, a grommet on each, then the ESC. Now solder what will be covered later: 12 motor wires, battery lead, capacitor ([wiring](04-velox-wiring.md#power)).

### 6: video transmitter and battery socket

![Video transmitter with silver heat sink at the back, thick red and black battery leads above it](images/build/velox-vtx-and-power.jpg)

*Velox: transmitter with heat sink behind the stack, the battery leads run over it to the tail*

The transmitter goes into the rear bay (M2, 20 × 20 or 25.5 × 25.5 mm), the battery socket into the tail. **Never power it without its antenna.**

### 7: flight controller and camera

| | |
|---|---|
| ![Flight controller on top of the stack, four black nylon nuts on yellow grommets, white arrow to the front](images/build/velox-stack.jpg) | ![HGLRC camera between the purple aluminium plates](images/build/velox-camera-cage.jpg) |
| *Arrow to the front (right in the photo), camera plates in front of it* | *Camera between the aluminium plates* |

Harness in, nylon nuts only **snug**: the grommets have to keep damping. Camera between the plates, tilt 15 to 20° for calm flying. If the arrow does not point to the front, set the board alignment in Betaflight.

### 8: first power-up, then close it

1. Look for solder balls, loose strands, wires under the plates. Measure plus against minus: no short.
2. First battery only through the **smoke stopper**, without props.
3. Check in Betaflight that all sensors, the receiver and the picture are there. Then side plates and top plate.
4. **GPS** on top at the front with nothing over it; the receiver antennas away from carbon, 90° apart.

### 9: battery, and props last

![The finished Velox from above: battery with two straps lengthwise, blue props, antenna at the tail](images/build/velox-finished-top.jpg)

*The finished Velox: front at the top, arms wrapped in cloth tape, antenna at the tail*

Anti-slip pad on the top plate, battery lengthwise, both straps tight, no cable near a prop. Props only for flying: [which one goes where](04-velox-wiring.md#power) (picture there), M5 lock nuts with the 8 mm wrench.

## Which screw goes where

| Screw | Qty in the kit | Place | How we know |
|---|---|---|---|
| M3 × 16 countersunk | 4 | from below through both plates into the standoffs | maker's text; 3 + 6 + 3 mm leave 4 mm of thread |
| M3 × 6 countersunk | 6 | 4 × top plate into the standoffs, 2 × aluminium camera plates | maker's text |
| M3 × 30 countersunk, nylon nut | 4 + 4 | stack, from below | worked out: the only long ones, one nut each; seen on the Velox |
| M3 × 12 button head | 16 | motors, four each, with the foot pads | worked out from the count; **measure first** ([step 4](#4-motors-and-foot-pads)) |
| M3 × 12 and M3 × 10 countersunk | 4 + 2 | middle plate, rear of the camera plates, buzzer bracket | maker's text names M3 × 12 for these three; exact holes: printed plan |
| M3 × 8 button head with washer | 4 | printed mount at the camera plates | worked out: the older kit used M3 × 10 with washers there |
| M2.5 × 8 countersunk | 2 | battery socket at the tail | worked out: the only M2.5 screws, the socket has two such holes |
| M2 × 5, × 6, × 10 | 4 each | camera, video transmitter | by length, see the printed plan |
| M5 × 20 and flange nut | 1 + 1 | GoPro mount | only M5 screw in the kit |

*Maker's text: installation notes of the previous kit version, [as printed by a dealer](https://rcdrone.top/products/axisflying-deadcat-manta-5-se-dc-frame-for-diy-fpv-dji-o4-pro). The V2 kit has partly other lengths. The maker offers its own plan as a [download](https://axisflying.net/download/) ("MANTA 5 SE V2-DC Frame Instruction Manual").*

## Changing an arm

1. Battery off, props off. Photograph the wires.
2. Unsolder the three motor wires of this arm at the ESC (or cut them near the motor if there is enough length).
3. Take out the screws of this arm from below; loosen the neighbours only as far as needed.
4. New arm in, all screws by hand, tighten crosswise with threadlocker.
5. Motor on with the same screws, check the length again. In Betaflight without props: does the right motor turn, in the right direction?

Front and rear arms are different. The kit lists only these two kinds, two of each, so left and right should be the same part. Velox and Argus use the same arms.

## Still missing

- [ ] Photos of the empty frame: the Argus gets built from the same kit, every step photographed
- [ ] Check the *worked out* screws against the printed plan

The drawings come from [`site-tools/diagrams/manta.py`](../site-tools/diagrams/manta.py).

---

<sub>← [Velox 5in: parts](03-velox-parts.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox 5in: wiring](04-velox-wiring.md) →</sub>
