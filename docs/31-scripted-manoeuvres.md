# Scripted manoeuvres from the radio

A Lua script on the Pocket flies short, repeatable manoeuvres: tuning steps for the blackbox, a square, a slow spin, a circle, a figure eight, or a recorded stick macro. **No PC and no firmware change**: the script runs on the radio and its commands go out over ELRS like normal stick movements.

> **Status:** written and checked in a Lua test harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua): sequences, abort, record and replay). Not yet run on the Pocket. **Try everything in the simulator first** (model `Sim`).

## Safety first

| Rule | How it is enforced |
|---|---|
| Throttle stays with the pilot | the script has no throttle output at all |
| Arming stays with the pilot | SA only, the script cannot arm |
| Angle mode only | Angle is always on in Betaflight ([base config](../config/shared/base-both-quads.txt)) |
| Small commands | size 10–40 % stick, hard limit 60 % in the script |
| Stop at once | **SB up** or **any stick moved** (roll, pitch or yaw > 10 %) |
| Stop even if the script hangs | the radio itself checks SB and the sticks (logical switches L11–L15), not only the script |
| Time limit | L15 switches off after 25 s whatever the script does; manoeuvres are at most 24 s |

In the open category (A3) the pilot must be able to take over at any time; these manoeuvres are pilot-supervised, not autonomous. Fly them with height (3–5 m), in open space, line of sight.

## Manoeuvres

| # | Name | What it does | Time | Good for |
|---|---|---|---|---|
| 1 | **STEP** | 4 roll steps (±size, 0.3 s each), then 4 pitch steps | 18 s | PID tuning: step response in the blackbox, with [`blackbox-test.txt`](../config/shared/blackbox-test.txt) |
| 2 | **SQUARE** | 2 s forward, brake, 2 s right, brake, back, left | 16 s | drift and braking, video |
| 3 | **SPIN** | slow yaw right for 6 s | 7.5 s | compass check, panorama, noise in yaw |
| 4 | **CIRCLE** | forward + yaw right for 8 s, brake | 10 s | smooth video orbit |
| 5 | **EIGHT** | circle right, then circle left, brake | 18 s | figure eight |
| 6 | **MACRO** | replays up to 20 s of your own sticks | as recorded | repeat a move exactly |

Each manoeuvre starts with 1 s settle time. In Angle mode the stick sets the tilt angle (size 20 % = a fifth of `angle_limit`), so wind moves the quad: the square will not be perfect. On the Argus with [Position Hold](15-radio.md#hold-button-se-argus-only) the sticks mean speed instead of tilt, which makes the shapes much cleaner.

The spin and circle times depend on the yaw rate; change the durations at the top of each case in the script if one turn is too short or too long.

## Install

1. Copy [`config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) to **`SCRIPTS/TELEMETRY/`** on the Pocket's SD card.
2. Copy the current models `model10.yml`–`model12.yml` from [`config/edgetx/MODELS/`](../config/edgetx/MODELS/) (they contain the mixes, switches and the telemetry screen).
3. On the radio: main screen → **TELE** (page key) shows the "Manoeuvres" screen. No error message = script loaded.

## Use

1. **Select:** on the Manoeuvres screen, scroll to change the value, **ENTER** switches between *Mnvr* and *Size*. Only while idle.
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
- All radio-side limits stay: L15 with SB, stick check and 25 s.

## Simulator first

The `Sim` model has the same script and switches. In Liftoff, Velocidrone or similar: arm, take off, try each manoeuvre and every way to stop (SB up, stick, time). Only then on the Velox.

## How it works

```mermaid
flowchart LR
  S[mnvr.lua<br>telemetry script] -->|GV4 roll · GV5 pitch · GV6 yaw · GV7 active| L{L15<br>SB down · GV7 > 0<br>sticks centred · max 25 s}
  L -->|on| M[Mixes CH1 / CH2 / CH4<br>replaced by GV4-6]
  L -->|off| P[pilot sticks]
  M --> E[ELRS] --> Q[Betaflight, Angle]
  P --> E
```

| Part | Content |
|---|---|
| Global variables | GV4 `Rol`, GV5 `Pit`, GV6 `Yaw` (percent stick), GV7 `Act` (1 = running) |
| L11–L13 | roll, pitch, yaw stick within ±10 % (chained) |
| L14 | GV7 > 0 and sticks centred |
| L15 | SB down and L14, **duration 25 s** |
| Mixes | CH1, CH2, CH4 each get a `REPL` line "Mnvr" with weight GV4/5/6, active on L15 |
| PC link | USB-VCP = LUA. Radio → PC 5×/s: `T,…` telemetry (20 sensors, empty = not discovered) and `M,state,sel,size,elapsed,total,sb,msg`. PC → radio: `H` heartbeat, `S,n,size` start, `R` record, `X` stop |

Everything is written by [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py); the script is plain Lua and can be read and changed in any editor.

## Ideas for later

- **Punch test** (1 s full throttle) for [flight math](24-flight-math.md): needs throttle, so only with explicit throttle limits and on the Argus.
- Manoeuvres driven by the [object detection](https://github.com/subraumkontinuum/fpv-drone-object-detection) on the PC (follow an object): the USB link and the heartbeat are already there; it would send stick commands instead of a manoeuvre number.

---

<sub>← [Ground station: live telemetry and video on the PC](30-ground-station.md) · [Overview](../README.md#how-this-repo-is-organised) · [Why these parts](22-why-these-parts.md) →</sub>
