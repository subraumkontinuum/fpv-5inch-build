# AI control: from copilot to a whoop that races by itself

The AI steers the quad itself, in the page's built-in simulator, in Liftoff (virtual joystick) or on the real quad (through the radio). There are four kinds of it:

| AI | How it works | Where |
|---|---|---|
| **Copilot** (rules) | finds a gate, a colour or a marked object in the picture and flies at it; [practises](30-ground-station.md#the-ai-practises) in the simulator | everywhere |
| **Hold position** (rules) | keeps the quad in place from the picture alone ([how](#hold-position-on-the-whoop)) | simulator; real quad after three tests |
| **Trained network** | learned to fly from a teacher, sees only the gate colour ([how](#the-network-for-the-built-in-simulator)) | simulators only |
| **LLM agent** | gives orders (follow this, fly that manoeuvre, stop), never touches the sticks ([how](#stage-6-an-llm-on-top)) | through the page |

![Flight paths of the trained network on the five courses and what it sees](images/ai-network-flights.png)

**Goal:** the Meteor75 flies laps through gates on its own, the pilot can take over at any moment. The inspiration is **[Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha)**, an AI whoop that races a human. Its network sees only a **64 × 48 gate mask** and the number of the next gate, was trained by reinforcement learning in its own simulator and reacts within a few milliseconds.

| Stage | What | Status |
|---|---|---|
| 1 | **Copilot, dry run:** colour marker, gate corners or a marked object (an RC car) followed in the FPV video, steering shown | done ([ground station](30-ground-station.md#ai-control)) |
| 2 | **Liftoff:** the copilot steers for real, through a virtual joystick | running on Windows (bridge, telemetry, picture); first AI flights in Liftoff on 2026-12-29: it takes the gates, but not cleanly yet ([test plan](#test-plan-in-a-simulator)) |
| 3 | **Real quad:** steering through the Pocket: `A` lines to `mnvr.lua`, added through the same L15 gate as the manoeuvres, ≈ 15 Hz | built and tested in the Lua harness; the Pocket talks to the page since 2026-12-29, first test with props off next ([plan](26-roadmap.md#2-ai-on-the-meteor75)) |
| 4 | Faster link: own ELRS TX module on the PC, Pocket as safety switch | later |
| 5 | **Trained network** on gate masks | a first one flies all five courses of the built-in simulator; longer training on the homelab next |
| 6 | **LLM on top:** missions by voice or chat, targets picked from the picture, a talking copilot, flight analysis | control API and MCP server built ([below](#stage-6-an-llm-on-top)) |

## Safety rules (all stages)

- The copilot only **adds** to the pilot's sticks, at most **30 %**, and only while **SB is down**.
- **Throttle is the pilot's** on a real quad (stages 1–3). In the **simulator** the AI may fly the throttle too (tick box, vJoy bridge only); moving the throttle stick or SB up takes it back. The policy can learn throttle (`--axes 4`); on a real quad only for stage 4+.
- Silence for 0.3 s = no steering. An axis the pilot moves more than 25 % is the pilot's alone until it is back in the middle for 0.5 s.
- Indoors with the 28 g whoop first; never with the 5" quads.

## Stage 2: Liftoff with the vJoy bridge

```
Pocket (USB joystick) ──► live_telemetry.py --vjoy ──► vJoy (virtual joystick) ──► Liftoff
                                    ▲                                               │
       AI copilot in the page ──────┘ POST /ai           game window as video ◄────┘
```

Shortcut: [`Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1) in `tools/` does steps 2 and the Liftoff telemetry file, checks for vJoy and writes a start script with a desktop shortcut. Then only steps 1, 3, 5 and 6 are left. No shortcut on the desktop? `Liftoff AI.bat` in the same folder starts the same things.

1. **vJoy** driver for Windows (e.g. from github.com/BrunnerInnovation/vJoy), then *Configure vJoy*: device 1, 8 axes, 32 buttons.
2. `pip install pygame pyvjoy`
3. Mapping check: `python tools/live_telemetry.py --vjoy-show`. It picks the radio among other game controllers (a wheel's gear shifter, a gamepad); if it takes the wrong one or keeps waiting, it lists the joysticks it sees: name the radio with `--vjoy-input Pocket` (part of its name). Move each stick: by default CH1–CH4 are axes 0–3 and SB (CH6) is axis 5. Different? `--vjoy-map "rud=3,ele=1,sb=5"`. Forward on the right stick should make the pitch axis go **plus**, else add `--vjoy-invert ele`.
4. `python tools/live_telemetry.py --liftoff --vjoy` and open http://localhost:8080.
5. Liftoff: controller **vJoy Device**, calibrate and assign the axes like the Pocket before. The bridge must be running while you calibrate (vJoy only moves when it writes). Liftoff says *0 of 4 stick axes detected*? Look at the tool's window for a vJoy message, and try `python tools/live_telemetry.py --vjoy-test`: it moves the vJoy axes by themselves, without the radio, which Liftoff and *vJoy Monitor* must see.
6. Page: **Game window** → Liftoff, **Find gate**, **Start**, tick **Steer for real** (and **Throttle too**), **SB down**. The list in the panel shows what is still missing ([how](30-ground-station.md#ai-control)).

Tested here without Windows: mixing logic and the hardware loop with stand-ins for the Pocket and vJoy ([`site-tools/ai_bridge_test.py`](../site-tools/ai_bridge_test.py)): SB up, stale data, the 30 % cap, the pilot override and pass-through of throttle and buttons.

### First AI flight in Liftoff (2026-12-29)

The whole chain runs: game picture, gate found, vJoy, Liftoff. The AI flies through gates, but not as cleanly as in the built-in simulator. What was in the way:

| Seen | Cause | Fix |
|---|---|---|
| The tool says **READY**, the Pocket moves in `joy.cpl`, *vJoy Device* does not | `pyvjoy` brings its own `vJoyInterface.dll` 2.1.8, the driver was 2.2.2. The device opens and every write is reported as good, but nothing arrives | since then the bridge loads the DLL of the installed driver and warns when the versions do not fit. By hand: close the tool, copy `C:\Program Files\vJoy\x64\vJoyInterface.dll` over the one in `site-packages\pyvjoy\utils\x64` |
| *the radio is gone from USB* | the Pocket was off USB for a moment; its Windows driver (`HidUsb`) was fine | plug in again, **USB Joystick (HID)** |
| The quad stays tilted, *Angle mode* is orange | Liftoff was in ACRO. Angle is called **LEVEL** there | key **A** in the Liftoff window, or a switch (not SB); the picture shows LEVEL top left |
| *Drone disarmed. Move THROTTLE down to arm* | Liftoff's own arming. The red ARMED in the page does not know about it | click into the Liftoff window, SB up, throttle a little up and all the way down |
| Target and tick boxes are empty again | the page was reloaded | **Find gate**, **Start**, tick the boxes again |

Check the versions in PowerShell; `True 0x222 0x222` is good, `False 0x218 0x222` was the fault:

```powershell
python -c "import ctypes as c,pyvjoy._sdk as s;a=c.c_ushort();b=c.c_ushort();print(bool(s._vj.DriverMatch(c.byref(a),c.byref(b))),hex(a.value),hex(b.value))"
```

(This shows the DLL of `pyvjoy` itself, not the one the bridge picks.)

### Plan: the network flies Liftoff cleanly

**What can make it fly worse than in the browser.** Measured on 2026-12-30: the network of the built-in simulator on all five courses in the training world, one thing changed at a time.

| Changed | Flights lost |
|---|---|
| nothing | 0 % |
| gates 3 m / 4 m instead of 2.2 m / 2.9 m (our Liftoff tracks) | 0 % |
| picture 2.3:1 instead of 16:9 | 3 % |
| camera tilt 10° or 30° instead of 20° | 0 % |
| FOV 100° instead of 120° | 3 % |
| hover throttle 12 % or 28 % instead of 18 % | 0 % |
| tilt per stick 40° or 70° instead of 55° | 0 % |
| picture 66 ms late | 0 % |
| **sticks 99 ms late** | **20 to 36 %** |
| **sticks 132 ms late** | **100 %** |

Gate size and picture shape, the guess of the night before, hardly matter. Only late **sticks** bring it down: the time from the decision until the quad moves. Whether Liftoff is that late is not known yet; since 2026-12-30 the tool measures it in flight.

**What helps: fly where the quad is, not where the picture shows it.** The idea came from [Subtick Labs](https://subticklabs.tech/), finalists of the AI Grand Prix, whose motto is flight between the frames. The network `policy-late.onnx` learned with pictures 0 to 100 ms old and sticks 0 to 130 ms late, different in every flight. It gets its last six stick commands as well, so it can work out what is still on its way. Its teacher flies those commands ahead in the simulator before it decides. Trained on two CPU cores in 21 minutes, starting from the old network.

| Sticks late / picture late | Old network | New network |
|---|---|---|
| 66 / 66 ms | 0 % lost | 0 % |
| 99 / 0 ms | 36 % | 0 % |
| 99 / 66 ms | 24 % | 0 % |
| 132 ms and more | 100 % | 32 to 84 %: still not good enough |

In the page it flies slalom, hills, oval and race with 133 ms in all without touching a gate, about as fast as the old one. The page takes it by itself for Liftoff; in the built-in simulator set **AI delay** to try it. For sticks later than 100 ms the next network should be told the measured delay instead of guessing it.

**Measured in Liftoff from now on:** *Fine tuning* → **quad follows the sticks after … ms** (also in the black window; needs some yaw), and gates taken, touched and missed plus lap times below the picture.

**Stages.** Each one ends with a number, and the next one starts only when it is reached.

| Stage | What | Who | Done when |
|---|---|---|---|
| **0 Delay** | network for late sticks and pictures; delay measured in flight; gates in Liftoff counted by position (`tools/gate_counter.py`); flight clip as proof | done 2026-12-30 | flies all five courses with 133 ms delay |
| **1 In the game** | 5 runs per track, first with *Fly through gates* and the [gate memory](#gate-memory) (gate size 4 m), then with the network. The page and the black window count gates, touches and lap times and show the delay; a flight clip shows the rest | pilot, 15 min | at least 95 % of the gates, no crash: then stage 5 |
| **2 Measure** | `Record Liftoff.bat`, twice: one to build with, one to check with | pilot, 10 min | both recordings say GOOD |
| **3 Twin and training** | thrust, drag, tilt per stick, motor lag and delay fitted to the first recording, the sticks of the second one replayed in it. Then one night on the homelab with this quad. Only if the twin is not close enough: a small network learns what is left over (as in [Swift](https://www.nature.com/articles/s41586-023-06419-4)) | code, one night | twin at most 0.3 m off after 1 s; number of stage 1 |
| **4 Teacher in the game** | the network flies by picture; a teacher that knows position and gates writes down what the sticks should be; the network learns from that and flies again (teacher and student, [Zurich 2024](https://arxiv.org/abs/2403.12203)) | 2 to 3 rounds of 30 min | number of stage 1 |
| **5 Faster** | simulator only: more than 30 % stick, then Acro | nights | faster than the pilot's best clean lap |
| **6 Whoop** | the network steers roll, pitch and yaw at 15 %, throttle stays with the pilot ([safety](#safety-rules-all-stages)); props off first. The position comes from the gate itself: four corners and the known opening give distance and angle, the way teams of the AI Grand Prix do it ([example](https://github.com/jhk-a1/ai-grand-prix-work-2)) | room | three clean passes, every takeover works |

**The recording (stage 2):** close *Liftoff AI*, double-click `tools/Record Liftoff.bat`, load a track in LEVEL (key A) and take off. A voice (English or German, whichever Windows has) says what to fly, counts along and repeats an exercise after a reset or when the quad was in ACRO: 20 s hover, 5 throttle steps, 5 full pushes each of pitch and roll, 3 of yaw, 3 fast runs with a roll-out. The AI is off. At the end it checks the recording and packs it as `liftoff-recording-<date>.zip`: every telemetry packet with the sticks sent at that moment, because the normal log has only 5 rows per second. Tested with a simulated Liftoff and pilot ([`site-tools/record_liftoff_test.py`](../site-tools/record_liftoff_test.py)), not in the game yet.

**The homelab for stage 3:** container `whoop-ai` with a GPU ([setup](#training-on-the-homelab)). Strata uses both GPUs, so it pauses for that night, and with it Hermes and Open WebUI. How fast the RTX 2000 Ada trains is not measured yet; the first five minutes show it.

## Manoeuvres, macros and the copilot in Liftoff

- **Copilot:** page → `live_telemetry.py` → vJoy, added to the Pocket's sticks (roll, pitch, yaw; throttle stays yours). Fly the sim quad in **Angle** mode (Liftoff calls it **LEVEL**, key A): the copilot gives tilt commands; in Acro the same stick is a rotation rate and the quad keeps rolling.
- **AI throttle (simulator only):** tick **AI throttle too (simulator)** next to *steer for real*. The AI then flies the throttle as well: it holds the height it had when it took over, moves that height with the target (target above the middle of the picture: climb) and learns the hover throttle; a policy trained with `--axes 4` gives the throttle itself. Take it back by **moving the throttle stick** (it stays yours until SB goes up) or **flipping SB up**. It only goes to the vJoy bridge, never to the radio: on a real quad the throttle stays the pilot's (stage 4 at the earliest).
- **Manoeuvres and macros** run in `mnvr.lua` on the radio and reach Liftoff through the USB joystick and the bridge. With the Pocket as joystick the PC cannot reach the script, so start them **on the radio** (manoeuvre screen, SB down); the page's Start button says so.
- **Macro replay** adds the recorded sticks after the radio's inputs, so the recording takes the stick travel of the taming dial (GV2) into account: what you flew is what replays (fixed 2026-12-28; before, roll and pitch replayed 1/GV2 times stronger, e.g. 1.7× at 60 % travel). Throttle is never replayed: hold it as during the recording.

## Delays in the chain

**Measured on the real chain (2026-12-29):** camera to browser **59 ms** (median; 47 to 78 ms, screen lag included). That lies inside the 33 to 133 ms the small whoop simulator trains with.

| Step | How often | Delay |
|---|---|---|
| Game picture → page (window capture) | game frame rate (60/s) | ≈ 1 frame |
| AI looks at the picture | on every new video frame, up to ≈ 30/s; 15/s when the page is hidden behind the game | ≈ 1 frame + ≈ 3 to 5 ms of work |
| AI → `live_telemetry.py` → vJoy | each result over one open connection; the bridge writes vJoy 250 times a second | < 5 ms |
| Liftoff telemetry → page | **fast lane** `/stream`: every new value, up to 60/s (was 5/s); attitude, sticks, flight line over the video and the HUD follow it | ≈ 1 screen frame |
| Cards, charts, map, recording | 5/s | (on purpose: steady charts and recordings) |

The page shows both rates in the AI panel under *Fine tuning* (*looks/s* and *telemetry …/s*). Checked in [`site-tools/api_test.py`](../site-tools/api_test.py) with 100 packets a second: 59 values/s in the page, the copilot at the video's frame rate.

## Test plan in a simulator

Before anything flies for real, each stage is tested in a simulator with gates. The picture comes from the game window (button **Game window**), the copilot steers through the vJoy bridge.

**Which simulator**

| Simulator | Why | Link to the ground station |
|---|---|---|
| **Built-in** (button **Play**) | nothing to install, five courses, lap times of you and the AI, ghost ([how](30-ground-station.md#built-in-simulator)) | everything inside the page |
| **Liftoff** (5") | already set up; race tracks with gates, track editor | telemetry over UDP (`--liftoff`), window capture, vJoy |
| **Liftoff: Micro Drones** | indoor rooms and a whoop like the Meteor75, track editor | window capture, vJoy; UDP telemetry not checked yet |
| **VelociDrone** | many gate tracks; the simulator of the tAInyPilot videos | window capture, vJoy |

**Tracks for the AI, ready made:** double-click `tools/Install Liftoff tracks.bat`, restart Liftoff, then *Single Player → Free Flight → The Drawing Board*. That map is flat and blue, the gates are orange squares with a 3 × 3 m opening: nothing else in the picture has the gate colour.

| Track | Layout |
|---|---|
| *ai-straight* | 4 gates in a line, 12 m apart |
| *ai-slalom* | 5 gates, 2 m left and right of the line |
| *ai-oval* | 6 gates in a circle of 34 m, always turning right |

They are written by [`site-tools/liftoff_tracks.py`](../site-tools/liftoff_tracks.py) (sizes and layouts are a few numbers there) and were flown in the closed-loop bench with these dimensions: no gate missed or touched. The file format comes from [liftoff-autolobby](https://github.com/barhoomi/liftoff-autolobby) and [haltere](https://github.com/skulitom/haltere). For an own track: square gates in **one strong colour** that is nowhere else in the picture.

**Game settings.** Windowed or borderless (fullscreen often captures black), the window not minimised, camera angle and FOV of the sim quad written into the page profile (**camera tilt**, **FOV**), angle mode on the sim quad, as on the copilot's real quads.

**Tests, in this order.** Each one with **Record** on in the page, so the session can be replayed and compared.

| # | Test | How | Passed when |
|---|---|---|---|
| T1 | Picture | **Game window** → Liftoff, flight line and HUD over the game | picture at ≥ 30 fps, horizon line sits on the game horizon |
| T2 | Seeing | **Fly through gates**, **Find gate**, steering **off**, fly *ai-straight* by hand | brackets sit on the gate in ≥ 90 % of the time it is in view, nothing else magenta in the small picture |
| T3 | Bridge | `--vjoy-show`, then Liftoff on vJoy, fly a lap by hand through the bridge | sticks feel the same as without the bridge, SB passes through |
| T4 | Steering along (without *Throttle too*) | Steering **on**, max 15 %, SB down, slow straight passes | copilot corrects towards the gate centre; any stick of yours takes over at once; SB up = off |
| T5 | All sticks | **Throttle too**, 12 km/h, max 30 %, *ai-straight*, then *ai-slalom* | more gates per lap than by hand at the same throttle, no pulls into the floor or walls |
| T6 | Trained network | mode **Trained network flies through gates**, steering off first, then on with **Throttle too** | steering in the bars matches the way to the next gate; then gates passed without touching one |
| T7 | LLM | Hermes with the MCP server: "follow the orange gate", "stop" | mode and target change within a second; it never gets steering for real |

When T4 and T5 pass in Liftoff: the same with the Meteor75 indoors (stage 3), steering at 15 % first, one gate, nothing breakable around.

## Stage 3: the real quad through the radio

With the radio on USB (USB-VCP = LUA) and **steer for real** ticked, the page (Web Serial) or `live_telemetry.py` (`POST /ai`) sends `A,<roll>,<pitch>,<yaw>` lines (% stick) about 15 times a second. [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) writes them into GV4–GV6 like a manoeuvre, so the model's mixes add them through the same gate L15: **SB down, sticks centred**. On the radio: at most 30 %, nothing with SB up, zero after 0.3 s without a line, a running manoeuvre has priority, the screen shows AI COPILOT. Tested in the Lua harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua), part 10).

### Hold position on the whoop

The first thing the AI should do on the real Meteor75: hover in one place while the pilot has only the throttle. Built on 2026-12-30, script `gs-hold` in [`live_telemetry.html`](../tools/live_telemetry.html). The idea to compare every picture with a remembered one, and to fly ahead the commands that are still on their way, comes from [groundbrain](https://github.com/starman-tech/groundbrain); the code is written from scratch.

- **Seeing:** the remembered picture is laid over the new one until about 1300 spots fit: right, up, closer, roll and pitch. Spots that do not fit (somebody walks by) count less, screen texts are left out: they never move and would look like perfect hovering.
- **Deciding:** place, speed and the steady push (trim error, draught) are estimated, everything the quad was told but the picture does not show yet is flown ahead, then comes the tilt.
- **Delay:** measured in flight, from the roll sent to the roll seen. The *picture delay* setting is only the start value.

| Test in the simulator, 60 s, 2 m from the shelf | At most away | Mostly |
|---|---|---|
| without the AI | 1 m after a few seconds, then the wall | |
| light draught, picture and sticks 166 ms late | 39 cm | 16 cm |
| 200 ms late, three different runs | 32 cm | 15 cm |
| 100 ms late | 15 cm | 7 cm |
| strong draught | pushed out after 37 s, let go | 27 cm |
| handed over at 1.1 to 1.6 m/s, 20 random starts, room to stop | 39 cm | |

**Hand over slowly, or with 3 m of free space.** It may lean 6° at most, so it brakes gently: from 2.3 m/s it needs about 2.5 m to stop. In the simulator it slid into the wall when there was less room than that. Between furniture stop the whoop yourself first, then flip SB.

With a wrong distance (1 to 4 m instead of 2 m), 80 ms of unknown delay, very strong noise or 15 % light it still held in a second, separate room model ([test](../site-tools/hold_test.py)). A camera picture that swung by 42 cm was measured as 40 cm. **Not flown on the real quad yet.** Expect less there: analog dropouts, propwash and a lens that no model fits exactly. groundbrain held 20 s or more in 30 of 69 attempts.

**Three tests before the first real flight**

| | Do | Passed when |
|---|---|---|
| 1 Watch | Skydroid picture, **Hold position**, **Start**, *Steer for real* off. Fly or carry the whoop 30 cm to each side, forward, back | arrow against the movement 10 times out of 10, centimetres about right |
| 2 Props off | *Steer for real*, SB to the AI, Receiver tab open. Then one by one: move a stick, SB back, cover the camera, pull the Skydroid | roll and pitch in the middle again at once (camera: within a second) |
| 3 Hover | Angle mode, 1.5 to 2 m in front of a shelf, hand on SB. Hand over **while it hovers, not while it moves**, for 5 s, then 20 s | five times 20 s |

### Gate memory

The rules pilot used to know only the gate it saw: out of the picture meant stop and look around. Since 2026-12-30 the page **remembers where the gates stand** (script `gs-memory` in [`live_telemetry.html`](../tools/live_telemetry.html), tick box *remember the gates*).

- **Distance** comes from the known size of the gate, direction and turn from its two upright edges. Every new look sharpens the place; along the line of sight it stays vague longer than across it.
- **Flying:** along the axis of the gate through its middle, the nose already towards the next one, slower before a sharp turn and while it is still beside the line. A gate it knows can be out of the picture, hidden or late.
- **Wind:** what the tilt does not explain is taken as a steady push, and it leans against it.
- **Which gate is next:** judged from the last gate and the way through it: near, ahead, and turned so that it can be flown. After one lap it knows the order.
- **Mistakes are dropped:** where a remembered gate should be in the picture but no gate colour is, it is forgotten. A clearly bigger gate in the picture always wins over the memory.
- **Size:** in the built-in simulator known. For Liftoff set **gate size** (our tracks: 4 m, the outer edge). If it is wrong the page notices while flying: five metres closer has to look like five metres closer.

**With and without memory,** 12 courses nobody had seen before, ten gates each, 12 km/h, up to 60 s:

| | Without memory | With memory |
|---|---|---|
| nothing in the way | 11 of 12 clean, 37.1 s | **12 of 12**, 33.6 s |
| picture breaks off | 10 of 12, 39.6 s | **12 of 12**, 33.7 s |
| wind | 0 of 12 | **11 of 12**, 36.2 s |
| sticks 133 ms late | 11 of 12, 37.3 s | **12 of 12**, 33.7 s |
| all of it | 0 of 12 | **11 of 12**, 36.1 s |
| together | 32 of 60 | **58 of 60** |

![One of the courses with all of it: lost after three gates without memory, all ten with it](images/ai-gate-memory.png)

"All of it" is wind of 4 m/s with gusts, a picture that breaks off for 0.3 to 1 s, and sticks 133 ms late. The aim was to halve the lost flights; otherwise the memory would have been thrown out again. Clean means every gate in the right order and no frame touched. The courses of this table were not used while building it.

| Also measured, 8 courses each | Without | With memory |
|---|---|---|
| 20 km/h, nothing in the way | 4 clean, 28.0 s | 8 clean, 24.8 s |
| 20 km/h, all of it | 0 | 6 |
| Meteor75, nothing in the way | 7 clean, 41.8 s | 8 clean, 33.6 s |
| Meteor75, all of it | 0 | 4: 4 m/s of wind is close to what it can hold at its allowed tilt |
| Trained network, nothing in the way | 3 clean, 22.2 s | 6 clean, 23.5 s |
| Trained network, all of it | 0 | 2 |

The trained network gets the remembered gates drawn into its small picture. That helps, and it is the fastest of them, but it loses more flights than the rules: **for Liftoff take *Fly through gates* with the memory on.** Check: [`site-tools/memory_test.py`](../site-tools/memory_test.py) (`--compare` makes the table).

**Limit:** it needs the quad's position. Simulators send it, the Meteor75 has none. For that there is the next part.

### Own place from the picture

![One flight from above: where it really flew, where the filter believed it was, and where the sent sticks alone would put it. Right: the noisy picture it gets and the frames it expects in it](images/ai-own-place.png)

The whoop has no GPS and no height sensor, and its attitude arrives about once a second. Since 2026-12-31 the page works out **where the quad is, how fast and how high** from what is left: the sticks that were sent and the gates in the picture (script `gs-place` in [`live_telemetry.html`](../tools/live_telemetry.html), written from scratch; the idea comes from [IO-dronez and autonomous-drone](#similar-projects)).

1. **Fly ahead:** a model of the quad ([measured](#the-flight-model)) flies the sent sticks, from one picture to the next.
2. **Compare:** for every gate it knows, it looks along 40 spots of the frame how far the real edge lies beside the expected one, and pulls its guess there. A gate that is cut off or half covered still helps.
3. **Learn on the way:** how strong the quad is, how it is trimmed, which way the air pushes. New gates join the map by themselves; the [gate memory](#gate-memory) flies by that map.

**Try it:** built-in simulator, *AI is told*: **like the whoop**, and *trouble*: **analog picture**. The small picture *What the AI sees* shows in blue where it expects the frames.

**Clean flights** on courses that were not used while building it, ten gates each, 12 km/h, up to 60 s:

| | Told everything | **Like the whoop** | Like the whoop, and everything it assumes about the quad is wrong |
|---|---|---|---|
| nothing in the way | 11 of 12 | **11 of 12** | 9 of 12 |
| picture breaks off | 11 of 12 | **11 of 12** | 10 of 12 |
| wind | 12 of 12 | **11 of 12** | 11 of 12 |
| sticks 133 ms late | 11 of 12 | **11 of 12** | 10 of 12 |
| all of it | 12 of 12 | **11 of 12** | 9 of 12 |
| together | 57 of 60 | **55 of 60** | 49 of 60 |
| the 60 flights of the gate memory's table | 58 of 60 | **59 of 60** | |
| noisy analog picture | 10 of 12 | **11 of 12** | 11 of 12 |
| analog picture and all of it | 8 of 12 | **10 of 12** | 7 of 12 |

The mark was set before the first flight: at least 48 of 60, otherwise it would have been thrown out again. "Wrong" means another mistake in every flight: thrust up to 15 %, drag 40 %, response 25 %, delay 30 ms, camera 2° of tilt and 4° of field of view. Differences of one or two flights are chance.

- **Without the filter** and without a position the AI does not even take off.
- **How exact:** 2 cm beside the truth at the gate, 5 cm from 3 to 6 m away, 12 cm from 6 to 12 m (half of the time better than that; 95 %: 9, 23 and 52 cm). With wrong assumptions three to four times as much, and then it trusts itself too much: only about half of the errors stay within the ± that the page shows, instead of 9 out of 10.
- **Its map may be off, the gates are hit all the same.** In the picture above the lens was assumed wrong on purpose, so the map got too big, 3 m at the end. The gates are on the same map, so that does not matter.
- **Also flown:** Meteor75 8 of 8, Acro 6 of 6, handed over in flight 6 of 6, three minutes of laps on the oval and the race track, both trained networks. Lap times as with a position (race track 62.9 s, with position 63.4 s). It takes about 3 ms a picture.
- **What goes wrong:** where two parts of a course cross, it sometimes takes the wrong gate next (course 26 of the table, with a position too). Without a plan nobody can know the order.

| Learned while building it | |
|---|---|
| **A gate turned left looks like one turned right.** Beyond about 8 m the picture cannot tell. The first version settled for one side, was wrong half of the time and pulled its own place along: 0 of 8 flights | both sides are laid over the picture until one clearly fits better; until then the gate is flown at straight |
| Telemetry was thrown away when it disagreed too much, which is just when it is needed | the attitude always counts |
| A gate that moves by a few centimetres on the map while the quad flies through it was never "passed" | remembered on which side of the gate the quad was before |
| The first test with a noisy picture was perfect, because the noise never reached the picture | the test now asks the page whether it knows the setting |

**Not on the real quad yet, and not switched on there.** What is different in the room: a lens that bends lines, pipes of 2 cm that are thinner than one pixel from 3 m away, light. The first real gate should therefore be a **flat frame in one strong colour**, 70 cm outside, 53 cm opening, bars of 8.5 cm: the same proportions as here. Then record flights by hand and let the filter watch before it steers ([plan](26-roadmap.md#2-ai-on-the-meteor75)). Check: [`site-tools/place_test.py`](../site-tools/place_test.py) (`--compare` makes the table, `--draw` the picture).

### The gate eye

The colour marker needs gates in a colour that is nowhere else. Real tracks do not have that. [`ai/gate_eye.py`](../ai/gate_eye.py) trains a small network that knows what a gate **looks like**: 256 × 144 picture in, gate frame yes or no for every pixel out. Everything behind it (memory, steering, networks) stays the same.

1. **Drawn pictures:** frames of any colour, size and shape before any background, made up while it trains. Nobody has to collect or label anything.
2. **Pictures of the game that label themselves:** tick **save pictures for training** in the AI panel and fly one of our tracks by hand, 5 minutes are enough. `live_telemetry.py` saves the pictures with the quad's place, in the folder `gate-pictures` beside `Liftoff AI.bat`. Copy it into the repo on the machine with the GPU, then:

   ```bash
   cd ai
   python gate_eye.py label ../gate-pictures/20270102-180000                     # look at check.jpg in that folder afterwards
   python gate_eye.py train --name eye2 --pictures ../gate-pictures/*            # result: runs/eye/eye2/gate-eye.onnx
   ```

   `label` knows where the gates stand (`liftoff_gates.json`) and finds camera angle, FOV and picture delay by itself, by trying until the frames in the pictures lie on the known gates. In the test it was told 22° and 120° and found 26.9° and 112° (right: 27° and 112°).
3. **The game's own gates:** build a track with them in Liftoff's editor and fly it. `gate_eye.py items FILE.track` lists what stands in it, `label … --track FILE.track --item NAME --opening 2.5 --outside 3` uses it.

**The first network** ([`gate-eye.onnx`](../ai/models), 2026-12-30) comes with the page: tick **find gates of any colour**. It learned for an hour on two CPU cores, from drawn pictures alone, and has never seen a game:

![Top: drawn pictures it learns from. Bottom: a game it has never seen. Magenta is what it takes for a gate](images/ai-gate-eye.png)

| Test | Result |
|---|---|
| Stand-in for Liftoff, **grey** gates, straight and slalom | all 8 gates flown, none touched; by colour none |
| Built-in simulator, 8 unknown courses, with the gate memory | 7 clean, 79 of 80 gates |
| the same with wind, broken picture and late sticks | 3 clean, 58 of 80 gates (by colour 11 of 12) |
| Time for one picture | 18 ms, the colour takes 3 to 5 |

Not tried on pictures of the real Liftoff yet; that is what the recording is for. Until then the orange gates of our tracks and the colour are the safer choice. Check: [`site-tools/gate_eye_test.py`](../site-tools/gate_eye_test.py). On the homelab: `./homelab.sh --eye`.

### The flight model

A network can only be as good as the world it learned in. [AilotFPV](https://www.ailotfpv.com/) builds its simulator from measurements of real flights: thrust at speed, motors spinning up, battery sag under load, motor torque. Its AI flew the first track of RaceGOW 6 on a real drone, three laps in 8.94 s; the fastest pilot on the list that day had 10.67 s. Up to 2026-12-30 the whoop here was built from maker figures and guesses. Now both quads come from their own blackbox logs ([`tools/flight_model.py`](../tools/flight_model.py), about 15 minutes of whoop flights and 9 of the Velox).

| | Meteor75 before | **Meteor75 measured** | Velox before | **Velox measured** |
|---|---|---|---|---|
| Hover throttle | 35 % (guess) | **20 %** | 18 % | **18 %** |
| Full throttle, thrust to weight | 4.5 (figures) | **≈ 6** (highest in the logs 4.8) | 10 | **≈ 9** (highest in the logs 4.0) |
| Motors speed up / slow down | 35 ms | **40 / 37 ms** | 50 ms | **24 / 16 ms** |
| Sag per cell in a hover | none | **0.08 V** | none | **0.05 V** |
| Sag per cell at four times the weight | none | **0.6 V** | none | **0.4 V** |

- **Check:** the three hardest throttle punches of the whoop, flown again in the model: voltage within 0.06 V (3.12 instead of 3.11 V, 3.26 instead of 3.27 V, 3.18 instead of 3.12 V), thrust 3 to 12 % too high. From 0.7 to 4.3 weights the motor speed and the accelerometer give the same thrust within 6 %. Above about 5 weights (Velox: 4) it is extended, not measured.
- **Thrust at speed:** props moving along their own axis grip less. This comes from the pitch of the props; the few fast climbs of the Velox agree (18 % less at about 3 m/s). For the whoop it is an estimate.
- **Left out:** motor torque (the flight controller holds the nose, the model has turn rates), propwash, drag from measurements (the logs hold no speed).
- **All four networks still fly every course without a touch** with the new model. They had trained with other weights and thrusts in every flight, which paid off here. In training these numbers now vary by up to 80 %, most where nothing was measured.

Best times and practised values start again with this model: they belonged to other quads.

### Similar projects

Looked through for ideas, last on 2026-12-31. No code was taken over. How far each one's technology is, with points and a ranking: [AI drones compared](39-projects-compared.md).

| Project | What it does | What we take from it |
|---|---|---|
| [groundbrain](https://github.com/starman-tech/groundbrain) | a stock Air75 flown by a PC from its analog picture: take-off, hold, landing. 69 starts, 30 holds of 20 s and more | remembered picture, commands flown ahead, gyro zeroed before arming (already here) |
| [vision-autopilot](https://github.com/premshyam/vision-autopilot) | the same on a Meteor75 Pro II; since 2026-12-30 with throttle, holds of 138 and 115 s | 6° limit, watching first, the warning about the [1:4 telemetry ratio](15-radio.md#step-4-expresslrs-and-binding). **Next:** check the motors before a test: one of theirs was slow to start in every fourth arming |
| [autonomous-drone](https://github.com/benjaminrisbey/autonomous-drone) | an Air65 that shall fly RaceGOW tracks from its analog picture; in the simulator so far | **Next:** a filter that takes the place from gate corners and learns thrust, drag and delay in flight; a network that sees the next *two* gates |
| [IO-dronez](https://github.com/harveymoon/IO-dronez) | the same idea, after tAInyPilot: corners, filter, network, 100 stick commands a second | it lands by itself when it loses the gates |
| [Sulimo](https://github.com/AIofSauron/sulimo) | fifth in the AI Grand Prix 2026, everything on board, no learned pilot | how to compare simulator and real flight side by side |
| [Deep Whoop Racing](https://github.com/AAPPHH/tinywhoop_bc_racing) | gate masks like here, trained with 2 billion steps | mark the *next* gate in the mask in another colour than the rest |
| [air75_raptor](https://github.com/Bhakti-A/air75_raptor) | a network inside Betaflight on an Air75, position from markers on the wall | markers as a later option; no own firmware here |
| [autonomous-fpv-drone-racing](https://github.com/raghav-rathi/autonomous-fpv-drone-racing) | network and a filter that knows where the next gate is; most crashes came from the wrong gate | the [gate memory](#gate-memory) |
| [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot) | a school project: beats every bot in Liftoff on two tracks, knows the track from its file | VSync off; a teacher that knows the track (stage 4 of the plan). **Idea:** an AI that learns from your own laps in the browser |
| [haltere](https://github.com/skulitom/haltere) | a network wired like a fruit fly's brain flies Liftoff | gate pictures that label themselves from telemetry, for the [gate eye](#the-gate-eye) |
| [Subtick Labs](https://subticklabs.tech/) | finalists of the AI Grand Prix | flight clip, thinking between pictures |
| [AilotFPV](https://www.ailotfpv.com/) | two drone racers, one of them MultiGP world champion 2024; an AI trained in a simulator made from real flight data, flown on real drones | the [measured flight model](#the-flight-model), three laps in a row as the score |
| [RaceGOW](https://racegow.kwayzu.com/) | whoop race at home: 20 pipes, gates of 61 cm and more, best three laps in a row | real courses with public times to compare with: tracks 1, 2 and 7 stand [in the simulator](30-ground-station.md#racegow-tracks) |
| [Setpoint](https://github.com/ayougo-bit/setpoint), [LazyTune](https://github.com/availmedia/LazyTune) | tuning advice from blackbox logs in the browser | to check our [tuning report](31-scripted-manoeuvres.md#tuning-report-from-the-blackbox) against |

## Stage 5: mini simulator and training

Folder [`ai/`](../ai/README.md):

| File | What |
|---|---|
| `whoopsim/dynamics.py` | whoop in Angle mode: stick → tilt (time constant), thrust, drag, yaw rate; Meteor75 values, randomised per flight (mass, thrust, drag, angle limit, response) |
| `whoopsim/gates.py` | square gates and tube cubes; tracks: straight, slalom, oval, figure 8, cube loop, random |
| `whoopsim/camera.py` | renders only the **gate mask, 64 × 48**: fisheye or game lens, random camera tilt and field of view, missing pieces, specks, lost frames |
| `whoopsim/env.py` | Gymnasium environment: input the last 3 masks + previous sticks + next gate; output sticks; 30 per second with 33–133 ms delay; reward = progress + 10 per gate − 10 per crash |
| `train.py` | PPO (stable-baselines3), many simulators in parallel, keeps the best model by gates passed |
| `evaluate.py` | flies every track type, table + picture (flight paths from above, what the network sees) |
| `export_onnx.py` | network → `policy.onnx` for the browser (onnxruntime-web) or any PC |

Checked here: the environment passes Gymnasium's checks, ≈ 500 steps per second per CPU core, a 30,000-step training run, evaluation and ONNX export (ONNX gives the same sticks as the trained model, difference < 1e-7). The simple rule "steer towards the gate pixels" passes some gates on straight tracks and the cube, hardly any on slalom and oval: that is what the network has to beat.

![Baseline: flight paths from above and the gate masks](images/ai-baseline-eval.png)

### The network for the built-in simulator

[`ai/gamesim.py`](../ai/gamesim.py) is the page's built-in simulator once more, for training: same courses, gates, flight model, camera and 30 % limit, but hundreds of quads at the same time on the graphics card. A test compares the two on every push (8 s of flight, at most 5 cm apart). [`ai/learn.py`](../ai/learn.py) trains in two steps:

1. **Copying:** a teacher that knows where every gate is flies along; the network sees only the gate mask and learns to do the same. The network soon flies itself and the teacher corrects it, so it also learns to get out of its own mistakes.
2. **On its own (PPO):** points for progress and gates, minus points for touching something. Now it may become faster than the teacher.

| The network gets | |
|---|---|
| picture | the last three gate masks, 64 × 48 |
| next gate | its number (modulo 8), counted in the page: a gate gets big and is gone = flown through |
| telemetry | pitch, roll, climb, speed ahead and sideways, height |
| its last sticks | |

It gives roll, pitch, throttle and yaw. Half of the training flights are on changed courses (mirrored, stretched, gates moved and turned), with other weights, thrust, delay and camera angle, and in a third of them the gate number is wrong or missing, so a miscount does not throw it off. There are also things of the gate colour that are no gates. The first network had never seen any: on the race track it left the course after gate 5 and flew to the red barn.

**Acro** has its own network (`policy-acro.onnx`): the same input, but its sticks are turn rates and nothing levels by itself. It started with the eyes of the Angle network and copied a teacher that turns to the tilt it wants, 2 million steps in an hour and a quarter on two CPU cores. The first version was faster (oval 24.2 s), but touched gates in the slalom; the one in the page had a calmer teacher at the end: all five courses without touching a gate, oval 28.7 s. On changed courses with crooked starts it loses 1.6 % of the gates, the faster one lost 5 to 6 %. The training now counts such hard flights when it picks the best network.

### The network for the cube

[`ai/cubesim.py`](../ai/cubesim.py) is the [cube](30-ground-station.md#the-cube) for training. The task is different: thin pipes instead of frames, only 23 cm of room on each side of the whoop, and turns so tight that the cube is out of the picture for half of every loop.

- **It sees** the pipes as a mask, 64 × 48 as before. The page and the training simulator draw the same picture; compared pose by pose, more than 90 % of the points match within one point.
- **Pace notes** instead of a gate number, like a rally driver gets them: does the next side lead in or out, how far is there still to turn, what comes after it, how long ago was the last side. The simulator tells it when a side was passed. On the real whoop this has to come from the picture and the gyro: still to build.
- **The teacher** flies a line through the cube, leans into the curve a little early and keeps the nose turned inwards, so the cube comes back into view sooner.
- **Result** after about 2 million steps (an hour on two CPU cores): 26 laps of *spin* in a row in 45 s, *weave* and *clover* clean as well. On hard flights (crooked starts close to a pipe, other weights and delays) it still loses 5 % of the sides.
- **Faster:** the teacher can do *spin* in 1.5 s, trying on its own (PPO) may do better. That is a job for the GPU.
- `./homelab.sh --world cube` trains it, result `runs/cube/policy-cube.onnx`.

### Building the real cube

| Part | What |
|---|---|
| 12 pipes | light PVC or carbon tube, cut so that the pipe centres end up **61 cm** apart (61 cm minus what the joint adds, measure one joint first) |
| 8 joints | printed; Saqoosha offers his for free on the tAInyPilot Discord |
| Stand | lower bars **57 cm** above the floor: four legs, or hung from the ceiling |
| Colour | one strong colour that is nowhere else in the room, pink works well. The network here was trained on coloured pipes and joints, so tape or paint the pipes too |

Then in this order: fly the simulator level by hand, fly the real cube by hand, compare the lap times, tune the simulator until they match, train again, and only then let the AI steer. The way out of trouble stays the same: SB up or any stick.

### Training on the homelab

1. **Container** on `pve` (Proxmox): Ubuntu 24.04, 8 cores, 16 GB RAM, 30 GB disk, e.g. CT 106 `whoop-ai`.
2. **GPU into the container:** copy the NVIDIA lines (`lxc.cgroup2.devices.allow`, `lxc.mount.entry` for `/dev/nvidia*`) from the Strata container's config (`/etc/pve/lxc/103.conf`) into `/etc/pve/lxc/106.conf`, start the container, install the same NVIDIA driver **without kernel module** (`./NVIDIA-Linux-x86_64-<version>.run --no-kernel-module`), check with `nvidia-smi`.
3. **Start** (in `tmux`, so it goes on when you close the window):
   ```bash
   apt install -y git python3-venv tmux
   git clone https://github.com/subraumkontinuum/fpv-5inch-build && cd fpv-5inch-build/ai
   tmux new -s ai ./homelab.sh
   ```
   The script installs what it needs, says which GPU it found and how much memory is free, trains, measures and exports. Every five minutes a line with gates, crashes and speed on all five courses; `*` = best so far, saved at once. Stop with Ctrl+C whenever you like: the same command continues.
4. **Try it:** `runs/game/policy.onnx` is there after the first line already. In the page: **Play**, AI pilot **trained network**, **Load policy.onnx** in the AI panel, key B.
   For Acro: `./homelab.sh --mode acro`, the result is `runs/acro/policy-acro.onnx`.
5. **Keep it:** copy it to `ai/models/policy.onnx` and push. Then the website, the Python tool and the ZIP bring it along and the page loads it by itself.

Strata (CT 103) uses both GPUs. If less than 4 GB are free the script says so: stop Strata while training, or `./homelab.sh --envs 256`. How fast it is on the RTX 2000 Ada is not measured yet; the script shows it.

**The network that comes with the page** was trained on two CPU cores: about 0.9 million steps of copying, half an hour. It flies all five courses in the page without touching a gate, at about 17 km/h. Step 2 (on its own) was only tried for ten minutes there: it stayed clean, but got hardly faster. Whether it clearly beats the teacher is what the homelab run has to show; the 30 % stick limit caps the speed at roughly 20 km/h anyway. If it unlearns something, the script goes back to the best network by itself.

**The whoop network** (`train.py`, the table above) is the second track: small gates, fisheye, for the Meteor75 later. `python train.py --envs 16 --steps 20e6 --device cuda`, `python evaluate.py runs/gates/best.zip`, `python export_onnx.py runs/gates/best.zip`. The page recognises which of the two networks it gets.

**In the page:** AI pilot **trained network**. The page builds the 64 × 48 mask from the gate colour (the small picture in the AI panel shows it), runs the network about 30 times a second (onnxruntime-web, loaded once from the internet) and steers through the same paths and limits as the copilot. The network for the built-in simulator flies with all sticks, so the page lets it steer only in simulators (built-in, Liftoff), never a real quad. *Gates per lap* tells the counter when a lap starts again; the built-in simulator sets it by itself.

## Lessons learned

| What went wrong | Why | What helped |
|---|---|---|
| The network left the race track after gate 5 | the red barn counts as gate colour, and in training everything of that colour was a gate | things of the gate colour that are no gates, in every training |
| The AI tumbled in Acro | it gave tilt commands, Acro expects turn rates | the rules pilot turns to the tilt it wants; an own network for Acro |
| The best Acro network of the training touched gates in the page | it was picked on five clean courses, where the fastest wins | a calmer teacher at the end, and hard flights (changed courses, crooked starts) count when picking |
| The network flew worse on a slow computer | pictures came further apart than in training | fixed step of 1/30 s: a slow machine flies slower, not worse |
| Learning alone (PPO) suddenly lost the race track | steps too big | smaller steps, and back to the best network when it stays worse |
| Practising crept forward in tiny steps | the first good direction was tiny and was repeated as it was | when a direction works again, the next step is bigger |
| The cube network touched pipes in the page, never in training | the page told it its last stick command one step late (33 ms, 8 cm of flight), and its looks came 25 to 40 ms apart instead of 33 | logged what it sees in the page, compared it number by number with the training, fixed both: 26 clean laps |
| A crash was followed by the next one | the restart was below the gate, taking off hit its lower edge | restart behind the gate |
| The gate memory took the wrong gate next | it judged from wherever the nose pointed after the turn | judge from the last gate and the way through it |
| ... and still took the wrong one now and then | far away, a gate turned left and one turned right look the same; and a gate of unknown turn got a bonus | trust the turn only when the picture settles it, near looks count most, unknown costs as much as average |
| Gates in the memory that do not exist | two gates grown together in the picture, coloured things beside them | look again: where a remembered gate should be, there must be gate colour along its frame |
| It flew past a gate and straight on, forever | the gate stayed its target although it had passed three metres beside it | beside and past it: come back from the other side |
| At 20 km/h it touched frames after sharp turns | too fast to get back onto the line of the gate | not faster than the allowed tilt can still correct: 3 of 8 clean flights became 8 of 8 |
| Practising never got past the first gate again | after a restart it still remembered the lap as closed and flew back to gate 1 | forget the order on a restart |
| The Acro network crashed on the oval, twice in the same place | the lean against the wind is a tilt, its sticks are turn rates | no lean for the Acro network |
| A wrong gate size made every distance wrong | the game does not tell the size | compare the way flown with the way seen: five metres closer has to look like five metres closer |
| The simulated whoop hovered at 35 % throttle | a guess; the logs say 20 % | measure the flight model in the quads' own logs |
| Pitch of a real quad was upside down in the page | Betaflight counts nose down as plus, the page nose up; only simulators had been compared | read it in Betaflight's source, turned round where the radio data comes in, a test for it. The check with the real quad: tilt it by hand and look at the [3D view](30-ground-station.md#gyro-and-3d-view) |
| The line through a RaceGOW track left out an opening | the first curve did not go round the pole, so the loop shrank to nothing when it was smoothed | start from a flight path that goes round it, and check in every round that all openings come in order |
| A test failed only on GitHub | it waited a fixed time; the slow machine managed 4 tries instead of 10 | turn the simulator's clock by hand instead of waiting |

- **Test on courses it was not built on.** Several of the faults above showed up only when fresh ones came; on the old ones the pilot already looked perfect. All comparisons with pictures: [test results](37-test-results.md).
- **Rules with a memory lose fewer flights than the network.** The network is faster; both together come next.
- **Knowing the place makes it easy.** The line pilot of the [RaceGOW tracks](30-ground-station.md#racegow-tracks) worked almost at once, without training: 159 laps without a touch. The hard part of flying by camera is knowing where you are, not the steering.
- **Drawn pictures are enough for a start:** the gate eye learned from invented scenes only and flies in two simulators it never saw.
- **Copying a teacher is cheap:** half an hour on two CPU cores was enough for all five courses. Learning alone brought hardly anything in ten minutes; whether it does on a GPU is open.
- **The limits set the speed:** in Angle 30 % stick means about 16° of tilt, so about 20 km/h is the end. In Acro the rules pilot may lean up to 28°, that is why it gets faster there (oval 22.3 s against 26.3 s, with the [gate memory](#gate-memory)).
- **Good numbers in training prove little.** Every network has to fly in the page before it is kept. For that the training simulator must be the same as the page: a test compares both flight models, Angle and Acro.
- **Practising depends on luck:** before the gate memory the oval ended between 20.8 and 38 s after five to seven tries. Let it run longer, or start again with *Forget all of it*.
- **Still only a simulator:** thrust, motors and battery are measured, but there is no wind (except in the room), propwash or video noise in the training. In Liftoff the AI flew for the first time on 2026-12-29, not on a real quad yet.

## Stage 6: an LLM on top

A language model answers in seconds, flying needs milliseconds. So the LLM sits **above** the copilot and never at the sticks: it decides *what* to do, the copilot and the trained network decide *how*.

| Use | What the LLM does | Through |
|---|---|---|
| Missions by voice or chat | "follow the red car", "three laps through the gate", "a SQUARE at 20 %" → picks the copilot mode, the target or the manoeuvre | copilot settings, manoeuvre commands |
| Targets from the picture | a vision model describes the FPV picture ("red car bottom left") and sets the box for object mode, no marking by hand | object mode (`trackStart`) |
| Talking copilot | reads the telemetry and says what matters: "battery drops faster than last flight", "wind from the left, you drift" | live data, voice |
| After the flight | explains a session or a blackbox log in plain words, with tuning suggestions | sessions, blackbox tab, `tuning_report.py` |

**Rules stay the same:** the LLM never sets sticks itself. Everything goes through the existing paths: SB switch, at most 30 % added, the pilot overrides at any time, throttle stays with the pilot.

**Homelab:** Strata (CT 103) offers an OpenAI-compatible endpoint, and Hermes Agent can call tools. The ground station has a **control API** for it:

| Call | What |
|---|---|
| `GET /api/state` | telemetry, copilot state, session summary |
| `POST /api/copilot` | mode (marker, gate, object), target box, start / stop |
| `POST /api/manoeuvre` | start / stop a manoeuvre (as today's `/cmd`) |
| `GET /api/session` | the recorded session for analysis |

Endpoints in `live_telemetry.py`; the page applies copilot commands within 0.2 s and reports back. There is no call for the sticks, and "steer for real" stays the pilot's tick box (and SB on the radio).

**MCP server** [`tools/mcp_server.py`](../tools/mcp_server.py) with the tools `get_state`, `set_copilot`, `start_manoeuvre`, `stop_manoeuvre`, `get_session`:

```bash
pip install mcp
python tools/live_telemetry.py --port COM5 --bind 0.0.0.0        # page + API, reachable in the LAN
FPV_GS_URL=http://<pc>:8080 python tools/mcp_server.py --http 8765  # for Hermes Agent on the homelab
```

Tested ([`site-tools/api_test.py`](../site-tools/api_test.py)): state, session, refused bad commands, the five MCP tools and none for the sticks, and an MCP `set_copilot(box=…, action='start')` that makes the page follow a toy car while steering for real stays off.

---

<sub>← [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) · [Overview](../README.md#how-this-repo-is-organised) · [DJI camera, object detection and video analysis](40-object-detection.md) →</sub>
