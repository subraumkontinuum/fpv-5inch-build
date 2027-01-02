# Liftoff: telemetry, picture and the AI

Liftoff is the big simulator next to the [built-in one](41-simulator.md). The page shows its picture and all its flight values, and the AI flies in it through a virtual joystick. Windows; the AI flies there since 2026-12-29: it takes the gates, but [not cleanly yet](#until-it-flies-cleanly).

```
Pocket (USB joystick) ──► live_telemetry.py --vjoy ──► vJoy (virtual joystick) ──► Liftoff
                                    ▲                                               │
       AI in the page ──────────────┘              game window as video ◄───────────┘
```

## Setup

1. Start Liftoff once, so that its folder exists. Install the **vJoy** driver (e.g. from [BrunnerInnovation/vJoy](https://github.com/BrunnerInnovation/vJoy)) and set device 1 to 8 axes and 32 buttons in *Configure vJoy*.
2. Double-click [`tools/Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1). It installs the Python packages, writes Liftoff's telemetry file, checks vJoy and puts **Liftoff AI** on the desktop: that starts the game, the tool and the page. No shortcut there? `Liftoff AI.bat` in the same folder does the same.
3. In Liftoff choose the controller **vJoy Device**, calibrate it and assign the axes, **while the tool is running**: vJoy only moves when the tool writes.
4. Game **windowed or borderless** (fullscreen often captures black), 1080p, VSync off ([EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot/pull/67) got about 20 ms from stick to game that way), flight mode **LEVEL** (key A; that is Liftoff's name for Angle).
5. In the page: **Game window** → tab *Window* → Liftoff → *Share*. Enter **camera tilt** and **FOV** of the game quad. For the headset press [**Quest**](18-mixed-reality-quest.md#the-button-quest) now.
6. **Find gate**, **Start**, tick **Steer for real** and **Throttle too**, **SB down**. The list in the AI panel shows what is still missing.

### By hand, without the setup file

- `pip install pygame pyvjoy`, then `python tools/live_telemetry.py --liftoff --vjoy` and open http://localhost:8080. Without `--vjoy` the page only shows picture and telemetry.
- `--vjoy-show` shows which axis is which. Default: CH1 to CH4 are axes 0 to 3, SB is axis 5. Different? `--vjoy-map "rud=3,ele=1,sb=5"`. Right stick forward must make the pitch axis go **plus**, otherwise `--vjoy-invert ele`. Wrong joystick taken? `--vjoy-input Pocket` (part of its name).
- Telemetry: [`TelemetryConfiguration.json`](../config/liftoff/TelemetryConfiguration.json) belongs into `C:\Users\<you>\AppData\LocalLow\LuGus Studios\Liftoff\` (macOS `~/Library/Application Support/LuGus Studios/Liftoff/`, Linux `~/.config/unity3d/LuGus Studios/Liftoff/`). The tool writes it by itself and keeps a different one as `.bak`; `--no-liftoff-config` leaves it alone. Restart Liftoff afterwards. Changed `StreamFormat`? Give the same order with `--liftoff-format Timestamp,Position,...`. 4S pack: `--cells 4`.

## When something does not work

| Seen | Cause | Fix |
|---|---|---|
| *0 of 4 stick axes detected*, or the tool says **READY** and the Pocket moves in `joy.cpl`, but *vJoy Device* does not | `pyvjoy` brings its own `vJoyInterface.dll` 2.1.8, the driver was 2.2.2. Every write is reported as good, but nothing arrives | the tool loads the DLL of the installed driver since 2026-12-29 and warns when the versions do not fit. Check without the radio: `python tools/live_telemetry.py --vjoy-test` moves the axes by itself. By hand: close the tool, copy `C:\Program Files\vJoy\x64\vJoyInterface.dll` over the one in `site-packages\pyvjoy\utils\x64` |
| *the radio is gone from USB* | the Pocket was off USB for a moment | plug in again, **USB Joystick (HID)** |
| The quad stays tilted, *Angle mode* is orange | Liftoff is in ACRO | key **A** in the Liftoff window, or a switch (not SB); the picture shows LEVEL top left |
| *Drone disarmed. Move THROTTLE down to arm* | Liftoff's own arming; the red ARMED in the page does not know about it | click into the Liftoff window, SB up, throttle a little up and all the way down |
| Target and tick boxes are empty again | the page was reloaded | **Game window**, **Find gate**, **Start**, tick the boxes again |
| A value looks mirrored or scaled | field order and units come from community write-ups, not from an official spec | [open an issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues) |

## Tracks for the AI

Double-click `tools/Install Liftoff tracks.bat`, restart Liftoff, then *Single Player → Free Flight → The Drawing Board*. That map is flat and blue, the gates are orange squares with a 3 × 3 m opening: nothing else in the picture has their colour. Set **gate size** in the page to 4 m once (outer edge).

| Track | Layout |
|---|---|
| *ai-straight* | 4 gates in a line, 12 m apart |
| *ai-slalom* | 5 gates, 2 m left and right of the line |
| *ai-oval* | 6 gates in a circle of 34 m, always turning right |

Written by [`liftoff_tracks.py`](../site-tools/liftoff_tracks.py); the file format comes from [liftoff-autolobby](https://github.com/barhoomi/liftoff-autolobby) and [haltere](https://github.com/skulitom/haltere). For an own track: square gates in **one strong colour** that is nowhere else, or the [gate eye](43-ai-technology.md#the-gate-eye).

## Tests, in this order

Each one with **Record** on, so that it can be replayed and compared.

| # | Test | How | Passed when |
|---|---|---|---|
| 1 | Picture | **Game window**, flight line and HUD over the game | at least 30 pictures a second, horizon line on the game's horizon |
| 2 | Seeing | **Find gate**, steering off, fly *ai-straight* by hand | brackets on the gate in 90 % of the time, nothing else magenta in the small picture |
| 3 | Bridge | fly a lap by hand through vJoy | sticks feel the same as without, SB passes through |
| 4 | Steering along | **Steer for real**, at most 15 %, slow straight passes | corrects towards the middle; any stick of yours takes over at once; SB up = off |
| 5 | All sticks | **Throttle too**, 12 km/h, 30 %, *ai-straight*, then *ai-slalom* | every gate, no pulls into the floor |
| 6 | Trained network | steering off first, then on with **Throttle too** | gates passed without touching one |
| 7 | LLM | "follow the orange gate", "stop" | mode and target change within a second, never the sticks |

After 4 and 5: the same [on the real whoop](34-ai-pilot.md#hold-position), 15 % first, one gate, nothing breakable around.

## Until it flies cleanly

Gate size, picture shape and camera angle hardly matter; only **late sticks** bring the network down ([measured](43-ai-technology.md#late-sticks)). How late Liftoff is, the tool measures in flight: *Fine tuning* → **quad follows the sticks after … ms** (needs some yaw). Each stage ends with a number, and the next one starts only when it is reached.

| Stage | What | Done when |
|---|---|---|
| **0 Delay** | network for late sticks, delay measured in flight, gates counted by position | done 2026-12-30: all five courses of the built-in simulator with 133 ms |
| **1 In the game** | 5 runs per track, first *Fly through gates* with the [gate memory](43-ai-technology.md#gate-memory), then the network. Page and black window count gates, touches and lap times; a [flight clip](30-ground-station.md#sessions-recording-export-replay) shows the rest | at least 95 % of the gates, no crash: then stage 5 |
| **2 Measure** | `Record Liftoff.bat`, twice: one to build with, one to check with | both recordings say GOOD |
| **3 Twin and training** | thrust, drag, tilt, motor lag and delay fitted to the first recording, the second one replayed in it. Then one night [on the homelab](43-ai-technology.md#training-on-the-homelab). If the twin is not close enough, a small network learns what is left over (as in [Swift](https://www.nature.com/articles/s41586-023-06419-4)) | twin at most 0.3 m off after 1 s, and the number of stage 1 |
| **4 Teacher in the game** | the network flies by picture; a teacher that knows position and gates writes down what the sticks should be; the network learns from that ([Zurich 2024](https://arxiv.org/abs/2403.12203)) | number of stage 1 |
| **5 Faster** | more than 30 % stick, then Acro; simulator only | faster than the pilot's best clean lap |

**The recording:** close *Liftoff AI*, double-click `tools/Record Liftoff.bat`, load a track in LEVEL and take off. A voice says what to fly and repeats an exercise when something went wrong: 20 s hover, 5 throttle steps, 5 full pushes each of pitch and roll, 3 of yaw, 3 fast runs. At the end it checks the recording and packs `liftoff-recording-<date>.zip`, with every telemetry packet and the sticks of that moment. Tested with a simulated Liftoff and pilot ([`record_liftoff_test.py`](../site-tools/record_liftoff_test.py)), not in the game yet.

## Good to know

- **Throttle too** holds the height it had when it took over and moves it with the target. Take it back by moving the throttle stick (yours until SB goes up) or with SB up. It only goes to vJoy, never to the radio.
- **Manoeuvres and macros** run on the radio and reach Liftoff through the USB joystick, so start them [on the radio](31-scripted-manoeuvres.md). A replayed macro takes the taming dial into account; throttle is never replayed.
- **The prediction line:** fly straight, then turn. *2 s prediction off by … m* (key **Path**) is the number to tune the flight line with.
- Telemetry flows only for the quad you fly, not in replays or when spectating. The sticks on the page come from Liftoff then, not from the radio.
- **Other simulators:** VelociDrone and Liftoff: Micro Drones work with the game window and vJoy; telemetry was not checked there.
- Tested without Windows ([`ai_bridge_test.py`](../site-tools/ai_bridge_test.py)): SB up, stale data, the 30 % cap, the pilot override, throttle and buttons passed through.

---

<sub>← [Built-in simulator: fly yourself, or watch the AI](41-simulator.md) · [Overview](../README.md#how-this-repo-is-organised) · [DJI camera, object detection and video analysis](40-object-detection.md) →</sub>
