# EdgeTX files for the RadioMaster Pocket

Ready-made models and the manoeuvre script for **EdgeTX 2.10** (the version on this Pocket). The models are written by [`site-tools/edgetx_models.py`](../../site-tools/edgetx_models.py), so nothing has to be clicked together on the radio. Guides: [radio setup](../../docs/15-radio.md), [scripted manoeuvres](../../docs/31-scripted-manoeuvres.md), [ground station](../../docs/30-ground-station.md).

| File (SD card) | For | Content |
|---|---|---|
| `MODELS/model10.yml` | Velox 5in | internal ELRS, AETR, switches SA–SD, taming dial S1 50 → 100 %, manoeuvres |
| `MODELS/model11.yml` | Argus 5in | same, taming dial ≈ 55 → 100 %, plus hold button SE (locked) |
| `MODELS/model12.yml` | Sim | same switches, dial and manoeuvres, no RF (USB joystick for simulators) |
| `MODELS/model13.yml` | Meteor75 (1S whoop) | like the Velox model with 1S battery alarms (3.6 / 3.5 V); SD = beeper on this quad ([guide](../../docs/33-meteor75-pro-ii.md)) |
| `SCRIPTS/TELEMETRY/mnvr.lua` | all models | 31 scripted manoeuvres on the TELE screen; start with SB down or from the PC page |

## What is in every model

| Part | Velox | Argus | Sim | Meteor75 |
|---|---|---|---|---|
| CH1–CH4 sticks (AETR), CH5 SA arm, CH6 SB, CH7 SC turtle/beeper, CH8 SD GPS Rescue | ✓ | ✓ | ✓ | ✓ (SD = beeper) |
| Taming dial S1: GV1 throttle scale, GV2 stick travel, live in flight, spoken every 5 % and on arming | ✓ | ✓ (frozen while holding) | ✓ | ✓ |
| Manoeuvres: GV4–GV7 from `mnvr.lua`, added to the sticks only while L15 is on (SB down, sticks centred, GV7 > 0); any stick movement cuts it at once | ✓ | ✓ | ✓ | ✓ |
| Hold button SE: CH9 Position + Altitude Hold, dial sets height, GV3 = 1 to unlock | – | ✓ | – | – |
| Alarms: battery `RxBt` < 21.6 V for 3 s → "Battery low" + voltage every 15 s, "BATTERY LOW" on the manoeuvre screen; < 21.0 V for 2 s → "Please land" + voltage + vibration every 10 s, flashing "PLEASE LAND"; link `RQly` < 70, spoken | ✓ | ✓ | – | ✓ (1S: 3.6 V / 3.5 V) |
| Timer "Fly" while SA is down | ✓ | ✓ | ✓ | ✓ |

**Global variables:** GV1 `Thr`, GV2 `Stk` (dial), GV3 `Hld` (hold unlock, Argus), GV4 `Rol`, GV5 `Pit`, GV6 `Yaw`, GV7 `Act` (manoeuvres).
**Logical switches:** L01 battery, L02 link (both only while telemetry arrives, L16/L17), L03–L09 hold button (Argus), L10 disarmed, L11–L15 manoeuvre gate, L18 dial changed by 5 %, L20 battery warning 21.6 V (only while L01 is off, via L21).

**Telemetry sensors** come from this Pocket's own model ([`telemetry-sensors.yml`](telemetry-sensors.yml), ELRS + Betaflight, 15 sensors). If a quad reports more (GPS, attitude, flight mode), run "Discover new sensors" once; the existing numbers stay the same. Callouts use the standard English voice pack (`poshon`, `poshof`, `start`, `stop`). The two battery callouts `batwrn.wav` ("Battery low") and `plland.wav` ("Please land") are not in the voice pack and not in this repo; make them once and copy them to `SOUNDS/en/` on the SD card (EdgeTX wants 16-bit PCM mono, 32 kHz):

```
espeak-ng -v en-us+f3 -s 145 -w pl.wav "Please land"
espeak-ng -v en-us+f3 -s 150 -w bl.wav "Battery low"
ffmpeg -i pl.wav -af loudnorm=I=-14 -ar 32000 -ac 1 -c:a pcm_s16le plland.wav
ffmpeg -i bl.wav -af loudnorm=I=-14 -ar 32000 -ac 1 -c:a pcm_s16le batwrn.wav
```

Without the files the radio still speaks the voltage and vibrates.

**Old models:** once a quad has the Betaflight [unlock](../shared/radio-taming-unlock.txt), a model without the taming dial (here `POCKET`, `FPV DRONE`) flies it untamed at full power. Move `model00.yml`–`model03.yml` into `BACKUP/` after the new models work.

## Install

**Radio setting first:** SYS → PAGE> to **HARDWARE** → Switches: **SA and SD must be 2POS** (latching), SB/SC 3POS, SE 2POS. With SA set to "Toggle" (this Pocket's old setting) the radio re-reads SA all the time: the arming callout repeats, and the arm channel is not reliable.

1. **Back up first:** Pocket on, USB-C, **USB Storage (SD)**, copy the whole `MODELS/` folder and `RADIO/radio.yml` to the PC.
2. Copy `model10.yml`, `model11.yml`, `model12.yml`, `model13.yml` into `MODELS/` and `mnvr.lua` into `SCRIPTS/TELEMETRY/` on the SD card, next to the existing `model00.yml`–`model03.yml` (POCKET, FPV DRONE, DELTA, HELI), eject, unplug.
3. MDL → model select: the three models appear, plus `Meteor75`. Select the one for your quad.
4. **Check before binding, props off:** channel monitor: throttle stick down = **−100 in every dial position**, dial left with stick up = 0, dial right = +100; switches SA–SD move CH5–CH8.
5. Bind: easiest with a **binding phrase** flashed into the Pocket and both receivers ([quick setup](../../docs/15-radio.md#quick-setup-hardly-touching-the-radio)). Then continue with [step 5](../../docs/15-radio.md#step-5-check-in-betaflight) and [step 6](../../docs/15-radio.md#step-6-telemetry-alarms-and-callouts).

**Status 2026-12-29:** all four models and the current `mnvr.lua` are on the Pocket; both battery callouts heard with the Meteor75, sticks and switches reach the ground station.

**Installing and updating:** tab *Update* of the ground station page ([how](../../docs/30-ground-station.md#update-radio-and-quads-from-the-browser)): choose the SD card, **Flash**; backup, comparison and way back included. Versions: [`../releases.yml`](../releases.yml).

**New since then, not on the Pocket yet:** [flight mode callouts](../../docs/15-radio.md#flight-mode-callouts) with their cross-check, and ["telemetry okay" / "no telemetry"](../../docs/15-radio.md#does-telemetry-arrive). Also [every switch in both directions, crash alarm, "not armed"](../../docs/15-radio.md#every-switch-says-what-it-does).

**First test 2026-12-27:** all three models and `mnvr.lua` loaded without warnings. Manoeuvre screen runs (TELE), arming callout once, SA/SD set to 2POS. Two fixes came from this first real test: no `table` library on black-and-white radios, and play functions must be written as `param,repeat`. Checked with the Velox: taming dial in the Betaflight Receiver tab, telemetry arrives on the Pocket (MDL → Telemetry: RxBt, Curr, Capa, Bat%, RQly live), so the battery warnings work. Still to check: manoeuvres in the simulator.
