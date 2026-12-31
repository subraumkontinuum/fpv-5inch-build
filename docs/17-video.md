# Video

The quad transmits analog video on 5.8 GHz. A Skydroid 5.8G OTG receiver acts as a USB webcam (UVC) on phones, tablets and PCs. Live telemetry and manoeuvre control on the PC are on the [ground station](30-ground-station.md) page.

## Signal chain

![Video chain: one analog feed, four screens](images/video-chain.png)

*One analog feed from either quad, shown on phone, Quest and PC; detection runs as a second window.*

```
Camera HGLRC L2 --(video)--> FC (AT7456 OSD chip) --(video + OSD)--> VTX Unify Pro32 --(5.8 GHz)--> Skydroid --(USB)--> phone / PC
```

## Setting up the VTX

- Power **25 mW** (EU limit), and only channels between 5725 and 5875 MHz: raceband **R3 to R6**.
- Never power a VTX without an antenna.

| Quad | Channel | How it is set |
|---|---|---|
| Velox | **R4 = 5769 MHz** | button on the VTX (SmartAudio is not connected). An earlier check showed 5865 MHz, so confirm it on the receiver after every change |
| Meteor75 | **R6 = 5843 MHz** | Betaflight → Video Transmitter, factory setting. The Skydroid shows 5847 MHz for it |

## Finding the channel on the Skydroid

Power the quad with its battery, then press the search button on the Skydroid. It locks onto the strongest signal.

## Phone or tablet

Plug the Skydroid in via USB-C (OTG) and open a UVC app such as Skydroid FPV, FPViewer or USB Camera.

## PC (Windows)

| Way | Good for |
|---|---|
| **[Ground station](30-ground-station.md#fpv-video-on-the-same-page)**, button **Camera** | flying and everything else: telemetry, flight line, recording. **59 ms** from camera to screen (Meteor75, Skydroid, Chrome; median of 20, 47 to 78 ms, screen lag included) |
| **ffplay**, double-click [`Low latency video.bat`](../tools/low_latency_video.ps1) | the bare picture without a player buffer. Finds ffmpeg or offers to install it, lists the cameras. F = full screen, Q = close. Delay not measured yet |
| VLC, OBS, Windows Camera | checking that a picture arrives. VLC: *Media → Open Capture Device*, DirectShow, caching 50 ms; its delay is too long for flying |

Only one program can use the receiver at a time. `Low latency video.bat` needs `low_latency_video.ps1` next to it ([tools folder](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools)). By hand:

```
ffmpeg -list_devices true -f dshow -i dummy
ffplay -f dshow -fflags nobuffer -flags low_delay -i video="USB2.0 PC CAMERA"
```

To compare two ways: ground station → **Latency** → **Counter mode**, point the quad at the counter, photograph counter and picture together; the difference is the delay.

## OpenCV

[tools/fpv_view.py](../tools/fpv_view.py) shows the feed with a frame-rate counter and saves snapshots. [Object detection](40-object-detection.md) works on the same picture.

```
pip install opencv-python
python tools/fpv_view.py --device 1
```

## Meta Quest as goggles

Tested: the Skydroid plugged into a **Meta Quest 2** works with the official **Meta Quest HDMI Link** app (Store, no developer mode). On Android phones the app nExt Camera works too. Full guide and test plan: [18-mixed-reality-quest.md](18-mixed-reality-quest.md).

---

<sub>← [Tuning: in Betaflight or on the radio?](16-tuning-betaflight-vs-radio.md) · [Overview](../README.md#how-this-repo-is-organised) · [Mixed-reality FPV with a Meta Quest](18-mixed-reality-quest.md) →</sub>
