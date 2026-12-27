# EdgeTX files for the RadioMaster Pocket

Ready-made models and the manoeuvre script for **EdgeTX 2.10** (the version on this Pocket). The models are written by [`site-tools/edgetx_models.py`](../../site-tools/edgetx_models.py), so nothing has to be clicked together on the radio. Guides: [radio setup](../../docs/15-radio.md), [scripted manoeuvres](../../docs/31-scripted-manoeuvres.md), [ground station](../../docs/30-ground-station.md).

| File (SD card) | For | Content |
|---|---|---|
| `MODELS/model10.yml` | Velox 5in | internal ELRS, AETR, switches SA–SD, taming dial S1 50 → 100 %, manoeuvres |
| `MODELS/model11.yml` | Argus 5in | same, taming dial ≈ 55 → 100 %, plus hold button SE (locked) |
| `MODELS/model12.yml` | Sim | same switches, dial and manoeuvres, no RF (USB joystick for simulators) |
| `SCRIPTS/TELEMETRY/mnvr.lua` | all models | 31 scripted manoeuvres on the TELE screen; start with SB down or from the PC page |

## What is in every model

| Part | Velox | Argus | Sim |
|---|---|---|---|
| CH1–CH4 sticks (AETR), CH5 SA arm, CH6 SB, CH7 SC turtle/beeper, CH8 SD GPS Rescue | ✓ | ✓ | ✓ |
| Taming dial S1: GV1 throttle scale, GV2 stick travel, live in flight, spoken every 5 % and on arming | ✓ | ✓ (frozen while holding) | ✓ |
| Manoeuvres: GV4–GV7 from `mnvr.lua`, gate L11–L15 (SB down, sticks centred, max 25 s) | ✓ | ✓ | ✓ |
| Hold button SE: CH9 Position + Altitude Hold, dial sets height, GV3 = 1 to unlock | – | ✓ | – |
| Alarms: battery `RxBt` < 21.0 V for 2 s, link `RQly` < 70, spoken | ✓ | ✓ | – |
| Timer "Fly" while SA is down | ✓ | ✓ | ✓ |

**Global variables:** GV1 `Thr`, GV2 `Stk` (dial), GV3 `Hld` (hold unlock, Argus), GV4 `Rol`, GV5 `Pit`, GV6 `Yaw`, GV7 `Act` (manoeuvres).
**Logical switches:** L01 battery, L02 link (both only while telemetry arrives, L16/L17), L03–L09 hold button (Argus), L10 disarmed, L11–L15 manoeuvre gate, L18 dial changed by 5 %.

**Telemetry sensors** come from this Pocket's own model ([`telemetry-sensors.yml`](telemetry-sensors.yml), ELRS + Betaflight, 14 sensors). If a quad reports more (GPS, attitude, flight mode), run "Discover new sensors" once; the existing numbers stay the same. Callouts use the standard English voice pack (`poshon`, `poshof`, `start`, `stop`).

**Old models:** once a quad has the Betaflight [unlock](../shared/radio-taming-unlock.txt), a model without the taming dial (here `POCKET`, `FPV DRONE`) flies it untamed at full power. Move `model00.yml`–`model03.yml` into `BACKUP/` after the new models work.

## Install

**Radio setting first:** SYS → PAGE> to **HARDWARE** → Switches: **SA and SD must be 2POS** (latching), SB/SC 3POS, SE 2POS. With SA set to "Toggle" (this Pocket's old setting) the radio re-reads SA all the time: the arming callout repeats, and the arm channel is not reliable.


1. **Back up first:** Pocket on, USB-C, **USB Storage (SD)**, copy the whole `MODELS/` folder and `RADIO/radio.yml` to the PC.
2. Copy `model10.yml`, `model11.yml`, `model12.yml` into `MODELS/` and `mnvr.lua` into `SCRIPTS/TELEMETRY/` on the SD card, next to the existing `model00.yml`–`model03.yml` (POCKET, FPV DRONE, DELTA, HELI), eject, unplug.
3. MDL → model select: the three models appear. Select `Velox 5in`.
4. **Check before binding, props off:** channel monitor: throttle stick down = **−100 in every dial position**, dial left with stick up = 0, dial right = +100; switches SA–SD move CH5–CH8.
5. Bind: easiest with a **binding phrase** flashed into the Pocket and both receivers ([quick setup](../../docs/15-radio.md#quick-setup-hardly-touching-the-radio)). Then continue with [step 5](../../docs/15-radio.md#step-5-check-in-betaflight) and [step 6](../../docs/15-radio.md#step-6-telemetry-alarms-and-callouts).

**Status 2026-12-27:** the models of 2026-12-26 loaded on the Pocket without warnings and the taming dial works in the simulator (direction, callouts). New since then and not yet loaded on the radio: manoeuvre script, manoeuvre gate and the Argus hold button (checked with a Lua test harness, `site-tools/mnvr_test.lua`). Velox and Argus models still to be checked on the quads (channel monitor, Receiver tab). The files are written from the EdgeTX source format and checked against this Pocket's own 2.10.0 model files; if the radio rejects or changes something, it shows a warning when loading. Then set the model up by hand from the guide and send the exported file back, so it can be fixed here.
