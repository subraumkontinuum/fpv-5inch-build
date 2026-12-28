# Ground station: live telemetry, video and log tools on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want, for bench checks, hover tests and spotters. Works for the Velox and the Argus.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). On the website it starts in demo mode; **Connect radio** switches it to the real Pocket (Chrome or Edge).

## Without Python: open the page directly

In **Chrome or Edge** the page talks to the Pocket itself over USB (Web Serial). No Python, no web server:

1. **Radio:** SYS → Hardware → **USB-VCP = LUA** (or Telemetry Mirror), Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
2. **Open the page:** double-click [`tools/live_telemetry.html`](../tools/live_telemetry.html), or use the [docs website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html).
3. **Connect radio** in the top bar, pick the Pocket in the list (usually "USB Serial Device (COMx)"). The browser remembers the permission.

The **Radio connection** card on the page has the same steps and a **status log** below them. It says in plain words what happens: port opened, first data, whether the radio sends *radio script (LUA)* or *Telemetry Mirror*, when quad telemetry arrives, SB position, manoeuvres started and ended, and what to do when something fails (port busy, no data after 3 s, no quad values, data stopped, cable pulled). **Save log** downloads it as a text file, handy for asking for help.

Everything works as with the Python tool: values, horizon, charts, manoeuvres from the page (with heartbeat), video. **Save CSV** downloads what was recorded since connecting; the Python tool writes the CSV continuously instead. Firefox and Safari have no Web Serial, so there only the demo runs. Offline at the field everything works except the map tiles (distance to home still shows).

## Live telemetry

With Python, [`tools/live_telemetry.py`](../tools/live_telemetry.py) shows it live in the browser (any browser, CSV written continuously, `--raw` and `--replay`) ([`live_telemetry.html`](../tools/live_telemetry.html)): status bar (live, armed, flight mode, satellites, armed timer), a **caution strip** (data, battery, link, GPS, armed, manoeuvre: green/amber/flashing red), a **primary flight display** like in an aircraft (horizon with roll scale, speed tape left, height tape with vertical speed right, heading tape at the bottom), ring gauges for battery and link, stick and switch positions (LUA), battery with voltage per cell and lowest cell, link quality, RSSI, SNR and TX power, height and vertical speed, an artificial horizon, the GPS track with home and distance, and charts of the last 2 minutes. Everything is logged to a CSV file, 5 rows per second.

![Live telemetry page](images/live-telemetry.png)

*Live page with test data and a test picture as video (map: satellite or street map, switchable, loads when online).*

![The same page on a phone: values on top, manoeuvre card further down](images/live-telemetry-mobile.png)

1. **Radio:** SYS → Hardware → **USB-VCP = Telemetry Mirror** (telemetry only) or **LUA** (telemetry through the [manoeuvre script](31-scripted-manoeuvres.md), plus starting manoeuvres from the page). The tool detects which one.
2. **PC:** `pip install -r tools/requirements.txt`, Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
3. `python tools/live_telemetry.py --list` shows the port (Windows: `COMx`), then `python tools/live_telemetry.py --port COM5`.
4. Open **http://localhost:8080** (also works on a phone-sized window). Other pack: `--cells 4`. Values come in as soon as the quad is powered and bound; colours warn below 3.7 / 3.5 V per cell, LQ 70 / 50 % and 8 / 6 satellites.

## Flight path prediction

Aircraft displays have three standard symbols for "where am I going", and the page draws all three live:

| Name | Where | What it shows |
|---|---|---|
| **Flight path vector** (velocity vector, "bird") | green symbol in the primary flight display | the direction the quad really moves: sideways drift (GPS course against the nose) and climb or sink angle. The orange aircraft symbol is where the nose points, the green bird is where it goes |
| **Trend vectors** | magenta arrows on the speed and height tapes | speed and height in 4 s if nothing changes |
| **Predicted track** | **Predicted flight path** card (heading-up, 40 m ahead, dots at 1–4 s) and a dashed magenta line on the map | the path of the next 4 s |
| **Flight line** | magenta line **in the primary flight display and over the FPV video**, dots at 1–4 s that get smaller with distance, plus its dashed shadow on the ground | the same 4 s path seen from the quad, in perspective: it curves as soon as a stick moves |

