# Taming the beast: beginner settings

The first start went wrong in the most instructive way. Out of the box, a 5" quad on 6S is a race machine, not a trainer. Seven settings turned it into something a beginner can hover, steer and land.

## The first start: an untamable monster

On 2026-12-24 the quad flew for the first time with Betaflight's default rates and full power. It was far too radical:

- **Brutal acceleration.** A touch of throttle shot it upwards. Full stick drew up to **139 A**, and the pack sagged to **3.1 V per cell**.
- **Partly in Acro.** With switch SB fully up the quad was in Acro mode: no self-levelling, so every small stick input kept it tilted until corrected.
- **Tilt and flip.** In Angle mode it could tilt to 60°, which on 6S means a sprint across the field within a second.
- **Bouncing landings.** Airmode kept the PID loop working on the ground, so the quad hopped instead of settling.
- **Shaky hands.** After the first packs the pilot's hands were shaking more than the quad.

Four flights, all short, none controlled. Verdict from the blackbox: a monster that does exactly what it is told, far too fast.

## What tamed it

| Setting | Default (4.5.1) | Beginner | What it does |
|---|---|---|---|
| ANGLE mode | on a switch | **always on** (AUX2 900–2100) | Self-levelling: let go of the right stick and it rights itself |
| HORIZON / Acro | on SB | **removed** | No way to fall into Acro by accident |
| `throttle_limit_type` / `throttle_limit_percent` | OFF / 100 | **SCALE / 50** | Full stick = half the power, spread over the whole stick travel |
| `angle_limit` | 60° | **30°** | Maximum tilt halved, so top speed is much lower |
| `roll_rc_rate` / `pitch_rc_rate` | 7 (70°/s centre) | **4 (40°/s)** | Calmer response around the stick centre |
| `thr_mid` | 50 | **37** | Throttle curve centred on the real hover point (37 % stick, from the blackbox) |
| `thr_expo` | 0 | **50** | Finer throttle around hover, less jumping up and down |
| Airmode | on | **off** | No bouncing on landing; motors idle when the throttle is down |

![Blackbox before and after](images/blackbox-before-after.png)

*Blackbox, 30 s each: the first start (orange) spikes to 60 % motor output and over 60 A, sagging the pack to 3.4 V per cell; the tamed quad (blue) hovers steadily at about 18 % and 2–3 A.*

Result on the next session: 6.7 minutes continuously in Angle, a steady hover at about 37 % stick and about 19 % motor output, and calm landings. Details are in [08-troubleshooting.md](08-troubleshooting.md).

## Copy-paste CLI (Betaflight 4.5)

Paste into the CLI tab and press Enter. The quad saves and reboots.

```
feature -AIRMODE
aux 1 1 1 900 2100 0 0
aux 2 0 0 900 900 0 0

profile 0
set angle_limit = 30

rateprofile 0
set thr_mid = 37
set thr_expo = 50
set roll_rc_rate = 4
set pitch_rc_rate = 4
set throttle_limit_type = SCALE
set throttle_limit_percent = 50

save
```

`aux 1` puts ANGLE on AUX2 over the full range, so it is always on. `aux 2` clears the old HORIZON slot. Check the Modes tab afterwards: ANGLE must be yellow whatever position SB is in.

`thr_mid` is specific to this quad. For another build, read the hover stick from a blackbox log ([tools/bbl_summary.py](../tools/bbl_summary.py) prints `hover_stick`) and set `thr_mid` to that percentage.

> **Update 2026-12-26:** the taming stages are moving to the radio (EdgeTX flight modes, see [Tuning: in Betaflight or on the radio?](11-tuning-betaflight-vs-radio.md)). The values below are the Betaflight way and stay valid as reference.

## Letting the beast out again, step by step

Raise one stage at a time, and only after a few relaxed packs at the current one.

| Stage | Throttle limit | Angle limit | Centre rate | Modes |
|---|---|---|---|---|
| 1 (now) | 50 % | 30° | 40 | Angle always |
| 2 | 65 % | 40° | 50 | Angle always |
| 3 | 80 % | 55° | 60 | Angle always |
| 4 | off (100 %) | 60° | 70 | Angle on a switch, Acro practised in the simulator first |
| 5 | off | – | 70+ | Acro with Airmode on, for freestyle |

CLI for a stage, e.g. stage 2:

```
profile 0
set angle_limit = 40
rateprofile 0
set roll_rc_rate = 5
set pitch_rc_rate = 5
set throttle_limit_percent = 65
save
```

`thr_mid` and `thr_expo` can stay as they are at every stage.

## Lessons

- **A 6S 5" is not a trainer.** Start tamed and raise the limits, never the other way round.
- **Practise in a simulator first** (Liftoff, Uncrashed, Velocidrone), with the same rates as the real quad.
- **Know your disarm switch blind.** It is the only real emergency stop.
- **Land at 3.5 V per cell.** The first session went down to 2.9 V, which damages the pack.
- **Fly the blackbox.** One log showed the hover point, the Acro phases and the current peaks better than any feeling.

---

<sub>← [Preflight checklist](06-preflight-checklist.md) · [Overview](../README.md#how-this-repo-is-organised) · [Troubleshooting and findings](08-troubleshooting.md) →</sub>
