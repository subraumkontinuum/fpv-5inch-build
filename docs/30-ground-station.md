# Ground station: live telemetry, video and log tools on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want: flight display, map, warnings, recording and replay, for bench checks, hover tests and spotters. Works for all three quads and the Liftoff simulator. **Tried with the real Pocket and the Meteor75 on 2026-12-29:** connected over USB, sticks live, video delay 59 ms.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). **Connect radio** switches it to the real Pocket (Chrome or Edge).

| Way | Needs | Good for |
|---|---|---|
| [Page alone](#without-python-open-the-page-directly) | Chrome or Edge, double-click on the file | the usual way, also on a laptop at the field |
| [Python tool](#with-python) | `pip install -r tools/requirements.txt` | any browser, CSV written continuously, raw capture and replay of the bytes |
| [DJI drone](40-object-detection.md) | `Ground station.bat` or the Python tool with `--dji` | live picture of a DJI drone, no extra packages |
| [Liftoff](#liftoff-simulator) | the Python tool with `--liftoff` | trying everything without a quad |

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
| **Top line** | the tabs, also [Update](#update-radio-and-quads-from-the-browser) for radio and quads; where the picture comes from (**Play**, **Game window**, **Camera**, [**DJI**](40-object-detection.md#the-camera-of-a-dji-drone)), **Bigger**, **HUD**, craft profile, **More** (Voice, Night look, CSV) |
| **Front window**, middle | the FPV picture with flight line and AI marks, as large as the screen allows. Without a picture it asks what you want to see |
| **Lights and values** below the window | lamps for data, armed, flight mode and GPS, the switch for [object detection](40-object-detection.md#detection-in-the-live-picture), armed timer; speed, height, climb, volts per cell, link, limits, time left. Green / amber / red: battery 3.6 / 3.5 V per cell, LQ 70 / 50 %, 8 / 6 satellites |
| **Left display** | battery and link; in the built-in simulator its settings, lap times and the practice curve |
| **Autopilot panel**, right | everything of the [AI](#ai-control): on top in amber the next thing to do, below it a light for each condition, the two switches that let it steer, its sticks |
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

## Craft profiles, HUD, night look, offline

- **Profiles** (top bar): Velox 5in, Argus 5in, Meteor75, Liftoff (sim) and your own (**More** → **Edit craft profile** → Save as new). A profile holds cells, pack capacity and land-at %, warn and land voltage per cell, camera tilt and FOV, the prediction values and the limits. With Liftoff data the page switches to the Liftoff profile once by itself.
- **HUD** (top bar): full screen, the FPV video (or the simulator window) with a green head-up display over it that sits on the picture: horizon and pitch ladder where they are in the camera view (from camera tilt and FOV), nose mark, flight path vector, flight line, speed and height, heading, battery, time left, LQ, home arrow, big warnings (LAND NOW, LINK LOW, OUTSIDE LIMIT, NO TELEMETRY). Without video it draws its own sky and ground. For a second screen or spectators; Esc leaves.

  ![HUD over the picture of the built-in simulator](images/ground-station-hud.png)
- **Night look** (**More**): dim red look for the dark, the video keeps its colours.
- **Offline at the field:** the map library is kept in the browser after the first visit with internet, and every map tile once shown is kept too. **Save area offline** (key **Map**) downloads the visible area and three zoom levels deeper (up to 3000 tiles) before you go. **Clear map cache** empties it.
- **Install as an app:** served by `live_telemetry.py` (http://localhost:8080) or opened from the docs website, Chrome and Edge offer **Install** in the address bar: the page then opens in its own window and also starts without internet.

## AI control

The panel next to the picture. It watches the FPV picture up to 30 times a second and flies towards what it finds: through gates, after a coloured marker, or after an object you mark. Magenta is always the AI, blue what the quad really gets.

1. **Game window** (Liftoff) or **Camera** (Skydroid).
2. **Find gate**: the page looks for a coloured frame and sets colour and tolerance by itself (one whole gate must be in the picture). By hand: **Pick colour**, then click the gate. For an object: **Mark object**, the picture stops, draw a box.
3. **Start**. The white line above the bars says what it is doing, brackets in the picture show the gate it flies to (magenta) and the one after it (white).
4. To let it fly: **Steer for real**, in the simulator also **Throttle too**, then **SB down**.

**The list in the panel shows what is still missing** between the AI and the quad: picture, target, AI running, steering, connection, Angle mode, SB, your sticks. The headline names the next step; green everywhere means it steers.

![AI flying through a gate (drawn stand-in for the game)](images/ground-station-ai-gates.png)

| Mode | What it does |
|---|---|
| **Fly through gates** | flies its speed vector through the middle of the gate, straight on for a moment, then to the next one. With all sticks (simulator) it stops and looks around when it sees no gate |
| **Follow a coloured marker** | turns towards it; **Hold this distance** also flies forward and back |
| **Follow an object** | follows the look of what you marked (an RC car), keeps it as big as it was |
| **Trained network** | a network that learned to fly by itself ([training](34-ai-pilot.md#the-network-for-the-built-in-simulator)); it counts the gates in the picture to know which one is next |
| **Hold position** | keeps the quad where it is, from the camera picture alone ([below](#hold-position)). The throttle stays with you |

**How it sees a gate:** a patch of the colour with a hole and at least three sides; an opening closed all around by the colour (so gates that touch in the picture stay separate); or four corner markers. A gate cut off at the edge is completed from the side that is visible. **How it flies:** with the simulator's telemetry it turns the picture position into a real direction (camera tilt, FOV, pitch and roll taken out), then controls speed, sideways drift and climb. Without telemetry it only keeps the gate in the middle.

**Two settings must match the game:** camera tilt and FOV (key **Camera**). In the bench 12° too little tilt still worked, 15° too much flew over every gate. A wide window sees little below the horizon: 15 to 20° tilt is easier for the AI than 30°. The sim quad must fly in **Angle** mode (Liftoff: **LEVEL**, key A); the list says so when it does not level itself.

**It remembers the gates.** Where the simulator sends the position (built-in simulator, Liftoff), the page keeps a map of every gate it has seen and flies on when one leaves the picture, breaks off or comes late: *flying to the remembered gate*. In Liftoff set **gate size** once (outer edge; our tracks 4 m). With wind, a broken picture and late sticks at the same time it still flew most courses it had never seen, without the memory none ([numbers](34-ai-pilot.md#gate-memory)).

**Gates of any colour:** tick **find gates of any colour** instead of choosing one. A small network then looks for the shape ([how, and how to train it on Liftoff](34-ai-pilot.md#the-gate-eye)).

**What the AI sees:** the small picture in the AI panel runs in every mode, also while the AI is off, and in full screen in the corner (a click puts it away). It shows what the AI works with right now:

| Mode | The small picture |
|---|---|
| Fly through gates, coloured marker | the camera picture, dark; magenta is everything that counts as the target colour |
| Trained network | only the 64 × 48 points the network gets |
| Follow an object | the picture with the box around the object |
| Hold position | the picture with the spots it holds on to |
| [RaceGOW tracks](#racegow-tracks) | its map, drawn from where the quad is: pipes grey, the next opening magenta, its line blue. This pilot does not look at the camera picture |

**Fine tuning** (below the bars; stays open once opened): straw or signs in magenta too? Lower **tolerance**. **Speed** 5 to 40 km/h, **max steering** up to 30 %.

**It lets go by itself** when the picture stands still for a second (**Hold position**: 0.3 s) (game paused or minimised), without telemetry, or when you move a stick. The page may lie behind the game window: a timer of its own keeps the AI running.

![AI following a toy car marked with a box (test picture)](images/ground-station-ai-copilot.png)

**Tested as a loop** ([`site-tools/closed_loop_test.py`](../site-tools/closed_loop_test.py), on every push): the page flies a drawn stand-in with simple physics, orange gates over a straw-coloured field with bales. Straight, slalom and up-and-down tracks: 4 of 4 gates each; oval: 5 gates in 30 s at 12 km/h, 8 at 25 km/h; no frame touched. The version before flew through none of them: it looked for three coloured corners and did not see an ordinary frame. The stand-in is not Liftoff: motor lag, light and real scenery are missing. More: [AI control](34-ai-pilot.md).

### Hold position

Against drifting indoors: the page remembers the picture at the moment you hand over and tilts the quad so that the picture stays the same. No GPS, no telemetry, no markers.

![The page holds the whoop in front of a shelf: cross = the remembered middle, arrow = the wanted tilt](images/ground-station-hold.png)

1. **Play**, course **Room: hold the position** (or choose **Hold position** in the AI panel). Take off yourself, then hand over with SB or key **B**. **Watch the AI** does it all alone.
2. With a real picture: **Camera**, **Hold position**, **Start**. Nothing is steered yet: the cross shows where the remembered middle is now, the arrow where the AI would tilt, *away from the place* the distance in centimetres.
3. Set **distance to the wall** roughly (*Fine tuning*). It turns angles into metres.
4. **Steer for real** and SB: only after the [three tests](34-ai-pilot.md#hold-position-on-the-whoop).

| Rule | |
|---|---|
| Throttle | always yours. The line below the picture says *a bit high* or *a bit low* |
| Tilt | at most 6°, no yaw |
| A stick you move | takes over at once. Let go and it stops the quad and holds the new place |
| It lets go by itself | no picture for 0.3 s, the place not recognised for 0.7 s, too little to see, more than 1.2 m away. Then SB back and on again |

**Needs something to look at:** shelves, pictures, furniture. Fog, a covered lens or a nearly dark room make it let go. **Hold here** remembers a new place.

## Built-in simulator

**Play** in the top bar: a small FPV simulator inside the page, to fly yourself and to test the AI. No Liftoff, no vJoy, no Python. It also runs on the website: [play](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play), [just watch](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch).

![Built-in simulator, the trained network flies the race track](images/ground-station-game.png)

| Button | What it does |
|---|---|
| **Hand over to the AI** (key **B**, SB on the radio) | the AI takes off if needed and flies; once more and you fly. **Start** and **Stop** in the AI panel do the same without a radio |
| **Watch the AI** | takes off, flies the course, lands, starts again; **Land** ends it. On a phone **Play** does this at once |
| **Let the AI practise** | the AI gets faster by trying ([below](#the-ai-practises)) |

**Flying yourself**

| With | How |
|---|---|
| **Pocket** | USB, choose **USB Joystick (HID)**, move a stick so the browser sees it. Throttle all the way down, then up. Roll, pitch, throttle, yaw and SB are known; other radios: **Set up sticks** asks for one stick after the other and remembers it |
| **Gamepad** | the left stick commands climb, button A hands over |
| **Keyboard** | W S height, A D turn, arrows tilt, **R** restart, **F** full screen |

The same rules as with the vJoy bridge: the AI steers at most 30 %, a stick you move is yours at once.

- **AI pilot:** *rules, practised* finds the gate and flies at it; *trained network* learned flying from scratch and sees only a 64 × 48 picture of the gate colour ([how](34-ai-pilot.md#the-network-for-the-built-in-simulator)). It needs the internet once (onnxruntime-web).
- **Courses:** four in a row, slalom, up and down, oval, race track with height changes, and **Unknown course**: ten gates, thrown differently every time, so nothing can be learned by heart. **Angle** or **Acro**, two craft: the Velox and the Meteor75, both with thrust, motor lag and battery sag [measured in their own flights](34-ai-pilot.md#the-flight-model).
- **Acro:** a stick is a turn rate and nothing levels by itself. The rules pilot turns to the tilt it wants (up to 28°) and stops there; the network has an own version that learned with turn rates. Keyboard: the arrows turn slower than in Angle, because there is no stick to feel.
- **After a crash** you start behind the last gate you passed; the lap clock goes on.
- **The room:** a whoop 2 m in front of a shelf, with a **draught** and a trim error that carry it away, a noisy camera picture 166 ms late and screen texts, for [Hold position](#hold-position).
- **AI delay** (66 to 200 ms): the AI's sticks arrive later, as with a game in another window. From 66 ms on it takes the network that learned this ([why](34-ai-pilot.md#plan-the-network-flies-liftoff-cleanly)).
- **Lap times** for you and for the AI, best clean run per course and craft. The **ghost** flies that run next to you: race the AI's best lap, or your own.
- **Trouble:** wind (4 m/s with gusts), a picture that breaks off for 0.3 to 1 s, a noisy **analog picture**, or all of it.
- **AI is told:** *everything* (place, height, speed), or *like the whoop*: only sticks, volts, and its attitude once a second. Then it works out its own place from the gates in the picture ([how](34-ai-pilot.md#own-place-from-the-picture)). The displays keep showing the truth.
- **Harder for the AI:** pink or blue gates, evening light, overcast, more speed under *Fine tuning*.

The AI gets only the picture and the telemetry, not the gate positions. (The [pipe tracks](#racegow-tracks) are the exception.) Its sticks stay in the page: nothing goes to vJoy or a radio, and *Steer for real* is switched off again when you leave the game. The flight model has thrust, motor lag and battery from the real quads ([how](34-ai-pilot.md#the-flight-model)), props that grip less the faster they move along their axis, drag, gravity and contact with gates and ground. No propwash, so it is for practice and for testing the AI, not for tuning the quad.

**Battery:** the pack empties while you fly and sags when you push (key **Battery** below the picture, volts per cell next to the speed). **Restart** puts in a fresh one. **Three laps in a row** is the best sum of three clean laps on the round courses, the way [RaceGOW](https://racegow.kwayzu.com/) scores.

**Tested** ([`site-tools/game_test.py`](../site-tools/game_test.py), on every push): with a stand-in for the Pocket (taking off, stick directions, handing over, taking back) and the AI on all five courses without touching a gate; also with the whoop, blue and pink gates, evening and overcast light, and at 25 km/h.

### The cube

![The network flies through the cube](images/ground-station-cube.png)

The tube cube of [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha) in its real size, in a room, for the Meteor75: 61 cm between the pipe centres, lower bars 57 cm above the floor. These two numbers are his; the thickness of pipes (22 mm) and joints (6 cm) is estimated.

| Course | Route |
|---|---|
| **Cube: spin** | in at the front, out at the right side, around the corner and in again, always turning right. AI: 1.61 to 1.67 s a lap |
| **Cube: weave** | in and out through all four sides, with a loop to the left between them. AI: 3.5 s |
| **Cube: clover** | straight through, a loop to the right, crosswise through, eight sides a lap. AI: 7.8 s |

Open it directly: [cube](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=cube-spin).

- **Route** shows the line as light blue dots; the AI does not see them. Which sides he flies, and how fast, is not known yet, so the routes are our own.
- **To beat:** type in a lap time, the page shows how far you and the AI are from it. Times count in hundredths here.
- **The AI** has its own network and always flies Angle here. It gets full sticks instead of 30 %, because the turns need it; this exists only in this simulator. Your stick still takes over at once.
- Touching a pipe slowly bounces you off and the lap does not count; fast is a crash and you start again from the floor.

### RaceGOW tracks

![The line pilot on track 2: pink pipes in a room, light blue dots show the way](images/ground-station-racegow.png)

[RaceGOW](https://racegow.kwayzu.com/) is whoop racing at home: everybody builds the same track from 3/4 inch pipe in the living room, the best three laps in a row count. Three tracks of season 6 stand in the simulator, in a room, for the Meteor75:

![The three tracks in 3D with the line through them, coloured by speed](images/racegow-tracks.png)

| Course | Layout by | Openings a lap | AI, openings of 76 cm | AI, 61 cm |
|---|---|---|---|---|
| **RaceGOW 6, track 1** | RaceGOW | 12 | 7.6 s | 6.8 s |
| **RaceGOW 6, track 2** | Sabj, sponsored by BetaFPV | 14 | 8.7 s | 7.7 s |
| **RaceGOW 6, track 7** | AyyyKayyy, sponsored by weBLEEDfpv | 22 | 20.0 s | 16.9 s |

Fly them: [track 1](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-1), [track 2](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-2), [track 7](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-7) (add `&watch` to only watch).

- **The way:** the next opening has a light blue frame, the dots lead there (**route** switches them off). An opening counts only in order and from the right side. Some "openings" are places in the air, for example around a pole.
- **Opening:** size of one section, from pipe to pipe: 61 cm is the smallest RaceGOW allows, 76 cm is made of 28 inch pipes. Smaller is a shorter lap, but tighter.
- **The AI here is another one:** it does **not** look at the picture. It knows the track and its own place to the centimetre, which only a simulator can tell, and follows a line. The small picture in the AI panel shows this map from where the quad is. The line is worked out in the page: as few and as wide bends as possible, about 23 cm from the middle of the quad to every pipe. It is a ghost to race and the teacher for a network that flies by camera ([planned](26-roadmap.md)).
- **Tested:** nine times three minutes (three tracks, three sizes), 159 laps, no contact with a pipe.

**A track of your own, or the next one of the season:** **Open a track file** below the lap times takes the JSON export of the [RaceGOW track visualizer](https://racegow.geddyv.lt/) and of the editor [TinyLaps](https://tinylaps.kwayzu.com/). The page reads pipes, openings and flight path, works out the line, and the AI flies it. The file stays in this browser. The TinyLaps reader follows a description of the format; if a file does not open, please [send it](https://github.com/subraumkontinuum/fpv-5inch-build/issues).

*Layouts belong to their designers. Track 1 and 2 come from GeddyV's visualizer (found through [DanLeonti's VelociDrone version](https://github.com/DanLeonti/velocidrone-racegow6-track2)), track 7 from the copy in [WebFPVSimulator](https://github.com/Mathew-Harvey/WebFPVSimulator). Only positions were taken, no code.*

### The AI practises

![Practising: lap time over the tries](images/ground-station-practise.png)

Before each try the AI changes a few of its own values a little: speed, how hard it corrects, how early it turns to the next gate. It keeps them only when the lap was faster **and** clean, **twice in a row**; when a direction works again, the next step is bigger. Touching a gate, missing one or losing the way ends the try.

- **Curve:** best lap over all tries. Grey dots are slower tries, ticks at the bottom failed ones.
- **As fast as possible** runs faster than real time if the machine can. Untick it to watch.
- The values are kept in this browser, for each course, craft and flight mode, and the rules pilot uses them from then on. **Forget all of it** goes back to the start.
- They stay in this simulator: in Liftoff and on a real quad the AI flies with the normal values.

## FPV video on the same page

**Camera** in the top bar shows the Skydroid picture (USB OTG, a normal USB camera, UVC), **Game window** a simulator; the flight line lies over it. Another camera: key **Camera** on the right display; the browser asks once for permission and remembers it. **Bigger** uses the whole page width, for a spotter. Close other apps using the receiver first (e.g. `fpv_view.py`, the camera app).

## Sticks and switches

With USB-VCP = LUA the display **Sticks** shows what the radio does, live (5 times a second, from the manoeuvre script's `K` line):

- two gimbals (mode 2): left yaw and throttle (throttle also in % of the stick travel), right roll and pitch
- **SA** safe/ARMED, **SB** off/record/manoeuvre, **SC** turtle/beeper, **SD** rescue
- the **taming dial** in % (GV1)

Handy to check sticks, trims and switches without the quad, and to see later what the pilot did. With Telemetry Mirror it stays empty: the mirror carries only telemetry, not the sticks.

## Manoeuvres from the page

With USB-VCP = LUA the display **Manoeuvres** starts, stops and records the [scripted manoeuvres](31-scripted-manoeuvres.md#start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.

## Liftoff simulator

The page also works with **Liftoff**: the game picture in the video panel, the sim's telemetry on all displays. Good for trying the flight line, the prediction and the manoeuvres without a quad.

**Quick setup (Windows):** double-click [`tools/Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1). It installs the Python packages (pyserial, pygame, pyvjoy), finds Liftoff in the Steam libraries and its settings folder, writes the telemetry file, checks the vJoy driver (offers its download page), and writes **Start Liftoff AI.bat** plus a desktop shortcut **Liftoff AI**: that starts Liftoff, the tool (`--liftoff`, with `--vjoy` when vJoy is there) and opens the page. No admin rights needed.

**Fastest settings:** VSync off and the game in a 1080p window. The [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot/pull/67) project got even telemetry (100/s) and about 20 ms from stick to game this way.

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

**What to try:** fly straight, then turn: the **"2 s prediction off by … m"** line on the display **Path** says how far the prediction lands from where the quad really was 2 s later. That is the number to tune the model with.

**Good to know:**
- Liftoff is flown in Acro, so the prediction uses the attitude only (no stick-to-tilt rule).
- The radio is a joystick for the sim then, so the radio script's stick line is not available; the sticks on the page come from Liftoff.
- The field order and units come from community write-ups, not from an official spec. The quaternion order (X,Y,Z,W or W,X,Y,Z) is detected automatically from the first second on the ground. If something looks mirrored or scaled, open an issue.
- Telemetry only flows for the drone Liftoff is simulating, not in replays or when spectating.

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
| [`tools/rtmp_server.py`](../tools/rtmp_server.py), [`tools/detect.py`](../tools/detect.py) | [DJI stream and object detection](40-object-detection.md#files) |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page: change layout or colours here without touching the Python |
| [`tools/manifest.webmanifest`](../tools/manifest.webmanifest), [`tools/sw.js`](../tools/sw.js), `tools/gs-icon-*.png` | install as an app and start offline (served by `live_telemetry.py` and the docs website) |
| [`tools/fpv_view.py`](../tools/fpv_view.py) | FPV picture alone in an OpenCV window (snapshots) |

Related: [video chain](17-video.md), [telemetry alarms on the radio](15-radio.md#step-6-telemetry-alarms-and-callouts), [scripted manoeuvres](31-scripted-manoeuvres.md).

---

<sub>← [Firmware update to Betaflight 2026.12](21-firmware-update.md) · [Overview](../README.md#how-this-repo-is-organised) · [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) →</sub>
