# Plan: everything in order

The [roadmap](26-roadmap.md) lists what is open. This page puts it into **sessions in a sensible order**: what blocks what, where it happens, how long it takes, what to have ready, and when it counts as done. Tick the boxes in the roadmap as you go.

## What blocks what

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

## Suggested order

| Week | Sessions |
|---|---|
| 1 | **A** (1 h) · **D** started, runs overnight · **I** bench jobs on the Velox · **B** |
| 2 | **C** · **E** when the Meteor75 arrives · **F** first packs indoors · **H** Velox field day on a calm day |
| 3 | **G** AI on the Meteor75 · **D2/T6** with the trained network · **K** LLM |
| later | **J** Argus · stage 4 (own ELRS module) · Quest · Acro · firmware 2026.12 on the Velox |

Weather decides H; everything else is indoors or at the PC and can move freely.

## A · Radio talks to the PC (≈ 1 h, PC)

Needs: Pocket, USB-C data cable, Windows PC.

1. Pocket: *SYS → Hardware → USB-VCP = LUA*. Plug in, choose **USB Serial (VCP)**.
2. [Driver fix](30-ground-station.md#windows-driver-for-the-pocket-code-10) if the port has a yellow mark. Close every browser. `python -m serial.tools.miniterm COM8 115200`: lines with `T,` scroll = the port works, the browser was holding it.
3. "Access denied": Process Explorer → *Find handle* `USBSER` → close that program. Then open the page in **Edge**.
4. Page: **Connect radio**, telemetry and the manoeuvre screen react. Start one manoeuvre from the page **in the radio simulator** (props off / not bound) and stop it with a stick.

Done when: page connects twice in a row after replugging; a manoeuvre starts from the page and a stick stops it. → roadmap 3, [connection problems](30-ground-station.md#connection-problems)

## B · Liftoff set up (≈ 2 h, PC)

Needs: A done (or the Pocket as a plain USB joystick), Liftoff, vJoy.

1. Liftoff telemetry: copy `TelemetryConfiguration.json` ([how](30-ground-station.md#liftoff-simulator)), `python tools/live_telemetry.py --liftoff`, open http://localhost:8080.
2. Track editor: build **ai-straight**, **ai-slalom**, **ai-oval** (one strong gate colour, plain floor; [test plan](34-ai-pilot.md#test-plan-in-a-simulator)).
3. Liftoff windowed or borderless; page **Video → Screen or window** → Liftoff; camera tilt and FOV of the sim quad into the profile.
4. **T1** picture, **T2** seeing (steering off, fly by hand, watch *pilot agrees*).
5. vJoy installed and configured, `pip install pygame pyvjoy`, `--vjoy-show`, then Liftoff on **vJoy Device**: **T3**.

Done when: T1–T3 passed and recorded as sessions. **Status 2026-12-28:** set up with `Setup Liftoff AI.bat`, T1 and T3 passed; tracks and T2 next.

## C · Copilot steers in Liftoff (≈ 2 h, PC)

1. `python tools/live_telemetry.py --liftoff --vjoy`, page: **steer for real**, max **15 %**, SB down: **T4** on ai-straight.
2. Every stick and SB up take over at once? Then max **30 %**: **T5** on ai-slalom.
3. Same evening: the manoeuvres in Liftoff and **Auto-tune from flight** for the flight line ([manoeuvres](31-scripted-manoeuvres.md)).

Done when: T4 and T5 passed; the flight line bends the right way.

## D · Training on the homelab (≈ 1 h work, then overnight)

1. CT 106 `whoop-ai` with the GPU lines from CT 103 ([setup](34-ai-pilot.md#training-on-the-homelab)).
2. `./homelab.sh` in `ai/`, in `tmux`; the next morning look at the last lines (gates and crashes per course).
3. `runs/game/policy.onnx` into the built-in simulator (AI pilot **trained network**), race it against the practised AI; good: copy to `ai/models/policy.onnx` and push.
   The same for Acro: `./homelab.sh --mode acro`, result `runs/acro/policy-acro.onnx`.
4. **T6** in Liftoff (after C): steering off first, then on.

Done when: the network flies all five courses without touching a gate and passes gates in Liftoff.

## E · Meteor75 on the bench (≈ 1.5 h, at home, props off)

Needs: Meteor75, E625 + 65 W USB-C PD supply, LAVA packs, Pocket.

1. ~~Betaflight: factory `diff all`~~ done 2026-12-29 ([file](../config/meteor75-pro-ii/stock-diff.txt)).
2. ~~Bind, model **Meteor75** (model 13) on the Pocket~~ done 2026-12-29, no flashing needed.
3. ~~Paste [`setup.txt`](../config/meteor75-pro-ii/setup.txt), check the tabs, picture on the Skydroid~~ done 2026-12-29.
4. E625: LiHV 4.35 V, 0.7 A, storage 3.85 V.

Done when: arms on the bench with SA, all switches as on the 5" quads (SB middle = Acro on this one), picture on the Skydroid. → [Meteor75 guide](33-meteor75-pro-ii.md)

## F · Meteor75 indoors (≈ 1 h, a free room)

1. First packs on the stock tune, Angle; note flight time and land at 3.6 V ("Please land" at 3.5 V).
2. Recharge, compare the charger's mAh with `Capa` → current sensor scale.
3. One manoeuvre from the radio, then one from the page (A done).
4. Build a real gate: tubes or a hula hoop with **pink corners** (tape or printed on the Anycubic).

Done when: three packs flown, current sensor calibrated, one manoeuvre from the page.

## G · AI on the Meteor75 (≈ 1 h, indoors)

Needs: A, C, F. Nothing breakable around, a spotter if possible.

1. Copilot dry run on the Skydroid picture: gate or pink corners found, *pilot agrees*.
2. **Steer for real** through the radio (stage 3), max **15 %**, SB down, slow straight passes through one gate.
3. Then 30 %, then two gates; later the trained network (after D).

Done when: three passes in a row with the copilot helping, every takeover clean.

## H · Velox field day (half a day, calm weather)

At home before: VTX 25 mW (button), RHCP antenna on the Skydroid, OSD layout v2, Galileo on, compass calibrated, **Save area offline** in the page, packs full.

1. Two hover packs down to "Battery low", battery 1 cm further back; blackbox downloaded between packs.
2. Ground station open (USB-VCP = LUA): flight line, Voice, limits circle, home arrow; replay at home.
3. GPS Rescue at 20–30 m, then `gps_rescue_allow_arming_without_fix = OFF`.
4. STEP and DOUBLET with the blackbox test settings → first [tuning report](31-scripted-manoeuvres.md#tuning-report-from-the-blackbox).

Done when: rescue worked, tuning report made, `ibata_scale` confirmed with a second pack.

## I · Velox bench jobs (≈ 2 h, soldering)

SmartAudio wire onto T2 ([steps](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc)), JHE42B finder buzzer, RP3 antennas at 90°, shorter wires (≈ 10 g). Done when: VTX power changes from the OSD menu, buzzer beeps with the pack unplugged.

## J · Argus (several evenings)

Build → Betaflight 2026.12 → shared base configuration → first hover → 3-minute hover test → hold button SE ([build plan](09-argus-parts.md#build), [setup](11-argus-betaflight.md), [first flight](12-argus-first-flight.md)). Ask LBA / DMFV about the privately-built status before the first flight outside.

## K · LLM over MCP (≈ 1 h, PC + homelab)

Needs: A (or Liftoff), Strata and Hermes running. `live_telemetry.py --bind 0.0.0.0`, `mcp_server.py --http 8765` with `FPV_GS_URL`, add it to Hermes; **T7**: "follow the orange gate", "stop", "how was the last flight?". Done when: mode and target change within a second and steering for real stays your tick box.

## Still to build in the repo

- [ ] Liftoff: Micro Drones UDP telemetry check (if it has the same telemetry file as Liftoff)
- [ ] Session comparison: two recorded sessions side by side (T2 by hand vs T5 with the copilot)
- [ ] Release on GitHub with the three ZIPs (`gh release create` on the PC)

---

<sub>← [Roadmap and open items](26-roadmap.md) · [Overview](../README.md#how-this-repo-is-organised) · [Manuals and datasheets](27-manuals.md) →</sub>
