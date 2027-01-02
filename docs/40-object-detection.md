# DJI camera, object detection and video analysis

The [ground station page](30-ground-station.md) takes the live picture of a DJI drone, finds cars, people and more in any picture it shows, and counts them in recorded videos. Everything runs on your own PC, nothing is uploaded.

![City traffic from above: every motorbike, car and pedestrian has its box](images/detection-traffic.webp)

*The example flight with the boxes the page draws. Counted with the VisDrone model: 34 motorbikes, 13 cars, 5 pedestrians in 26 seconds. [Try it](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html), choose **Example flight**.*

| I want to | Where |
|---|---|
| see my DJI drone live on the PC | button **DJI** ([how](#the-camera-of-a-dji-drone)) |
| find objects in the live picture | light **Detection** below the front window: one click on, one click off ([how](#detection-in-the-live-picture)) |
| count cars and people in a video | tab **Video** ([how](#video-analysis)) |
| do it without a browser, on a server, for the Quest | [`tools/detect.py`](#command-line) |

## The camera of a DJI drone

```
DJI drone ──► Goggles 2 or RC-N1 ─ USB ─► phone with DJI Fly ─ Wi-Fi, RTMP ─► PC: live_telemetry.py ──► page
                                                                                        └──► VLC, OBS, tools/detect.py
```

1. **PC:** double-click **`Ground station.bat`** from the [package](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest), or run `python tools/live_telemetry.py --dji`. It needs only Python 3, no extra packages. The page opens at http://localhost:8080.
2. Press **DJI**. The page shows the address to enter, for example `rtmp://192.168.178.20:1935/live`. Windows asks about the firewall once: allow Python in **private networks**.
3. **Phone in the same Wi-Fi** as the PC. In the field: the hotspot of the phone, with the PC in it.
4. **DJI Fly**, camera view: **…** → **Transmission** → **Live Streaming Platforms** → **RTMP**. Enter the address, 720p, about 3 Mbit/s, **Start**.
5. The picture appears by itself in the front window, and comes back by itself when the stream was interrupted.

![The page waits for the drone and shows the address to enter](images/ground-station-dji.png)

**The plain DJI RC with its built-in screen cannot stream** ([source](https://upstream.so/integrations/dji/)). For the Mini 3 Pro of this hangar the way is **Goggles 2 with the phone on USB-C**, or an RC-N1 with the phone. Newer DJI controllers with a screen can, but want a microphone plugged in.

| Good to know | |
|---|---|
| Delay | DJI Fly encodes and sends over Wi-Fi, so the picture is clearly later than in the goggles. The page adds almost nothing: it shows each picture as soon as it is there. **For watching, not for flying** |
| Other programs | VLC → Open network stream → `rtmp://127.0.0.1:1935/live` shows the same stream at the same time |
| Other senders | everything that speaks RTMP with H.264: OBS, ffmpeg, an Android app that streams the FPV receiver. The newest sender wins |
| Only a relay | `python tools/rtmp_server.py` |
| From the website | not possible: a web page alone cannot receive a drone stream. The page has to come from the program on your PC |

| It keeps waiting | Try |
|---|---|
| DJI Fly says it cannot connect | same Wi-Fi? Guest networks often keep devices apart. Firewall: allow Python for private networks. Several addresses shown: try the next one |
| *port 1935 is taken* | another RTMP server is running, for example an old one with Node.js: close it |
| *The stream is H265* | choose H.264 in the sending app |

## Detection in the live picture

![Detection in the front window, counts at the top right, settings at the bottom right](images/ground-station-detection.png)

Click **Detection off** below the front window. It works on every picture: DJI, Skydroid, game window, simulator, a video. The first start loads the model. Boxes carry a number for each object; at the top right stands how many of each kind are in view. In full-screen HUD the boxes are there too.

The display key **Detection** (bottom right) has the settings:

| Setting | Meaning |
|---|---|
| **model** | [COCO or VisDrone](#coco-or-visdrone), or your own YOLO file |
| **sure enough from** | lower finds more, also more nonsense. 35 % is a good start |
| **only these** | for example `car, person` |
| **looks, at most** | how often a second it looks. Lower it when the PC gets loud |
| **check for signal** | Skydroid only: snow or one plain colour means the link is gone, then it does not look for objects in the snow |
| **now / counted** | in view right now / different objects since the start |
| **Record video** | the front window as a file, with or without boxes; **Analyse it** hands it to the [Video](#video-analysis) tab |
| **Photo**, **Events** | a picture; a list with one line for every object that appears or leaves (JSONL) |

**Speed:** the network runs on the graphics card (WebGPU, Chrome or Edge), in a worker of its own, so neither the display nor the [AI pilot](34-ai-pilot.md) waits for it. Without a usable card it runs on one processor core: COCO about 0.3 s a look, VisDrone 2 to 3 s. That is too slow to follow live, but fine for videos.

### COCO or VisDrone

| | COCO (YOLO11n) | VisDrone (YOLO11m) |
|---|---|---|
| Learned from | everyday photos, seen from the side | drone pictures, seen from above |
| Knows | 80 things: person, car, dog, boat … | pedestrian, people (sitting, riding), bicycle, car, van, truck, tricycle, covered tricycle, bus, motor |
| Size, speed | 11 MB, fast | 80 MB, about 7 times slower |
| Example video, boxes in 26 s | 504 | **11,702** |
| of them cars | 337 | 2,918 |
| nonsense (boats, trains) | 89 | 0 |

![The same picture with COCO and with VisDrone](images/coco-vs-visdrone.webp)

**From a drone use VisDrone.** The page takes it by itself for DJI and video files as soon as it is there:

- **COCO** comes by itself: with the website, with the package, or fetched once by the Python tool.
- **VisDrone** is made once: `pip install ultralytics huggingface_hub`, then `python tools/get_models.py visdrone`. That writes `tools/models/visdrone.onnx`. Or press **Choose a model file** in the page: it stays in this browser.
- **Your own:** any YOLO model exported to ONNX by Ultralytics; the names of its classes are read from the file.

## Video analysis

![Video tab: player with boxes, table of counted objects, objects in view over time, a small picture of every object](images/ground-station-video.png)

1. Tab **Video**, drop a video (MP4, WebM, MOV with H.264) or a photo.
2. Choose the model and how many **looks per second of video** it takes: 5 is good, 10 for fast traffic, 2 for a quick overview.
3. **Analyse the whole video.** A bar shows the time left; **Stop** keeps what is counted so far.

| Result | |
|---|---|
| **Table** | for each kind: counted, most at once, on average, how long in view |
| **In view over time** | one lane for each kind. Point at it for the numbers, click to jump there in the video |
| **Every object** | a small picture, when it came and how long it stayed; click jumps there |
| **Boxes** | play the video with the boxes from the analysis, without further computing |
| **Take it along** | table and list as CSV, events as JSONL, the whole analysis as JSON (opens again here), **Video with boxes** |
| **Analysed before** | all analyses stay in this browser |

**find objects while playing** does the same live, without counting the whole video. **Play in the front window** runs a video in a loop like a camera, so everything on the Live tab can be tried with it. The same example is in the course list of the [built-in simulator](41-simulator.md) under *Real flights, video*.

### How it counts

Every look finds boxes; a follower gives each object a number and keeps it while the object is in the picture: where should it be now, which box is nearest, is it the same kind. Doubtful boxes only continue objects that are already known. In the video analysis pieces that belong together (a car behind a tree for a second) are joined afterwards.

It is an estimate, not a census:

- Whoever leaves the picture for longer and comes back counts twice.
- Two motorbikes crossing closely can swap their numbers.
- VisDrone finds a motorbike **and** its rider: two objects.

The result should not depend on how often it looks. The first version did, this one much less (same video, same boxes):

| Looks a second | Cars, first version | Cars, now | Motorbikes, first version | Motorbikes, now |
|---|---|---|---|---|
| 10 | 15 | 13 | 47 | 47 |
| 5 | 14 | 13 | 27 | 35 |
| 2 | 5 | 8 | 7 | 34 |

Two looks a second are too few for the cars here: the drone turns quickly. Page and command line count the same way; [`site-tools/detect_test.py`](../site-tools/detect_test.py) compares them.

## Command line

[`tools/detect.py`](../tools/detect.py) does what a page cannot: a PC without a screen, RTSP cameras, YouTube links, NVIDIA cards with CUDA, a picture for other devices. `pip install opencv-python numpy onnxruntime`, models with [`tools/get_models.py`](../tools/get_models.py).

```bash
python tools/detect.py --list-devices                      # which number has the receiver?
python tools/detect.py --device 1 --model visdrone         # Skydroid, window with boxes
python tools/detect.py --dji                               # DJI Fly streams to this PC
python tools/detect.py --source flight.mp4 --count         # count a video, print the table
python tools/detect.py --source photo.jpg                  # a photo
python tools/detect.py --source rtsp://192.168.1.50:8554/live     # phone app, IP camera
python tools/detect.py --source https://youtu.be/...       # needs: pip install yt-dlp
python tools/detect.py --device 1 --record flight.mp4 --record-raw raw.mp4 --events events.jsonl
```

| Option | Meaning |
|---|---|
| `--model coco\|visdrone`, `--weights file.onnx` | which network |
| `--conf 0.35`, `--classes person,car` | sure enough from; only these |
| `--every 3`, `--threads 4` | look only at every third picture; processor threads |
| `--http 8090`, `--http-quality 60` | picture with boxes for browsers in the network, with a key: open the address it prints (your own key: `--key`) |
| `--no-window`, `--count` | without a screen; only the table at the end |
| `--record`, `--record-raw`, `--events`, `--events-mode all` | video with boxes, video without, list of events |
| `--no-signal-check`, `--static-threshold 0.85` | the check for snow |
| `--backend`, `--width 720 --height 576` | how to open the receiver (PAL: 720 × 576) |

**Graphics card:** `onnxruntime-gpu` (NVIDIA) or `onnxruntime-directml` (Windows, any card) instead of `onnxruntime`; it is used by itself.

### On the Meta Quest or a phone

```bash
python tools/detect.py --device 1 --model visdrone --http 8090 --no-window
```

It prints the address, for example `http://192.168.178.20:8090/`. Open it in the browser of the Quest, next to the [FPV window](18-mixed-reality-quest.md). Same Wi-Fi, firewall as above. About 100 to 200 ms later than the direct picture: for watching. With a second receiver on the laptop the pilot's view stays untouched ([setup](18-mixed-reality-quest.md#object-detection-while-flying-with-the-quest)).

**The FPV receiver on a phone instead of the PC:** an Android app such as *USB Camera* reads the Skydroid and serves it as RTSP (`--source rtsp://…`), or pushes RTMP to the address of the **DJI** button.

## Licences and other people

- **Weights:** YOLO11 comes from [Ultralytics](https://github.com/ultralytics/ultralytics) under AGPL-3.0. The [VisDrone](https://github.com/VisDrone/VisDrone-Dataset) data is for non-commercial research (CC BY-NC-SA 3.0); that applies to models trained with it. That is why neither is in this repo. The website carries the unchanged YOLO11n file.
- **Example footage:** "Royalty-Free 4K Drone Footage, City Traffic, No Copyright", so labelled by its uploader; made smaller here.
- **People and number plates** in your own footage are personal data as soon as somebody can be recognised. Counting is harmless, publishing is not ([regulations](02-regulations.md)).

## Where it comes from

Until 2026-12-31 this was two projects of their own: *dji-drone-rtmp-object-detection* (DJI stream, YOLO, SSD) and *fpv-drone-object-detection* (Skydroid, VisDrone, tracking, a page of its own). Everything they could is in here now:

| Then | Now |
|---|---|
| RTMP relay with Node.js (`server.js`) | [`tools/rtmp_server.py`](../tools/rtmp_server.py), Python only, starts with the **DJI** button |
| `detect.py` and `fpv_detect.py` | [`tools/detect.py`](../tools/detect.py), all sources and options in one |
| `web/index.html` | detection on the Live tab, plus the Video tab |
| `download_model.py`, `get_visdrone_model.py` | [`tools/get_models.py`](../tools/get_models.py) |
| old SSD MobileNet network | left out: it finds less than YOLO11n and needs an OpenCV older than version 5 |

New on top: the DJI picture in the page, analysis of whole videos with statistics, steadier counting.

## Files

| File | Content |
|---|---|
| [`tools/rtmp_server.py`](../tools/rtmp_server.py) | takes the stream, passes the pictures on as they are |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page: scripts `gs-dji`, `gs-detect`, `gs-video` |
| [`tools/detect.py`](../tools/detect.py), [`tools/get_models.py`](../tools/get_models.py) | command line, models |
| [`tools/media/`](../tools/media) | the example flight and what was counted in it |
| [`site-tools/detect_test.py`](../site-tools/detect_test.py) | the test: a real RTMP sender, the real server, the page in a browser |

---

<sub>← [Liftoff: telemetry, picture and the AI](42-liftoff.md) · [Overview](../README.md#how-this-repo-is-organised) · [AI control: let the page fly](34-ai-pilot.md) →</sub>