The prediction is simple physics, recalculated with every telemetry sample: in Angle mode the quad accelerates in the direction it tilts (g × tan of the tilt angle), air drag slows it down (factor 0.25 per second, a 5" quad then tops out at ≈ 80 km/h at 30° tilt). The tilt comes from the attitude telemetry; with USB-VCP = LUA the **sticks** are added (target tilt = stick % × 55° angle limit, reached in ≈ 0.15 s; yaw stick turns the path). So the path bends **as soon as a stick moves**, before the quad has fully tilted, and stretches with speed.

Over the video the line needs the camera's **uptilt** and **field of view** (boxes under the video, default 25° and 120°, saved in the browser): with the right values the line sits where the quad will really fly. The checkbox switches it off.

Limits: GPS speed and course update a few times per second and are only good above ≈ 1 m/s; wind is not in the model; in Acro the stick-to-tilt rule does not hold (the attitude part still works). **Check on the first flight with the page:** tilting forward must bend the path forward and to the right must bend it right. If a direction is mirrored, the sign of that attitude axis differs from the assumption; tell me and it is one line to flip.

## Liftoff simulator

The page also works with **Liftoff**: the game picture in the video panel, the sim's telemetry in all the cards. Good for trying the flight line, the prediction and the manoeuvres without a quad.

**Telemetry.** Liftoff can stream telemetry over UDP. Copy [`config/liftoff/TelemetryConfiguration.json`](../config/liftoff/TelemetryConfiguration.json) to

```
C:\Users\<you>\AppData\LocalLow\LuGus Studios\Liftoff\
```

(macOS: `~/Library/Application Support/LuGus Studios/Liftoff/`, Linux: `~/.config/unity3d/LuGus Studios/Liftoff/`). Liftoff reads it at every drone reset. Then:

```
python tools/live_telemetry.py --liftoff
```

and open **http://localhost:8080**. The tool turns the sim data into the same values as from the radio: attitude, speed, course, height (from the start point), vertical speed, sticks (Liftoff's own input), battery, motor rpm, and a position drawn on the map around a neutral point. Pass `--cells 4` for a 4S sim pack. If you change `StreamFormat`, give the same order with `--liftoff-format Timestamp,Position,...`.

**Picture.** Run Liftoff **windowed or borderless** (real fullscreen often captures black). In the page: **Video on** → in the source list **Screen or window (simulator)** → pick the Liftoff window. The flight line is drawn over the game picture; set **camera tilt** and **FOV** to the values of the sim quad's camera.

**What to try:** fly straight, then turn: the **"2 s prediction off by … m"** line in the Predicted flight path card says how far the prediction lands from where the quad really was 2 s later. That is the number to tune the model with.

**Good to know:**
- Liftoff is flown in Acro, so the prediction uses the attitude only (no stick-to-tilt rule).
- The radio is a joystick for the sim then, so the radio script's stick line is not available; the sticks on the page come from Liftoff.
- The field order and units come from community write-ups, not from an official spec. The quaternion order (X,Y,Z,W or W,X,Y,Z) is detected automatically from the first second on the ground. If something looks mirrored or scaled, tell me.
- Telemetry only flows for the drone Liftoff is simulating, not in replays or when spectating.

## Sticks and switches

With USB-VCP = LUA the **Sticks and switches** card shows what the radio does, live (5 times a second, from the manoeuvre script's `K` line):

- two gimbals (mode 2): left yaw and throttle (throttle also in % of the stick travel), right roll and pitch
- **SA** safe/ARMED, **SB** off/record/manoeuvre, **SC** turtle/beeper, **SD** rescue
- the **taming dial** in % (GV1)

Handy to check sticks, trims and switches without the quad, and to see later what the pilot did. With Telemetry Mirror the card stays empty: the mirror carries only telemetry, not the sticks.

## Manoeuvres from the page

With USB-VCP = LUA the **Manoeuvres** card starts, stops and records the [scripted manoeuvres](31-scripted-manoeuvres.md#start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.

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

## FPV video on the same page

Button **Video** in the top bar shows the Skydroid picture (USB OTG, a normal USB camera, UVC) above the horizon. Pick the camera in the list; the browser asks once for permission and remembers the choice. **Bigger** puts the video across the whole page width, for a spotter. Close other apps using the receiver first (e.g. `fpv_view.py`, the camera app).

## Good to know

- While USB-VCP runs, the radio is not a joystick for the simulator; set USB-VCP back or pick "Joystick" when plugging in.
- On the field the radio stays on the cable to the laptop: fine for bench tests and hover tests, less for flying around.
- `--raw` also saves the raw bytes; `--replay file.bin` plays them back later.
- Which values arrive depends on the quad: GPS and altitude only with a GPS fix and baro telemetry; Betaflight sends attitude and flight mode over CRSF by default.

## Files

| File | Content |
|---|---|
| [`tools/live_telemetry.py`](../tools/live_telemetry.py) | reads CRSF from the radio, serves the page, writes the CSV log |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page: change layout or colours here without touching the Python |
| [`tools/fpv_view.py`](../tools/fpv_view.py) | FPV picture alone in an OpenCV window (snapshots) |

Related: [video chain](17-video.md), [telemetry alarms on the radio](15-radio.md#step-6-telemetry-alarms-and-callouts), [scripted manoeuvres](31-scripted-manoeuvres.md).

---

<sub>← [Firmware update to Betaflight 2026.12](21-firmware-update.md) · [Overview](../README.md#how-this-repo-is-organised) · [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) →</sub>
