# Tuning: in Betaflight or on the radio?

There are several ways to tame (and later un-tame) the quads: store the limits on the flight controller with Betaflight, or shape the stick signals on the radio with EdgeTX. All are described in full below.

**Decision: way A (Betaflight) as the base, way C (one stepless dial) for learning.** Each quad carries its own tuning in Betaflight. With a pot on the radio, way C lets the quad start slow and be turned faster bit by bit. Way B is documented as a pure radio alternative.

| | A: Betaflight | B: Radio (EdgeTX) |
|---|---|---|
| Where the values live | on the flight controller, per quad | in the radio model, per model |
| Different quads (Velox 1950 KV, Manta 1750 KV) | each tuned for its own motors | one radio model per quad needed anyway |
| Backup | `diff all` contains everything | `MODELS/*.yml` on the SD card |
| Blackbox shows the limit | yes | no, only the reduced stick input |
| Stepless with a pot | rates yes, throttle no (see way C) | throttle and rates |
| Simulator gets the same feel | rates must be copied into the sim | sim model can use the same mixes |
| Risk of double limiting | none if the radio stays linear | Betaflight limits must be switched off |

**Never limit the same thing twice.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active. Way C splits the work cleanly: radio = throttle, Betaflight = rates.

## Way A: Betaflight rate profiles (chosen)

Throttle limit, `thr_mid`, `thr_expo` and rates are stored per **rate profile**. Three profiles become three taming stages; a switch on the radio picks one.

### 1. Create the profiles (CLI)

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

For the Manta (1750 KV), set `thr_mid` from its own blackbox hover point (expected 40–45).

### 2. Free channel on the radio

1. EdgeTX: **MDL → Mixer**, a free channel, e.g. **CH9** (= AUX5 in Betaflight), source = a free 3-position switch, weight 100.
2. Betaflight **Receiver** tab: AUX5 must show about 1000 / 1500 / 2000 in the three positions.

### 3. Assign the stage switch

Betaflight **Adjustments** tab, one row:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX5 | 900–2100 | Rate Profile Selection | AUX5 |

Low = profile 1 (50 %), middle = profile 2 (65 %), high = profile 3 (80 %).

### 4. Show it in the OSD

Betaflight **OSD** tab: enable **Rate Profile**. The active stage is always visible in the goggles.

### 5. Optional: stepless rates with a pot

Only if the radio has a pot. Adjustments tab, second row: when AUX6 is in range 900–2100, apply **Pitch & Roll RC Rate** via AUX6. The pot then sets the centre rate continuously, e.g. 40 to 70. This is safe in flight because it only changes steering, not power.

### Limits of way A

- `angle_limit` (30°) belongs to the **PID profile** and does not change with the stage.
- Throttle cannot be set steplessly from a pot in Betaflight; only the three stages.

## Way B: shaping on the radio (EdgeTX)

The radio sends a reduced signal; Betaflight runs with full limits.

### 1. Betaflight to "full"

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
save
```

Keep `angle_limit`, `thr_mid` and `thr_expo` as they are.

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

Each quad's model gets its own GV values (e.g. the Manta 1750 KV can start at 60 % instead of 50 %), all on the same switch. The same check applies: throttle stick down = −100 in every flight mode.

### Limits of way B

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own tuned radio model; moving a receiver to another quad takes the radio settings along unintentionally.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.

## Way C: one stepless dial, slow first, then faster bit by bit

For learning: the quad starts **slow and calm**, and with every session the dial is turned a little further until it flies like a normal 5". One pot controls both power and steering. Needs a pot on the radio (check first: not every Pocket has one).

| Dial | Throttle | Centre rate | Feels like |
|---|---|---|---|
| fully left | 50 % | 40 | stage 1, current beginner setup |
| middle | 75 % | 55 | between stage 2 and 3 |
| fully right | 100 % | 70 | Betaflight default |

How it works: the **radio** scales throttle (Betaflight's throttle limit is OFF, so nothing multiplies), and **Betaflight** reads the same pot on its own channel to set the rates.

### 1. Betaflight

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set thr_mid = 37
set thr_expo = 50
save
```

`angle_limit` stays at 30° in the PID profile; raise it by hand later (40°, 55°, 60°).

### 2. Radio (EdgeTX)

1. **Throttle channel (CH3)**: the three mixer lines from way B, step 2, with the pot as the source in line 2.
2. **Pot to its own channel**: MDL → Mixer, **CH10** (= AUX6), source = the pot, weight 100.
3. Channel monitor: throttle stick down = −100 in every pot position. Pot left = CH10 −100, pot right = +100.

### 3. Rates from the same pot (Betaflight Adjustments tab)

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX6 | 900–2100 | Pitch & Roll RC Rate | AUX6 |

Set the row's centre to 55 and its scale so that pot left gives 40 and pot right gives 70. Check on the PID Tuning tab (rates update live while turning the pot, quad connected, props off).

### 4. Learning plan

| Sessions | Dial position |
|---|---|
| first 5–10 packs | fully left |
| when hover and landing feel relaxed | a quarter turn |
| when forward flight and turns feel relaxed | half |
| later | three quarters, then right |

Turn **only on the ground**, between packs, never while hovering. Mark the dial position with tape or a pen so it does not move by accident; the OSD shows the throttle channel value if needed.

## Safety, all ways

- **Never change the throttle stage while hovering.** The same stick position suddenly means more or less power and the quad climbs or drops. Change it on the ground or in calm forward flight.
- After every change: props off, check the Receiver tab and the Modes tab, then a short hover at low height.
