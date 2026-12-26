# Radio model profiles (EdgeTX)

One RadioMaster Pocket flies every quad. Each quad gets its own model on the radio, but all models share the **same switch layout**, so the pilot never has to rethink which switch does what.

This page is the concept. The click-by-click setup is in [Radio setup (Pocket)](10-radio.md).

## Models

| Model | Quad | Notes |
|---|---|---|
| `Velox 5in` | self-built (Manta 5 SE V2 DC frame, Velox F7 SE) | analog, laptop/Skydroid feed; stages 1–5 from 50 % throttle |
| `Argus 5in` | self-built from Manta5 SE V2 DC parts, 6S ELRS GPS | same switches, own timer; stages 1–5 from 55 % throttle |
| `Sim` | Liftoff / Uncrashed via USB joystick | same switches and rates as the real quads |

The model files will be stored in [`config/edgetx/`](../config/edgetx/) once exported from the radio.

## Binding: once per receiver, valid for every model

ExpressLRS binds the **radio**, not a single model:

- A receiver bound once to the Pocket (binding phrase or bind mode) connects to **every model** on the radio. Select the model, plug in the battery, fly.
- New quad: bind once (battery plugged in 3 times → bind mode, then ELRS Lua → Bind, or set the binding phrase on the receiver's WiFi page). Never again after that.
- **Model Match stays off.** It would lock each receiver to one model ID, which needs an extra setting per receiver. Because all models use identical switches, flying a quad with the "wrong" model behaves the same.

**Rule: only one quad powered at a time.** With Model Match off, every bound quad that is switched on reacts to the radio.

## Shared switch layout

| Switch | Channel | Function (every model) |
|---|---|---|
| SA (2-pos) | AUX1 | down = armed |
| SB (3-pos) | AUX2 | Angle always on; reserved for Altitude Hold / Position Hold after the firmware update |
| SC (3-pos) | AUX3 | up = nothing · middle = turtle · down = beeper |
| SD (2-pos) | AUX4 | down = GPS Rescue |

Every model also gets: switch warning (SA up, SC up), armed/disarmed callout, flight timer (THs, 3:30 countdown, a first reminder before the OSD's 4-minute alarm), battery and link-quality alarms ([radio setup, step 6](10-radio.md#step-6-telemetry-alarms-and-callouts)).

## Taming from the radio

The taming stages are managed **on the radio**: each quad's model has **five stages** (flight modes with global variables for throttle scale and stick weight), stepped up and down with the throttle trim buttons, locked while armed, announced by voice, and edited in EdgeTX Companion. Stage table and setup: [way B, step 5](12-tuning-betaflight-vs-radio.md#5-five-stages-per-model-stepped-with-a-button). Betaflight carries the **same base configuration on both quads** ([`config/base-both-quads.txt`](../config/base-both-quads.txt)), with the throttle limit OFF; only hardware lines differ. Every change to speed or feel is made on the radio. Both possible ways, Betaflight rate profiles and shaping on the radio with EdgeTX mixes, are described in full in [Tuning: in Betaflight or on the radio?](12-tuning-betaflight-vs-radio.md).

**Never change the throttle stage while hovering.**

## Backup and restore

1. Pocket on, plug in USB, choose **USB Storage (SD)**.
2. Copy the `MODELS` folder (and `RADIO/radio.yml`) to the PC: that is the full backup.
3. To restore or add a model: copy the `.yml` files back into `MODELS`, unplug, select the model on the radio.
4. After any change: props off, check all channels on the Betaflight **Receiver** tab before flying.

---

<sub>← [RadioMaster Pocket: complete setup](10-radio.md) · [Overview](../README.md#how-this-repo-is-organised) · [Tuning: in Betaflight or on the radio?](12-tuning-betaflight-vs-radio.md) →</sub>
