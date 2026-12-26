# Tuning: in Betaflight or on the radio?

There are two ways to tame (and later un-tame) the quads: store the limits on the flight controller with Betaflight, or shape the stick signals on the radio with EdgeTX. Both are described in full below.

**Decision: way A (Betaflight).** Each quad carries its own tuning, there is one place for every value, and the radio only selects a stage. Way B is documented as an alternative and for quads without a free Betaflight setup.

| | A: Betaflight | B: Radio (EdgeTX) |
|---|---|---|
| Where the values live | on the flight controller, per quad | in the radio model, per model |
| Different quads (Velox 1950 KV, Manta 1750 KV) | each tuned for its own motors | one radio model per quad needed anyway |
| Backup | `diff all` contains everything | `MODELS/*.yml` on the SD card |
| Blackbox shows the limit | yes | no, only the reduced stick input |
| Stepless with a pot | rates yes, throttle no | throttle and rates |
| Simulator gets the same feel | rates must be copied into the sim | sim model can use the same mixes |
| Risk of double limiting | none if the radio stays linear | Betaflight limits must be switched off |

**Never combine both.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active.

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

### Limits of way B

- The limit is invisible in the blackbox: the log only shows a smaller stick input.
- Every quad needs its own tuned radio model; moving a receiver to another quad takes the radio settings along unintentionally.
- Mistakes in the throttle mix can stop arming or idle. The channel monitor check is mandatory.

## Safety, both ways

- **Never change the throttle stage while hovering.** The same stick position suddenly means more or less power and the quad climbs or drops. Change it on the ground or in calm forward flight.
- After every change: props off, check the Receiver tab and the Modes tab, then a short hover at low height.
