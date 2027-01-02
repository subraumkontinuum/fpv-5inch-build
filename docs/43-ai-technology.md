# How the AI sees, remembers and learns

What is behind the [AI control](34-ai-pilot.md), with the numbers. Everything was measured in simulators; on the real quad only the [delay](#delays-in-the-chain), the [flight model](#the-flight-model) and the [stick curve](#what-a-stick-does) come from real flights.

| Part | What it does | Number |
|---|---|---|
| [Finding a gate](#finding-a-gate-by-its-colour) | a frame of one colour in the picture | 3 to 5 ms a picture |
| [Gate eye](#the-gate-eye) | gates of any colour, a small network | 79 of 80 gates on unknown courses |
| [Gate memory](#gate-memory) | keeps a map, leans against the wind | 58 of 60 flights clean instead of 32 |
| [Own place](#own-place-from-the-picture) | flies without being told where it is, and finds out what its own camera is like | 114 of 120 flights clean, 60 of 64 with a bent lens |
| [Networks](#the-networks) | fly by themselves, learned in a simulator | all five courses without a touch |
| [Late sticks](#late-sticks) | a network that reckons with delay | 0 % lost at 99 ms instead of 24 to 36 % |
| [Flight model](#the-flight-model) | simulators fly like our quads | battery voltage within 0.06 V of the real flights |

## Finding a gate by its colour

**How it sees a gate:** a patch of the colour with a hole and at least three sides; an opening closed all around by the colour (so gates that touch in the picture stay separate); or four corner markers. A gate cut off at the edge is completed from the side that is visible. **How it flies:** with the simulator's telemetry it turns the picture position into a real direction (camera tilt, FOV, pitch and roll taken out), then controls speed, sideways drift and climb. Without telemetry it only keeps the gate in the middle. In the bench 12° too little camera tilt still worked, 15° too much flew over every gate.

## Gate memory

Without a memory the rules pilot knows only the gate it sees: out of the picture means stop and look around. With *remember the gates* (script `gs-memory`) the page keeps a map.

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

"All of it" is wind of 4 m/s with gusts, a picture that breaks off for 0.3 to 1 s, and sticks 133 ms late. Clean means every gate in the right order and no frame touched. The courses were not used while building it.

| Also measured, 8 courses each | Without | With memory |
|---|---|---|
| 20 km/h, nothing in the way | 4 clean, 28.0 s | 8 clean, 24.8 s |
| 20 km/h, all of it | 0 | 6 |
| Meteor75, nothing in the way | 7 clean, 41.8 s | 8 clean, 33.6 s |
| Meteor75, all of it | 0 | 4: 4 m/s of wind is close to what it can hold at its allowed tilt |
| Trained network, nothing in the way | 3 clean, 22.2 s | 6 clean, 23.5 s |
| Trained network, all of it | 0 | 2 |

The trained network gets the remembered gates drawn into its small picture. That helps, and it is the fastest of them, but it loses more flights than the rules: **for Liftoff take *Fly through gates* with the memory on.** Check: [`site-tools/memory_test.py`](../site-tools/memory_test.py) (`--compare` makes the table).

**Limit:** it needs the quad's position. Simulators send it, the Meteor75 has none. That is what the next part is for.

## Own place from the picture

![One flight from above: where it really flew, where the filter believed it was, and where the sent sticks alone would put it. Right: the noisy, bent picture it gets and the frames it expects in it](images/ai-own-place.png)

The whoop has no GPS and no height sensor, and its attitude arrives about once a second. So the page works out **where the quad is, how fast and how high** from what is left: the sticks that were sent and the gates in the picture (script `gs-place`; the idea comes from [IO-dronez and autonomous-drone](39-projects-compared.md#worth-copying), the code is written from scratch).

1. **Fly ahead:** a model of the quad ([measured](#the-flight-model)) flies the sent sticks, from one picture to the next.
2. **Compare:** for every gate it knows, it looks along 40 spots of the frame how far the real edge lies beside the expected one, and pulls its guess there. A gate that is cut off or half covered still helps.
3. **Learn on the way:** how strong the quad is, how it is trimmed, which way the air pushes, and its own camera: tilt, field of view and how much the lens bends lines. New gates join the map by themselves; the [gate memory](#gate-memory) flies by that map.

**Try it:** built-in simulator, *AI is told*: **with FPV lens**, and *trouble*: **analog picture**. The small picture *What the AI sees* shows in blue where it expects the frames; *Fine tuning* says what it found out about its camera.

**Clean flights** on courses that were not used while building it, ten gates each, 12 km/h, up to 60 s:

| | Told everything | **Like the whoop** | Like the whoop, and everything it assumes about the quad is wrong |
|---|---|---|---|
| nothing in the way | 11 of 12 | **11 of 12** | 11 of 12 |
| picture breaks off | 11 of 12 | **11 of 12** | 11 of 12 |
| wind | 12 of 12 | **11 of 12** | 11 of 12 |
| sticks 133 ms late | 11 of 12 | **12 of 12** | 11 of 12 |
| all of it | 12 of 12 | **9 of 12** | 10 of 12 |
| together | 57 of 60 | **54 of 60** | 54 of 60 |
| the 60 flights of the gate memory's table | 58 of 60 | **60 of 60** | |
| noisy analog picture | 10 of 12 | **11 of 12** | 11 of 12 |
| analog picture and all of it | 8 of 12 | **9 of 12** | 10 of 12 |

The mark was set before the first flight: at least 48 of 60, otherwise it would have been thrown out again. "Wrong" means another mistake in every flight: thrust up to 15 %, drag 40 %, response 25 %, delay 30 ms, camera 2° of tilt and 4° of field of view. Differences of one or two flights are chance.

- **Without the filter** and without a position the AI does not even take off.
- **How exact:** 4 cm beside the truth at the gate, 10 cm from 3 to 6 m away (half of the time better than that; 95 %: 12 and 28 cm). Before it had to find out its camera as well, it was 2 and 5 cm; for an opening of 2.2 m both is enough.
- **Its map may be off, the gates are hit all the same.** In the picture above the lens is bent and everything was assumed wrong on purpose; over the whole course its map is 1.2 m off at most, the sent sticks alone 6.3 m. The gates are on the same map, so that does not matter.
- **Also flown:** Meteor75 8 of 8, Acro 6 of 6, handed over in flight 6 of 6, three minutes of laps on the oval and the race track, both trained networks. Lap times as with a position (race track 62.9 s, with position 63.4 s). It takes about 3 ms a picture.
- **What goes wrong:** where two parts of a course cross, it sometimes takes the wrong gate next (course 26 of the table, with a position too). Without a plan nobody can know the order.

| Learned while building it | |
|---|---|
| **A gate turned left looks like one turned right.** Beyond about 8 m the picture cannot tell. The first version settled for one side, was wrong half of the time and pulled its own place along: 0 of 8 flights | both sides are laid over the picture until one clearly fits better; until then the gate is flown at straight |
| **With the bent picture of an FPV lens the first version flew 0 of 64.** It reckoned with a straight lens, as the simulator has; the middle of the picture looks 1.5 times as big through the bent one | the camera is part of what it estimates (see below) |
| Telemetry was thrown away when it disagreed too much, which is just when it is needed | the attitude always counts |
| A gate that moves by a few centimetres on the map while the quad flies through it was never "passed" | remembered on which side of the gate the quad was before |
| The first test with a noisy picture was perfect, because the noise never reached the picture | the test now asks the page whether it knows the setting |

**On the real quad it may watch, not steer** ([below](#riding-along)). What is different in the room: pipes of 2 cm that are thinner than one pixel from 3 m away, light. The first real gate should therefore be a **flat frame in one strong colour**, 70 cm outside, 53 cm opening, bars of 8.5 cm: the same proportions as here. Check: [`site-tools/place_test.py`](../site-tools/place_test.py) (`--compare` makes the table, `--draw` the picture).

### A lens that bends lines

FPV cameras bend straight lines; games do not. Choose *AI is told*: **with FPV lens**, and the AI gets a picture like that (halfway between a straight lens and a fisheye). Nobody tells it. Camera angle and field of view are wrong by up to 2° and 4° on top, like everything else it assumes:

| 16 unknown courses each, every assumption wrong | Filter of 2026-12-31 | **Now** |
|---|---|---|
| nothing in the way | 0 of 16 | **16 of 16** |
| wind, picture breaks off, sticks 133 ms late | 0 of 16 | **16 of 16** |
| noisy analog picture | 0 of 16 | **16 of 16** |
| all of it | 0 of 16 | **12 of 16** |

- **It finds the bend within about ten seconds of flight,** to a few hundredths: 0.30, 0.50 and 0.77 where 0.3, 0.5 and 0.8 were right (0 = straight, 1 = fisheye). The tilt stays rough, because a tilted camera and a tilted quad look alike; for flying only the sum counts.
- **It keeps what it found out** for the next flight, until tilt or field of view are changed in the page.
- **First guess:** straight for a game, 0.6 for an FPV camera.
- The idea comes from [MonoRace](https://arxiv.org/abs/2601.15222), which corrects its camera from flight data afterwards, and [SkyDreamer](https://arxiv.org/abs/2510.14783), whose network works it out while flying.

### Riding along

Mode [Ride along](34-ai-pilot.md#ride-along): the pilot flies, the filter watches. New for the real whoop:

- **Any size of frame.** It counts in frames, not in metres: a frame is always 2.9 wide inside, and gravity grows with it. So everything learned on the big gates holds for 70 cm.
- **The sticks as they leave the radio** (CH1 to CH4, 20 times a second instead of 5), bent by [Betaflight's own curve](#what-a-stick-does).
- **Only one frame:** after looking away it finds back to its place, and something of the same colour on the shelf cannot carry it off: no quad flies 5 m in a second.

Flown by a stand-in pilot with unsteady hands in the simulator's room, one minute each, picture late, noisy and bent, attitude once a second:

| | Beside the truth, half of the time | Sure of its place | While it is sure, 95 % | 1 s from the sticks alone |
|---|---|---|---|---|
| everything as assumed | 4 to 11 cm | 74 to 78 % of the time | 9 to 44 cm | 6 to 11 cm off |
| thrust 15 % and tilt 12 % weaker, more delay, camera set wrong | 4 to 13 cm | 73 to 79 % | 18 to 32 cm | 10 to 21 cm off |
| light draught and badly trimmed | 5 to 58 cm | 49 to 80 % | 8 to 54 cm | 13 to 56 cm off |

- **It knows when it does not know.** Behind the frame it is soon metres off, in a draught up to 6 m, until it sees the frame again. But then it says so: *sure* means within 50 cm by its own reckoning. Steering may later only be allowed while it is sure.
- **The only frame is never thrown away.** When the picture did not fit for a moment, the filter took the frame off its map, and too close to see it whole it could not learn it again: lost for up to 8 s in 5 of 15 rides. Now it doubts its own place instead: 0 of 12.
- **Acro too** (SB in the middle): 7 to 11 cm beside the truth half of the time, sure for 70 to 75 % of it, in four rides.
- In the draught the stand-in pilot himself hits the frame or the wall in most rides. So for the first real ride: windows closed, quad trimmed.

The same ride also runs over the way of the real quad, as camera picture and radio lines, and out of the recorded file ([`ride_test.py`](../site-tools/ride_test.py)). The next step is the real frame.

## The gate eye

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

## The networks

The network for the built-in simulator gets the last three gate masks (64 × 48 points), the number of the next gate, pitch, roll, climb, speed and height from the telemetry, and its last sticks. It gives roll, pitch, throttle and yaw, about 30 times a second.

![Flight paths of the trained network on the five courses and what it sees](images/ai-network-flights.png)

[`ai/gamesim.py`](../ai/gamesim.py) is the page's simulator once more, for training: same courses, flight model, camera and 30 % limit, but hundreds of quads at once. A test compares the two on every push (8 s of flight, at most 5 cm apart). [`ai/learn.py`](../ai/learn.py) trains in two steps:

1. **Copying:** a teacher that knows where every gate is flies along. Soon the network flies itself and the teacher corrects it, so it also learns to get out of its own mistakes. Half an hour on two CPU cores was enough for all five courses, at about 17 km/h.
2. **On its own (PPO):** points for progress and gates, minus points for touching something. Tried for ten minutes only: clean, but hardly faster.

Half of the training flights are on changed courses, with other weights, thrust, delay and camera angle; in a third of them the gate number is wrong or missing.

| Network | For | How well |
|---|---|---|
| `policy.onnx` | Angle | oval 28.8 s, all five courses without a touch |
| `policy-acro.onnx` | Acro: its sticks are turn rates. It started with the eyes of the Angle network; an hour and a quarter | oval 28.7 s. On changed courses with crooked starts 1.6 % of the gates lost; a faster one (24.2 s) lost 5 to 6 % and was not taken |
| `policy-late.onnx` | [late sticks](#late-sticks), Liftoff | clean with 133 ms in all |
| `policy-cube.onnx` | the [cube](41-simulator.md#the-cube) | 26 laps in a row in 45 s |
| `gate-eye.onnx` | [seeing gates of any colour](#the-gate-eye) | |

They fly with all sticks, so the page lets them steer only in simulators.

**The cube** is another task: thin pipes, 23 cm of room on each side, and turns so tight that the cube is out of the picture for half of every loop. So the network gets **pace notes** like a rally driver: does the next side lead in or out, how far is there still to turn, what comes after it, how long ago was the last one. The simulator tells it when a side was passed; on the real whoop this has to come from the picture and the gyro, still to build. On hard flights (crooked starts close to a pipe) it loses 5 % of the sides. Training: `./homelab.sh --world cube`.

**A network for the real whoop** is the second track ([`ai/whoopsim`](../ai/README.md)): small gates, fisheye, 33 to 133 ms of delay, lost frames. Environment, training and export are tested, a long training has not been run.

## Late sticks

What makes the network fly worse than in the browser? All five courses in the training world, one thing changed at a time (2026-12-30):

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

**What helps: fly where the quad is, not where the picture shows it.** `policy-late.onnx` learned with pictures 0 to 100 ms old and sticks 0 to 130 ms late, different in every flight, and gets its last six stick commands as well, so it can work out what is still on its way. 21 minutes on two CPU cores, starting from the old network. The idea came from [Subtick Labs](https://subticklabs.tech/).

| Sticks late / picture late | Old network | New network |
|---|---|---|
| 66 / 66 ms | 0 % lost | 0 % |
| 99 / 0 ms | 36 % | 0 % |
| 99 / 66 ms | 24 % | 0 % |
| 132 ms and more | 100 % | 32 to 84 %: still not good enough |

The page takes it by itself for Liftoff; in the built-in simulator set **AI delay** to try it. For sticks later than 100 ms the next network should be told the measured delay instead of guessing it.

## The flight model

A network can only be as good as the world it learned in. Until 2026-12-30 the whoop in the simulator was built from maker figures and guesses. Now both quads come from their own blackbox logs, an idea from [AilotFPV](https://www.ailotfpv.com/) ([`tools/flight_model.py`](../tools/flight_model.py), about 15 minutes of whoop flights and 9 of the Velox).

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

### What a stick does

Betaflight bends the sticks: in Angle mode the tilt follows the **rate curve** (`angle_limit` × rate / highest rate), and the throttle goes through `thr_mid` and `thr_hover`. The simulator and the first version of this page took a stick for its share of the tilt. Laid over 9 minutes of real flights of the Meteor75 ([`tools/stick_curve.py`](../tools/stick_curve.py)):

| | Betaflight's curve | Straight line |
|---|---|---|
| tilt beside the measured one | **0.3 to 1.2°** | 2.1 to 3.4° |
| turn rate | right to 2 % | |
| 30 % stick | **4.0°** | 10.5° |

- **For [Hold position](34-ai-pilot.md#hold-position) this was a mistake that only a real flight would have shown:** it would have asked for 6° and got 1.6°, far too little to stop a whoop. Now the page bends its wish back into the right stick, and the 30 % limit stays: so 4° is what it has.
- The simulator's **room** uses the same curves, 35° and the 30 % limit; Hold position was tested again there.
- The gate courses outdoors and Liftoff keep the straight line; networks and lap times come from there.

## What limits it now

Researched and tried out on 2027-01-01, all in the simulator, on courses that were new to the AI:

| Tried | Result | So |
|---|---|---|
| **A lens like an FPV camera** | 0 of 64 flights, with the new filter 60 of 64 | [built in](#a-lens-that-bends-lines) |
| **Speed** 30 instead of 12 km/h | told everything: 24.8 s instead of 34 s a course, 32 of 32 clean. Like the whoop: 28 of 32 instead of 30 | move the slider *speed* up; 12 stays the start, because it also counts for Liftoff and real quads |
| **More stick:** 60 % instead of 30 % | 17 s instead of 25 s, with the same rules (table below) | the limit of 30 % is what holds it back, not its skill. [To choose](41-simulator.md#settings) in the built-in simulator; real quads and Liftoff stay at 30 %, it is there for safety |
| **Planning ahead:** 360 short flights in the head for every picture, the best one wins (after [this paper](https://arxiv.org/abs/2603.07199)) | at 30 %: 23.0 s instead of 24.4 s, but 12 of 16 clean instead of 16. At 60 %: 14.0 s instead of 16.6 s, 6 of 8 instead of 8 | only worth it with more stick; not built in |
| **Attitude over the radio** four or ten times a second, or never, instead of once | 19, 15 and 16 of 24 clean instead of 19 | the telemetry ratio can stay as it is |

**With 60 % stick,** 30 km/h, 12 new courses each, clean flights and mean time:

| | Nothing in the way | Wind, picture breaks off, sticks 133 ms late |
|---|---|---|
| told everything | 11 of 12, 17.0 s | 8 of 12, 19.0 s |
| like the whoop | 12 of 12, 17.6 s | 9 of 12, 19.1 s |
| with FPV lens | 12 of 12, 16.8 s | 10 of 12, 19.0 s |
| Meteor75, like the whoop | 12 of 12, 18.9 s | 6 of 12, 22.2 s |

Nearly every lost flight touched a frame: twice as fast leaves half the time to correct.

What others have that would help the real whoop most, none of it tried here:

- **A flow sensor** of 1.5 g under the whoop ([MTF-02P](https://micoair.com/optical_range_sensor_mtf-02p/): camera and distance to the floor). Since [Betaflight 2026.12](https://betaflight.com/docs/wiki/release/Betaflight-2026-12-Release-Notes) the quad holds its position with flow alone, without GPS and baro, by itself and without the way through the PC. The board has [two free serial ports](https://betafpv.com/products/matrix-1s-5in1-ii-brushless-flight-controller). Open: Betaflight's driver was checked with the bigger MTF-01, and the whoop runs 2026.6.1.
- **Commands past the script.** EdgeTX runs our script every 50 ms. The Pocket's ELRS module can take sticks wirelessly as a trainer input (made for head trackers, needs ELRS 4 on the radio): an ESP32 at the PC could send them, 25 ms sooner on average. But radio and module hold the last value for a whole second when the sender dies, our script for 0.3 s. So the ESP32 would have to send zero by itself.
- **Learning by gradient:** in a simulator that can be differentiated a network learns from its mistakes directly instead of by trying, in minutes instead of hours ([example](https://arxiv.org/abs/2410.15979), [with gates](https://arxiv.org/abs/2603.08019)). Interesting once more stick is allowed; with 30 % there is little left to learn.

## Delays in the chain

**Measured on the real chain (2026-12-29):** camera to browser **59 ms** (median; 47 to 78 ms, screen lag included).

| Step | How often | Delay |
|---|---|---|
| Game picture → page (window capture) | game frame rate (60/s) | ≈ 1 frame |
| AI looks at the picture | on every new video frame, up to ≈ 30/s; 15/s when the page is hidden behind the game | ≈ 1 frame + ≈ 3 to 5 ms of work |
| AI → `live_telemetry.py` → vJoy | each result over one open connection; the bridge writes vJoy 250 times a second | < 5 ms |
| Liftoff telemetry → page | **fast lane** `/stream`: every new value, up to 60/s (was 5/s); attitude, sticks, flight line over the video and the HUD follow it | ≈ 1 screen frame |
| Cards, charts, map, recording | 5/s | (on purpose: steady charts and recordings) |

The page shows both rates in the AI panel under *Fine tuning* (*looks/s* and *telemetry …/s*). Checked in [`site-tools/api_test.py`](../site-tools/api_test.py) with 100 packets a second: 59 values/s in the page, the copilot at the video's frame rate.

## Training on the homelab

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

How much longer training brings is open: the 30 % stick limit caps the speed at roughly 20 km/h anyway. If a network unlearns something, the script goes back to the best one by itself. The gate eye trains with `./homelab.sh --eye`, the whoop network with `train.py` ([ai/README](../ai/README.md)).

## Lessons learned

| What went wrong | Why | What helped |
|---|---|---|
| The network left the race track after gate 5 | the red barn counts as gate colour, and in training everything of that colour was a gate | things of the gate colour that are no gates, in every training |
| The best Acro network of the training touched gates in the page | it was picked on five clean courses, where the fastest wins | a calmer teacher at the end, and hard flights (changed courses, crooked starts) count when picking |
| The network flew worse on a slow computer | pictures came further apart than in training | fixed step of 1/30 s: a slow machine flies slower, not worse |
| Learning alone (PPO) suddenly lost the race track | steps too big | smaller steps, and back to the best network when it stays worse |
| The cube network touched pipes in the page, never in training | the page told it its last stick command one step late (33 ms, 8 cm of flight), and its looks came 25 to 40 ms apart instead of 33 | logged what it sees in the page, compared it number by number with the training, fixed both: 26 clean laps |
| The gate memory took the wrong gate next | it judged from wherever the nose pointed after the turn | judge from the last gate and the way through it |
| ... and still took the wrong one now and then | far away, a gate turned left and one turned right look the same; and a gate of unknown turn got a bonus | trust the turn only when the picture settles it, near looks count most, unknown costs as much as average |
| Gates in the memory that do not exist | two gates grown together in the picture, coloured things beside them | look again: where a remembered gate should be, there must be gate colour along its frame |
| At 20 km/h it touched frames after sharp turns | too fast to get back onto the line of the gate | not faster than the allowed tilt can still correct: 3 of 8 clean flights became 8 of 8 |
| The Acro network crashed on the oval, twice in the same place | the lean against the wind is a tilt, its sticks are turn rates | no lean for the Acro network |
| A wrong gate size made every distance wrong | the game does not tell the size | compare the way flown with the way seen: five metres closer has to look like five metres closer |
| The simulated whoop hovered at 35 % throttle | a guess; the logs say 20 % | measure the flight model in the quads' own logs |
| Pitch of a real quad was upside down in the page | Betaflight counts nose down as plus, the page nose up; only simulators had been compared | read it in Betaflight's source, turned round where the radio data comes in, a test for it. The check with the real quad: tilt it by hand and look at the [3D view](30-ground-station.md#gyro-and-3d-view) |
| A test failed only on GitHub | it waited a fixed time; the slow machine managed 4 tries instead of 10 | turn the simulator's clock by hand instead of waiting |

- **Test on courses it was not built on.** Several of these faults showed up only on fresh ones; on the old ones the pilot looked perfect.
- **Good numbers in training prove little.** Every network has to fly in the page before it is kept.
- **Rules with a memory lose fewer flights than the network;** the network is faster.
- **Knowing the place makes it easy.** The line pilot of the [RaceGOW tracks](41-simulator.md#racegow-tracks) worked almost at once: 159 laps without a touch. The hard part of flying by camera is knowing where you are.
- **The limits set the speed:** in Angle 30 % stick means about 16° of tilt, so about 20 km/h is the end. In Acro the rules pilot may lean up to 28° (oval 22.3 s against 26.3 s). With 60 % in the built-in simulator it is 33° in both.
- **Still only a simulator:** no propwash, and wind only as an even push with gusts.

---

<sub>← [Safety net](44-safety-net.md) · [Overview](../README.md#how-this-repo-is-organised) · [Why these parts](22-why-these-parts.md) →</sub>
