# Field cheat sheet

One page for the radio bag. Print it (browser → Print, one A4 page) or keep it open on the phone.

## Switches (every model)

**"Up" = 1000 = safe** ([which way is that on my radio?](15-radio.md#switches-target-layout-every-model)). Before every start all four levers point the same, safe way.

| Switch | Up | Middle | Down |
|---|---|---|---|
| **SA** | disarmed | – | **ARMED** |
| **SB** | Angle (stop manoeuvre) | record macro | **start manoeuvre** (sticks centred) |
| **SB on the Meteor75** | Angle | **Acro** | Angle, **start manoeuvre** |
| **SC** | **must be up to take off** | turtle (flip after crash) | beeper (find the quad) |
| **SD** | normal | – | GPS Rescue (Meteor75: beeper) |

**Manoeuvres (TELE screen):** ENTER = group / manoeuvre / size, scroll = change. Hover at 3–5 m, centre the sticks, **SB down** = start ("start"). Stop: SB up or any stick. Throttle stays yours. With the PC page connected: SB down = ready, start on the page.

**SE button (Argus only, once unlocked):** dial to the middle ("77 percent"), press = **"Position hold on"**, dial = height (right climb, left sink). Press again = **"Position hold off"**, stick near hover first.

## Taming dial S1 (also in flight)

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | `angle_limit` |
|---|---|---|---|
| fully left | 50 % / 60 % | ≈ 55 % / 60 % | 30° |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | 40° |
| middle | 75 % / 80 % | ≈ 77 % / 80 % | 50° |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | 60° |
| fully right | 100 % / 100 % | 100 % / 100 % | – |

In flight: turn **slowly, about 5 % at a time, with height**; the quad climbs (right) or sinks (left) at the same stick. Never near the ground. The radio announces the value on every 5 % change and again when arming, followed by the flight mode ("angle mode"): **listen at every arm**. The OSD throttle value tops out at the dial's throttle %. Turn further only after a few relaxed packs.

## Battery

| | 6S pack | Per cell | Meteor75 (1S LiHV) |
|---|---|---|---|
| Full | 25.2 V | 4.20 V | **4.35 V** |
| Storage | 23.1 V | 3.85 V | 3.85 V |
| "Battery low" (radio) | 21.6 V under load | 3.60 V | 3.6 V |
| **Land** ("Please land") | **21.0 V** | **3.50 V** | **3.5 V** |
| Never below | 19.8 V | 3.30 V | 3.3 V |

Velox: radio timer 3:30 (reminder), OSD alarm at 4:00 armed time. Expect ≈ 12 min pure hover, ≈ 9.5 min hover with cruising, ≈ 4 min freestyle with a full pack. The radio says "Battery low" and "Please land" by itself. The mAh counter is calibrated (Velox): land at ≈ 1000 mAh (`Capa` on the radio). Under load the voltage looks lower than the pack really is.

## Before takeoff

**Meteor75 indoors:** pets out, 30–60 s still on the floor to warm up, then arm without touching it ([start routine](33-meteor75-pro-ii.md#every-flight)). The 5" quads:

1. Spot checked (dipul), nobody around, **spotter** next to you, light wind.
2. Radio on, **correct model**, **SA up, SC up**. Only one quad powered.
3. Props tight, "R" props front right and rear left (props out).
4. Battery in, quad level and still (gyro calibration). The radio says **"telemetry okay"** and the voltage; "no telemetry" = do not fly, the battery warning cannot work.
5. Picture on the Skydroid or in the Quest, OSD shows **ANGL**, link quality 100 and a plausible voltage.
6. Wait for **8+ satellites** (1–3 min), 5–10 m distance.

## In the air

- Arm with throttle fully down (any dial position). **Motors must spin at idle**; if not, it is not armed, the radio callout alone does not mean armed.
- Hover at stick ≈ 37 % with the dial fully left (≈ 18 % throttle at the flight controller).
- Take off **briskly** to 0.5–1 m; do not sit on the ground at half throttle. Then small moves.
- Land: throttle down slowly, touch down, **disarm at once**.

## Emergency

| Situation | Do |
|---|---|
| Anything goes wrong | **SA up (disarm)**. Props stop at once |
| Crash, quad upside down | disarm, then SC middle (turtle), throttle gently |
| Video lost | climb gently, line-of-sight to the quad or flip **SD** (GPS Rescue) |
| Radio link lost | the quad starts GPS Rescue on its own after the failsafe delay |
| Quad lost in the grass | SC down (beeper); last GPS position in the radio's telemetry screen; once the JHE42B finder is fitted it also beeps by itself 30 s after the pack is gone |
| Smoke or smell after a crash | disarm, unplug the battery, put it in the LiPo bag |

## Settings to know

| | Value |
|---|---|
| VTX | Velox R4, 5769 MHz · Meteor75 R6, 5843 MHz · always **25 mW** |
| ELRS | 2.4 GHz LBT, 250 Hz, max 100 mW |
| Weight | Velox 676 g, subcategory **A3** · Meteor75 45 g · e-ID on every quad |
| Limits | max 120 m height, visual line of sight via spotter, 150 m from homes |

## After the flight

- Battery out, motors only warm (hot = problem).
- Storage-charge packs that will not be flown in the next days.
- Blackbox worth keeping? Download it over USB at home.

---

<sub>← [Preflight checklist](19-preflight-checklist.md) · [Overview](../README.md#how-this-repo-is-organised) · [Firmware update to Betaflight 2026.12](21-firmware-update.md) →</sub>
