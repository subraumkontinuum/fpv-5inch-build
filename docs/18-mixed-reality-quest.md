# Mixed-reality FPV with a Meta Quest

The picture of every quad, the simulator or a DJI drone in the headset: [two ways](#two-ways-into-the-headset). Below also the plan for using a **Meta Quest 2** as FPV goggles for the analog quads: the Skydroid 5.8 GHz UVC receiver plugs into the headset, the FPV feed floats as a virtual screen, and passthrough shows the real surroundings around it.

**Status (2026-12-26):** ✅ **works.** The Skydroid receiver plugged straight into the Quest 2 shows the FPV feed in the official **Meta Quest HDMI Link** app, without developer mode or sideloading. Picture **and sound** from the receiver come through, with no noticeable delay. Option B (nExt Camera) is no longer needed; it also works on an Android phone. Next: latency, range and the first hover in the headset (phases 2–4).

## Two ways into the headset

| | **Skydroid in the Quest** | **Button "Quest" of the ground station** |
|---|---|---|
| For | flying the whoop or the 5" quads with the headset on | everything else: [simulator](41-simulator.md), [Liftoff](42-liftoff.md), [DJI camera](40-object-detection.md#the-camera-of-a-dji-drone), watching along |
| Way | receiver → headset, no PC, no Wi-Fi | PC → Wi-Fi → headset |
| Delay | the least there is, not noticeable | the PC's picture **plus** encoding, Wi-Fi and decoding |
| Tried | yes, [with the Quest 2](#option-a-meta-quest-hdmi-link-step-by-step-tested-works) | with an emulated Quest, **not yet with the real one** |

No picture comes without any delay. For a real flight take the left way.

## The button "Quest"

![The dialog behind the button: one address to type, and whether the headset is connected](images/ground-station-quest.png)

*Taken on a machine without a graphics card, so only 21 pictures a second.*

1. On the PC start `Ground station.bat` (or `Liftoff AI.bat`), choose a picture (**Play**, **Game window**, **Camera** or **DJI**), press **Quest**. Windows asks once whether Python may use the network: allow it for private networks.
2. In the Quest open the **browser** and type the address, about 20 characters. It stays the same as long as the PC keeps its address: make it a bookmark.
3. The picture is there after about two seconds. In this window it can be dragged and resized like any other.
4. **Big screen in my room** (your surroundings stay visible) or **Big screen in the dark**. The first time the Quest warns about the certificate, because this PC made it itself: **Advanced**, **Proceed**.

| Controller | Big screen |
|---|---|
| stick up, down | bigger, smaller |
| stick right, left | further away, closer, looks equally big |
| trigger | put it in front of me |
| grip | it stays with the head, like goggles; once more: it stands in the room |

- **Change the picture on the PC** whenever you like, simulator to camera to DJI: the headset goes on without a new connection. Battery, link, mode, speed and height come with it (tick box).
- **Delay, measured:** 20 to 32 ms from the picture on the PC to the picture in a second browser, half of it is waiting for the next screen refresh. That was one machine without Wi-Fi; your Wi-Fi comes on top. A weak PC makes it worse: on GitHub's test machine without a graphics chip it was 210 ms. The dialog shows the value of your own line while it runs.
- **Least delay:** PC on a network cable, Quest on 5 GHz or 6 GHz and close to the router, nothing else streaming.
- **The page has to stay visible on the PC.** A browser stops drawing the simulator in a hidden tab; the game window and the camera go on.
- **Who can watch:** only who has the address with its code, and only in your own network. Nothing else can be reached through it, no telemetry, no commands. **Switch off** closes it. It also works on a phone or a tablet.

How it works: the browser on the PC sends the picture straight to the browser in the headset (WebRTC, H.264, no buffer); [`headset.py`](../tools/headset.py) only brings the two together. Checked by [`headset_test.py`](../site-tools/headset_test.py), which reads the time out of the received picture.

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
| **A: Meta Quest HDMI Link** (official) | Meta Store, no developer mode | official, panel app, works next to other apps; **tested: works** | – |
| **B: nExt Camera** (Android app) | sideload with developer mode | already proven with this receiver on the phone, low latency | needs developer mode and the APK |
| **C: Browser** | none, Quest browser | the [Quest button](#the-button-quest): any picture of the PC, big screen in the room | needs PC and Wi-Fi, more delay |

Order of tests: A first (no setup effort), then B, then C as an experiment.

| Option | Result |
|---|---|
| A: Meta Quest HDMI Link | ✅ works with the Skydroid on the Quest 2 (2026-12-26): video and audio, delay not noticeable |
| B: nExt Camera | ✅ on an Android phone; not needed on the Quest |
| C: Browser | works with an emulated Quest (2027-01-02), the real one is next |

### Option A: Meta Quest HDMI Link, step by step (tested, works)

1. Quest on, charged above 50 %, latest system update installed.
2. In the headset: **Store** → search **"Meta Quest HDMI Link"** → install (free).
3. Plug the Skydroid receiver into the Quest's USB-C port (OTG cable).
4. Power up the quad (props off), so the receiver gets a picture.
5. Open **HDMI Link** from the Library. Allow camera/USB access when asked.
6. If the app finds no device: unplug and replug the receiver, restart the app. Still nothing → option A does not support this receiver; go to option B.
7. Picture visible → check the OSD is readable and note the result in this file.

### Option B: sideloading nExt Camera, step by step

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

## Test plan, step by step

### Phase 1: bench (at home) ✅ picture works, 10-minute run still to do

1. Props off. Quad on a battery, VTX on 25 mW, channel R4.
2. Skydroid in the Quest, app open (option A or B).
3. Scan the receiver to R4 (button on the Skydroid) until the picture is clean.
4. Check: picture stable, OSD readable (voltage, satellites), no stutter when moving your head.
5. Leave it running 10 minutes: does the Quest or receiver get hot, how much Quest battery is used?

Done when: picture in the Quest, OSD readable, 10 minutes without drop-outs.

### Phase 2: latency

1. Phone with a stopwatch that shows milliseconds, placed in front of the FPV camera.
2. Second phone films the stopwatch and, in the same shot, the Quest view (cast the Quest to a phone/TV, or film through the lens).
3. Take 5 stills from the video; latency = real stopwatch time − time shown in the Quest.
4. Repeat with the phone (nExt Camera) and the laptop (browser) for comparison.
5. Write the three averages into this file.

Done when: latency known for Quest, phone and laptop.

### Phase 3: range (garden or field)

1. Quad on the ground, armed is not needed, VTX powered.
2. Walk away step by step: 10 m, 25 m, 50 m, 100 m.
3. At each distance turn around once: does the picture break up when the body blocks the receiver?
4. Try the receiver mounted on the head strap versus hanging on the cable.

Done when: the picture is clean at the planned flying distance in every direction.

### Phase 4: hover (field, with spotter)

1. Taming dial fully left. Spotter next to you.
2. Headset on, passthrough on, small FPV window (mixed-reality layout).
3. Arm, take off to 2 m, hover 1 minute, land. Repeat 3–5 times.
4. Try switching between passthrough view and the FPV window during the hover.
5. After the pack: how did orientation, latency and comfort feel? Note it.

Done when: 1–2 packs of calm hovering with takeoff and landing in the headset.

### Phase 5: normal flights (with spotter)

1. Same setup, a few packs of easy cruising, larger window (cinema layout) if preferred.
2. Watch Quest battery and temperature between packs.
3. Decide: keep the Quest as goggles, use it only for cruising, or not at all. Note the decision here.

## Printing the receiver mount

1. Search Printables/Thingiverse for a "Quest 2 strap mount" or design a simple clip (receiver size + strap width).
2. Material **PETG** (more heat- and impact-resistant than PLA), 3 walls, 30 % infill.
3. Mount the receiver at the back of the head strap or on the side, antennas pointing up, the short OTG cable along the strap.
4. Check the headset still sits balanced and the cable does not pull on the USB-C port.

## Safety and rules

- Passthrough is a camera image, not your own eyes: it does **not** count as visual line of sight. A **spotter** stays mandatory, as with any FPV flight (see [02-regulations.md](02-regulations.md)).
- Fly with the dial fully left for the first sessions in the headset.
- Know how to take the headset off quickly and where the disarm switch is, blind.
- Watch the Quest's battery: if it dies mid-flight the picture is gone. Start each session above 50 %, or use a power bank.
- The Quest 2 is not made for sun: direct sunlight on the lenses can burn the displays. Keep it covered when not on the head.

## Spectators: sharing the picture

Two ways to let others watch. For the pilot, only the headset view counts; never fly from a mirrored picture.

### A: Cast from the Quest (shows the headset view)

| Target | How |
|---|---|
| Phone | Meta Horizon app → cast icon → choose the headset → Start. Phone with Bluetooth on, same Wi-Fi as the Quest |
| PC | browser → [horizon.meta.com/casting](https://horizon.meta.com/casting), log in with the same account; in the headset: camera icon → Cast → Computer. Same Wi-Fi |
| TV | Chromecast or a TV with casting built in: in the headset camera icon → Cast → choose the TV |

- **Delay:** casting adds noticeable latency. Fine for watching, not for flying.
- **In the field:** there is no Wi-Fi. A phone hotspot that both the Quest and the watching device join should work; test it at home first.
- **Not working:** same Wi-Fi on both devices, restart headset, phone and target, then the router ([Meta help](https://www.meta.com/help/quest/214966974548157/)).
- Whether the passthrough background appears in the cast or only the FPV window: to be tested.

### B: A second analog receiver (best for the spotter)

Analog video is an open broadcast: any number of receivers on **R4 (5769 MHz)** see the same picture at the same time, with no Wi-Fi and no extra delay.

| Option | Use |
|---|---|
| Second Skydroid (or any 5.8 GHz UVC receiver) on a phone or tablet | spotter or spectators, same setup as [video](17-video.md) |
| Analog monitor or goggles with a 5.8 GHz receiver | stand-alone, no phone needed |

For the **spotter** this is the better choice: they see the live FPV picture and still keep the quad in sight.

### Object detection while flying with the Quest

The Quest occupies the first Skydroid. For [object detection](40-object-detection.md) at the same time, a **second receiver on the laptop** is the clean setup:

```
VTX (R4, 5769 MHz) ──► Skydroid 1 ─ OTG ─► Meta Quest 2 (pilot, HDMI Link)
                   └─► Skydroid 2 ─ USB ─► laptop: YOLO detection (spotter / recording)
```

| | Second receiver on the laptop | Casting the Quest to the laptop |
|---|---|---|
| Picture | the original analog feed | re-encoded headset view, compressed |
| Delay | none extra | noticeable |
| Wi-Fi | not needed | needed (hotspot in the field) |
| OSD and passthrough in the image | OSD only | everything the pilot sees |

Detection runs on the raw feed and does not touch the pilot's view: `python tools/detect.py --device <n> --model visdrone --http 8090` on the laptop. With `--http`, the annotated feed (the address it prints, with the key) can also be opened in the **Quest browser** as a second window next to HDMI Link (≈ 100–200 ms more delay, for watching only): [guide](40-object-detection.md#on-the-meta-quest-or-a-phone).

## Later

- **Recording:** Quest screen recording captures the FPV window together with the surroundings.
- **Quest 3:** colour passthrough would make the mixed-reality mode much more useful.

---

<sub>← [Video](17-video.md) · [Overview](../README.md#how-this-repo-is-organised) · [Preflight checklist](19-preflight-checklist.md) →</sub>
