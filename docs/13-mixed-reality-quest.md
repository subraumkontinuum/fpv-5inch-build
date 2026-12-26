# Mixed-reality FPV with a Meta Quest

Plan for using a **Meta Quest 2** as FPV goggles for the analog quads: the Skydroid 5.8 GHz UVC receiver plugs into the headset, the FPV feed floats as a virtual screen, and passthrough shows the real surroundings around it.

**Status (2026-12-26):** the receiver works with the app *nExt Camera* on an Android phone. Not yet tested on the Quest.

## Goal

| | |
|---|---|
| What | analog FPV feed as a movable, resizable window in the Quest, real world visible around it |
| Why | no extra goggles needed; quad, spotter and field stay visible during takeoff and landing; a large screen for cruising |
| Not the goal | racing: latency and weight are higher than with dedicated FPV goggles |

## Hardware

| Part | Have | Notes |
|---|---|---|
| Meta Quest 2 | yes | passthrough is greyscale and coarse; a Quest 3 would give colour passthrough |
| Skydroid 5.8G OTG receiver (UVC) | yes | appears as a USB camera |
| USB-C OTG cable, short | yes | from the receiver to the Quest's USB-C port |
| USB-C hub with power delivery | optional | to power the Quest and the receiver from a power bank for long sessions |
| Power bank (USB-C PD) | optional | Quest 2 runs about 2 h on its own battery, less with the receiver attached |
| Receiver mount for the head strap | to print | PETG on the i3 Mega S; keeps the receiver and antennas off the face |

## Software options

| Option | Install | Pros | Cons |
|---|---|---|---|
| **A: Meta Quest HDMI Link** (official, App Lab) | Meta Store / App Lab, no developer mode | official, panel app, works next to other apps | made for HDMI capture cards; must be tested with the Skydroid |
| **B: nExt Camera** (Android app) | sideload with developer mode | already proven with this receiver on the phone, low latency | needs developer mode and the APK |
| **C: Browser (Monster Hunt / object detection page)** | none, Quest browser | runs the AR game and detection pages | browser camera access to UVC devices on the Quest is unconfirmed; slow without a GPU path |

Order of tests: A first (no setup effort), then B, then C as an experiment.

### Option B: sideloading nExt Camera

1. Meta Horizon app on the phone: **Devices → Headset settings → Developer mode** on (needs a Meta developer account, free).
2. Install **SideQuest** (or `adb`) on the PC, connect the Quest by USB, allow USB debugging in the headset.
3. Get the nExt Camera APK in a legitimate way, e.g. from the developer, or by exporting the app you installed on your own phone (`adb shell pm path pl.nextcamera`, then `adb pull`).
4. Install: drag the APK into SideQuest, or `adb install nextcamera.apk`.
5. In the Quest: **Library → Unknown sources → nExt Camera**.
6. Plug in the Skydroid, allow camera access, pick the USB camera.

## Setup in the headset

1. Turn on **passthrough** (double-tap the side of the headset, or quick settings).
2. Open the app; place the FPV window slightly below eye level, at a comfortable distance.
3. Two layouts to try:
   - **Mixed reality:** small window, lots of real world around it. Good for takeoff, landing, hovering.
   - **Cinema:** large window, close. Good for cruising.
4. Enable the boundary/guardian in stationary mode, so the headset does not interrupt while standing still.

## Test plan

| Phase | Where | Done when |
|---|---|---|
| 1. Bench | at home, props off, quad on USB/battery | picture in the Quest with A or B; OSD readable |
| 2. Latency | at home | latency measured (below); compared with phone and laptop |
| 3. Range | garden, quad on the ground, walking away | picture stable at the intended flying distance |
| 4. Hover | field, spotter, tamed setup, 2 m high | 1–2 packs of calm hover with takeoff and landing in the headset |
| 5. Flight | field, spotter | normal flights; decision: keep as goggles or not |

**Measuring latency:** point the FPV camera at a phone showing a millisecond stopwatch, film both the phone and the Quest view (cast to a phone or record in the headset) and compare the two times. Do the same with the laptop (Skydroid + browser) and the phone (nExt Camera) for comparison.

## Safety and rules

- Passthrough is a camera image, not your own eyes: it does **not** count as visual line of sight. A **spotter** stays mandatory, as with any FPV flight (see [08-regulations.md](08-regulations.md)).
- Fly the tamed setup (Tame stage / dial left) for the first sessions in the headset.
- Know how to take the headset off quickly and where the disarm switch is, blind.
- Watch the Quest's battery: if it dies mid-flight the picture is gone. Start each session above 50 %, or use a power bank.
- The Quest 2 is not made for sun: direct sunlight on the lenses can burn the displays. Keep it covered when not on the head.

## Later

- **AR Monster Hunt in the headset:** the browser game with AprilTag markers inside the Quest, if option C works.
- **Recording:** Quest screen recording captures the FPV window together with the surroundings.
- **Quest 3:** colour passthrough would make the mixed-reality mode much more useful.
- **Audience view:** cast the Quest to a phone or TV so others can watch.
