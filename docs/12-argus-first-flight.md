# Argus 5in: first flight and taming dial

The Velox started untamed and had to be [tamed after the first start](06-velox-taming-the-beast.md). The Argus starts **tamed from the first second**: same Betaflight base, Angle always on, taming dial fully left.

## First hover

1. Props on, matching the motor markings. Pocket model `Argus 5in`, **taming dial fully left** (callout ≈ 55 %).
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Check the hover point (`tools/bbl_summary.py`, `hover_stick`); if it differs a lot from the Velox, shift the Argus dial range on the radio (input Dial, step 7b).
4. `diff all` again → `config/argus-5in/diff-tamed.txt`.

## 3-minute hover test

After the first short hover: fully charged pack, [`blackbox-test.txt`](../config/shared/blackbox-test.txt) pasted (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, save), blackbox flash erased, dial fully left, calm hover at 1–2 m for 3 minutes. Note start and landing voltage and the mAh the charger puts back, download the log ([blackbox](05-velox-betaflight.md#blackbox-record-download-evaluate)) and compare it with the Velox test ([roadmap](26-roadmap.md)).

## Dial plan

| Dial S1 | Argus throttle / stick | When to turn further |
|---|---|---|
| fully left | ≈ 55 % / 60 % | hover, slow circles, clean landings |
| a quarter | ≈ 66 % / 70 % | a full pack fully left without a scare |
| middle | ≈ 77 % / 80 % | figure eights, controlled climbs and descents |
| three quarters | ≈ 89 % / 90 % | steady line flying at speed |
| fully right | 100 % / 100 % | full power, only after the Velox has flown it |

Setup on the radio: [radio setup, step 7](15-radio.md#step-7-the-taming-dial-s1). Why the Argus starts higher: 1750 KV instead of 1950 KV, about 10 % less speed at the same throttle.

## Hold button test

Only after the 3-minute hover test, with GPS fix (8+ satellites), little wind, line of sight, spotter. Setup: [hold button SE](15-radio.md#hold-button-se-argus-only).

1. Hover at about 3 m, **dial to the middle** ("77 percent"), throttle stick at hover, press SE ("Position hold on").
2. Drops when switched on → `ap_hover_throttle` +25; climbs → −25; repeat until switching is calm.
3. Let go of the right stick: it should stay within about 1 m. **Tilts, circles or runs away: press SE at once**, take over, land; almost always the compass.
4. Dial a little right = climb, a little left = sink, middle = hold.
5. Before switching off: throttle stick near hover, then press SE ("Position hold off").

## Letting it out step by step

Same rules as the Velox ([taming the beast](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step)):

- A small turn of the dial per session at most; land and look at the blackbox before the next.
- In flight turn the dial only slowly and with height; listen to the callout before every arm.
- GPS Rescue tested before flying further than line-of-sight comfort ([preflight checklist](19-preflight-checklist.md)).
- Acro and Airmode only after the simulator, and on the Velox first.

---

<sub>← [Argus 5in: Betaflight](11-argus-betaflight.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: troubleshooting and findings](13-argus-troubleshooting.md) →</sub>
