# Radio: one Pocket for all quads

The Pocket controls every quad via ExpressLRS 2.4 GHz. This page sets it up from scratch, step by step, with the two 5" quads as the example: radio, one model per quad, switches, telemetry alarms and the taming dial. Radio and receivers run **LBT firmware** (EU); LBT and FCC do not bind to each other.

Why the taming lives on the radio, and the alternatives: [Tuning: Betaflight or radio](16-tuning-betaflight-vs-radio.md).

**Time:** about 1–2 hours the first time. Props **off** on every quad for the whole session.

## One radio, two quads

Each quad gets its own model, but all models share the **same switch layout** and Betaflight carries the **same base configuration** on both ([`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt)). Speed and feel are changed only with the taming dial S1 on the radio.

| Model | Quad | Taming dial |
|---|---|---|
| `Velox 5in` | self-built, Velox F7 SE stack | 50 → 100 % throttle |
| `Argus 5in` | self-built, Argus ECO stack | 55 → 100 % throttle |
| `Meteor75` | Meteor75 Pro II whoop, with 1S alarms and Acro on SB ([guide](33-meteor75-pro-ii.md)) | 50 → 100 % throttle |
| `Sim` | Liftoff / Uncrashed / Velocidrone via USB joystick | optional |

**Binding is per receiver, not per model:** a receiver bound once connects to every model on the Pocket. **Model Match stays off**, so the rule is: **only one quad powered at a time.**

The dial works **also in flight** and announces its value on every 5 % change and when arming.

## Quick setup: hardly touching the radio

The ready-made models from [`config/edgetx/`](../config/edgetx/README.md) and a binding phrase. The point is **fewer clicks on the radio, so fewer mistakes**: every setting comes from a checked file instead of dozens of menu entries. It does not replace care: the files still have to be checked carefully on every quad before the first flight (step 5 below and the checklist at the end of this section).

1. **Pocket on, USB-C to the PC, choose "USB Storage (SD)".** The only choice on the radio.
2. **On the PC:** ground station page in Chrome or Edge, tab [**Update**](30-ground-station.md#update-radio-and-quads-from-the-browser): **Choose SD card**, **Flash**, eject the drive, unplug. It keeps the old files first. By hand: back up `MODELS/`, then copy `model10.yml` (Velox), `model11.yml` (Argus), `model12.yml` (Sim), `model13.yml` (Meteor75), `SCRIPTS/TELEMETRY/mnvr.lua` and the files in `SOUNDS/en` onto the card.
3. **On the radio, once:** MDL → model list → `Velox 5in`.
4. **Bind without menus, with a binding phrase:** flash the Pocket's internal module and both RP3 receivers with the ExpressLRS Configurator, all with the **same binding phrase** (e.g. `subraum-fpv`), **LBT** and the same major version. Radio and quad then connect by themselves on power-up: no bind button, no Lua script, for both quads.
5. **Check without the radio menu:** quad on USB, Betaflight Receiver tab, props off. Move sticks, switches and the dial S1: throttle down ≈ 1000 µs in every dial position.

**Careful check before the first flight, every quad, props off:**

- [ ] Right model selected on the radio (name on the main screen matches the quad)
- [ ] Betaflight Receiver tab: roll, pitch, yaw, throttle move the right bars in the right direction (AETR), centre ≈ 1500
- [ ] Throttle stick down ≈ 1000 µs in **every** dial position; dial left with stick up ≈ 1500 µs (50 %), dial right ≈ 2000 µs
- [ ] Modes tab with the radio on: SA arms, Angle always on, SC middle = turtle, SC down = beeper, SD = GPS Rescue
- [ ] Callouts heard: flight mode on every SB move and after arming, dial value every 5 %
- [ ] Failsafe: radio off → RXLOSS within a second
- [ ] Only one quad powered at a time (both are bound to the same phrase)
- [ ] **Old models without the dial** (e.g. `POCKET`, `FPV DRONE`): after the unlock they would fly the quad **untamed at full power**. Delete them on the radio or move their files from `MODELS/` into `BACKUP/` on the SD card
- [ ] First hover with the dial **fully left**, low and calm

Everything else (switches, dial, callouts, timer, battery and link alarms) is already in the files. The telemetry sensors come from this Pocket's own model, so the alarms of step 6 work without "Discover new sensors".

The steps below explain every setting and are the way to build or fix the models by hand.

## Overview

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

## Switches (target layout, every model)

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

**Which way is up?** Go by the number in the Receiver or Modes tab, not by the word: held differently, up and down swap. In these docs **up = 1000 = safe**, down = 2000.

| Value | SA | SB | SC | SD |
|---|---|---|---|---|
| **1000** ("up") | **off** | Angle | normal | normal |
| 1500 ("middle") | – | record macro (Meteor75: Acro) | turtle | – |
| **2000** ("down") | **armed** | manoeuvre, AI | beeper | GPS Rescue (Meteor75: beeper) |

Before every start all four stand on 1000 and the levers point the same way. Look once at which way that is on your radio and remember it: **it is the emergency stop.** (Noted on 2026-12-29: this pilot's SB points down at 1000.)

Arm must sit on **CH5 (AUX1)**: ExpressLRS sends that channel with every packet, the others in turn.

## Step 1: Radio basics

1. **Cells:** two Panasonic NCR18650B, charge over USB-C until the radio shows full.
2. **Firmware (optional but recommended):** update EdgeTX with EdgeTX Buddy and the internal ELRS module with the ExpressLRS Configurator (**LBT**, same major version as the receivers, here 3.x). Back up the SD card first (step 9).
3. **SYS → Hardware → Calibration:** move both sticks through the full range, centre them, confirm. Do this once after every firmware update.
4. **SYS → Hardware → USB mode:** **Ask**, so the radio asks for Joystick / Storage / Serial on every USB plug-in.
5. **SYS → Radio setup:** default channel order **AETR**, voice language as preferred, radio battery alarm at the cell's low voltage.
6. **SYS → Hardware → Internal RF:** CRSF / ExpressLRS (default on the ELRS Pocket).

## Step 2: Create the model `Velox 5in`

**MDL → Model select → New model** (choose a blank model or the quad template), then **MDL → Setup:**

1. **Name:** `Velox 5in`.
2. **Internal RF:** **CRSF** (ExpressLRS). External RF: off.
3. **Timer 1:** mode **THs** (runs while throttle is above zero), start **3:30**, countdown, voice announcements every minute. Persistent: off.
4. **Throttle warning:** on (the radio refuses to start the model with throttle up).
5. **Switch warning:** SA **up**, SC **up**; SB and SD not checked.
6. **Trims:** set the trims to **zero** and turn the throttle trim **off** (in the trim settings of the model or of each flight mode; the menu place depends on the EdgeTX version). Roll, pitch and yaw trims also stay at zero; Betaflight handles levelling.

## Step 3: Channels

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

## Step 4: ExpressLRS and binding

**SYS → Tools → ExpressLRS** (Lua script):

| Setting | Value |
|---|---|
| Packet rate | **250 Hz** |
| Telem ratio | Std |
| Switch mode | Hybrid (wide also works) |
| Model Match | **off** (see [radio profiles](15-radio.md#one-radio-two-quads)) |
| TX power | **Dynamic**, max **100 mW** |

> **Never set the telemetry ratio to 1:4.** Betaflight from 2025.12 to 2026.12.1 can then hold the throttle at zero after arming: the motors idle and the sticks do nothing ([fix](https://github.com/betaflight/betaflight/pull/16157), in 2026.12.2). Another Meteor75 pilot saw the throttle jump to full after 3 s ([report](https://github.com/premshyam/vision-autopilot/pull/14)). The Meteor75 here runs 2026.6.1. **Std** is fine. The setting is stored per model: check it with each model selected.

**Bind** (once per receiver, valid for every model):

1. Quad on a battery, props off.
2. Either use the **binding phrase** (easiest, see [quick setup](#quick-setup-hardly-touching-the-radio)): same phrase in the radio module and on the receiver, set with the ExpressLRS Configurator or the receiver's WiFi page, or plug the quad battery in and out three times so the RP3 LED double-blinks (bind mode), then **ELRS Lua → Bind**.
3. The RP3 LED turns solid: bound.

## Step 5: Check in Betaflight

USB to the PC, battery on the quad, props off.

1. **Receiver tab:** move every stick and switch. Roll, pitch, yaw, throttle move the right bars (channel map **AETR1234**); stick centre ≈ 1500, ends ≈ 1000 / 2000.
2. **Modes tab:** SA down = ARM yellow; ANGLE always yellow; SC middle = FLIP OVER AFTER CRASH, SC down = BEEPER; SD down = GPS RESCUE.
3. **Failsafe test:** switch the radio off. The Receiver tab must show **RXLOSS** / failsafe within a second. Radio on again, link back.

If a channel is reversed: fix it in **MDL → Outputs → Invert** for that channel, never in Betaflight.

## Step 6: Telemetry, alarms and callouts

*With the ready-made models everything in this step is already set. The easiest way to get them, and every newer version, is the tab [Update](30-ground-station.md#update-radio-and-quads-from-the-browser) of the ground station page: choose the card, **Flash**.*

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
| SA down | Play track | "armed", the dial value, then the flight mode |
| SA up | Play track | "disarmed" |
| SB moved | Play track | the flight mode, see below |
| L01 | Play value | RxBt, repeat every 10 s |
| L02 | Play track | "telemetry low" / haptic |

### Does telemetry arrive?

The battery warning can only work when the voltage of the quad reaches the radio. The ready-made models check that and say it:

| You hear | When | Means |
|---|---|---|
| **"telemetry okay"**, then the voltage | one second after the battery goes in, and after every landing | link and battery sensor are there, the voltage is plausible (over 15 V on 6S, over 2.5 V on 1S): the battery warning works |
| **"no telemetry"** and a vibration, every 10 s | the link is up for 8 s, but no voltage comes from the quad | the battery warning **cannot** work: do not take off. Betaflight: *Telemetry* on, right voltage meter |
| nothing at all | no link, or the quad runs on USB only | wait, or put the battery in |
| "telemetry lost" | the link breaks off in flight | said by EdgeTX itself |

The start page of the script (**TELE** key) shows it too: **TELE OK 4.3V 100%** or a blinking **NO TELEMETRY**.

"Telemetry okay" and "no telemetry" are sound files of our own, `telok.wav` and `telnok.wav`; the [Update tab](30-ground-station.md#update-radio-and-quads-from-the-browser) brings them onto the card. Without them the radio only says the voltage, which tells the same. Built as L27 to L29; an own model gets the same with: L27 = L17 AND L28, delay 1 s, only disarmed (SA up); L28 = RxBt over the plausible voltage; L29 = L17 AND NOT L16, delay 8 s; special functions *Play track* and *Play value RxBt* on L27, *Play track* every 10 s on L29.

### Every switch says what it does

| Switch | You hear |
|---|---|
| **SA** arm | "armed", dial value, flight mode · "disarmed" |
| **SB** mode | "angle mode" · "acro mode" and a vibration · "angle mode, auto" ([more](#flight-mode-callouts)) |
| **SC** | "turtle mode on" · "turtle mode off" · "buzzer active" · "buzzer off" |
| **SD** | 5 inch: "rescue mode active", "off" · Meteor75: "buzzer active", "off" |
| **SE** (Argus) | "position hold on", "off" and a vibration |
| **S1** dial | the value, every 5 % |

And without a switch, from the radio's own measurements and from what the quad reports:

| You hear | When |
|---|---|
| **"crash alarm"** and a vibration, every 4 s | the quad was armed and has switched itself off, or it lies upside down for more than 2 s. Not in turtle mode. SA off ends it |
| **"not armed"** | SA is on, but after 3 s the quad still has not armed: throttle not down, not level, no GPS fix ... |
| **"failsafe active"** | the quad reports failsafe |
| **"signal low"** and the link quality | below 70 %, every 5 s |
| **"battery low"** / **"please land"** and the voltage | 3.6 / 3.5 V per cell |

A switch flipped through its middle position stays silent there. The three alarms from the quad come from `mnvr.lua`, so the script has to stand on the model's first telemetry screen (in the ready-made models it does). *Crash alarm needs telemetry: with a broken link the radio says "telemetry lost" instead.*

### Flight mode callouts

The ready-made models say the flight mode, so it cannot be mixed up. They say it when the model is loaded, every time SB moves, once more right after arming, and when turtle mode or GPS Rescue goes off again:

| SB | Velox, Argus | Meteor75 |
|---|---|---|
| 1000 | "angle mode" | "angle mode" |
| 1500 (middle) | "angle mode" | **"acro mode"** and a vibration |
| 2000 | "angle mode, auto" | "angle mode, auto" |

"Auto" means: in this position manoeuvres and the AI may steer. Flipping quickly through the middle stays silent there. The `Sim` model says no flight mode: the game decides that, not the radio.

**Cross-check with the quad:** the callout follows the switch. The quad itself reports the mode it is really in (telemetry sensor `FM`), and `mnvr.lua` compares the two. If they differ for 3 s, for example because the Velox model is selected while the Meteor75 flies, the radio says "switch warning" and the real mode, vibrates, and repeats it every 5 s.

All of it uses the standard English EdgeTX voice files, nothing to copy. Built as L22 to L26 and special functions 14 to 23 in [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py); a test plays the switch sequence through with the switch logic of EdgeTX.

Test: with the quad on the bench, pull the voltage alarm up to 25 V for a moment and check the voice warning, then set it back to 21.0 V.

## Step 7: The taming dial (S1)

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

## Hold button SE (Argus only)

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

## Step 8: Argus and simulator models

1. **MDL → Model select → Copy** `Velox 5in`, rename to `Argus 5in`.
2. Change the input **Dial** to weight 23, offset 77, so the Argus starts at about 55 %.
3. Same Betaflight base on the Argus: paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) (very tame), and the [unlock](../config/shared/radio-taming-unlock.txt) once its dial works. Differences in feel are handled with the dial range on the radio.
4. Copy again for `Sim`: Internal RF **off**, dial optional. Simulator use:
    1. Turn the Pocket **on first**, then plug in USB-C. With the radio off it only charges.
    2. Choose **USB Joystick (HID)**.
    3. In the simulator (Liftoff, Uncrashed, Velocidrone): select the radio, calibrate, assign axes, bind arm to SA.
    4. Use the same rates as Betaflight (Actual, centre 70 with the dial fully right, max 670).

**Only one quad powered at a time:** with Model Match off, every bound quad that is switched on listens to the radio.

## Live telemetry and manoeuvres

Live telemetry and map on the PC: [ground station](30-ground-station.md). 31 scripted manoeuvres (tuning tests, figures, training, fun, macro) from the radio: [scripted manoeuvres](31-scripted-manoeuvres.md).

## Step 9: Final checks and backup

- [ ] Channel monitor: throttle down = −100 in every dial position, in every model
- [ ] Betaflight Receiver and Modes tabs checked on each quad
- [ ] Failsafe test done (radio off → RXLOSS)
- [ ] Battery in: "telemetry okay" and a plausible voltage
- [ ] Voice: armed/disarmed, flight mode, dial value, battery and link alarms heard
- [ ] **Backup:** radio on, USB, **USB Storage (SD)**, copy `MODELS/` and `RADIO/radio.yml` to the PC (and into [`config/edgetx/`](../config/edgetx/) of this repo)
- [ ] Optional: open the backup in **EdgeTX Companion** to edit and simulate on the PC

Before the first flight with the dial: hover with the dial **fully left**, it must feel like the old Betaflight beginner setup. Then follow the [field cheat sheet](20-field-cheat-sheet.md).

---

<sub>← [Meteor75 flight log 2026-12-29: first day](36-meteor75-flight-log-2026-12-29.md) · [Overview](../README.md#how-this-repo-is-organised) · [Tuning: in Betaflight or on the radio?](16-tuning-betaflight-vs-radio.md) →</sub>
