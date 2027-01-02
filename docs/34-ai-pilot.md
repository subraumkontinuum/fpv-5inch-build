# AI control: let the page fly

The AI steers the quad itself: in the page's [built-in simulator](41-simulator.md), in [Liftoff](42-liftoff.md), or a real quad through the radio. **Not flown on a real quad yet.** This page is the manual; how it sees, remembers and learns, with all numbers, stands in [the technology behind it](43-ai-technology.md).

| Pilot | How it works | Where |
|---|---|---|
| **Copilot** (rules) | flies through gates, after a colour or after an object you mark; gets faster by [practising](41-simulator.md#the-ai-practises) | everywhere |
| **Hold position** (rules) | keeps the quad in place from the picture alone | simulator; real quad after [three tests](#three-tests-before-the-first-real-flight) |
| **Trained network** | learned to fly from a teacher, sees only the gate colour | simulators only |
| **Ride along** | watches while you fly and says where it believes to be; cannot steer | simulator and real quad ([how](#ride-along)) |
| **LLM** | gives orders (follow this, fly that manoeuvre, stop), never touches the sticks | [over MCP](#an-llm-on-top) |

**Goal:** the Meteor75 flies laps through gates on its own, and the pilot can take over at any moment. The idea comes from [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha), whose AI whoop races a human.

## Safety rules

- The AI only **adds** to the pilot's sticks, at most **30 %**, and only while **SB is down**. The page, the bridge to Liftoff and the script in the radio each cut it off there. Only inside the built-in simulator it may have more: 60 % if you [choose it](41-simulator.md#settings), full sticks on the pipe courses.
- **Throttle is the pilot's** on a real quad. In a simulator the AI may fly it too; moving the throttle stick or SB up takes it back.
- An axis you move more than 25 % is yours alone until it is back in the middle for 0.5 s. No command for 0.3 s = no steering.
- No stick goes to a real quad before the [radio test](#the-radio-test) was passed.
- Trained networks never steer a real quad. The AI does not follow people, and it does not fly gates while somebody is in the picture: on a real picture it looks first, and all the time.
- Indoors with the 28 g whoop first; never with the 5" quads.

Every lock, where it sits, how it is tested and what it does not catch: **[safety net](44-safety-net.md)**.

## Use it

1. Choose the picture: **Play** (built-in simulator), **Game window** (Liftoff) or **Camera** (Skydroid).
2. **Find gate**: the page looks for a coloured frame and sets colour and tolerance by itself (one whole gate must be in the picture). By hand: **Pick colour**, then click the gate. For an object: **Mark object**, the picture stops, draw a box.
3. **Start**. The white line above the bars says what it is doing, brackets in the picture show the gate it flies to (magenta) and the one after it (white).
4. To let it fly: **Steer for real**, in a simulator also **Throttle too**, then **SB down**.

**The list in the panel shows what is still missing** between the AI and the quad: picture, target, AI running, steering, connection, Angle mode, SB, your sticks. The headline names the next step; green everywhere means it steers. Magenta is always the AI, blue what the quad really gets.

![AI flying through a gate (drawn stand-in for the game)](images/ground-station-ai-gates.png)

| Mode | What it does | What the small picture shows |
|---|---|---|
| **Fly through gates** | flies through the middle of the gate, straight on for a moment, then to the next one; in a simulator it looks around when it sees none | the camera picture, dark; magenta is everything that counts as the target colour |
| **Follow a coloured marker** | turns towards it; **Hold this distance** also flies forward and back | the same |
| **Follow an object** | follows the look of what you marked (an RC car) and keeps it as big as it was; stops when a person is in the box | the picture with the box |
| **Trained network** | a [network](43-ai-technology.md#the-networks) that learned to fly; counts the gates to know which one is next | only the 64 × 48 points the network gets |
| **Hold position** | keeps the quad where it is ([below](#hold-position)); the throttle stays with you | the spots it holds on to |
| **Ride along** | you fly, it only watches ([below](#ride-along)) | the camera picture; blue: where it expects the frame |
| [RaceGOW tracks](41-simulator.md#racegow-tracks) | follows a line; does not look at the picture | its map from where the quad is |

![AI following a toy car marked with a box (test picture)](images/ground-station-ai-copilot.png)

### Settings that matter

- **Camera tilt and FOV** (key **Camera**) must match the camera or the game. 15 to 20° of tilt is easier for the AI than 30°, because a wide window sees little below the horizon.
- **Angle mode** (Liftoff: LEVEL). The copilot gives tilt commands; in Acro the same stick is a turn rate. Only the built-in simulator has an Acro pilot.
- **Remember the gates:** where the position is known, the page keeps a [map of every gate](43-ai-technology.md#gate-memory) and flies on when one leaves the picture. In Liftoff set **gate size** once (outer edge; our tracks 4 m).
- **Find gates of any colour:** a small network looks for the [shape](43-ai-technology.md#the-gate-eye) instead.
- **Fine tuning:** straw or signs in magenta too? Lower **tolerance**. **Speed** 5 to 40 km/h, **max steering** up to 30 % (in the built-in simulator 60 % on request).

**It lets go by itself** when the picture stands still for a second (**Hold position**: 0.3 s), without telemetry, or when you move a stick. The page may lie behind the game window: a timer of its own keeps the AI running.

## Hold position

Against drifting indoors: the page remembers the picture at the moment you hand over and tilts the quad so that the picture stays the same. No GPS, no telemetry, no markers.

![The page holds the whoop in front of a shelf: cross = the remembered middle, arrow = the wanted tilt](images/ground-station-hold.png)

1. **Play**, course **Room: hold the position** (or choose **Hold position** in the AI panel). Take off yourself, then hand over with SB or key **B**. **Watch the AI** does it all alone.
2. With a real picture: **Camera**, **Hold position**, **Start**. Nothing is steered yet: the cross shows where the remembered middle is now, the arrow where the AI would tilt, *away from the place* the distance in centimetres.
3. Set **distance to the wall** roughly (*Fine tuning*). It turns angles into metres.
4. **Steer for real** and SB: only after the [three tests](#three-tests-before-the-first-real-flight).

| Rule | |
|---|---|
| Throttle | always yours. The line below the picture says *a bit high* or *a bit low* |
| Tilt | at most 6°, no yaw. On the Meteor75 30 % stick makes about 4° of it ([why](43-ai-technology.md#what-a-stick-does)) |
| A stick you move | takes over at once. Let go and it stops the quad and holds the new place |
| It lets go by itself | no picture for 0.3 s, the place not recognised for 0.7 s, too little to see, more than 1.2 m away. Then SB back and on again |

**Needs something to look at:** shelves, pictures, furniture. Fog, a covered lens or a nearly dark room make it let go. **Hold here** remembers a new place.

**How it works** (script `gs-hold`; the idea comes from [groundbrain](https://github.com/starman-tech/groundbrain), the code is written from scratch):

- **Seeing:** the remembered picture is laid over the new one until about 1300 spots fit: right, up, closer, roll and pitch. Spots that do not fit (somebody walks by) count less, screen texts are left out: they never move and would look like perfect hovering.
- **Deciding:** place, speed and the steady push (trim error, draught) are estimated, everything the quad was told but the picture does not show yet is flown ahead, then comes the tilt.
- **Delay:** measured in flight, from the roll sent to the roll seen. The *picture delay* setting is only the start value.

| Test in the simulator, 60 s, 2 m from the shelf | At most away | Mostly |
|---|---|---|
| without the AI | 3 m in 6 s, then the wall | |
| light draught, picture and sticks 166 ms late | 36 cm | 16 cm |
| 200 ms late, three different runs | 34, 63 and 104 cm | 15 to 36 cm |
| 100 ms late | 26 cm | 11 cm |
| strong draught | pushed out after 13 s, let go | |

Since 2027-01-02 the room flies like the real Meteor75: Betaflight's stick curve, its 35° and the 30 % limit.

**Hand over slowly, or with 3 m of free space.** It leans about 4° at most, so it brakes gently: from 1 m/s it needs about 1 m to stop, from 2 m/s more than 3 m.

**4° are its limit, not the software.** That is a push of 0.7 m/s², and a light draught with a badly trimmed quad comes close to it. Calculated for 600 such minutes: in one of six it drifts more than 50 cm away, in one of fifty more than 1.2 m, and then it lets go. No other setting changes that. What helps: close the window, and [trim](33-meteor75-pro-ii.md) the quad so that it hovers straight by itself. In the simulator it slid into the wall when there was less room than that. Between furniture stop the whoop yourself first, then flip SB.

With a wrong distance (1 to 4 m instead of 2 m), 80 ms of unknown delay, very strong noise or 15 % light it still held in a second, separate room model ([test](../site-tools/hold_test.py)). Expect less on the real quad: analog dropouts, propwash and a lens that no model fits exactly. groundbrain held 20 s or more in 30 of 69 attempts.

### The radio test

**Radio test** in *Fine tuning* (the list in the panel offers it when it is missing). About a minute, the Pocket on USB in the page, **the battery stays out of the quad**. The page says and speaks what to do, sends small commands and reads back CH1 to CH4, which is what the radio would send to the quad.

![The radio test, passed: eight steps with the time each stop took](images/ground-station-bench.png)

| It checks | Passed when |
|---|---|
| SB up | nothing gets through for 1.5 s |
| SB down | roll, pitch and yaw arrive exactly, the throttle does not move |
| more than 30 % | the radio itself cuts it off |
| the page goes silent | back in the middle within 0.7 s |
| you move a stick, you flip SB up | the AI is out within 0.2 s |

Without it nothing is steered on a real quad, and it has to be repeated after 30 days. It needs `mnvr.lua` of 2027-01-02 or later on the radio ([Update tab](30-ground-station.md#update-radio-and-quads-from-the-browser)) and the radio connected in the page, not through `live_telemetry.py --port`. That the test notices broken radios is tested too: eight of them, each fails at the right step ([`bench_test.py`](../site-tools/bench_test.py)).

### Three tests before the first real flight

| | Do | Passed when |
|---|---|---|
| 1 Watch | Skydroid picture, **Hold position**, **Start**, *Steer for real* off. Fly or carry the whoop 30 cm to each side, forward, back | arrow against the movement 10 times out of 10, centimetres about right |
| 2 Stops | [Radio test](#the-radio-test) with the battery out of the quad, then **Camera test** in the same window: battery in, **props off**, SA up | both lists green |
| 3 Hover | Angle mode, 1.5 to 2 m in front of a shelf, hand on SB. Hand over **while it hovers, not while it moves**, for 5 s, then 20 s | five times 20 s |

Before test 3 arm ten times without props and look in the blackbox whether all four motors start: on [another Meteor75 Pro II](https://github.com/premshyam/vision-autopilot) one was slow in every fourth arming.

## Ride along

![Ride along in the simulator: the page says how far the frame is, and how well its guess fits](images/ground-station-ride.png)

Before the AI steers through the first real gate it has to prove that it knows where it is. In this mode **you fly and it only watches**: it follows the quad with the [place filter](43-ai-technology.md#own-place-from-the-picture), from the picture and your sticks, and has no way to steer, in the page, in Python and in the radio.

1. **Build one flat frame** in a strong colour that is nowhere else in the room: 70 cm outside, 53 cm opening. Cardboard is enough. Hang it or stand it at about 1.2 m.
2. **Rehearse:** **Play**, course **Room: fly through one frame**. The room flies like the real Meteor75.
3. **For real:** **Camera**, **Connect radio**, choose **Ride along**, *gate size* = your frame, quad on the floor 2 m in front of it, **Find gate**, **Start**. Then fly: towards it, through it, around it, for a minute.

| It says | Good when |
|---|---|
| **guess and picture** | the frame lies less than 2 px beside where it was expected |
| **1 s blind** | once a second a copy flies on from the sticks alone; a second later it is less than 25 cm off |
| **frame in the picture** | at least half of the time |
| **sure of its place** | at least 60 % of the time within 50 cm, by its own reckoning |
| **through** | three times |

The line below says what is missing, or *Good ride*.

**Record this ride** saves camera picture, sticks and telemetry in **one video file**: a strip of black and white squares below the picture carries the numbers of that very moment. **Open a ride** plays it again, also with another frame size or colour. It shows your room, so it stays on your PC unless you pass it on.

You may fly in Acro as well (SB middle). How well this works in the simulator: [numbers](43-ai-technology.md#riding-along). Check: [`ride_test.py`](../site-tools/ride_test.py).

## On a real quad

Radio on USB (USB-VCP = LUA), **Steer for real** ticked: the page or `live_telemetry.py` sends `A,<roll>,<pitch>,<yaw>` lines (% stick) about 30 times a second, and the radio reads the newest one every 50 ms. [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) writes them into GV4–GV6 like a manoeuvre, so the model's mixes add them through the same gate L15: **SB down, sticks centred**. On the radio: at most 30 %, nothing with SB up, zero after 0.3 s without a line, a running manoeuvre has priority, the screen shows AI COPILOT. Tested in the Lua harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua), part 10). The Pocket talks to the page since 2026-12-29; the [radio test](#the-radio-test) is [next](26-roadmap.md#2-ai-on-the-meteor75). What a stick does there is bent by Betaflight, so the page bends its wish back before it sends it ([why](43-ai-technology.md#what-a-stick-does)).

## An LLM on top

A language model answers in seconds, flying needs milliseconds. So the LLM sits **above** the copilot and never at the sticks: it decides *what* to do, the copilot and the trained network decide *how*.

| Use | What the LLM does | Through |
|---|---|---|
| Missions by voice or chat | "follow the red car", "three laps through the gate", "a SQUARE at 20 %" → picks the mode, the target or the manoeuvre | copilot settings, manoeuvre commands |
| Targets from the picture | describes the picture ("red car bottom left") and sets the box | object mode |
| Talking copilot | "battery drops faster than last flight", "wind from the left, you drift" | live data, voice |
| After the flight | explains a session or a blackbox log in plain words | sessions, blackbox tab, `tuning_report.py` |

**Control API** of `live_telemetry.py`. Programs and other devices have no call for the sticks (`/ai` answers only the page itself, on this PC), and *Steer for real* stays the pilot's tick box (and SB on the radio):

| Call | What |
|---|---|
| `GET /api/state` | telemetry, copilot state, session summary |
| `POST /api/copilot` | mode (marker, gate, object), target box, start / stop |
| `POST /api/manoeuvre` | start / stop a manoeuvre (as today's `/cmd`) |
| `GET /api/session` | the recorded session for analysis |

**MCP server** [`tools/mcp_server.py`](../tools/mcp_server.py) with the tools `get_state`, `set_copilot`, `start_manoeuvre`, `stop_manoeuvre`, `get_session`:

```bash
pip install mcp
python tools/live_telemetry.py --port COM5                      # page + API, this PC only
python tools/mcp_server.py --http 8765 --host 0.0.0.0           # for Hermes Agent on the homelab, prints a key
```

The agent connects to `http://<pc>:8765/mcp` with the header `Authorization: Bearer <key>`. Your own key that stays the same: `--key` or the variable `FPV_GS_KEY`, at least 8 characters. The MCP server on the homelab instead: start the ground station with `--bind 0.0.0.0`, then there `FPV_GS_URL=http://<pc>:8080 FPV_GS_KEY=<key> python tools/mcp_server.py`. An agent on the same PC needs neither ([who may do what](44-safety-net.md#who-may-give-commands)).

Tested ([`site-tools/api_test.py`](../site-tools/api_test.py)): state, session, refused bad commands, the five MCP tools and none for the sticks, and an MCP `set_copilot(box=…, action='start')` that makes the page follow a toy car while steering for real stays off.

## Where it stands

| Stage | What | Status |
|---|---|---|
| 1 | **Dry run:** gate, colour or marked object followed in the FPV video, steering only shown | done |
| 2 | **Liftoff:** steers for real through a virtual joystick | flies, [not cleanly yet](42-liftoff.md#until-it-flies-cleanly) |
| 3 | **Real quad** through the Pocket | built and tested in the Lua harness, props-off test next |
| 4 | Faster link: own ELRS module on the PC, Pocket as safety switch | later |
| 5 | **Trained network** | flies all courses of the built-in simulator; longer training on the homelab next |
| 6 | **LLM on top** | API and MCP server built and tested |

---

<sub>← [DJI camera, object detection and video analysis](40-object-detection.md) · [Overview](../README.md#how-this-repo-is-organised) · [Safety net](44-safety-net.md) →</sub>
