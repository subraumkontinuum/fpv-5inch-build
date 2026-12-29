# Meteor75 flight log 2026-12-29: first day

Two packs indoors on the day the quad arrived, all on the stock tune in Angle, blackbox at 1/4 rate. What it led to is in the [Meteor75 guide](33-meteor75-pro-ii.md); this page keeps the numbers behind it.

| Log | Content |
|---|---|
| 1 | 18 logs, 4.3 minutes in the air, one pack from 4.27 to 3.77 V, no trim. Also 11 factory test logs from before delivery (2.4 minutes) |
| 2 | 9 logs, 8.5 minutes in the air, one pack from 4.28 to 3.57 V in hover, trim roll 25 / pitch −10 |

## Result in short

| Topic | Finding | Action |
|---|---|---|
| **Drift** | the lean the pilot has to hold changes from flight to flight | gyro zero wanders while warming up ([below](#why-it-drifts)): zero it at the first arming |
| Hover throttle | ≈ 19 % | matches the factory value `thr_hover = 18` |
| Battery | sags only ≈ 0.08 V in hover; 3.52 V at rest is nearly empty | radio warns at 3.6 / 3.5 V instead of 3.4 / 3.3 V |
| Current sensor | counted 345 mAh for a pack that gave ≈ 590 | `ibata_scale` 750 → 490 ([below](#current-sensor)) |
| Balance | front motors +20 % at first, +5 % after moving the battery back, even in log 2 | keep the battery where it is now |
| Front left motor | after a crash 8 % fewer rpm at the same command, 5 % in log 2 | check prop and shaft: hair, bent blade, not fully seated |
| Vibration | calm in steady hover | stock filters stay |
| Blackbox | 16 MB are full after ≈ 9 minutes, then it **stops**, it does not overwrite | save and erase after two packs |
| Video delay | 59 ms from camera to browser (median of 20, 47 to 78 ms) | fly with the [ground station page](30-ground-station.md), not with VLC |

## Why it drifts

First guess: the level reference is crooked. Then one trim would cure it. It did not:

| `acc_trim_roll` | `acc_trim_pitch` | In the air |
|---|---|---|
| 0 | 0 | slides left and a little forwards |
| 15 | −10 | still left |
| 25 | −10 | right and forwards |

The logs show why. In log 1 the pilot held 2.1° to the **right** on average, in log 2 1.5° to the **left**. The level reference had not changed, the gyro had: its zero moves by up to 0.8 °/s after power-up, and the self-levelling turns every 0.1 °/s into about 0.6° of wrong horizon.

![Lean held by the pilot against the gyro offset, one dot per flight](images/logs/meteor75-2026-12-29-gyro-drift.png)

*One dot per flight, 17 flights, correlation 0.8. A strong hint, not a proof: the next log with the new settings has to confirm it.*

At a gyro offset of zero the line leaves 0.8° right and 2.3° back. That is the real level error, and the trim that is set now (roll 8, pitch −20).

## Current sensor

The E625 shows no charged mAh here, so the usual way (charger against log, [flight math](24-flight-math.md#7-current-sensor-calibration)) does not work. Estimate instead: 4.28 V down to 3.57 V in hover is roughly 590 of 680 mAh, the log counted 345 mAh at scale 750 and offset −600 mA. That gives a scale of ≈ 480; the [review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/) uses 490 on the same model. Good to about 10 %.

---

<sub>← [Meteor75 Pro II: 1S whoop for indoors and the garden](33-meteor75-pro-ii.md) · [Overview](../README.md#how-this-repo-is-organised) · [Radio: one Pocket for all quads](15-radio.md) →</sub>
