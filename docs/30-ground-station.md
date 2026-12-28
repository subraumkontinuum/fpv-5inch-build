# Ground station: live telemetry, video and log tools on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want: flight display, map, warnings, recording and replay, for bench checks, hover tests and spotters. Works for the Velox, the Argus and the Liftoff simulator.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). **Connect radio** switches it to the real Pocket (Chrome or Edge).

| Way | Needs | Good for |
|---|---|---|
| [Page alone](#without-python-open-the-page-directly) | Chrome or Edge, double-click on the file | the usual way, also on a laptop at the field |
| [Python tool](#with-python) | `pip install -r tools/requirements.txt` | any browser, CSV written continuously, raw capture and replay of the bytes |
| [Liftoff](#liftoff-simulator) | the Python tool with `--liftoff` | trying everything without a quad |

## Without Python: open the page directly

In **Chrome or Edge** the page talks to the Pocket itself over USB (Web Serial). No Python, no web server:

1. **Radio:** SYS → Hardware → **USB-VCP = LUA** (or Telemetry Mirror), Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
2. **Open the page:** double-click [`tools/live_telemetry.html`](../tools/live_telemetry.html), or use the [docs website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html).
3. **Connect radio** in the top bar, pick the Pocket in the list (usually "USB Serial Device (COMx)"). The browser remembers the permission.

The **Radio connection** card on the page has the same steps and a **status log** below them. It says in plain words what happens: port opened, first data, whether the radio sends *radio script (LUA)* or *Telemetry Mirror*, when quad telemetry arrives, SB position, manoeuvres started and ended, and what to do when something fails (port busy, no data after 3 s, no quad values, data stopped, cable pulled). **Save log** downloads it as a text file, handy for asking for help.

Everything works as with the Python tool, including manoeuvres from the page (with heartbeat). The session is recorded in the browser ([sessions](#sessions-recording-export-replay)). Firefox and Safari have no Web Serial, so there only the demo runs. Port busy? See [connection problems](#connection-problems).

## With Python

[`tools/live_telemetry.py`](../tools/live_telemetry.py) reads the radio and serves the same page at http://localhost:8080, for any browser. It writes a CSV log continuously (5 rows per second); `--raw` also saves the raw bytes, `--replay file.bin` plays them back.

1. **Radio:** SYS → Hardware → **USB-VCP = Telemetry Mirror** (telemetry only) or **LUA** (telemetry through the [manoeuvre script](31-scripted-manoeuvres.md), plus sticks and manoeuvres from the page). The tool detects which one.
2. **PC:** `pip install -r tools/requirements.txt`, Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
3. `python tools/live_telemetry.py --list` shows the port (Windows: `COMx`), then `python tools/live_telemetry.py --port COM5`. Other pack: `--cells 4`.
4. Open **http://localhost:8080**. Values come in as soon as the quad is powered and bound.

## What the Live tab shows

- **Top bar:** live, armed, flight mode, satellites, armed timer; craft profile, Voice, HUD, Night, video.
- **Caution strip:** data, battery, link, GPS, armed, manoeuvre, limits (green / amber / flashing red; battery 3.6 / 3.5 V per cell, LQ 70 / 50 %, 8 / 6 satellites).
- **Primary flight display** like in an aircraft: horizon with roll scale, speed tape (km/h) left, height tape with vertical speed right, heading tape, flight path vector, flight line, home arrow and wind.
- **Cards:** battery (ring, per cell, current, mAh, flight time left, lowest cell), link (LQ ring, RSSI, SNR, TX power), **speed** (km/h big, m/s, maximum), height, map (track, home, predicted path, limits circle), sticks and switches, predicted flight path, manoeuvres, last 2 minutes, session recording.

![Live telemetry page](images/live-telemetry.png)

*Live page with test data and a test picture as video (map: satellite or street map, switchable).*

![The same page on a phone: values on top, manoeuvre card further down](images/live-telemetry-mobile.png)

## Flight path prediction

Aircraft displays have three standard symbols for "where am I going", and the page draws all three live:

| Name | Where | What it shows |
|---|---|---|
| **Flight path vector** (velocity vector, "bird") | green symbol in the primary flight display | the direction the quad really moves: sideways drift (GPS course against the nose) and climb or sink angle. The orange aircraft symbol is where the nose points, the green bird is where it goes |
| **Trend vectors** | magenta arrows on the speed and height tapes | speed and height in 4 s if nothing changes |
| **Predicted track** | **Predicted flight path** card (heading-up, 40 m ahead, dots at 1–4 s) and a dashed magenta line on the map | the path of the next 4 s |
| **Flight line** | magenta line **in the primary flight display and over the FPV video**, dots at 1–4 s that get smaller with distance, plus its dashed shadow on the ground | the same 4 s path seen from the quad, in perspective: it curves as soon as a stick moves |

The prediction is simple physics, recalculated with every telemetry sample: in Angle mode the quad accelerates in the direction it tilts (g × tan of the tilt angle), air drag slows it down (default 0.25 per second, a 5" quad then tops out at ≈ 80 km/h at 30° tilt; drag pulls towards the **estimated wind**, so in a hover against the wind the path stays put instead of running upwind). The tilt comes from the attitude telemetry; with USB-VCP = LUA the **sticks** are added (target tilt = stick % × angle limit, default 55°, reached in ≈ 0.15 s; yaw stick turns the path). So the path bends **as soon as a stick moves**, before the quad has fully tilted, and stretches with speed.

Over the video the line needs the camera's **uptilt** and **field of view** (boxes under the video, default 25° and 120°, saved in the craft profile): with the right values the line sits where the quad will really fly. The checkbox switches it off.

**Auto-tune from flight** (button in the path card) fits drag, angle limit and response time to the recorded flight, or to the one being replayed, and saves them in the craft profile: it replays every sample, predicts 2 s ahead, compares with where the quad really was and keeps the values with the smallest median error. It needs about a minute of flight faster than 4 km/h with GPS; Liftoff works well for it. In Acro only drag is fitted (no stick-to-tilt rule there). On a generated test flight it brought the 2 s error from 3.1 m down to 1.0 m.

Limits: GPS speed and course update a few times per second and are only good above ≈ 1 m/s; in Acro the stick-to-tilt rule does not hold (the attitude part still works). **Check on the first flight with the page:** tilting forward must bend the path forward and to the right must bend it right. If a direction is mirrored, the sign of that attitude axis differs from the assumption; tell me and it is one line to flip.

## Flying aids

| Aid | Where | What it does |
|---|---|---|
| **Home arrow** | bottom left in the flight display, bottom right in the HUD | points to the take-off point relative to the nose, with the distance (home = first position with 6+ satellites) |
| **Flight time left** | Battery card, HUD | used mAh against the pack in the profile (default 1300 mAh, land at 80 % used) at the average current of the last ≈ 20 s |
| **Wind (estimate)** | bottom right in the flight display | in slow, steady flight the tilt push equals the drag on the air speed, so wind = ground speed − push ÷ drag. Shown after ≈ 8 s of slow flight, with its direction (from) and an arrow relative to the nose. Arrives in the prediction automatically. A crooked accelerometer trim looks like wind; the estimate scales with the drag value, so run the auto-tune once |
| **Limits** | map (dashed red circle), caution strip **ZONE**, HUD | maximum distance and height from the profile (default 300 m and 120 m, 0 = off). Amber from 90 %, red outside |
| **Voice** | button **Voice** (top bar) | the PC speaks: armed / disarmed with flight time, battery low (below the warn voltage for 3 s), land now, link low / critical, GPS lost, telemetry lost, approaching / outside the limits, one minute left. Key **S** says height, distance, voltage per cell and time left. Works next to the radio's own callouts, which stay the main warning |

## Sessions: recording, export, replay

Everything that comes in is recorded in the browser, from the radio, the Python tool or Liftoff, 5 samples per second (card **Session recording**). The last 15 sessions are kept in the browser automatically (every 15 s and when the page closes); the demo is not kept.

- **Export:** **CSV** (same columns as the Python log plus the sticks), **GPX** (track with height and time for Google Earth or a map app) and **Session file** (for replay). The CSV button in the top bar saves the running session.
- **Replay:** a kept session (button in the list), **Replay a file …** (session file, CSV from this page or from `live_telemetry.py`), or a blackbox log (Blackbox tab → **Replay in Live**). Everything on the Live tab plays along: flight display, flight line, map, sticks, charts. Bar at the bottom: pause (space), speed 0.5–16×, slider, ±5 s with the arrow keys, Close goes back to live data.
- **Blackbox replay:** attitude is integrated from the gyro (gyro offset taken while still on the ground, so it drifts slowly), height from the baro, sticks from rcCommand, map and speed from the GPS frames if the log has them. North is found by lining up tilt with the GPS acceleration. Checked on the Velox logs of 2026-12-27: tilt and GPS acceleration agree (positive correlation on all three flights).

## Craft profiles, HUD, night look, offline

- **Profiles** (top bar): Velox 5in, Argus 5in, Liftoff (sim) and your own (**Profile** → Save as new). A profile holds cells, pack capacity and land-at %, warn and land voltage per cell, camera tilt and FOV, the prediction values and the limits. With Liftoff data the page switches to the Liftoff profile once by itself.
- **HUD** (top bar): full screen, the FPV video (or the simulator window) with a green head-up display over it that sits on the picture: horizon and pitch ladder where they are in the camera view (from camera tilt and FOV), nose mark, flight path vector, flight line, speed and height, heading, battery, time left, LQ, home arrow, big warnings (LAND NOW, LINK LOW, OUTSIDE LIMIT, NO TELEMETRY). Without video it draws its own sky and ground. For a second screen or spectators; Esc leaves.

  ![HUD over the FPV video (test picture)](images/ground-station-hud.png)
- **Night** (top bar): dim red look for the dark, the video keeps its colours.
- **Offline at the field:** the map library is kept in the browser after the first visit with internet, and every map tile once shown is kept too. **Save area offline** (map card) downloads the visible area and three zoom levels deeper (up to 3000 tiles) before you go. **Clear map cache** empties it.
- **Install as an app:** served by `live_telemetry.py` (http://localhost:8080) or opened from the docs website, Chrome and Edge offer **Install** in the address bar: the page then opens in its own window and also starts without internet.

## AI copilot (stage 1: dry run)

Card **AI copilot** under the video. It looks at the FPV picture about 15 times a second and works out what it would steer; **nothing is sent to the radio yet**. The goal is an AI that flies the Meteor75 through gates on its own, like tAInyPilot (an AI whoop racing laps through a cube gate with pink corners).

1. Video on (Skydroid, or **Screen or window** for Liftoff).
2. Choose the mode. Colour modes: **Pick marker colour**, then click the marker in the video (a strongly coloured ball or cloth, or one gate corner). Object mode: **Mark object**, the video stops, draw a box around the object (an RC car, a box, anything), the video runs on.
3. Press **Start**.

| Mode | Yaw | Pitch |
|---|---|---|
| Follow one marker | turns towards the marker | after **Hold this distance**: forward when the marker gets smaller, back when it gets bigger |
| Fly through a gate | turns towards the middle of the corners (needs 3 or more) | forward while the gate is in the middle, nothing when it is off to the side |
| Follow an object | turns towards the object | keeps it as big as when it was marked: follows when it drives away, backs off when it comes closer |

![AI copilot following a toy car marked with a box (test picture)](images/ground-station-ai-copilot.png)

Throttle always stays with the pilot; the card only says "marker high: climb" or "low: descend". The bars show the copilot's steering (magenta) next to your own stick (blue), **pilot agrees** counts how often both point the same way: a good first check that the signs are right before it ever steers. Limits: **max steering** (default 30 %), **strength**, change at most 200 % per second, nothing after 0.3 s without the marker. The HUD shows the same box and arrow; sessions record the copilot's output (`ai_rud`, `ai_ele`).

Object mode follows by look, not by colour: it compares the marked picture with the video (template matching), learns slowly as the object turns, searches the whole picture when it is lost and finds it again. Tested with a generated video of a moving gate (corners found in every frame, yaw always the right way, ≈ 2–3 ms per frame) and of an RC car driving around next to a red box of the same colour (found in 40 of 40 checks, box within 3 px of the car, never jumped to the red box, ≈ 3–5 ms per frame). Next stages: [AI pilot](34-ai-pilot.md).

## FPV video on the same page

Button **Video** in the top bar shows the Skydroid picture (USB OTG, a normal USB camera, UVC) above the flight display, with the flight line over it. Pick the camera in the list, or **Screen or window (simulator)** for a game window; the browser asks once for permission and remembers the choice. **Bigger** puts the video across the whole page width, for a spotter. Close other apps using the receiver first (e.g. `fpv_view.py`, the camera app).

## Sticks and switches

With USB-VCP = LUA the **Sticks and switches** card shows what the radio does, live (5 times a second, from the manoeuvre script's `K` line):

- two gimbals (mode 2): left yaw and throttle (throttle also in % of the stick travel), right roll and pitch
- **SA** safe/ARMED, **SB** off/record/manoeuvre, **SC** turtle/beeper, **SD** rescue
- the **taming dial** in % (GV1)

Handy to check sticks, trims and switches without the quad, and to see later what the pilot did. With Telemetry Mirror the card stays empty: the mirror carries only telemetry, not the sticks.

## Manoeuvres from the page

With USB-VCP = LUA the **Manoeuvres** card starts, stops and records the [scripted manoeuvres](31-scripted-manoeuvres.md#start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.

## Liftoff simulator

The page also works with **Liftoff**: the game picture in the video panel, the sim's telemetry in all the cards. Good for trying the flight line, the prediction and the manoeuvres without a quad.

**Quick setup (Windows):** double-click [`tools/Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1). It installs the Python packages (pyserial, pygame, pyvjoy), finds Liftoff in the Steam libraries and its settings folder, writes the telemetry file, checks the vJoy driver (offers its download page), and writes **Start Liftoff AI.bat** plus a desktop shortcut **Liftoff AI**: that starts Liftoff, the tool (`--liftoff`, with `--vjoy` when vJoy is there) and opens the page. No admin rights needed.

**Telemetry.** Liftoff can stream telemetry over UDP. `live_telemetry.py --liftoff` writes the file it needs for this by itself (start Liftoff once before, so its folder exists; a different file already there is kept as `.bak`; `--no-liftoff-config` leaves it alone). Restart Liftoff afterwards. By hand: copy [`config/liftoff/TelemetryConfiguration.json`](../config/liftoff/TelemetryConfiguration.json) to

```
C:\Users\<you>\AppData\LocalLow\LuGus Studios\Liftoff\
```

(macOS: `~/Library/Application Support/LuGus Studios/Liftoff/`, Linux: `~/.config/unity3d/LuGus Studios/Liftoff/`). Liftoff reads it at every drone reset. Then:

```
python tools/live_telemetry.py --liftoff
```

and open **http://localhost:8080**. The tool turns the sim data into the same values as from the radio: attitude, speed, course, height (from the start point), vertical speed, sticks (Liftoff's own input), battery, motor rpm, and a position drawn on the map around a neutral point. Pass `--cells 4` for a 4S sim pack. If you change `StreamFormat`, give the same order with `--liftoff-format Timestamp,Position,...`.

**Picture.** Run Liftoff **windowed or borderless** (real fullscreen often captures black). In the page: button **Game window** in the top bar → in the browser's dialog the **Window** tab → Liftoff → **Share**. No camera permission is needed for this; if the browser asks for a camera anyway, close that and use **Game window**. Works on the docs website too: as soon as a picture runs, the simulated demo quad stops (pill **NO SIM**), so nothing moves that does not come from you; flight values then come only from the radio or `live_telemetry.py`. Reload the page for the demo again. After reloading the page, pick the window again. The flight line is drawn over the game picture; set **camera tilt** and **FOV** to the values of the sim quad's camera.

**What to try:** fly straight, then turn: the **"2 s prediction off by … m"** line in the Predicted flight path card says how far the prediction lands from where the quad really was 2 s later. That is the number to tune the model with.

**Good to know:**
- Liftoff is flown in Acro, so the prediction uses the attitude only (no stick-to-tilt rule).
- The radio is a joystick for the sim then, so the radio script's stick line is not available; the sticks on the page come from Liftoff.
- The field order and units come from community write-ups, not from an official spec. The quaternion order (X,Y,Z,W or W,X,Y,Z) is detected automatically from the first second on the ground. If something looks mirrored or scaled, tell me.
- Telemetry only flows for the drone Liftoff is simulating, not in replays or when spectating.

## More tools in the same page

The tabs at the top add four tools. They need no radio and no internet; everything stays in the browser.

| Tab | What it does |
|---|---|
| **Blackbox** | Drop a `.BBL` file (straight from the flash). The page lists all logs in it and analyses the one you click: flight and hover data, battery per cell, mAh, motor balance with a top view, I-term, lag and tracking, noise removed by the filters, plus charts (voltage/current/throttle, motors, gyro spectrum, stick against gyro) and plain-language warnings: nose-heavy, swapped props or a slow take-off, pack too deep, current sensor reading too low, motors saturating. **Add to battery log** carries the numbers into the Batteries tab. |
| **Config check** | Paste the output of `diff all` (or open the saved .txt). It lists modes, ports, features and key settings and warns about leftovers (duplicate modes, servo features on a quad), missing ARM, GPS rescue without a fix check, an uncalibrated current sensor and more. |
| **Batteries** | Logbook per pack: date, quad, flight time, start and resting voltage, mAh charged back, internal resistance from the charger. Shows cycles, total flight time, mAh per minute and a warning when the resistance rises. Stored in this browser; **Export CSV** and **Backup (JSON)** / **Restore** move it between computers. |
| **Latency** | Measures the video delay with the Skydroid: point the quad camera at the flashing square, press Start; the page finds each flash in the video and shows the median of 20. **Counter mode** shows a millisecond counter for the photo method instead. Includes the screen's own lag (≈ 5–20 ms). |

![Blackbox tab with the log of 2026-12-27](images/ground-station-blackbox.png)

*Blackbox tab with the hover log of 2026-12-27 (before the current calibration), the same findings as the [log page](32-velox-flight-log-2026-12-27.md).*

![Config check with the Velox diff](images/ground-station-config-check.png)

![Battery logbook with the first pack](images/ground-station-batteries.png)

The screenshots on this page come from [`site-tools/screenshots.py`](../site-tools/screenshots.py): a simulated Pocket, a drawn test picture as camera, the real log and diff.

The decoder was checked against `blackbox_decode`: identical values on the three main logs of 2026-12-27 (1 million frames each way). A 5-minute log takes about 2 seconds.

## Connection problems

| What you see | What to do |
|---|---|
| Pocket not in the port list | On the radio choose **USB Serial (VCP)** when plugging in (Joystick and Storage have no COM port); try another cable (charge-only cables exist). |
| "Failed to open serial port" / port busy | Another program holds the port. Close Betaflight App, EdgeTX Companion, slicers (Cura, PrusaSlicer scan all ports), Arduino IDE, an old `live_telemetry.py`, other tabs of this page; quit them in the tray next to the clock too. Use **Edge or Chrome**, not Opera, Vivaldi or Brave. Replug the radio. |
| Still busy | Check without the browser: close all browsers, then `python -m serial.tools.miniterm COM8 115200`. Opens: the port is free and the browser is the problem (use Edge, or the Python tool). "Access denied": find the program with Microsoft's **Process Explorer** (as administrator): Find → Find Handle or DLL → `USBSER`. |
| Port opens, no data | USB-VCP on the radio = LUA or Telemetry Mirror; with LUA the model needs the manoeuvre script on a telemetry screen. The status log says which step is missing. |

## Good to know

- While USB-VCP runs, the radio is not a joystick for the simulator; for Liftoff the sticks come from the game instead.
- On the field the radio stays on the cable to the laptop: fine for bench and hover tests, less for flying around.
- Which values arrive depends on the quad: GPS only with a fix, height from the baro; Betaflight sends attitude and flight mode over CRSF by default.

## Files

| File | Content |
|---|---|
| [`tools/live_telemetry.py`](../tools/live_telemetry.py) | reads CRSF from the radio (or Liftoff's UDP telemetry with `--liftoff`), serves the page, writes the CSV log |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page: change layout or colours here without touching the Python |
| [`tools/manifest.webmanifest`](../tools/manifest.webmanifest), [`tools/sw.js`](../tools/sw.js), `tools/gs-icon-*.png` | install as an app and start offline (served by `live_telemetry.py` and the docs website) |
| [`tools/fpv_view.py`](../tools/fpv_view.py) | FPV picture alone in an OpenCV window (snapshots) |

Related: [video chain](17-video.md), [telemetry alarms on the radio](15-radio.md#step-6-telemetry-alarms-and-callouts), [scripted manoeuvres](31-scripted-manoeuvres.md).

---

<sub>← [Firmware update to Betaflight 2026.12](21-firmware-update.md) · [Overview](../README.md#how-this-repo-is-organised) · [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) →</sub>
