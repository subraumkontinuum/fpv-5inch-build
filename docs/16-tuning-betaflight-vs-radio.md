# Tuning: in Betaflight or on the radio?

> **Final setup for both quads:** Betaflight carries the **same base configuration** on the Velox and the Argus ([`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt)): modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms, OSD. The base is **very tame by default** (50 % throttle, calm rates), so a quad is safe even before its radio stages exist. Once the stages work, [`radio-stages-unlock.txt`](../config/shared/radio-stages-unlock.txt) hands the taming to the radio. Only the hardware lines differ (ports, alignment, motor direction, VTX protocol, sensor scales). **Slower or faster is then changed only on the radio**, with the five stages per model.

There are three ways to tame (and later un-tame) the quads: store the limits on the flight controller with Betaflight (A), shape the stick signals on the radio with EdgeTX (B), or one stepless dial that combines both (C). All three are described in full below.

## Summary and decision

**Decision: way B, managed on the radio.** Profiles live in EdgeTX as flight modes with global variables, one radio model per quad, edited comfortably on the PC with EdgeTX Companion or directly on the radio in the field. The **base tuning stays on each quad** in Betaflight. Ways A and C remain documented as alternatives.

![Five taming stages: max throttle and stick travel per stage](images/taming-stages.png)

*Stage values from the [radio setup, step 7d](15-radio.md#step-7-five-taming-stages): the Argus starts a bit higher because of its 1750 KV motors.*

| What | Where | Why |
|---|---|---|
| Taming stages (throttle scale, stick weight) | **Radio**: 5 stages per model (flight modes + GVs), stepped with buttons, locked while armed | one place for all quads, editable without connecting a quad |
| Stage per quad (e.g. Argus starts at 55 %) | **Radio**: own GV values in each quad's model | each model belongs to one quad |
| `thr_mid`, `thr_expo` | **Betaflight**, per quad | matches the hover point of that quad's motors (19 for the Velox once the radio scales throttle) |
| `angle_limit`, PIDs, filters | **Betaflight**, per quad | the radio cannot replace them |
| Modes, failsafe, GPS Rescue, VTX, OSD | **Betaflight**, per quad | quad functions |
| Betaflight throttle limit | **50 % in the base** (safe default), **OFF** after the unlock | with radio stages on, the limits would otherwise multiply |
| Timers, callouts, alarms | **Radio** | radio functions |

| | A: Betaflight | B: Radio (EdgeTX) | C: one stepless dial |
|---|---|---|---|
| Where the stages live | flight controller, per quad | radio model, per quad | radio (throttle) + Betaflight (rates) |
| Edit comfortably | Betaflight app, quad connected | **EdgeTX Companion on the PC, or on the radio** | both |
| Steps | 3 stages | 5 stages (up to 9 flight modes) | stepless |
| Backup | `diff all` | `MODELS/*.yml` | both |
| Blackbox shows the stage | yes | no, only the reduced stick input | partly (rates) |
| Someone else's radio | quad stays tamed | **quad flies untamed** | throttle untamed |
| Needs a pot | no | no | yes |

**Never limit the same thing twice.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active.

### Editing on the PC: EdgeTX Companion

1. Install **EdgeTX Companion** (free, Windows/macOS/Linux) in the version matching the radio's EdgeTX.
2. Radio on, USB in, choose **USB Storage (SD)**.
3. Companion: **Read Models and Settings from Radio**. Save a copy as backup first.
4. Edit the model: Flight Modes, Global Variables, Inputs, Mixes, Special Functions, Timers. Companion's simulator shows the channel outputs live; check that throttle stick down gives −100 in every flight mode.
5. **Write Models and Settings to Radio**, unplug, select the model.
6. Props off: check the Betaflight Receiver tab before flying.

In the field, GV values can also be changed directly on the radio: MDL → Global Variables.

### Moving from the current setup (Betaflight limits) to way B

1. Radio stages first (steps 2–4 below), then the Betaflight unlock: paste [`radio-stages-unlock.txt`](../config/shared/radio-stages-unlock.txt) (`throttle_limit_type = OFF`, `throttle_limit_percent = 100`, `roll_rc_rate = 7`, `pitch_rc_rate = 7`, `thr_mid = 19`). Keep `thr_expo` and `angle_limit`.

   **Why `thr_mid` changes:** Betaflight now receives the already scaled signal. Hover needs ≈ 18.5 % throttle; before, that was 37 % stick × 50 % limit. Now Betaflight sees ≈ 19 % at hover in every stage, so the curve centre moves to 19. In stage 1 the hover stick stays at about 37 %; in higher stages it moves lower.
2. Radio: set up way B, steps 2–4 (throttle mix, inputs, flight modes and GVs). Start in FM0 "Tame" (50 % / 60 %).
3. Channel monitor and Receiver tab check, props off.
4. First hover in FM0: it should feel like the current beginner setup.
5. Check `thr_mid` from the blackbox of that flight (`tools/bbl_summary.py`, `hover_stick`).

## Way B: shaping on the radio (EdgeTX, chosen)

The radio sends a reduced signal; Betaflight runs with full limits.

### 1. Betaflight to "full" (the unlock file)

Only once the radio stages are set up; until then the very tame base stays. Same as [`radio-stages-unlock.txt`](../config/shared/radio-stages-unlock.txt):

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

### 2. Throttle scaled with a pot or switch

Throttle must always reach the bottom (−100 % = 1000 µs), whatever the scale, otherwise the quad will not arm and has no idle. The formula is:

```latex
T_{out} = -100 + (T_{stick} + 100) \cdot k \qquad k = 0.5 \ldots 1.0
```

EdgeTX **MDL → Mixer**, throttle channel (CH3 with AETR order), three lines:

| Line | Source | Weight | Offset | Multiplex | Result |
|---|---|---|---|---|---|
| 1 | Thr | 100 | 100 | Add | 0 … 200 |
| 2 | pot (e.g. S1) or 3-pos switch | 25 | 75 | **Multiply** | × 0.5 … 1.0 |
| 3 | MAX | −100 | 0 | Add | −100 … +100 |

- With a **pot**: stepless from 50 % (pot left) to 100 % (pot right).
- With a **3-position switch**: 50 % / 75 % / 100 %.

**Check before every first flight with these mixes (props off):** EdgeTX channel monitor, throttle stick down: CH3 must read −100 in every pot/switch position. Throttle stick up: CH3 follows the pot. Then in the Betaflight Receiver tab: stick down = about 1000.

### 3. Rates and tilt on the radio: weight and expo

EdgeTX **MDL → Inputs**, for Ail and Ele two lines each, switched by the stage switch:

| Stage | Weight | Expo |
|---|---|---|
| tame | 60 % | 30 |
| normal | 100 % | 0 |

In Angle mode the reduced weight also limits the tilt angle (60 % stick ≈ 60 % of `angle_limit`). In Acro it limits the rotation rate.

### 4. Several profiles inside one radio model: flight modes and global variables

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

### 5. Five stages per model, stepped with a button

The plan for the two quads: **one radio model per quad, five stages in each**, from tame to full power. The Pocket has no 5-position switch, so the stage is stepped up and down with the **throttle trim buttons** (unused in FPV) and locked while armed. The clicks are in [Radio setup, step 7](15-radio.md#step-7-five-taming-stages).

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

### Limits of way B

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own tuned radio model; moving a receiver to another quad takes the radio settings along unintentionally.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.

## Alternatives considered

Both were documented in full before the decision for way B and still work; they are kept here for reference.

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

### Way C: one stepless dial, slow first, then faster bit by bit

Two variants: rates via Betaflight (steps 1–3) or everything on the radio (step 5, matches the decision for way B). For learning: the quad starts **slow and calm**, and with every session the dial is turned a little further until it flies like a normal 5". One pot controls both power and steering. Needs a pot on the radio (check first: not every Pocket has one).

| Dial | Throttle | Centre rate | Feels like |
|---|---|---|---|
| fully left | 50 % | 40 | stage 1, current beginner setup |
| middle | 75 % | 55 | between stage 2 and 3 |
| fully right | 100 % | 70 | Betaflight default |

How it works: the **radio** scales throttle (Betaflight's throttle limit is OFF, so nothing multiplies), and **Betaflight** reads the same pot on its own channel to set the rates.

#### 1. Betaflight

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set thr_mid = 19
set thr_expo = 50
save
```

`angle_limit` stays at 30° in the PID profile; raise it by hand later (40°, 55°, 60°).

#### 2. Radio (EdgeTX)

1. **Throttle channel (CH3)**: the three mixer lines from way B, step 2, with the pot as the source in line 2.
2. **Pot to its own channel**: MDL → Mixer, **CH10** (= AUX6), source = the pot, weight 100.
3. Channel monitor: throttle stick down = −100 in every pot position. Pot left = CH10 −100, pot right = +100.

#### 3. Rates from the same pot (Betaflight Adjustments tab)

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX6 | 900–2100 | Pitch & Roll RC Rate | AUX6 |

Set the row's centre to 55 and its scale so that pot left gives 40 and pot right gives 70. Check on the PID Tuning tab (rates update live while turning the pot, quad connected, props off).

#### 4. Learning plan

| Sessions | Dial position |
|---|---|
| first 5–10 packs | fully left |
| when hover and landing feel relaxed | a quarter turn |
| when forward flight and turns feel relaxed | half |
| later | three quarters, then right |

Turn **only on the ground**, between packs, never while hovering. Mark the dial position with tape or a pen so it does not move by accident; the OSD shows the throttle channel value if needed.

#### 5. Variant: the dial entirely on the radio (fits the decision for way B)

The same learning dial without any Betaflight adjustment: the pot scales throttle **and** stick travel on the radio. Betaflight keeps throttle limit OFF and normal rates (`roll_rc_rate`/`pitch_rc_rate` = 7).

| Channel | Line | Source | Weight | Offset | Multiplex | Result |
|---|---|---|---|---|---|---|
| CH1 Ail | 1 | Ail | 100 | 0 | Add | −100 … +100 |
| CH1 Ail | 2 | pot | 20 | 80 | **Multiply** | × 0.6 … 1.0 |
| CH2 Ele | 1 | Ele | 100 | 0 | Add | −100 … +100 |
| CH2 Ele | 2 | pot | 20 | 80 | **Multiply** | × 0.6 … 1.0 |
| CH3 Thr | 1–3 | as in way B, step 2, pot in line 2 | | | | 50 … 100 % |

Pot left: 50 % throttle, 60 % stick travel (in Angle mode also 60 % of `angle_limit`). Pot right: everything 100 %. Yaw stays untouched. Same check: throttle stick down = −100 in every pot position, sticks centred = 0 on CH1/CH2.

## Safety, all ways

- **Never change the throttle stage while hovering.** The same stick position suddenly means more or less power and the quad climbs or drops. Change it on the ground or in calm forward flight.
- After every change: props off, check the Receiver tab and the Modes tab, then a short hover at low height.

---

<sub>← [Radio: one Pocket for both quads](15-radio.md) · [Overview](../README.md#how-this-repo-is-organised) · [Video and ground station](17-video.md) →</sub>
