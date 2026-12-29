# Scripted manoeuvres from the radio

A Lua script on the Pocket flies 31 short, repeatable manoeuvres: 15 tuning tests for the blackbox, figures, training patterns, a few fun moves and a recorded stick macro. [`tools/tuning_report.py`](../tools/tuning_report.py) turns the blackbox log of the tuning tests into a report. **No PC and no firmware change**: the script runs on the radio and its commands go out over ELRS like normal stick movements.

> **Status:** written and checked in a Lua test harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua): sequences, abort, record and replay). First tried in the simulator on 2026-12-27: that found the stick lock-out after a manoeuvre, fixed the same evening (see troubleshooting). **Try everything in the simulator first** (model `Sim`).

## Two ways to start

| | From the radio | From the PC page |
|---|---|---|
| Needs | the Pocket only | Pocket on USB with **USB-VCP = LUA**, `tools/live_telemetry.py`, browser |
| Choose | TELE screen: group, manoeuvre, size | radio screen or the Manoeuvres card on the page |
| Start | centre the sticks, **SB down** = runs at once | centre the sticks, **SB down** = ready, then **Start** on the page |
| Stop | SB up, or move a stick | SB up, move a stick, **Stop** / Space / Esc, or close the page (0.5 s) |
| Radio shows | state top right | **PC** + state top right |

The radio decides by itself: while the PC page is connected, SB down only gives permission and the start comes from the page; without the PC, SB down starts directly. Details: [start from the radio](#start-from-the-radio), [start from the PC page](#start-from-the-pc-page).

## Safety first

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

## Manoeuvres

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

## Install

1. Copy [`config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) to **`SCRIPTS/TELEMETRY/`** on the Pocket's SD card.
2. Copy the current models `model10.yml`–`model12.yml` from [`config/edgetx/MODELS/`](../config/edgetx/MODELS/) (they contain the mixes, switches and the telemetry screen).
3. On the radio: main screen → **TELE** (page key) shows the "Manoeuvres" screen. No error message = script loaded.

## Start from the radio

1. **Select:** on the Manoeuvres screen, **ENTER** moves between the three fields *group* (top left), *manoeuvre* (second line) and *size* (top right); scroll changes the selected one. Groups: TUNING, FIGURES, TRAINING, FUN, MACRO. Only while idle.
2. **Fly** in Angle to 3–5 m, hover, **centre roll, pitch and yaw** (throttle stays yours).
3. **SB down:** "start", the manoeuvre runs. Keep the throttle steady.
4. It ends by itself ("stop"), or flip **SB up**, or move a stick: you have the quad back at once.
5. To run it again: SB up, then down.

**Macro:** select MACRO, SB from up to **middle** = recording starts (beep), fly the move with roll, pitch and yaw, SB **up** = recording ends (up to 20 s). Then centre the sticks and **SB down** = replay. Throttle is not recorded; hold it as during the recording.

## Start from the PC page

The [ground station](30-ground-station.md) page has a **Manoeuvres** card: choose the manoeuvre and size, **Start**, **Stop**, **Record macro**, with progress and the SB state.

1. Radio: SYS → Hardware → **USB-VCP = LUA** (instead of Telemetry Mirror). The script then also sends the telemetry to the page, so all values stay live.
2. `python tools/live_telemetry.py --port COM5`, open http://localhost:8080. The footer shows "radio script (LUA)", the card shows "SB up".
3. Fly, hover, centre the sticks, **SB down**: the card shows **SB ready**, the radio says nothing and waits (while the PC is connected, SB down does not start by itself).
4. **Start** on the page. **Stop**: button, **Space** or **Esc** on the keyboard, SB up, or move a stick.

Extra rules for the PC link:

- No start without **SB down** and centred sticks; the radio refuses and beeps.
- The page sends a heartbeat every 0.2 s while it is open. If it stops for 0.5 s (browser closed, tool stopped, cable pulled), a run started from the PC ends.
- All radio-side limits stay: L15 with SB and the stick check.

## Tuning report from the blackbox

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

## Sounds and screen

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

## Troubleshooting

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

## Simulator first

The `Sim` model has the same script and switches. In Liftoff, Velocidrone or similar: arm, take off, try each manoeuvre and every way to stop (SB up, stick, time). Only then on the Velox.

## How it works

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

## Ideas for later

- **Punch test** (1 s full throttle) for [flight math](24-flight-math.md): needs throttle, so only with explicit throttle limits and on the Argus.
- Manoeuvres driven by the [object detection](https://github.com/subraumkontinuum/fpv-drone-object-detection) on the PC (follow an object): the USB link and the heartbeat are already there; it would send stick commands instead of a manoeuvre number.

---

<sub>← [Ground station: live telemetry, video and log tools on the PC](30-ground-station.md) · [Overview](../README.md#how-this-repo-is-organised) · [AI control: from copilot to a whoop that races by itself](34-ai-pilot.md) →</sub>
