# Ground station: live telemetry and video on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want, for bench checks, hover tests and spotters. Works for the Velox and the Argus.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). On the website it starts in demo mode; **Connect radio** switches it to the real Pocket (Chrome or Edge).

## Without Python: open the page directly

In **Chrome or Edge** the page talks to the Pocket itself over USB (Web Serial). No Python, no web server:

1. **Radio:** SYS → Hardware → **USB-VCP = LUA** (or Telemetry Mirror), Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
2. **Open the page:** double-click [`tools/live_telemetry.html`](../tools/live_telemetry.html), or use the [docs website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html).
3. **Connect radio** in the top bar, pick the Pocket in the list (usually "USB Serial Device (COMx)"). The browser remembers the permission.

Everything works as with the Python tool: values, horizon, charts, manoeuvres from the page (with heartbeat), video. **Save CSV** downloads what was recorded since connecting; the Python tool writes the CSV continuously instead. Firefox and Safari have no Web Serial, so there only the demo runs. Offline at the field everything works except the map tiles (distance to home still shows).

## Live telemetry

With Python, [`tools/live_telemetry.py`](../tools/live_telemetry.py) shows it live in the browser (any browser, CSV written continuously, `--raw` and `--replay`) ([`live_telemetry.html`](../tools/live_telemetry.html)): status bar (live, armed, flight mode, satellites, armed timer), battery with voltage per cell and lowest cell, link quality, RSSI, SNR and TX power, height and vertical speed, an artificial horizon, the GPS track with home and distance, and charts of the last 2 minutes. Everything is logged to a CSV file, 5 rows per second.

![Live telemetry page](images/live-telemetry.png)

*Live page with test data and a test picture as video (map: satellite or street map, switchable, loads when online).*

![The same page on a phone: values on top, manoeuvre card further down](images/live-telemetry-mobile.png)

1. **Radio:** SYS → Hardware → **USB-VCP = Telemetry Mirror** (telemetry only) or **LUA** (telemetry through the [manoeuvre script](31-scripted-manoeuvres.md), plus starting manoeuvres from the page). The tool detects which one.
2. **PC:** `pip install -r tools/requirements.txt`, Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
3. `python tools/live_telemetry.py --list` shows the port (Windows: `COMx`), then `python tools/live_telemetry.py --port COM5`.
4. Open **http://localhost:8080** (also works on a phone-sized window). Other pack: `--cells 4`. Values come in as soon as the quad is powered and bound; colours warn below 3.7 / 3.5 V per cell, LQ 70 / 50 % and 8 / 6 satellites.

## Manoeuvres from the page

With USB-VCP = LUA the **Manoeuvres** card starts, stops and records the [scripted manoeuvres](31-scripted-manoeuvres.md#start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.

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
