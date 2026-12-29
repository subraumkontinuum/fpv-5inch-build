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
| [Ground station](30-ground-station.md#fpv-video-on-the-same-page) | **Camera** button; no player buffer, telemetry next to it. The **Latency** tab measures the delay |
| ffmpeg (lowest latency) | see below |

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
