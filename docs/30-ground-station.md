# Ground station: live telemetry, video and log tools on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want: flight display, map, warnings, recording and replay, for bench checks, hover tests and spotters. Works for all three quads and the Liftoff simulator. **Tried with the real Pocket and the Meteor75 on 2026-12-29:** connected over USB, sticks live, video delay 59 ms.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). **Connect radio** switches it to the real Pocket (Chrome or Edge).

| Way | Needs | Good for |
|---|---|---|
| [Page alone](#without-python-open-the-page-directly) | Chrome or Edge, double-click on the file | the usual way, also on a laptop at the field |
| [Python tool](#with-python) | `pip install -r tools/requirements.txt` | any browser, CSV written continuously, raw capture and replay of the bytes |
| [DJI drone](40-object-detection.md) | `Ground station.bat` or the Python tool with `--dji` | live picture of a DJI drone, no extra packages |
| [Liftoff](42-liftoff.md) | the Python tool with `--liftoff` | trying everything without a quad |

## Without Python: open the page directly

In **Chrome or Edge** the page talks to the Pocket itself over USB (Web Serial). No Python, no web server:

1. **Radio:** SYS → Hardware → **USB-VCP = LUA** (or Telemetry Mirror), Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
2. **Open the page:** double-click [`tools/live_telemetry.html`](../tools/live_telemetry.html), or use the [docs website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html).
3. **Connect radio** in the top bar, pick the Pocket in the list (usually "USB Serial Device (COMx)"). The browser remembers the permission.

The display **Connection** has the same steps and a **status log** below them. It says in plain words what happens: port opened, first data, whether the radio sends *radio script (LUA)* or *Telemetry Mirror*, when quad telemetry arrives, SB position, manoeuvres started and ended, and what to do when something fails (port busy, no data after 3 s, no quad values, data stopped, cable pulled). **Save log** downloads it as a text file, handy for asking for help.

Everything works as with the Python tool, including manoeuvres from the page (with heartbeat). The session is recorded in the browser ([sessions](#sessions-recording-export-replay)). Firefox and Safari have no Web Serial, so there only the demo runs. **On Windows the Pocket needs a [driver fix](#windows-driver-for-the-pocket) once.**

## With Python

[`tools/live_telemetry.py`](../tools/live_telemetry.py) reads the radio and serves the same page at http://localhost:8080, for any browser. It writes a CSV log continuously (5 rows per second); `--raw` also saves the raw bytes, `--replay file.bin` plays them back.

1. **Radio:** SYS → Hardware → **USB-VCP = Telemetry Mirror** (telemetry only) or **LUA** (telemetry through the [manoeuvre script](31-scripted-manoeuvres.md), plus sticks and manoeuvres from the page). The tool detects which one.
2. **PC:** `pip install -r tools/requirements.txt`, Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
3. `python tools/live_telemetry.py --list` shows the port (Windows: `COMx`), then `python tools/live_telemetry.py --port COM5`. Other pack: `--cells 4`.
4. Open **http://localhost:8080**. Values come in as soon as the quad is powered and bound.

## What the Live tab shows

The page is laid out like a single-seat cockpit. On a normal PC screen everything is visible at once; only small laptops scroll a little.

| Place | What is there |
|---|---|
| **Top line** | the tabs, also [Update](#update-radio-and-quads-from-the-browser) for radio and quads; where the picture comes from (**Play**, **Game window**, **Camera**, [**Quest**](18-mixed-reality-quest.md#the-button-quest) for the picture in the headset, [**DJI**](40-object-detection.md#the-camera-of-a-dji-drone)), **Bigger**, **HUD**, craft profile, **More** (Voice, Night look, CSV) |
| **Front window**, middle | the FPV picture with flight line and AI marks, as large as the screen allows. Without a picture it asks what you want to see |
| **Lights and values** below the window | lamps for data, armed, flight mode and GPS, the switch for [object detection](40-object-detection.md#detection-in-the-live-picture), armed timer; speed, height, climb, volts per cell, link, limits, time left. Green / amber / red: battery 3.6 / 3.5 V per cell, LQ 70 / 50 %, 8 / 6 satellites |
| **Left display** | battery and link; in the built-in simulator its settings, lap times and the practice curve |
| **Autopilot panel**, right | everything of the [AI](34-ai-pilot.md): on top in amber the next thing to do, below it a light for each condition, the two switches that let it steer, its sticks |
| **Flight display**, bottom left | as in an aircraft: horizon with roll scale, speed tape (km/h) left, height tape with vertical speed right, heading tape, flight path vector, flight line, home arrow and wind |
| **Middle display** | keys **Map** (track, home, predicted path, limits circle), **Gyro** ([below](#gyro-and-3d-view)), **Path** (predicted flight path), **Speed**, **Trends** (last 2 minutes) |
| **Right display** | keys **Sticks**, **Manoeuvres**, **Detection**, **Camera** (source, tilt, FOV, brightness), **Recording**, **Connection** |

Colours: magenta = the AI and what it predicts, blue = the pilot and what can be pressed. In a window narrower than 1320 px the displays share one with all keys; on a phone everything stands in one column. The page remembers which key was pressed last. What the source cannot give is left out.

![Live telemetry page](images/live-telemetry.png)

*Test data and a test picture as video; the map (satellite or street map) shows no tiles here.*

![The same page on a phone: picture, lights and values, then the autopilot panel](images/live-telemetry-mobile.png)

### Gyro and 3D view

![The quad in 3D from behind, next to it angle and turn rate of roll, pitch and yaw as curves; the values come from Betaflight over USB](images/ground-station-gyro.png)

The key **Gyro** shows the quad in 3D, like the Setup tab of the Betaflight App, and the turn rates of the last 10 seconds. *Test data from a stand-in for the quad.* What it can show depends on the way the data comes in:

| Source | Angles | Gyro | How often |
|---|---|---|---|
| **Quad on the USB cable** (**Quad by USB**) | from Betaflight | the real gyro | about 90 times a second |
| **Radio** (telemetry over ELRS) | from Betaflight | not sent; the turn rates are worked out from the angles | a few times a second |
| **Built-in simulator, Liftoff** | from the simulator | from the simulator | with every update |

So in the air the 3D view works over the radio, but the raw gyro does not come through ELRS telemetry. For that there is the blackbox, or the cable on the bench.

**With the cable:** quad on USB, Betaflight App closed (only one program can have the port), Chrome or Edge, **Quad by USB**, choose the flight controller. The page only asks (version, name, angles, gyro, voltage) and never sends a setting. The motors stay off, but with a battery in the quad can still be armed by the radio: **props off**.

**What to look for**

- Tilt the quad by hand: the model must follow in the same direction. If not, the board alignment in Betaflight is wrong. Do not fly.
- Quad still on the table: all three curves near 0. A steady offset is the wandering gyro zero that makes the whoop [drift](36-meteor75-flight-log-2026-12-29.md#why-it-drifts); let it warm up, then calibrate.
- **Heading to 0** makes the way it points now "ahead".

## Flight path prediction

Aircraft displays have three standard symbols for "where am I going", and the page draws all three live:

| Name | Where | What it shows |
|---|---|---|
| **Flight path vector** (velocity vector, "bird") | green symbol in the primary flight display | the direction the quad really moves: sideways drift (GPS course against the nose) and climb or sink angle. The orange aircraft symbol is where the nose points, the green bird is where it goes |
| **Trend vectors** | magenta arrows on the speed and height tapes | speed and height in 4 s if nothing changes |
| **Predicted track** | key **Path** (heading-up, 40 m ahead, dots at 1–4 s) and a dashed magenta line on the map | the path of the next 4 s |
| **Flight line** | magenta line **in the primary flight display and over the FPV video**, dots at 1–4 s that get smaller with distance, plus its dashed shadow on the ground | the same 4 s path seen from the quad, in perspective: it curves as soon as a stick moves |

The prediction is simple physics, recalculated with every telemetry sample: in Angle mode the quad accelerates in the direction it tilts (g × tan of the tilt angle), air drag slows it down (default 0.25 per second, a 5" quad then tops out at ≈ 80 km/h at 30° tilt; drag pulls towards the **estimated wind**, so in a hover against the wind the path stays put instead of running upwind). The tilt comes from the attitude telemetry; with USB-VCP = LUA the **sticks** are added (target tilt = stick % × angle limit, default 55°, reached in ≈ 0.15 s; yaw stick turns the path). So the path bends **as soon as a stick moves**, before the quad has fully tilted, and stretches with speed.

Over the video the line needs the camera's **uptilt** and **field of view** (boxes under the video, default 25° and 120°, saved in the craft profile): with the right values the line sits where the quad will really fly. The checkbox switches it off.

**Auto-tune from flight** (key **Path**) fits drag, angle limit and response time to the recorded flight, or to the one being replayed, and saves them in the craft profile: it replays every sample, predicts 2 s ahead, compares with where the quad really was and keeps the values with the smallest median error. It needs about a minute of flight faster than 4 km/h with GPS; Liftoff works well for it. In Acro only drag is fitted (no stick-to-tilt rule there). On a generated test flight it brought the 2 s error from 3.1 m down to 1.0 m.

Limits: GPS speed and course update a few times per second and are only good above ≈ 1 m/s; in Acro the stick-to-tilt rule does not hold (the attitude part still works). **Check on the first flight with the page:** tilting forward must bend the path forward and to the right must bend it right. If a direction is mirrored, the sign of that attitude axis differs from the assumption: one line to flip, open an issue.

## Flying aids

| Aid | Where | What it does |
|---|---|---|
| **Home arrow** | bottom left in the flight display, bottom right in the HUD | points to the take-off point relative to the nose, with the distance (home = first position with 6+ satellites) |
| **Flight time left** | battery display, HUD | used mAh against the pack in the profile (default 1300 mAh, land at 80 % used) at the average current of the last ≈ 20 s |
| **Wind (estimate)** | bottom right in the flight display | in slow, steady flight the tilt push equals the drag on the air speed, so wind = ground speed − push ÷ drag. Shown after ≈ 8 s of slow flight, with its direction (from) and an arrow relative to the nose. Arrives in the prediction automatically. A crooked accelerometer trim looks like wind; the estimate scales with the drag value, so run the auto-tune once |
| **Limits** | map (dashed red circle), caution strip **ZONE**, HUD | maximum distance and height from the profile (default 300 m and 120 m, 0 = off). Amber from 90 %, red outside |
| **Voice** | button **Voice** (top bar) | the PC speaks: armed / disarmed with flight time, battery low (below the warn voltage for 3 s), land now, link low / critical, GPS lost, telemetry lost, approaching / outside the limits, one minute left. Key **S** says height, distance, voltage per cell and time left. Works next to the radio's own callouts, which stay the main warning |

## Sessions: recording, export, replay

**Flight clip:** key **Recording**, **Record a flight clip**. A video file of the front window with what the AI takes for a gate, the way flown in the last 20 seconds and the sticks (blue = what the quad got, magenta = AI), at most 2 minutes. For showing it to others, and for finding out why the AI did something.

![One picture of a flight clip: gate vision and flight path bottom left, sticks bottom right](images/flight-clip.webp)

Everything that comes in is recorded in the browser, from the radio, the Python tool or Liftoff, 5 samples per second (key **Recording**). The last 15 sessions are kept in the browser automatically (every 15 s and when the page closes); the demo is not kept.

- **Export:** **CSV** (same columns as the Python log plus the sticks), **GPX** (track with height and time for Google Earth or a map app) and **Session file** (for replay). The CSV button in the top bar saves the running session.
- **Replay:** a kept session (button in the list), **Replay a file …** (session file, CSV from this page or from `live_telemetry.py`), or a blackbox log (Blackbox tab → **Replay in Live**). Everything on the Live tab plays along: flight display, flight line, map, sticks, charts. Bar at the bottom: pause (space), speed 0.5–16×, slider, ±5 s with the arrow keys, Close goes back to live data.
- **Blackbox replay:** attitude is integrated from the gyro (gyro offset taken while still on the ground, so it drifts slowly), height from the baro, sticks from rcCommand, map and speed from the GPS frames if the log has them. North is found by lining up tilt with the GPS acceleration. Checked on the Velox logs of 2026-12-27: tilt and GPS acceleration agree (positive correlation on all three flights).

## How fast it is

**Connection** tab, first lines: how often every display is really drawn, and how old the sticks on the screen are.

| From the stick line on the USB cable to the stick on the screen | Before | **Since 2027-01-02** |
|---|---|---|
| radio in the page (**Connect radio**) | 98 ms, 95 % 192 ms; 3 of 4 values never shown | **8 ms**, 95 % 16 ms; all shown |
| radio through `live_telemetry.py` | 132 ms, 95 % 225 ms; 3 of 4 values never shown | **9 ms**, 95 % 18 ms; all shown |

- **Sticks, horizon, flight line, HUD and gyro** are drawn with every picture of the screen in which something is new. Before: 5 times a second with the radio, 17 in the simulator, 29 for the gyro.
- **The limits that stay:** the radio's script sends the sticks 20 times a second, the whoop its attitude about once a second. A faster screen does not change that. For the real gyro [plug the quad in by USB](#gyro-and-3d-view).
- **Simulator:** fetching the picture for the AI from the graphics card took two thirds of the time, even while you flew yourself. Now it is fetched 30 times a second while the AI looks, as in its training, and 10 times otherwise. It aims for the refresh rate of your screen and lowers the sharpness first when the PC cannot keep up.
- **A weak PC** draws the instruments less often again, by itself: reading the quad and the radio comes first.
- **Camera:** 59 ms from lens to screen, measured with the Skydroid; that part has not changed.

Measure it yourself: [`display_test.py`](../site-tools/display_test.py), also against an older version.

## Craft profiles, HUD, night look, offline

- **Profiles** (top bar): Velox 5in, Argus 5in, Meteor75, Liftoff (sim) and your own (**More** → **Edit craft profile** → Save as new). A profile holds cells, pack capacity and land-at %, warn and land voltage per cell, camera tilt and FOV, the prediction values and the limits. With Liftoff data the page switches to the Liftoff profile once by itself.
- **HUD** (top bar): full screen, the FPV video (or the simulator window) with a green head-up display over it that sits on the picture: horizon and pitch ladder where they are in the camera view (from camera tilt and FOV), nose mark, flight path vector, flight line, speed and height, heading, battery, time left, LQ, home arrow, big warnings (LAND NOW, LINK LOW, OUTSIDE LIMIT, NO TELEMETRY). Without video it draws its own sky and ground. For a second screen or spectators; Esc leaves.

  ![HUD over the picture of the built-in simulator](images/ground-station-hud.png)
- **Night look** (**More**): dim red look for the dark, the video keeps its colours.
- **Offline at the field:** the map library is kept in the browser after the first visit with internet, and every map tile once shown is kept too. **Save area offline** (key **Map**) downloads the visible area and three zoom levels deeper (up to 3000 tiles) before you go. **Clear map cache** empties it.
- **Install as an app:** served by `live_telemetry.py` (http://localhost:8080) or opened from the docs website, Chrome and Edge offer **Install** in the address bar: the page then opens in its own window and also starts without internet.

## AI, simulators, object detection

Each has its own page:

| | |
|---|---|
| [**AI control**](34-ai-pilot.md) | the panel on the right: flies through gates, follows an object, holds the position |
| [**Built-in simulator**](41-simulator.md) | button **Play**: fly yourself, against the AI or just watch |
| [**Liftoff**](42-liftoff.md) | picture and flight values of the game, the AI flies in it |
| [**DJI camera, object detection**](40-object-detection.md) | the stream of a DJI drone, cars and people found and counted |

## FPV video on the same page

**Camera** in the top bar shows the Skydroid picture (USB OTG, a normal USB camera, UVC), **Game window** a simulator; the flight line lies over it. Another camera: key **Camera** on the right display; the browser asks once for permission and remembers it. **Bigger** uses the whole page width, for a spotter. Close other apps using the receiver first (e.g. `fpv_view.py`, the camera app).

## Sticks, switches, manoeuvres

With USB-VCP = LUA the display **Sticks** shows what the radio does, live (5 times a second, from the manoeuvre script's `K` line):

- two gimbals (mode 2): left yaw and throttle (throttle also in % of the stick travel), right roll and pitch
- **SA** safe/ARMED, **SB** off/record/manoeuvre, **SC** turtle/beeper, **SD** rescue
- the **taming dial** in % (GV1)

Handy to check sticks, trims and switches without the quad, and to see later what the pilot did. With Telemetry Mirror it stays empty: the mirror carries only telemetry, not the sticks.

With USB-VCP = LUA the display **Manoeuvres** starts, stops and records the [scripted manoeuvres](31-scripted-manoeuvres.md#start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.

## Update: radio and quads from the browser

![Update tab: left the radio with a newer version ready, right a whoop with three settings that differ](images/ground-station-update.png)

The tab **Update** brings the files of this repo onto the radio and its settings into a quad, without EdgeTX Companion and without pasting into a command line. Chrome or Edge on a PC. The files come from the [website](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html), which is built from the repo; without internet the ones in the downloaded package count. *The picture shows a stand-in for card and quad.*

### Radio

1. Radio on, USB cable in, on the radio **USB Storage (SD)**. Windows shows a new drive.
2. **Choose SD card:** pick the drive itself, not a folder in it, and allow changes. The page says which version is on it and what is new.
3. **Flash.**
4. Eject the drive in Windows, then pull the cable. A new model does not show up? Switch the radio off and on.

Next time the page still knows the card: one click, or none if the browser may always use it.

| What happens | |
|---|---|
| **Before** | all files are loaded and checked against their checksum; only then the first one is written. The old ones are kept on the card in `FPV5INCH/backup` (the last twelve states) |
| **Written** | models 10 to 13, `mnvr.lua`, our voice files. Radio settings, other models and the standard voice pack are not touched |
| **Kept** | trims, receiver number and the unlocked hold button of our models. An own model on one of our numbers moves to a free number |
| **After** | every file is read back and compared. If one fails, all old files go back by themselves |
| **Written down** | version, date and result in `FPV5INCH/installed.json` and `log.txt` on the card, and in the list on the tab |
| **Go back** | one click to any kept state, also to the one before the first flash |

### Quad

1. **Props off.** Quad on the USB cable, Betaflight App closed.
2. **Check the quad:** the page finds out which quad it is (by its board), reads all settings and shows only those that differ from ours, with the reason. Nothing is changed; the quad restarts once.
3. Untick what you want to keep, then **Write settings**. A complete backup goes into your downloads first. If Betaflight refuses a line, nothing is saved. After the restart everything is read again and compared.
4. Before flying: check the switches in the Modes tab and the motors once, props still off.

**Put back** in the list below writes the old values again. *Taming on the radio* (full power in Betaflight) is only ticked by itself when the quad already flies that way. Personal calibration, like level trims, is never touched. Which files belong to which quad stands in [`config/quads.yml`](../config/quads.yml).

**Not here: the firmware itself.** The tab says which Betaflight is on the quad and whether a newer one exists. Flashing it stays with the Betaflight App: it builds the right one for the board, and a wrong one leaves the quad dead until it is rescued ([guide](21-firmware-update.md)).

### Newer than installed

Every change of the radio files or settings gets a version and a line that says what is new, in [`config/releases.yml`](../config/releases.yml); a test refuses a change without one. When the repo is ahead of what was last installed from this browser, a dot appears on the tab and **UPDATE** lights up on the main page.

**Tested** ([`update_test.py`](../site-tools/update_test.py)) with a stand-in card and a stand-in quad: wrong folder, damaged download, full card in the middle, interrupted update, going back byte for byte; refused setting, unknown board, two rate profiles. Not yet with the real Pocket and a real quad.

## More tools in the same page

The tabs at the top add more tools; [Update](#update-radio-and-quads-from-the-browser) has its own section. They need no radio and no internet; everything stays in the browser.

| Tab | What it does |
|---|---|
| **Video** | [Counts cars, people and more](40-object-detection.md#video-analysis) in your own videos, with statistics |
| **Blackbox** | On top **all flights** in one table: date, quad, time in the air, hover throttle, volts per cell, balance, findings. Click one for the full analysis and **Replay in Live**. The flights of this repo are in it ([how they get there](#all-flights-in-one-list)), and every log you open joins by itself and stays in this browser.<br>Below, drop a `.BBL` file (straight from the flash). The page lists all logs in it and analyses the one you click: flight and hover data, battery per cell, mAh, motor balance with a top view, I-term, lag and tracking, noise removed by the filters, plus charts (voltage/current/throttle, motors, gyro spectrum, stick against gyro) and plain-language warnings: nose-heavy, swapped props or a slow take-off, pack too deep, current sensor reading too low, motors saturating. **Add to battery log** carries the numbers into the Batteries tab. |
| **Config check** | Paste the output of `diff all` (or open the saved .txt). It lists modes, ports, features and key settings and warns about leftovers (duplicate modes, servo features on a quad), missing ARM, GPS rescue without a fix check, an uncalibrated current sensor and more. |
| **Batteries** | Logbook per pack: date, quad, flight time, start and resting voltage, mAh charged back, internal resistance from the charger. Shows cycles, total flight time, mAh per minute and a warning when the resistance rises. Stored in this browser; **Export CSV** and **Backup (JSON)** / **Restore** move it between computers. |
| **Latency** | Measures the video delay with the Skydroid: point the quad camera at the flashing square, press Start; the page finds each flash in the video and shows the median of 20 (Meteor75 with the Skydroid: **59 ms**). **Counter mode** shows a millisecond counter for the photo method instead. Includes the screen's own lag (≈ 5–20 ms). |

### All flights in one list

![Table of all flights with their key numbers](images/ground-station-flights.png)

32 flights of the Velox and the Meteor75 so far, half an hour in the air. The raw logs are not in the repo: they are up to 100 MB each and hold GPS positions. [`site-tools/flights.mjs`](../site-tools/flights.mjs) turns them into small reports with the page's own code (numbers, curves, attitude for the replay, **no positions**) in [`data/flights`](../data/flights):

```bash
node site-tools/flights.mjs BTFL_BLACKBOX_LOG_….BBL     # name and quad: data/flights/names.json
```

A log whose header is damaged (the flash was busy at the start) is read with the field list of its neighbour. That brought back a first flight of 2026-12-24 with 141 A at its peak.

![Blackbox tab with the log of 2026-12-27](images/ground-station-blackbox.png)

*Blackbox tab with the hover log of 2026-12-27 (before the current calibration), the same findings as the [log page](32-velox-flight-log-2026-12-27.md).*

![Config check with the Velox diff](images/ground-station-config-check.png)

![Battery logbook with the first pack](images/ground-station-batteries.png)

The screenshots on this page come from [`site-tools/screenshots.py`](../site-tools/screenshots.py): a simulated Pocket, a drawn test picture as camera, the real log and diff.

The decoder was checked against `blackbox_decode`: identical values on the three main logs of 2026-12-27 (1 million frames each way). A 5-minute log takes about 2 seconds.

## Connection problems

First look: [`tools/Check COM ports.bat`](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools) (double-click) tries every port and shows its state, or open the Device Manager.

| What you see | What to do |
|---|---|
| **"Failed to open serial port"**, yellow mark on the port (code 10) | The Windows driver did not start: [driver fix](#windows-driver-for-the-pocket). This was the reason here, although it looks like a busy port |
| "Failed to open serial port", no mark | Another program holds it: Betaflight App, EdgeTX Companion, slicers (Cura and PrusaSlicer scan all ports), Arduino IDE, an old `live_telemetry.py`, another tab of this page. Close them, also in the tray, replug the radio. Use Chrome or Edge, not Opera, Vivaldi or Brave |
| Pocket not in the list | Choose **USB Serial (VCP)** on the radio (Joystick and Storage have no port); try another cable. The quad on USB looks almost the same (also 0483:5740): unplug it |
| Port opens, no data | USB-VCP on the radio = LUA or Telemetry Mirror; with LUA the model needs the manoeuvre script on a telemetry screen |
| *Ride along* says "five times a second", or the radio test wants a newer script | `mnvr.lua` is older than 2027-01-02: [Update tab](#update-radio-and-quads-from-the-browser) |
| SB arrives, sticks and other switches stand still | old `mnvr.lua` on the radio: copy the current one to `SCRIPTS/TELEMETRY/`, delete `mnvr.luac`, restart |
| "no flight values" | the quad is off or not bound |

### Windows driver for the Pocket

Once per PC. In serial mode EdgeTX describes itself so that Windows splits the port into two halves, and neither starts. Confirmed on Windows 11 on 2026-12-29:

1. Radio plugged in as **USB Serial (VCP)**, quad unplugged. Start [Zadig](https://zadig.akeo.ie) (no installation).
2. **Options:** tick *List All Devices*, **untick** *Ignore Hubs or Composite Parents*.
3. Choose **Radiomaster Pocket Serial Port (Composite Parent)**: USB ID **0483 5740** without a third field, driver *usbccgp*. Not *Interface 0* or *1*, and never another device: a keyboard or mouse would stop working.
4. Right of the arrow step to **USB Serial (CDC)** (not WinUSB), then **Replace Driver**.
5. Replug the radio, choose USB Serial, **Connect radio**.

Undo: uninstall the device in the Device Manager with *remove driver*, replug. The way through *Update driver* and `usbser.inf` was refused on this PC. Background: [uavoverhead.com](https://uavoverhead.com/help/usb-radiomaster-pocket-serial-driver), [EdgeTX pull request 8082](https://github.com/EdgeTX/edgetx/pull/8082).

## Good to know

- While USB-VCP runs, the radio is not a joystick for the simulator; for Liftoff the sticks come from the game instead.
- On the field the radio stays on the cable to the laptop: fine for bench and hover tests, less for flying around.
- Which values arrive depends on the quad: GPS only with a fix, height from the baro; Betaflight sends attitude and flight mode over CRSF by default.

## Files

| File | Content |
|---|---|
| [`tools/live_telemetry.py`](../tools/live_telemetry.py) | reads CRSF from the radio (or Liftoff's UDP telemetry with `--liftoff`), serves the page, writes the CSV log; without a source only the page |
| `tools/Ground station.bat` | double-click: the page with the DJI stream ready, needs only Python |
| [`tools/headset.py`](../tools/headset.py), [`tools/headset.html`](../tools/headset.html) | [the picture on a Quest](18-mixed-reality-quest.md#the-button-quest): small server and viewer |
| [`tools/rtmp_server.py`](../tools/rtmp_server.py), [`tools/detect.py`](../tools/detect.py) | [DJI stream and object detection](40-object-detection.md#files) |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page, one single file. It is built from [`tools/page/`](../tools/page): change a part there, then `python site-tools/build_page.py` |
| [`tools/manifest.webmanifest`](../tools/manifest.webmanifest), [`tools/sw.js`](../tools/sw.js), `tools/gs-icon-*.png` | install as an app and start offline (served by `live_telemetry.py` and the docs website) |
| [`tools/fpv_view.py`](../tools/fpv_view.py) | FPV picture alone in an OpenCV window (snapshots) |

Related: [video chain](17-video.md), [telemetry alarms on the radio](15-radio.md#step-6-telemetry-alarms-and-callouts), [scripted manoeuvres](31-scripted-manoeuvres.md).

---

<sub>← [Firmware update to Betaflight 2026.12](21-firmware-update.md) · [Overview](../README.md#how-this-repo-is-organised) · [Built-in simulator: fly yourself, or watch the AI](41-simulator.md) →</sub>
