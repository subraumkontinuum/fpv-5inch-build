# Tuning: in Betaflight or on the radio?

> **Final setup for both quads:** Betaflight carries the **same base configuration** on the Velox and the Argus ([`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt)): modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms, OSD. The base is **very tame by default** (50 % throttle, calm rates), so a quad is safe even before its radio setup exists. Once the taming dial works, [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) hands the taming to the radio. From then on **slower or faster is set with one dial on the Pocket (S1)**, stepless from 50 to 100 %, also in flight, with a spoken callout.

There are three ways to tame (and later un-tame) the quads: limits on the flight controller (A), five fixed stages on the radio (B), or one stepless dial on the radio (C). C is the chosen way; A and B are documented at the end.

## Summary and decision

**Decision: way C, the taming dial on the radio.** The S1 dial on the Pocket scales throttle and stick travel together, from very tame (dial left) to full power (dial right). It works **in flight too**, so the power can be raised bit by bit while flying. Every change of 5 % is announced, and the value is announced again when arming. Freezing it while armed is a one-line option. Each quad has its own radio model with its own range (the Argus starts a bit higher because of its 1750 KV motors). Betaflight carries the same base on both quads.

![Taming dial: throttle and stick travel per dial position](images/taming-dial.png)

| What | Where | Why |
|---|---|---|
| Taming (throttle scale, stick travel) | **Radio**: dial S1 → GV1 / GV2, live in flight (freeze optional) | stepless, one place for all quads, no quad needs to be connected |
| Range per quad (Velox from 50 %, Argus from 55 %) | **Radio**: the dial input of each quad's model | each model belongs to one quad |
| `thr_mid`, `thr_expo` | **Betaflight**, same base | 19 once the radio scales throttle |
| `angle_limit`, PIDs, filters | **Betaflight**, per quad | the radio cannot replace them |
| Modes, failsafe, GPS Rescue, VTX, OSD | **Betaflight**, per quad | quad functions |
| Betaflight throttle limit | **50 % in the base** (safe default), **OFF** after the unlock | with the dial active, the limits would otherwise multiply |
| Timers, callouts, alarms | **Radio** | radio functions |

| | A: Betaflight | B: Radio, five stages | **C: Radio, one dial (chosen)** |
|---|---|---|---|
| Where the limits live | flight controller, per quad | radio model, per quad | radio model, per quad |
| Edit comfortably | Betaflight app, quad connected | EdgeTX Companion or the radio | **turn the dial**, setup in Companion or on the radio |
| Steps | 3 stages | 5 stages (trim buttons) | **stepless**, also in flight |
| Backup | `diff all` | `MODELS/*.yml` | `MODELS/*.yml` |
| Blackbox shows the limit | yes | no, only the reduced stick input | no, only the reduced stick input |
| Someone else's radio | quad stays tamed | quad flies untamed | quad flies untamed |
| Needs a pot | no | no | yes: the Pocket has **S1** |

**Never limit the same thing twice.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active.

### Editing on the PC: EdgeTX Companion

1. Install **EdgeTX Companion** (free, Windows/macOS/Linux) in the version matching the radio's EdgeTX.
2. Radio on, USB in, choose **USB Storage (SD)**.
3. Companion: **Read Models and Settings from Radio**. Save a copy as backup first.
4. Edit the model: Flight Modes, Global Variables, Inputs, Mixes, Special Functions, Timers. Companion's simulator shows the channel outputs live; check that throttle stick down gives −100 in every flight mode.
5. **Write Models and Settings to Radio**, unplug, select the model.
6. Props off: check the Betaflight Receiver tab before flying.

In the field, GV values can also be changed directly on the radio: MDL → Global Variables.

### Moving from the current setup (Betaflight limits) to the dial

1. Radio first: set up the dial ([radio setup, step 7](15-radio.md#step-7-the-taming-dial-s1)).
2. Channel monitor and Receiver tab check, props off: throttle stick down = −100 in every dial position.
3. Then the Betaflight unlock: paste [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) (`throttle_limit_type = OFF`, `throttle_limit_percent = 100`, `roll_rc_rate = 7`, `pitch_rc_rate = 7`, `thr_mid = 19`). Keep `thr_expo` and `angle_limit`.

   **Why `thr_mid` changes:** Betaflight now receives the already scaled signal. Hover needs ≈ 18.5 % throttle; before, that was 37 % stick × 50 % limit. Now Betaflight sees ≈ 19 % at hover whatever the dial says, so the curve centre moves to 19. With the dial fully left the hover stick stays at about 37 %; further right it moves lower.
4. First hover with the dial fully left: it should feel like the old beginner setup.
5. Check `thr_mid` from the blackbox of that flight (`tools/bbl_summary.py`, `hover_stick`).

## Way C: the taming dial (chosen)

The radio sends a reduced signal; Betaflight runs with full limits. One dial sets how much.

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | Feels like |
|---|---|---|---|
| fully left | 50 % / 60 % | 55 % / 60 % | current beginner setup |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | a bit livelier |
| middle | 75 % / 80 % | ≈ 78 % / 80 % | confident cruising |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | almost full |
| fully right | 100 % / 100 % | 100 % / 100 % | full power |

The Argus range starts 5 % higher (lower KV), so both quads feel about the same at the same dial position.

### 1. Betaflight to "full" (the unlock file)

Only once the dial is set up and checked; until then the very tame base stays. Same as [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt):

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
set thr_mid = 19
save
```

Keep `angle_limit` and `thr_expo`. `thr_mid` moves from 37 to 19 because Betaflight now sees the scaled throttle (see the migration steps above).

### 2. Throttle scaled by the dial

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

GV1 follows the dial S1 at all times (step 4), also in flight.

**Check before every first flight with these mixes (props off):** EdgeTX channel monitor, throttle stick down: CH3 must read −100 in every dial position. Throttle stick up: CH3 follows the dial (left 0 = 50 %, right +100 = 100 %). Then in the Betaflight Receiver tab: stick down = about 1000.

### 3. Stick travel from the dial

**MDL → Inputs:** Ail and Ele get weight **GV2** (60–100, also set by the dial). Yaw stays at 100. In Angle mode the reduced stick travel also limits the tilt (60 % stick ≈ 60 % of `angle_limit`); in Acro it limits the rotation rate.

### 4. Live in flight, announced on change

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

### 5. Learning plan

| Sessions | Dial position |
|---|---|
| first 5–10 packs | fully left |
| when hover and landing feel relaxed | a quarter turn |
| when forward flight and turns feel relaxed | half |
| later | three quarters, then right |

Raise it in small steps, in flight with height and space or on the ground between packs. Go back left at any time if it gets too lively. Mark the dial position with tape or a pen so it does not move by accident; the radio announces the value on every change and when arming.

### 6. Optional: rates from the same dial in Betaflight

Instead of reducing stick travel on the radio, Betaflight can set the centre rate from the dial. Put S1 on its own channel (MDL → Mixer, **CH10** = AUX6, source S1, weight 100) and add an adjustment:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX6 | 900–2100 | Pitch & Roll RC Rate | AUX6 |

Centre 55, scale so that dial left gives 40 and dial right gives 70; check live on the PID Tuning tab (props off). Then leave the stick weight (GV2) at 100.

### Limits of way C

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own radio model; someone else's radio flies the quad untamed.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.
- Some Pocket pots jitter; a jitter of 1–2 % does not matter, a worn pot can be replaced cheaply.

## Alternatives considered

Kept for reference; not set up on the quads.

### Way B: five stages on the trim buttons

Five fixed stages per model, stepped with the throttle trim buttons, locked while armed. Same throttle mix and stick weight as way C, but GV1 / GV2 come from five flight modes instead of the dial.

#### 3. Rates and tilt on the radio: weight and expo

EdgeTX **MDL → Inputs**, for Ail and Ele two lines each, switched by the stage switch:

| Stage | Weight | Expo |
|---|---|---|
| tame | 60 % | 30 |
| normal | 100 % | 0 |

In Angle mode the reduced weight also limits the tilt angle (60 % stick ≈ 60 % of `angle_limit`). In Acro it limits the rotation rate.

#### 4. Several profiles inside one radio model: flight modes and global variables

EdgeTX can hold several profiles in **one** model: up to 9 **flight modes** (FM0–FM8), each with its own values for **global variables** (GV1–GV9). A switch selects the flight mode; the mixes read the GV values.

| Flight mode | Switch position | GV1 throttle scale | GV2 roll/pitch weight | Callout |
|---|---|---|---|---|
| FM0 "Tame" | low | 50 | 60 | "tame" |
| FM1 "Medium" | middle | 75 | 80 | "medium" |
| FM2 "Full" | high | 100 | 100 | "full" |

Setup:

1. **MDL → Flight Modes**: FM1 active on the switch middle position, FM2 on high; FM0 is the default (low). Give them names.
2. **MDL → Global Variables**: set GV1 and GV2 per flight mode as in the table.
3. **Throttle mix (step 2)**: line 2 source = MAX, weight = **GV1**, offset 0, Multiply. (MAX × GV1 % = 0.5 … 1.0.)
4. **Inputs (step 3)**: Ail and Ele one line each with weight = **GV2**.
5. **MDL → Special Functions**: on each flight mode, play its name, so the radio announces the stage.
6. The current flight mode name shows on the radio's main screen.

Each quad's model gets its own GV values (e.g. the Argus 1750 KV starts at 55 % instead of 50 %), all on the same switch. The same check applies: throttle stick down = −100 in every flight mode.

#### 5. Five stages per model, stepped with a button

The plan for the two quads: **one radio model per quad, five stages in each**, from tame to full power. The Pocket has no 5-position switch, so the stage is stepped up and down with the **throttle trim buttons** (unused in FPV) and locked while armed.

**Stage values**

| Stage | Velox 5in (1950 KV): throttle / stick | Argus 5in (1750 KV): throttle / stick | Feel |
|---|---|---|---|
| 1 | 50 % / 60 % | 55 % / 60 % | current beginner setup |
| 2 | 60 % / 70 % | 65 % / 70 % | a bit livelier |
| 3 | 70 % / 80 % | 75 % / 80 % | confident cruising |
| 4 | 85 % / 90 % | 90 % / 90 % | almost full |
| 5 | 100 % / 100 % | 100 % / 100 % | full power |

The Argus gets 5 % more throttle per stage (lower KV), so both quads feel about the same at the same stage.

**How it is built in EdgeTX** (per model)

| Element | Setting | Purpose |
|---|---|---|
| GV3 "Stage" | range 1–5, same value in all flight modes | the current stage, kept per model |
| L10 | SA up (disarmed) | stage may only change while disarmed |
| SF: button "up" AND L10 | Adjust GV3, increment +1 | step up |
| SF: button "down" AND L10 | Adjust GV3, increment −1 | step down |
| L11–L15 | GV3 == 1 … 5 | one logical switch per stage |
| FM1–FM4 | active on L12–L15 (FM0 = stage 1) | one flight mode per stage |
| GV1 / GV2 per flight mode | throttle scale / stick weight from the table | the values the mixes read |
| Throttle mix (step 2) | line 2: MAX × GV1, Multiply | throttle scaled, low stick stays −100 |
| Inputs Ail / Ele (step 3) | weight GV2 | stick travel per stage |
| SF: on GV3 change / on power-up | Play Value GV3 ("stage 3") | spoken stage, also after switching models |

**Rules**

- Stage changes are ignored while armed (L10). The quad never jumps in flight.
- Each model remembers its own stage; after power-up or a model change the radio announces it.
- Throttle stick down = −100 in every stage (channel monitor check after setting up).
- Betaflight throttle limit OFF on both quads; `thr_mid`, `angle_limit` and failsafe stay in Betaflight per quad.
- The trim buttons appear in the EdgeTX switch list as the throttle trim up/down; the exact label depends on the EdgeTX version.

#### Limits of way B

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own tuned radio model; moving a receiver to another quad takes the radio settings along unintentionally.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.

### Way A: Betaflight rate profiles

Throttle limit, `thr_mid`, `thr_expo` and rates are stored per **rate profile**. Three profiles become three taming stages; a switch on the radio picks one.

#### 1. Create the profiles (CLI)

```
rateprofile 0
set throttle_limit_type = SCALE
set throttle_limit_percent = 50
set roll_rc_rate = 4
set pitch_rc_rate = 4
set thr_mid = 37
set thr_expo = 50

rateprofile 1
set throttle_limit_type = SCALE
set throttle_limit_percent = 65
set roll_rc_rate = 5
set pitch_rc_rate = 5
set thr_mid = 37
set thr_expo = 50

rateprofile 2
set throttle_limit_type = SCALE
set throttle_limit_percent = 80
set roll_rc_rate = 6
set pitch_rc_rate = 6
set thr_mid = 37
set thr_expo = 50

rateprofile 0
save
```

For the Argus (1750 KV), set `thr_mid` from its own blackbox hover point (expected 40–45).

#### 2. Free channel on the radio

1. EdgeTX: **MDL → Mixer**, a free channel, e.g. **CH9** (= AUX5 in Betaflight), source = a free 3-position switch, weight 100.
2. Betaflight **Receiver** tab: AUX5 must show about 1000 / 1500 / 2000 in the three positions.

#### 3. Assign the stage switch

Betaflight **Adjustments** tab, one row:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX5 | 900–2100 | Rate Profile Selection | AUX5 |

Low = profile 1 (50 %), middle = profile 2 (65 %), high = profile 3 (80 %).

#### 4. Show it in the OSD

Betaflight **OSD** tab: enable **Rate Profile**. The active stage is always visible in the goggles.

#### 5. Optional: stepless rates with a pot

Only if the radio has a pot. Adjustments tab, second row: when AUX6 is in range 900–2100, apply **Pitch & Roll RC Rate** via AUX6. The pot then sets the centre rate continuously, e.g. 40 to 70. This is safe in flight because it only changes steering, not power.

#### Limits of way A

- `angle_limit` (30°) belongs to the **PID profile** and does not change with the stage.
- Throttle cannot be set steplessly from a pot in Betaflight; only the three stages.

## Safety, all ways

- **Change the throttle limit in flight only slowly and with height.** The same stick position suddenly means more or less power, so the quad climbs or sinks. With ways A and B change stages only on the ground.
- After every change: props off, check the Receiver tab and the Modes tab, then a short hover at low height.

---

<sub>← [Radio: one Pocket for both quads](15-radio.md) · [Overview](../README.md#how-this-repo-is-organised) · [Video and ground station](17-video.md) →</sub>
