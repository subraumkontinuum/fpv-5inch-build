# Test results: what is measured, with pictures

Every comparison of this project in one place. All numbers are in [`data/results.yml`](../data/results.yml), the charts are drawn from it ([`results.py`](../site-tools/diagrams/results.py)).

**Read this first:** the AI results come from simulators. On the real quads only the flights by hand, their logs and the video delay are measured. Nothing here says yet how the AI flies a real quad.

## What we know now

| Question | Answer |
|---|---|
| Does it help to remember the gates? | yes: 58 of 60 flights without a mistake instead of 32 ([chart](#gate-memory)) |
| Can the AI fly without being told where it is? | yes, in the simulator: 60 of 60 flights without a mistake on the same courses; without the filter it does not take off ([how](43-ai-technology.md#own-place-from-the-picture)) |
| Does it cope with the bent picture of an FPV lens? | now it does: 60 of 64 flights, before 0 of 64. It finds out in flight how its camera sits and how much the lens bends ([how](43-ai-technology.md#a-lens-that-bends-lines)) |
| What holds its speed back? | the 30 % stick limit, not its skill: with 60 %, only in the simulator, 17 instead of 25 s a course ([tried](43-ai-technology.md#what-limits-it-now)) |
| What throws a trained network off? | late sticks, hardly anything else ([chart](#late-sticks)) |
| Rules or network? | rules with memory lose the fewest flights; the network is faster on unknown courses ([chart](#gate-memory)) |
| Can it find gates without a colour? | yes, after learning from drawn pictures only; with wind and a broken picture it is still weak ([table](#the-gate-eye)) |
| Can the page hold a whoop in place by the picture? | in the simulator within 39 cm, with a light draught ([chart](#lap-times-and-hold-position)) |
| How fast is a lap on a real race track? | RaceGOW track 1 in 6.8 s, when the pilot knows the track and its place ([table](#racegow-tracks)); by camera alone it has not been flown yet |
| How far are others? | seventeen projects with points and a ranking: [AI drones compared](39-projects-compared.md) |
| Did the simulator fly like the quads? | the whoop did not: it hovers at 20 % throttle, not at the guessed 35 % ([more](#the-flight-model)) |
| How late is the picture? | 59 ms from the camera to the browser ([table](#delays)) |

## Gate memory

![Flights without a mistake, without and with gate memory, in eleven conditions](images/results-memory.png)

- **Without wind** the old pilot was good already; the memory makes it surer and about 10 % faster.
- **With wind** it lost every flight. Now it leans against the push it measures itself.
- **At 20 km/h** half of the flights went wrong, now none. That took one more fix: not faster than it can still get back onto the line of the gate.
- **The whoop** loses half its flights in 4 m/s of wind: at 16° of tilt that is close to what it can hold at all.

![One course from above, wind, broken picture and late sticks: lost after three gates without memory, all ten with it](images/ai-gate-memory.png)

*A course like these from above. Magenta: flown from memory, the gate was not seen for a moment.*

The courses were new to the pilot and were not used while building it: every time a fault was found on a set of courses, the next measurement took fresh ones.

## Late sticks

![Left: what throws the first network off. Right: the network that learned with delays](images/results-late-sticks.png)

The guess had been the size of the gates or the shape of the game window. Both hardly matter. What counts is the time from the decision until the quad moves. The network that learned with delays and gets its own last six stick commands takes 99 ms without a loss; from 132 ms on it is not good enough either. The rules with gate memory fly at 133 ms (12 of 12).

## The gate eye

![Top: drawn pictures it learns from. Bottom: a game it has never seen, magenta is what it takes for a gate](images/ai-gate-eye.png)

| Test | By colour | Gate eye |
|---|---|---|
| Grey gates before a straw-coloured field, 8 gates | 0 | **8** |
| Built-in simulator, unknown courses, nothing in the way | **12 of 12** clean | 7 of 8 |
| the same with wind, broken picture and late sticks | **11 of 12** | 3 of 8 |
| Time for one picture | 3 to 5 ms | 17 to 19 ms |

Where a strong colour is possible, the colour stays the better choice. The eye is for tracks that do not have one, and gets better with real pictures: `label` found the camera angle by itself, 26.7° where 27° was right and 22° had been set.

## Lap times and hold position

![Left: lap times on the oval. Right: hold position, how far the whoop is away](images/results-laps-hold.png)

- **Practising beats the network** since the gate memory: the rules pilot tries, keeps what was faster and clean, and ends at 26.3 s in Angle and 22.3 s in Acro after 10 to 12 tries. It depends on luck.
- **Hold position** has a clear end: flown with the real Meteor75's 4° of tilt (30 % stick), a strong draught pushed it out after 13 s, and the page let go. In a light one it drifts up to 1 m ([numbers](34-ai-pilot.md#hold-position)).

![Practising: lap time over the tries](images/ground-station-practise.png)

## RaceGOW tracks

![The three tracks in 3D with the line through them, coloured by speed](images/racegow-tracks.png)

The line pilot in the built-in simulator, Meteor75, three minutes on each track and in each size. **159 laps, no contact, no crash.** It knows the track and its own place, so this shows what the quad can do there, not what the AI can see.

| Track | Openings of 61 cm | 71 cm | 76 cm |
|---|---|---|---|
| **1**, 12 openings | best lap 6.75 s, three in a row 20.50 s | 7.30 s, 22.22 s | 7.64 s, 23.17 s |
| **2**, 14 openings | 7.74 s, 23.37 s | 8.37 s, 25.31 s | 8.69 s, 26.23 s |
| **7**, 22 openings | 16.90 s, 50.98 s | 19.04 s, 57.21 s | 20.03 s, 60.13 s |

Faster lines were tried too: with a fifth more speed in the bends it began to touch pipes on track 2. More about the tracks: [simulator](41-simulator.md#racegow-tracks).

## The flight model

Since 2026-12-30 both quads in the simulator come from their own blackbox logs. The whoop hovers at **20 %** throttle instead of the guessed 35 % and pulls about 6 times its weight instead of 4.5; the Velox was close already. Three hard throttle punches of the whoop flown again in the model end within 0.06 V of the log. [Table and limits](43-ai-technology.md#the-flight-model).

## Delays

| Step | Time | Where from |
|---|---|---|
| Camera to browser | **59 ms** (47 to 78) | measured with a flashing square, 20 flashes |
| AI looks and decides | 3 to 5 ms, gate eye 17 to 19 ms | measured in the page |
| Waiting for the script in the radio | up to 50 ms, 25 on average | the page sends 30 lines a second, EdgeTX runs the script every 50 ms |
| Radio link | up to 4 ms | 250 packets a second |
| Motors change speed | 24 to 40 ms | blackbox logs |

Together 0.1 to 0.17 s on the real whoop. The longest avoidable part is the wait for the script in the radio.

## Flown on real quads

| Flight | What came out |
|---|---|
| [Velox, 2026-12-27](32-velox-flight-log-2026-12-27.md) | hover 18 % and 117 W, current sensor calibrated |
| [Meteor75, 2026-12-29](36-meteor75-flight-log-2026-12-29.md) | why it drifts (the gyro zero wanders while it warms up), current sensor, motor balance |

## What went wrong on the way

The faults behind these numbers, each with its cause and what helped, are in [lessons learned](43-ai-technology.md#lessons-learned).

## Not proven yet

- The AI on a real quad: first watching only, then with the props off ([three tests](34-ai-pilot.md#three-tests-before-the-first-real-flight)).
- Gate memory and gate eye in the real Liftoff: 5 runs per track ([plan](42-liftoff.md#until-it-flies-cleanly)).
- Training on the homelab GPU: everything so far was learned on two CPU cores.
- The Update tab with the real Pocket and a real quad: so far only with stand-ins inside the browser.
- RaceGOW by camera only, and the gyro display with a real quad on the cable (tested with a stand-in that speaks Betaflight's protocol).
- The simulators have no propwash; wind only as an even push with gusts.

## Measure it again

| Test | What it proves |
|---|---|
| [`memory_test.py`](../site-tools/memory_test.py) `--compare --seeds 201-212` | the table behind the gate memory chart; `--kmh 20`, `--stick 60`, `--craft meteor`, `--pilot policy`, `--eye` for the others, `--draw` for the course from above |
| [`place_test.py`](../site-tools/place_test.py) `--compare --seeds 21-32` | flying without a position: the table; `--wrong 1` with wrong assumptions about the quad, `--sense lens` with a bent picture, `--sense full` with a position, `--draw` for the picture |
| [`gate_eye_test.py`](../site-tools/gate_eye_test.py) | page → pictures → labels; grey gates |
| [`game_test.py`](../site-tools/game_test.py) | you, the AI and all networks on every course; practising |
| [`update_test.py`](../site-tools/update_test.py) | radio files and quad settings: written, compared, taken back, and nothing broken when something goes wrong |
| [`detect_test.py`](../site-tools/detect_test.py) | DJI stream with a real RTMP sender, detection on and off, a video counted, results kept, all blackbox flights; page and command line count alike |
| [`sees_test.py`](../site-tools/sees_test.py) | the small picture *What the AI sees* moves on every kind of course, in every mode, AI on and off, with a camera, on a laptop and a phone; on the pipe tracks its map lies on the camera picture (3 % of an opening's width) |
| [`tracks_test.py`](../site-tools/tracks_test.py) | RaceGOW tracks in two sizes, track files, taking over; gyro over USB with a stand-in for Betaflight |
| [`hold_test.py`](../site-tools/hold_test.py) | hold position with draught, delay and noise |
| [`closed_loop_test.py`](../site-tools/closed_loop_test.py) | picture, steering and throttle as a loop against a stand-in for Liftoff |
| [`gamesim_test.py`](../site-tools/gamesim_test.py) | the training world flies like the page |
| [`flight_model.py`](../tools/flight_model.py) | thrust, motor lag and sag out of your own log |
| [`ai_bridge_test.py`](../site-tools/ai_bridge_test.py), [`mnvr_test.lua`](../site-tools/mnvr_test.lua), [`edgetx_models_test.py`](../site-tools/edgetx_models_test.py) | the pilot always wins: in the bridge, in the radio script, in the radio models |

They run on GitHub with every change ([results](https://github.com/subraumkontinuum/fpv-5inch-build/actions)).

---

<sub>← [The whole loop: every part on one poster](35-system-map.md) · [Overview](../README.md#how-this-repo-is-organised) · [AI drones compared](39-projects-compared.md) →</sub>
