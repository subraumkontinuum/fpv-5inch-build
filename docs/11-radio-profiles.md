# Radio model profiles (EdgeTX)

One RadioMaster Pocket flies every quad. Each quad gets its own model on the radio, but all models share the **same switch layout**, so the pilot never has to rethink which switch does what.

## Models

| Model | Quad | Notes |
|---|---|---|
| `Velox 5in` | this build (Manta 5 SE V2 X, Velox F7 SE) | main quad, analog, laptop/Skydroid feed |
| `Manta5 DC` | Axisflying Manta5 SE V2 DC, 6S ELRS GPS (BNF, second quad) | same switches, own timer |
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

Every model also gets: switch warning (SA up, SC up), armed/disarmed callout, flight timer (THs, 3:30 countdown), battery and link-quality alarms (see [04-radio.md](04-radio.md)).

## Taming from the radio

The beginner limits from [Taming the beast](10-taming-the-beast.md) can be changed from the radio instead of the CLI.

**In stages (recommended): Betaflight rate profiles**

Throttle limit, `thr_mid`, `thr_expo` and rates all live in the rate profile. Three profiles = three stages:

| Rate profile | Throttle limit | Centre rate |
|---|---|---|
| 1 | 50 % | 40 |
| 2 | 65 % | 50 |
| 3 | 80 % | 60 |

Betaflight **Adjustments** tab: a free channel (3-pos switch or pot, e.g. CH9/AUX5), range 900–2100, function **Rate Profile Selection**. Add the **Rate Profile** element to the OSD to see the active stage. `angle_limit` (30°) belongs to the PID profile and does not change with it.

**Stepless (only with a pot on the radio)**

- **Rates:** Adjustments tab, function *Pitch & Roll RC Rate*, driven by the pot, e.g. 40 to 70. Safe in flight; it only changes steering.
- **Throttle:** scaled on the radio: throttle channel × pot (50–100 %), with low stick always staying at 1000 µs so arming and idle still work. Betaflight's throttle limit is then set to OFF so the two do not multiply.

**Never change the throttle stage or pot while hovering.** The same stick position suddenly means more or less power and the quad jumps or drops. Change it on the ground or in calm forward flight.

## Backup and restore

1. Pocket on, plug in USB, choose **USB Storage (SD)**.
2. Copy the `MODELS` folder (and `RADIO/radio.yml`) to the PC: that is the full backup.
3. To restore or add a model: copy the `.yml` files back into `MODELS`, unplug, select the model on the radio.
4. After any change: props off, check all channels on the Betaflight **Receiver** tab before flying.
