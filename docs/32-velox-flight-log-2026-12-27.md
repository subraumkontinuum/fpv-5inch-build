# Velox flight log 2026-12-27: first hover test

First hover test of the Velox after the radio refresh and the three CLI blocks (base, unlock, blackbox test). One battery, three hovers in angle mode, about 8.5 minutes in the air. Blackbox at 1/2 rate (≈3.9 kHz), `debug_mode = GYRO_SCALED`. The charts come from logs 12 and 46–48 of that day.

## Result in short

| Topic | Finding | Action |
|---|---|---|
| Stability | calm hover, no oscillation, filtered gyro noise very low | nothing |
| Hover throttle | ≈ 18 % at the flight controller (stick ≈ 36 % with the dial fully left), motors ≈ 23 % – lots of reserve | fine for a 6S 5"; dial can go further right later |
| Centre of gravity | front motors work ≈ 20 % harder than rear, pitch I-term sits at −35 all the time | move the battery ≈ 1 cm back |
| Battery | 4.07 → 3.60 V per cell under load after 8.5 min hover | land at 3.5 V/cell under load; radio now warns at 3.6 V |
| Current sensor | log shows only 343 mAh for the whole pack, ≈ 2.5 A in hover (real: 6–10 A) | charger put back 734 mAh → `ibata_scale = 200 × 343 ÷ 734 ≈ 94` (was 200); check with the next pack |
| First take-off try | props were mounted on the wrong motors: no lift, roll I-term wound up to −280, right motors ran away | fixed on site; check prop direction before every first flight |
| "Motors did not start" | every time it armed (31 short arms), all four motors ran at idle | refused arms leave no log; read the arming warning in the OSD or Betaflight |

## Battery, current and throttle

![Voltage per cell, current and throttle over the whole pack](images/logs/velox-2026-12-27-1-battery.png)

The voltage falls evenly from 4.07 to 3.60 V per cell under hover load. The short dips are throttle punches. Before this change the radio only spoke below 21.0 V (3.5 V/cell) for 2 s, which the hover never reached. It now has two stages (see [EdgeTX README](../config/edgetx/README.md)):

- **21.6 V (3.6 V/cell) for 3 s:** "Battery low" and the voltage every 15 s, "BATTERY LOW" on the manoeuvre screen – start heading home.
- **21.0 V (3.5 V/cell) for 2 s:** "Please land", the voltage and vibration every 10 s, flashing "PLEASE LAND" on the screen – land now.

The current trace is far too low. The charger put **734 mAh** back in, the log counted 343 mAh, so the sensor read about half: `ibata_scale` goes from 200 to 200 × 343 ÷ 734 ≈ **94**. That means about 5 A average in hover and roughly 60 % of the pack used in 8.5 minutes, although the voltage already said 3.6 V per cell.

## Motor balance

![Motor output over time and median per motor in hover](images/logs/velox-2026-12-27-2-motors.png)

M2 and M4 (front) sit at 25.5 %, M1 and M3 (rear) at 22 and 19 %. The quad is nose-heavy, and the pitch I-term holds it level the whole time. Moving the battery back takes that load off the I-term, so the quad will feel the same in both pitch directions.

## Gyro noise

![Gyro noise spectrum, unfiltered and filtered, per axis](images/logs/velox-2026-12-27-3-noise.png)

The grey line is the raw gyro and the blue line is what the PID loop sees. The motor peak sits at about 165 Hz in hover, with a frame/prop hump around 500 Hz. After the filters almost nothing is left, so the filters are, if anything, a bit stronger than needed. Leave them for now. Once the quad flies in acro, the gyro filter slider can go up one step for less delay.

## Stick input against response

![Setpoint versus gyro for roll and pitch](images/logs/velox-2026-12-27-4-tracking.png)

The quad follows the small hover corrections closely with a few milliseconds of lag. The step response below comes from [tuning_report.py](../tools/tuning_report.py): roll rises in 30 ms with 16 % overshoot, pitch in 35 ms with 17 %. Both are healthy for a stock tune. The yaw value is not meaningful because there was almost no yaw input in a hover. Better numbers need the scripted [tuning manoeuvres](31-scripted-manoeuvres.md) in angle mode.

![Step response roll, pitch, yaw](images/logs/velox-2026-12-27-step.png)

## First take-off try

![Motors and roll I-term during the first take-off attempt](images/logs/velox-2026-12-27-5-first-takeoff.png)

The props were mounted on the wrong motors for this first try, so the quad could not lift off. The motors pushed against each other, the quad sat still (roll gyro ≈ 0), and the PID loop kept trying to correct: the roll I-term grew in a straight line to −280, the right motors climbed to 70 % and the left ones dropped to 10 %. It was disarmed in time, the props were swapped, and every flight after that was normal.

This is what swapped props look like in a log: throttle up, no movement on the gyro, motors drifting far apart, I-term in a straight line. Check the prop direction against the motor direction before every first flight ([pre-flight checklist](19-preflight-checklist.md)).

## Next

- [x] Current sensor: 734 mAh recharged, `set ibata_scale = 94`, saved and checked with `get ibata_scale` (verify: next log mAh ≈ next charger mAh)
- [ ] Battery ≈ 1 cm back, then check motor balance in the next log
- [ ] Tuning manoeuvres from the radio (TUNING group) for a real step response

---

<sub>← [AI control: from copilot to a whoop that races by itself](34-ai-pilot.md) · [Overview](../README.md#how-this-repo-is-organised) · [Why these parts](22-why-these-parts.md) →</sub>
