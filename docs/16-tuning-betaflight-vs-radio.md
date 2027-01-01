# Taming dial: slower or faster with one turn

The dial **S1** on the Pocket scales throttle and stick travel together, stepless from 50 to 100 %, also in flight, with a spoken callout. Betaflight carries the same base on both 5" quads ([`base-both-quads.txt`](../config/shared/base-both-quads.txt)), and that is **very tame by default** (50 % throttle, calm rates): a quad is safe even before its radio is set up. Only when the dial works, [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) hands the taming to the radio.

![Taming dial: throttle and stick travel per dial position](images/taming-dial.png)

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | Feels like |
|---|---|---|---|
| fully left | 50 % / 60 % | 55 % / 60 % | current beginner setup |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | a bit livelier |
| middle | 75 % / 80 % | ≈ 78 % / 80 % | confident cruising |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | almost full |
| fully right | 100 % / 100 % | 100 % / 100 % | full power |

The Argus range starts 5 % higher (lower KV), so both quads feel about the same at the same dial position.

## What is set where

| What | Where |
|---|---|
| Throttle scale and stick travel | **radio**: S1 → GV1 / GV2. Each quad has its own model with its own range |
| `thr_mid`, `thr_expo`, modes, failsafe, OSD, battery alarms | **Betaflight**, the same base |
| `angle_limit`, PIDs, filters, VTX, GPS Rescue | **Betaflight**, per quad |
| Throttle limit in Betaflight | **50 %** in the base, **OFF** after the unlock |
| Timers, callouts, alarms | **radio** |

**Never limit the same thing twice.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active.

## Setting it up

The finished models do all this already ([copy them](../config/edgetx/README.md), or [click by click](15-radio.md#step-7-the-taming-dial-s1)). What is in them:

### 1. Throttle scaled by the dial

Throttle must always reach the bottom (−100 % = 1000 µs), whatever the scale, otherwise the quad will not arm and has no idle. The formula is:

```latex
T_{out} = -100 + (T_{stick} + 100) \cdot k \qquad k = 0.5 \ldots 1.0
```

EdgeTX **MDL → Mixer**, throttle channel (CH3 with AETR order), three lines:

| Line | Source | Weight | Offset | Multiplex | Result |
|---|---|---|---|---|---|
| 1 | Thr | 100 | 100 | Add | 0 … 200 |
| 2 | MAX | **GV1** (set by the dial, 50–100) | 0 | **Multiply** | × 0.5 … 1.0 |
| 3 | MAX | −100 | 0 | Add | −100 … +100 |

GV1 follows the dial S1 at all times (step 3), also in flight.

**Check before every first flight with these mixes (props off):** EdgeTX channel monitor, throttle stick down: CH3 must read −100 in every dial position. Throttle stick up: CH3 follows the dial (left 0 = 50 %, right +100 = 100 %). Then in the Betaflight Receiver tab: stick down = about 1000.

### 2. Stick travel from the dial

**MDL → Inputs:** Ail and Ele get weight **GV2** (60–100, also set by the dial). Yaw stays at 100. In Angle mode the reduced stick travel also limits the tilt (60 % stick ≈ 60 % of `angle_limit`); in Acro it limits the rotation rate.

### 3. Live in flight, announced on change

| Element | Setting | Purpose |
|---|---|---|
| Input "Dial" | source S1, weight 25, offset 75 (Argus: 23 / 77) | dial left = 50 (Argus ≈ 55), right = 100 |
| Input "DialS" | source S1, weight 20, offset 80 | dial left = 60, right = 100 |
| SF: ON → Adjust GV1 | source [I] Dial | throttle scale follows the dial |
| SF: ON → Adjust GV2 | source [I] DialS | stick travel follows the dial |
| L18: \|Δ\| ≥ x | GV1, x = 5 | the dial moved by 5 % or more |
| SF: L18 → Play value | GV1 | spoken value, e.g. "65 percent" |
| SF: SA down → Play value | GV1 | announces the value when arming |

**Turning the dial in flight:** at the same stick position the power changes, so the quad climbs (dial right) or sinks (dial left). Turn it slowly, about 5 % at a time, with height and space, and correct with the throttle stick. Never near the ground and never during landing.

Before every arm, listen to the callout: a dial bumped in the bag means a different start value.

**Option: freeze while armed.** Set the trigger of both Adjust functions to **L10** (SA up = disarmed) instead of ON. Then the GVs keep their value in flight and follow the dial again after disarming; useful for the very first flights.

The clicks are in [radio setup, step 7](15-radio.md#step-7-the-taming-dial-s1).

### 4. Betaflight: the unlock

Only once the dial is checked, props off:

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
set thr_mid = 19
save
```

Keep `angle_limit` and `thr_expo`. **Why `thr_mid` changes:** hover needs ≈ 18.5 % throttle. Before, that was 37 % stick × 50 % limit; now Betaflight gets the scaled signal and sees ≈ 19 % at hover whatever the dial says. With the dial fully left the hover stick stays at about 37 %, further right it moves lower. The first hover fully left should feel like the old setup; then check `thr_mid` from that flight's blackbox (`tools/bbl_summary.py`, `hover_stick`).

## Learning plan

| Sessions | Dial position |
|---|---|
| first 5–10 packs | fully left |
| when hover and landing feel relaxed | a quarter turn |
| when forward flight and turns feel relaxed | half |
| later | three quarters, then right |

Raise it in small steps, in flight with height and space or on the ground between packs. Go back left at any time if it gets too lively. Mark the dial position with tape or a pen so it does not move by accident; the radio announces the value on every change and when arming.

## Good to know

- **The limit is invisible in the blackbox:** the log only shows a smaller stick input.
- **Someone else's radio flies the quad untamed.** Every quad needs its own radio model.
- A mistake in the throttle mix can stop arming or idle: the channel monitor check is mandatory. After every change: props off, Receiver tab, Modes tab, then a short hover at low height.
- Some Pocket pots jitter; 1 to 2 % does not matter, a worn pot can be replaced cheaply.
- **Editing on the PC:** EdgeTX Companion in the version of the radio, radio on **USB Storage (SD)**, *Read Models and Settings from Radio*, save a copy, edit, write back. Its simulator shows the channels live.

### Optional: rates from the same dial in Betaflight

Instead of reducing stick travel on the radio, Betaflight can set the centre rate from the dial. Put S1 on its own channel (MDL → Mixer, **CH10** = AUX6, source S1, weight 100) and add an adjustment:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX6 | 900–2100 | Pitch & Roll RC Rate | AUX6 |

Centre 55, scale so that dial left gives 40 and dial right gives 70; check live on the PID Tuning tab (props off). Then leave the stick weight (GV2) at 100.

## Ways not taken

| Way | How | Why not |
|---|---|---|
| **Betaflight rate profiles** | three profiles with 50 / 65 / 80 % throttle limit (`throttle_limit_type = SCALE`) and RC rate 4 / 5 / 6, chosen by a 3-position switch on a free channel (Adjustments tab: *Rate Profile Selection*), shown in the OSD | only three stages, throttle cannot be set steplessly from a pot, the quad has to be connected to change one. Good points: the limit is in the blackbox, and the quad stays tamed on any radio |
| **Five stages on the radio** | the same mixes, but GV1 and GV2 come from five flight modes, stepped with the throttle trim buttons and only while disarmed: 50 / 60 / 70 / 85 / 100 % | the dial does the same without steps and in flight |

---

<sub>← [Radio: one Pocket for all quads](15-radio.md) · [Overview](../README.md#how-this-repo-is-organised) · [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) →</sub>
