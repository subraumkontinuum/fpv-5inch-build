# Argus 5in: first flight and stages

The Velox started untamed and had to be [tamed after the first start](06-velox-taming-the-beast.md). The Argus starts **tamed from the first second**: same Betaflight base, Angle always on, stage 1 on the radio.

## First hover

1. Props on, matching the motor markings. Pocket model `Argus 5in`, **stage 1**.
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Check the hover point (`tools/bbl_summary.py`, `hover_stick`); if it differs a lot from the Velox, shift the Argus stage values on the radio.
4. `diff all` again → `config/argus-5in/diff-tamed.txt`.

## 3-minute hover test

After the first short hover: fully charged pack, blackbox flash erased, stage 1, calm hover at 1–2 m for 3 minutes. Note start and landing voltage and the mAh the charger puts back, download the log ([blackbox](05-velox-betaflight.md#blackbox-record-download-evaluate)) and compare it with the Velox test ([roadmap](26-roadmap.md)).

## Stage plan

| Stage | Argus throttle / stick | When to go up |
|---|---|---|
| 1 | 55 % / 60 % | hover, slow circles, clean landings |
| 2 | 65 % / 70 % | a full pack in stage 1 without a scare |
| 3 | 75 % / 80 % | figure eights, controlled climbs and descents |
| 4 | 90 % / 90 % | steady line flying at speed |
| 5 | 100 % / 100 % | full power, only after the Velox has flown it |

Values and the clicks on the radio: [radio setup, step 7](15-radio.md#step-7-five-taming-stages). Why the Argus starts higher: 1750 KV instead of 1950 KV, about 10 % less speed at the same throttle.

## Letting it out step by step

Same rules as the Velox ([taming the beast](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step)):

- One stage per session at most; land and look at the blackbox before the next.
- Stage changes only on the ground (the buttons are locked while armed).
- GPS Rescue tested before flying further than line-of-sight comfort ([preflight checklist](19-preflight-checklist.md)).
- Acro and Airmode only after the simulator, and on the Velox first.

---

<sub>← [Argus 5in: Betaflight](11-argus-betaflight.md) · [Overview](../README.md#how-this-repo-is-organised) · [Argus 5in: troubleshooting and findings](13-argus-troubleshooting.md) →</sub>
