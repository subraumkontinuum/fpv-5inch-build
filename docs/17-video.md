# Video

The quad transmits analog video on 5.8 GHz. A Skydroid 5.8G OTG receiver acts as a USB webcam (UVC) on phones, tablets and PCs. Live telemetry and manoeuvre control on the PC are on the [ground station](30-ground-station.md) page.

## Signal chain

![Video chain: one analog feed, four screens](images/video-chain.png)

*One analog feed from either quad, shown on phone, Quest and PC; detection runs as a second window.*

```
Camera HGLRC L2 --(video)--> FC (AT7456 OSD chip) --(video + OSD)--> VTX Unify Pro32 --(5.8 GHz)--> Skydroid --(USB)--> phone / PC
```

## Setting up the VTX

- Power **25 mW** (EU limit). Without SmartAudio, set it with the button on the VTX; the LED blinks the level (button menu per the TBS manual).
- Channel: **R4 = 5769 MHz**, set with the VTX button. An earlier check showed 5865 MHz (band A, channel 1), so confirm the frequency on the receiver after every change.
- Never power the VTX without an antenna.

## Finding the channel on the Skydroid

Power the quad with a battery, then press the search button on the Skydroid. It locks onto the strongest signal.

## Phone or tablet

Plug the Skydroid in via USB-C (OTG) and open a UVC app such as Skydroid FPV, FPViewer or USB Camera.

## PC (Windows)

| Option | How |
|---|---|
| Windows Camera app | switch cameras until the Skydroid image appears |
| OBS Studio | source "Video Capture Device" → Skydroid |
| VLC | Media → Open Capture Device, mode DirectShow, caching 50 ms. Works (Meteor75, 2026-12-29), but the delay is clearly noticeable: **only to check the picture, not to fly** |
| [Ground station](30-ground-station.md#fpv-video-on-the-same-page) | **Camera** button; no player buffer, telemetry next to it. **Measured: 59 ms** (Meteor75 → Skydroid → Chrome, 2026-12-29) |
| ffplay (picture only, very little buffering) | double-click `Low latency video.bat`, [below](#smallest-delay-ffplay) |

### Smallest delay: ffplay

The browser cannot start ffmpeg itself, so there is a starter: double-click [`tools/Low latency video.bat`](../tools/low_latency_video.ps1) (Windows; it needs the `.ps1` next to it, both are in the [tools folder](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools)). It finds ffmpeg or offers to install it with winget (asks first), lists the cameras and opens the chosen one without a player buffer. **F** = full screen, **Q** = close.

It shows the picture only; telemetry, recording and the AI need the ground station page. Close VLC, OBS and the camera in the browser first. To compare the ways: ground station → **Latency** → **Counter mode**, point the quad at the counter and photograph counter and picture together; the difference is the delay. ffplay is not measured yet; the ground station page in Chrome reached **59 ms** (median of 20 flashes, 47 to 78 ms, screen lag included).

By hand:

```
ffmpeg -list_devices true -f dshow -i dummy
ffplay -f dshow -fflags nobuffer -flags low_delay -i video="Skydroid"
```

## OpenCV

[tools/fpv_view.py](../tools/fpv_view.py) shows the feed with a frame-rate counter and is the starting point for object detection.

```
pip install opencv-python
python tools/fpv_view.py --device 1
```

## Meta Quest as goggles

Tested: the Skydroid plugged into a **Meta Quest 2** works with the official **Meta Quest HDMI Link** app (Store, no developer mode). On Android phones the app nExt Camera works too. Full guide and test plan: [18-mixed-reality-quest.md](18-mixed-reality-quest.md).

---

<sub>← [Tuning: in Betaflight or on the radio?](16-tuning-betaflight-vs-radio.md) · [Overview](../README.md#how-this-repo-is-organised) · [Mixed-reality FPV with a Meta Quest](18-mixed-reality-quest.md) →</sub>
