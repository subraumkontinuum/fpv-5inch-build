# The whole project on one page

Everything in one place: open the tools right here, or read from the first screw to the flying AI without changing the page.

**Open now:** [watch the AI fly](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch) · [fly yourself](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play) · [ground station](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html) · [downloads](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest)

## Contents

| | |
|---|---|
| **Overview** | [The whole loop (poster)](#35) · [Test results](#37) · [AI drones compared](#39) · [Plan and open items](#26) |
| **0 · Before you start** | [Tools, materials, screws](#01) · [Regulations](#02) |
| **1 · Velox 5in (self-built)** | [Parts](#03) · [Frame assembly (Manta)](#38) · [Wiring](#04) · [Betaflight](#05) · [Taming the beast](#06) · [Troubleshooting](#07) · [Lessons learned](#08) · [Flight log 2026-12-27](#32) |
| **2 · Argus 5in (self-built)** | [Parts and build](#09) · [Wiring](#10) · [Betaflight](#11) · [First flight and taming dial](#12) · [Troubleshooting](#13) · [Lessons learned](#14) |
| **3 · Meteor75 Pro II (1S whoop)** | [Setup, flying, charging](#33) · [Flight log 2026-12-29](#36) |
| **4 · Radio and video** | [Radio (Pocket)](#15) · [Taming dial](#16) · [Scripted manoeuvres](#31) · [Video](#17) · [Mixed reality (Meta Quest)](#18) |
| **5 · Flying** | [Preflight checklist](#19) · [Field cheat sheet](#20) · [Firmware update 2026.12](#21) |
| **6 · Ground station** | [The page](#30) · [Built-in simulator](#41) · [Liftoff](#42) · [DJI camera, object detection](#40) |
| **7 · AI pilot** | [AI control](#34) · [Safety net](#44) · [How it sees, remembers, learns](#43) |
| **8 · Deep dive** | [Why these parts](#22) · [Signal flow](#23) · [Flight math](#24) · [Noise and filters](#25) |
| **Reference** | [Manuals and datasheets](#27) · [Glossary](#28) · [Hangar (all gear)](#29) |

<sub>Written by `python site-tools/all_in_one.py` from the single docs. Change those, not this page.</sub>

---

## Overview

<a id="35"></a>

### The whole loop: every part on one poster

From the stick to the motor, back through the picture, and through the AI: what belongs to this project and how it hangs together.

[![Line map of the whole project: sticks go through the radio to the motors, the picture comes back to the eyes and to the AI in the browser, the AI steers simulators and later the radio](images/system-map.png)](https://subraumkontinuum.github.io/fpv-5inch-build/images/system-map.svg)

**[Open it with links](https://subraumkontinuum.github.io/fpv-5inch-build/images/system-map.svg)** (click a station to get to its page) · **[Print it, A2](system-map.pdf)**

**How to read it:** a coloured line is what travels, a station is a part or a piece of software. A dot inside: it works on the real thing. Empty: it works in simulators. Dashed: built, not tried yet.

#### Two loops, one quad

- **The pilot's loop:** hands → radio → quad → camera → eyes. It works without a PC.
- **The AI's loop:** the same picture goes to the browser, the AI decides, and its sticks are **added** to the pilot's in the radio. Only while SB allows it, at most 30 %, and any stick of the pilot wins.
- **The simulators** are the same loop without a quad: the built-in one stays inside the page, Liftoff runs beside it and gets its sticks through vJoy.

#### Follow a stick movement (blue)

| Station | What happens | Files | More |
|---|---|---|---|
| Sticks, switches, dial | SA arms, SB picks the mode and lets the AI in, S1 limits the throttle | | [switches](#15-switches-target-layout-every-model) |
| EdgeTX mixer | one model per quad, the dial, the gate for manoeuvres and the AI | [`config/edgetx`](../config/edgetx/README.md), written by [`edgetx_models.py`](../site-tools/edgetx_models.py) | [radio](#15) |
| ELRS transmitter → receiver | 250 packets a second on 2.4 GHz | | [ExpressLRS](#15-step-4-expresslrs-and-binding) |
| Flight controller | Betaflight compares what is wanted with the gyro and drives four motors | [`config/`](../config) per quad | [signal flow](#23-control-path-step-by-step) |
| ESC, motors, props | the slowest step: 24 ms on the Velox, 40 ms on the whoop until they have changed speed | | [flight model](#43-the-flight-model) |

#### Follow a picture (orange)

| Station | What happens | Files | More |
|---|---|---|---|
| Camera → OSD | the flight controller writes battery, mode and timer into the analog picture | [`osd-layout.txt`](../config/shared/osd-layout.txt) | [video](#17) |
| Video transmitter → Skydroid | 5.8 GHz at 25 mW; the receiver turns up as a USB camera | | [channel](#17-finding-the-channel-on-the-skydroid) |
| Phone, PC, Quest 2 | for the eyes | [`fpv_view.py`](../tools/fpv_view.py), [`low_latency_video.ps1`](../tools/low_latency_video.ps1) | [Quest](#18) |
| Browser | for the AI, 59 ms after the camera | [`live_telemetry.html`](../tools/live_telemetry.html) | [ground station](#30) |

#### Follow what the quad reports (green)

| Station | What happens | Files | More |
|---|---|---|---|
| Sensors → flight controller → radio | battery, link, attitude, on the 5" quads also the position | | [telemetry](#15-step-6-telemetry-alarms-and-callouts) |
| Speaker | "battery low", "angle mode", "link" | | [callouts](#15-flight-mode-callouts) |
| Script → USB → bridge | the radio passes it on to the PC | [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua), [`live_telemetry.py`](../tools/live_telemetry.py) | [connection](#30-without-python-open-the-page-directly) |
| Cockpit, flight line, recording | display, map, warnings, where it will be in a moment, replay | [`live_telemetry.html`](../tools/live_telemetry.html) | [Live tab](#30-what-the-live-tab-shows) |

#### Follow the AI (magenta)

| Station | What happens | Script in the page | More |
|---|---|---|---|
| Sees | finds a colour, a marked object, or gates of any colour | `gs-copilot` | [gate eye](#43-the-gate-eye) |
| Names | cars, people and more, each with a number; for the pilot's eyes, the AI does not use it yet (on the poster: *Finds and counts*) | `gs-detect`, `gs-dji` | [object detection](#40) |
| Remembers | where the gates stand and where it is itself, how the wind pushes; or the picture it has to hold | `gs-memory`, `gs-place`, `gs-hold` | [gate memory](#43-gate-memory), [own place](#43-own-place-from-the-picture), [hold position](#34-three-tests-before-the-first-real-flight) |
| Decides | rules, a trained network or hold position; on the pipe tracks a line it knows; an LLM may give orders | `gs-copilot`, `gs-line`, [`mcp_server.py`](../tools/mcp_server.py) | [AI control](#34), [LLM](#34-an-llm-on-top) |
| Limits | 30 %, slow changes, lets go when the picture stands still or a stick moves | `gs-copilot`, [`ai_bridge.py`](../tools/ai_bridge.py) | [safety net](#44) |
| Bridge | to vJoy for Liftoff, or as lines over USB to the script in the radio | [`ai_bridge.py`](../tools/ai_bridge.py), [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) | [Liftoff](#42-setup), [real quad](#34-on-a-real-quad) |

#### Follow what it learns (grey)

| Station | What happens | Files | More |
|---|---|---|---|
| Blackbox → reading the logs | every flight is recorded on board | [`tuning_report.py`](../tools/tuning_report.py), Blackbox tab | [flight logs](#36) |
| Flight model | thrust, motor lag and battery sag out of the logs | [`flight_model.py`](../tools/flight_model.py) | [numbers](#43-the-flight-model) |
| Training | networks copy a teacher in simulators built from that model | [`ai/`](../ai/README.md) | [training](#43-the-networks) |
| Networks | Angle, Acro, cube, late sticks, gate eye | [`ai/models`](../ai/models) | [what they can do](#37) |

The poster is drawn by [`site-tools/diagrams/system_map.py`](../site-tools/diagrams/system_map.py); change it there.

<sub>[↑ contents](#contents) · [this chapter alone](35-system-map.md)</sub>


<a id="37"></a>

### Test results: what is measured, with pictures

Every comparison of this project in one place. All numbers are in [`data/results.yml`](../data/results.yml), the charts are drawn from it ([`results.py`](../site-tools/diagrams/results.py)).

**Read this first:** the AI results come from simulators. On the real quads only the flights by hand, their logs and the video delay are measured. Nothing here says yet how the AI flies a real quad.

#### What we know now

| Question | Answer |
|---|---|
| Does it help to remember the gates? | yes: 58 of 60 flights without a mistake instead of 32 ([chart](#37-gate-memory)) |
| Can the AI fly without being told where it is? | yes, in the simulator: 60 of 60 flights without a mistake on the same courses; without the filter it does not take off ([how](#43-own-place-from-the-picture)) |
| Does it cope with the bent picture of an FPV lens? | now it does: 60 of 64 flights, before 0 of 64. It finds out in flight how its camera sits and how much the lens bends ([how](#43-a-lens-that-bends-lines)) |
| What holds its speed back? | the 30 % stick limit, not its skill: with 60 %, only in the simulator, 17 instead of 25 s a course ([tried](#43-what-limits-it-now)) |
| What throws a trained network off? | late sticks, hardly anything else ([chart](#37-late-sticks)) |
| Rules or network? | rules with memory lose the fewest flights; the network is faster on unknown courses ([chart](#37-gate-memory)) |
| Can it find gates without a colour? | yes, after learning from drawn pictures only; with wind and a broken picture it is still weak ([table](#37-the-gate-eye)) |
| Can the page hold a whoop in place by the picture? | in the simulator within 39 cm, with a light draught ([chart](#37-lap-times-and-hold-position)) |
| How fast is a lap on a real race track? | RaceGOW track 1 in 6.8 s, when the pilot knows the track and its place ([table](#37-racegow-tracks)); by camera alone it has not been flown yet |
| How far are others? | seventeen projects with points and a ranking: [AI drones compared](#39) |
| Did the simulator fly like the quads? | the whoop did not: it hovers at 20 % throttle, not at the guessed 35 % ([more](#37-the-flight-model)) |
| How late is the picture? | 59 ms from the camera to the browser ([table](#37-delays)) |


<a id="37-gate-memory"></a>

#### Gate memory

![Flights without a mistake, without and with gate memory, in eleven conditions](images/results-memory.png)

- **Without wind** the old pilot was good already; the memory makes it surer and about 10 % faster.
- **With wind** it lost every flight. Now it leans against the push it measures itself.
- **At 20 km/h** half of the flights went wrong, now none. That took one more fix: not faster than it can still get back onto the line of the gate.
- **The whoop** loses half its flights in 4 m/s of wind: at 16° of tilt that is close to what it can hold at all.

![One course from above, wind, broken picture and late sticks: lost after three gates without memory, all ten with it](images/ai-gate-memory.png)

*A course like these from above. Magenta: flown from memory, the gate was not seen for a moment.*

The courses were new to the pilot and were not used while building it: every time a fault was found on a set of courses, the next measurement took fresh ones.


<a id="37-late-sticks"></a>

#### Late sticks

![Left: what throws the first network off. Right: the network that learned with delays](images/results-late-sticks.png)

The guess had been the size of the gates or the shape of the game window. Both hardly matter. What counts is the time from the decision until the quad moves. The network that learned with delays and gets its own last six stick commands takes 99 ms without a loss; from 132 ms on it is not good enough either. The rules with gate memory fly at 133 ms (12 of 12).


<a id="37-the-gate-eye"></a>

#### The gate eye

![Top: drawn pictures it learns from. Bottom: a game it has never seen, magenta is what it takes for a gate](images/ai-gate-eye.png)

| Test | By colour | Gate eye |
|---|---|---|
| Grey gates before a straw-coloured field, 8 gates | 0 | **8** |
| Built-in simulator, unknown courses, nothing in the way | **12 of 12** clean | 7 of 8 |
| the same with wind, broken picture and late sticks | **11 of 12** | 3 of 8 |
| Time for one picture | 3 to 5 ms | 17 to 19 ms |

Where a strong colour is possible, the colour stays the better choice. The eye is for tracks that do not have one, and gets better with real pictures: `label` found the camera angle by itself, 26.7° where 27° was right and 22° had been set.


<a id="37-lap-times-and-hold-position"></a>

#### Lap times and hold position

![Left: lap times on the oval. Right: hold position, how far the whoop is away](images/results-laps-hold.png)

- **Practising beats the network** since the gate memory: the rules pilot tries, keeps what was faster and clean, and ends at 26.3 s in Angle and 22.3 s in Acro after 10 to 12 tries. It depends on luck.
- **Hold position** has a clear end: flown with the real Meteor75's 4° of tilt (30 % stick), a strong draught pushed it out after 13 s, and the page let go. In a light one it drifts up to 1 m ([numbers](#34-hold-position)).

![Practising: lap time over the tries](images/ground-station-practise.png)


<a id="37-racegow-tracks"></a>

#### RaceGOW tracks

![The three tracks in 3D with the line through them, coloured by speed](images/racegow-tracks.png)

The line pilot in the built-in simulator, Meteor75, three minutes on each track and in each size. **159 laps, no contact, no crash.** It knows the track and its own place, so this shows what the quad can do there, not what the AI can see.

| Track | Openings of 61 cm | 71 cm | 76 cm |
|---|---|---|---|
| **1**, 12 openings | best lap 6.75 s, three in a row 20.50 s | 7.30 s, 22.22 s | 7.64 s, 23.17 s |
| **2**, 14 openings | 7.74 s, 23.37 s | 8.37 s, 25.31 s | 8.69 s, 26.23 s |
| **7**, 22 openings | 16.90 s, 50.98 s | 19.04 s, 57.21 s | 20.03 s, 60.13 s |

Faster lines were tried too: with a fifth more speed in the bends it began to touch pipes on track 2. More about the tracks: [simulator](#41-racegow-tracks).


<a id="37-the-flight-model"></a>

#### The flight model

Since 2026-12-30 both quads in the simulator come from their own blackbox logs. The whoop hovers at **20 %** throttle instead of the guessed 35 % and pulls about 6 times its weight instead of 4.5; the Velox was close already. Three hard throttle punches of the whoop flown again in the model end within 0.06 V of the log. [Table and limits](#43-the-flight-model).


<a id="37-delays"></a>

#### Delays

| Step | Time | Where from |
|---|---|---|
| Camera to browser | **59 ms** (47 to 78) | measured with a flashing square, 20 flashes |
| AI looks and decides | 3 to 5 ms, gate eye 17 to 19 ms | measured in the page |
| Waiting for the script in the radio | up to 50 ms, 25 on average | the page sends 30 lines a second, EdgeTX runs the script every 50 ms |
| Radio link | up to 4 ms | 250 packets a second |
| Motors change speed | 24 to 40 ms | blackbox logs |

Together 0.1 to 0.17 s on the real whoop. The longest avoidable part is the wait for the script in the radio.

#### Flown on real quads

| Flight | What came out |
|---|---|
| [Velox, 2026-12-27](#32) | hover 18 % and 117 W, current sensor calibrated |
| [Meteor75, 2026-12-29](#36) | why it drifts (the gyro zero wanders while it warms up), current sensor, motor balance |

#### What went wrong on the way

The faults behind these numbers, each with its cause and what helped, are in [lessons learned](#43-lessons-learned).

#### Not proven yet

- The AI on a real quad: first watching only, then with the props off ([three tests](#34-three-tests-before-the-first-real-flight)).
- Gate memory and gate eye in the real Liftoff: 5 runs per track ([plan](#42-until-it-flies-cleanly)).
- Training on the homelab GPU: everything so far was learned on two CPU cores.
- The Update tab with the real Pocket and a real quad: so far only with stand-ins inside the browser.
- RaceGOW by camera only, and the gyro display with a real quad on the cable (tested with a stand-in that speaks Betaflight's protocol).
- The simulators have no propwash; wind only as an even push with gusts.

#### Measure it again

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

<sub>[↑ contents](#contents) · [this chapter alone](37-test-results.md)</sub>


<a id="39"></a>

### AI drones compared

Who else lets an AI fly an FPV drone, and how far is their technology? Seventeen projects, nine questions, points for each answer. The points are **our own judgement** from what the projects write about themselves, not a measurement and not a race.

![Ranking of seventeen projects by technology: for each a row of filled, half and empty circles and a bar with its points](images/projects-ranking.png)

**What it shows (2026-12-31):**

- **The top is no longer only universities.** Sulimo came fifth in the AI Grand Prix, and its whole code is public.
- **Flying for real makes the difference.** The first six have all done it. This project comes right behind them, first of those that fly in a simulator only: 7th place with 13 points.
- **The same quad as here hovers by itself already:** vision-autopilot held a Meteor75 Pro II for more than two minutes on 2026-12-30.
- **One recipe has won through:** a small network finds the *corners* of the gates, a filter works out the place from them and from the sticks already sent, a second small network flies. tAInyPilot, IO-dronez, autonomous-drone and autonomous-fpv-drone-racing all do it like that. This project has the filter in the middle too ([how](#43-own-place-from-the-picture)); instead of corners it uses the edges of the frame.

#### The questions

"Flies for real" counts double, because everything else only shows its worth there. Yes = 2 points, partly = 1, no = 0. Where a project does not say, it gets 0 and a question mark, and the pale part of the bar shows what it could be.

| Question | Meaning |
|---|---|
| flies for real (×2) | the AI has flown a real drone by itself |
| camera only | nothing but the picture and what the drone measures itself; markers on the wall, a position from outside or from the game cost a point. A plan of the gates is allowed |
| learned to fly | a network gives the stick or motor commands and learned that in a simulator |
| learned to see | a network finds the gates or the place; half for colour, optical flow or comparing pictures |
| knows where it is | keeps an estimate of its own movement and place, also with nothing in the picture |
| races gates | full: real gates at racing speed; half: gates in a simulator; empty: hovering |
| measured simulator | full: fitted to measurements of the real drone; half: a simulator with assumed values |
| on board | everything is computed on the drone; half: part of it |
| open | full: the code is public; half: the paper is public, or the code has no licence |

#### The points

The last column holds the answers in the order of the questions above: ● yes, ◐ partly, ○ no, ? not said.

<!-- table: site-tools/diagrams/projects.py -->
| | Project | Points | | The nine answers |
|---|---|---|---|---|
| 1 | [Swift](https://pmc.ncbi.nlm.nih.gov/articles/PMC10468397/) | 19 | beat three human champions in 2022 | `●●●●●●●●◐` |
| 2 | [MonoRace](https://arxiv.org/abs/2601.15222) | 18 | won A2RL 2025, up to 100 km/h, one camera | `●●●●●●◐●◐` |
| 3 | [Sulimo](https://github.com/AIofSauron/sulimo) | 18 | 5th in the AI Grand Prix, 23.92 s; the whole code is public (not for commercial use) | `●●○●●●●●●` |
| 4 | [tAInyPilot](https://www.youtube.com/@saqoosha) | 15 | ten laps of four gates, power loops; technology as two followers describe it | `●●●●●●◐○○` |
| 5 | [AilotFPV](https://www.ailotfpv.com/) | 14 to 16 | a computer beside the course flies the drone | `●●●◐?●●◐○` |
| 6 | [groundbrain](https://github.com/starman-tech/groundbrain) | 13 | 69 take-offs, 30 holds of 20 s and more, 17 landings by itself | `●●○◐●○●○●` |
| 7 | **this project** | 13 | unknown courses by camera alone, without a position; in the simulator | `○●●●●◐●○●` |
| 8 | [EE>>>SWE](https://www.dronecamps.com/news/ai-grand-prix-ohio-autonomous-racing) | 12 to 18 | won the AI Grand Prix on 2026-12-11: 20 gates in 14.62 s | `●●●??●?●○` |
| 9 | [autonomous-fpv-drone-racing](https://github.com/raghav-rathi/autonomous-fpv-drone-racing) | 12 | 1.4 % failed races in 14,336 flights | `○●●●●◐◐○●` |
| 10 | [autonomous-drone](https://github.com/benjaminrisbey/autonomous-drone) | 12 | RaceGOW tracks by camera, ten clean laps in 97 of 100 simulated tries | `○●●●●◐◐○●` |
| 11 | [IO-dronez](https://github.com/harveymoon/IO-dronez) | 12 | gate corners, filter and network after the example of tAInyPilot | `○●●●●◐◐○●` |
| 12 | [air75_raptor](https://github.com/Bhakti-A/air75_raptor) | 11 | network inside Betaflight, markers on the wall | `●◐●○◐○◐◐◐` |
| 13 | [vision-autopilot](https://github.com/premshyam/vision-autopilot) | 11 | since 2026-12-30 with throttle: holds of 138 and 115 s | `●●○◐◐○◐○●` |
| 14 | [haltere](https://github.com/skulitom/haltere) | 10 | a network wired like a fruit fly's brain, finishes one of three races | `○◐●●◐◐◐○●` |
| 15 | [Deep Whoop Racing](https://github.com/AAPPHH/tinywhoop_bc_racing) | 9 to 11 | gate masks like here, 2 billion steps of training | `○●●◐?◐◐○●` |
| 16 | [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot) | 9 | beats every bot in Liftoff on two tracks; knows the track from its file | `○◐●●◐◐◐○◐` |
| 17 | [Subtick Labs](https://subticklabs.tech/) | 8 to 16 | AI Grand Prix finalist by its own words; little about the technology | `●??◐?◐?●○` |
<!-- end of table -->

**How sure is this?** Read on 2026-12-31. Of eight projects the code itself was read (Sulimo, groundbrain, vision-autopilot, air75_raptor, autonomous-drone, autonomous-fpv-drone-racing, haltere, EasyPilot), of the others their pages, of IO-dronez and Deep Whoop Racing copies from 16 December and 22 October. tAInyPilot has no page about its technology: its row follows the two projects that copy its way of working. Subtick Labs says it was in the final of the AI Grand Prix; the [published list](https://www.aiposthub.com/en/ai-grand-prix-autonomous-drone-race-results-are-out-u-s-team-wins-the-championship-taiwanese-competitor-marc-chen-places-8th-en-79c991/) has no team of that name. Know better? [Tell us](https://github.com/subraumkontinuum/fpv-5inch-build/issues), the numbers stand in [`data/projects.yml`](../data/projects.yml), one line per project.


<a id="39-worth-copying"></a>

#### Worth copying

Ideas only, no code was taken over.

| Project | What it does best | Here |
|---|---|---|
| **Swift** | a little flight data from the real drone makes the simulator real enough for a network to beat champions | plan for [Liftoff](#42-until-it-flies-cleanly), stage 3 |
| **MonoRace** | one camera is enough when the network that finds the gates and a model of the drone work together; the small flying network runs on the flight controller itself | the [camera found out in flight](#43-a-lens-that-bends-lines) |
| **Sulimo** | the same program flies in the simulator and on the drone; every start is a dry run without props unless somebody types otherwise | the page only watches until *Steer for real* is ticked |
| **tAInyPilot** | one analog camera and a computer beside the course are enough to race a whoop through real gates | the whole idea: [gate masks](#43-the-networks), the [cube](#41-the-cube) |
| **AilotFPV** | measures its drones first (thrust at speed, motors, battery sag), then trains. Its AI flew track 1 of RaceGOW 6 on a real drone, three laps in 8.94 s | the [measured flight model](#43-the-flight-model), three laps in a row as the score |
| **groundbrain** | a stock whoop and a normal PC: remembers the picture of the floor and plays back the commands that are still on their way | [hold position](#34-hold-position) |
| **vision-autopilot** | the same quad as here; counts a hold only when the motors turn as fast as in a real hover, otherwise the quad was standing on the floor | 6° limit, watching first, the warning about the [1:4 telemetry ratio](#15-step-4-expresslrs-and-binding), motor check before a test |
| **autonomous-drone** | the filter learns in flight how strong its drone is and how late the sticks arrive; the network looks further ahead than the next gate | [own place from the picture](#43-own-place-from-the-picture). **Next:** a network that sees two gates |
| **IO-dronez** | after tAInyPilot: corners, filter, network; lands by itself when it loses the gates | the same filter idea |
| **autonomous-fpv-drone-racing** | most crashes came from flying at the wrong gate; a filter that knows which one is next took them from 10.7 % to 1.4 % | the [gate memory](#43-gate-memory) |
| **Deep Whoop Racing** | gate masks like here, trained with 2 billion steps | **Next:** the coming gate in the mask in another colour than the rest |
| **air75_raptor** | the network runs inside Betaflight on a whoop's own flight controller; position from markers on the wall | no own firmware here |
| **haltere** | flies Liftoff with a network wired like a fruit fly's brain | gate pictures that label themselves, for the [gate eye](#43-the-gate-eye) |
| **EasyPilot** | in the browser an AI learns from five laps of your own within seconds, and you can race your friends' AIs | VSync off in Liftoff. **Idea:** an AI that learns from your own laps |
| **Subtick Labs** | flight between the frames | a network for [late sticks](#43-late-sticks), flight clip |
| [RaceGOW](https://racegow.kwayzu.com/) | not an AI: whoop racing at home with public times | three [tracks in the simulator](#41-racegow-tracks) |

#### Not only the AI

The ranking asks for one thing: how good is the AI that flies? Most of this repo is something else, and there it is broader than the others in this list:

| | Here | Who else has something like it |
|---|---|---|
| Building and setting up the quads | [step by step](../README.md#use-this-for-your-own-quad), three quads and the radio | air75_raptor and Sulimo for their own drone |
| Simulator to fly yourself in the browser | [with your own radio, against the AI](#41) | EasyPilot, with a public leaderboard |
| Ground station | [in the browser, nothing to install](#30) | groundbrain and autonomous-drone, from their own PC |
| Blackbox | [findings in plain words, all flights in one list](#30-all-flights-in-one-list) | autonomous-drone plays them back; [Setpoint](https://github.com/ayougo-bit/setpoint) and [LazyTune](https://github.com/availmedia/LazyTune) give tuning advice |
| Cars and people | [found, followed, counted](#40), live and in videos | groundbrain finds a person, on recordings so far |
| Orders from an LLM | [over MCP](#34-an-llm-on-top) | vision-autopilot, for its tools |

We picked these rows ourselves, so of course they suit us. That is why there are no points for them.

#### The next points for this project

| Step | Points | Where it stands |
|---|---|---|
| Hold position on the real Meteor75, then a gate | up to 4 | works in the simulator with the real picture delay, [test plan](#34-three-tests-before-the-first-real-flight) and safety rules are ready, first test without props. 17 points would be 4th place |
| Computing on board | 1 to 2 | not planned for the whoop (35 g); possible on the Argus |

<sub>[↑ contents](#contents) · [this chapter alone](39-projects-compared.md)</sub>


<a id="26"></a>

### Plan and open items

What comes next, in a sensible order, with everything that is open below. Nothing here blocks flying the Velox or the Meteor75.

#### What blocks what

```mermaid
flowchart LR
  P[Pocket on the page ✓] --> X[AI on the Meteor75<br>props off]
  X --> S[AI on the Meteor75<br>indoors]
  M[Meteor75: drift gone] --> S
  L[Liftoff: tests 2, 4, 5] --> S
  L --> N[Trained network in Liftoff<br>test 6]
  H[Homelab training] --> N
  S --> C[Real cube]
  N --> C
  P --> V[Velox field day]
  B[Velox bench jobs] --> V
  V --> A[Argus first flight]
  P --> K[LLM over MCP<br>test 7]
```

#### Next sessions

| | Session | Where | Time | Done when |
|---|---|---|---|---|
| **1** | **Next:** copy the new radio models and `mnvr.lua` onto the Pocket, hear every [flight mode callout](#15-flight-mode-callouts), props off. Then the [radio test](#34-the-radio-test), battery out | desk | 20 min | "angle mode", "acro mode", "angle mode, auto", and the mode again after "armed"; eight green lines |
| 2 | [Meteor75: drift and sensors](#26-1-meteor75-drift-and-sensors), before it the [new settings](#33-acro-the-new-settings) | room | 1 h | it wanders in changing directions with free sticks |
| 3 | [Ride along](#34-ride-along) through one cardboard frame, recorded | room | 1 h | "Good ride", and the file to look at |
| 4 | [Liftoff with the gate memory](#26-3-liftoff): *Fly through gates*, gate size 4 m | PC | 15 min | 5 runs per track, at least 95 % of the gates |
| 5 | [Homelab training](#26-4-homelab-training) with the Liftoff quad | PC, runs overnight | 1 h | no touch on all courses, then 95 % of the gates in Liftoff |
| 6 | AI on the Meteor75, indoors | room | 1 h | three passes through one gate, every takeover clean |
| 7 | [Velox field day](#26-6-velox) | field, calm day | half a day | GPS Rescue worked, first tuning report |
| later | [Argus](#26-7-argus-5in) · [the real cube](#26-5-the-cube) · [LLM](#26-8-later-and-ideas) | | | |
| any time | [Button Quest](#18-the-button-quest) with the real headset: simulator first | room | 15 min | the big screen stands in the room, the delay is noted |


<a id="26-1-meteor75-drift-and-sensors"></a>

#### 1. Meteor75: drift and sensors

- [ ] Fly one pack with the new [start routine](#33-every-flight) (warm up, gyro zeroed at arming, trim 8 / −20), read the blackbox ([why](#36-why-it-drifts))
- [ ] Check the prop and shaft of the front left motor
- [ ] `ibata_scale = 490`: check against that log, then capacity 680 and used mAh in the OSD
- [ ] Voltage and link quality live on the page with the quad powered
- [ ] Video sometimes noisy: VTX to **B7 = 5847 MHz**, the channel the Skydroid shows (R6 is 4 MHz off), still 25 mW; then antennas and receiver position
- [ ] Order Gemfan 1811 spares
- [ ] Copy the new radio models and `mnvr.lua`, hear every flight mode once ([callouts](#15-flight-mode-callouts))
- [x] Acro with its own rates, in the settings and in the simulator's room (2027-01-02)
- [ ] [Write the new settings](#33-acro-the-new-settings) and check with props off that the rate profile follows SB
- [ ] First Acro: [simulator](#41-acro-with-the-whoop), then outdoors over grass; then look at the log whether the tune needs feedforward
- [ ] **Update tab, first time for real:** radio on USB Storage, choose the card, Flash; battery in and listen: "telemetry okay" and the voltage
- [ ] Update tab with the Meteor75 on USB, props off: *Check the quad*, look at the differences before writing
- [ ] Manoeuvres on the whoop: one from the radio, one from the page


<a id="26-2-ai-on-the-meteor75"></a>

#### 2. AI on the Meteor75

Rules first: at most 30 %, throttle stays with the pilot, any stick takes over ([safety net](#44)).

- [x] Three gaps in the safety net closed: foreign web pages, networks on a real quad, people in the box (2027-01-02, [what it is](#44))
- [ ] **Does the detection see people in the whoop's own picture?** Somebody stands 2, 5 and 10 m in front of the whoop on the table, props off, draw a box around them with *Steer for real* on: it has to stop each time. Until then only toy cars, and nobody in the room
- [ ] **[Radio test](#34-the-radio-test)** with the real Pocket, battery out; then the **Camera test** with the Skydroid picture, props off, SA up
- [x] **Hold position** from the camera picture, in the simulator (2026-12-30): at most 39 cm away in 60 s with a light draught
- [ ] Hold position, test 1: only watching with the Skydroid picture, arrow right 10 times out of 10 ([three tests](#34-three-tests-before-the-first-real-flight)); a flight clip of 30 s in front of a shelf helps
- [ ] Hold position, test 2: props off. Before test 3 arm ten times without props and look in the blackbox whether all four motors start: on another [Meteor75 Pro II](https://github.com/premshyam/vision-autopilot) one was slow in every fourth arming. Test 3: five times 20 s, counted only when the motors turn as in a normal hover
- [x] **Place from the picture, not from the simulator:** a filter that flies the sent sticks ahead and corrects itself at the edges of the gates (2026-12-31, [numbers](#43-own-place-from-the-picture))
- [ ] **First real gate for it:** a flat frame of cardboard or foam in one strong colour, 70 cm outside, 53 cm opening. Fly through it by hand with [Ride along](#34-ride-along), **Record this ride**, and look at the file together. Only then steering
- [x] The lens of the real camera bends lines: the filter finds out by itself how much (2027-01-01, [numbers](#43-a-lens-that-bends-lines))
- [x] For that the page needed: the filter in watching mode with the Pocket's sticks, and a recorder (2027-01-02, [numbers](#43-riding-along))
- [x] Sticks bent like Betaflight does, checked in the real logs: 30 % stick is 4° of tilt, not 10° ([what a stick does](#43-what-a-stick-does))
- [x] The check for people sees them in noisy and dark pictures too, or says that it cannot ([numbers](#44-how-well-it-sees-people))
- [ ] Option: a flow sensor of 1.5 g, so that Betaflight 2026.12 holds the position by itself ([why](#43-what-limits-it-now)). First check with the real board: serial port, weight, firmware
- [x] Memory for the gates: distance from their known size, place kept when they leave the picture (2026-12-30, [numbers](#43-gate-memory)). For the whoop it needs the next point
- [ ] Dry run with the real picture: gate or pink corners found, *pilot agrees* while flying by hand
- [ ] Build one gate: tubes or a hula hoop with pink corners (tape or 3D-printed). Better right away in the size of [RaceGOW](https://racegow.kwayzu.com/): pipes 61 to 71 cm from centre to centre. 20 of them make every track of the season
- [x] RaceGOW tracks 1, 2 and 7 in the simulator, to fly by hand and with a line pilot that knows the track; other tracks as a file (2026-12-31, [how](#41-racegow-tracks))
- [ ] RaceGOW by camera only: train a network with the line pilot as its teacher, like the cube (homelab, `ai/cubesim.py` as the pattern)
- [ ] Tracks 3 to 6: export them from the [track visualizer](https://racegow.geddyv.lt/) or TinyLaps and open them in the simulator
- [ ] Indoors at 15 %, one gate, slow; then 30 %, then two gates


<a id="26-3-liftoff"></a>

#### 3. Liftoff

Set up since 2026-12-28 (`Setup Liftoff AI.bat`; tests 1 and 3 passed). [All tests](#42-tests-in-this-order).

- [x] Ready-made tracks load in the game, gates are orange (2026-12-29)
- [x] First AI flight: takes the gates, not cleanly yet ([notes](#42-when-something-does-not-work))
- [ ] **The network flies Liftoff cleanly**, in stages with a number each ([plan](#42-until-it-flies-cleanly)):
  - [x] 0 late sticks are what the network cannot take (measured in the simulator): a network that can, delay and gates measured in Liftoff, flight clip (2026-12-30)
  - [ ] 1 in the game: VSync off, 1080p window, 5 runs per track, at least 95 % of the gates, no crash
  - [ ] only if 1 misses: 2 measure with `Record Liftoff.bat`, 3 twin and one night of training, 4 a teacher in the game
- [ ] Test 2 seeing (steering off), 4 steering at 15 %, 5 all sticks at 30 %
- [ ] Manoeuvres with the fixed models, one started from the page; **Auto-tune from flight** for the flight line
- [x] Gate eye: a network that finds gates of any colour, trained on drawn pictures; the page saves pictures of the game that label themselves (2026-12-30, [how](#43-the-gate-eye))
- [ ] Gate eye with real pictures: fly 5 minutes on *ai-oval* and *ai-slalom* with **save pictures for training** on, then label and train. After that a track with the game's own gates
- [ ] Liftoff: Micro Drones: does it send the same telemetry?


<a id="26-4-homelab-training"></a>

#### 4. Homelab training

- [ ] CT `whoop-ai` with the GPU, `./homelab.sh` ([how](#43-training-on-the-homelab)); the same with `--mode acro` (today 28.7 s on the oval) and `--world cube`
- [ ] Race the result against the practised AI in the page, then test 6 in Liftoff
- [x] Thrust, motor lag and battery sag from the logs of the real quads ([flight model](#43-the-flight-model), 2026-12-30)
- [ ] Wind, propwash and video noise in the training before a network flies for real
- [ ] The network sees the next two gates, the nearer one marked in the mask


<a id="26-5-the-cube"></a>

#### 5. The cube

- [ ] Ask Saqoosha for his route and lap time, enter it as **to beat**
- [ ] [Build it](#41-building-the-real-cube), fly it by hand, match the simulator, train again
- [ ] Know from picture and gyro which side was passed (the simulator tells it now)


<a id="26-6-velox"></a>

#### 6. Velox

**Bench**

- [ ] VTX to 25 mW with its button; SmartAudio wire onto T2 ([steps](#07-fixing-smartaudio-vtx-control-from-the-fc))
- [ ] JHE42B finder buzzer ([wiring](#04-buzzer-jhe42b-finder-lost-model-beeper)); RP3 antennas at 90°, away from the carbon
- [ ] OSD layout v2 ([`osd-layout.txt`](../config/shared/osd-layout.txt)) with post-flight statistics; Galileo on, compass calibrated
- [ ] Check the Skydroid antenna: RHCP like the VTX

**Field**

- [ ] Two hover packs down to "Battery low", battery 1 cm further back: motor balance, `Capa` against the charger (`ibata_scale = 94`)
- [ ] GPS Rescue at 20–30 m (`gps_rescue_throttle_hover = 1190`), then `gps_rescue_allow_arming_without_fix = OFF`
- [ ] Ground station open (**Save area offline** at home first): flight line bends the right way, Voice, limits circle, home arrow; replay at home
- [ ] STEP and DOUBLET, first [tuning report](#31-tuning-report-from-the-blackbox), the same log in [Setpoint](https://github.com/ayougo-bit/setpoint) to compare; adjust `YAW90`
- [ ] Full-throttle punch with the blackbox on: real top speed and thrust

**Later:** dial further right step by step ([plan](#06-letting-the-beast-out-again-step-by-step)), [Betaflight 2026.12](#21), gyro filter slider 1.2 in Acro, 10 g less wire, photos and a flight video.


<a id="26-7-argus-5in"></a>

#### 7. Argus 5in

- [ ] [Build](#09-build); ask LBA or DMFV whether it counts as privately built (A3)
- [ ] [Betaflight 2026.12](#11), VTX 25 mW, RHCP antenna, bind, shared base configuration, check the radio model
- [ ] First hover, [3-minute hover test](#12) like the Velox, compare the logs
- [ ] [Hold button SE](#12-hold-button-test): `ap_hover_throttle` from the test, [`hold-modes.txt`](../config/argus-5in/hold-modes.txt), GV3 = 1


<a id="26-8-later-and-ideas"></a>

#### 8. Later and ideas

- [ ] LLM: Hermes Agent with Strata on the [MCP server](#34-an-llm-on-top), test 7
- [ ] AI stage 4: own ELRS module on the PC with the Pocket as safety switch; the [gate eye](#43-the-gate-eye) instead of colour
- [ ] Quest 2: latency, range, first hover with a spotter ([phases](#18-test-plan-step-by-step)); receiver mount for the head strap; simulator in the headset
- [ ] First [stream from the Mini 3 Pro](#40-the-camera-of-a-dji-drone) to the page, delay measured; VisDrone on the graphics card, looks a second noted
- [ ] Detection: click an object, the [AI](#34) follows it; GPS position per detection
- [ ] Second 5.8 GHz receiver: object detection on the laptop while flying with the Quest
- [ ] AI that learns from your own laps in the page, to race against (idea from [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot))
- [ ] Page: compare two sessions side by side; map of a blackbox GPS track, coloured by height or speed
- [ ] GitHub release with the three ZIPs

#### Done

| When | What |
|---|---|
| 2026-11-29 | Velox: motors, ESC, flight controller and camera soldered |
| 2026-12-22 | Velox wired and set up |
| 2026-12-24 | First flights far too wild, tamed the same day. Published as this repo |
| 2026-12-26 | One radio concept for all quads, flight math, weights; Skydroid picture in the Quest 2; [object detection](#40) |
| 2026-12-27 | Velox [hover test](#32), current sensor calibrated, base configuration and backup; radio models with dial, callouts and battery warnings; ground station with blackbox, config check, battery log; docs website |
| 2026-12-28 | Flight line, HUD, sessions, replay; Liftoff with the vJoy bridge; AI stages 1, 2, 3, 5 and 6 built; tests on every push |
| 2026-12-29 | Gate flying rebuilt, built-in simulator, practising AI, own networks for Angle, Acro and the cube |
| 2026-12-29 | Meteor75 set up and [flown](#36); Pocket connected to the page ([driver fix](#30-windows-driver-for-the-pocket)), sticks live; video delay measured: 59 ms |
| 2026-12-30 | Network for late sticks, [gate memory](#43-gate-memory), gate eye, flight model from the real logs, hold position in the simulator |
| 2026-12-31 | [RaceGOW tracks](#41-racegow-tracks), live gyro, [Update tab](#30-update-radio-and-quads-from-the-browser), [DJI camera, object detection, video analysis](#40), all flights in one list, seventeen projects compared; the AI flies [without a position](#43-own-place-from-the-picture) |

<sub>[↑ contents](#contents) · [this chapter alone](26-roadmap.md)</sub>

---

## 0 · Before you start

<a id="01"></a>

### Tools and materials

What you need on the bench to build and maintain a 5" quad like this one. Items marked **used here** are part of the Velox [parts list](#03).

#### Soldering

| Item | Why | Note |
|---|---|---|
| Soldering iron, 60 W or more, temperature controlled | the battery pads and XT60 need heat; small pads need control | e.g. a USB-C/DC pen iron |
| Fine conical or small chisel tip | UART and I2C pads | |
| Large chisel tip | battery lead and XT60 | |
| Solder 0.6–0.8 mm, leaded (Sn60/Pb40 or Sn63) | flows easier than lead-free on big pads | ventilate |
| Flux (no-clean, gel) | clean joints on old or oxidised pads | |
| Helping hands or a PCB holder | both hands free | |
| Heat shrink, assorted | insulate joints and unused wires (e.g. compass, VTX 5V out) | |
| Silicone wire 12–14 AWG and 26–30 AWG | battery lead and signal wires | |
| Low-ESR capacitor, 50 V for 6S | absorbs voltage spikes on the battery pads | usually included with the ESC |

#### Checking and safety

| Item | Why | Note |
|---|---|---|
| Multimeter with continuity beep | find shorts before the first power-up | |
| Smoke stopper | limits current on the first plug-in | **used here**: Vifly ShortSafer V2 (XT30/XT60) |
| LiPo charger with balance port | 6S charging and storage mode | **used here**: ISDT 608PD |
| LiPo bag or metal box | charging and storing packs | |

#### Mechanical

| Item | Why | Note |
|---|---|---|
| Hex drivers 1.5 / 2.0 / 2.5 mm | frame and motor screws | |
| Nut driver or prop tool (M5 nyloc) | prop nuts | |
| Medium thread locker (blue) | motor screws into the arms | never on plastic |
| Battery straps and anti-slip pads | battery stays put in crashes | **used here**: Ethix straps |
| Zip ties, Kapton tape, double-sided foam tape | receiver, antennas, GPS mounting | |

#### Screws, nuts and sizes (both quads)

Both quads use the **Manta 5 SE V2 DC** frame, so the hardware is the same. Spare a few of each size in a small box; M3 screws get lost in every crash.

##### Mounting patterns

| What | Pattern | Thread |
|---|---|---|
| Motors | 16 × 16 mm | M3 |
| Flight controller / ESC stack | 30.5 × 30.5 mm (also 20 × 20 mm) | M3 |
| VTX | 20 × 20 mm or 25.5 × 25.5 mm | M2 |
| FPV camera | micro size, 19 mm wide (14–20 mm fits) | M2 side screws |
| Prop shaft (F60 Pro IV and AE2505) | 5 mm | M5 |

##### Frame hardware kit

Counts are in the [parts list](#03-what-is-in-the-kit), and [which screw goes where](#38-which-screw-goes-where) stands in the assembly guide with drawings and photos.

##### Motor screws: the one length that matters

The arms are **6 mm** thick. A motor screw may only reach about **3–4 mm** into the motor base; any longer and it touches the windings and burns the motor.

1. Screw it in by hand without the motor first, with the foot pad under the arm: it should stick out by 3–4 mm, not more. The kit's M3 × 12 are too long without the pad ([why](#38-4-motors-and-foot-pads)).
2. Turn the motor by hand after tightening: it must spin freely, without scraping.
3. **Medium (blue) threadlocker** on motor screws, which sit in metal. None on plastic, none on prop nuts.

##### Nuts, stack and props

| Part | Size | Tool | Note |
|---|---|---|---|
| Prop nuts | **M5 nyloc** (lock nut) | 8 mm nut driver or prop wrench | replace when the nylon ring no longer grips |
| Stack nuts | M3 (nylon or aluminium) | 5.5 mm nut driver or fingers | only snug, the soft mounts must still damp |
| Stack | M3 × 30 countersunk (kit) + rubber grommets | 2.0 / 2.5 mm hex | FC arrow to the front; if mounted turned, set the board alignment in Betaflight |

##### Hex sizes

| Screw | Head | Hex key |
|---|---|---|
| M2 | socket / button | 1.5 mm |
| M3 | button / countersunk | 2.0 mm |
| M3 | socket cap | 2.5 mm |
| M5 prop nut | hex | 8 mm |

##### Connectors and other parts to keep spare

| Part | Size / type |
|---|---|
| Battery connector | XT60 (male on the quad) |
| VTX antenna | MMCX (Velox, TBS Airscrew); Argus antenna per its VTX |
| Battery straps | Ethix, two per quad |
| Props | Gemfan Hurricane 51466 (Velox), HQProp R29 (Argus): always both rotation directions |
| Heat shrink | 3, 5 and 10 mm |

#### Software and computer

| Item | Why |
|---|---|
| Betaflight App (browser or desktop) | configuration, flashing, blackbox download |
| USB-C data cable (not charge-only) | many "no connection" problems are the cable |
| EdgeTX Companion | radio models on the PC ([radio profiles](#15-one-radio-two-quads)) |
| Python 3 with `tools/requirements.txt` | blackbox summary and video viewer |
| Flight simulator (Liftoff, Uncrashed, Velocidrone) | practise with the same rates |

<sub>[↑ contents](#contents) · [this chapter alone](01-tools-and-materials.md)</sub>


<a id="02"></a>

### Regulations (Germany/EU)

Both 5" quads are privately built, over 250 g and without class mark, so both fly in open subcategory **A3**, far from people. The **Meteor75 Pro II** whoop (28 g, camera) is different: registration and insurance yes, but no A3 distances; see [its page](#33-rules).

> **Note on the Argus 5in:** it is built from the parts of an Axisflying Manta5 SE V2 DC. Sold fully assembled, that quad has no class mark and its manual places it outside the open category (A3 is only for class-marked or privately built drones, UAS.OPEN.040 of Regulation (EU) 2019/947). How a build from such parts is classified is not officially defined: have it confirmed by the LBA or a model flying association (DMFV, DAeC).

| Requirement | What to do |
|---|---|
| Registration | Register as an operator with the Luftfahrt-Bundesamt (LBA); put the e-ID legibly on the drone |
| Competency | EU proof of competency A1/A3 (online training and exam with the LBA) |
| Insurance | Drone liability insurance, or through a model aviation association |
| Subcategory A3 | No uninvolved people in the flight area; at least 150 m from residential, commercial and industrial areas |
| Altitude | max. 120 m above ground |
| FPV | A spotter next to you keeps the drone in sight |
| Geo zones | Check the location in the dipul map tool first; no flights over residential properties |
| Radio | VTX max. 25 mW; ELRS 2.4 GHz max. 100 mW |

#### Sources

- [dipul: open category](https://dipul.bund.de/homepage/en/information/categorizing-drone-operations/open-category)
- [UAS operations: subcategories A1–A3](https://uas-operations.bund.de/homepage/en/information/categorizing-drone-operations/open-category/)
- [ADAC: licence, registration and marking (German)](https://www.adac.de/verkehr/recht/verkehrsvorschriften-deutschland/drohnen-fuehrerschein-registrierung/)
- [drohnen.de: EU drone law (German)](https://www.drohnen.de/20336/drohnen-gesetze-eu/)

Not legal advice. Check the current rules with the LBA and on dipul before flying.

<sub>[↑ contents](#contents) · [this chapter alone](02-regulations.md)</sub>

---

## 1 · Velox 5in (self-built)

<a id="03"></a>

### Velox 5in: parts

Most parts came from FPV24. The originally ordered Diatone Mamba M10 Pro GPS was replaced by the HGLRC M100-5883.

#### Drone

| Part | Model | Qty | Function | Price (approx.) |
|---|---|---|---|---|
| Frame | AxisFlying Manta 5 SE V2 DC (deadcat) | 1 | 5" frame, same as the Argus 5in | ≈ 60 € |
| Flight controller | T-Motor Velox F7 SE | 1 | STM32F722, ICM-42688-P gyro, DPS310 barometer, Bluetooth module | ≈ 93 € (stack incl. ESC) |
| ESC | T-Motor Velox V70A 8S 4in1 | 1 | DShot600, bidirectional DShot | in the stack |
| Motors | T-Motor F60 Pro IV 1950 KV V2 (grey) | 4 | propulsion (14 poles) | ≈ 24–32 € each, ≈ 110 € |
| Props | Gemfan Hurricane MCK 51466-3 (V2, 3-blade, 5.1") | 6 packs | 2× CW ("R"), 2× CCW | ≈ 4 € per set of 4 |
| Receiver | RadioMaster RP3 ELRS | 1 | 2.4 GHz, CRSF, LBT 3.3.1 | ≈ 26 € |
| GPS + compass | HGLRC M100-5883 | 1 | M10 GPS, QMC5883 compass (I2C) | ≈ 17 € |
| Video transmitter | TBS Unify Pro32 DP + heat sink | 1 | analog 5.8 GHz, use max. 25 mW | ≈ 50 € |
| Antenna | TBS Airscrew RHCP, MMCX | 1 | VTX antenna | ≈ 25 € |
| Camera | HGLRC L2 | 1 | analog FPV camera | ≈ 22 € |
| Capacitor | low-ESR electrolytic | 1 | at the ESC's XT60 input | ≈ 1 € |
| Battery | CNHL Black Series 1300 mAh 6S 130C | 2 | XT60, 206 g measured | ≈ 28 € each, 56 € |
| Battery strap | Ethix Power Strap 230, green | 1 pack of 4 | battery mount | ≈ 5 € |
| **Total** | | | | **≈ 470 € (≈ 410 € without batteries)** |

*Prices: German shops (mostly FPV24 and Rotorama), December 2026, rounded; they change with sales and stock. Tools and the ground station are not included.*

#### First order (FPV24, 2026-09-28)

The delivery note of the first build, as ordered. Video transmitter, antenna, camera and GPS came separately.

| Qty | Item no. | Item |
|---|---|---|
| 1 | A01020008 | Axisflying Manta 5 SE V2 Deadcat 5" frame kit |
| 2 | 1301306BK | CNHL Black Series 1300 mAh 22.2 V 130C 6S XT60 |
| 1 | ETHIX-PWR-STR-230-GREEN | Ethix Power Strap 230, 4 pcs, green |
| 6 | PMPC51466V2-3B | Gemfan Hurricane MCK 51466-3, 3-blade 5.1" |
| 1 | 10000011418 | ISDT 608PD charger 1–6S 240 W 10 A USB-C PD XT60 |
| 2 | 100639 | Panasonic NCR18650B 3400 mAh Li-ion cell |
| 1 | HP0157-0054-LBT-M2 | RadioMaster Pocket ELRS, transparent grey (LBT) |
| 1 | RP3-ELRS | RadioMaster RP3 ELRS 2.4 GHz nano receiver |
| 4 | TMF-191241K-F60IV-1950-G | T-Motor F60 Pro IV 1950 KV V2, grey |
| 1 | VELOX-F7-V70A-STACK | T-Motor Velox F7 SE + V70A 8S stack |
| 1 | SHORT-SAF-V2 | Vifly ShortSafer V2 smoke stopper XT30/XT60 |


<a id="03-ground-station-and-accessories"></a>

#### Ground station and accessories

| Part | Model | Function |
|---|---|---|
| Radio | RadioMaster Pocket ELRS (LBT), transparent grey | control, EdgeTX |
| Radio cells | Panasonic NCR18650B 3400 mAh, 2 pcs | radio power |
| Video receiver | Skydroid 5.8G OTG (UVC) | video on phone, tablet or PC |
| Charger | ISDT 608PD (1–6S, 240 W, 10 A, USB-C PD, XT60) | LiPo charging |
| Finder buzzer | JHEMCU JHE42B (own battery, 7.4 g) | lost-model beeper, to be fitted |
| Smoke stopper | Vifly ShortSafer V2 (XT30/XT60) | short-circuit protection on first power-up |
| Tool | 8 mm wrench | M5 prop lock nuts |


<a id="03-frame-manta-5-se-v2-dc"></a>

#### Frame: Manta 5 SE V2 DC

From the Axisflying manual in the kit:

| | |
|---|---|
| Wheelbase | 226 mm |
| Props | max. 5.1" |
| Stack mounting | 20 × 20 mm (M3) and 30.5 × 30.5 mm (M3) |
| Max. stack height | 20 mm |
| Motor mounting | 16 × 16 mm, M3 |
| Camera width | 14–20 mm |
| VTX mounting | 20 mm and 25.5 mm (M2) |
| Carbon | T700 |
| Plates | top 2 mm, centre 3 mm, bottom 3 mm |
| Arms | 6 mm |
| Weight | 172 g + 5 g printed parts |

How it goes together, with drawings and photos: [assembling the frame](#38).


<a id="03-what-is-in-the-kit"></a>

##### What is in the kit

| Carbon and frame parts | Qty | Printed and small parts | Qty |
|---|---|---|---|
| Top plate | 1 | GoPro mount | 1 |
| Middle plate | 1 | Beeper bracket | 1 |
| Bottom plate | 1 | GPS mount | 1 |
| Front arm | 2 | Receiver antenna mount | 1 |
| Rear arm | 2 | XT60 male insulator (XT60EW-M) | 1 |
| Protection plate | 1 | Cable sleeve | 4 |
| Camera mount, aluminium (L, R) | 1 + 1 | Buzzer | 1 |
| Foot pad, injection-moulded | 4 | Anti-slip silicone battery strap | 2 |
| Front side plate (L, R) | 1 + 1 | Custom power cable | 1 |
| Rear side plate (L, R) | 1 + 1 | AXIS Panda stickers | 2 |
| Battery anti-slip pad (L, R) | 1 + 1 | | |

| Screws and nuts | Qty |
|---|---|
| M2.5 × 8 countersunk | 2 |
| M3 nylon nut | 4 |
| M3 × 20 aluminium standoff | 4 |
| M3 × 8 button head with washer | 4 |
| M3 × 12 button head | 16 |
| M3 × 6 countersunk | 6 |
| M3 × 10 countersunk | 2 |
| M3 × 12 countersunk | 4 |
| M3 × 16 countersunk | 4 |
| M3 × 30 countersunk | 4 |
| M5 flange nut, stainless | 1 |
| M5 × 20 flat head, stainless | 1 |

**Analog / O4 Lite version** (this build, analog camera): universal 3D-printed tail, 2 O4 Lite camera spacers, 4 each of M2 × 5, M2 × 6 and M2 × 10 button head screws. The kit also lists extras for the DJI O4 Pro (tail, spacers, 4 damping columns, M2 screws) and O3 (tail, 2 spacers, 4 × M1.6 × 8, 4 × M2 × 5); those are not used here.

Useful leftovers: the kit's own **buzzer** (spare; the JHE42B finder is the one to fit), the **GPS mount** and two **silicone battery straps** (the build uses the Ethix straps).

#### Weight

| | Weight |
|---|---|
| **Measured, with battery** | **676 g** |
| **Measured, without battery** (2026-12-27) | **470 g** |
| **Measured, battery** (6S 1300 mAh, 2026-12-27) | **206 g** |
| Expected from the parts | ≈ 649 g |

Above 250 g, so it needs LBA registration and may only fly in subcategory A3.

##### 1. Parts (manufacturer weights)

| Part | Model | Qty | Weight | Share | Source |
|---|---|---|---|---|---|
| Battery | CNHL Black 1300 mAh 6S 130C | 1 | **206 g** (measured; shop says 230 g) | 31 % | own scale, 2026-12-27 |
| Frame | Manta 5 SE V2 DC, incl. printed parts | 1 | **177 g** (172 + 5) | 26 % | Axisflying manual in the kit ([frame data](#03-frame-manta-5-se-v2-dc)) |
| Motors | T-Motor F60 Pro IV 1950 KV, incl. wires | 4 × 33.3 g | 133 g | 20 % | [GetFPV](https://www.getfpv.com/motors/mini-quad-motors/t-motor-f60-pro-iv-motor.html) |
| Props | Gemfan Hurricane 51466 | 4 × 4.1 g | 17 g | 2 % | [GetFPV](https://www.getfpv.com/gemfan-hurricane-51466-propeller-set-of-4.html) |
| ESC | T-Motor Velox V70A 4in1 | 1 | 12 g | 2 % | [Pyrodrone](https://pyrodrone.com/collections/new-products/products/t-motor-velox-f7-se-f722-flight-controller-velox-v70a-se-4-8s-am32-4in1-esc-stack-30x30mm) |
| VTX antenna | TBS Airscrew RHCP MMCX | 1 | 10 g | 1 % | [GetFPV](https://www.getfpv.com/fpv/antennas/tbs-airscrew-5-8ghz-mmcx-antenna-rhcp.html) |
| VTX | TBS Unify Pro32 DP | 1 | 9 g | 1 % | [TBS](https://team-blacksheep.com/products/prod:pro32_dp) |
| Flight controller | T-Motor Velox F7 SE | 1 | 8 g | 1 % | [Unmanned Tech](https://www.unmannedtechshop.co.uk/products/velox-f7-se-v70a-se-stack?fpv=18754) |
| GPS + compass | HGLRC M100-5883 | 1 | 8 g | 1 % | [RaceDayQuads](https://www.racedayquads.com/products/hglrc-m100-5883-gps-module-10th-gen?aff=4) |
| Camera | HGLRC L2 | 1 | 7 g | 1 % | [Rotorama](https://www.rotorama.com/product/hglrc-hglrc-l2-micro) |
| Receiver | RadioMaster RP3, incl. antennas | 1 | 5 g | 1 % | [RaceDayQuads](https://racedayquads.com/collections/all/products/radiomaster-rp3-2-4ghz-elrs-diversity-receiver) |
| **Sum** | | | **≈ 591 g** | | |

##### 2. Small parts (estimated)

| Item | Weight |
|---|---|
| XT60 with 12 AWG battery lead | ≈ 15 g |
| Motor and signal wires, solder | ≈ 12 g |
| Screws, M5 prop nuts | ≈ 10 g |
| Battery strap and anti-slip pad | ≈ 8 g |
| Zip ties, heat shrink, tape | ≈ 5 g |
| Low-ESR capacitor | ≈ 4 g |
| VTX heat sink | ≈ 4 g |
| **Sum** | **≈ 58 g** |

##### 3. Balance

| | Weight |
|---|---|
| Parts | ≈ 591 g |
| + small parts | ≈ 58 g |
| = expected | ≈ 649 g |
| **Measured** | **676 g** (470 g + 206 g battery) |
| Difference | ≈ 27 g |

Battery and frame are now real numbers, so the 27 g sit in the quad itself: wires, solder, screws and tape weigh more than estimated (the small-parts list is a guess).

##### What the numbers show

- **The battery is a third of the quad** (206 of 676 g, measured). It is the biggest lever on agility and flight time.
- **Frame and motors** are another 46 %. All electronics together (FC, ESC, VTX, receiver, GPS, camera) weigh only ≈ 48 g.
- **Easy savings:** shorter wires, no heat sink on the DP VTX (TBS says it needs none). A few grams each.
- **Argus 5in for comparison:** it weighs 448 g without battery (manufacturer), ≈ 678 g with the same pack: practically the same as the Velox ([comparison](#09-specs-and-comparison)).

<sub>[↑ contents](#contents) · [this chapter alone](03-velox-parts.md)</sub>


<a id="38"></a>

### Assembling the frame: Manta 5 SE V2 DC

The frame of the Velox and the Argus, from the bag of parts to the finished quad, with drawings and with photos of the Velox build. Parts and screw counts: [what is in the kit](#03-what-is-in-the-kit).

![All layers of the frame pulled apart: foot pads, bottom plate, arms, motors, middle plate, standoffs, camera plates, ESC, flight controller, video transmitter, top plate](images/build/manta-exploded.png)

> **The printed plan in the kit comes first.** It shows every hole with the screws in colours. The drawings here are our own and simplified: they show the order and the layers, not the exact outline. Where a screw goes is marked below as *maker's text* or *worked out*.

#### Before you start

- **Tools:** hex 1.5, 2.0 and 2.5 mm, 8 mm for the prop nuts, blue threadlocker, soldering iron ([list](#01)).
- **Sort the screws by length first** and lay the kit out next to its list. There are hardly any spares.
- **Carbon conducts.** Nothing with bare metal may touch a plate or an arm: tape under the solder joints, sleeves over the motor wires.
- **All screws by hand first,** tighten only when everything sits, crosswise.
- **Threadlocker** only metal in metal: motors, standoffs, aluminium. Never on plastic or nylon.

#### Nine steps

![Nine drawings: arms, middle plate and standoffs, camera plates, motors, ESC, video transmitter, flight controller and camera, top plate, battery and props. New parts are coloured](images/build/manta-steps.png)

##### 1 to 3: the frame

1. **Arms onto the bottom plate,** logo side down. The two front arms go almost straight out to the sides, the two rear arms are swept back. That is the deadcat: the props stay out of the camera picture.
2. **Middle plate** on top, then the four 20 mm **standoffs** at the back, screwed from below through both plates.
3. **Aluminium camera plates** left and right at the front, and the **buzzer** with its printed bracket. It sits inside, later you do not get there any more.

Before you tighten: all four arms without play, plates flush, nothing under tension.


<a id="38-4-motors-and-foot-pads"></a>

##### 4: motors and foot pads

| | |
|---|---|
| ![Motor on the arm, the wires run in a black sleeve to the body](images/build/velox-motor-on-arm.jpg) | ![Purple foot pad under the motor at the end of the arm](images/build/velox-foot-pad.jpg) |
| *Wires towards the body, in the sleeve from the kit (there are four)* | *The purple pad sits under the arm and protects the end of it* |

**Check the screw length before the first motor goes on.** The screw comes from below through the pad and the 6 mm arm, and only **3 to 4 mm** may go into the motor. Longer screws cut into the windings and kill it.

- The kit has 16 × M3 × 12. 12 mm minus 6 mm arm leaves 6 mm: that only fits **with** the foot pad in between.
- Hold pad, arm and screw together and measure what sticks out.
- Without pads take M3 × 9 or M3 × 10.
- After tightening turn every motor by hand: free, no scraping.

##### 5: ESC and all heavy soldering

![Stack from above: the flight controller is folded forward, under it the ESC on its four long screws with yellow grommets, purple camera plates at the front](images/build/velox-esc-under-fc.jpg)

*Velox: long screws from below, yellow grommets, ESC. The flight controller is still upside down on its harness.*

Four long screws from below, a grommet on each, then the ESC. Now solder what will be covered later: 12 motor wires, battery lead, capacitor ([wiring](#04-power)).

##### 6: video transmitter and battery socket

![Video transmitter with silver heat sink at the back, thick red and black battery leads above it](images/build/velox-vtx-and-power.jpg)

*Velox: transmitter with heat sink behind the stack, the battery leads run over it to the tail*

The transmitter goes into the rear bay (M2, 20 × 20 or 25.5 × 25.5 mm), the battery socket into the tail. **Never power it without its antenna.**

##### 7: flight controller and camera

| | |
|---|---|
| ![Flight controller on top of the stack, four black nylon nuts on yellow grommets, white arrow to the front](images/build/velox-stack.jpg) | ![HGLRC camera between the purple aluminium plates](images/build/velox-camera-cage.jpg) |
| *Arrow to the front (right in the photo), camera plates in front of it* | *Camera between the aluminium plates* |

Harness in, nylon nuts only **snug**: the grommets have to keep damping. Camera between the plates, tilt 15 to 20° for calm flying. If the arrow does not point to the front, set the board alignment in Betaflight.

##### 8: first power-up, then close it

1. Look for solder balls, loose strands, wires under the plates. Measure plus against minus: no short.
2. First battery only through the **smoke stopper**, without props.
3. Check in Betaflight that all sensors, the receiver and the picture are there. Then side plates and top plate.
4. **GPS** on top at the front with nothing over it; the receiver antennas away from carbon, 90° apart.

##### 9: battery, and props last

![The finished Velox from above: battery with two straps lengthwise, blue props, antenna at the tail](images/build/velox-finished-top.jpg)

*The finished Velox: front at the top, arms wrapped in cloth tape, antenna at the tail*

Anti-slip pad on the top plate, battery lengthwise, both straps tight, no cable near a prop. Props only for flying: [which one goes where](#04-power) (picture there), M5 lock nuts with the 8 mm wrench.


<a id="38-which-screw-goes-where"></a>

#### Which screw goes where

| Screw | Qty in the kit | Place | How we know |
|---|---|---|---|
| M3 × 16 countersunk | 4 | from below through both plates into the standoffs | maker's text; 3 + 6 + 3 mm leave 4 mm of thread |
| M3 × 6 countersunk | 6 | 4 × top plate into the standoffs, 2 × aluminium camera plates | maker's text |
| M3 × 30 countersunk, nylon nut | 4 + 4 | stack, from below | worked out: the only long ones, one nut each; seen on the Velox |
| M3 × 12 button head | 16 | motors, four each, with the foot pads | worked out from the count; **measure first** ([step 4](#38-4-motors-and-foot-pads)) |
| M3 × 12 and M3 × 10 countersunk | 4 + 2 | middle plate, rear of the camera plates, buzzer bracket | maker's text names M3 × 12 for these three; exact holes: printed plan |
| M3 × 8 button head with washer | 4 | printed mount at the camera plates | worked out: the older kit used M3 × 10 with washers there |
| M2.5 × 8 countersunk | 2 | battery socket at the tail | worked out: the only M2.5 screws, the socket has two such holes |
| M2 × 5, × 6, × 10 | 4 each | camera, video transmitter | by length, see the printed plan |
| M5 × 20 and flange nut | 1 + 1 | GoPro mount | only M5 screw in the kit |

*Maker's text: installation notes of the previous kit version, [as printed by a dealer](https://rcdrone.top/products/axisflying-deadcat-manta-5-se-dc-frame-for-diy-fpv-dji-o4-pro). The V2 kit has partly other lengths. The maker offers its own plan as a [download](https://axisflying.net/download/) ("MANTA 5 SE V2-DC Frame Instruction Manual").*

#### Changing an arm

1. Battery off, props off. Photograph the wires.
2. Unsolder the three motor wires of this arm at the ESC (or cut them near the motor if there is enough length).
3. Take out the screws of this arm from below; loosen the neighbours only as far as needed.
4. New arm in, all screws by hand, tighten crosswise with threadlocker.
5. Motor on with the same screws, check the length again. In Betaflight without props: does the right motor turn, in the right direction?

Front and rear arms are different. The kit lists only these two kinds, two of each, so left and right should be the same part. Velox and Argus use the same arms.

#### Still missing

- [ ] Photos of the empty frame: the Argus gets built from the same kit, every step photographed
- [ ] Check the *worked out* screws against the printed plan

The drawings come from [`site-tools/diagrams/manta.py`](../site-tools/diagrams/manta.py).

<sub>[↑ contents](#contents) · [this chapter alone](38-manta-assembly.md)</sub>


<a id="04"></a>

### Velox 5in: wiring

All peripherals connect directly to the FC. TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The full schematic is in [hardware/velox-5in/wiring-diagram.html](../hardware/velox-5in/wiring-diagram.html).

![Velox wiring schematic](images/velox-wiring-schematic.png)

![Velox system overview](images/system-overview.png)

#### UART assignment

| UART | Device | Pads |
|---|---|---|
| USB VCP | Configurator | USB-C |
| UART1 | MSP (spare, reserve for a USB-UART adapter) | T1 / R1 |
| UART2 | VTX SmartAudio (unused) | T2 |
| UART3 | ELRS receiver RP3 (CRSF) | T3 / R3 |
| UART5 | GPS | T5 / R5 |
| UART6 | Bluetooth module (MSP) | internal |
| I2C | compass inside the GPS | SDA / SCL |

#### Wires per device

##### Receiver RadioMaster RP3

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R3 |
| Green | RX | T3 |
| Red | 5V | 5V |
| Black | GND | G |

##### GPS HGLRC M100-5883

| Wire | Signal | FC pad |
|---|---|---|
| Yellow | TX | R5 |
| Green | RX | T5 |
| Red | VCC | 5V |
| Black | GND | G |
| White | SDA (compass) | SDA |
| Purple | SCL (compass) | SCL |

![Compass pads](../hardware/velox-5in/images/fc-compass-pads.jpg)

##### Video transmitter TBS Unify Pro32 DP

| Wire | Signal | FC pad |
|---|---|---|
| Red (2-pin plug) | VIN 7–26 V | P (bridged to 12V) |
| Black (2-pin plug) | GND | G |
| Yellow (3-pin plug) | Video | VO |
| Black (3-pin plug) | GND | G |
| Green | assumed SmartAudio | T2 (unused) |
| White | SA/CRSF RX or CRSF TX | insulated |
| Red (3-pin plug) | 5V output | insulated |

SmartAudio does not respond ("Device ready: off"). White is probably the correct wire. Channel and power are set directly on the VTX for now; the fix is described in [Troubleshooting](#07-fixing-smartaudio-vtx-control-from-the-fc).

##### Camera HGLRC L2

| Wire | Signal | FC pad (socket "CC CAM G P") |
|---|---|---|
| Red | VCC | CP |
| Black | GND | G |
| Yellow | Video | VI |


<a id="04-power"></a>

##### Power

![Frame top view: motor order and prop direction](images/velox-frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60, capacitor in parallel at the ESC |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor |

#### Solder bridges

![Camera and VTX pads](../hardware/velox-5in/images/fc-camera-pads.jpg)

| Bridge | Location | Setting |
|---|---|---|
| VTX voltage | left, next to T2 R2 VO G P | middle + **12V** |
| Camera voltage | bottom right, above "CC CAM G P" | middle + **5V**, not BAT |


<a id="04-buzzer-jhe42b-finder-lost-model-beeper"></a>

#### Buzzer: JHE42B finder (lost-model beeper)

**First choice: JHEMCU JHE42B Finder** (bought 2026-09-30). It has its own small battery, charges from the FC and **keeps beeping when the flight battery is gone** (ejected in a crash or unplugged): 110 dB plus a white LED, 30 s after the FC loses power. 7.4 g, 25 × 17 × 17 mm.

| Finder wire | FC pad |
|---|---|
| green | **BZ−** |
| red | **5 V** (the BZ+ pad, or any 5 V pad) |
| black | **GND** |

Check the print next to the pads on your board before soldering. In the Betaflight target of the Velox F7 SE the beeper sits on pin PC13 and is inverted, the usual layout for a BZ+/BZ− pair: the FC switches BZ− to ground.

1. Tin the pads and the wire ends (the finder comes with a 3-pin 1.0 mm lead), solder each in 1–2 s, no bridge to neighbouring pads.
2. Mount the finder at the rear with double-sided tape or a zip tie, away from the props; the button must stay reachable.
3. Plug in a battery through the smoke stopper: **red LED on = charging, off = full.** Flip **SC down**: it beeps like a normal buzzer.
4. Unplug the battery: after **30 s** it starts the alarm on its own. **Hold the button for more than 2 s** to stop it. (Expect this after every flight once it is charged; unplug, then press the button.)
5. Paste [`config/velox-5in/buzzer.txt`](../config/velox-5in/buzzer.txt) in the CLI: signal loss, low battery, arming and GPS status beep; no beeping on USB at the desk.

**Use:** quad lost with the battery still in: flip **SC down**. Battery gone: the finder beeps by itself after 30 s. After a signal loss it also beeps once failsafe has disarmed the quad.

**Spare:** the 2-wire buzzer from the Manta kit (red to BZ+, black to BZ−) works as a plain buzzer, but goes silent without the flight battery. Keep it as a replacement.

#### Notes

- SCL/SDA sit right next to the **BOOT button**. Keep solder and wires off the button, or the FC boots into the bootloader (red LED only).
- Solder ground connections cleanly. A loose GND was most likely the cause of the early USB dropouts.
- Do not remove the Bluetooth module. It uses UART6 and allows configuration from a phone.

<sub>[↑ contents](#contents) · [this chapter alone](04-velox-wiring.md)</sub>


<a id="05"></a>

### Velox 5in: Betaflight configuration

Firmware: Betaflight 4.5.1 (target TMOTORVELOXF7SE). Configurator: Betaflight App 2026.6 (desktop or app.betaflight.com in Chrome/Edge).

The setup is tuned for a beginner: always Angle, 30° tilt, no Airmode. Since 2026-12-27 the throttle and stick taming is on the radio's taming dial ([way C](#16)); everything else on this page stays in Betaflight. Why, the exact values and how to raise them step by step: [Taming the beast](#06). The full CLI backup is in [config/velox-5in/betaflight-4.5.1-diff.txt](../config/velox-5in/betaflight-4.5.1-diff.txt).

#### Ports

| UART | Configuration/MSP | Serial RX | Sensor | Peripheral |
|---|---|---|---|---|
| USB VCP | on | | | |
| UART1 | on | | | |
| UART2 | | | | VTX (TBS SmartAudio) |
| UART3 | | on | | |
| UART5 | | | GPS 57600 | |
| UART6 | on (Bluetooth) | | | |

#### Configuration

- Receiver: serial, CRSF
- ESC protocol: DShot600, bidirectional DShot on, 14 motor poles
- Motor direction reversed (props-out)
- Features on: GPS, telemetry, OSD, LED strip, channel forwarding, servo tilt
- **Airmode off**
- Gyro alignment CW 180°, accelerometer calibrated

#### Sensors

| Sensor | Status |
|---|---|
| Gyro/accelerometer ICM-42688-P | on |
| Barometer DPS310 | on |
| Magnetometer (compass in the GPS) | connected; see below to enable |

##### Enabling the compass

1. **Sensors** tab → turn on **Magnetometer** → save (reboots).
2. Check on the Setup tab that "MAG" is detected.
3. **Calibrate:** Setup → "Calibrate magnetometer", then rotate the quad in every direction for 30 seconds (away from metal and battery leads).
4. **Check alignment:** point the quad north; the heading on the Setup tab should read about 0°. Otherwise adjust the magnetometer alignment.
5. On Betaflight 4.5.1 the compass only adds a heading. It becomes useful with Position Hold in newer firmware (see the [roadmap](#26)).

A badly calibrated compass can disturb GPS Rescue. If in doubt, leave it off.

#### Modes

| Mode | Channel | Range | Pocket switch |
|---|---|---|---|
| ARM | AUX1 | 1575–2100 | SA |
| ANGLE | AUX2 | 900–2100 (always on) | SB |
| GPS RESCUE | AUX4 | 1625–2100 | SD |
| FLIP OVER AFTER CRASH | AUX3 | 1300–1700 | SC middle |
| BEEPER | AUX3 | 1825–2100 | SC down |

HORIZON is removed. **SC must be up before takeoff**, otherwise turtle mode is active.

#### Failsafe and GPS Rescue

| Setting | Value |
|---|---|
| Stage 2 procedure | GPS Rescue |
| Failsafe switch action | Stage 1 |
| Altitude mode | max altitude, initial climb 10 m |
| Minimum satellites | 8 |
| Arm without GPS fix | **on** (turn off after testing Rescue) |
| Rescue hover throttle | 1275 (log suggests 1190) |

#### Rates and throttle (rate profile 1)

| Setting | Value |
|---|---|
| Rates type | Actual |
| Center sensitivity roll / pitch / yaw | 40 / 40 / 70 |
| Max rate | 670 °/s |
| Expo | 0 |
| Throttle limit | scale, **50 %** (OFF once the radio's taming dial is active) |
| Throttle mid | **0.37** (matched to hover point) |
| Throttle expo | **0.5** |

#### PID profile 1

- PIDs and filters at defaults, all sliders 1.00
- Angle limit: **30°**
- Angle strength: 50

#### Battery and current

| Setting | Value |
|---|---|
| Cell voltage min / max / warning | 3.3 / 4.3 / 3.5 V |
| Capacity | 1300 mAh |
| OSD capacity alarm | 1000 mAh |
| Voltage scale | 110 |
| Current scale | **94** since 2026-12-27 (was 200 and read about half; calibrated with the charger, see [flight math](#24-7-current-sensor-calibration)) |


<a id="05-blackbox-record-download-evaluate"></a>

#### Blackbox: record, download, evaluate

Same on both quads (Velox 128 MB flash, Argus 16 MB). Log rate 1/4 (2 kHz), set by the [base configuration](../config/shared/base-both-quads.txt).

1. **Before the session:** battery on, USB. For a test flight paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) in the CLI first (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, `save`): 4 kHz with the raw gyro, for the [noise analysis](#25). Then Blackbox tab → **Erase flash**, so the flash holds only the new flights.
2. **Fly.** Each arm–disarm becomes its own log inside the file.
3. **Download:** battery on, USB, Blackbox tab → **Activate Mass Storage Device**. The FC shows up as a USB drive; copy the `.BBL` file(s) to the PC, then eject the drive (the FC reboots). Fallback if the drive does not appear: **Save flash to file** (slower).
4. **Quick summary:** `python tools/bbl_summary.py LOG00001.BBL` gives hover throttle, voltages and current (needs `blackbox_decode`, see the tool's header). After [tuning manoeuvres](#31): `python tools/tuning_report.py LOG00001.BBL` for step response, frequency response and hints.
5. **Look at it:** open the file in the [Betaflight Blackbox Explorer](https://blackbox.betaflight.com/) (in the browser), or send it for evaluation together with start voltage, landing voltage and the mAh the charger put back.
6. **Erase flash** again once the file is safe on the PC.

#### OSD

Font uploaded. Layout v2 (2026-12-26), ready to paste: [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt).

![OSD layout v2 preview](images/osd-preview.png)

```
|                              |
| LQ100        S12      3.92V  |
| 420mA                ^ 45m   |
| A12m                  32kh   |
|                              |
|                              |
|            -+-               |
|                              |
|                              |
| T38%                         |
| ANGL                  02:14  |
|         LAND NOW             |
|                              |
```

| Where | Element | Why |
|---|---|---|
| top row | link quality, GPS satellites, cell voltage | "is everything still fine?" at one glance |
| left | mAh, altitude, throttle | throttle doubles as **dial indicator**: with the radio scaling it tops out at the dial's value (50 % fully left) |
| right | home arrow and distance, speed, armed time | the way back and the clock |
| bottom | flight mode, warnings | |
| centre | crosshair only | free view |

Changes from layout v1: RSSI dBm hidden (duplicates link quality); altitude, GPS speed and throttle added; one character margin on every side, because the HDMI Link window in the Quest and some screens crop the edges.

**Alarms:** 3.5 V per cell warning, 3.3 V critical, link quality below 70, altitude above 100 m, distance above 300 m, armed time 4 min. The mAh value and the 1000 mAh alarm are meaningful only after the [current calibration](#24-7-current-sensor-calibration).

**Post-flight statistics** (OSD tab → Statistics, tick): minimum battery, maximum current, used mAh, maximum speed, maximum altitude, maximum distance, armed time, minimum link quality.

The layout uses rows 0–12 (NTSC height). With a PAL camera there are three more rows; the bottom elements then sit a little higher than the edge, which is fine.

#### Video transmitter

VTX table with 5 bands (A, B, E, F, R) and one power level (25 mW). Set to R4 = 5769 MHz. Because SmartAudio does not respond, this does not reach the VTX. Channel and power are set with the button on the VTX.

#### DShot beacon

No buzzer fitted. Beacon tone 1, **RX_LOST** and **RX_SET** on: the motors beep on signal loss and via the beeper switch (SC down). A JHE42B finder buzzer with its own battery is ready to fit ([wiring and settings](#04-buzzer-jhe42b-finder-lost-model-beeper)).

#### Operating rules

- The FC reboots after every save. If only the red LED is lit afterwards, unplug everything and wait.
- Over Bluetooth, only change single values in the GUI. **Never save when fields are empty or show 0.**
- CLI, backups, blackbox download and flashing over USB only.

<sub>[↑ contents](#contents) · [this chapter alone](05-velox-betaflight.md)</sub>


<a id="06"></a>

### Velox 5in: taming the beast

The first start went wrong in the most instructive way. Out of the box, a 5" quad on 6S is a race machine, not a trainer: about 10 : 1 thrust-to-weight and up to 150 km/h ([flight math](#24)). Seven settings turned it into something a beginner can hover, steer and land.

> **Where the limits live now:** this page documents the Betaflight values that tamed the quad on 2026-12-24. Since 2026-12-26 the throttle and stick limits are managed on the radio with the taming dial S1 ([way C](#16)); `angle_limit`, `thr_mid`, `thr_expo` and Airmode off stay in Betaflight (`thr_mid` then becomes 19). These tame values are also the default of the shared [base configuration](../config/shared/base-both-quads.txt) for both quads.

#### The first start: an untamable monster

On 2026-12-24 the quad flew for the first time with Betaflight's default rates and full power. It was far too radical:

- **Brutal acceleration.** A touch of throttle shot it upwards. Full stick drew up to **139 A**, and the pack sagged to **3.1 V per cell**.
- **Partly in Acro.** With switch SB fully up the quad was in Acro mode: no self-levelling, so every small stick input kept it tilted until corrected.
- **Tilt and flip.** In Angle mode it could tilt to 60°, which on 6S means a sprint across the field within a second.
- **Bouncing landings.** Airmode kept the PID loop working on the ground, so the quad hopped instead of settling.
- **Shaky hands.** After the first packs the pilot's hands were shaking more than the quad.

Four flights, all short, none controlled. Verdict from the blackbox: a monster that does exactly what it is told, far too fast.

#### What tamed it

| Setting | Default (4.5.1) | Beginner | What it does |
|---|---|---|---|
| ANGLE mode | on a switch | **always on** (AUX2 900–2100) | Self-levelling: let go of the right stick and it rights itself |
| HORIZON / Acro | on SB | **removed** | No way to fall into Acro by accident |
| `throttle_limit_type` / `throttle_limit_percent` | OFF / 100 | **SCALE / 50** | Full stick = half the power, spread over the whole stick travel |
| `angle_limit` | 60° | **30°** | Maximum tilt halved, so top speed is much lower |
| `roll_rc_rate` / `pitch_rc_rate` | 7 (70°/s centre) | **4 (40°/s)** | Calmer response around the stick centre |
| `thr_mid` | 50 | **37** | Throttle curve centred on the real hover point (37 % stick, from the blackbox) |
| `thr_expo` | 0 | **50** | Finer throttle around hover, less jumping up and down |
| Airmode | on | **off** | No bouncing on landing; motors idle when the throttle is down |

![Blackbox before and after](images/blackbox-before-after.png)

*Blackbox, 30 s each: the first start (orange) spikes to 60 % motor output and over 60 A (current reading uncalibrated), sagging the pack to 3.4 V per cell; the tamed quad (blue) hovers steadily at about 18 % motor output.*

Result on the next session: 6.7 minutes continuously in Angle, a steady hover at about 37 % stick and about 19 % motor output, and calm landings. Details are in [07-velox-troubleshooting.md](#07).

#### Copy-paste CLI (Betaflight 4.5)

Paste into the CLI tab and press Enter. The quad saves and reboots.

```
feature -AIRMODE
aux 1 1 1 900 2100 0 0
aux 2 0 0 900 900 0 0

profile 0
set angle_limit = 30

rateprofile 0
set thr_mid = 37
set thr_expo = 50
set roll_rc_rate = 4
set pitch_rc_rate = 4
set throttle_limit_type = SCALE
set throttle_limit_percent = 50

save
```

`aux 1` puts ANGLE on AUX2 over the full range, so it is always on. `aux 2` clears the old HORIZON slot. Check the Modes tab afterwards: ANGLE must be yellow whatever position SB is in.

`thr_mid` is specific to this quad. For another build, read the hover stick from a blackbox log ([tools/bbl_summary.py](../tools/bbl_summary.py) prints `hover_stick`) and set `thr_mid` to that percentage.


<a id="06-letting-the-beast-out-again-step-by-step"></a>

#### Letting the beast out again, step by step

Turn the taming dial a little further only after a few relaxed packs at the current position. The dial S1 on the radio sets throttle and stick travel stepless ([setup](#16)); raise `angle_limit` in Betaflight alongside:

| Dial S1 | Throttle | Stick travel | `angle_limit` (Betaflight) | Mode plan (you change it in Betaflight) |
|---|---|---|---|---|
| fully left (now) | 50 % | 60 % | 30° | Angle always |
| a quarter | ≈ 62 % | 70 % | 40° | Angle always |
| middle | 75 % | 80 % | 50° | Angle always |
| three quarters | ≈ 88 % | 90 % | 60° | when ready: Angle on a switch, Acro practised in the simulator first |
| fully right | 100 % | 100 % | – | later: Acro with Airmode on, for freestyle |

**The dial never changes the flight mode.** It only scales throttle and stick travel. The quad stays in Angle at every dial position, also fully right, because Angle is always on in the [base configuration](../config/shared/base-both-quads.txt). The last column is the training plan: moving Angle onto a switch and switching Airmode on are deliberate changes in Betaflight, made only when you are ready.

`thr_expo` stays. `thr_mid` changes once, from 37 to **19**, when the throttle limit moves to the radio: Betaflight then sees the scaled signal ([why](#16-4-betaflight-the-unlock)).

#### Lessons

- **A 6S 5" is not a trainer.** Start tamed and raise the limits, never the other way round.
- **Practise in a simulator first** (Liftoff, Uncrashed, Velocidrone), with the same rates as the real quad.
- **Know your disarm switch blind.** It is the only real emergency stop.
- **Land at 3.5 V per cell.** The first session went down to 2.9 V, which damages the pack.
- **Fly the blackbox.** One log showed the hover point, the Acro phases and the current peaks better than any feeling.

<sub>[↑ contents](#contents) · [this chapter alone](06-velox-taming-the-beast.md)</sub>


<a id="07"></a>

### Velox 5in: troubleshooting and findings

Most problems came from settings or a poor ground connection, not from faulty hardware.

#### Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| USB drops, red LED only, Code 43 | FC stuck in bootloader after reboot; likely loose GND, possibly BOOT button pressed | Re-soldered GND; keep wires off the BOOT button; wait after reboot, battery first |
| Firmware flash fails | DFU device not recognised (Code 43) | Stayed on 4.5.1; test DFU detection before trying again |
| Zadig warning | driver replaced on the wrong device | Only "STM32 BOOTLOADER" (0483:DF11) gets WinUSB, never the flight controller's COM port (0483:5740). The Pocket is a case of its own: [driver fix](#30-windows-driver-for-the-pocket) |
| RXLOSS, no channels | receiver not bound or bound wrong | Reset RP3 via WiFi and rebound |
| Half-loaded tabs over Bluetooth | unstable BLE link | Do not save, reconnect; important changes over USB |
| Grey "UUUU" image | camera unpowered, OSD font missing | Camera bridge to 5V, font uploaded |
| GPS icon red, 0 satellites | tested indoors | 7–9 satellites outdoors; wiring is correct |
| Motors rev up without props | control loop (I-term, Airmode) with no load | Normal; test briefly on the ground, then disarm |
| Quad far too aggressive | partly flown in Acro (SB fully up), full power | Angle always on, throttle 50 %, angle 30°, center 40 ([details](#06)) |
| Bounces on landing | Airmode keeps regulating on the ground | Airmode off, disarm right after touchdown |
| Odd transition hover/descend | hover at ~37 % stick, curve center at 50 % | Throttle mid 0.37 |
| SmartAudio "Device ready: off" | green wire on T2 probably wrong | VTX set by button for now; fix: [step by step](#07-fixing-smartaudio-vtx-control-from-the-fc) |
| Drift while hovering | no position hold; indoor recirculation | Fly outdoors; calibrate accelerometer on a level surface |
| Does not lift off, motors drift far apart, roll I-term climbs in a straight line | props on the wrong motors (2026-12-27) | Disarm, check props against motor direction ([below](#07-checking-prop-direction)) |
| Arming callout, but motors do not spin | Betaflight refused to arm; the radio speaks on SA regardless | Look at the reason: Setup tab "Arming disable flags", or `FM` = `!ERR` in the radio telemetry; refused arms leave no blackbox log |
| mAh counter far too low | current scale 200 not matched to the V70A | Fixed 2026-12-27: `ibata_scale = 94` ([calibration](#24-7-current-sensor-calibration)) |
| Ground station page: "Failed to open serial port" | the Windows driver for the Pocket did not start, or another program holds the port | [connection problems](#30-connection-problems) |

#### Blackbox logs from 2026-12-24

Before/after comparison as a chart: see [Taming the beast](#06).

**First flights (old settings):** four flights partly or fully in Acro, current peaks up to 139 A logged (sensor not yet calibrated then), voltage sag to 3.1 V per cell.

**Second session (beginner settings):** 6.7 minutes continuously in Angle.

| Measurement | Result |
|---|---|
| Hover stick | 1365–1390 (~37 %) |
| Motor output at hover | ~19 % |
| Battery at start | 23.0 V = 3.83 V/cell (storage charge, about half full) |
| Battery at end | down to 17.5 V under load (2.9 V/cell, too low) |
| GPS | 7–9 satellites |
| Vibration | unremarkable |
| mAh counter | 246 mAh logged for ≈ 650 mAh used: current sensor read far too low (calibrated on 2026-12-27) |

Analysed with [tools/bbl_summary.py](../tools/bbl_summary.py).


<a id="07-fixing-smartaudio-vtx-control-from-the-fc"></a>

#### Fixing SmartAudio (VTX control from the FC)

**Status:** not working ("Device ready: off"). Channel and power are set with the VTX button, so flying is not affected. With SmartAudio working, the VTX channel and power can be changed from the OSD menu or the Betaflight app, and the VTX can start in pit mode on the bench.

**Most likely cause:** the wrong VTX wire is on T2. The Unify Pro32 DP has a 7-pin JST-GH harness; the pinout is a drawing in the [TBS manual](https://team-blacksheep.com/media/files/tbs-unify-pro32-manual.pdf), not printed on the cable. The green wire was assumed to be SmartAudio; the white wire is the other candidate.

**Step by step** (props off, battery for power, USB for the app):

1. **Find the SmartAudio pin in the manual.** Open the pinout drawing of the *PRO32 HV / DP* and note which harness position is SmartAudio. Follow that position to the wire colour on your harness.
2. **Only one wire on T2.** Desolder the current green wire from T2 and insulate it. Solder the SmartAudio wire (per step 1) to **T2** (UART2 TX). SmartAudio is a one-wire, half-duplex line: TX pad only, nothing on R2.
3. **Never connect the 5 V output** of the VTX harness to anything but the camera, and never two outputs to one pad.
4. **Betaflight Ports tab:** UART2 → Peripherals = **VTX (TBS SmartAudio)**, nothing else on UART2. Save.
5. **VTX table:** must be loaded (Video Transmitter tab, bands A, B, E, F, R; power level 25 mW). Already done on this quad.
6. **Power cycle with battery** (USB alone does not power the VTX). Wait 10 s, then open the **Video Transmitter** tab: *Device ready: yes* means it works.
7. **Test:** set R4 / 25 mW in the tab, save, check on the Skydroid that the picture stays on 5769 MHz.
8. **Still "off":** swap to the other candidate wire (only one on T2 at a time), repeat 4–7. If neither works, check the T2 joint with a multimeter (continuity from the pad to the VTX connector pin).
9. **Last resort:** keep using the button menu (hold 3 s for the menu; red LED = item: 1 channel, 2 band, 3 power; blue LED = value).

Do not change the VTX power above 25 mW; that is the legal limit in Germany.


<a id="07-checking-prop-direction"></a>

#### Checking prop direction

Props-out: front right and rear left spin clockwise ("R" props), front left and rear right counter-clockwise. **Blow test:** push a pen through the hub, label up, blow from above; the prop turns in its working direction.

<sub>[↑ contents](#contents) · [this chapter alone](07-velox-troubleshooting.md)</sub>


<a id="08"></a>

### Velox 5in: lessons learned

Everything that went wrong or surprised us during the build and the first flights, in one place, with the fix. Details are in the linked docs.

#### Build and wiring

| Lesson | What happened | Do this |
|---|---|---|
| **Ground is everything** | USB kept disconnecting, the FC hung in the bootloader (red LED only) after reboots | Check every GND joint first; a reflowed ground fixed it ([troubleshooting](#07)) |
| **Solder bridges decide the voltage** | No camera picture until the camera pads were bridged to 5V; the VTX pads are bridged to 12V | Read the FC's voltage-select pads before powering anything ([wiring](#04)) |
| **Plan every wire up front** | The compass (SDA/SCL) was forgotten at first and added later | List I2C, UART and power for every part before soldering |
| **SmartAudio is optional** | VTX control never answered on T2, but picture and OSD worked | Set channel and power with the VTX button; leave the wire for later |
| **Smoke stopper on first power-up** | – | Always use one for the first battery plug-in after soldering |

#### Betaflight and radio

| Lesson | What happened | Do this |
|---|---|---|
| **Radio off = fake mode states** | The Modes tab showed turtle as active because all channels sat at 1500 | Check modes only with the radio on and bound |
| **LBT and FCC do not mix** | – | Radio and receiver must run the same ELRS regulatory domain (here LBT, EU) |
| **Check motor direction in the Motors tab** | One motor spun the wrong way at first | Props off, spin each motor, fix direction in the ESC or with `yaw_motors_reversed` for props-out |
| **Flashing can fail on Windows drivers** | DFU device not recognised (Code 43); stayed on 4.5.1 | Fix drivers with ImpulseRC Driver Fixer or Zadig, use the BOOT button ([firmware update](#21)) |
| **GPS needs the sky** | No fix indoors; 7–9 satellites outside | Test GPS outside; allow arming without fix only while testing |

#### Flying

| Lesson | What happened | Do this |
|---|---|---|
| **A 6S 5" is not a trainer** | First start with default rates and full power: brutal acceleration, flips, partly in Acro | Start tamed: Angle always on, 50 % throttle, 30° tilt ([taming the beast](#06)) |
| **Airmode makes it hop on landing** | The quad bounced instead of settling | Airmode off until Acro is learned |
| **Set `thr_mid` to the real hover point** | The switch from hover to descent felt odd | Read the hover stick from a blackbox log (`tools/bbl_summary.py`) and set `thr_mid` to it (37 here) |
| **Land at 3.5 V per cell** | The first session flew a pack down to 2.9 V per cell | Flight timer on the radio (3:30) and a voltage alarm |
| **Calibrate the current sensor with the charger** | The log showed 246 mAh for a flight that took the pack to 3.2 V per cell; on 2026-12-27 it counted 343 mAh where the charger put back 734 | `ibata_scale` = old × logged / charged (200 → 94); a larger scale means a smaller current |
| **Voltage under load looks emptier than the pack is** | 3.60 V per cell in hover after 8.5 min, but only 56 % of the pack used | Two-stage warning on the radio; with a calibrated sensor land by mAh (≈ 1000) |
| **Check the props before every first flight** | Props on the wrong motors: the quad would not lift, motors drifted apart, the I-term ramped | Prop direction check on the preflight list; the log shows the signature |
| **The radio callout is not "armed"** | Arming was sometimes refused while the radio still spoke the dial value | Armed = motors spin at idle; otherwise read the arming flags |
| **An EdgeTX logical switch "duration" is a minimum on-time, not a limit** | The manoeuvre gate had duration 25 s meant as a cap; it held the switch on, the mixes replaced the sticks, and roll/pitch/yaw were dead after a manoeuvre (found in the simulator) | Manoeuvre values are now added to the sticks, the gate has no duration, and a test checks every model |
| **Weigh everything once** | 470 g + 206 g battery = 676 g, matched the scale | Real weights make the flight math trustworthy |
| **Fly the blackbox** | One log showed hover point, Acro phases and current peaks better than any feeling | Log every session and look at it |

#### Process

- **Document as you go.** This repo was written during the build, not after; every fix above is findable again.
- **One change at a time.** Change a setting, hover, compare the blackbox. Several changes at once hide the cause.
- **Practise in the simulator** with the same rates as the real quad before raising the limits.

<sub>[↑ contents](#contents) · [this chapter alone](08-velox-lessons-learned.md)</sub>


<a id="32"></a>

### Velox flight log 2026-12-27: first hover test

First hover test of the Velox after the radio refresh and the three CLI blocks (base, unlock, blackbox test). One battery, three hovers in angle mode, about 8.5 minutes in the air. Blackbox at 1/2 rate (≈3.9 kHz), `debug_mode = GYRO_SCALED`. The charts come from logs 12 and 46–48 of that day.

#### Result in short

| Topic | Finding | Action |
|---|---|---|
| Stability | calm hover, no oscillation, filtered gyro noise very low | nothing |
| Hover throttle | ≈ 18 % at the flight controller (stick ≈ 36 % with the dial fully left), motors ≈ 23 % – lots of reserve | fine for a 6S 5"; dial can go further right later |
| Centre of gravity | front motors work ≈ 20 % harder than rear, pitch I-term sits at −35 all the time | move the battery ≈ 1 cm back |
| Battery | 4.07 → 3.60 V per cell under load after 8.5 min hover | land at 3.5 V/cell under load; radio now warns at 3.6 V |
| Current sensor | log shows only 343 mAh for the whole pack, ≈ 2.5 A in hover (real: 6–10 A) | charger put back 734 mAh → `ibata_scale = 200 × 343 ÷ 734 ≈ 94` (was 200); check with the next pack |
| First take-off try | props were mounted on the wrong motors: no lift, roll I-term wound up to −280, right motors ran away | fixed on site; check prop direction before every first flight |
| "Motors did not start" | every time it armed (31 short arms), all four motors ran at idle | refused arms leave no log; read the arming warning in the OSD or Betaflight |

#### Battery, current and throttle

![Voltage per cell, current and throttle over the whole pack](images/logs/velox-2026-12-27-1-battery.png)

The voltage falls evenly from 4.07 to 3.60 V per cell under hover load. The short dips are throttle punches. Before this change the radio only spoke below 21.0 V (3.5 V/cell) for 2 s, which the hover never reached. It now has two stages (see [EdgeTX README](../config/edgetx/README.md)):

- **21.6 V (3.6 V/cell) for 3 s:** "Battery low" and the voltage every 15 s, "BATTERY LOW" on the manoeuvre screen – start heading home.
- **21.0 V (3.5 V/cell) for 2 s:** "Please land", the voltage and vibration every 10 s, flashing "PLEASE LAND" on the screen – land now.

The current trace is far too low. The charger put **734 mAh** back in, the log counted 343 mAh, so the sensor read about half: `ibata_scale` goes from 200 to 200 × 343 ÷ 734 ≈ **94**. That means about 5 A average in hover and roughly 60 % of the pack used in 8.5 minutes, although the voltage already said 3.6 V per cell.

#### Motor balance

![Motor output over time and median per motor in hover](images/logs/velox-2026-12-27-2-motors.png)

M2 and M4 (front) sit at 25.5 %, M1 and M3 (rear) at 22 and 19 %. The quad is nose-heavy, and the pitch I-term holds it level the whole time. Moving the battery back takes that load off the I-term, so the quad will feel the same in both pitch directions.

#### Gyro noise

![Gyro noise spectrum, unfiltered and filtered, per axis](images/logs/velox-2026-12-27-3-noise.png)

The grey line is the raw gyro and the blue line is what the PID loop sees. The motor peak sits at about 165 Hz in hover, with a frame/prop hump around 500 Hz. After the filters almost nothing is left, so the filters are, if anything, a bit stronger than needed. Leave them for now. Once the quad flies in acro, the gyro filter slider can go up one step for less delay.

#### Stick input against response

![Setpoint versus gyro for roll and pitch](images/logs/velox-2026-12-27-4-tracking.png)

The quad follows the small hover corrections closely with a few milliseconds of lag. The step response below comes from [tuning_report.py](../tools/tuning_report.py): roll rises in 30 ms with 16 % overshoot, pitch in 35 ms with 17 %. Both are healthy for a stock tune. The yaw value is not meaningful because there was almost no yaw input in a hover. Better numbers need the scripted [tuning manoeuvres](#31) in angle mode.

![Step response roll, pitch, yaw](images/logs/velox-2026-12-27-step.png)

#### First take-off try

![Motors and roll I-term during the first take-off attempt](images/logs/velox-2026-12-27-5-first-takeoff.png)

The props were mounted on the wrong motors for this first try, so the quad could not lift off. The motors pushed against each other, the quad sat still (roll gyro ≈ 0), and the PID loop kept trying to correct: the roll I-term grew in a straight line to −280, the right motors climbed to 70 % and the left ones dropped to 10 %. It was disarmed in time, the props were swapped, and every flight after that was normal.

This is what swapped props look like in a log: throttle up, no movement on the gyro, motors drifting far apart, I-term in a straight line. Check the prop direction against the motor direction before every first flight ([pre-flight checklist](#19)).

#### Next

- [x] Current sensor: 734 mAh recharged, `set ibata_scale = 94`, saved and checked with `get ibata_scale` (verify: next log mAh ≈ next charger mAh)
- [ ] Battery ≈ 1 cm back, then check motor balance in the next log
- [ ] Tuning manoeuvres from the radio (TUNING group) for a real step response

<sub>[↑ contents](#contents) · [this chapter alone](32-velox-flight-log-2026-12-27.md)</sub>

---

## 2 · Argus 5in (self-built)

<a id="09"></a>

### Argus 5in: parts and build

The **Argus 5in** is built from parts: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors and GPS. Like the **Velox 5in**, it is named after its flight controller stack, because both quads share the same frame. Next: [wiring](#10), [Betaflight](#11), [first flight](#12).


<a id="09-drone"></a>

#### Drone

| Part | Model | Qty | Function | Price (approx.) |
|---|---|---|---|---|
| Frame | Axisflying Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm arms | 1 | 5" frame, same as the Velox 5in | ≈ 60 € |
| Flight controller | Axisflying Argus ECO F722 | 1 | STM32F722, ICM-42688-P gyro, DPS310 barometer, 16 MB blackbox, target SPEDIXF722 | ≈ 85 € (stack incl. ESC) |
| ESC | Axisflying Argus ECO 60 A 4in1, 32-bit | 1 | DShot600, bidirectional DShot | in the stack |
| Motors | Axisflying AE2505 1750 KV | 4 | propulsion | ≈ 22 € each, ≈ 90 € |
| Props | HQProp R29 (5.1 × 2.9 × 3) | 4 + spares | 2× CW, 2× CCW | ≈ 4 € per set of 4 |
| Receiver | RadioMaster RP3 ELRS | 1 | 2.4 GHz, CRSF, LBT, same as the Velox | ≈ 26 € |
| GPS | GPS module under the GoPro mount (model on the label) | 1 | GPS Rescue, home arrow; compass if fitted (I2C) | ≈ 15–20 € |
| Video transmitter | Axisflying Smurfs V2 | 1 | analog 5.8 GHz, 25–1600 mW, IRC Tramp; use max. 25 mW | ≈ 50–55 € |
| Antenna | RHCP antenna (included), MMCX | 1 | VTX antenna, same polarisation as the Velox | ≈ 10 € |
| Camera | analog FPV camera, 1200 TVL | 1 | in aluminium side plates | ≈ 20 € |
| Capacitor | low-ESR electrolytic | 1 | at the ESC's XT60 input | ≈ 1 € |
| Mount | 3D-printed GoPro mount with GPS bay | 1 | front | printed, ≈ 0 € |
| Battery | 6S 1300–1800 mAh, XT60 | – | shared with the Velox (1300 mAh) | shared with the Velox |
| **Total** | | | | **≈ 370 € (without batteries)** |

*Prices: German and international shops (USD converted), December 2026, rounded; the stack, motors and VTX are often only sold abroad, so prices vary more; they change with sales and stock. Tools and the ground station are not included.*

The ground station (Pocket, Skydroid, charger) is shared with the Velox: [Velox parts](#03-ground-station-and-accessories).


<a id="09-specs-and-comparison"></a>

#### Specs and comparison

| | Velox 5in (self-built) | Argus 5in (self-built) |
|---|---|---|
| Frame | Manta 5 SE V2 DC (deadcat), 226 mm, 6 mm carbon arms | **same frame** |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, **1750 KV** |
| ESC | Velox V70A | Argus ECO 60 A, 32-bit |
| Flight controller | Velox F7 SE | Argus ECO F722 |
| Gyro / baro | ICM-42688-P / DPS310 | ICM-42688-P / DPS310 |
| UARTs / BEC | 6 UARTs | 5 UARTs, 5 V 3 A and 12 V 2 A |
| ESC current | 70 A continuous | 60 A continuous, 70 A peak, telemetry |
| Blackbox | 128 MB | 16 MB |
| VTX | TBS Unify Pro32 DP (SmartAudio) | Axisflying Smurfs V2, 25–1600 mW, **IRC Tramp** |
| VTX antenna | TBS Airscrew RHCP | Prism V2 (an RHCP antenna is included) |
| Camera | HGLRC L2 | analog, 1200 TVL |
| Receiver | RadioMaster RP3 (ELRS 2.4 GHz) | **same:** RadioMaster RP3 (ELRS 2.4 GHz) |
| GPS | HGLRC M100-5883 with compass | under the GoPro mount, model not published (check the label) |
| Props | Gemfan Hurricane 51466 | HQProp R29 (5.1 × 2.9 × 3) |
| Weight without battery | **470 g** (measured) | **448 g** (a review unit weighed 471 g) |
| Battery | 6S 1300 mAh | 6S, 1300–1800 mAh recommended (XT60) |
| Flight time (manufacturer) | ≈ 9 min hover / 4 min freestyle (calculated) | 5–10 min |

Both quads use the **same Manta 5 SE V2 DC frame**: arms, plates, printed parts and screws are spares for each other.

**The short version before the first flight** (details in [Betaflight](#11)):

1. **VTX to 25 mW.** The Smurfs V2 can send up to 1600 mW; only 25 mW is legal in Germany. Set it in the VTX tab (or OSD menu) and check it.
2. **Fit the included RHCP antenna**, so both quads match the Velox and the Skydroid (same polarisation, more range).
3. **Same channel only when flying alone.** Give it its own channel (e.g. R2) if both quads are ever on at the same time.
4. Bind to the Pocket and paste the shared, very tame [base configuration](../config/shared/base-both-quads.txt): same modes, failsafe and feel as the Velox ([radio setup, step 8](#15-step-8-argus-and-simulator-models)).
5. With 1750 KV it is about 10 % slower than the Velox; that is why its taming dial starts at about 55 % throttle.


<a id="09-build"></a>

#### Build

The Argus is **built by hand from parts**: Manta 5 SE V2 DC frame, Argus ECO F722 + 60 A stack, AE2505 motors, camera, Smurfs V2 VTX, RadioMaster RP3 receiver and GPS, the same way as the Velox.

| Step | What |
|---|---|
| 1 | **Parts check:** lay out all parts, compare with the [specs table](#09-specs-and-comparison), photograph them for this repo |
| 2 | **FC on USB first:** read target and version, save `diff all`, `serial`, `resource` as the stock baseline ([Betaflight, step 2](#11-2-read-the-fc-before-soldering)) |
| 3 | **Frame:** assemble arms and plates, threadlocker on the frame screws ([step by step with pictures](#38)) |
| 4 | **Motors and stack:** mount the motors, solder the motor wires to the ESC, XT60 lead with capacitor, then the FC on its harness |
| 5 | **Peripherals:** receiver (CRSF), GPS (and compass, if fitted), VTX control (**IRC Tramp**), camera and VTX power at the right BEC voltage; fill in the [wiring](#10) tables |
| 6 | **Smoke stopper** on the first power-up, then Betaflight: ports, modes, VTX table, motor direction |
| 7 | [Betaflight](#11) steps 3–9, then the [first flight](#12): same radio, switches and taming dial as the Velox |
| 8 | Document the build: photos (`hardware/argus-5in/images/`), real pads in the [wiring](#10) tables, final `diff all` |

#### Check the hardware first

The parts vary between batches and sources:

| Part | Rotorama spec / manual | Oscar Liang review unit |
|---|---|---|
| Flight controller | Argus ECO F722 (16 MB blackbox, DPS310 baro) | Axisflying H743 PRO, Betaflight 2025.12.1 |
| ESC | Argus ECO 60 A, 32-bit | BLHeli_32 v32.9 |
| VTX | Smurfs V2, 25–1600 mW | analog, 1.6 W |
| Weight | 448 g | 471 g measured without battery |

So the first job is to find out what **these** parts are ([Betaflight, step 2](#11-2-read-the-fc-before-soldering)). Everything that depends on the board (UARTs, target, VTX protocol) is filled in from the parts themselves, not from a datasheet. The receiver is the same RadioMaster RP3 as on the Velox.

#### Legal status

Built from parts, the Argus counts as **privately built** and flies in **A3**, like the Velox ([regulations](#02)). The Manta5 SE V2 DC it is built from has no class mark; sold fully assembled, its manual places it outside the open category. How a build from such parts is classified is not officially defined, so have it confirmed by the LBA or a model flying association (DMFV, DAeC) and note the answer here.

<sub>[↑ contents](#contents) · [this chapter alone](09-argus-parts.md)</sub>


<a id="10"></a>

### Argus 5in: wiring

All peripherals connect directly to the Argus ECO F722, like on the [Velox](#04). TX and RX are crossed on UARTs; the compass (I2C) is not crossed. The full schematic with connection list is in [hardware/argus-5in/wiring-diagram.html](../hardware/argus-5in/wiring-diagram.html).

The plan comes from the Betaflight target of the FC (**SPEDIXF722**, the firmware name Axisflying gives for the Argus ECO F722) and the Smurfs V2 manual. Pad names on the silkscreen can differ: check them on the board and confirm with `resource` ([Betaflight, step 2](#11-2-read-the-fc-before-soldering)) before soldering.

![Argus wiring schematic (planned)](images/argus-wiring-schematic.png)

*Planned: dashed = not yet soldered, ? = wire colour from the part.*

![Argus system overview](images/argus-system-overview.png)

#### What the target tells us

| Item | SPEDIXF722 default |
|---|---|
| Serial RX | **UART2** (the receiver goes here) |
| UARTs | UART1, 2, 3, 4, 6 (TX + RX); UART5 RX only (ESC telemetry, not needed with bidirectional DShot) |
| I2C | I2C1: barometer and an external compass |
| Gyro / baro / blackbox | ICM-42688-P (SPI), DPS310, 16 MB flash |
| OSD | MAX7456 (analog OSD) |
| Voltage / current | ADC, current scale **200** by default (calibrate, step 8) |
| Extras | beeper, LED strip, camera control, PINIO1 (USER1 switch) |


<a id="10-uart-assignment-planned"></a>

#### UART assignment (planned)

| UART | Device | Pads | Betaflight Ports tab |
|---|---|---|---|
| USB VCP | Configurator | USB-C | MSP |
| UART1 | MSP spare (USB-UART adapter, Bluetooth) | T1 / R1 | MSP |
| UART2 | RadioMaster RP3 (CRSF) | T2 / R2 | Serial Rx |
| UART3 | GPS | T3 / R3 | Sensors: GPS |
| UART4 | Smurfs V2 VTX control | T4 | Peripherals: VTX (IRC Tramp) |
| UART6 | free (HD connector on many Axisflying FCs) | T6 / R6 | |
| I2C | compass in the GPS | SDA / SCL | |

The matching CLI lines are in [`config/argus-5in/ports-planned.txt`](../config/argus-5in/ports-planned.txt).

#### Receiver RadioMaster RP3

Same receiver and wire colours as on the Velox.

| Wire | Signal | FC pad |
|---|---|---|
| White | TX | R2 |
| Green | RX | T2 |
| Red | 5V | 5V |
| Black | GND | G |

#### GPS (under the GoPro mount)

Model not published; read the label. Check the wire colours against the label before soldering or plugging in.

| Signal | FC pad |
|---|---|
| GPS TX | R3 |
| GPS RX | T3 |
| VCC | 5V |
| GND | G |
| SDA (only with compass) | SDA |
| SCL (only with compass) | SCL |

#### Video transmitter Axisflying Smurfs V2

Pins as marked on the VTX housing (Smurfs V2 manual).

| VTX pin | Signal | FC pad |
|---|---|---|
| DC | power, 7–36 V | 12V (or VBAT) |
| G | GND | G |
| R | IRC Tramp control | T4 |
| V | video in | VTX / VO (OSD video out) |

Antenna on before power (MMCX, push straight until it clicks). Load the Smurfs V2 VTX table in the Video Transmitter tab.

#### Camera (analog, 1200 TVL)

| Signal | FC pad |
|---|---|
| VCC | 5V (check the camera's voltage range on its label) |
| GND | G |
| Video | CAM / VI |


<a id="10-power"></a>

#### Power

![Frame top view: motor order and prop direction](images/argus-frame-top-view.png)

| Connection | Implementation |
|---|---|
| Battery → ESC | XT60 in the rear mount, low-ESR capacitor at the ESC pads |
| ESC → FC | 8-pin harness (VBAT, GND, current, M1–M4) |
| ESC → motors | 3 wires per motor; motor direction is set later in the ESC configurator or Betaflight |
| BEC | 5 V 3 A (receiver, GPS, camera), 12 V 2 A (VTX) |

After soldering: smoke stopper, then `resource` and `status` in the CLI, and enter the real pad names in the tables above.

<sub>[↑ contents](#contents) · [this chapter alone](10-argus-wiring.md)</sub>


<a id="11"></a>

### Argus 5in: Betaflight

Setup step by step until the Argus carries the same radio, switches, base configuration and OSD as the [Velox](#05). Then the [first flight](#12).

Props **off** for every step until the first hover.

#### 1. Check and photograph the parts

- [ ] Photos of the parts, the FC pads and the VTX label, for this repo (`hardware/argus-5in/images/`).
- [ ] Check the motor direction markings; mount the HQProp R29 (5.1 × 2.9 × 3) props only at the very end, matching the markings.


<a id="11-2-read-the-fc-before-soldering"></a>

#### 2. Read the FC before soldering

1. USB-C to the PC, battery on (VTX and GPS need battery power), Betaflight App.
2. Note board target and Betaflight version from the top bar.
3. CLI: `diff all` → save as [`config/argus-5in/stock-diff.txt`](../config/argus-5in/).
4. CLI: `serial` and `resource` → save next to it. This gives the real UART map for the [wiring tables](#10-uart-assignment-planned).
5. Ports tab: screenshot.
6. **GPS and compass:** the GPS model is not named by Axisflying, Rotorama (not even in the German manual) or the review. Lift the GoPro mount and read the label; in the CLI, `status` shows the GPS chip (e.g. M10) and whether a magnetometer is detected (Setup tab sensor icons too). Note both in the [parts table](#09-drone).

Never change anything before this baseline exists.

#### 2a. Flash the latest Betaflight

The Argus gets the newest stable firmware with all features, including **Altitude Hold** and **Position Hold** for the [hold button](#15-hold-button-se-argus-only).

1. Check [betaflight.com/releases](https://betaflight.com/releases) for the latest stable version; on 2026-12-27 that is **2026.12.2**. Use the Betaflight App of the same version.
2. Board unplugged, **no battery**. Open the app, plug in USB, do **not** click Connect.
3. **Firmware Flasher:** board **SPEDIXF722** (the target from step 2), version **2026.12.2**, **Full chip erase** on.
4. Build options in addition to the defaults: **GPS**, **Magnetometer**, **Altitude Hold**, **Position Hold**, **Flight Plan**, **LED Strip**; receiver **CRSF**, telemetry **CRSF**, VTX **IRC Tramp**. If the build is too big for the F722, leave out LED Strip first, then Flight Plan.
5. **Load Firmware [Online]**, wait for the cloud build, **Flash Firmware**, until "Programming: SUCCESSFUL". No DFU device: [BOOT button and driver fix](#21-flashing).
6. Connect. **Setup tab:** tilt the quad by hand; the 3D model must follow exactly. If not: Configuration → Board Alignment, fix, save. Never fly with a wrong orientation.
7. Ports: paste [`ports-planned.txt`](../config/argus-5in/ports-planned.txt) once `resource` confirms the pads, then check with `peripherals`.

The stock `diff all` from step 2 is only a record: **never paste it** into 2026.12, its format is older.


<a id="11-3-receiver-same-radio-as-the-velox"></a>

#### 3. Receiver: same radio as the Velox

1. ExpressLRS **LBT** on the receiver (receivers often ship with FCC firmware, which cannot bind to the LBT Pocket). Check over the receiver's WiFi page; flash LBT if needed, same major version as the Pocket.
2. Bind: battery in and out three times until the LED blinks, then ELRS Lua → Bind on the Pocket ([radio setup, step 4](#15-step-4-expresslrs-and-binding)).
3. Receiver tab: channel map **AETR1234**, sticks centre ≈ 1500.
4. **Only one quad powered at a time** (Model Match is off).

#### 4. Modes: the shared switch layout

| Mode | Channel | Range |
|---|---|---|
| ARM | AUX1 (SA) | down |
| ANGLE | AUX2 (SB) | whole range (always on) |
| FLIP OVER AFTER CRASH | AUX3 (SC) | middle |
| BEEPER | AUX3 (SC) | down |
| GPS RESCUE | AUX4 (SD) | down |

Delete any preset modes on other channels (e.g. LEDLOW, PREARM) so nothing surprising sits on a switch.

#### 5. VTX and antenna

1. **Power 25 mW**, the legal limit in Germany. The VTX can send far more.
2. Channel: **R4 (5769 MHz)** when flying alone, **R2** if the Velox is on at the same time.
3. The Smurfs V2 is controlled over **IRC Tramp**, so channel and power can be set in the Betaflight OSD menu (stick command: throttle middle, yaw left, pitch up → VTX) or in the Video Transmitter tab. Set it on the bench at the **lowest** power; never power the VTX without an antenna. The VTX button works as a fallback.
4. Replace the Prism V2 antenna with the **included RHCP** antenna, so the Skydroid sees both quads with the same polarisation.

#### 6. Base configuration (same as the Velox)

Paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) in the CLI, then [`config/shared/osd-layout.txt`](../config/shared/osd-layout.txt). Both quads then carry identical modes, failsafe, angle limit, rates, `thr_mid`, throttle curve, battery alarms and OSD, and both start **very tame** (50 % throttle, calm rates). Once the taming dial works, paste [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt); from then on speed and feel are changed only on the radio: the Argus model's dial starts at about 55 % throttle ([radio setup, step 8](#15-step-8-argus-and-simulator-models)). If the Argus hovers noticeably higher or lower on the stick than the Velox, adjust its dial range on the radio, not Betaflight.

#### 7. Failsafe and GPS Rescue

- Failsafe stage 2: **GPS Rescue** (set by the base configuration).
- Outside: wait for a fix (the review needed about 2.5 minutes), check the home arrow.
- Hover throttle for the rescue from the first hover log.
- Test like on the Velox: armed without props, radio off → GPS Rescue / failsafe in the OSD.

#### 8. Battery and current sensor

- Warning 3.5 V per cell, minimum 3.3 V.
- Current sensor: the review unit needed a different scale (400 → 250). Calibrate it the same way as the Velox: fly, recharge, compare ([flight math](#24-7-current-sensor-calibration)).

#### 9. OSD and blackbox

- OSD: the [layout v2](../config/shared/osd-layout.txt) positions work on any analog FC; paste it and check the preview.

![OSD layout v2 preview](images/osd-preview.png)

- Blackbox: record, download and evaluate like on the Velox ([blackbox](#05-blackbox-record-download-evaluate)). Only 16 MB: Keep the default rate (1/4, 2 kHz) so a few packs fit; download after every session.

<sub>[↑ contents](#contents) · [this chapter alone](11-argus-betaflight.md)</sub>


<a id="12"></a>

### Argus 5in: first flight and taming dial

The Velox started untamed and had to be [tamed after the first start](#06). The Argus starts **tamed from the first second**: same Betaflight base, Angle always on, taming dial fully left.

#### First hover

1. Props on, matching the motor markings. Pocket model `Argus 5in`, **taming dial fully left** (callout ≈ 55 %).
2. Hover 1 minute at 1 m, land, download the blackbox.
3. Check the hover point (`tools/bbl_summary.py`, `hover_stick`); if it differs a lot from the Velox, shift the Argus dial range on the radio (input Dial, step 7b).
4. `diff all` again → `config/argus-5in/diff-tamed.txt`.

#### 3-minute hover test

After the first short hover: fully charged pack, [`blackbox-test.txt`](../config/shared/blackbox-test.txt) pasted (`blackbox_sample_rate = 1/2`, `debug_mode = GYRO_SCALED`, save), blackbox flash erased, dial fully left, calm hover at 1–2 m for 3 minutes. Note start and landing voltage and the mAh the charger puts back, download the log ([blackbox](#05-blackbox-record-download-evaluate)) and compare it with the Velox test ([roadmap](#26)).

#### Dial plan

| Dial S1 | Argus throttle / stick | When to turn further |
|---|---|---|
| fully left | ≈ 55 % / 60 % | hover, slow circles, clean landings |
| a quarter | ≈ 66 % / 70 % | a full pack fully left without a scare |
| middle | ≈ 77 % / 80 % | figure eights, controlled climbs and descents |
| three quarters | ≈ 89 % / 90 % | steady line flying at speed |
| fully right | 100 % / 100 % | full power, only after the Velox has flown it |

Setup on the radio: [radio setup, step 7](#15-step-7-the-taming-dial-s1). Why the Argus starts higher: 1750 KV instead of 1950 KV, about 10 % less speed at the same throttle.


<a id="12-hold-button-test"></a>

#### Hold button test

Only after the 3-minute hover test, with GPS fix (8+ satellites), little wind, line of sight, spotter. Setup: [hold button SE](#15-hold-button-se-argus-only).

1. Hover at about 3 m, **dial to the middle** ("77 percent"), throttle stick at hover, press SE ("Position hold on").
2. Drops when switched on → `ap_hover_throttle` +25; climbs → −25; repeat until switching is calm.
3. Let go of the right stick: it should stay within about 1 m. **Tilts, circles or runs away: press SE at once**, take over, land; almost always the compass.
4. Dial a little right = climb, a little left = sink, middle = hold.
5. Before switching off: throttle stick near hover, then press SE ("Position hold off").

#### Letting it out step by step

Same rules as the Velox ([taming the beast](#06-letting-the-beast-out-again-step-by-step)):

- A small turn of the dial per session at most; land and look at the blackbox before the next.
- In flight turn the dial only slowly and with height; listen to the callout before every arm.
- GPS Rescue tested before flying further than line-of-sight comfort ([preflight checklist](#19)).
- Acro and Airmode only after the simulator, and on the Velox first.

<sub>[↑ contents](#contents) · [this chapter alone](12-argus-first-flight.md)</sub>


<a id="13"></a>

### Argus 5in: troubleshooting and findings

Problems to expect with these parts, with the fix, plus what the review found. Real findings from the build go here as they happen, like on the [Velox](#07).

#### Problems and fixes

| Problem | Likely cause | Fix |
|---|---|---|
| Receiver does not bind to the Pocket | receiver on FCC firmware, Pocket on LBT | flash LBT on the RP3, same major version as the Pocket ([Betaflight, step 3](#11-3-receiver-same-radio-as-the-velox)) |
| No receiver data in the Receiver tab | RP3 on the wrong UART or TX/RX not crossed | Serial Rx on UART2, RP3 TX → R2, RP3 RX → T2 ([wiring](#10)) |
| VTX tab: "Device ready: no" | Tramp wire on an RX pad, wrong UART or no VTX table | R wire to a UART **TX** pad, Ports tab: VTX (IRC Tramp), load the Smurfs V2 VTX table |
| No picture | camera or VTX not powered, video wires swapped | camera on 5V, VTX DC on 12V, camera → CAM pad, VTX V → VTX pad |
| No GPS fix | indoors, cold start | outside, wait up to a few minutes (the review needed about 2.5 min) |
| Magnetometer missing in `status` | GPS has no compass, or SDA/SCL swapped | SDA → SDA, SCL → SCL (not crossed); without compass, GPS Rescue still works |
| Motor spins the wrong way | ESC default direction | Motors tab with props off; props-out: set "motor direction is reversed" ([frame top view](#10-power)) |
| mAh in the OSD far too low | current scale not calibrated (target default 200) | calibrate like the Velox ([flight math](#24-7-current-sensor-calibration)) |

#### Known points from the review

- **Camera:** 16:9 with a narrow field of view; awkward on 4:3 screens. The reviewer named a camera swap as the first upgrade.
- **Tune:** felt sloppy, with propwash in sharp turns. Fine with the dial fully left; tune later in Acro.
- **Filters:** logs were clean on mostly default filters; filtering could be reduced later.
- **Top speed:** about 140–150 km/h measured; flight time about 5 min (1100 mAh) to 7 min (1450 mAh) of mixed flying.

<sub>[↑ contents](#contents) · [this chapter alone](13-argus-troubleshooting.md)</sub>


<a id="14"></a>

### Argus 5in: lessons learned

What the Velox taught, applied to the Argus before the first flight, and space for what the Argus itself teaches. Same sections as the [Velox lessons](#08).

#### Build and wiring

| Lesson from the Velox | Applied on the Argus |
|---|---|
| Ground is everything | every GND joint checked before the first power-up |
| Voltage select decides the voltage | BEC pads read first: VTX on 12V, camera, receiver and GPS on 5V |
| Plan every wire up front | full [wiring plan](#10) and schematic before soldering, compass included |
| Smoke stopper on first power-up | yes |

#### Betaflight and radio

| Lesson from the Velox | Applied on the Argus |
|---|---|
| Radio off = fake mode states | modes checked only with the Pocket on and bound |
| LBT and FCC do not mix | RP3 checked for LBT before binding |
| Check motor direction in the Motors tab | props off, every motor, before the first hover |
| GPS needs the sky | GPS tested outside; arming without fix only while testing |

#### Flying

| Lesson from the Velox | Applied on the Argus |
|---|---|
| A 6S 5" is not a trainer | starts tamed: shared base, Angle always on, taming dial fully left |
| Set `thr_mid` to the real hover point | very tame base (`thr_mid` 37 at 50 %, 19 after the radio unlock); hover checked in the first log |
| Land at 3.5 V per cell | same alarms and OSD as the Velox |
| Calibrate the current sensor after the first pack | `ibata_scale` = 200 × logged mAh / charger mAh; the Velox went from 200 to 94. Until then judge by voltage |

#### Argus findings

| Lesson | What happened | Do this |
|---|---|---|
| – | to fill in after the build and the first flights | – |

<sub>[↑ contents](#contents) · [this chapter alone](14-argus-lessons-learned.md)</sub>

---

## 3 · Meteor75 Pro II (1S whoop)

<a id="33"></a>

### Meteor75 Pro II: 1S whoop for indoors and the garden

The third quad in the hangar: a **BETAFPV Meteor75 Pro II** (analog, ELRS 2.4 GHz), bought ready to fly. 28 g, props in ducts, flown with the same Pocket, switches and taming dial as the 5" quads. It is the practice quad: indoors in winter, for Acro, for the manoeuvres and for the AI, with nothing that can really hurt.

**Status (2026-12-29):** set up and flying. Tested: binding, modes, battery callouts, video. Next: check that the [drift](#33-drift-in-angle) is gone, write the [new settings](#33-acro-the-new-settings), then the first Acro. Numbers of the first day: [flight log](#36).

![Analog picture of the Meteor75 with the stock OSD: a white cat sits in front of the camera](images/meteor75-osd-cat.webp)

*First test picture through the Skydroid. Top left channel and power (R6, 25 mW); bottom left signal, link quality, voltage, current; bottom right throttle, mode, timer. The test pilot leaves the room before arming: ducts do not keep out paws and tails.*


<a id="33-every-flight"></a>

#### Every flight

1. **Switches:** AUX 1 to 4 all on **1000**, all four levers the same way ([which way is up?](#15-switches-target-layout-every-model)). Dial fully left.
2. Battery in, seated like last time. The radio says **"telemetry okay"** and the voltage; without it the battery warning cannot work ([callouts](#15-does-telemetry-arrive)). Quad on the floor, leave it **still for 30–60 s** (the gyro warms up).
3. Arm with throttle down and listen: "armed", the dial value, **"angle mode"**. Do not touch it yet: the first arming takes a second longer, the gyro is zeroed.
4. Take off and land in Angle. **SA off before you touch the quad:** it arms in any position, even in the hand.
5. After a crash the radio says **"crash alarm"**: SA off first, then go there. "Battery low" (3.6 V): land. After two packs save and erase the blackbox.


<a id="33-angle-and-acro"></a>

#### Angle and Acro

| SB | Mode | Sticks |
|---|---|---|
| 1000 | **Angle** | stick = lean angle, centre = level |
| 1500 (middle) | **Acro** with air mode | stick = turn rate, centre = keeps its lean; nothing levels it |
| 2000 | Angle | start of [manoeuvres](#31) and the AI |

- **The radio says it:** "angle mode" or "acro mode" (with a vibration) on every SB move and again after arming; "switch warning" when the quad reports another mode than the switch ([callouts](#15-flight-mode-callouts)).
- **Way back: SB to Angle.** It levels at once and needs a little height for it; the throttle stays with you.
- The dial also lowers the Acro rates: fully left = 60 % of the stick. Throttle then ends at ≈ 1500 (50 %); hover needs 19 %.
- **Not flown yet:** in all logs of this quad SB was never in the middle.


<a id="33-acro-the-new-settings"></a>

##### Acro: the new settings

Version 2027.01.02 of [`setup.txt`](../config/meteor75-pro-ii/setup.txt): quad on USB, **Update** tab of the [ground station](#30-quad), *Check the quad*, look at the list, *Write*. It saves a backup first.

| | Angle (SB up) and AI (SB down) | **Acro (SB middle)** |
|---|---|---|
| Rate profile, chosen by SB | 0 and 2, the same | **1** |
| Roll and pitch, middle / end | 70 / 600 °/s, factory | **100 / 750 °/s, expo 0.2** |
| Yaw, middle / end | 70 / 550 °/s, factory | 100 / 600 °/s |
| Half stick | about 10° of tilt | 182 °/s |
| Full stick, dial fully left | about 15° | about 250 °/s |
| Full stick, dial fully right | 35° | a flip in half a second |

- **Angle does not change at all.** The AI and the manoeuvres count on that curve, so profile 2 must stay equal to 0.
- **Air mode from 15 % throttle** (factory 25 %). Air mode gives control at zero throttle and starts once the throttle has been above this value. This quad hovers at about 26 % of the stick, so 25 % was a matter of luck.
- **Props off after writing:** in the Receiver and Modes tab move SB once through all three positions; in the PID tab the rate profile has to follow it: 1, 2, 3.

**First Acro, in this order:**

1. [Simulator](#41-acro-with-the-whoop), course *Room*, SB middle: it has exactly these rates. Until you can hover in one corner for a minute and stop after every move.
2. Outdoors over grass without wind, dial fully left. Take off in Angle, climb to 3 m, SB to the middle, hover. **Lost it? SB up:** it levels by itself. Practise that first.
3. Flips only when that works every time, from 5 m and with more dial.
- Do not record macros on this quad: SB middle would record in Acro, the replay flies in Angle.


<a id="33-drift-in-angle"></a>

#### Drift in Angle

Some drift is normal: no GPS, no height sensor, and indoors its own air pushes it away from walls. If it always slides the **same** way:

1. **Warm up and zero the gyro** as in [every flight](#33-every-flight) (`gyro_cal_on_first_arm = ON`). On this quad the wandering gyro was the main cause ([how it was found](#36-why-it-drifts)).
2. Look at the props (bent, hair on the shaft, not fully seated) and the battery position.
3. What is left is trim, in steps of 5, then `save` (10 = 1°). Judge it with the **camera pointing away from you**:

| Slides (seen from the quad) | Change |
|---|---|
| left / right | `acc_trim_roll` up / down |
| forwards / backwards | `acc_trim_pitch` down / up |

Set on this quad: **roll 8, pitch −20**, to be confirmed with the next log. Do not calibrate the accelerometer afterwards, that moves the reference. More than 30 is not a trim problem.


<a id="33-setup-step-by-step"></a>

#### Setup step by step

All with **props off**. Done on this quad on 2026-12-29; for a new one or after a reset.

**1. Back up the factory config.** Betaflight App → CLI → `diff all` → save. Here: [`stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt), the way back to stock. Do not flash: only BETAFPV's own firmware knows the gyro on this board.

**2. Radio model.** Copy `MODELS/model13.yml` (**Meteor75**) and `SCRIPTS/TELEMETRY/mnvr.lua` from [`config/edgetx/`](../config/edgetx/README.md) to the Pocket's SD card.

**3. Bind.** Over USB, no battery needed: Betaflight → Receiver → **Bind Receiver**, right after it on the Pocket *SYS → ExpressLRS → Bind*. LED solid green = bound. This quad came with matching firmware. If one never binds, its receiver runs FCC instead of LBT: plug in the battery, wait 60 s for its WiFi (`ExpressLRS RX`, password `expresslrs`), and flash target *BETAFPV 2.4 GHz AIO RX* with the same major version as the Pocket and **Regulatory Domain LBT**.

**Telemetry ratio: Std, never 1:4.** With the Meteor75 model selected, look at *SYS → ExpressLRS → Telem Ratio*. Its Betaflight (2026.6.1) can ignore the throttle after arming at 1:4 ([why](#15-step-4-expresslrs-and-binding)). After any change there: props off, arm, throttle up slowly, the motors must follow at once.

**4. Settings.** Paste [`setup.txt`](../config/meteor75-pro-ii/setup.txt) in the CLI. It keeps BETAFPV's tune, motor direction and OSD and changes only:

| What | Setting | Why |
|---|---|---|
| Modes | ARM on SA; Angle / Acro / Angle on SB; turtle SC middle, beeper SC 2000 and SD | same layout as the 5" quads, plus Acro. On the factory modes one end of SB is Acro: do not fly on them |
| Air mode | only in Acro, from 15 % throttle on | tame take-off and landing in Angle, control at zero throttle in Acro |
| Rates | SB picks the profile: [Acro has its own](#33-acro-the-new-settings) | Acro can be livelier without touching Angle |
| Angle limit | 35° | calm indoors. Full stick only: the rate curve bends it, half stick is about 10°, 30 % about 4° ([measured](#43-what-a-stick-does)) |
| Telemetry | on (factory: off) | without it no battery callout on the radio |
| Failsafe | `DROP` after 1 s | no GPS: motors off |
| Battery | warning 3.50 V, minimum 3.30 V, max 4.40 V | the pack sags little in hover, 3.5 V is already nearly empty |
| Current | `ibata_scale = 490` | the factory scale reads too little ([why](#36-current-sensor)) |
| Gyro | `gyro_cal_on_first_arm = ON` | against the drift |
| Blackbox | 1/4 rate | ≈ 9 minutes in 16 MB |

**5. Check in Betaflight.** Receiver: sticks move the right bars, centre 1500, throttle down 1000. Modes: SB lights ANGLE, then only AIR MODE, then ANGLE. Video Transmitter: R6 (5843 MHz), 25 mW.

**6. Check with the battery.** Picture on the Skydroid; arm: all four motors run softly; SA off stops them. Only 2–3 minutes on the bench, the board gets hot without airflow.

**7. Props on:** Gemfan 1811, **props out**. From above, front left and rear right turn counter-clockwise, front right and rear left clockwise. A swapped prop flips it at once.


<a id="33-battery-and-charging"></a>

#### Battery and charging

| | LAVA II 680 mAh |
|---|---|
| Charge (E625) | **LiHV 4.35 V, 0.7 A.** The display must say 4.35 V under **SET**; on 4.20 V the pack is just not full |
| Radio | "Battery low" below **3.6 V** for 3 s, "Please land" with vibration below **3.5 V** for 2 s, spoken link quality below 70 % |
| Empty | 3.5 V at rest |
| Storage | **3.85 V** when they rest longer than 2–3 days |

**Set the E625:** hold START/STOP until the voltage blinks, ADJUST changes it, START/STOP again for the current, short START/STOP starts. Six 1S ports (BT2.0 and PH2.0), powered by a 65 W USB-C PD charger or a 6S pack on the XT60. **Never charge a normal LiPo in LiHV mode.** Stay in the room.

#### At a glance

| | Meteor75 Pro II |
|---|---|
| Weight | 28 g without battery, ≈ 45 g with the 680 mAh pack (estimate) |
| Flight controller | Matrix 1S 5IN1 II (`BETAFPVG473_V2`): FC, 4 × 12 A ESC, ELRS receiver, VTX and OSD on one board, 16 MB blackbox, Betaflight 2026.6.1 |
| Motors, props | BETAFPV 1102 (2026), 21000 KV; Gemfan 1811 3-blade, 1.5 mm shaft |
| Camera, video | Air Camera 16:9, 173°; 5.8 GHz, 25 to 400 mW, **run at 25 mW on R6** |
| Flight time | 8.5 minutes of indoor flying (measured); up to 11:30 (maker), ≈ 6 minutes flown hard (review) |
| Top speed | ≈ 85 km/h (review) |
| Missing | GPS, compass, baro, buzzer. The motors beep instead; pads BZ+ / BZ− for a small buzzer |

**Channel:** stay on **R3 to R6**. The other raceband channels, band E and band L lie outside the allowed 5725–5875 MHz.


<a id="33-inventory"></a>

#### Inventory

| Item | Price | Note |
|---|---|---|
| Meteor75 Pro II, analog, ELRS (BNF) | 129.99 € | with spare props, screwdriver, USB adapter (Type-C to SH1.0) |
| 4 × LAVA II 1S 680 mAh LiHV, BT2.0 | – | the biggest pack that fits the bay |
| ISDT E625 charger | – | [charging](#33-battery-and-charging) |
| Gemfan 45 mm props, 16 pcs | 13.99 € | 1.5" pitch, softer and quieter spares. Main spares: **Gemfan 1811** (≈ 5 € for 12) |


<a id="33-rules"></a>

#### Rules

A drone under 250 g **with a camera**:

- **Registration** needed: the existing LBA operator e-ID goes on the Meteor too. **Insurance:** check that it covers this aircraft.
- **Outdoors** the open category applies: max. 120 m, spotter when flying FPV, no crowds. It carries no C0 mark; ask the LBA or a club (DMFV, DAeC) how it is classified before flying near people. Indoors at home the EU drone regulation does not apply.
- **25 mW** on 5.8 GHz. The EU plans to lower some limits to 100 g; check dipul before the season ([regulations](#02)).

#### Tuning

Stock tune first (profile "GF 1811"): calm in the first log, no reason to change it. Later, one thing per flight: the review raised gains and lowered filtering for a snappier feel in calm air. Logs: [Blackbox tab](#30-more-tools-in-the-same-page) or [`tuning_report.py`](../tools/tuning_report.py). On the [ground station](#30) pick the profile **Meteor75**; without GPS there is no map and no predicted path, everything else works.

#### Troubleshooting

| Problem | Fix |
|---|---|
| Will not arm | throttle fully down, SC on 1000; the reason stands in the OSD and in the Setup tab. USB plugged in also blocks it |
| Flips at once | a prop is on the wrong motor ([step 7](#33-setup-step-by-step)) |
| Slides to one side | [drift](#33-drift-in-angle) |
| OSD on grey, no camera picture | only USB is connected: the camera needs the battery |
| `CRASHFLIP SW` and `AIR` in the OSD | the Pocket is off; without a link the switches count as "middle" |
| No picture | search button on the Skydroid (it shows 5847 MHz for R6) |
| OSD empty | `set osd_displayport_device = MAX7456`, `set vcd_video_system = NTSC`, `save` |
| Blackbox log missing | flash full: erase it |
| Antenna rattles, picture shakes | a dab of glue |

#### Files

| File | Content |
|---|---|
| [`setup.txt`](../config/meteor75-pro-ii/setup.txt) | the settings above, to paste |
| [`betaflight-2026.6.1-diff.txt`](../config/meteor75-pro-ii/betaflight-2026.6.1-diff.txt) | read out after pasting it (2026-12-29) |
| [`stock-diff.txt`](../config/meteor75-pro-ii/stock-diff.txt) | factory configuration |
| [`model13.yml`](../config/edgetx/MODELS/model13.yml) | Pocket model |

Sources: [manual (PDF)](https://www.rotorama.com/assets/docs/7a0a8b8354bc4d21b8dd0ad365f50894/45865-1/meteor75-pro-ii-manual-en_6ad5f8887f987.pdf), [Oscar Liang review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/), [Gemfan 1811](https://betafpv.com/products/gemfan-1811-3-blade-propellers-1-5mm-shaft), [1102 motors](https://betafpv.com/products/1102-brushless-motors-2026), [ISDT E625](https://www.isdt.co/e625.html?lang=en).

<sub>[↑ contents](#contents) · [this chapter alone](33-meteor75-pro-ii.md)</sub>


<a id="36"></a>

### Meteor75 flight log 2026-12-29: first day

Two packs indoors on the day the quad arrived, all on the stock tune in Angle, blackbox at 1/4 rate. What it led to is in the [Meteor75 guide](#33); this page keeps the numbers behind it.

| Log | Content |
|---|---|
| 1 | 18 logs, 4.3 minutes in the air, one pack from 4.27 to 3.77 V, no trim. Also 11 factory test logs from before delivery (2.4 minutes) |
| 2 | 9 logs, 8.5 minutes in the air, one pack from 4.28 to 3.57 V in hover, trim roll 25 / pitch −10 |

#### Result in short

| Topic | Finding | Action |
|---|---|---|
| **Drift** | the lean the pilot has to hold changes from flight to flight | gyro zero wanders while warming up ([below](#36-why-it-drifts)): zero it at the first arming |
| Hover throttle | ≈ 19 % | matches the factory value `thr_hover = 18` |
| Battery | sags only ≈ 0.08 V in hover; 3.52 V at rest is nearly empty | radio warns at 3.6 / 3.5 V instead of 3.4 / 3.3 V |
| Current sensor | counted 345 mAh for a pack that gave ≈ 590 | `ibata_scale` 750 → 490 ([below](#36-current-sensor)) |
| Balance | front motors +20 % at first, +5 % after moving the battery back, even in log 2 | keep the battery where it is now |
| Front left motor | after a crash 8 % fewer rpm at the same command, 5 % in log 2 | check prop and shaft: hair, bent blade, not fully seated |
| Vibration | calm in steady hover | stock filters stay |
| Blackbox | 16 MB are full after ≈ 9 minutes, then it **stops**, it does not overwrite | save and erase after two packs |
| Video delay | 59 ms from camera to browser (median of 20, 47 to 78 ms) | fly with the [ground station page](#30), not with VLC |


<a id="36-why-it-drifts"></a>

#### Why it drifts

First guess: the level reference is crooked. Then one trim would cure it. It did not:

| `acc_trim_roll` | `acc_trim_pitch` | In the air |
|---|---|---|
| 0 | 0 | slides left and a little forwards |
| 15 | −10 | still left |
| 25 | −10 | right and forwards |

The logs show why. In log 1 the pilot held 2.1° to the **right** on average, in log 2 1.5° to the **left**. The level reference had not changed, the gyro had: its zero moves by up to 0.8 °/s after power-up, and the self-levelling turns every 0.1 °/s into about 0.6° of wrong horizon.

![Lean held by the pilot against the gyro offset, one dot per flight](images/logs/meteor75-2026-12-29-gyro-drift.png)

*One dot per flight, 17 flights, correlation 0.8. A strong hint, not a proof: the next log with the new settings has to confirm it.*

At a gyro offset of zero the line leaves 0.8° right and 2.3° back. That is the real level error, and the trim that is set now (roll 8, pitch −20).


<a id="36-current-sensor"></a>

#### Current sensor

The E625 shows no charged mAh here, so the usual way (charger against log, [flight math](#24-7-current-sensor-calibration)) does not work. Estimate instead: 4.28 V down to 3.57 V in hover is roughly 590 of 680 mAh, the log counted 345 mAh at scale 750 and offset −600 mA. That gives a scale of ≈ 480; the [review](https://oscarliang.com/betafpv-meteor75-pro-ii-analog/) uses 490 on the same model. Good to about 10 %.

<sub>[↑ contents](#contents) · [this chapter alone](36-meteor75-flight-log-2026-12-29.md)</sub>

---

## 4 · Radio and video

<a id="15"></a>

### Radio: one Pocket for all quads

The Pocket controls every quad via ExpressLRS 2.4 GHz. This page sets it up from scratch, step by step, with the two 5" quads as the example: radio, one model per quad, switches, telemetry alarms and the taming dial. Radio and receivers run **LBT firmware** (EU); LBT and FCC do not bind to each other.

How the dial works, and the ways not taken: [taming dial](#16).

**Time:** about 1–2 hours the first time. Props **off** on every quad for the whole session.


<a id="15-one-radio-two-quads"></a>

#### One radio, two quads

Each quad gets its own model, but all models share the **same switch layout** and Betaflight carries the **same base configuration** on both ([`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt)). Speed and feel are changed only with the taming dial S1 on the radio.

| Model | Quad | Taming dial |
|---|---|---|
| `Velox 5in` | self-built, Velox F7 SE stack | 50 → 100 % throttle |
| `Argus 5in` | self-built, Argus ECO stack | 55 → 100 % throttle |
| `Meteor75` | Meteor75 Pro II whoop, with 1S alarms and Acro on SB ([guide](#33)) | 50 → 100 % throttle |
| `Sim` | Liftoff / Uncrashed / Velocidrone via USB joystick | optional |

**Binding is per receiver, not per model:** a receiver bound once connects to every model on the Pocket. **Model Match stays off**, so the rule is: **only one quad powered at a time.**

The dial works **also in flight** and announces its value on every 5 % change and when arming.


<a id="15-quick-setup-hardly-touching-the-radio"></a>

#### Quick setup: hardly touching the radio

The ready-made models from [`config/edgetx/`](../config/edgetx/README.md) and a binding phrase. The point is **fewer clicks on the radio, so fewer mistakes**: every setting comes from a checked file instead of dozens of menu entries. It does not replace care: the files still have to be checked carefully on every quad before the first flight (step 5 below and the checklist at the end of this section).

1. **Pocket on, USB-C to the PC, choose "USB Storage (SD)".** The only choice on the radio.
2. **On the PC:** ground station page in Chrome or Edge, tab [**Update**](#30-update-radio-and-quads-from-the-browser): **Choose SD card**, **Flash**, eject the drive, unplug. It keeps the old files first. By hand: back up `MODELS/`, then copy `model10.yml` (Velox), `model11.yml` (Argus), `model12.yml` (Sim), `model13.yml` (Meteor75), `SCRIPTS/TELEMETRY/mnvr.lua` and the files in `SOUNDS/en` onto the card.
3. **On the radio, once:** MDL → model list → `Velox 5in`.
4. **Bind without menus, with a binding phrase:** flash the Pocket's internal module and both RP3 receivers with the ExpressLRS Configurator, all with the **same binding phrase** (e.g. `subraum-fpv`), **LBT** and the same major version. Radio and quad then connect by themselves on power-up: no bind button, no Lua script, for both quads.
5. **Check without the radio menu:** quad on USB, Betaflight Receiver tab, props off. Move sticks, switches and the dial S1: throttle down ≈ 1000 µs in every dial position.

**Careful check before the first flight, every quad, props off:**

- [ ] Right model selected on the radio (name on the main screen matches the quad)
- [ ] Betaflight Receiver tab: roll, pitch, yaw, throttle move the right bars in the right direction (AETR), centre ≈ 1500
- [ ] Throttle stick down ≈ 1000 µs in **every** dial position; dial left with stick up ≈ 1500 µs (50 %), dial right ≈ 2000 µs
- [ ] Modes tab with the radio on: SA arms, Angle always on, SC middle = turtle, SC down = beeper, SD = GPS Rescue
- [ ] Callouts heard: flight mode on every SB move and after arming, dial value every 5 %
- [ ] Failsafe: radio off → RXLOSS within a second
- [ ] Only one quad powered at a time (both are bound to the same phrase)
- [ ] **Old models without the dial** (e.g. `POCKET`, `FPV DRONE`): after the unlock they would fly the quad **untamed at full power**. Delete them on the radio or move their files from `MODELS/` into `BACKUP/` on the SD card
- [ ] First hover with the dial **fully left**, low and calm

Everything else (switches, dial, callouts, timer, battery and link alarms) is already in the files. The telemetry sensors come from this Pocket's own model, so the alarms of step 6 work without "Discover new sensors".

The steps below explain every setting and are the way to build or fix the models by hand.

#### Overview

| Step | What | Where |
|---|---|---|
| 1 | Firmware and radio basics | SYS menu |
| 2 | Create the model `Velox 5in` | MDL → Setup |
| 3 | Channels: sticks and switches | MDL → Inputs, Mixer |
| 4 | ExpressLRS settings and binding | ELRS Lua |
| 5 | Check in Betaflight | Receiver and Modes tabs |
| 6 | Telemetry, alarms, callouts | MDL → Telemetry, Logical switches, Special functions |
| 7 | Taming dial S1 | MDL → Inputs, Global variables, Logical switches, Special functions, Mixer |
| 8 | Copy the model for the Argus and the simulator | MDL → Model select |
| 9 | Final checks and backup | channel monitor, USB storage |


<a id="15-switches-target-layout-every-model"></a>

#### Switches (target layout, every model)

![Pocket switch layout for both quads](images/pocket-switches.png)

*Same switches on every model. Schematic, not to scale.*

| Switch | Channel | Betaflight | Position → function |
|---|---|---|---|
| SA (2-pos) | CH5 = AUX1 | ARM | down = armed |
| SB (3-pos) | CH6 = AUX2 | ANGLE (always on) | down = start [manoeuvre](#31) (sticks centred), middle = record macro |
| SC (3-pos) | CH7 = AUX3 | TURTLE / BEEPER | up = nothing · middle = turtle · down = beeper |
| SD (2-pos) | CH8 = AUX4 | GPS RESCUE | down = GPS Rescue |
| dial S1 | – | – | taming: left = very tame (50 %), right = full (100 %); also in flight; in hold: height |
| SE (button) | CH9 = AUX5 | ALTHOLD + POS HOLD (Argus only) | press = hold on, press again = off ([hold button](#15-hold-button-se-argus-only)) |

**Which way is up?** Go by the number in the Receiver or Modes tab, not by the word: held differently, up and down swap. In these docs **up = 1000 = safe**, down = 2000.

| Value | SA | SB | SC | SD |
|---|---|---|---|---|
| **1000** ("up") | **off** | Angle | normal | normal |
| 1500 ("middle") | – | record macro (Meteor75: Acro) | turtle | – |
| **2000** ("down") | **armed** | manoeuvre, AI | beeper | GPS Rescue (Meteor75: beeper) |

Before every start all four stand on 1000 and the levers point the same way. Look once at which way that is on your radio and remember it: **it is the emergency stop.** (Noted on 2026-12-29: this pilot's SB points down at 1000.)

Arm must sit on **CH5 (AUX1)**: ExpressLRS sends that channel with every packet, the others in turn.

#### Step 1: Radio basics

1. **Cells:** two Panasonic NCR18650B, charge over USB-C until the radio shows full.
2. **Firmware (optional but recommended):** update EdgeTX with EdgeTX Buddy and the internal ELRS module with the ExpressLRS Configurator (**LBT**, same major version as the receivers, here 3.x). Back up the SD card first (step 9).
3. **SYS → Hardware → Calibration:** move both sticks through the full range, centre them, confirm. Do this once after every firmware update.
4. **SYS → Hardware → USB mode:** **Ask**, so the radio asks for Joystick / Storage / Serial on every USB plug-in.
5. **SYS → Radio setup:** default channel order **AETR**, voice language as preferred, radio battery alarm at the cell's low voltage.
6. **SYS → Hardware → Internal RF:** CRSF / ExpressLRS (default on the ELRS Pocket).

#### Step 2: Create the model `Velox 5in`

**MDL → Model select → New model** (choose a blank model or the quad template), then **MDL → Setup:**

1. **Name:** `Velox 5in`.
2. **Internal RF:** **CRSF** (ExpressLRS). External RF: off.
3. **Timer 1:** mode **THs** (runs while throttle is above zero), start **3:30**, countdown, voice announcements every minute. Persistent: off.
4. **Throttle warning:** on (the radio refuses to start the model with throttle up).
5. **Switch warning:** SA **up**, SC **up**; SB and SD not checked.
6. **Trims:** set the trims to **zero** and turn the throttle trim **off** (in the trim settings of the model or of each flight mode; the menu place depends on the EdgeTX version). Roll, pitch and yaw trims also stay at zero; Betaflight handles levelling.

#### Step 3: Channels

**MDL → Inputs** (defaults are fine for now; weights change in step 7):

| Input | Source | Weight | Expo |
|---|---|---|---|
| Ail | Ail | 100 | 0 |
| Ele | Ele | 100 | 0 |
| Thr | Thr | 100 | 0 |
| Rud | Rud | 100 | 0 |

Rates and expo stay in **Betaflight**. The radio only adds the taming dial.

**MDL → Mixer:**

| Channel | Source | Weight | Note |
|---|---|---|---|
| CH1 | [I] Ail | 100 | |
| CH2 | [I] Ele | 100 | |
| CH3 | [I] Thr | 100 | extended in step 7 |
| CH4 | [I] Rud | 100 | |
| CH5 | SA | 100 | ARM |
| CH6 | SB | 100 | ANGLE |
| CH7 | SC | 100 | turtle / beeper |
| CH8 | SD | 100 | GPS Rescue |

**MDL → Outputs:** leave all limits at −100 / +100 and subtrim 0. Betaflight expects 1000–2000 µs.


<a id="15-step-4-expresslrs-and-binding"></a>

#### Step 4: ExpressLRS and binding

**SYS → Tools → ExpressLRS** (Lua script):

| Setting | Value |
|---|---|
| Packet rate | **250 Hz** |
| Telem ratio | Std |
| Switch mode | Hybrid (wide also works) |
| Model Match | **off** (see [radio profiles](#15-one-radio-two-quads)) |
| TX power | **Dynamic**, max **100 mW** |

> **Never set the telemetry ratio to 1:4.** Betaflight from 2025.12 to 2026.12.1 can then hold the throttle at zero after arming: the motors idle and the sticks do nothing ([fix](https://github.com/betaflight/betaflight/pull/16157), in 2026.12.2). Another Meteor75 pilot saw the throttle jump to full after 3 s ([report](https://github.com/premshyam/vision-autopilot/pull/14)). The Meteor75 here runs 2026.6.1. **Std** is fine. The setting is stored per model: check it with each model selected.

**Bind** (once per receiver, valid for every model):

1. Quad on a battery, props off.
2. Either use the **binding phrase** (easiest, see [quick setup](#15-quick-setup-hardly-touching-the-radio)): same phrase in the radio module and on the receiver, set with the ExpressLRS Configurator or the receiver's WiFi page, or plug the quad battery in and out three times so the RP3 LED double-blinks (bind mode), then **ELRS Lua → Bind**.
3. The RP3 LED turns solid: bound.

#### Step 5: Check in Betaflight

USB to the PC, battery on the quad, props off.

1. **Receiver tab:** move every stick and switch. Roll, pitch, yaw, throttle move the right bars (channel map **AETR1234**); stick centre ≈ 1500, ends ≈ 1000 / 2000.
2. **Modes tab:** SA down = ARM yellow; ANGLE always yellow; SC middle = FLIP OVER AFTER CRASH, SC down = BEEPER; SD down = GPS RESCUE.
3. **Failsafe test:** switch the radio off. The Receiver tab must show **RXLOSS** / failsafe within a second. Radio on again, link back.

If a channel is reversed: fix it in **MDL → Outputs → Invert** for that channel, never in Betaflight.


<a id="15-step-6-telemetry-alarms-and-callouts"></a>

#### Step 6: Telemetry, alarms and callouts

*With the ready-made models everything in this step is already set. The easiest way to get them, and every newer version, is the tab [Update](#30-update-radio-and-quads-from-the-browser) of the ground station page: choose the card, **Flash**.*

**MDL → Telemetry → Discover new sensors** (quad on, linked). Betaflight sends, among others: `RxBt` (quad battery), `Curr`, `Capa`, `RQly` (link quality), `RSSI`, `Sats`, `GPS`, `FM` (flight mode).

**MDL → Logical switches:**

| Switch | Function | Values | Purpose |
|---|---|---|---|
| L01 | a<x | RxBt < 21.0 V, duration 2 s | quad battery low (3.5 V/cell) |
| L02 | a<x | RQly < 70 | link getting weak |
| L10 | AND | SA up (disarmed), second value empty | taming dial may change |

**MDL → Special functions:**

| Trigger | Action | Value |
|---|---|---|
| SA down | Play track | "armed", the dial value, then the flight mode |
| SA up | Play track | "disarmed" |
| SB moved | Play track | the flight mode, see below |
| L01 | Play value | RxBt, repeat every 10 s |
| L02 | Play track | "telemetry low" / haptic |


<a id="15-does-telemetry-arrive"></a>

##### Does telemetry arrive?

The battery warning can only work when the voltage of the quad reaches the radio. The ready-made models check that and say it:

| You hear | When | Means |
|---|---|---|
| **"telemetry okay"**, then the voltage | one second after the battery goes in, and after every landing | link and battery sensor are there, the voltage is plausible (over 15 V on 6S, over 2.5 V on 1S): the battery warning works |
| **"no telemetry"** and a vibration, every 10 s | the link is up for 8 s, but no voltage comes from the quad | the battery warning **cannot** work: do not take off. Betaflight: *Telemetry* on, right voltage meter |
| nothing at all | no link, or the quad runs on USB only | wait, or put the battery in |
| "telemetry lost" | the link breaks off in flight | said by EdgeTX itself |

The start page of the script (**TELE** key) shows it too: **TELE OK 4.3V 100%** or a blinking **NO TELEMETRY**.

"Telemetry okay" and "no telemetry" are sound files of our own, `telok.wav` and `telnok.wav`; the [Update tab](#30-update-radio-and-quads-from-the-browser) brings them onto the card. Without them the radio only says the voltage, which tells the same. Built as L27 to L29; an own model gets the same with: L27 = L17 AND L28, delay 1 s, only disarmed (SA up); L28 = RxBt over the plausible voltage; L29 = L17 AND NOT L16, delay 8 s; special functions *Play track* and *Play value RxBt* on L27, *Play track* every 10 s on L29.

##### Every switch says what it does

| Switch | You hear |
|---|---|
| **SA** arm | "armed", dial value, flight mode · "disarmed" |
| **SB** mode | "angle mode" · "acro mode" and a vibration · "angle mode, auto" ([more](#15-flight-mode-callouts)) |
| **SC** | "turtle mode on" · "turtle mode off" · "buzzer active" · "buzzer off" |
| **SD** | 5 inch: "rescue mode active", "off" · Meteor75: "buzzer active", "off" |
| **SE** (Argus) | "position hold on", "off" and a vibration |
| **S1** dial | the value, every 5 % |

And without a switch, from the radio's own measurements and from what the quad reports:

| You hear | When |
|---|---|
| **"crash alarm"** and a vibration, every 4 s | the quad was armed and has switched itself off, or it lies upside down for more than 2 s. Not in turtle mode. SA off ends it |
| **"not armed"** | SA is on, but after 3 s the quad still has not armed: throttle not down, not level, no GPS fix ... |
| **"failsafe active"** | the quad reports failsafe |
| **"signal low"** and the link quality | below 70 %, every 5 s |
| **"battery low"** / **"please land"** and the voltage | 3.6 / 3.5 V per cell |

A switch flipped through its middle position stays silent there. The three alarms from the quad come from `mnvr.lua`, so the script has to stand on the model's first telemetry screen (in the ready-made models it does). *Crash alarm needs telemetry: with a broken link the radio says "telemetry lost" instead.*


<a id="15-flight-mode-callouts"></a>

##### Flight mode callouts

The ready-made models say the flight mode, so it cannot be mixed up. They say it when the model is loaded, every time SB moves, once more right after arming, and when turtle mode or GPS Rescue goes off again:

| SB | Velox, Argus | Meteor75 |
|---|---|---|
| 1000 | "angle mode" | "angle mode" |
| 1500 (middle) | "angle mode" | **"acro mode"** and a vibration |
| 2000 | "angle mode, auto" | "angle mode, auto" |

"Auto" means: in this position manoeuvres and the AI may steer. Flipping quickly through the middle stays silent there. The `Sim` model says no flight mode: the game decides that, not the radio.

**Cross-check with the quad:** the callout follows the switch. The quad itself reports the mode it is really in (telemetry sensor `FM`), and `mnvr.lua` compares the two. If they differ for 3 s, for example because the Velox model is selected while the Meteor75 flies, the radio says "switch warning" and the real mode, vibrates, and repeats it every 5 s.

All of it uses the standard English EdgeTX voice files, nothing to copy. Built as L22 to L26 and special functions 14 to 23 in [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py); a test plays the switch sequence through with the switch logic of EdgeTX.

Test: with the quad on the bench, pull the voltage alarm up to 25 V for a moment and check the voice warning, then set it back to 21.0 V.


<a id="15-step-7-the-taming-dial-s1"></a>

#### Step 7: The taming dial (S1)

The dial on the Pocket (S1) sets throttle and stick travel stepless, from very tame (left) to full (right). It works in flight too and announces its value. Concept and alternatives: [tuning, way C](#16).

![Taming dial](images/taming-dial.png)

**7a · Betaflight last:** the shared base is very tame on its own (50 % throttle, calm rates). Only when steps 7b–7g are done and the check in 7h passes, paste [`config/shared/radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) on each quad, so the limits do not multiply:

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
set thr_mid = 19
save
```

**7b · Dial inputs** (MDL → Inputs, two new lines; S1 left = −100, right = +100):

| Input | Source | Weight | Offset | Result |
|---|---|---|---|---|
| Dial | S1 | 25 (Argus 23) | 75 (Argus 77) | 50 … 100 (Argus ≈ 54 … 100) |
| DialS | S1 | 20 | 80 | 60 … 100 |

**7c · Global variables** (MDL → Global variables):

| GV | Name | Range | Use |
|---|---|---|---|
| GV1 | Thr | 50–100 | throttle scale in %, set by the dial |
| GV2 | Stk | 60–100 | stick travel roll/pitch in %, set by the dial |

**7d · Logical switches:**

| Switch | Function | Values | Purpose |
|---|---|---|---|
| L18 | \|Δ\| ≥ x | GV1, x = 5 | the dial moved by 5 % or more |

**7e · Special functions:**

| Trigger | Action | Value |
|---|---|---|
| ON | Adjust GV1 | source **[I] Dial** |
| ON | Adjust GV2 | source **[I] DialS** |
| L18 | Play value | GV1 ("65 percent") |
| SA down (arm) | Play value | GV1, the start value |

**Turning the dial in flight:** at the same stick position the power changes, so the quad climbs (dial right) or sinks (dial left). Turn it slowly, about 5 % at a time, with height and space, and correct with the throttle stick. Never near the ground and never during landing. Listen to the callout before every arm.

*Option, freeze while armed:* set the trigger of both Adjust functions to **L10** (SA up) instead of ON.

**7f · Throttle mix** (MDL → Mixer, CH3), three lines:

| Line | Source | Weight | Offset | Multiplex |
|---|---|---|---|---|
| 1 | [I] Thr | 100 | 100 | Add |
| 2 | MAX | **GV1** | 0 | **Multiply** |
| 3 | MAX | −100 | 0 | Add |

**7g · Stick travel** (MDL → Inputs): set the weight of **Ail** and **Ele** to **GV2**. Yaw stays at 100.

**7h · Check, props off:**

1. **MDL → Channel monitor**, throttle stick fully down: CH3 = **−100 in every dial position**. If not, the quad will not arm or has no idle; fix line 1–3 first.
2. Throttle stick fully up: CH3 = 0 with the dial fully left (50 %), +100 fully right.
3. Turn the dial: CH3 at full stick follows it, and every 5 % the radio announces the value.
4. Betaflight Receiver tab: stick down ≈ 1000 µs in every dial position.


<a id="15-hold-button-se-argus-only"></a>

#### Hold button SE (Argus only)

Only in the **Argus model**; the Velox does not hold, its model has no hold button. **Locked** until the Argus flies and has [`hold-modes.txt`](../config/argus-5in/hold-modes.txt) pasted (ALTHOLD + POS HOLD on AUX5, Betaflight 2025.12 or newer).

| | SE not pressed (normal) | SE pressed once (hold) |
|---|---|---|
| Betaflight mode | Angle | **Position Hold + Altitude Hold** |
| Throttle stick | throttle, scaled by the dial | ignored |
| Dial S1 | taming 50 → 100 % | **height:** middle = hold, right = climb, left = sink |
| Right stick | flies | moves the quad; let go = it stays |
| Callout | "Position hold off" | "Position hold on" + vibration |

**How it behaves**

- **Switch on:** only while armed and with the **dial in the middle** (it says about "77 percent" there). Dial elsewhere: nothing happens, so the quad cannot shoot up or drop the moment hold starts.
- **Switch off:** press SE again, any time, dial anywhere. Disarming also switches it off, so the next arm is never blocked.
- **After switching off,** throttle is the stick again and the taming jumps to where the dial stands (spoken). Have the throttle stick near hover before pressing.
- **Without a GPS fix** only the height is held (OSD: `POS HOLD FAIL`); the quad drifts with the wind.
- In hold the taming is frozen; it follows the dial again after switching off.

**Unlock:** after the 3-minute hover test, put the Argus hover point into `ap_hover_throttle` (and the hold offset, see below), paste `hold-modes.txt`, then on the radio MDL → Global variables → **GV3 "Hld" = 1** (0 = button locked). First test: [Argus first flight](#12-hold-button-test).

**Sounds:** `poshon.wav` and `poshof.wav` from the standard EdgeTX English voice pack, already on the Pocket's SD card.

**Technical:** sticky switch L03 (set by L04 = SE pressed + armed + dial middle L07 + unlocked L09, reset by L05 = SE pressed or disarmed) puts CH9 (AUX5) to +100 and replaces CH3 with the dial (weight 60, offset −26: middle = `ap_hover_throttle` 1370 µs, dial left stays above `min_check`; offset = (hover − 1500) / 5, set in `site-tools/edgetx_models.py`). Betaflight holds within `alt_hold_deadband = 30` % around hover, so the dial middle does not have to be exact.


<a id="15-step-8-argus-and-simulator-models"></a>

#### Step 8: Argus and simulator models

1. **MDL → Model select → Copy** `Velox 5in`, rename to `Argus 5in`.
2. Change the input **Dial** to weight 23, offset 77, so the Argus starts at about 55 %.
3. Same Betaflight base on the Argus: paste [`config/shared/base-both-quads.txt`](../config/shared/base-both-quads.txt) (very tame), and the [unlock](../config/shared/radio-taming-unlock.txt) once its dial works. Differences in feel are handled with the dial range on the radio.
4. Copy again for `Sim`: Internal RF **off**, dial optional. Simulator use:
    1. Turn the Pocket **on first**, then plug in USB-C. With the radio off it only charges.
    2. Choose **USB Joystick (HID)**.
    3. In the simulator (Liftoff, Uncrashed, Velocidrone): select the radio, calibrate, assign axes, bind arm to SA.
    4. Use the same rates as Betaflight (Actual, centre 70 with the dial fully right, max 670).

**Only one quad powered at a time:** with Model Match off, every bound quad that is switched on listens to the radio.

#### Live telemetry and manoeuvres

Live telemetry and map on the PC: [ground station](#30). 31 scripted manoeuvres (tuning tests, figures, training, fun, macro) from the radio: [scripted manoeuvres](#31).

#### Step 9: Final checks and backup

- [ ] Channel monitor: throttle down = −100 in every dial position, in every model
- [ ] Betaflight Receiver and Modes tabs checked on each quad
- [ ] Failsafe test done (radio off → RXLOSS)
- [ ] Battery in: "telemetry okay" and a plausible voltage
- [ ] Voice: armed/disarmed, flight mode, dial value, battery and link alarms heard
- [ ] **Backup:** radio on, USB, **USB Storage (SD)**, copy `MODELS/` and `RADIO/radio.yml` to the PC (and into [`config/edgetx/`](../config/edgetx/) of this repo)
- [ ] Optional: open the backup in **EdgeTX Companion** to edit and simulate on the PC

Before the first flight with the dial: hover with the dial **fully left**, it must feel like the old Betaflight beginner setup. Then follow the [field cheat sheet](#20).

<sub>[↑ contents](#contents) · [this chapter alone](15-radio.md)</sub>


<a id="16"></a>

### Taming dial: slower or faster with one turn

The dial **S1** on the Pocket scales throttle and stick travel together, stepless from 50 to 100 %, also in flight, with a spoken callout. Betaflight carries the same base on both 5" quads ([`base-both-quads.txt`](../config/shared/base-both-quads.txt)), and that is **very tame by default** (50 % throttle, calm rates): a quad is safe even before its radio is set up. Only when the dial works, [`radio-taming-unlock.txt`](../config/shared/radio-taming-unlock.txt) hands the taming to the radio.

![Taming dial: throttle and stick travel per dial position](images/taming-dial.png)

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | Feels like |
|---|---|---|---|
| fully left | 50 % / 60 % | 55 % / 60 % | current beginner setup |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | a bit livelier |
| middle | 75 % / 80 % | ≈ 78 % / 80 % | confident cruising |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | almost full |
| fully right | 100 % / 100 % | 100 % / 100 % | full power |

The Argus range starts 5 % higher (lower KV), so both quads feel about the same at the same dial position.

#### What is set where

| What | Where |
|---|---|
| Throttle scale and stick travel | **radio**: S1 → GV1 / GV2. Each quad has its own model with its own range |
| `thr_mid`, `thr_expo`, modes, failsafe, OSD, battery alarms | **Betaflight**, the same base |
| `angle_limit`, PIDs, filters, VTX, GPS Rescue | **Betaflight**, per quad |
| Throttle limit in Betaflight | **50 %** in the base, **OFF** after the unlock |
| Timers, callouts, alarms | **radio** |

**Never limit the same thing twice.** If the radio scales throttle and Betaflight limits it too, the two multiply (50 % × 50 % = 25 %) and nobody knows what is active.

#### Setting it up

The finished models do all this already ([copy them](../config/edgetx/README.md), or [click by click](#15-step-7-the-taming-dial-s1)). What is in them:

##### 1. Throttle scaled by the dial

Throttle must always reach the bottom (−100 % = 1000 µs), whatever the scale, otherwise the quad will not arm and has no idle. The formula is:

```latex
T_{out} = -100 + (T_{stick} + 100) \cdot k \qquad k = 0.5 \ldots 1.0
```

EdgeTX **MDL → Mixer**, throttle channel (CH3 with AETR order), three lines:

| Line | Source | Weight | Offset | Multiplex | Result |
|---|---|---|---|---|---|
| 1 | Thr | 100 | 100 | Add | 0 … 200 |
| 2 | MAX | **GV1** (set by the dial, 50–100) | 0 | **Multiply** | × 0.5 … 1.0 |
| 3 | MAX | −100 | 0 | Add | −100 … +100 |

GV1 follows the dial S1 at all times (step 3), also in flight.

**Check before every first flight with these mixes (props off):** EdgeTX channel monitor, throttle stick down: CH3 must read −100 in every dial position. Throttle stick up: CH3 follows the dial (left 0 = 50 %, right +100 = 100 %). Then in the Betaflight Receiver tab: stick down = about 1000.

##### 2. Stick travel from the dial

**MDL → Inputs:** Ail and Ele get weight **GV2** (60–100, also set by the dial). Yaw stays at 100. In Angle mode the reduced stick travel also limits the tilt (60 % stick ≈ 60 % of `angle_limit`); in Acro it limits the rotation rate.

##### 3. Live in flight, announced on change

| Element | Setting | Purpose |
|---|---|---|
| Input "Dial" | source S1, weight 25, offset 75 (Argus: 23 / 77) | dial left = 50 (Argus ≈ 55), right = 100 |
| Input "DialS" | source S1, weight 20, offset 80 | dial left = 60, right = 100 |
| SF: ON → Adjust GV1 | source [I] Dial | throttle scale follows the dial |
| SF: ON → Adjust GV2 | source [I] DialS | stick travel follows the dial |
| L18: \|Δ\| ≥ x | GV1, x = 5 | the dial moved by 5 % or more |
| SF: L18 → Play value | GV1 | spoken value, e.g. "65 percent" |
| SF: SA down → Play value | GV1 | announces the value when arming |

**Turning the dial in flight:** at the same stick position the power changes, so the quad climbs (dial right) or sinks (dial left). Turn it slowly, about 5 % at a time, with height and space, and correct with the throttle stick. Never near the ground and never during landing.

Before every arm, listen to the callout: a dial bumped in the bag means a different start value.

**Option: freeze while armed.** Set the trigger of both Adjust functions to **L10** (SA up = disarmed) instead of ON. Then the GVs keep their value in flight and follow the dial again after disarming; useful for the very first flights.

The clicks are in [radio setup, step 7](#15-step-7-the-taming-dial-s1).


<a id="16-4-betaflight-the-unlock"></a>

##### 4. Betaflight: the unlock

Only once the dial is checked, props off:

```
rateprofile 0
set throttle_limit_type = OFF
set throttle_limit_percent = 100
set roll_rc_rate = 7
set pitch_rc_rate = 7
set thr_mid = 19
save
```

Keep `angle_limit` and `thr_expo`. **Why `thr_mid` changes:** hover needs ≈ 18.5 % throttle. Before, that was 37 % stick × 50 % limit; now Betaflight gets the scaled signal and sees ≈ 19 % at hover whatever the dial says. With the dial fully left the hover stick stays at about 37 %, further right it moves lower. The first hover fully left should feel like the old setup; then check `thr_mid` from that flight's blackbox (`tools/bbl_summary.py`, `hover_stick`).

#### Learning plan

| Sessions | Dial position |
|---|---|
| first 5–10 packs | fully left |
| when hover and landing feel relaxed | a quarter turn |
| when forward flight and turns feel relaxed | half |
| later | three quarters, then right |

Raise it in small steps, in flight with height and space or on the ground between packs. Go back left at any time if it gets too lively. Mark the dial position with tape or a pen so it does not move by accident; the radio announces the value on every change and when arming.

#### Good to know

- **The limit is invisible in the blackbox:** the log only shows a smaller stick input.
- **Someone else's radio flies the quad untamed.** Every quad needs its own radio model.
- A mistake in the throttle mix can stop arming or idle: the channel monitor check is mandatory. After every change: props off, Receiver tab, Modes tab, then a short hover at low height.
- Some Pocket pots jitter; 1 to 2 % does not matter, a worn pot can be replaced cheaply.
- **Editing on the PC:** EdgeTX Companion in the version of the radio, radio on **USB Storage (SD)**, *Read Models and Settings from Radio*, save a copy, edit, write back. Its simulator shows the channels live.

##### Optional: rates from the same dial in Betaflight

Instead of reducing stick travel on the radio, Betaflight can set the centre rate from the dial. Put S1 on its own channel (MDL → Mixer, **CH10** = AUX6, source S1, weight 100) and add an adjustment:

| When channel | is in range | then apply | via channel |
|---|---|---|---|
| AUX6 | 900–2100 | Pitch & Roll RC Rate | AUX6 |

Centre 55, scale so that dial left gives 40 and dial right gives 70; check live on the PID Tuning tab (props off). Then leave the stick weight (GV2) at 100.

#### Ways not taken

| Way | How | Why not |
|---|---|---|
| **Betaflight rate profiles** | three profiles with 50 / 65 / 80 % throttle limit (`throttle_limit_type = SCALE`) and RC rate 4 / 5 / 6, chosen by a 3-position switch on a free channel (Adjustments tab: *Rate Profile Selection*), shown in the OSD | only three stages, throttle cannot be set steplessly from a pot, the quad has to be connected to change one. Good points: the limit is in the blackbox, and the quad stays tamed on any radio |
| **Five stages on the radio** | the same mixes, but GV1 and GV2 come from five flight modes, stepped with the throttle trim buttons and only while disarmed: 50 / 60 / 70 / 85 / 100 % | the dial does the same without steps and in flight |

<sub>[↑ contents](#contents) · [this chapter alone](16-tuning-betaflight-vs-radio.md)</sub>


<a id="31"></a>

### Scripted manoeuvres from the radio

A Lua script on the Pocket flies 31 short, repeatable manoeuvres: 15 tuning tests for the blackbox, figures, training patterns, a few fun moves and a recorded stick macro. [`tools/tuning_report.py`](../tools/tuning_report.py) turns the blackbox log of the tuning tests into a report. **No PC and no firmware change**: the script runs on the radio and its commands go out over ELRS like normal stick movements.

> **Status:** written and checked in a Lua test harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua): sequences, abort, record and replay). First tried in the simulator on 2026-12-27: that found the stick lock-out after a manoeuvre, fixed the same evening (see troubleshooting). **Try everything in the simulator first** (model `Sim`).

#### Two ways to start

| | From the radio | From the PC page |
|---|---|---|
| Needs | the Pocket only | Pocket on USB with **USB-VCP = LUA**, `tools/live_telemetry.py`, browser |
| Choose | TELE screen: group, manoeuvre, size | radio screen or the Manoeuvres card on the page |
| Start | centre the sticks, **SB down** = runs at once | centre the sticks, **SB down** = ready, then **Start** on the page |
| Stop | SB up, or move a stick | SB up, move a stick, **Stop** / Space / Esc, or close the page (0.5 s) |
| Radio shows | state top right | **PC** + state top right |

The radio decides by itself: while the PC page is connected, SB down only gives permission and the start comes from the page; without the PC, SB down starts directly. Details: [start from the radio](#31-start-from-the-radio), [start from the PC page](#31-start-from-the-pc-page).

#### Safety first

| Rule | How it is enforced |
|---|---|
| Throttle stays with the pilot | the script has no throttle output at all |
| Arming stays with the pilot | SA only, the script cannot arm |
| Angle mode only | Angle is always on in Betaflight ([base config](../config/shared/base-both-quads.txt)) |
| Small commands | size 10–40 % stick, hard limit 60 % in the script |
| Stop at once | **SB up** or **any stick moved** (roll, pitch or yaw > 10 %) |
| Stop even if the script hangs | the radio itself checks SB and the sticks (logical switches L11–L15), not only the script |
| Override | The manoeuvre is **added** to the sticks, never replaces them. Any stick out of the centre switches L15 off on the radio side, at once, also if the script hangs. Manoeuvres are at most 24 s. |

In the open category (A3) the pilot must be able to take over at any time; these manoeuvres are pilot-supervised, not autonomous. Fly them with height (3–5 m), in open space, line of sight.

#### Manoeuvres

Numbers are the manoeuvre ids (used by the PC link); the radio and the PC page show them by group. Times include the 1 s settle at the start.

**Tuning (with the [blackbox test settings](../config/shared/blackbox-test.txt))**

| # | Name | What it does | Time |
|---|---|---|---|
| 1 | **STEP** | 4 roll steps (±size, 0.3 s each), then 4 pitch steps: step response | 18 s |
| 14 | **SWEEP** | roll, then pitch, swings faster and faster, 0.5 → 5 Hz, 9 s each: frequency response for PID tuning | 21.5 s |
| 15 | **BRAKE** | 2 s forward, hard brake (double size, max 60 %), 2 s to settle: braking and bounce-back | 6 s |
| 16 | **YAWSTEP** | 4 yaw steps each way | 9.5 s |
| 17 | **DRIFT** | 10 s hands off (sticks held centred by the script): with GPS the track shows the wind | 11.5 s |
| 22 | **DOUBLET** | 0.2 s + then 0.2 s −, 3 times per axis (roll, pitch): overshoot and ringing | 9 s |
| 23 | **3-2-1-1** | pulses of 0.45 / 0.3 / 0.15 / 0.15 s with changing sign, twice per axis: system identification | 10 s |
| 24 | **PRBS** | pseudo-random ± pattern, 0.1 s per bit, 8 s per axis, the same every time: frequency response | 19 s |
| 25 | **MULTISTEP** | steps at ¼, ¾ and 1½ × size: does it react the same to small and large inputs? | 13.5 s |
| 26 | **RAMP** | tilt slowly 0 → size → 0 → −size → 0, 2 s each: does the angle follow smoothly (I-term)? | 18.5 s |
| 27 | **SNAP** | +size to −size directly, 0.5 s each: bounce-back, D-term | 7.5 s |
| 28 | **FFTEST** | same tilt reached in 0.1 s and in 0.5 s, twice per axis: feedforward | 17.5 s |
| 29 | **CROSS** | 0.6 s steps on roll, then pitch, then yaw: how much the other axes move (coupling) | 19.5 s |
| 30 | **YAWSWEEP** | yaw swings faster and faster, 0.3 → 3 Hz in 12 s | 13.5 s |
| 31 | **WINDROSE** | turn 90°, 4 s still, four times: wind direction and strength from the GPS track | 23.5 s |

**Figures**

| # | Name | What it does | Time |
|---|---|---|---|
| 2 | **SQUARE** | 2 s forward, brake, right, back, left | 15.5 s |
| 7 | **TRI** | triangle, 3 legs of 2 s, brake after each | 11 s |
| 8 | **PENTA** | pentagon, 5 legs of 1.5 s | 15 s |
| 9 | **STAR** | five-point star (legs turn 144°) | 15 s |
| 10 | **NOSESQ** | square nose first: forward, brake, turn right 90°, four times | 20.5 s |
| 3 | **SPIN** | slow yaw right for 6 s | 7.5 s |
| 4 | **CIRCLE** | forward + yaw right for 8 s, brake | 10 s |
| 5 | **EIGHT** | circle right, then circle left, brake | 18 s |

**Training**

| # | Name | What it does | Time |
|---|---|---|---|
| 11 | **SLALOM** | forward with a smooth left/right roll, 3 swings | 8 s |
| 12 | **ZIGZAG** | forward, roll switches hard left/right every 1.2 s | 8 s |
| 13 | **PENDUL** | swings left/right in place, 4 times | 9.5 s |

**Fun**

| # | Name | What it does | Time |
|---|---|---|---|
| 18 | **WAVE** | 3 × quick roll left/right | 3.3 s |
| 19 | **YES** | nods 3 × (pitch) | 3.3 s |
| 20 | **NO** | shakes its head 3 × (yaw) | 3.3 s |

**Macro**

| # | Name | What it does | Time |
|---|---|---|---|
| 6 | **MACRO** | replays up to 20 s of your own sticks | as recorded |
| 21 | **MACRO-R** | the recording backwards with inverted sticks, so the quad roughly flies back; wind makes it inexact | as recorded |

Not included on purpose: flips and rolls (not possible in Angle, too risky automatically), anything with throttle (punch, climbs), cinematic moves (orbit, dronie, pan, spiral; maybe later).

In Angle mode the stick sets the tilt angle (size 20 % = a fifth of `angle_limit`), so wind moves the quad: the square will not be perfect. On the Argus with [Position Hold](#15-hold-button-se-argus-only) the sticks mean speed instead of tilt, which makes the shapes much cleaner.

Spin, circle and the 90° turns of NOSESQ depend on the yaw rate: change `YAW90` (NOSESQ) or the durations in the script if a turn is too short or too long. SWEEP and the fun moves are quick; start them with size 10–20.

#### Install

1. Copy [`config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) to **`SCRIPTS/TELEMETRY/`** on the Pocket's SD card.
2. Copy the current models `model10.yml`–`model12.yml` from [`config/edgetx/MODELS/`](../config/edgetx/MODELS/) (they contain the mixes, switches and the telemetry screen).
3. On the radio: main screen → **TELE** (page key) shows the "Manoeuvres" screen. No error message = script loaded.


<a id="31-start-from-the-radio"></a>

#### Start from the radio

1. **Select:** on the Manoeuvres screen, **ENTER** moves between the three fields *group* (top left), *manoeuvre* (second line) and *size* (top right); scroll changes the selected one. Groups: TUNING, FIGURES, TRAINING, FUN, MACRO. Only while idle.
2. **Fly** in Angle to 3–5 m, hover, **centre roll, pitch and yaw** (throttle stays yours).
3. **SB down:** "start", the manoeuvre runs. Keep the throttle steady.
4. It ends by itself ("stop"), or flip **SB up**, or move a stick: you have the quad back at once.
5. To run it again: SB up, then down.

**Macro:** select MACRO, SB from up to **middle** = recording starts (beep), fly the move with roll, pitch and yaw, SB **up** = recording ends (up to 20 s). Then centre the sticks and **SB down** = replay. Throttle is not recorded; hold it as during the recording.


<a id="31-start-from-the-pc-page"></a>

#### Start from the PC page

The [ground station](#30) page has a **Manoeuvres** card: choose the manoeuvre and size, **Start**, **Stop**, **Record macro**, with progress and the SB state.

1. Radio: SYS → Hardware → **USB-VCP = LUA** (instead of Telemetry Mirror). The script then also sends the telemetry to the page, so all values stay live.
2. `python tools/live_telemetry.py --port COM5`, open http://localhost:8080. The footer shows "radio script (LUA)", the card shows "SB up".
3. Fly, hover, centre the sticks, **SB down**: the card shows **SB ready**, the radio says nothing and waits (while the PC is connected, SB down does not start by itself).
4. **Start** on the page. **Stop**: button, **Space** or **Esc** on the keyboard, SB up, or move a stick.

Extra rules for the PC link:

- No start without **SB down** and centred sticks; the radio refuses and beeps.
- The page sends a heartbeat every 0.2 s while it is open. If it stops for 0.5 s (browser closed, tool stopped, cable pulled), a run started from the PC ends.
- All radio-side limits stay: L15 with SB and the stick check.


<a id="31-tuning-report-from-the-blackbox"></a>

#### Tuning report from the blackbox

After a session with the tuning manoeuvres (paste [`blackbox-test.txt`](../config/shared/blackbox-test.txt) first):

```
python tools/tuning_report.py LOG00001.BBL
```

For every flight in the log it writes a folder `…-tuning/` with `report.md` and three plots:

| Part | What it shows | Best manoeuvres |
|---|---|---|
| Step response | rise time, overshoot, settling per axis (deconvolution of gyro against setpoint) | STEP, DOUBLET, 3-2-1-1, MULTISTEP, SNAP, CROSS |
| Frequency response | bandwidth (−3 dB) and phase delay, setpoint → gyro | SWEEP, YAWSWEEP, PRBS, 3-2-1-1 |
| Tracking | error and lag of gyro behind setpoint while manoeuvres run | all, RAMP and FFTEST in particular |
| Coupling | how much the other axes move while one is driven | CROSS |
| Noise | gyro spectrum in calm hover, filtered and unfiltered (GYRO_SCALED) | DRIFT, WINDROSE, any hover |
| Hints | rules of thumb (P, D, feedforward, filters, coupling); change one thing at a time | – |

![Example step response from the self-test](images/tuning-report-step.png)

![Example frequency response from the self-test](images/tuning-report-frequency.png)

*Example from the self-test ([`site-tools/tuning_report_test.py`](../site-tools/tuning_report_test.py)): a known system with 16 % overshoot is found again. DRIFT and WINDROSE are read from the GPS track on the map instead (wind).*

#### Sounds and screen

| You hear | Meaning |
|---|---|
| "start" | manoeuvre runs |
| "stop" | manoeuvre finished, or stopped with SB / from the PC |
| low beep | refused: sticks not centred, SB not down, no recording yet, or aborted by a stick |
| short high beep | macro recording starts or ends |

The screen (TELE page) shows the group top left, size top right, the manoeuvre in the second line with its place in the group, a one-line description, then the state: elapsed time and commands while running, the last message while idle. **PC** in the top line means the PC page is connected; then SB down only arms, the start comes from the page.

| Without PC | With PC page (USB-VCP = LUA) |
|---|---|
| SB down starts the selected manoeuvre at once | SB down = ready; **Start** on the page |
| choose on the radio | choose on the radio or the page |
| SB up / stick = stop | SB up / stick / page **Stop** / Space / Esc = stop; page closed = stop after 0.5 s |

#### Troubleshooting

| Problem | Fix |
|---|---|
| No Manoeuvres screen, or "Script error" | `mnvr.lua` exactly in `SCRIPTS/TELEMETRY/`; model from this repo (it has the telemetry screen); restart the radio |
| SB down does nothing | sticks not centred (low beep), PC connected (**PC** shown: start on the page), or a run already ended: SB up and down again |
| Manoeuvre stops at once | a stick is off-centre (more than 10 %): check the trims and stick calibration |
| Roll, pitch and yaw dead for up to 25 s after a manoeuvre, only throttle works | models before 2026-12-27 evening: L15 had a 25 s "duration", which in EdgeTX keeps the switch **on** for at least that time, and the mixes replaced the sticks. Copy the current models from `config/edgetx/MODELS/`; `site-tools/edgetx_models_test.py` checks this |
| Quad moves the wrong way | check the channel monitor: CH1/CH2/CH4 must move in the same direction as the sticks would |
| Turns too short or too long | change `YAW90` at the top of the script |
| Page shows "radio script not connected" | radio USB-VCP must be **LUA**, the Manoeuvres screen model must be active, tool started with the right port |
| In the simulator it flips or spins | set the simulator to Angle (self-level); leave CH6 unassigned |

#### Simulator first

The `Sim` model has the same script and switches. In Liftoff, Velocidrone or similar: arm, take off, try each manoeuvre and every way to stop (SB up, stick, time). Only then on the Velox.

#### How it works

```mermaid
flowchart LR
  S[mnvr.lua<br>telemetry script] -->|GV4 roll · GV5 pitch · GV6 yaw · GV7 active| L{L15<br>SB down · GV7 > 0<br>sticks centred}
  L -->|on| M[Mixes CH1 / CH2 / CH4<br>GV4-6 added to the sticks]
  L -->|off| P[pilot sticks]
  M --> E[ELRS] --> Q[Betaflight, Angle]
  P --> E
```

| Part | Content |
|---|---|
| Global variables | GV4 `Rol`, GV5 `Pit`, GV6 `Yaw` (percent stick), GV7 `Act` (1 = running) |
| L11–L13 | roll, pitch, yaw stick within ±10 % (chained) |
| L14 | GV7 > 0 and sticks centred |
| L15 | SB down and L14, **no duration** (an EdgeTX duration keeps a switch on for at least that long) |
| Mixes | CH1, CH2, CH4 each get an `ADD` line "Mnvr" with weight GV4/5/6, active on L15; the stick line stays |
| PC link | USB-VCP = LUA. Radio → PC 5×/s: `T,…` telemetry (20 sensors, empty = not discovered) `M,state,sel,size,elapsed,total,sb,msg`; 20×/s `K,ail,ele,thr,rud,dial,sa,sb,sc,sd,ch1,ch2,ch3,ch4` (the last four: what the radio sends, in %; sticks in %, dial GV1 in %, switches −1/0/1). PC → radio: `H` heartbeat, `S,n,size` start, `R` record, `X` stop |

Everything is written by [`site-tools/edgetx_models.py`](../site-tools/edgetx_models.py); the script is plain Lua and can be read and changed in any editor.

#### Ideas for later

- **Punch test** (1 s full throttle) for [flight math](#24): needs throttle, so only with explicit throttle limits and on the Argus.
- Manoeuvres driven by the [object detection](#40) on the PC (follow an object): the USB link and the heartbeat are already there; it would send stick commands instead of a manoeuvre number.

<sub>[↑ contents](#contents) · [this chapter alone](31-scripted-manoeuvres.md)</sub>


<a id="17"></a>

### Video

The quad transmits analog video on 5.8 GHz. A Skydroid 5.8G OTG receiver acts as a USB webcam (UVC) on phones, tablets and PCs. Live telemetry and manoeuvre control on the PC are on the [ground station](#30) page.

#### Signal chain

![Video chain: one analog feed, four screens](images/video-chain.png)

*One analog feed from either quad, shown on phone, Quest and PC; detection runs as a second window.*

```
Camera HGLRC L2 --(video)--> FC (AT7456 OSD chip) --(video + OSD)--> VTX Unify Pro32 --(5.8 GHz)--> Skydroid --(USB)--> phone / PC
```

#### Setting up the VTX

- Power **25 mW** (EU limit), and only channels between 5725 and 5875 MHz: raceband **R3 to R6**.
- Never power a VTX without an antenna.

| Quad | Channel | How it is set |
|---|---|---|
| Velox | **R4 = 5769 MHz** | button on the VTX (SmartAudio is not connected). An earlier check showed 5865 MHz, so confirm it on the receiver after every change |
| Meteor75 | **R6 = 5843 MHz** | Betaflight → Video Transmitter, factory setting. The Skydroid shows 5847 MHz for it |


<a id="17-finding-the-channel-on-the-skydroid"></a>

#### Finding the channel on the Skydroid

Power the quad with its battery, then press the search button on the Skydroid. It locks onto the strongest signal.

#### Phone or tablet

Plug the Skydroid in via USB-C (OTG) and open a UVC app such as Skydroid FPV, FPViewer or USB Camera.

#### PC (Windows)

| Way | Good for |
|---|---|
| **[Ground station](#30-fpv-video-on-the-same-page)**, button **Camera** | flying and everything else: telemetry, flight line, recording. **59 ms** from camera to screen (Meteor75, Skydroid, Chrome; median of 20, 47 to 78 ms, screen lag included) |
| **ffplay**, double-click [`Low latency video.bat`](../tools/low_latency_video.ps1) | the bare picture without a player buffer. Finds ffmpeg or offers to install it, lists the cameras. F = full screen, Q = close. Delay not measured yet |
| VLC, OBS, Windows Camera | checking that a picture arrives. VLC: *Media → Open Capture Device*, DirectShow, caching 50 ms; its delay is too long for flying |

Only one program can use the receiver at a time. `Low latency video.bat` needs `low_latency_video.ps1` next to it ([tools folder](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools)). By hand:

```
ffmpeg -list_devices true -f dshow -i dummy
ffplay -f dshow -fflags nobuffer -flags low_delay -i video="USB2.0 PC CAMERA"
```

To compare two ways: ground station → **Latency** → **Counter mode**, point the quad at the counter, photograph counter and picture together; the difference is the delay.

#### OpenCV

[tools/fpv_view.py](../tools/fpv_view.py) shows the feed with a frame-rate counter and saves snapshots. [Object detection](#40) works on the same picture.

```
pip install opencv-python
python tools/fpv_view.py --device 1
```

#### Meta Quest as goggles

Tested: the Skydroid plugged into a **Meta Quest 2** works with the official **Meta Quest HDMI Link** app (Store, no developer mode). On Android phones the app nExt Camera works too. Full guide and test plan: [18-mixed-reality-quest.md](#18).

<sub>[↑ contents](#contents) · [this chapter alone](17-video.md)</sub>


<a id="18"></a>

### Mixed-reality FPV with a Meta Quest

The picture of every quad, the simulator or a DJI drone in the headset: [two ways](#18-two-ways-into-the-headset). Below also the plan for using a **Meta Quest 2** as FPV goggles for the analog quads: the Skydroid 5.8 GHz UVC receiver plugs into the headset, the FPV feed floats as a virtual screen, and passthrough shows the real surroundings around it.

**Status (2026-12-26):** ✅ **works.** The Skydroid receiver plugged straight into the Quest 2 shows the FPV feed in the official **Meta Quest HDMI Link** app, without developer mode or sideloading. Picture **and sound** from the receiver come through, with no noticeable delay. Option B (nExt Camera) is no longer needed; it also works on an Android phone. Next: latency, range and the first hover in the headset (phases 2–4).


<a id="18-two-ways-into-the-headset"></a>

#### Two ways into the headset

| | **Skydroid in the Quest** | **Button "Quest" of the ground station** |
|---|---|---|
| For | flying the whoop or the 5" quads with the headset on | everything else: [simulator](#41), [Liftoff](#42), [DJI camera](#40-the-camera-of-a-dji-drone), watching along |
| Way | receiver → headset, no PC, no Wi-Fi | PC → Wi-Fi → headset |
| Delay | the least there is, not noticeable | the PC's picture **plus** encoding, Wi-Fi and decoding |
| Tried | yes, [with the Quest 2](#18-option-a-meta-quest-hdmi-link-step-by-step-tested-works) | with an emulated Quest, **not yet with the real one** |

No picture comes without any delay. For a real flight take the left way.


<a id="18-the-button-quest"></a>

#### The button "Quest"

![The dialog behind the button: one address to type, and whether the headset is connected](images/ground-station-quest.png)

*Taken on a machine without a graphics card, so only 21 pictures a second.*

1. On the PC start `Ground station.bat` (or `Liftoff AI.bat`), choose a picture (**Play**, **Game window**, **Camera** or **DJI**), press **Quest**. Windows asks once whether Python may use the network: allow it for private networks.
2. In the Quest open the **browser** and type the address, about 20 characters. It stays the same as long as the PC keeps its address: make it a bookmark.
3. The picture is there after about two seconds. In this window it can be dragged and resized like any other.
4. **Big screen in my room** (your surroundings stay visible) or **Big screen in the dark**. The first time the Quest warns about the certificate, because this PC made it itself: **Advanced**, **Proceed**.

| Controller | Big screen |
|---|---|
| stick up, down | bigger, smaller |
| stick right, left | further away, closer, looks equally big |
| trigger | put it in front of me |
| grip | it stays with the head, like goggles; once more: it stands in the room |

- **Change the picture on the PC** whenever you like, simulator to camera to DJI: the headset goes on without a new connection. Battery, link, mode, speed and height come with it (tick box).
- **Delay, measured:** 20 to 32 ms from the picture on the PC to the picture in a second browser, half of it is waiting for the next screen refresh. That was one machine without Wi-Fi; your Wi-Fi comes on top. A weak PC makes it worse: on GitHub's test machine without a graphics chip it was 210 ms. The dialog shows the value of your own line while it runs.
- **Least delay:** PC on a network cable, Quest on 5 GHz or 6 GHz and close to the router, nothing else streaming.
- **The page has to stay visible on the PC.** A browser stops drawing the simulator in a hidden tab; the game window and the camera go on.
- **Who can watch:** only who has the address with its code, and only in your own network. Nothing else can be reached through it, no telemetry, no commands. **Switch off** closes it. It also works on a phone or a tablet.

How it works: the browser on the PC sends the picture straight to the browser in the headset (WebRTC, H.264, no buffer); [`headset.py`](../tools/headset.py) only brings the two together. Checked by [`headset_test.py`](../site-tools/headset_test.py), which reads the time out of the received picture.

#### Goal

| | |
|---|---|
| What | analog FPV feed as a movable, resizable window in the Quest, real world visible around it |
| Why | no extra goggles needed; quad, spotter and field stay visible during takeoff and landing; a large screen for cruising |
| Not the goal | racing: latency and weight are higher than with dedicated FPV goggles |

#### Hardware

| Part | Have | Notes |
|---|---|---|
| Meta Quest 2 | yes | passthrough is greyscale and coarse; a Quest 3 would give colour passthrough |
| Skydroid 5.8G OTG receiver (UVC) | yes | appears as a USB camera |
| USB-C OTG cable, short | yes | from the receiver to the Quest's USB-C port |
| USB-C hub with power delivery | optional | to power the Quest and the receiver from a power bank for long sessions |
| Power bank (USB-C PD) | optional | Quest 2 runs about 2 h on its own battery, less with the receiver attached |
| Receiver mount for the head strap | to print | PETG on the i3 Mega S; keeps the receiver and antennas off the face |

#### Software options

| Option | Install | Pros | Cons |
|---|---|---|---|
| **A: Meta Quest HDMI Link** (official) | Meta Store, no developer mode | official, panel app, works next to other apps; **tested: works** | – |
| **B: nExt Camera** (Android app) | sideload with developer mode | already proven with this receiver on the phone, low latency | needs developer mode and the APK |
| **C: Browser** | none, Quest browser | the [Quest button](#18-the-button-quest): any picture of the PC, big screen in the room | needs PC and Wi-Fi, more delay |

Order of tests: A first (no setup effort), then B, then C as an experiment.

| Option | Result |
|---|---|
| A: Meta Quest HDMI Link | ✅ works with the Skydroid on the Quest 2 (2026-12-26): video and audio, delay not noticeable |
| B: nExt Camera | ✅ on an Android phone; not needed on the Quest |
| C: Browser | works with an emulated Quest (2027-01-02), the real one is next |


<a id="18-option-a-meta-quest-hdmi-link-step-by-step-tested-works"></a>

##### Option A: Meta Quest HDMI Link, step by step (tested, works)

1. Quest on, charged above 50 %, latest system update installed.
2. In the headset: **Store** → search **"Meta Quest HDMI Link"** → install (free).
3. Plug the Skydroid receiver into the Quest's USB-C port (OTG cable).
4. Power up the quad (props off), so the receiver gets a picture.
5. Open **HDMI Link** from the Library. Allow camera/USB access when asked.
6. If the app finds no device: unplug and replug the receiver, restart the app. Still nothing → option A does not support this receiver; go to option B.
7. Picture visible → check the OSD is readable and note the result in this file.

##### Option B: sideloading nExt Camera, step by step

1. Meta Horizon app on the phone: **Devices → Headset settings → Developer mode** on (needs a Meta developer account, free).
2. Install **SideQuest** (or `adb`) on the PC, connect the Quest by USB, allow USB debugging in the headset.
3. Get the nExt Camera APK in a legitimate way, e.g. from the developer, or by exporting the app you installed on your own phone (`adb shell pm path pl.nextcamera`, then `adb pull`).
4. Install: drag the APK into SideQuest, or `adb install nextcamera.apk`.
5. In the Quest: **Library → Unknown sources → nExt Camera**.
6. Plug in the Skydroid, allow camera access, pick the USB camera.

#### Setup in the headset

1. Turn on **passthrough** (double-tap the side of the headset, or quick settings).
2. Open the app; place the FPV window slightly below eye level, at a comfortable distance.
3. Two layouts to try:
   - **Mixed reality:** small window, lots of real world around it. Good for takeoff, landing, hovering.
   - **Cinema:** large window, close. Good for cruising.
4. Enable the boundary/guardian in stationary mode, so the headset does not interrupt while standing still.


<a id="18-test-plan-step-by-step"></a>

#### Test plan, step by step

##### Phase 1: bench (at home) ✅ picture works, 10-minute run still to do

1. Props off. Quad on a battery, VTX on 25 mW, channel R4.
2. Skydroid in the Quest, app open (option A or B).
3. Scan the receiver to R4 (button on the Skydroid) until the picture is clean.
4. Check: picture stable, OSD readable (voltage, satellites), no stutter when moving your head.
5. Leave it running 10 minutes: does the Quest or receiver get hot, how much Quest battery is used?

Done when: picture in the Quest, OSD readable, 10 minutes without drop-outs.

##### Phase 2: latency

1. Phone with a stopwatch that shows milliseconds, placed in front of the FPV camera.
2. Second phone films the stopwatch and, in the same shot, the Quest view (cast the Quest to a phone/TV, or film through the lens).
3. Take 5 stills from the video; latency = real stopwatch time − time shown in the Quest.
4. Repeat with the phone (nExt Camera) and the laptop (browser) for comparison.
5. Write the three averages into this file.

Done when: latency known for Quest, phone and laptop.

##### Phase 3: range (garden or field)

1. Quad on the ground, armed is not needed, VTX powered.
2. Walk away step by step: 10 m, 25 m, 50 m, 100 m.
3. At each distance turn around once: does the picture break up when the body blocks the receiver?
4. Try the receiver mounted on the head strap versus hanging on the cable.

Done when: the picture is clean at the planned flying distance in every direction.

##### Phase 4: hover (field, with spotter)

1. Taming dial fully left. Spotter next to you.
2. Headset on, passthrough on, small FPV window (mixed-reality layout).
3. Arm, take off to 2 m, hover 1 minute, land. Repeat 3–5 times.
4. Try switching between passthrough view and the FPV window during the hover.
5. After the pack: how did orientation, latency and comfort feel? Note it.

Done when: 1–2 packs of calm hovering with takeoff and landing in the headset.

##### Phase 5: normal flights (with spotter)

1. Same setup, a few packs of easy cruising, larger window (cinema layout) if preferred.
2. Watch Quest battery and temperature between packs.
3. Decide: keep the Quest as goggles, use it only for cruising, or not at all. Note the decision here.

#### Printing the receiver mount

1. Search Printables/Thingiverse for a "Quest 2 strap mount" or design a simple clip (receiver size + strap width).
2. Material **PETG** (more heat- and impact-resistant than PLA), 3 walls, 30 % infill.
3. Mount the receiver at the back of the head strap or on the side, antennas pointing up, the short OTG cable along the strap.
4. Check the headset still sits balanced and the cable does not pull on the USB-C port.

#### Safety and rules

- Passthrough is a camera image, not your own eyes: it does **not** count as visual line of sight. A **spotter** stays mandatory, as with any FPV flight (see [02-regulations.md](#02)).
- Fly with the dial fully left for the first sessions in the headset.
- Know how to take the headset off quickly and where the disarm switch is, blind.
- Watch the Quest's battery: if it dies mid-flight the picture is gone. Start each session above 50 %, or use a power bank.
- The Quest 2 is not made for sun: direct sunlight on the lenses can burn the displays. Keep it covered when not on the head.

#### Spectators: sharing the picture

Two ways to let others watch. For the pilot, only the headset view counts; never fly from a mirrored picture.

##### A: Cast from the Quest (shows the headset view)

| Target | How |
|---|---|
| Phone | Meta Horizon app → cast icon → choose the headset → Start. Phone with Bluetooth on, same Wi-Fi as the Quest |
| PC | browser → [horizon.meta.com/casting](https://horizon.meta.com/casting), log in with the same account; in the headset: camera icon → Cast → Computer. Same Wi-Fi |
| TV | Chromecast or a TV with casting built in: in the headset camera icon → Cast → choose the TV |

- **Delay:** casting adds noticeable latency. Fine for watching, not for flying.
- **In the field:** there is no Wi-Fi. A phone hotspot that both the Quest and the watching device join should work; test it at home first.
- **Not working:** same Wi-Fi on both devices, restart headset, phone and target, then the router ([Meta help](https://www.meta.com/help/quest/214966974548157/)).
- Whether the passthrough background appears in the cast or only the FPV window: to be tested.

##### B: A second analog receiver (best for the spotter)

Analog video is an open broadcast: any number of receivers on **R4 (5769 MHz)** see the same picture at the same time, with no Wi-Fi and no extra delay.

| Option | Use |
|---|---|
| Second Skydroid (or any 5.8 GHz UVC receiver) on a phone or tablet | spotter or spectators, same setup as [video](#17) |
| Analog monitor or goggles with a 5.8 GHz receiver | stand-alone, no phone needed |

For the **spotter** this is the better choice: they see the live FPV picture and still keep the quad in sight.


<a id="18-object-detection-while-flying-with-the-quest"></a>

##### Object detection while flying with the Quest

The Quest occupies the first Skydroid. For [object detection](#40) at the same time, a **second receiver on the laptop** is the clean setup:

```
VTX (R4, 5769 MHz) ──► Skydroid 1 ─ OTG ─► Meta Quest 2 (pilot, HDMI Link)
                   └─► Skydroid 2 ─ USB ─► laptop: YOLO detection (spotter / recording)
```

| | Second receiver on the laptop | Casting the Quest to the laptop |
|---|---|---|
| Picture | the original analog feed | re-encoded headset view, compressed |
| Delay | none extra | noticeable |
| Wi-Fi | not needed | needed (hotspot in the field) |
| OSD and passthrough in the image | OSD only | everything the pilot sees |

Detection runs on the raw feed and does not touch the pilot's view: `python tools/detect.py --device <n> --model visdrone --http 8090` on the laptop. With `--http`, the annotated feed (the address it prints, with the key) can also be opened in the **Quest browser** as a second window next to HDMI Link (≈ 100–200 ms more delay, for watching only): [guide](#40-on-the-meta-quest-or-a-phone).

#### Later

- **Recording:** Quest screen recording captures the FPV window together with the surroundings.
- **Quest 3:** colour passthrough would make the mixed-reality mode much more useful.

<sub>[↑ contents](#contents) · [this chapter alone](18-mixed-reality-quest.md)</sub>

---

## 5 · Flying

<a id="19"></a>

### Preflight checklist

Short version for the field, with switches, taming dial and emergency actions on one printable page: [field cheat sheet](#20). This list is for the 5" quads; the whoop has its own short [start routine](#33-every-flight).

#### At home

- [ ] Batteries fully charged (6 × 4.2 V = 25.2 V)
- [ ] Props undamaged; spare props and 8 mm wrench packed
- [ ] Radio charged, correct model selected
- [ ] Skydroid and phone charged
- [ ] Blackbox flash erased (Betaflight → Blackbox → Erase flash) for a test flight
- [ ] Battery position as last time (Velox: ≈ 1 cm further back than on 2026-12-27)

#### At the field

- [ ] Location checked on the dipul map, nobody nearby, spotter present
- [ ] Light wind
- [ ] Radio on, **SA up (disarmed), SC up**
- [ ] Props on the right motors and tight: props-out, "R" props front right and rear left
- [ ] Plug in the battery, set the quad down level, do not move it (gyro calibration)
- [ ] Image on the Skydroid, OSD shows **ANGL**, cell voltage plausible
- [ ] GPS: wait for 8+ satellites (1–3 minutes)
- [ ] At least 5–10 m distance

#### Flying

1. Throttle fully down, flip SA. **Motors spin at idle** = armed; if not, SA back and check the arming flags.
2. Raise throttle **briskly** to just above the hover point (stick ≈ 37 % with the dial fully left), so the quad leaves the ground at once.
3. Hover at 0.5–1 m first, then make small movements.
4. Landing: lower throttle slowly, hold a little just above the ground, touch down, **disarm immediately**.
5. Crash: **disarm immediately**. Upside down: SC middle (turtle).

#### After the flight

- [ ] Land when the radio says "Battery low" (3.6 V per cell) at the latest, at once on "Please land" (3.5 V per cell), or at ≈ 1000 mAh
- [ ] Unplug the battery
- [ ] Touch the motors: warm is fine, hot means a problem
- [ ] Once the JHE42B finder is fitted: it starts beeping 30 s after unplugging; hold its button > 2 s
- [ ] Note the mAh the charger puts back (checks the current sensor)
- [ ] Download the blackbox log if it was a test flight
- [ ] Storage-charge batteries if you are not flying again soon

<sub>[↑ contents](#contents) · [this chapter alone](19-preflight-checklist.md)</sub>


<a id="20"></a>

### Field cheat sheet

One page for the radio bag. Print it (browser → Print, one A4 page) or keep it open on the phone.

#### Switches (every model)

**"Up" = 1000 = safe** ([which way is that on my radio?](#15-switches-target-layout-every-model)). Before every start all four levers point the same, safe way.

| Switch | Up | Middle | Down |
|---|---|---|---|
| **SA** | disarmed | – | **ARMED** |
| **SB** | Angle (stop manoeuvre) | record macro | **start manoeuvre** (sticks centred) |
| **SB on the Meteor75** | Angle | **Acro** | Angle, **start manoeuvre** |
| **SC** | **must be up to take off** | turtle (flip after crash) | beeper (find the quad) |
| **SD** | normal | – | GPS Rescue (Meteor75: beeper) |

**Manoeuvres (TELE screen):** ENTER = group / manoeuvre / size, scroll = change. Hover at 3–5 m, centre the sticks, **SB down** = start ("start"). Stop: SB up or any stick. Throttle stays yours. With the PC page connected: SB down = ready, start on the page.

**SE button (Argus only, once unlocked):** dial to the middle ("77 percent"), press = **"Position hold on"**, dial = height (right climb, left sink). Press again = **"Position hold off"**, stick near hover first.

#### Taming dial S1 (also in flight)

| Dial S1 | Velox: throttle / stick | Argus: throttle / stick | `angle_limit` |
|---|---|---|---|
| fully left | 50 % / 60 % | ≈ 55 % / 60 % | 30° |
| a quarter | ≈ 62 % / 70 % | ≈ 66 % / 70 % | 40° |
| middle | 75 % / 80 % | ≈ 77 % / 80 % | 50° |
| three quarters | ≈ 88 % / 90 % | ≈ 89 % / 90 % | 60° |
| fully right | 100 % / 100 % | 100 % / 100 % | – |

In flight: turn **slowly, about 5 % at a time, with height**; the quad climbs (right) or sinks (left) at the same stick. Never near the ground. The radio announces the value on every 5 % change and again when arming, followed by the flight mode ("angle mode"): **listen at every arm**. The OSD throttle value tops out at the dial's throttle %. Turn further only after a few relaxed packs.

#### Battery

| | 6S pack | Per cell | Meteor75 (1S LiHV) |
|---|---|---|---|
| Full | 25.2 V | 4.20 V | **4.35 V** |
| Storage | 23.1 V | 3.85 V | 3.85 V |
| "Battery low" (radio) | 21.6 V under load | 3.60 V | 3.6 V |
| **Land** ("Please land") | **21.0 V** | **3.50 V** | **3.5 V** |
| Never below | 19.8 V | 3.30 V | 3.3 V |

Velox: radio timer 3:30 (reminder), OSD alarm at 4:00 armed time. Expect ≈ 12 min pure hover, ≈ 9.5 min hover with cruising, ≈ 4 min freestyle with a full pack. The radio says "Battery low" and "Please land" by itself. The mAh counter is calibrated (Velox): land at ≈ 1000 mAh (`Capa` on the radio). Under load the voltage looks lower than the pack really is.

#### Before takeoff

**Meteor75 indoors:** pets out, 30–60 s still on the floor to warm up, then arm without touching it ([start routine](#33-every-flight)). The 5" quads:

1. Spot checked (dipul), nobody around, **spotter** next to you, light wind.
2. Radio on, **correct model**, **SA up, SC up**. Only one quad powered.
3. Props tight, "R" props front right and rear left (props out).
4. Battery in, quad level and still (gyro calibration). The radio says **"telemetry okay"** and the voltage; "no telemetry" = do not fly, the battery warning cannot work.
5. Picture on the Skydroid or in the Quest, OSD shows **ANGL**, link quality 100 and a plausible voltage.
6. Wait for **8+ satellites** (1–3 min), 5–10 m distance.

#### In the air

- Arm with throttle fully down (any dial position). **Motors must spin at idle**; if not, it is not armed, the radio callout alone does not mean armed.
- Hover at stick ≈ 37 % with the dial fully left (≈ 18 % throttle at the flight controller).
- Take off **briskly** to 0.5–1 m; do not sit on the ground at half throttle. Then small moves.
- Land: throttle down slowly, touch down, **disarm at once**.

#### Emergency

| Situation | Do |
|---|---|
| Anything goes wrong | **SA up (disarm)**. Props stop at once |
| Crash, quad upside down | disarm, then SC middle (turtle), throttle gently |
| Video lost | climb gently, line-of-sight to the quad or flip **SD** (GPS Rescue) |
| Radio link lost | the quad starts GPS Rescue on its own after the failsafe delay |
| Quad lost in the grass | SC down (beeper); last GPS position in the radio's telemetry screen; once the JHE42B finder is fitted it also beeps by itself 30 s after the pack is gone |
| Smoke or smell after a crash | disarm, unplug the battery, put it in the LiPo bag |

#### Settings to know

| | Value |
|---|---|
| VTX | Velox R4, 5769 MHz · Meteor75 R6, 5843 MHz · always **25 mW** |
| ELRS | 2.4 GHz LBT, 250 Hz, max 100 mW |
| Weight | Velox 676 g, subcategory **A3** · Meteor75 45 g · e-ID on every quad |
| Limits | max 120 m height, visual line of sight via spotter, 150 m from homes |

#### After the flight

- Battery out, motors only warm (hot = problem).
- Storage-charge packs that will not be flown in the next days.
- Blackbox worth keeping? Download it over USB at home.

<sub>[↑ contents](#contents) · [this chapter alone](20-field-cheat-sheet.md)</sub>


<a id="21"></a>

### Firmware update to Betaflight 2026.12

The update from 4.5.1 to **2026.12.2** (released 2026-12-10) adds **Altitude Hold** and **Position Hold**: let go of the sticks and the quad holds its height and position to about 1 m. All the hardware is already on board.

| Part | State |
|---|---|
| Barometer | on the Velox F7 SE |
| GPS | HGLRC M100, working (7–9 satellites) |
| Compass | QMC5883, soldered, not yet enabled |
| Firmware | 4.5.1 → **2026.12.2** |

New in 2026.12 compared with 2025.12: a Kalman-filter position and altitude estimate (GPS, baro, accelerometer), heading hold in Position Hold, and a faster GPS Rescue ([release notes](https://betaflight.com/docs/wiki/release/Betaflight-2026-12-Release-Notes)).

**Risks**

- **Flashing:** the last attempt failed in DFU (Code 43). A stuck board can always be recovered with the BOOT button (see Recovery).
- **No 1:1 restore:** the old `diff all` does not fit the new firmware. The configuration is rebuilt with [config/velox-5in/betaflight-2026.12-setup.txt](../config/velox-5in/betaflight-2026.12-setup.txt).
- **New serial settings:** since 2026.12 each function has its own port setting (`rx_uart`, `gps_uart` …) instead of the old `serial` lines.

Time: about 1 hour at the desk, then test flights on an open field.

#### Preparation

- [ ] **Props off**, all four, for the whole session.
- [ ] **Backup:** connect, CLI, `diff all`, **Save to File**.
- [ ] **Chrome or Edge** with [app.betaflight.com](https://app.betaflight.com).
- [ ] **Good USB-C data cable**, directly to the PC (no hub), plus a spare.
- [ ] **Driver tool** in case Windows does not see the board in DFU mode: ImpulseRC Driver Fixer or Zadig.
- [ ] **Radio on**, to check receiver and switches afterwards.
- [ ] **No battery** while flashing; USB is enough.


<a id="21-flashing"></a>

#### Flashing

1. Open the app, plug in the board, do **not** click Connect.
2. **Firmware Flasher** tab: board **TMOTORVELOXF7SE**, version **2026.12.2**, **Full chip erase** on.
3. Build options in addition to the defaults: **GPS**, **Magnetometer**, **Altitude Hold**, **Position Hold**, **LED Strip**; receiver **CRSF**, telemetry **CRSF**, VTX **SmartAudio**.
4. **Load Firmware [Online]**, wait for the build, then **Flash Firmware**.
5. The app reboots the board into DFU and flashes it. Done when it shows "Programming: SUCCESSFUL".

**If DFU does not work** ("No DFU device", unknown device, Code 43):

1. Unplug USB.
2. Hold the **BOOT button** on the board, plug in USB, release.
3. Device Manager must show **STM32 BOOTLOADER**. If it shows an error: run ImpulseRC Driver Fixer (or install **WinUSB** for "STM32 BOOTLOADER" with Zadig).
4. **Flash Firmware** again.

An aborted flash does not kill the board: the bootloader is fixed in the chip and the BOOT button always gets back in.

#### Configuration after flashing

1. **Connect.** If the app offers defaults or presets: keep/cancel.
2. **Check the orientation (important):** on the **Setup** tab tilt the quad by hand; the 3D model must follow exactly. 4.5.1 used gyro alignment `CW180`; since 2025.12 there is only board alignment. If the model moves the wrong way: **Configuration** tab → Board Alignment **Yaw = 180** → Save. **Never fly with a wrong orientation**, the quad flips at once.
3. **Calibrate the accelerometer** on a level surface.
4. **Paste** [betaflight-2026.12-setup.txt](../config/velox-5in/betaflight-2026.12-setup.txt) into the CLI, Enter. The board saves and reboots.
5. **Check for `###ERROR###` lines**; those settings need a look, everything else was applied.
6. **Check the ports** with `peripherals`:

| UART | Function |
|---|---|
| UART1 | MSP (spare) |
| UART2 | VTX (SmartAudio) |
| UART3 | receiver RP3 (CRSF) |
| UART5 | GPS |
| UART6 | MSP (Bluetooth module) |

7. **Receiver tab:** all channels move correctly (AETR), sticks centred at 1500.
8. **Motors tab (props off, battery on):** spin each motor briefly; order and direction as before (props out); RPM values must show, otherwise bidirectional DShot is off.
9. **Modes tab:** SA = ARM, ANGLE always on, SC middle = turtle, SC down = beeper, SD = GPS Rescue.
10. **OSD:** element positions are reset by the update; place voltage, satellites, home arrow again and enable warnings (shows `POS HOLD FAIL`).
11. **VTX:** channel R4 (5769 MHz), 25 mW; if SmartAudio still does not answer, set it with the VTX button.

#### Compass, Altitude Hold and Position Hold

**Compass**

1. **Mag** must be green in the sensor bar (`mag_hardware = AUTO` from the setup file). If grey: check SDA/SCL.
2. **Setup → Calibrate Magnetometer**, then turn and tilt the quad slowly in every direction for 30 s, away from metal, speakers and the PC.
3. **Cross-check with a phone compass:** within about 20°, also with the quad tilted 60° forward or back. A wrong compass can make the quad run away in Position Hold.

**Hover throttle:** the setup file sets `ap_hover_throttle = 1370`, the hover stick value from the blackbox log of 2026-12-24. Fine-tuned in the first test.

**Switch (Modes tab):** SB (AUX2, 3-position) is free since Angle is always on:

| SB | Mode | Range |
|---|---|---|
| up | normal (Angle) | – |
| middle | **ALTHOLD** | 1300–2100 |
| down | **ALTHOLD + POS HOLD** | POS HOLD: 1700–2100 |

If taming is managed on the radio (see [16-tuning-betaflight-vs-radio.md](#16)), the taming dial (S1) stays as it is; Alt Hold and Pos Hold go on SB.

**Good to know**

- The quad cannot be armed with ALTHOLD or POS HOLD on: arm, take off, then switch.
- POS HOLD needs a 3D GPS fix; wait a few minutes after plugging in.
- Position Hold switches itself off when the quad is more than 10 m from the start point.
- GPS Rescue takes priority over Position Hold.

#### First test flights

Open field, little wind, spotter. First tests **line of sight**, no goggles. Fingers on disarm and SB.

1. **Normal hover (SB up):** 1–2 m, short moves. Must feel like before the update. If it shakes: land, stop, check the blackbox log.
2. **Wait for a GPS fix:** at least 8 satellites and home set.
3. **Altitude Hold (SB middle)** at about 3 m, throttle stick at hover:
    - drops when switched on → `ap_hover_throttle` +25
    - climbs when switched on → −25
    - repeat until switching is calm
4. **Position Hold (SB down)** at 3–5 m, let go of the right stick:
    - good: stays within about 1 m
    - **tilts, circles or runs away: SB up at once**, take over, land. Almost always the compass.
5. **Steering in Position Hold:** move the sticks gently; brake before letting go.
6. **GPS Rescue** (only after 3–5 work): 30–50 m away at 20 m height, flip SD. It must climb, return and land. Take over any time with SD.

#### Recovery

| Problem | Fix |
|---|---|
| Board does not connect after flashing | Hold BOOT, plug in USB, flash again |
| Windows does not see DFU (Code 43) | ImpulseRC Driver Fixer or Zadig → WinUSB for "STM32 BOOTLOADER" |
| Board hangs in the bootloader on reboot | As on 2026-12-24: check the GND connection |
| Many `###ERROR###` lines | Compare with the release notes, adjust the setup file |
| Flies worse on the new firmware | Back to 4.5: flash **4.5.5**, paste the old `diff all` |
| Position Hold runs away | SB up, recalibrate the compass, check its orientation |

<sub>[↑ contents](#contents) · [this chapter alone](21-firmware-update.md)</sub>

---

## 6 · Ground station

<a id="30"></a>

### Ground station: live telemetry, video and log tools on the PC

The Pocket passes the ELRS telemetry from the quad on to the PC over USB. One page in the browser shows it live, together with the FPV picture from the Skydroid receiver if you want: flight display, map, warnings, recording and replay, for bench checks, hover tests and spotters. Works for all three quads and the Liftoff simulator. **Tried with the real Pocket and the Meteor75 on 2026-12-29:** connected over USB, sticks live, video delay 59 ms.

**Demo:** the same page runs on the docs website with a simulated quad: [ground station demo](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html). **Connect radio** switches it to the real Pocket (Chrome or Edge).

| Way | Needs | Good for |
|---|---|---|
| [Page alone](#30-without-python-open-the-page-directly) | Chrome or Edge, double-click on the file | the usual way, also on a laptop at the field |
| [Python tool](#30-with-python) | `pip install -r tools/requirements.txt` | any browser, CSV written continuously, raw capture and replay of the bytes |
| [DJI drone](#40) | `Ground station.bat` or the Python tool with `--dji` | live picture of a DJI drone, no extra packages |
| [Liftoff](#42) | the Python tool with `--liftoff` | trying everything without a quad |


<a id="30-without-python-open-the-page-directly"></a>

#### Without Python: open the page directly

In **Chrome or Edge** the page talks to the Pocket itself over USB (Web Serial). No Python, no web server:

1. **Radio:** SYS → Hardware → **USB-VCP = LUA** (or Telemetry Mirror), Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
2. **Open the page:** double-click [`tools/live_telemetry.html`](../tools/live_telemetry.html), or use the [docs website version](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html).
3. **Connect radio** in the top bar, pick the Pocket in the list (usually "USB Serial Device (COMx)"). The browser remembers the permission.

The display **Connection** has the same steps and a **status log** below them. It says in plain words what happens: port opened, first data, whether the radio sends *radio script (LUA)* or *Telemetry Mirror*, when quad telemetry arrives, SB position, manoeuvres started and ended, and what to do when something fails (port busy, no data after 3 s, no quad values, data stopped, cable pulled). **Save log** downloads it as a text file, handy for asking for help.

Everything works as with the Python tool, including manoeuvres from the page (with heartbeat). The session is recorded in the browser ([sessions](#30-sessions-recording-export-replay)). Firefox and Safari have no Web Serial, so there only the demo runs. **On Windows the Pocket needs a [driver fix](#30-windows-driver-for-the-pocket) once.**


<a id="30-with-python"></a>

#### With Python

[`tools/live_telemetry.py`](../tools/live_telemetry.py) reads the radio and serves the same page at http://localhost:8080, for any browser. It writes a CSV log continuously (5 rows per second); `--raw` also saves the raw bytes, `--replay file.bin` plays them back.

1. **Radio:** SYS → Hardware → **USB-VCP = Telemetry Mirror** (telemetry only) or **LUA** (telemetry through the [manoeuvre script](#31), plus sticks and manoeuvres from the page). The tool detects which one.
2. **PC:** `pip install -r tools/requirements.txt`, Pocket on, USB-C cable, choose **USB Serial (VCP)** on the radio.
3. `python tools/live_telemetry.py --list` shows the port (Windows: `COMx`), then `python tools/live_telemetry.py --port COM5`. Other pack: `--cells 4`.
4. Open **http://localhost:8080**. Values come in as soon as the quad is powered and bound.


<a id="30-what-the-live-tab-shows"></a>

#### What the Live tab shows

The page is laid out like a single-seat cockpit. On a normal PC screen everything is visible at once; only small laptops scroll a little.

| Place | What is there |
|---|---|
| **Top line** | the tabs, also [Update](#30-update-radio-and-quads-from-the-browser) for radio and quads; where the picture comes from (**Play**, **Game window**, **Camera**, [**Quest**](#18-the-button-quest) for the picture in the headset, [**DJI**](#40-the-camera-of-a-dji-drone)), **Bigger**, **HUD**, craft profile, **More** (Voice, Night look, CSV) |
| **Front window**, middle | the FPV picture with flight line and AI marks, as large as the screen allows. Without a picture it asks what you want to see |
| **Lights and values** below the window | lamps for data, armed, flight mode and GPS, the switch for [object detection](#40-detection-in-the-live-picture), armed timer; speed, height, climb, volts per cell, link, limits, time left. Green / amber / red: battery 3.6 / 3.5 V per cell, LQ 70 / 50 %, 8 / 6 satellites |
| **Left display** | battery and link; in the built-in simulator its settings, lap times and the practice curve |
| **Autopilot panel**, right | everything of the [AI](#34): on top in amber the next thing to do, below it a light for each condition, the two switches that let it steer, its sticks |
| **Flight display**, bottom left | as in an aircraft: horizon with roll scale, speed tape (km/h) left, height tape with vertical speed right, heading tape, flight path vector, flight line, home arrow and wind |
| **Middle display** | keys **Map** (track, home, predicted path, limits circle), **Gyro** ([below](#30-gyro-and-3d-view)), **Path** (predicted flight path), **Speed**, **Trends** (last 2 minutes) |
| **Right display** | keys **Sticks**, **Manoeuvres**, **Detection**, **Camera** (source, tilt, FOV, brightness), **Recording**, **Connection** |

Colours: magenta = the AI and what it predicts, blue = the pilot and what can be pressed. In a window narrower than 1320 px the displays share one with all keys; on a phone everything stands in one column. The page remembers which key was pressed last. What the source cannot give is left out.

![Live telemetry page](images/live-telemetry.png)

*Test data and a test picture as video; the map (satellite or street map) shows no tiles here.*

![The same page on a phone: picture, lights and values, then the autopilot panel](images/live-telemetry-mobile.png)


<a id="30-gyro-and-3d-view"></a>

##### Gyro and 3D view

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
- Quad still on the table: all three curves near 0. A steady offset is the wandering gyro zero that makes the whoop [drift](#36-why-it-drifts); let it warm up, then calibrate.
- **Heading to 0** makes the way it points now "ahead".

#### Flight path prediction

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

#### Flying aids

| Aid | Where | What it does |
|---|---|---|
| **Home arrow** | bottom left in the flight display, bottom right in the HUD | points to the take-off point relative to the nose, with the distance (home = first position with 6+ satellites) |
| **Flight time left** | battery display, HUD | used mAh against the pack in the profile (default 1300 mAh, land at 80 % used) at the average current of the last ≈ 20 s |
| **Wind (estimate)** | bottom right in the flight display | in slow, steady flight the tilt push equals the drag on the air speed, so wind = ground speed − push ÷ drag. Shown after ≈ 8 s of slow flight, with its direction (from) and an arrow relative to the nose. Arrives in the prediction automatically. A crooked accelerometer trim looks like wind; the estimate scales with the drag value, so run the auto-tune once |
| **Limits** | map (dashed red circle), caution strip **ZONE**, HUD | maximum distance and height from the profile (default 300 m and 120 m, 0 = off). Amber from 90 %, red outside |
| **Voice** | button **Voice** (top bar) | the PC speaks: armed / disarmed with flight time, battery low (below the warn voltage for 3 s), land now, link low / critical, GPS lost, telemetry lost, approaching / outside the limits, one minute left. Key **S** says height, distance, voltage per cell and time left. Works next to the radio's own callouts, which stay the main warning |


<a id="30-sessions-recording-export-replay"></a>

#### Sessions: recording, export, replay

**Flight clip:** key **Recording**, **Record a flight clip**. A video file of the front window with what the AI takes for a gate, the way flown in the last 20 seconds and the sticks (blue = what the quad got, magenta = AI), at most 2 minutes. For showing it to others, and for finding out why the AI did something.

![One picture of a flight clip: gate vision and flight path bottom left, sticks bottom right](images/flight-clip.webp)

Everything that comes in is recorded in the browser, from the radio, the Python tool or Liftoff, 5 samples per second (key **Recording**). The last 15 sessions are kept in the browser automatically (every 15 s and when the page closes); the demo is not kept.

- **Export:** **CSV** (same columns as the Python log plus the sticks), **GPX** (track with height and time for Google Earth or a map app) and **Session file** (for replay). The CSV button in the top bar saves the running session.
- **Replay:** a kept session (button in the list), **Replay a file …** (session file, CSV from this page or from `live_telemetry.py`), or a blackbox log (Blackbox tab → **Replay in Live**). Everything on the Live tab plays along: flight display, flight line, map, sticks, charts. Bar at the bottom: pause (space), speed 0.5–16×, slider, ±5 s with the arrow keys, Close goes back to live data.
- **Blackbox replay:** attitude is integrated from the gyro (gyro offset taken while still on the ground, so it drifts slowly), height from the baro, sticks from rcCommand, map and speed from the GPS frames if the log has them. North is found by lining up tilt with the GPS acceleration. Checked on the Velox logs of 2026-12-27: tilt and GPS acceleration agree (positive correlation on all three flights).

#### How fast it is

**Connection** tab, first lines: how often every display is really drawn, and how old the sticks on the screen are.

| From the stick line on the USB cable to the stick on the screen | Before | **Since 2027-01-02** |
|---|---|---|
| radio in the page (**Connect radio**) | 98 ms, 95 % 192 ms; 3 of 4 values never shown | **8 ms**, 95 % 16 ms; all shown |
| radio through `live_telemetry.py` | 132 ms, 95 % 225 ms; 3 of 4 values never shown | **9 ms**, 95 % 18 ms; all shown |

- **Sticks, horizon, flight line, HUD and gyro** are drawn with every picture of the screen in which something is new. Before: 5 times a second with the radio, 17 in the simulator, 29 for the gyro.
- **The limits that stay:** the radio's script sends the sticks 20 times a second, the whoop its attitude about once a second. A faster screen does not change that. For the real gyro [plug the quad in by USB](#30-gyro-and-3d-view).
- **Simulator:** fetching the picture for the AI from the graphics card took two thirds of the time, even while you flew yourself. Now it is fetched 30 times a second while the AI looks, as in its training, and 10 times otherwise. It aims for the refresh rate of your screen and lowers the sharpness first when the PC cannot keep up.
- **A weak PC** draws the instruments less often again, by itself: reading the quad and the radio comes first.
- **Camera:** 59 ms from lens to screen, measured with the Skydroid; that part has not changed.

Measure it yourself: [`display_test.py`](../site-tools/display_test.py), also against an older version.

#### Craft profiles, HUD, night look, offline

- **Profiles** (top bar): Velox 5in, Argus 5in, Meteor75, Liftoff (sim) and your own (**More** → **Edit craft profile** → Save as new). A profile holds cells, pack capacity and land-at %, warn and land voltage per cell, camera tilt and FOV, the prediction values and the limits. With Liftoff data the page switches to the Liftoff profile once by itself.
- **HUD** (top bar): full screen, the FPV video (or the simulator window) with a green head-up display over it that sits on the picture: horizon and pitch ladder where they are in the camera view (from camera tilt and FOV), nose mark, flight path vector, flight line, speed and height, heading, battery, time left, LQ, home arrow, big warnings (LAND NOW, LINK LOW, OUTSIDE LIMIT, NO TELEMETRY). Without video it draws its own sky and ground. For a second screen or spectators; Esc leaves.

  ![HUD over the picture of the built-in simulator](images/ground-station-hud.png)
- **Night look** (**More**): dim red look for the dark, the video keeps its colours.
- **Offline at the field:** the map library is kept in the browser after the first visit with internet, and every map tile once shown is kept too. **Save area offline** (key **Map**) downloads the visible area and three zoom levels deeper (up to 3000 tiles) before you go. **Clear map cache** empties it.
- **Install as an app:** served by `live_telemetry.py` (http://localhost:8080) or opened from the docs website, Chrome and Edge offer **Install** in the address bar: the page then opens in its own window and also starts without internet.

#### AI, simulators, object detection

Each has its own page:

| | |
|---|---|
| [**AI control**](#34) | the panel on the right: flies through gates, follows an object, holds the position |
| [**Built-in simulator**](#41) | button **Play**: fly yourself, against the AI or just watch |
| [**Liftoff**](#42) | picture and flight values of the game, the AI flies in it |
| [**DJI camera, object detection**](#40) | the stream of a DJI drone, cars and people found and counted |


<a id="30-fpv-video-on-the-same-page"></a>

#### FPV video on the same page

**Camera** in the top bar shows the Skydroid picture (USB OTG, a normal USB camera, UVC), **Game window** a simulator; the flight line lies over it. Another camera: key **Camera** on the right display; the browser asks once for permission and remembers it. **Bigger** uses the whole page width, for a spotter. Close other apps using the receiver first (e.g. `fpv_view.py`, the camera app).

#### Sticks, switches, manoeuvres

With USB-VCP = LUA the display **Sticks** shows what the radio does, live (5 times a second, from the manoeuvre script's `K` line):

- two gimbals (mode 2): left yaw and throttle (throttle also in % of the stick travel), right roll and pitch
- **SA** safe/ARMED, **SB** off/record/manoeuvre, **SC** turtle/beeper, **SD** rescue
- the **taming dial** in % (GV1)

Handy to check sticks, trims and switches without the quad, and to see later what the pilot did. With Telemetry Mirror it stays empty: the mirror carries only telemetry, not the sticks.

With USB-VCP = LUA the display **Manoeuvres** starts, stops and records the [scripted manoeuvres](#31-start-from-the-pc-page). SB down on the radio is the permission; Space or Esc stops.


<a id="30-update-radio-and-quads-from-the-browser"></a>

#### Update: radio and quads from the browser

![Update tab: left the radio with a newer version ready, right a whoop with three settings that differ](images/ground-station-update.png)

The tab **Update** brings the files of this repo onto the radio and its settings into a quad, without EdgeTX Companion and without pasting into a command line. Chrome or Edge on a PC. The files come from the [website](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html), which is built from the repo; without internet the ones in the downloaded package count. *The picture shows a stand-in for card and quad.*

##### Radio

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


<a id="30-quad"></a>

##### Quad

1. **Props off.** Quad on the USB cable, Betaflight App closed.
2. **Check the quad:** the page finds out which quad it is (by its board), reads all settings and shows only those that differ from ours, with the reason. Nothing is changed; the quad restarts once.
3. Untick what you want to keep, then **Write settings**. A complete backup goes into your downloads first. If Betaflight refuses a line, nothing is saved. After the restart everything is read again and compared.
4. Before flying: check the switches in the Modes tab and the motors once, props still off.

**Put back** in the list below writes the old values again. *Taming on the radio* (full power in Betaflight) is only ticked by itself when the quad already flies that way. Personal calibration, like level trims, is never touched. Which files belong to which quad stands in [`config/quads.yml`](../config/quads.yml).

**Not here: the firmware itself.** The tab says which Betaflight is on the quad and whether a newer one exists. Flashing it stays with the Betaflight App: it builds the right one for the board, and a wrong one leaves the quad dead until it is rescued ([guide](#21)).

##### Newer than installed

Every change of the radio files or settings gets a version and a line that says what is new, in [`config/releases.yml`](../config/releases.yml); a test refuses a change without one. When the repo is ahead of what was last installed from this browser, a dot appears on the tab and **UPDATE** lights up on the main page.

**Tested** ([`update_test.py`](../site-tools/update_test.py)) with a stand-in card and a stand-in quad: wrong folder, damaged download, full card in the middle, interrupted update, going back byte for byte; refused setting, unknown board, two rate profiles. Not yet with the real Pocket and a real quad.


<a id="30-more-tools-in-the-same-page"></a>

#### More tools in the same page

The tabs at the top add more tools; [Update](#30-update-radio-and-quads-from-the-browser) has its own section. They need no radio and no internet; everything stays in the browser.

| Tab | What it does |
|---|---|
| **Video** | [Counts cars, people and more](#40-video-analysis) in your own videos, with statistics |
| **Blackbox** | On top **all flights** in one table: date, quad, time in the air, hover throttle, volts per cell, balance, findings. Click one for the full analysis and **Replay in Live**. The flights of this repo are in it ([how they get there](#30-all-flights-in-one-list)), and every log you open joins by itself and stays in this browser.<br>Below, drop a `.BBL` file (straight from the flash). The page lists all logs in it and analyses the one you click: flight and hover data, battery per cell, mAh, motor balance with a top view, I-term, lag and tracking, noise removed by the filters, plus charts (voltage/current/throttle, motors, gyro spectrum, stick against gyro) and plain-language warnings: nose-heavy, swapped props or a slow take-off, pack too deep, current sensor reading too low, motors saturating. **Add to battery log** carries the numbers into the Batteries tab. |
| **Config check** | Paste the output of `diff all` (or open the saved .txt). It lists modes, ports, features and key settings and warns about leftovers (duplicate modes, servo features on a quad), missing ARM, GPS rescue without a fix check, an uncalibrated current sensor and more. |
| **Batteries** | Logbook per pack: date, quad, flight time, start and resting voltage, mAh charged back, internal resistance from the charger. Shows cycles, total flight time, mAh per minute and a warning when the resistance rises. Stored in this browser; **Export CSV** and **Backup (JSON)** / **Restore** move it between computers. |
| **Latency** | Measures the video delay with the Skydroid: point the quad camera at the flashing square, press Start; the page finds each flash in the video and shows the median of 20 (Meteor75 with the Skydroid: **59 ms**). **Counter mode** shows a millisecond counter for the photo method instead. Includes the screen's own lag (≈ 5–20 ms). |


<a id="30-all-flights-in-one-list"></a>

##### All flights in one list

![Table of all flights with their key numbers](images/ground-station-flights.png)

32 flights of the Velox and the Meteor75 so far, half an hour in the air. The raw logs are not in the repo: they are up to 100 MB each and hold GPS positions. [`site-tools/flights.mjs`](../site-tools/flights.mjs) turns them into small reports with the page's own code (numbers, curves, attitude for the replay, **no positions**) in [`data/flights`](../data/flights):

```bash
node site-tools/flights.mjs BTFL_BLACKBOX_LOG_….BBL     # name and quad: data/flights/names.json
```

A log whose header is damaged (the flash was busy at the start) is read with the field list of its neighbour. That brought back a first flight of 2026-12-24 with 141 A at its peak.

![Blackbox tab with the log of 2026-12-27](images/ground-station-blackbox.png)

*Blackbox tab with the hover log of 2026-12-27 (before the current calibration), the same findings as the [log page](#32).*

![Config check with the Velox diff](images/ground-station-config-check.png)

![Battery logbook with the first pack](images/ground-station-batteries.png)

The screenshots on this page come from [`site-tools/screenshots.py`](../site-tools/screenshots.py): a simulated Pocket, a drawn test picture as camera, the real log and diff.

The decoder was checked against `blackbox_decode`: identical values on the three main logs of 2026-12-27 (1 million frames each way). A 5-minute log takes about 2 seconds.


<a id="30-connection-problems"></a>

#### Connection problems

First look: [`tools/Check COM ports.bat`](https://github.com/subraumkontinuum/fpv-5inch-build/tree/main/tools) (double-click) tries every port and shows its state, or open the Device Manager.

| What you see | What to do |
|---|---|
| **"Failed to open serial port"**, yellow mark on the port (code 10) | The Windows driver did not start: [driver fix](#30-windows-driver-for-the-pocket). This was the reason here, although it looks like a busy port |
| "Failed to open serial port", no mark | Another program holds it: Betaflight App, EdgeTX Companion, slicers (Cura and PrusaSlicer scan all ports), Arduino IDE, an old `live_telemetry.py`, another tab of this page. Close them, also in the tray, replug the radio. Use Chrome or Edge, not Opera, Vivaldi or Brave |
| Pocket not in the list | Choose **USB Serial (VCP)** on the radio (Joystick and Storage have no port); try another cable. The quad on USB looks almost the same (also 0483:5740): unplug it |
| Port opens, no data | USB-VCP on the radio = LUA or Telemetry Mirror; with LUA the model needs the manoeuvre script on a telemetry screen |
| *Ride along* says "five times a second", or the radio test wants a newer script | `mnvr.lua` is older than 2027-01-02: [Update tab](#30-update-radio-and-quads-from-the-browser) |
| SB arrives, sticks and other switches stand still | old `mnvr.lua` on the radio: copy the current one to `SCRIPTS/TELEMETRY/`, delete `mnvr.luac`, restart |
| "no flight values" | the quad is off or not bound |


<a id="30-windows-driver-for-the-pocket"></a>

##### Windows driver for the Pocket

Once per PC. In serial mode EdgeTX describes itself so that Windows splits the port into two halves, and neither starts. Confirmed on Windows 11 on 2026-12-29:

1. Radio plugged in as **USB Serial (VCP)**, quad unplugged. Start [Zadig](https://zadig.akeo.ie) (no installation).
2. **Options:** tick *List All Devices*, **untick** *Ignore Hubs or Composite Parents*.
3. Choose **Radiomaster Pocket Serial Port (Composite Parent)**: USB ID **0483 5740** without a third field, driver *usbccgp*. Not *Interface 0* or *1*, and never another device: a keyboard or mouse would stop working.
4. Right of the arrow step to **USB Serial (CDC)** (not WinUSB), then **Replace Driver**.
5. Replug the radio, choose USB Serial, **Connect radio**.

Undo: uninstall the device in the Device Manager with *remove driver*, replug. The way through *Update driver* and `usbser.inf` was refused on this PC. Background: [uavoverhead.com](https://uavoverhead.com/help/usb-radiomaster-pocket-serial-driver), [EdgeTX pull request 8082](https://github.com/EdgeTX/edgetx/pull/8082).

#### Good to know

- While USB-VCP runs, the radio is not a joystick for the simulator; for Liftoff the sticks come from the game instead.
- On the field the radio stays on the cable to the laptop: fine for bench and hover tests, less for flying around.
- Which values arrive depends on the quad: GPS only with a fix, height from the baro; Betaflight sends attitude and flight mode over CRSF by default.

#### Files

| File | Content |
|---|---|
| [`tools/live_telemetry.py`](../tools/live_telemetry.py) | reads CRSF from the radio (or Liftoff's UDP telemetry with `--liftoff`), serves the page, writes the CSV log; without a source only the page |
| `tools/Ground station.bat` | double-click: the page with the DJI stream ready, needs only Python |
| [`tools/headset.py`](../tools/headset.py), [`tools/headset.html`](../tools/headset.html) | [the picture on a Quest](#18-the-button-quest): small server and viewer |
| [`tools/rtmp_server.py`](../tools/rtmp_server.py), [`tools/detect.py`](../tools/detect.py) | [DJI stream and object detection](#40-files) |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page, one single file. It is built from [`tools/page/`](../tools/page): change a part there, then `python site-tools/build_page.py` |
| [`tools/manifest.webmanifest`](../tools/manifest.webmanifest), [`tools/sw.js`](../tools/sw.js), `tools/gs-icon-*.png` | install as an app and start offline (served by `live_telemetry.py` and the docs website) |
| [`tools/fpv_view.py`](../tools/fpv_view.py) | FPV picture alone in an OpenCV window (snapshots) |

Related: [video chain](#17), [telemetry alarms on the radio](#15-step-6-telemetry-alarms-and-callouts), [scripted manoeuvres](#31).

<sub>[↑ contents](#contents) · [this chapter alone](30-ground-station.md)</sub>


<a id="41"></a>

### Built-in simulator: fly yourself, or watch the AI

A small FPV simulator inside the [ground station page](#30), button **Play**. Nothing to install, also on the phone: **[play](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play)** · **[just watch](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?watch)** · [cube](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=cube-spin) · [RaceGOW track 2](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html?play&course=gow-2)

![Built-in simulator, the trained network flies the race track](images/ground-station-game.png)

| Button | What it does |
|---|---|
| **Hand over to the AI** (key **B**, SB on the radio) | the AI takes off if needed and flies; once more and you fly. **Start** and **Stop** in the AI panel do the same without a radio |
| **Watch the AI** | takes off, flies the course, lands, starts again; **Land** ends it. On a phone **Play** does this at once |
| **Let the AI practise** | the AI gets faster by trying ([below](#41-the-ai-practises)) |

<img src="images/ground-station-game-mobile.png" alt="Built-in simulator on a phone: the AI flies, buttons below the picture" width="260">

#### Flying yourself

| With | How |
|---|---|
| **Pocket** | USB, choose **USB Joystick (HID)**, move a stick so the browser sees it. Throttle all the way down, then up. Roll, pitch, throttle, yaw and SB are known; other radios: **Set up sticks** asks for one stick after the other and remembers it |
| **Gamepad** | the left stick commands climb, button A hands over |
| **Keyboard** | W S height, A D turn, arrows tilt, **R** restart, **F** full screen |


<a id="41-acro-with-the-whoop"></a>

##### Acro with the whoop

With the radio SB chooses the mode, as on the [real Meteor75](#33-angle-and-acro): **up = Angle, middle = Acro, down = the AI, in Angle.** In the **room** and outdoors with the craft *Meteor75*. Without a radio the field *flight mode* decides.

The room flies with the real quad's curves and the [Acro rates of its new settings](#33-acro-the-new-settings): what you learn here is what you get. [Ride along](#34-ride-along) works there in Acro too.

##### Rules

The AI steers at most 30 % (60 % if you allow it below), and a stick you move is yours at once. **After a crash** you start behind the last gate you passed; the lap clock goes on. In Acro a stick is a turn rate and nothing levels by itself; with the keyboard the arrows turn slower there.


<a id="41-settings"></a>

#### Settings

| Setting | Choices |
|---|---|
| **AI pilot** | *rules, practised* finds the gate and flies at it; *trained network* learned flying from scratch and sees only a 64 × 48 picture of the gate colour ([how](#43-the-networks)). It needs the internet once |
| **Course** | four in a row, slalom, up and down, oval, race track; **unknown course**: ten gates, thrown differently every time; **room** to fly through one frame while the AI [rides along](#34-ride-along), or to [hold the position](#34-hold-position), a whoop 2 m in front of a shelf with draught, trim error and a noisy picture 166 ms late; [cube](#41-the-cube); [RaceGOW tracks](#41-racegow-tracks) |
| **Craft**, **flight mode** | Velox or Meteor75, Angle or Acro. Thrust, motor lag and battery sag were [measured in their own flights](#43-the-flight-model) |
| **Gates**, **light** | orange, pink, blue; day, evening, overcast |
| **AI delay** | 66 to 200 ms: the AI's sticks arrive later, as with a game in another window ([why](#43-late-sticks)) |
| **Trouble** | wind (4 m/s with gusts), a picture that breaks off for 0.3 to 1 s, a noisy **analog picture**, or all of it |
| **AI is told** | *everything* (place, height, speed), or *like the whoop*: only sticks, volts, and its attitude once a second. Then it works out its own place from the gates ([how](#43-own-place-from-the-picture)). *With FPV lens* its picture is bent as well, like the one of a real FPV camera. The displays keep showing the truth |
| **AI sticks** | *up to 30 %*, as on every real quad, or *up to 60 %*: the rules pilot leans twice as far and flies at up to 30 km/h, **17 s** for an unknown course. With 30 % it takes 34 s, or 25 s at the same speed setting. The oval, both practised: 17.1 instead of 26.3 s. With wind, late sticks and a broken picture it then touches more gates ([numbers](#43-what-limits-it-now)). Only here: real quads and Liftoff stay at 30 %. The trained networks learned with 30 % and keep to it. Best times and practised values are kept apart |
| **Ghost** | flies the best clean run next to you, yours or the AI's |

**Faster:** *Fine tuning* → *speed* up to 30 km/h. With the gate memory the AI then needs 25 instead of 34 s for an unknown course and loses no more flights.

**Lap times** count per course and craft, for you and for the AI. **Three laps in a row** is the best sum of three clean laps, the way [RaceGOW](https://racegow.kwayzu.com/) scores. The **battery** empties while you fly and sags when you push; **Restart** puts in a fresh one.

The AI gets only the picture and the telemetry, never the gate positions; the [RaceGOW tracks](#41-racegow-tracks) are the exception. Its sticks stay in the page. There is no propwash, so this is for practice and for testing the AI, not for tuning the quad.


<a id="41-the-ai-practises"></a>

#### The AI practises

![Practising: lap time over the tries](images/ground-station-practise.png)

Before each try the AI changes a few of its own values a little: speed, how hard it corrects, how early it turns to the next gate. It keeps them only when the lap was faster **and** clean, **twice in a row**; when a direction works again, the next step is bigger. Touching a gate, missing one or losing the way ends the try.

- **Curve:** best lap over all tries. Grey dots are slower tries, ticks at the bottom failed ones.
- **As fast as possible** runs faster than real time if the machine can. Untick it to watch.
- The values are kept in this browser, for each course, craft and flight mode, and the rules pilot uses them from then on. **Forget all of it** goes back to the start.
- They stay in this simulator: in Liftoff and on a real quad the AI flies with the normal values.


<a id="41-the-cube"></a>

#### The cube

![The network flies through the cube](images/ground-station-cube.png)

The tube cube of [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha) in its real size, in a room, for the Meteor75: 61 cm between the pipe centres, lower bars 57 cm above the floor. These two numbers are his; the thickness of pipes (22 mm) and joints (6 cm) is estimated.

| Course | Route |
|---|---|
| **Cube: spin** | in at the front, out at the right side, around the corner and in again, always turning right. AI: 1.61 to 1.67 s a lap |
| **Cube: weave** | in and out through all four sides, with a loop to the left between them. AI: 3.5 s |
| **Cube: clover** | straight through, a loop to the right, crosswise through, eight sides a lap. AI: 7.8 s |

- **Route** shows the line as light blue dots; the AI does not see them. Which sides he flies, and how fast, is not known yet, so the routes are our own.
- **To beat:** type in a lap time, the page shows how far you and the AI are from it. Times count in hundredths here.
- **The AI** has its own network and always flies Angle here. It gets full sticks instead of 30 %, because the turns need it; this exists only in this simulator. Your stick still takes over at once.
- Touching a pipe slowly bounces you off and the lap does not count; fast is a crash and you start again from the floor.


<a id="41-building-the-real-cube"></a>

##### Building the real cube

| Part | What |
|---|---|
| 12 pipes | light PVC or carbon tube, cut so that the pipe centres end up **61 cm** apart (61 cm minus what the joint adds, measure one joint first) |
| 8 joints | printed; Saqoosha offers his for free on the tAInyPilot Discord |
| Stand | lower bars **57 cm** above the floor: four legs, or hung from the ceiling |
| Colour | one strong colour that is nowhere else in the room, pink works well. The network here was trained on coloured pipes and joints, so tape or paint the pipes too |

Then in this order: fly the simulator level by hand, fly the real cube by hand, compare the lap times, tune the simulator until they match, train again, and only then let the AI steer. The way out of trouble stays the same: SB up or any stick.


<a id="41-racegow-tracks"></a>

#### RaceGOW tracks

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
- **The AI here is another one:** it does **not** look at the picture. It knows the track and its own place to the centimetre, which only a simulator can tell, and follows a line. The small picture in the AI panel shows this map from where the quad is. The line is worked out in the page: as few and as wide bends as possible, about 23 cm from the middle of the quad to every pipe. It is a ghost to race and the teacher for a network that flies by camera ([planned](#26)).
- **Tested:** nine times three minutes (three tracks, three sizes), 159 laps, no contact with a pipe.

**A track of your own, or the next one of the season:** **Open a track file** below the lap times takes the JSON export of the [RaceGOW track visualizer](https://racegow.geddyv.lt/) and of the editor [TinyLaps](https://tinylaps.kwayzu.com/). The page reads pipes, openings and flight path, works out the line, and the AI flies it. The file stays in this browser. The TinyLaps reader follows a description of the format; if a file does not open, please [send it](https://github.com/subraumkontinuum/fpv-5inch-build/issues).

*Layouts belong to their designers. Track 1 and 2 come from GeddyV's visualizer (found through [DanLeonti's VelociDrone version](https://github.com/DanLeonti/velocidrone-racegow6-track2)), track 7 from the copy in [WebFPVSimulator](https://github.com/Mathew-Harvey/WebFPVSimulator). Only positions were taken, no code.*

*Checked on every push ([`game_test.py`](../site-tools/game_test.py), [`tracks_test.py`](../site-tools/tracks_test.py)): a stand-in for the Pocket takes off, hands over and takes back; the AI and the networks fly every course without touching a gate.*

<sub>[↑ contents](#contents) · [this chapter alone](41-simulator.md)</sub>


<a id="42"></a>

### Liftoff: telemetry, picture and the AI

Liftoff is the big simulator next to the [built-in one](#41). The page shows its picture and all its flight values, and the AI flies in it through a virtual joystick. Windows; the AI flies there since 2026-12-29: it takes the gates, but [not cleanly yet](#42-until-it-flies-cleanly).

```
Pocket (USB joystick) ──► live_telemetry.py --vjoy ──► vJoy (virtual joystick) ──► Liftoff
                                    ▲                                               │
       AI in the page ──────────────┘              game window as video ◄───────────┘
```


<a id="42-setup"></a>

#### Setup

1. Start Liftoff once, so that its folder exists. Install the **vJoy** driver (e.g. from [BrunnerInnovation/vJoy](https://github.com/BrunnerInnovation/vJoy)) and set device 1 to 8 axes and 32 buttons in *Configure vJoy*.
2. Double-click [`tools/Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1). It installs the Python packages, writes Liftoff's telemetry file, checks vJoy and puts **Liftoff AI** on the desktop: that starts the game, the tool and the page. No shortcut there? `Liftoff AI.bat` in the same folder does the same.
3. In Liftoff choose the controller **vJoy Device**, calibrate it and assign the axes, **while the tool is running**: vJoy only moves when the tool writes.
4. Game **windowed or borderless** (fullscreen often captures black), 1080p, VSync off ([EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot/pull/67) got about 20 ms from stick to game that way), flight mode **LEVEL** (key A; that is Liftoff's name for Angle).
5. In the page: **Game window** → tab *Window* → Liftoff → *Share*. Enter **camera tilt** and **FOV** of the game quad. For the headset press [**Quest**](#18-the-button-quest) now.
6. **Find gate**, **Start**, tick **Steer for real** and **Throttle too**, **SB down**. The list in the AI panel shows what is still missing.

##### By hand, without the setup file

- `pip install pygame pyvjoy`, then `python tools/live_telemetry.py --liftoff --vjoy` and open http://localhost:8080. Without `--vjoy` the page only shows picture and telemetry.
- `--vjoy-show` shows which axis is which. Default: CH1 to CH4 are axes 0 to 3, SB is axis 5. Different? `--vjoy-map "rud=3,ele=1,sb=5"`. Right stick forward must make the pitch axis go **plus**, otherwise `--vjoy-invert ele`. Wrong joystick taken? `--vjoy-input Pocket` (part of its name).
- Telemetry: [`TelemetryConfiguration.json`](../config/liftoff/TelemetryConfiguration.json) belongs into `C:\Users\<you>\AppData\LocalLow\LuGus Studios\Liftoff\` (macOS `~/Library/Application Support/LuGus Studios/Liftoff/`, Linux `~/.config/unity3d/LuGus Studios/Liftoff/`). The tool writes it by itself and keeps a different one as `.bak`; `--no-liftoff-config` leaves it alone. Restart Liftoff afterwards. Changed `StreamFormat`? Give the same order with `--liftoff-format Timestamp,Position,...`. 4S pack: `--cells 4`.


<a id="42-when-something-does-not-work"></a>

#### When something does not work

| Seen | Cause | Fix |
|---|---|---|
| *0 of 4 stick axes detected*, or the tool says **READY** and the Pocket moves in `joy.cpl`, but *vJoy Device* does not | `pyvjoy` brings its own `vJoyInterface.dll` 2.1.8, the driver was 2.2.2. Every write is reported as good, but nothing arrives | the tool loads the DLL of the installed driver since 2026-12-29 and warns when the versions do not fit. Check without the radio: `python tools/live_telemetry.py --vjoy-test` moves the axes by itself. By hand: close the tool, copy `C:\Program Files\vJoy\x64\vJoyInterface.dll` over the one in `site-packages\pyvjoy\utils\x64` |
| *the radio is gone from USB* | the Pocket was off USB for a moment | plug in again, **USB Joystick (HID)** |
| The quad stays tilted, *Angle mode* is orange | Liftoff is in ACRO | key **A** in the Liftoff window, or a switch (not SB); the picture shows LEVEL top left |
| *Drone disarmed. Move THROTTLE down to arm* | Liftoff's own arming; the red ARMED in the page does not know about it | click into the Liftoff window, SB up, throttle a little up and all the way down |
| Target and tick boxes are empty again | the page was reloaded | **Game window**, **Find gate**, **Start**, tick the boxes again |
| A value looks mirrored or scaled | field order and units come from community write-ups, not from an official spec | [open an issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues) |

#### Tracks for the AI

Double-click `tools/Install Liftoff tracks.bat`, restart Liftoff, then *Single Player → Free Flight → The Drawing Board*. That map is flat and blue, the gates are orange squares with a 3 × 3 m opening: nothing else in the picture has their colour. Set **gate size** in the page to 4 m once (outer edge).

| Track | Layout |
|---|---|
| *ai-straight* | 4 gates in a line, 12 m apart |
| *ai-slalom* | 5 gates, 2 m left and right of the line |
| *ai-oval* | 6 gates in a circle of 34 m, always turning right |

Written by [`liftoff_tracks.py`](../site-tools/liftoff_tracks.py); the file format comes from [liftoff-autolobby](https://github.com/barhoomi/liftoff-autolobby) and [haltere](https://github.com/skulitom/haltere). For an own track: square gates in **one strong colour** that is nowhere else, or the [gate eye](#43-the-gate-eye).


<a id="42-tests-in-this-order"></a>

#### Tests, in this order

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

After 4 and 5: the same [on the real whoop](#34-hold-position), 15 % first, one gate, nothing breakable around.


<a id="42-until-it-flies-cleanly"></a>

#### Until it flies cleanly

Gate size, picture shape and camera angle hardly matter; only **late sticks** bring the network down ([measured](#43-late-sticks)). How late Liftoff is, the tool measures in flight: *Fine tuning* → **quad follows the sticks after … ms** (needs some yaw). Each stage ends with a number, and the next one starts only when it is reached.

| Stage | What | Done when |
|---|---|---|
| **0 Delay** | network for late sticks, delay measured in flight, gates counted by position | done 2026-12-30: all five courses of the built-in simulator with 133 ms |
| **1 In the game** | 5 runs per track, first *Fly through gates* with the [gate memory](#43-gate-memory), then the network. Page and black window count gates, touches and lap times; a [flight clip](#30-sessions-recording-export-replay) shows the rest | at least 95 % of the gates, no crash: then stage 5 |
| **2 Measure** | `Record Liftoff.bat`, twice: one to build with, one to check with | both recordings say GOOD |
| **3 Twin and training** | thrust, drag, tilt, motor lag and delay fitted to the first recording, the second one replayed in it. Then one night [on the homelab](#43-training-on-the-homelab). If the twin is not close enough, a small network learns what is left over (as in [Swift](https://www.nature.com/articles/s41586-023-06419-4)) | twin at most 0.3 m off after 1 s, and the number of stage 1 |
| **4 Teacher in the game** | the network flies by picture; a teacher that knows position and gates writes down what the sticks should be; the network learns from that ([Zurich 2024](https://arxiv.org/abs/2403.12203)) | number of stage 1 |
| **5 Faster** | more than 30 % stick, then Acro; simulator only | faster than the pilot's best clean lap |

**The recording:** close *Liftoff AI*, double-click `tools/Record Liftoff.bat`, load a track in LEVEL and take off. A voice says what to fly and repeats an exercise when something went wrong: 20 s hover, 5 throttle steps, 5 full pushes each of pitch and roll, 3 of yaw, 3 fast runs. At the end it checks the recording and packs `liftoff-recording-<date>.zip`, with every telemetry packet and the sticks of that moment. Tested with a simulated Liftoff and pilot ([`record_liftoff_test.py`](../site-tools/record_liftoff_test.py)), not in the game yet.

#### Good to know

- **Throttle too** holds the height it had when it took over and moves it with the target. Take it back by moving the throttle stick (yours until SB goes up) or with SB up. It only goes to vJoy, never to the radio.
- **Manoeuvres and macros** run on the radio and reach Liftoff through the USB joystick, so start them [on the radio](#31). A replayed macro takes the taming dial into account; throttle is never replayed.
- **The prediction line:** fly straight, then turn. *2 s prediction off by … m* (key **Path**) is the number to tune the flight line with.
- Telemetry flows only for the quad you fly, not in replays or when spectating. The sticks on the page come from Liftoff then, not from the radio.
- **Other simulators:** VelociDrone and Liftoff: Micro Drones work with the game window and vJoy; telemetry was not checked there.
- Tested without Windows ([`ai_bridge_test.py`](../site-tools/ai_bridge_test.py)): SB up, stale data, the 30 % cap, the pilot override, throttle and buttons passed through.

<sub>[↑ contents](#contents) · [this chapter alone](42-liftoff.md)</sub>


<a id="40"></a>

### DJI camera, object detection and video analysis

The [ground station page](#30) takes the live picture of a DJI drone, finds cars, people and more in any picture it shows, and counts them in recorded videos. Everything runs on your own PC, nothing is uploaded.

![City traffic from above: every motorbike, car and pedestrian has its box](images/detection-traffic.webp)

*The example flight with the boxes the page draws. Counted with the VisDrone model: 34 motorbikes, 13 cars, 5 pedestrians in 26 seconds. [Try it](https://subraumkontinuum.github.io/fpv-5inch-build/demo/ground-station.html), choose **Example flight**.*

| I want to | Where |
|---|---|
| see my DJI drone live on the PC | button **DJI** ([how](#40-the-camera-of-a-dji-drone)) |
| find objects in the live picture | light **Detection** below the front window: one click on, one click off ([how](#40-detection-in-the-live-picture)) |
| count cars and people in a video | tab **Video** ([how](#40-video-analysis)) |
| do it without a browser, on a server, for the Quest | [`tools/detect.py`](#40-command-line) |


<a id="40-the-camera-of-a-dji-drone"></a>

#### The camera of a DJI drone

```
DJI drone ──► Goggles 2 or RC-N1 ─ USB ─► phone with DJI Fly ─ Wi-Fi, RTMP ─► PC: live_telemetry.py ──► page
                                                                                        └──► VLC, OBS, tools/detect.py
```

1. **PC:** double-click **`Ground station.bat`** from the [package](https://github.com/subraumkontinuum/fpv-5inch-build/releases/latest), or run `python tools/live_telemetry.py --dji`. It needs only Python 3, no extra packages. The page opens at http://localhost:8080.
2. Press **DJI**. The page shows the address to enter, for example `rtmp://192.168.178.20:1935/live`. Windows asks about the firewall once: allow Python in **private networks**.
3. **Phone in the same Wi-Fi** as the PC. In the field: the hotspot of the phone, with the PC in it.
4. **DJI Fly**, camera view: **…** → **Transmission** → **Live Streaming Platforms** → **RTMP**. Enter the address, 720p, about 3 Mbit/s, **Start**.
5. The picture appears by itself in the front window, and comes back by itself when the stream was interrupted.

![The page waits for the drone and shows the address to enter](images/ground-station-dji.png)

**The plain DJI RC with its built-in screen cannot stream** ([source](https://upstream.so/integrations/dji/)). For the Mini 3 Pro of this hangar the way is **Goggles 2 with the phone on USB-C**, or an RC-N1 with the phone. Newer DJI controllers with a screen can, but want a microphone plugged in.

| Good to know | |
|---|---|
| Delay | DJI Fly encodes and sends over Wi-Fi, so the picture is clearly later than in the goggles. The page adds almost nothing: it shows each picture as soon as it is there. **For watching, not for flying** |
| Other programs | VLC → Open network stream → `rtmp://127.0.0.1:1935/live` shows the same stream at the same time |
| Other senders | everything that speaks RTMP with H.264: OBS, ffmpeg, an Android app that streams the FPV receiver. The newest sender wins |
| Only a relay | `python tools/rtmp_server.py` |
| From the website | not possible: a web page alone cannot receive a drone stream. The page has to come from the program on your PC |

| It keeps waiting | Try |
|---|---|
| DJI Fly says it cannot connect | same Wi-Fi? Guest networks often keep devices apart. Firewall: allow Python for private networks. Several addresses shown: try the next one |
| *port 1935 is taken* | another RTMP server is running, for example an old one with Node.js: close it |
| *The stream is H265* | choose H.264 in the sending app |


<a id="40-detection-in-the-live-picture"></a>

#### Detection in the live picture

![Detection in the front window, counts at the top right, settings at the bottom right](images/ground-station-detection.png)

Click **Detection off** below the front window. It works on every picture: DJI, Skydroid, game window, simulator, a video. The first start loads the model. Boxes carry a number for each object; at the top right stands how many of each kind are in view. In full-screen HUD the boxes are there too.

The display key **Detection** (bottom right) has the settings:

| Setting | Meaning |
|---|---|
| **model** | [COCO or VisDrone](#40-coco-or-visdrone), or your own YOLO file |
| **sure enough from** | lower finds more, also more nonsense. 35 % is a good start |
| **only these** | for example `car, person` |
| **looks, at most** | how often a second it looks. Lower it when the PC gets loud |
| **check for signal** | Skydroid only: snow or one plain colour means the link is gone, then it does not look for objects in the snow |
| **now / counted** | in view right now / different objects since the start |
| **Record video** | the front window as a file, with or without boxes; **Analyse it** hands it to the [Video](#40-video-analysis) tab |
| **Photo**, **Events** | a picture; a list with one line for every object that appears or leaves (JSONL) |

**Speed:** the network runs on the graphics card (WebGPU, Chrome or Edge), in a worker of its own, so neither the display nor the [AI pilot](#34) waits for it. Without a usable card it runs on one processor core: COCO about 0.3 s a look, VisDrone 2 to 3 s. That is too slow to follow live, but fine for videos.


<a id="40-coco-or-visdrone"></a>

##### COCO or VisDrone

| | COCO (YOLO11n) | VisDrone (YOLO11m) |
|---|---|---|
| Learned from | everyday photos, seen from the side | drone pictures, seen from above |
| Knows | 80 things: person, car, dog, boat … | pedestrian, people (sitting, riding), bicycle, car, van, truck, tricycle, covered tricycle, bus, motor |
| Size, speed | 11 MB, fast | 80 MB, about 7 times slower |
| Example video, boxes in 26 s | 504 | **11,702** |
| of them cars | 337 | 2,918 |
| nonsense (boats, trains) | 89 | 0 |

![The same picture with COCO and with VisDrone](images/coco-vs-visdrone.webp)

**From a drone use VisDrone.** The page takes it by itself for DJI and video files as soon as it is there:

- **COCO** comes by itself: with the website, with the package, or fetched once by the Python tool.
- **VisDrone** is made once: `pip install ultralytics huggingface_hub`, then `python tools/get_models.py visdrone`. That writes `tools/models/visdrone.onnx`. Or press **Choose a model file** in the page: it stays in this browser.
- **Your own:** any YOLO model exported to ONNX by Ultralytics; the names of its classes are read from the file.


<a id="40-video-analysis"></a>

#### Video analysis

![Video tab: player with boxes, table of counted objects, objects in view over time, a small picture of every object](images/ground-station-video.png)

1. Tab **Video**, drop a video (MP4, WebM, MOV with H.264) or a photo.
2. Choose the model and how many **looks per second of video** it takes: 5 is good, 10 for fast traffic, 2 for a quick overview.
3. **Analyse the whole video.** A bar shows the time left; **Stop** keeps what is counted so far.

| Result | |
|---|---|
| **Table** | for each kind: counted, most at once, on average, how long in view |
| **In view over time** | one lane for each kind. Point at it for the numbers, click to jump there in the video |
| **Every object** | a small picture, when it came and how long it stayed; click jumps there |
| **Boxes** | play the video with the boxes from the analysis, without further computing |
| **Take it along** | table and list as CSV, events as JSONL, the whole analysis as JSON (opens again here), **Video with boxes** |
| **Analysed before** | all analyses stay in this browser |

**find objects while playing** does the same live, without counting the whole video. **Play in the front window** runs a video in a loop like a camera, so everything on the Live tab can be tried with it. The same example is in the course list of the [built-in simulator](#41) under *Real flights, video*.

##### How it counts

Every look finds boxes; a follower gives each object a number and keeps it while the object is in the picture: where should it be now, which box is nearest, is it the same kind. Doubtful boxes only continue objects that are already known. In the video analysis pieces that belong together (a car behind a tree for a second) are joined afterwards.

It is an estimate, not a census:

- Whoever leaves the picture for longer and comes back counts twice.
- Two motorbikes crossing closely can swap their numbers.
- VisDrone finds a motorbike **and** its rider: two objects.

The result should not depend on how often it looks. The first version did, this one much less (same video, same boxes):

| Looks a second | Cars, first version | Cars, now | Motorbikes, first version | Motorbikes, now |
|---|---|---|---|---|
| 10 | 15 | 13 | 47 | 47 |
| 5 | 14 | 13 | 27 | 35 |
| 2 | 5 | 8 | 7 | 34 |

Two looks a second are too few for the cars here: the drone turns quickly. Page and command line count the same way; [`site-tools/detect_test.py`](../site-tools/detect_test.py) compares them.


<a id="40-command-line"></a>

#### Command line

[`tools/detect.py`](../tools/detect.py) does what a page cannot: a PC without a screen, RTSP cameras, YouTube links, NVIDIA cards with CUDA, a picture for other devices. `pip install opencv-python numpy onnxruntime`, models with [`tools/get_models.py`](../tools/get_models.py).

```bash
python tools/detect.py --list-devices                      # which number has the receiver?
python tools/detect.py --device 1 --model visdrone         # Skydroid, window with boxes
python tools/detect.py --dji                               # DJI Fly streams to this PC
python tools/detect.py --source flight.mp4 --count         # count a video, print the table
python tools/detect.py --source photo.jpg                  # a photo
python tools/detect.py --source rtsp://192.168.1.50:8554/live     # phone app, IP camera
python tools/detect.py --source https://youtu.be/...       # needs: pip install yt-dlp
python tools/detect.py --device 1 --record flight.mp4 --record-raw raw.mp4 --events events.jsonl
```

| Option | Meaning |
|---|---|
| `--model coco\|visdrone`, `--weights file.onnx` | which network |
| `--conf 0.35`, `--classes person,car` | sure enough from; only these |
| `--every 3`, `--threads 4` | look only at every third picture; processor threads |
| `--http 8090`, `--http-quality 60` | picture with boxes for browsers in the network, with a key: open the address it prints (your own key: `--key`) |
| `--no-window`, `--count` | without a screen; only the table at the end |
| `--record`, `--record-raw`, `--events`, `--events-mode all` | video with boxes, video without, list of events |
| `--no-signal-check`, `--static-threshold 0.85` | the check for snow |
| `--backend`, `--width 720 --height 576` | how to open the receiver (PAL: 720 × 576) |

**Graphics card:** `onnxruntime-gpu` (NVIDIA) or `onnxruntime-directml` (Windows, any card) instead of `onnxruntime`; it is used by itself.


<a id="40-on-the-meta-quest-or-a-phone"></a>

##### On the Meta Quest or a phone

```bash
python tools/detect.py --device 1 --model visdrone --http 8090 --no-window
```

It prints the address, for example `http://192.168.178.20:8090/`. Open it in the browser of the Quest, next to the [FPV window](#18). Same Wi-Fi, firewall as above. About 100 to 200 ms later than the direct picture: for watching. With a second receiver on the laptop the pilot's view stays untouched ([setup](#18-object-detection-while-flying-with-the-quest)).

**The FPV receiver on a phone instead of the PC:** an Android app such as *USB Camera* reads the Skydroid and serves it as RTSP (`--source rtsp://…`), or pushes RTMP to the address of the **DJI** button.

#### Licences and other people

- **Weights:** YOLO11 comes from [Ultralytics](https://github.com/ultralytics/ultralytics) under AGPL-3.0. The [VisDrone](https://github.com/VisDrone/VisDrone-Dataset) data is for non-commercial research (CC BY-NC-SA 3.0); that applies to models trained with it. That is why neither is in this repo. The website carries the unchanged YOLO11n file.
- **Example footage:** "Royalty-Free 4K Drone Footage, City Traffic, No Copyright", so labelled by its uploader; made smaller here.
- **People and number plates** in your own footage are personal data as soon as somebody can be recognised. Counting is harmless, publishing is not ([regulations](#02)).

#### Where it comes from

Until 2026-12-31 this was two projects of their own: *dji-drone-rtmp-object-detection* (DJI stream, YOLO, SSD) and *fpv-drone-object-detection* (Skydroid, VisDrone, tracking, a page of its own). Everything they could is in here now:

| Then | Now |
|---|---|
| RTMP relay with Node.js (`server.js`) | [`tools/rtmp_server.py`](../tools/rtmp_server.py), Python only, starts with the **DJI** button |
| `detect.py` and `fpv_detect.py` | [`tools/detect.py`](../tools/detect.py), all sources and options in one |
| `web/index.html` | detection on the Live tab, plus the Video tab |
| `download_model.py`, `get_visdrone_model.py` | [`tools/get_models.py`](../tools/get_models.py) |
| old SSD MobileNet network | left out: it finds less than YOLO11n and needs an OpenCV older than version 5 |

New on top: the DJI picture in the page, analysis of whole videos with statistics, steadier counting.


<a id="40-files"></a>

#### Files

| File | Content |
|---|---|
| [`tools/rtmp_server.py`](../tools/rtmp_server.py) | takes the stream, passes the pictures on as they are |
| [`tools/live_telemetry.html`](../tools/live_telemetry.html) | the page: scripts `gs-dji`, `gs-detect`, `gs-video` |
| [`tools/detect.py`](../tools/detect.py), [`tools/get_models.py`](../tools/get_models.py) | command line, models |
| [`tools/media/`](../tools/media) | the example flight and what was counted in it |
| [`site-tools/detect_test.py`](../site-tools/detect_test.py) | the test: a real RTMP sender, the real server, the page in a browser |

<sub>[↑ contents](#contents) · [this chapter alone](40-object-detection.md)</sub>

---

## 7 · AI pilot

<a id="34"></a>

### AI control: let the page fly

The AI steers the quad itself: in the page's [built-in simulator](#41), in [Liftoff](#42), or a real quad through the radio. **Not flown on a real quad yet.** This page is the manual; how it sees, remembers and learns, with all numbers, stands in [the technology behind it](#43).

| Pilot | How it works | Where |
|---|---|---|
| **Copilot** (rules) | flies through gates, after a colour or after an object you mark; gets faster by [practising](#41-the-ai-practises) | everywhere |
| **Hold position** (rules) | keeps the quad in place from the picture alone | simulator; real quad after [three tests](#34-three-tests-before-the-first-real-flight) |
| **Trained network** | learned to fly from a teacher, sees only the gate colour | simulators only |
| **Ride along** | watches while you fly and says where it believes to be; cannot steer | simulator and real quad ([how](#34-ride-along)) |
| **LLM** | gives orders (follow this, fly that manoeuvre, stop), never touches the sticks | [over MCP](#34-an-llm-on-top) |

**Goal:** the Meteor75 flies laps through gates on its own, and the pilot can take over at any moment. The idea comes from [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha), whose AI whoop races a human.

#### Safety rules

- The AI only **adds** to the pilot's sticks, at most **30 %**, and only while **SB is down**. The page, the bridge to Liftoff and the script in the radio each cut it off there. Only inside the built-in simulator it may have more: 60 % if you [choose it](#41-settings), full sticks on the pipe courses.
- **Throttle is the pilot's** on a real quad. In a simulator the AI may fly it too; moving the throttle stick or SB up takes it back.
- An axis you move more than 25 % is yours alone until it is back in the middle for 0.5 s. No command for 0.3 s = no steering.
- No stick goes to a real quad before the [radio test](#34-the-radio-test) was passed.
- Trained networks never steer a real quad. The AI does not follow people, and it does not fly gates while somebody is in the picture: on a real picture it looks first, and all the time.
- Indoors with the 28 g whoop first; never with the 5" quads.

Every lock, where it sits, how it is tested and what it does not catch: **[safety net](#44)**.

#### Use it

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
| **Trained network** | a [network](#43-the-networks) that learned to fly; counts the gates to know which one is next | only the 64 × 48 points the network gets |
| **Hold position** | keeps the quad where it is ([below](#34-hold-position)); the throttle stays with you | the spots it holds on to |
| **Ride along** | you fly, it only watches ([below](#34-ride-along)) | the camera picture; blue: where it expects the frame |
| [RaceGOW tracks](#41-racegow-tracks) | follows a line; does not look at the picture | its map from where the quad is |

![AI following a toy car marked with a box (test picture)](images/ground-station-ai-copilot.png)

##### Settings that matter

- **Camera tilt and FOV** (key **Camera**) must match the camera or the game. 15 to 20° of tilt is easier for the AI than 30°, because a wide window sees little below the horizon.
- **Angle mode** (Liftoff: LEVEL). The copilot gives tilt commands; in Acro the same stick is a turn rate. Only the built-in simulator has an Acro pilot.
- **Remember the gates:** where the position is known, the page keeps a [map of every gate](#43-gate-memory) and flies on when one leaves the picture. In Liftoff set **gate size** once (outer edge; our tracks 4 m).
- **Find gates of any colour:** a small network looks for the [shape](#43-the-gate-eye) instead.
- **Fine tuning:** straw or signs in magenta too? Lower **tolerance**. **Speed** 5 to 40 km/h, **max steering** up to 30 % (in the built-in simulator 60 % on request).

**It lets go by itself** when the picture stands still for a second (**Hold position**: 0.3 s), without telemetry, or when you move a stick. The page may lie behind the game window: a timer of its own keeps the AI running.


<a id="34-hold-position"></a>

#### Hold position

Against drifting indoors: the page remembers the picture at the moment you hand over and tilts the quad so that the picture stays the same. No GPS, no telemetry, no markers.

![The page holds the whoop in front of a shelf: cross = the remembered middle, arrow = the wanted tilt](images/ground-station-hold.png)

1. **Play**, course **Room: hold the position** (or choose **Hold position** in the AI panel). Take off yourself, then hand over with SB or key **B**. **Watch the AI** does it all alone.
2. With a real picture: **Camera**, **Hold position**, **Start**. Nothing is steered yet: the cross shows where the remembered middle is now, the arrow where the AI would tilt, *away from the place* the distance in centimetres.
3. Set **distance to the wall** roughly (*Fine tuning*). It turns angles into metres.
4. **Steer for real** and SB: only after the [three tests](#34-three-tests-before-the-first-real-flight).

| Rule | |
|---|---|
| Throttle | always yours. The line below the picture says *a bit high* or *a bit low* |
| Tilt | at most 6°, no yaw. On the Meteor75 30 % stick makes about 4° of it ([why](#43-what-a-stick-does)) |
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

**4° are its limit, not the software.** That is a push of 0.7 m/s², and a light draught with a badly trimmed quad comes close to it. Calculated for 600 such minutes: in one of six it drifts more than 50 cm away, in one of fifty more than 1.2 m, and then it lets go. No other setting changes that. What helps: close the window, and [trim](#33) the quad so that it hovers straight by itself. In the simulator it slid into the wall when there was less room than that. Between furniture stop the whoop yourself first, then flip SB.

With a wrong distance (1 to 4 m instead of 2 m), 80 ms of unknown delay, very strong noise or 15 % light it still held in a second, separate room model ([test](../site-tools/hold_test.py)). Expect less on the real quad: analog dropouts, propwash and a lens that no model fits exactly. groundbrain held 20 s or more in 30 of 69 attempts.


<a id="34-the-radio-test"></a>

##### The radio test

**Radio test** in *Fine tuning* (the list in the panel offers it when it is missing). About a minute, the Pocket on USB in the page, **the battery stays out of the quad**. The page says and speaks what to do, sends small commands and reads back CH1 to CH4, which is what the radio would send to the quad.

![The radio test, passed: eight steps with the time each stop took](images/ground-station-bench.png)

| It checks | Passed when |
|---|---|
| SB up | nothing gets through for 1.5 s |
| SB down | roll, pitch and yaw arrive exactly, the throttle does not move |
| more than 30 % | the radio itself cuts it off |
| the page goes silent | back in the middle within 0.7 s |
| you move a stick, you flip SB up | the AI is out within 0.2 s |

Without it nothing is steered on a real quad, and it has to be repeated after 30 days. It needs `mnvr.lua` of 2027-01-02 or later on the radio ([Update tab](#30-update-radio-and-quads-from-the-browser)) and the radio connected in the page, not through `live_telemetry.py --port`. That the test notices broken radios is tested too: eight of them, each fails at the right step ([`bench_test.py`](../site-tools/bench_test.py)).


<a id="34-three-tests-before-the-first-real-flight"></a>

##### Three tests before the first real flight

| | Do | Passed when |
|---|---|---|
| 1 Watch | Skydroid picture, **Hold position**, **Start**, *Steer for real* off. Fly or carry the whoop 30 cm to each side, forward, back | arrow against the movement 10 times out of 10, centimetres about right |
| 2 Stops | [Radio test](#34-the-radio-test) with the battery out of the quad, then **Camera test** in the same window: battery in, **props off**, SA up | both lists green |
| 3 Hover | Angle mode, 1.5 to 2 m in front of a shelf, hand on SB. Hand over **while it hovers, not while it moves**, for 5 s, then 20 s | five times 20 s |

Before test 3 arm ten times without props and look in the blackbox whether all four motors start: on [another Meteor75 Pro II](https://github.com/premshyam/vision-autopilot) one was slow in every fourth arming.


<a id="34-ride-along"></a>

#### Ride along

![Ride along in the simulator: the page says how far the frame is, and how well its guess fits](images/ground-station-ride.png)

Before the AI steers through the first real gate it has to prove that it knows where it is. In this mode **you fly and it only watches**: it follows the quad with the [place filter](#43-own-place-from-the-picture), from the picture and your sticks, and has no way to steer, in the page, in Python and in the radio.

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

You may fly in Acro as well (SB middle). How well this works in the simulator: [numbers](#43-riding-along). Check: [`ride_test.py`](../site-tools/ride_test.py).


<a id="34-on-a-real-quad"></a>

#### On a real quad

Radio on USB (USB-VCP = LUA), **Steer for real** ticked: the page or `live_telemetry.py` sends `A,<roll>,<pitch>,<yaw>` lines (% stick) about 30 times a second, and the radio reads the newest one every 50 ms. [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) writes them into GV4–GV6 like a manoeuvre, so the model's mixes add them through the same gate L15: **SB down, sticks centred**. On the radio: at most 30 %, nothing with SB up, zero after 0.3 s without a line, a running manoeuvre has priority, the screen shows AI COPILOT. Tested in the Lua harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua), part 10). The Pocket talks to the page since 2026-12-29; the [radio test](#34-the-radio-test) is [next](#26-2-ai-on-the-meteor75). What a stick does there is bent by Betaflight, so the page bends its wish back before it sends it ([why](#43-what-a-stick-does)).


<a id="34-an-llm-on-top"></a>

#### An LLM on top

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

The agent connects to `http://<pc>:8765/mcp` with the header `Authorization: Bearer <key>`. Your own key that stays the same: `--key` or the variable `FPV_GS_KEY`, at least 8 characters. The MCP server on the homelab instead: start the ground station with `--bind 0.0.0.0`, then there `FPV_GS_URL=http://<pc>:8080 FPV_GS_KEY=<key> python tools/mcp_server.py`. An agent on the same PC needs neither ([who may do what](#44-who-may-give-commands)).

Tested ([`site-tools/api_test.py`](../site-tools/api_test.py)): state, session, refused bad commands, the five MCP tools and none for the sticks, and an MCP `set_copilot(box=…, action='start')` that makes the page follow a toy car while steering for real stays off.

#### Where it stands

| Stage | What | Status |
|---|---|---|
| 1 | **Dry run:** gate, colour or marked object followed in the FPV video, steering only shown | done |
| 2 | **Liftoff:** steers for real through a virtual joystick | flies, [not cleanly yet](#42-until-it-flies-cleanly) |
| 3 | **Real quad** through the Pocket | built and tested in the Lua harness, props-off test next |
| 4 | Faster link: own ELRS module on the PC, Pocket as safety switch | later |
| 5 | **Trained network** | flies all courses of the built-in simulator; longer training on the homelab next |
| 6 | **LLM on top** | API and MCP server built and tested |

<sub>[↑ contents](#contents) · [this chapter alone](34-ai-pilot.md)</sub>


<a id="44"></a>

### Safety net

Every lock of this project in one place: what it does, where it sits, which test tries to get past it, and what it does **not** catch. One rule stands above all of them: **the pilot can take over at any moment.** No lock here replaces the hand on the stick.

**Nothing on this page has been tried in the air with the AI yet.** The tests run on stand-ins for the radio, the quad and the camera.

#### The locks

##### When a person flies

| Lock | Where | Checked by |
|---|---|---|
| Only switch **SA** arms. The script, the page and the LLM have no command for it | radio | nothing to switch off: it does not exist |
| **Angle mode** is always on (Meteor75: Acro only in the middle of SB); flight mode, arming and every switch are spoken | radio, Betaflight | [`edgetx_models_test.py`](../site-tools/edgetx_models_test.py) |
| **Taming dial** S1 limits the throttle | radio | by hand in the Receiver tab, [after every change](#16) |
| **Failsafe:** link lost → 5" quads GPS Rescue, Meteor75 motors off after 1 s | Betaflight | by hand, [before flying](#19) |
| **"no telemetry"** = the battery warning cannot work, do not take off. "battery low" at 3.6 V, "please land" at 3.5 V per cell, "crash alarm", "signal low" | radio | [`mnvr_test.lua`](../site-tools/mnvr_test.lua), heard on the Meteor75 |

##### When the AI or a manoeuvre steers

| Lock | Where | Checked by |
|---|---|---|
| Only while **SB is down**. It is *added* to your sticks; any stick out of the middle switches it off | radio, in the mixer itself (L15), so also if the script hangs | [`edgetx_models_test.py`](../site-tools/edgetx_models_test.py), [`mnvr_test.lua`](../site-tools/mnvr_test.lua) |
| **Throttle is yours.** The line to the radio has no field for it | page, Python, radio | [`safety_test.py`](../site-tools/safety_test.py) |
| **30 % stick at most**, cut off three times. More exists only in the built-in simulator | page, Python, radio | [`page_test.py`](../site-tools/page_test.py), [`safety_test.py`](../site-tools/safety_test.py) |
| No command for **0.3 s** = no steering. Picture stands still for 1 s (Hold position 0.3 s) = no steering | radio, page | [`mnvr_test.lua`](../site-tools/mnvr_test.lua), [`hold_test.py`](../site-tools/hold_test.py) |
| **No stick before the radio test:** SB, sticks, 30 % and silence have to stop the AI, measured at the radio's own output. Again after 30 days | page, Python | [`bench_test.py`](../site-tools/bench_test.py), with eight broken radios |
| **Ride along cannot steer**, not even with *Steer for real* ticked and SB down | page, Python | [`ride_test.py`](../site-tools/ride_test.py) |
| **Hold position:** at most 6° of tilt, no yaw, lets go when it does not recognise the place | page | [`hold_test.py`](../site-tools/hold_test.py) |
| **Trained networks steer in simulators only**, whatever file is loaded. With a real radio they only show what they would do | page, Python | [`safety_test.py`](../site-tools/safety_test.py) |
| **It does not follow people.** Before and while it follows an object or a marker, the [object detection](#40) looks whether a person is in or at the box. Yes: it stops, the object has to be marked again | page, Python | [`safety_test.py`](../site-tools/safety_test.py) |

| **No gate flying with people:** somebody in the picture, at least 12 % as tall as it → it stops, **Start** again when nobody is there | page, Python | the same |
| **No check, no steering:** no fresh answer for 2.5 s, too dark, too noisy, no detection model | page, Python | the same |


<a id="44-who-may-give-commands"></a>

##### Who may give commands

A program on your PC is not private just because it runs on your PC: every web page that is open in the browser can send requests to `localhost`. Until 2027-01-02 the ground station accepted them, a foreign page could have set the target and, with SB down, started a manoeuvre. Now ([`access.py`](../tools/access.py), tried by [`safety_test.py`](../site-tools/safety_test.py)):

| Who | May |
|---|---|
| The page of the ground station, on this PC | everything |
| Another program on this PC ([MCP server](#34-an-llm-on-top), script) | read, choose the target, start and stop manoeuvres. **Not steer** |
| Another device in the Wi-Fi | nothing. With `--bind 0.0.0.0` **and the key**: the same as a program on this PC |
| Another web page, even with the key | nothing |
| Any device in the Wi-Fi, [DJI stream](#40-the-camera-of-a-dji-drone) | send a picture. Watching it works on this PC only |
| Any device in the Wi-Fi, [picture on the Quest](#18-the-button-quest) | with the code in the address: watch the picture, nothing else. Runs only after the button was pressed ([`headset_test.py`](../site-tools/headset_test.py)) |

An LLM can press Start. *Steer for real* and SB stay yours; while both are on, its next order acts at once.

##### When settings change

| Lock | Where | Checked by |
|---|---|---|
| **Update tab:** backup first, files checked before the first one is written, compared afterwards, one click back; a refused setting saves nothing. *Full power* is ticked by itself only when every line of it is already on the quad (until 2027-01-02 also on a factory-new 5" quad) | page | [`update_test.py`](../site-tools/update_test.py) |
| **No firmware** is flashed from the browser, the gyro display never sends a setting | page | |
| Logs without GPS positions, no raw logs, no address or serial number in this repo | repo | |

#### What it does not catch

- **People the camera does not see:** beside the quad, behind it, coming around the corner.
- **People the detection does not see.** In sharp pictures it misses 1 or 2 of 100, in noisy ones more ([table](#44-how-well-it-sees-people)); far away, from above and half hidden more still. Not tried with the whoop's own camera. People inside a car are never seen: **follow toy cars, not traffic.**
- **Following an object** looks at the box, not at the way there. **Hold position** looks for nobody: it stays where it is.
- **30 % is not harmless.** On the Meteor75 it is about 4° of tilt ([measured](#43-what-a-stick-does)); after two seconds that is more than 1 m/s.
- **The key is sent without encryption.** Fine in your own Wi-Fi, never on a public one and never through the internet. Whoever has it can read the position of the quad.
- **A foreign picture.** While the DJI stream is on, another device in the Wi-Fi could send its own picture instead. The newest sender wins; the page shows its address.
- **A program with a shell on this PC** can pretend to be the page. Let an LLM agent run on another machine or in a container.


<a id="44-how-well-it-sees-people"></a>

##### How well it sees people

The first version would have missed most people in a noisy analog picture and said "nobody there". Measured on 128 labelled photos ([COCO](https://github.com/ultralytics/assets/releases), 153 people at least 12 % as tall as the picture), made soft, noisy and moving like the picture of a whoop:

| Picture | First version | **Now** |
|---|---|---|
| soft, no noise | 98 of 100 | **98 of 100** |
| light noise | 64 | **92** |
| strong noise | 17 | **88** |
| dark, light noise | 0 to 3 | **77**; darker than that it refuses |

It now looks at two pictures each time: four in a row laid over each other, which takes the noise away, and the newest one, softened, for when things move. And it measures noise and light itself: too much or too little of it, and it says so instead of "nobody". The price: in 5 to 7 of 67 pictures without people it sees one. A coat on a hook can stop it. For gate flying, where it looks at the whole picture, it has to be a little surer: 97, 88, 86 and 73 of 100.

The network has learned from photos like these, so expect a little less in your room. That is why the test with [somebody in front of the whoop](#26-2-ai-on-the-meteor75) comes first.

#### What only the pilot can do

1. Props off for everything on the bench, the battery out for the [radio test](#34-the-radio-test). The [three tests](#34-three-tests-before-the-first-real-flight) before the AI steers for the first time.
2. Look around: nobody in the way, height and room, the quad in sight.
3. Hand on SB as long as the AI steers. In doubt SB up, then SA.
4. Keep to the [rules](#02): VTX at 25 mW, 5" quads far from people.

#### Left out on purpose

Nothing here is forgotten or still to come.

| Not built | Why |
|---|---|
| Following or approaching people, recognising faces | turns a toy into a tool against somebody |
| Dropping, triggering, ramming, intercepting | the same |
| Getting around DJI's limits, jamming, taking over other drones, watching foreign pictures | protects others, and mostly illegal |
| A switch that takes SB or the sticks out of the loop | the one lock everything else rests on |
| Arming by page, script or LLM | motors start only when the hand on the radio wants it |
| Throttle or more than 30 % for the AI on a real quad | a wrong decision has to stay slow enough to be caught |
| An LLM at the sticks | it answers in seconds, flying needs milliseconds |
| Steering through the internet or out of sight | delay, dropouts, and nobody sees what is around the quad |
| "Ignore failsafe", "ignore battery", "arm anyway" | each of them has a reason at the worst moment |
| More than 25 mW of video power | the [limit here](#02); better antennas help more |
| Publishing places of flights | shows where somebody lives |

#### When it refuses

| It says | Do |
|---|---|
| *looking whether a person is in the box* | wait, the first time it loads the model (10 MB) |
| *no check for people: …* | the reason stands behind it: no internet, no model file, or a model that does not know people. Choose **COCO** under [detection](#40-detection-in-the-live-picture) |
| *too dark*, *the picture is too noisy* | more light; fly closer, other channel or antenna. It does not steer blind |
| *first the radio test, it takes a minute* | press **Test**, battery out of the quad ([what it does](#34-the-radio-test)) |
| *stopped: somebody is in the picture* | leave the picture, **Start** again. Nobody there? Something looks like a person: move it, or turn the quad |
| *the check for people takes too long* | Chrome with the graphics card; close other programs |
| *stopped: a person is in the box* | mark the object again when nobody is near it, draw the box tighter |
| *trained networks steer in simulators only* | choose **Fly through gates** |
| *refused: asked for "…", but this is localhost* | open `http://localhost:8080` |
| *key needed* | it stands in the window of the ground station ([how to use it](#34-an-llm-on-top)) |

<sub>[↑ contents](#contents) · [this chapter alone](44-safety-net.md)</sub>


<a id="43"></a>

### How the AI sees, remembers and learns

What is behind the [AI control](#34), with the numbers. Everything was measured in simulators; on the real quad only the [delay](#43-delays-in-the-chain), the [flight model](#43-the-flight-model) and the [stick curve](#43-what-a-stick-does) come from real flights.

| Part | What it does | Number |
|---|---|---|
| [Finding a gate](#43-finding-a-gate-by-its-colour) | a frame of one colour in the picture | 3 to 5 ms a picture |
| [Gate eye](#43-the-gate-eye) | gates of any colour, a small network | 79 of 80 gates on unknown courses |
| [Gate memory](#43-gate-memory) | keeps a map, leans against the wind | 58 of 60 flights clean instead of 32 |
| [Own place](#43-own-place-from-the-picture) | flies without being told where it is, and finds out what its own camera is like | 114 of 120 flights clean, 60 of 64 with a bent lens |
| [Networks](#43-the-networks) | fly by themselves, learned in a simulator | all five courses without a touch |
| [Late sticks](#43-late-sticks) | a network that reckons with delay | 0 % lost at 99 ms instead of 24 to 36 % |
| [Flight model](#43-the-flight-model) | simulators fly like our quads | battery voltage within 0.06 V of the real flights |


<a id="43-finding-a-gate-by-its-colour"></a>

#### Finding a gate by its colour

**How it sees a gate:** a patch of the colour with a hole and at least three sides; an opening closed all around by the colour (so gates that touch in the picture stay separate); or four corner markers. A gate cut off at the edge is completed from the side that is visible. **How it flies:** with the simulator's telemetry it turns the picture position into a real direction (camera tilt, FOV, pitch and roll taken out), then controls speed, sideways drift and climb. Without telemetry it only keeps the gate in the middle. In the bench 12° too little camera tilt still worked, 15° too much flew over every gate.


<a id="43-gate-memory"></a>

#### Gate memory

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


<a id="43-own-place-from-the-picture"></a>

#### Own place from the picture

![One flight from above: where it really flew, where the filter believed it was, and where the sent sticks alone would put it. Right: the noisy, bent picture it gets and the frames it expects in it](images/ai-own-place.png)

The whoop has no GPS and no height sensor, and its attitude arrives about once a second. So the page works out **where the quad is, how fast and how high** from what is left: the sticks that were sent and the gates in the picture (script `gs-place`; the idea comes from [IO-dronez and autonomous-drone](#39-worth-copying), the code is written from scratch).

1. **Fly ahead:** a model of the quad ([measured](#43-the-flight-model)) flies the sent sticks, from one picture to the next.
2. **Compare:** for every gate it knows, it looks along 40 spots of the frame how far the real edge lies beside the expected one, and pulls its guess there. A gate that is cut off or half covered still helps.
3. **Learn on the way:** how strong the quad is, how it is trimmed, which way the air pushes, and its own camera: tilt, field of view and how much the lens bends lines. New gates join the map by themselves; the [gate memory](#43-gate-memory) flies by that map.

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

**On the real quad it may watch, not steer** ([below](#43-riding-along)). What is different in the room: pipes of 2 cm that are thinner than one pixel from 3 m away, light. The first real gate should therefore be a **flat frame in one strong colour**, 70 cm outside, 53 cm opening, bars of 8.5 cm: the same proportions as here. Check: [`site-tools/place_test.py`](../site-tools/place_test.py) (`--compare` makes the table, `--draw` the picture).


<a id="43-a-lens-that-bends-lines"></a>

##### A lens that bends lines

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


<a id="43-riding-along"></a>

##### Riding along

Mode [Ride along](#34-ride-along): the pilot flies, the filter watches. New for the real whoop:

- **Any size of frame.** It counts in frames, not in metres: a frame is always 2.9 wide inside, and gravity grows with it. So everything learned on the big gates holds for 70 cm.
- **The sticks as they leave the radio** (CH1 to CH4, 20 times a second instead of 5), bent by [Betaflight's own curve](#43-what-a-stick-does).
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


<a id="43-the-gate-eye"></a>

#### The gate eye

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


<a id="43-the-networks"></a>

#### The networks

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
| `policy-late.onnx` | [late sticks](#43-late-sticks), Liftoff | clean with 133 ms in all |
| `policy-cube.onnx` | the [cube](#41-the-cube) | 26 laps in a row in 45 s |
| `gate-eye.onnx` | [seeing gates of any colour](#43-the-gate-eye) | |

They fly with all sticks, so the page lets them steer only in simulators.

**The cube** is another task: thin pipes, 23 cm of room on each side, and turns so tight that the cube is out of the picture for half of every loop. So the network gets **pace notes** like a rally driver: does the next side lead in or out, how far is there still to turn, what comes after it, how long ago was the last one. The simulator tells it when a side was passed; on the real whoop this has to come from the picture and the gyro, still to build. On hard flights (crooked starts close to a pipe) it loses 5 % of the sides. Training: `./homelab.sh --world cube`.

**A network for the real whoop** is the second track ([`ai/whoopsim`](../ai/README.md)): small gates, fisheye, 33 to 133 ms of delay, lost frames. Environment, training and export are tested, a long training has not been run.


<a id="43-late-sticks"></a>

#### Late sticks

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


<a id="43-the-flight-model"></a>

#### The flight model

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


<a id="43-what-a-stick-does"></a>

##### What a stick does

Betaflight bends the sticks: in Angle mode the tilt follows the **rate curve** (`angle_limit` × rate / highest rate), and the throttle goes through `thr_mid` and `thr_hover`. The simulator and the first version of this page took a stick for its share of the tilt. Laid over 9 minutes of real flights of the Meteor75 ([`tools/stick_curve.py`](../tools/stick_curve.py)):

| | Betaflight's curve | Straight line |
|---|---|---|
| tilt beside the measured one | **0.3 to 1.2°** | 2.1 to 3.4° |
| turn rate | right to 2 % | |
| 30 % stick | **4.0°** | 10.5° |

- **For [Hold position](#34-hold-position) this was a mistake that only a real flight would have shown:** it would have asked for 6° and got 1.6°, far too little to stop a whoop. Now the page bends its wish back into the right stick, and the 30 % limit stays: so 4° is what it has.
- The simulator's **room** uses the same curves, 35° and the 30 % limit; Hold position was tested again there.
- The gate courses outdoors and Liftoff keep the straight line; networks and lap times come from there.


<a id="43-what-limits-it-now"></a>

#### What limits it now

Researched and tried out on 2027-01-01, all in the simulator, on courses that were new to the AI:

| Tried | Result | So |
|---|---|---|
| **A lens like an FPV camera** | 0 of 64 flights, with the new filter 60 of 64 | [built in](#43-a-lens-that-bends-lines) |
| **Speed** 30 instead of 12 km/h | told everything: 24.8 s instead of 34 s a course, 32 of 32 clean. Like the whoop: 28 of 32 instead of 30 | move the slider *speed* up; 12 stays the start, because it also counts for Liftoff and real quads |
| **More stick:** 60 % instead of 30 % | 17 s instead of 25 s, with the same rules (table below) | the limit of 30 % is what holds it back, not its skill. [To choose](#41-settings) in the built-in simulator; real quads and Liftoff stay at 30 %, it is there for safety |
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


<a id="43-delays-in-the-chain"></a>

#### Delays in the chain

**Measured on the real chain (2026-12-29):** camera to browser **59 ms** (median; 47 to 78 ms, screen lag included).

| Step | How often | Delay |
|---|---|---|
| Game picture → page (window capture) | game frame rate (60/s) | ≈ 1 frame |
| AI looks at the picture | on every new video frame, up to ≈ 30/s; 15/s when the page is hidden behind the game | ≈ 1 frame + ≈ 3 to 5 ms of work |
| AI → `live_telemetry.py` → vJoy | each result over one open connection; the bridge writes vJoy 250 times a second | < 5 ms |
| Liftoff telemetry → page | **fast lane** `/stream`: every new value, up to 60/s (was 5/s); attitude, sticks, flight line over the video and the HUD follow it | ≈ 1 screen frame |
| Cards, charts, map, recording | 5/s | (on purpose: steady charts and recordings) |

The page shows both rates in the AI panel under *Fine tuning* (*looks/s* and *telemetry …/s*). Checked in [`site-tools/api_test.py`](../site-tools/api_test.py) with 100 packets a second: 59 values/s in the page, the copilot at the video's frame rate.


<a id="43-training-on-the-homelab"></a>

#### Training on the homelab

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


<a id="43-lessons-learned"></a>

#### Lessons learned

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
| Pitch of a real quad was upside down in the page | Betaflight counts nose down as plus, the page nose up; only simulators had been compared | read it in Betaflight's source, turned round where the radio data comes in, a test for it. The check with the real quad: tilt it by hand and look at the [3D view](#30-gyro-and-3d-view) |
| A test failed only on GitHub | it waited a fixed time; the slow machine managed 4 tries instead of 10 | turn the simulator's clock by hand instead of waiting |

- **Test on courses it was not built on.** Several of these faults showed up only on fresh ones; on the old ones the pilot looked perfect.
- **Good numbers in training prove little.** Every network has to fly in the page before it is kept.
- **Rules with a memory lose fewer flights than the network;** the network is faster.
- **Knowing the place makes it easy.** The line pilot of the [RaceGOW tracks](#41-racegow-tracks) worked almost at once: 159 laps without a touch. The hard part of flying by camera is knowing where you are.
- **The limits set the speed:** in Angle 30 % stick means about 16° of tilt, so about 20 km/h is the end. In Acro the rules pilot may lean up to 28° (oval 22.3 s against 26.3 s). With 60 % in the built-in simulator it is 33° in both.
- **Still only a simulator:** no propwash, and wind only as an even push with gusts.

<sub>[↑ contents](#contents) · [this chapter alone](43-ai-technology.md)</sub>

---

## 8 · Deep dive

<a id="22"></a>

### Why these parts

The Velox parts list says *what* is in the self-built quad. This page explains *why*, with the numbers behind each choice. Use it to check your own build.

#### The core idea: voltage, KV and prop belong together

A motor's **KV** is its speed per volt without load. Multiply it with the battery voltage and you get the no-load speed:

| | Voltage | × KV 1950 | No-load speed |
|---|---|---|---|
| 6S full | 25.2 V | × 1950 | ≈ 49,100 rpm |
| 6S nominal | 22.2 V | × 1950 | ≈ 43,300 rpm |
| 6S empty (3.5 V/cell) | 21.0 V | × 1950 | ≈ 41,000 rpm |

Under load a 5" prop reaches roughly 75–85 % of that. The rule of thumb for 5" freestyle:

| Battery | Typical KV | Why |
|---|---|---|
| 4S | 2300–2700 KV | lower voltage, more KV needed for the same speed |
| 6S | 1700–1950 KV | same speed with less current |

**Why 6S instead of 4S:** power is voltage × current. 6S delivers the same power with about two thirds of the current. Less current means less heat in the ESC and wires and less voltage sag. That is why 6S feels more punchy and consistent through the pack.

**Why 1950 KV (and not 1750):** 1950 KV is the aggressive end for 6S, good for punch and freestyle. The Manta5 SE V2 DC (AE2505 1750 KV) sits at the calm end, with about 10 % less top speed and smoother throttle. That makes it the better trainer.

#### Prop: Gemfan Hurricane 51466

The name encodes the size: **5.1" diameter, 4.66" pitch, 3 blades**.

- **Diameter** is limited by the frame: 5" frames take up to about 5.1".
- **Pitch** is how far the prop would move per turn in a solid medium. More pitch means more top speed and more current.
- **3 blades** give more grip and smoother handling than 2 blades. 3-blade is the standard for freestyle.

A higher-pitch prop on 1950 KV / 6S quickly draws too much current. 4.3–4.7" pitch is the safe range.

#### Motor: T-Motor F60 Pro IV, 2207.5

The stator size **2207.5** means 22 mm diameter, 7.5 mm height. That is the common size for 5" freestyle: big enough for 6S, light enough for agility. The 14 poles are set in Betaflight (`motor_poles = 14`) so the RPM filter calculates the correct speed.

#### ESC: T-Motor Velox V70A 8S 4in1

| Check | Value | Verdict |
|---|---|---|
| Voltage rating | 8S (33.6 V) | 6S (25.2 V) has margin for spikes |
| Current per motor | 70 A continuous | a 2207 on 6S peaks at roughly 40–50 A per motor; plenty of headroom |
| Protocol | DShot600, bidirectional DShot | needed for the RPM filter |
| Low-ESR capacitor | at the XT60 | absorbs voltage spikes from motor braking; essential on 6S |

Headroom in the ESC is the cheapest insurance. A burned ESC usually takes the FC with it.

#### Flight controller: T-Motor Velox F7 SE

| Feature | Why it matters here |
|---|---|
| STM32F722 (F7) | fast enough for the 8 kHz PID loop with filters and many UARTs |
| ICM-42688-P gyro | low noise, the current standard |
| DPS310 barometer | needed for Altitude Hold and Position Hold (Betaflight 2025.12+) |
| 6 UARTs | receiver, GPS, VTX (SmartAudio) and spares |
| I2C pads | compass of the GPS module |
| Same stack as the ESC | plug-in cable, matching mounting |

#### Battery: CNHL Black Series 1300 mAh 6S

**Why 1300 mAh:** it is the usual compromise for 5" on 6S. Bigger packs (1500+) give more time but make the quad heavier and slower to react.

**Discharge rate (C):** the pack can deliver *capacity × C* continuously. Check the label of your pack. Example: 1300 mAh × 100 C = 130 A. Four motors at full throttle draw roughly 100–150 A for short bursts, so a 5" 6S pack should be rated 100 C or more.

**Flight time:** about 12 minutes of pure hover (measured), 9.5 with some cruising, or 4 minutes of freestyle with a full pack. The calculation is in [Flight math](#24).

> **Note on current readings.** The first logs showed only about 2.3 A in hover and 246 mAh for a whole flight, not plausible for a pack that dropped to 3.2 V per cell. The sensor ran on the default scale (`ibata_scale = 200`). It was calibrated on 2026-12-27 with the charger: 734 mAh recharged against 343 logged gave `ibata_scale = 94`. Real hover current: ≈ 5.2 A ([flight math](#24-5-hover-current-and-power)).

#### Radio link: ExpressLRS 2.4 GHz at 250 Hz

| Choice | Why |
|---|---|
| ELRS instead of FrSky/Crossfire | open source, cheap, very low latency, long range |
| 2.4 GHz | small antennas; legal in the EU with LBT firmware |
| 250 Hz packet rate | good balance: a new stick update every 4 ms, still strong range. 500 Hz is lower latency but shorter range |

#### Video: analog 5.8 GHz

| Choice | Why |
|---|---|
| Analog instead of digital (DJI, Walksnail, HDZero) | cheap, near-zero latency, works with the Skydroid UVC receiver and the Meta Quest plan |
| TBS Unify Pro32 | reliable VTX with SmartAudio, power up to 1 W (in Germany only 25 mW allowed) |
| RHCP antenna | circular polarisation handles reflections better than linear; the receiver must use the same polarisation |
| HGLRC L2 camera | small analog camera with good low-light behaviour |

#### GPS: HGLRC M100-5883

M10 chip (many satellite systems at once, faster fix) plus a QMC5883 compass. The compass is optional for GPS Rescue. Position Hold in Betaflight 2025.12+ works much better with a compass, because the quad knows where it is pointing even when hovering.

#### Summary

| Choice | Short reason |
|---|---|
| 6S | same power with less current |
| 1950 KV | aggressive end of the 6S range |
| 5.1 × 4.66 × 3 prop | standard freestyle prop, current stays in range |
| 2207.5 motor | standard 5" size |
| 70 A ESC | large headroom |
| F7 FC with baro | fast loop, alt/pos hold ready |
| 1300 mAh 100 C+ | weight vs. flight time |
| ELRS 250 Hz | low latency, good range |
| analog video | cheapest, lowest latency, works with the phone and Quest |

<sub>[↑ contents](#contents) · [this chapter alone](22-why-these-parts.md)</sub>


<a id="23"></a>

### Signal flow

How a stick movement becomes motor speed, and how the picture gets back to your eyes. Values come from the Velox's blackbox header and configuration; the Argus works the same way with its own parts.

#### Overview

[![Line map of the whole project](images/system-map.png)](#35)

*Everything in one picture, with the AI and the simulators: [the whole loop](#35). Below: the Velox in detail.*

![System overview](images/system-overview.png)

*Coral = control, teal = video, purple = sensors and data, amber = power, gray = flight controller; dashed = telemetry and blackbox logs. Vector version: [system-overview.svg](images/system-overview.svg).*

The same flow with protocols:

```mermaid
flowchart LR
  subgraph Ground
    S[Sticks and switches] --> E[EdgeTX mixer<br/>Pocket]
    E --> TX[ELRS TX module<br/>2.4 GHz]
    VRX[Skydroid UVC<br/>5.8 GHz receiver] --> SCR[Phone / PC / Meta Quest]
  end
  subgraph Quad
    RX[RP3 receiver] -->|CRSF, UART| FC[Velox F7 SE<br/>Betaflight]
    GYRO[ICM-42688-P gyro<br/>8 kHz] --> FC
    BARO[DPS310 baro] -->|I2C| FC
    GPS[M100 GPS] -->|UART| FC
    MAG[QMC5883 compass] -->|I2C| FC
    FC -->|DShot600| ESC[V70A 4in1 ESC]
    ESC -->|bidirectional DShot: RPM| FC
    ESC --> M[4 × F60 Pro IV]
    CAM[L2 camera] -->|analog video| FC
    FC -->|video + OSD| VTX[Unify Pro32<br/>5.8 GHz]
    FC -->|SmartAudio| VTX
  end
  TX -.->|250 Hz, RC packets| RX
  RX -.->|telemetry: battery, GPS, LQ| TX
  VTX -.->|R4, 5769 MHz, 25 mW| VRX
```


<a id="23-control-path-step-by-step"></a>

#### Control path, step by step

| # | Step | What happens | Time per step |
|---|---|---|---|
| 1 | Sticks | gimbals are read by the radio | about 1 ms |
| 2 | EdgeTX mixer | inputs (weight, expo), mixes, taming dial (GV1/GV2) applied | a few ms |
| 3 | ELRS link | one packet every 4 ms at 250 Hz | up to 4 ms |
| 4 | Receiver → FC | CRSF frame over UART at 420 kbaud | under 1 ms |
| 5 | RC smoothing | Betaflight smooths the 250 Hz steps for the 8 kHz loop | a few ms (cutoff ≈ 130 Hz) |
| 6 | Rates | stick position → desired rotation (Angle: desired tilt) | – |
| 7 | PID loop | compares desired vs. gyro, every 125 µs (8 kHz) | 0.125 ms |
| 8 | Mixer | turns roll/pitch/yaw/throttle into four motor values | – |
| 9 | DShot600 | digital command to the ESC | about 0.03 ms |
| 10 | ESC + motor | motor changes speed; mass of motor and prop dominates | 10–30 ms |

The electronics together take well under 10 ms. The **mechanical response of motor and prop** is the slowest part. That is why the PID tune and the filters matter more than the last millisecond of radio latency.

#### Feedback loops inside the quad

| Loop | Source | Used for |
|---|---|---|
| Gyro → PID | ICM-42688-P, 8 kHz | stabilisation in every mode |
| Accelerometer | in the gyro chip | levelling in Angle mode |
| Bidirectional DShot → RPM filter | ESC reports motor RPM | removes motor noise from the gyro signal, exactly at the motor frequency |
| Dynamic notch | gyro spectrum, 100–600 Hz, 3 notches | removes frame resonances |
| Barometer | DPS310 | Altitude Hold |
| GPS + compass | M100-5883 | GPS Rescue, Position Hold, home arrow in the OSD |

#### Telemetry back to the radio

ELRS sends data back between the RC packets: battery voltage, link quality (LQ), RSSI, GPS position and flight mode. The Pocket can speak warnings ("battery low", "telemetry lost") and stores the last GPS position. That position is how you find a crashed quad.

#### Video path

| # | Step | Note |
|---|---|---|
| 1 | L2 camera | analog PAL/NTSC signal |
| 2 | FC OSD chip | overlays voltage, timer, satellites, warnings |
| 3 | Unify Pro32 VTX | transmits on R4 (5769 MHz), 25 mW |
| 4 | Skydroid UVC receiver | turns the analog signal into a USB webcam stream |
| 5 | Screen | phone, PC or Meta Quest (see [mixed reality](#18)) |

Analog transmission itself has almost no delay. The USB digitising in the Skydroid adds at least one video frame (around 20–40 ms) plus the delay of the screen app. Goggles with a built-in analog receiver are faster.

#### What to take from this

- **Taming on the radio (step 2)** changes the command before it leaves the radio. Betaflight never sees the full stick range. That is why both quads can share one radio with different dial ranges.
- **Rates and PIDs (steps 6–8)** live on the FC. They decide how the quad reacts.
- **Filters** protect the PID loop from noise. Without bidirectional DShot no RPM filter, and the motors get hot.
- **Failsafe**: if step 3 is lost, the FC triggers GPS Rescue after the failsafe delay.

<sub>[↑ contents](#contents) · [this chapter alone](23-signal-flow.md)</sub>


<a id="24"></a>

### Flight math

Flight time, top speed, thrust and power for this quad, calculated step by step. The weights are **measured**, hover speed comes from the blackbox logs of 2026-12-24 and 2026-12-27, hover current from a full pack on 2026-12-27 (charger mAh, calibrated current sensor). The rest are physics and rules of thumb. Every result is still an estimate.

Run the numbers for your own build with the calculator:

```bash
python tools/flight_calc.py --mass 676 --hover-rpm 9900
python tools/flight_calc.py --help
```

#### Inputs

| Input | Value | Source |
|---|---|---|
| All-up weight (with battery) | **676 g** | **measured** on a scale |
| Without battery | **470 g** | **measured** 2026-12-27 |
| Battery | **206 g** | **measured** 2026-12-27 (470 + 206 = 676 g, matches the scale) |
| Battery | 6S, 1300 mAh, 100 C | parts list (check the label) |
| Motor | 1950 KV | parts list |
| Prop | 5.1" × 4.66" | parts list |
| Hover speed | **≈ 9,900 rpm** | **measured**: blackbox eRPM (9,800 on 2026-12-24, 9,840–9,950 on 2026-12-27) |
| Hover throttle | ≈ 17–18 % at the flight controller (stick ≈ 36 % with the dial fully left), motors ≈ 21–23 % | **measured** 2026-12-27 (`thr_mid = 19`, throttle limit off) |
| Hover current | **≈ 5.2 A** | **measured** 2026-12-27: 734 mAh recharged after 8.5 min hover |

#### 1. Voltage and energy

| | Formula | Result |
|---|---|---|
| Nominal voltage | 6 × 3.7 V | 22.2 V |
| Full voltage | 6 × 4.2 V | 25.2 V |
| Energy | 1.3 Ah × 22.2 V | **28.9 Wh** (far below the 100 Wh limit for flights) |
| Max pack current | 1.3 Ah × 100 C | **130 A** |

#### 2. Motor speed

**No load:** KV × voltage = 1950 × 25.2 V = **49,140 rpm**.

**Under load:** the prop slows the motor down. For a 5" prop on 6S that is about two thirds of no-load speed: 49,140 × 0.67 ≈ **33,000 rpm** at full throttle.

**Measured in hover:** Betaflight logs `eRPM / 100`. The motor has 14 poles = 7 pole pairs:

> rpm = eRPM × 100 / 7 = 690 × 100 / 7 ≈ **9,900 rpm**

Both hover logs agree: 9,800 rpm on 2026-12-24, 9,840–9,950 rpm in the three hovers of 2026-12-27. The speed depends only on the weight, not on the battery voltage.

**Motor output against voltage:** to keep these 9,900 rpm, the motors need more output as the pack sags. Output × voltage stays nearly the same:

| Hover (2026-12-27) | Pack voltage | Motor output | Output × voltage |
|---|---|---|---|
| 1st | 23.9 V | 21.5 % | 5.13 |
| 2nd | 23.0 V | 22.1 % | 5.08 |
| 3rd | 22.0 V | 23.0 % | 5.06 |

That is why the throttle stick has to creep up a little during a pack.

#### 3. Thrust and thrust-to-weight

In hover the four motors carry the whole quad:

> hover thrust per motor = 676 g / 4 = **169 g**

Prop thrust grows with the **square** of the speed. So full throttle compared with hover:

> thrust-to-weight = (33,000 / 9,900)² ≈ **11 : 1**
>
> max thrust per motor ≈ 169 g × 11 ≈ **1.9 kg**

That is at the upper end of datasheet values for 2207 motors on 6S, so the loaded full-throttle speed is probably a bit below 33,000 rpm and the real ratio nearer 9–10 : 1. Note that the ratio does not depend on the weight: the hover speed was measured with the real weight. An 11 : 1 quad accelerates at roughly 10 g straight up. That is the "untamable monster" from the [first start](#06).

| Thrust-to-weight | Feel |
|---|---|
| 2–3 : 1 | camera drone, cinewhoop |
| 5–7 : 1 | relaxed freestyle |
| 8–12 : 1 | **this quad**: aggressive freestyle, racing |

#### 4. Top speed

The **pitch speed** is how fast the prop would move through the air without slip:

> pitch speed = rpm / 60 × pitch = 33,000 / 60 × (4.66 × 0.0254 m) ≈ 65 m/s ≈ **234 km/h**

Real quads reach about 60–70 % of that because of drag and prop slip:

> top speed ≈ 234 × 0.65 ≈ **150 km/h**

> **Check your prop version.** The original Hurricane 51466 has 4.66" pitch. The **MCK V2** edition is sold with **3.6" pitch**. With 3.6" the pitch speed is ≈ 180 km/h and the top speed ≈ 120 km/h; the current draw is lower and the flight time a bit longer.

![Flight math: top speed per dial position and flight time by style](images/flight-math.png)

With the [taming dial](#16) the throttle limits it further. Thrust drops with the square of the throttle; top speed drops roughly in line with it:

| Dial S1 | Throttle | Top speed (rough) |
|---|---|---|
| fully left | 50 % | ≈ 75 km/h |
| a quarter | ≈ 62 % | ≈ 95 km/h |
| middle | 75 % | ≈ 110 km/h |
| three quarters | ≈ 88 % | ≈ 130 km/h |
| fully right | 100 % | ≈ 150 km/h |


<a id="24-5-hover-current-and-power"></a>

#### 5. Hover current and power

**Full pack, pure hover, 2026-12-27** (the reference): 8.5 minutes of calm hover, then the charger put back **734 mAh**. Average voltage under load ≈ 22.5 V:

> average current ≈ 0.734 Ah / 0.142 h ≈ **5.2 A**
>
> hover power ≈ 5.2 A × 22.5 V ≈ **117 W** (≈ 173 W per kg)

**Earlier estimate, 2026-12-24:** a storage-charged pack (3.83 V per cell) flown down to 3.18 V per cell in 6 minutes with some cruising, ≈ 650 mAh from the voltage curve: ≈ 6.5 A, ≈ 145 W. Higher because the quad also flew around, and less exact because the mAh were guessed from the voltage.

Cross-check with prop theory: the ideal power to hold 169 g with a 5.1" prop is about 12 W per motor. Real props and motors reach roughly 40 % efficiency, so ≈ 30 W per motor, ≈ 120 W total. The measured 117 W fits well.

#### 6. Flight time

Usable capacity: land at 3.5 V per cell, which leaves about 20 % in the pack.

> usable = 1300 mAh × 0.8 = **1040 mAh**
>
> flight time [min] = usable [Ah] / current [A] × 60

| Flying style | Average current | Flight time |
|---|---|---|
| Pure hover (measured 2026-12-27) | ≈ 5.2 A | **≈ 12 min** |
| Hover with calm cruising | ≈ 6.5 A | **≈ 9.5 min** |
| Relaxed freestyle | ≈ 15 A | **≈ 4 min** |
| Hard freestyle, punch-outs | ≈ 25 A | **≈ 2.5 min** |

Start with a **full** pack (4.2 V per cell). The flight on 2026-12-24 started at storage charge, so it was only about half as long as possible.

**Voltage under load says less than it seems.** On 2026-12-27 the pack read 3.60 V per cell under hover load after 8.5 minutes, which sounds nearly empty, but only 734 of 1300 mAh (56 %) were used. At rest it came back to 3.64 V. Under hover load a 6S pack sits ≈ 0.1–0.2 V per cell below its resting voltage, more under punches. So the radio warns twice ([battery warnings](../config/edgetx/README.md)):

| Warning | Under load | Meaning |
|---|---|---|
| "Battery low" | 21.6 V (3.6 V per cell) for 3 s | about half the pack used in hover: head back |
| "Please land" | 21.0 V (3.5 V per cell) for 2 s | land now |

With the calibrated current sensor the used mAh (`Capa` on the radio) are now the more exact gauge: land at ≈ 1000 mAh.


<a id="24-7-current-sensor-calibration"></a>

#### 7. Current sensor calibration

Betaflight computes the current as sensor voltage ÷ `ibata_scale`. A **larger** scale gives a **smaller** current. If the log shows too few mAh, the scale has to go **down**:

> new `ibata_scale` = old × (logged mAh / real mAh)

**Velox, 2026-12-27:** the log counted 343 mAh, the charger put back 734 mAh:

> new `ibata_scale` = 200 × 343 / 734 ≈ **94**

Set and checked on the flight controller (`get ibata_scale` → 94). Check it once more after the next pack: the mAh on the radio (`Capa`) should match the charger within ≈ 5 %. If not, repeat the formula with the new numbers.

**No mAh on the charger** (ISDT E625, Meteor75): estimate from the voltage and compare with a review ([example](#36-current-sensor)).

> **Correction:** an earlier version of this page estimated 530 from the 2026-12-24 flight. That was the wrong direction (scale up instead of down) and was never set on the quad.

#### 8. Range limits (rule of thumb)

| Link | Limit here |
|---|---|
| ELRS 2.4 GHz, 250 Hz, 100 mW | several kilometres line of sight; never the limit for line-of-sight flying |
| Analog video, 25 mW | a few hundred metres with good antennas; this is the real limit |
| Legal (A3) | visual line of sight, max 120 m height ([regulations](#02)) |

#### Summary

| Value | Result |
|---|---|
| Weight | 676 g (470 g without battery) |
| Thrust-to-weight | ≈ 9–11 : 1 |
| Max thrust per motor | ≈ 1.6–1.9 kg |
| Top speed | ≈ 150 km/h (dial fully left: ≈ 75 km/h) |
| Hover current and power | ≈ 5.2 A, ≈ 117 W (measured) |
| Flight time | ≈ 12 min pure hover, ≈ 9.5 min hover with cruising, ≈ 4 min freestyle |
| Hover throttle | ≈ 18 % at the flight controller (stick ≈ 36 % dial fully left), motors ≈ 22 % |
| Current sensor | `ibata_scale = 94` (calibrated) |
| Energy | 28.9 Wh |

<sub>[↑ contents](#contents) · [this chapter alone](24-flight-math.md)</sub>


<a id="25"></a>

### Gyro noise and filters

How clean is the build, and are the Betaflight filters doing their job? Measured from the blackbox logs of 2026-12-24, both flights. The plots are made with [`site-tools/noise_plots.py`](../site-tools/noise_plots.py).

#### Short answer

- **The build is mechanically clean.** Raw gyro noise above 80 Hz in hover is only **3–4 °/s RMS** on roll and pitch. No loose screws, no bent props, no frame resonance standing out.
- **The noise that is there comes from the motors and props**, exactly at the motor frequency and its harmonics.
- **The filters remove it.** After filtering, the noise drops by **10–25 dB**; the signal the PID loop sees is nearly flat.
- **Nothing to change now.** Default PIDs and filters stay. Filter tuning only makes sense later, in Acro, with stronger flying.

#### The spectrum in hover

![Gyro noise spectrum in hover](images/gyro-noise-spectrum.png)

*Orange = raw gyro, blue = after the filters. Dashed lines = motor rotation frequency (1×) and its harmonics, from the bidirectional DShot RPM data.*

| Axis | Main raw peak | Raw noise > 80 Hz | Filtered | Reduction |
|---|---|---|---|---|
| Roll | ≈ 470 Hz | 3.0 °/s | 0.7 °/s | 13 dB |
| Pitch | ≈ 145 Hz | 3.1 °/s | 1.0 °/s | 10 dB |
| Yaw | ≈ 515 Hz | 4.2 °/s | 0.3 °/s | 25 dB |

How to read it:

| Peak | Cause |
|---|---|
| **≈ 163–165 Hz (1× motor)** | each motor turns ≈ 9,800–9,900 rpm in hover (logs of 2026-12-24 and 2026-12-27); small imbalance of motor or prop shows up at the rotation frequency |
| **≈ 490 Hz (3× motor)** | the **blade-pass frequency**: a 3-blade prop passes the arm three times per turn. This is normally the biggest peak on 3-blade quads |
| below 20 Hz | real movement of the quad (the pilot's stick inputs), not noise; the filters must leave it alone, and they do |

#### Noise against throttle

![Gyro noise vs motor output](images/gyro-noise-vs-throttle.png)

*Raw gyro (roll + pitch) from both flights, binned by motor output. Darker = more noise.*

The noise bands move up with the motor speed, along the dashed harmonic lines. Noise that follows the motors is exactly what the **RPM filter** is built for: it reads each motor's speed over bidirectional DShot and places notch filters right on 1×, 2× and 3×. A frame resonance would instead stay at a fixed frequency (a horizontal band); there is none here.

#### The filter chain on this quad

Betaflight 4.5.1 defaults, read from the log header:

| Filter | Setting | Role |
|---|---|---|
| RPM filter | 3 harmonics, Q 500, min 100 Hz | removes motor noise at its exact frequency |
| Dynamic notch | 3 notches, 100–600 Hz, Q 300 | catches remaining peaks (frame, props) |
| Gyro lowpass 1 | dynamic 250–500 Hz | general smoothing |
| Gyro lowpass 2 | 500 Hz | general smoothing |
| D-term lowpass | dynamic 75–150 Hz, then 150 Hz | protects the D term, which amplifies noise |

More filtering means more delay. The flat blue curve shows there is room to **filter less** later (gyro filter slider above 1.0), which makes the quad feel more direct. Only do that in Acro, step by step, checking motor temperature after each pack.

#### Better logs for the next analysis

The logs were recorded at 2 kHz, so only noise up to 1 kHz is visible. For the next session:

```
set blackbox_sample_rate = 1/2
set debug_mode = GYRO_SCALED
save
```

That gives 4 kHz logging (up to 2 kHz visible) and stores the raw gyro on every axis. The 128 MB flash still holds well over an hour.

#### Next steps

| When | What |
|---|---|
| now | nothing; the build is clean |
| after every crash | compare a new hover log with this one: a new peak = bent prop, loose screw or damaged motor bell |
| when flying Acro | PID step response in Blackbox Explorer or PIDtoolbox, then try the filter slider at 1.2 |

<sub>[↑ contents](#contents) · [this chapter alone](25-noise-and-filters.md)</sub>

---

## Reference

<a id="27"></a>

### Manuals and datasheets

Links to the manuals of every part. The PDFs are **linked, not copied** into this repo: they are the manufacturers' copyrighted documents, and the links always point to the current version.

Prefer the manufacturer's own page; dealer copies (Rotorama, xcopter) are listed where the manufacturer has no direct PDF.

#### Velox 5in (self-built)

| Part | Manual / datasheet | Source |
|---|---|---|
| Flight controller T-Motor Velox F7 SE | [product page with specs and pinout](https://uav-en.tmotor.com/2024/ZZ_0313/1179.html) | T-Motor |
| ESC T-Motor Velox V70A 8S 4in1 | [specs (stack page)](https://pyrodrone.com/products/t-motor-velox-f7-se-f722-flight-controller-velox-v70a-se-4-8s-am32-4in1-esc-stack-30x30mm) | Pyrodrone (dealer) |
| Motors T-Motor F60 Pro IV 1950 KV | [specs](https://www.getfpv.com/motors/mini-quad-motors/t-motor-f60-pro-iv-motor.html) | GetFPV (dealer) |
| Frame Axisflying Manta 5 SE V2 DC | [user manual (EN, PDF)](https://www.rotorama.com/assets/docs/1ea80aa729a646c830b89bde0de2021d/54171-1/manual-en_6b1c88c854562.pdf) | Rotorama (manual of the same frame) |
| VTX TBS Unify Pro32 DP | [manual (PDF)](https://team-blacksheep.com/media/files/tbs-unify-pro32-manual.pdf) | Team BlackSheep |
| VTX control protocol | [SmartAudio specification (PDF)](https://www.team-blacksheep.com/media/files/tbs_smartaudio_rev09.pdf) | Team BlackSheep |
| GPS HGLRC M100-5883 | [instruction manual (wiring, Betaflight, INAV)](https://manuals.plus/ae/1005006160735318) | manuals.plus copy |
| Camera HGLRC L2 | [specs](https://www.rotorama.com/product/hglrc-hglrc-l2-micro) | Rotorama (dealer) |
| Receiver RadioMaster RP3 | [quick start guide (PDF)](https://xcopter.com/download/RP3_Quick_Start_Guide.pdf) | xcopter (dealer copy) |

#### Radio and ground station

| Part | Manual / datasheet | Source |
|---|---|---|
| RadioMaster Pocket | [user manual (PDF)](https://xcopter.com/download/Pocket_User_Manual.pdf), latest at [radiomasterrc.com](https://www.radiomasterrc.com) | xcopter / RadioMaster |
| EdgeTX (radio firmware) | [edgetx.org](https://edgetx.org) | EdgeTX |
| ExpressLRS (radio link) | [expresslrs.org](https://www.expresslrs.org) | ExpressLRS |
| Skydroid 5.8G OTG receiver | – (to add) | |

#### Argus 5in (self-built, Manta5 SE V2 DC parts)

| Part | Manual / datasheet | Source |
|---|---|---|
| Manta5 SE V2 DC parts and setup | [user manual (EN, PDF)](https://www.rotorama.com/assets/docs/1ea80aa729a646c830b89bde0de2021d/54171-1/manual-en_6b1c88c854562.pdf) | Rotorama |
| Review with component details | [Oscar Liang: Manta 5 SE V2](https://oscarliang.com/axisflying-manta-5-se-v2/) | review |

#### Software

| Software | Docs |
|---|---|
| Betaflight | [betaflight.com/docs](https://betaflight.com/docs/wiki), [2026.12 release notes](https://betaflight.com/docs/wiki/release/Betaflight-2026-12-Release-Notes) |
| Betaflight App | [app.betaflight.com](https://app.betaflight.com) |
| TBS Agent (VTX updates) | linked in the Unify Pro32 manual |

Missing links are marked "to add". If you have the official PDF link for one of them, open a [docs issue](https://github.com/subraumkontinuum/fpv-5inch-build/issues/new/choose).

<sub>[↑ contents](#contents) · [this chapter alone](27-manuals.md)</sub>


<a id="28"></a>

### Glossary

Short explanations of the FPV terms used in these docs.

| Term | Meaning |
|---|---|
| **5"** | propeller size in inches; a "5-inch" quad uses 5" props on a frame of about 220–240 mm |
| **1S** | one cell (3.7 V nominal, 4.2 V full, 4.35 V for LiHV); tiny whoops like the Meteor75 |
| **6S** | a LiPo pack with 6 cells in series (22.2 V nominal, 25.2 V full) |
| **Acro** | flight mode without self-levelling: the sticks set rotation speed; the quad stays tilted when you let go |
| **Airmode** | keeps the PID controller active at zero throttle; needed for Acro flips, causes hopping on landing for beginners |
| **Angle mode** | self-levelling mode: the sticks set the tilt angle; let go and the quad levels out |
| **AUX channel** | extra radio channel (AUX1 = channel 5 …) used for switches like arm and modes |
| **Arm / disarm** | switch the motors live / off; disarm is the emergency stop |
| **Bidirectional DShot** | the ESC reports motor RPM back to the FC; enables the RPM filter |
| **Binding** | pairing a receiver with a radio |
| **Blackbox** | flight data log on the FC (gyro, sticks, motors, voltage, current) |
| **BNF** | Bind-N-Fly: a ready-built quad without radio, bound to your own radio |
| **BT2.0** | small 1S battery plug from BETAFPV (whoops); the E625 charger also takes PH2.0 |
| **CLI** | Betaflight's command line; `diff all` prints every changed setting as a backup |
| **CRSF** | the serial protocol between ELRS/Crossfire receivers and the FC |
| **DFU** | the STM32 bootloader mode used to flash firmware |
| **DShot** | digital protocol between FC and ESC (DShot300, DShot600) |
| **DVR** | video recorder in the goggles or ground receiver |
| **ELRS (ExpressLRS)** | open-source long-range radio link, here on 2.4 GHz |
| **EdgeTX** | open-source firmware of the RadioMaster radio |
| **ESC** | electronic speed controller; drives the motors ("4in1" = four in one board) |
| **Failsafe** | what the quad does when the radio link is lost (here: GPS Rescue) |
| **FC** | flight controller; the board running Betaflight |
| **GV / flight mode (EdgeTX)** | global variables and radio-side profiles; GV1/GV2 hold the taming dial's throttle scale and stick travel |
| **GPS Rescue** | Betaflight function that flies the quad back to the start point |
| **KV** | motor speed constant: RPM per volt without load; higher KV = more aggressive |
| **LBT / FCC** | regulatory variants of ELRS firmware (EU / US); radio and receiver must match |
| **LiHV** | high-voltage LiPo, charged to 4.35 V per cell instead of 4.20 V; charge only in LiHV mode (Meteor75 packs) |
| **LiPo** | lithium-polymer battery; never discharge below about 3.3 V per cell |
| **OSD** | on-screen display: voltage, satellites and warnings overlaid on the video |
| **PID** | the control loop that keeps the quad where the sticks say |
| **Position Hold / Altitude Hold** | Betaflight modes (2025.12+) that hold position and height with GPS and baro |
| **Props in / props out** | direction the front props turn; the Velox flies props out |
| **Rates** | how fast the quad rotates for a given stick deflection (centre rate, max rate) |
| **SmartAudio** | TBS protocol to set VTX channel and power from the FC |
| **Spotter** | a second person watching the quad; required when flying with goggles |
| **Tiny whoop** | small quad with props inside ducts, 65–75 mm class, flown on 1S; safe indoors (the Meteor75 Pro II) |
| **Turtle mode** | flips a crashed quad back over by spinning two motors backwards |
| **UART** | serial port on the FC (R/T pads), one device per UART |
| **UVC** | USB Video Class; the Skydroid receiver shows up as a normal webcam |
| **VTX** | video transmitter (5.8 GHz analog here, max 25 mW in Germany) |
| **`thr_mid` / `thr_expo`** | throttle curve centre and expo; centred on the hover point |

<sub>[↑ contents](#contents) · [this chapter alone](28-glossary.md)</sub>


<a id="29"></a>

### Hangar: all aircraft and gear

Everything in the inventory, what works with what, and which doc covers it.

![Hangar: the aircraft at a glance](images/hangar-comparison.png)

*Picture without the Meteor75 Pro II, which joined on 2026-12-28.*

[![Line map of the whole project](images/system-map.png)](#35)

*How the gear connects: [the whole loop](#35), details in [signal flow](#23).*

#### Comparison

All aircraft side by side. **Measured** values are marked; the rest are manufacturer or review figures. The table is written from [`data/hangar.yml`](../data/hangar.yml) (`python site-tools/hangar_tables.py`); change numbers there, and the README table follows.

<!-- hangar:compare -->
| | **Velox 5in** | **Argus 5in** | **Meteor75 Pro II** | **DJI Mini 3 Pro** |
|---|---|---|---|---|
| **Basics** | | | | |
| Type | 5" FPV freestyle, self-built | 5" FPV freestyle, self-built | 1S tiny whoop, BNF | camera drone |
| Size (motor to motor, diagonal) | 226 mm | 226 mm (same frame) | 80 mm | 247 mm |
| Props | Gemfan 51466, 5.1" 3-blade | HQProp R29, 5.1" 3-blade | Gemfan 1811, 45 mm 3-blade, **in ducts** | DJI folding props |
| Motors | T-Motor F60 Pro IV 2207.5, 1950 KV | Axisflying AE2505, 1750 KV | BETAFPV 1102 (2026), 21000 KV | DJI |
| Cost | ≈ 410 € without batteries | ≈ 370 € without batteries | 129.99 € | – |
| **Weight and power** | | | | |
| Weight without battery | **470 g** (measured) | 448 g (spec) | 28 g | – |
| Take-off weight | **676 g** (measured) | ≈ 654 g (with the same 206 g pack) | ≈ 45 g (680 mAh pack, estimate) | < 249 g |
| Battery | 6S 1300 mAh LiPo, 22.2 V, XT60 | 6S 1300 mAh LiPo, 22.2 V, XT60 | 1S 680 mAh LiHV, 3.8 V, BT2.0 | DJI Intelligent Flight Battery |
| Pack energy | 28.9 Wh | 28.9 Wh | 2.58 Wh | – |
| Battery share of take-off weight | **30 %** | ≈ 31 % | – | – |
| ESC | 70 A per motor | 60 A (70 A peak) | 12 A (18 A peak) | – |
| Thrust-to-weight | ≈ 10–11 : 1 | – | 6.3 : 1 (with 580 mAh) | – |
| Hover | **≈ 18 % throttle, 5.2 A, 117 W** (measured), ≈ 173 W per kg | – | – | – |
| **Flying** | | | | |
| Top speed | ≈ 150 km/h (≈ 120 km/h with 3.6" props) | ≈ 140–150 km/h | ≈ 85 km/h | 57 km/h (S mode, 16 m/s) |
| Energy at top speed (½ m v²) | ≈ 590 J | ≈ 530 J | ≈ 13 J | ≈ 32 J |
| Flight time | **8.5 min hover used 734 mAh** (measured); ≈ 12 min pure hover, ≈ 4 min freestyle (calculated) | 5–10 min | 6 min hard, up to 11:30 calm | ≈ 30 min hover |
| Self-levelling / hold | Angle mode | Angle mode, position + altitude hold (planned) | Angle or Acro (SB) | GPS hold, obstacle sensing |
| GPS / return home | GPS + compass, GPS Rescue | GPS, GPS Rescue (planned) | none | GPS, return to home |
| Where | open field, A3 | open field, A3 | indoors, garden | almost anywhere (C0) |
| **Electronics** | | | | |
| Flight controller | Velox F7 SE (F722), 128 MB blackbox | Argus ECO F722, 16 MB blackbox | Matrix 1S 5IN1 II (G473), 16 MB blackbox | DJI |
| Camera | HGLRC L2, analog | 1200 TVL, analog | Air Camera 16:9, 173°, analog | gimbal camera, 4K |
| Video link | analog 5.8 GHz, 25 mW → Skydroid | analog 5.8 GHz, 25 mW → Skydroid | analog 5.8 GHz, 25 mW → Skydroid | DJI O3 digital, 1080p live, ≈ 120 ms |
| Control | Pocket, ELRS 2.4 GHz (RP3) | Pocket, ELRS 2.4 GHz (RP3) | Pocket, ELRS 2.4 GHz (onboard) | DJI RC / RC Motion 2 |
| Lost-model help | JHE42B finder buzzer (to fit), GPS position in the OSD and radio | GPS position | motor beeps | DJI Fly app, last position |
| **Status** | flying | parts arriving | first flights done | flying |
| Docs | [parts](#03), [flight math](#24) | [parts](#09) | [Meteor75 Pro II](#33) | DJI |
<!-- /hangar:compare -->

*Energy at top speed* is what hits whatever the quad hits: the 5" quads carry about 20 times the Mini's and about 45 times the whoop's. That is why the 5" quads only fly in A3, far from people, and why the whoop is the one for indoors.

Sources: Velox measured on 2026-12-27, energy computed from take-off weight and top speed ([log](#32), [flight math](#24)); Argus from its [parts page](#09); Meteor from its [page](#33); DJI from the [Mini 3 Pro specs](https://www.dji.com/support/product/mini-3-pro).

#### Aircraft

| Aircraft | Type | Control | Video | Status | Docs |
|---|---|---|---|---|---|
| **Velox 5in** | self-built 5" 6S FPV with GPS, 676 g | RadioMaster Pocket (ELRS) | analog 5.8 GHz → Skydroid | flying, tamed (dial fully left) | this repo |
| **Argus 5in** | self-built 5" 6S FPV with GPS (Manta5 SE V2 DC parts), 448 g dry | RadioMaster Pocket (ELRS) | analog 5.8 GHz → Skydroid | parts arriving soon | [Argus docs 09–14](#09) |
| **Meteor75 Pro II** | BETAFPV 1S brushless whoop (BNF, analog, ELRS), 28 g dry, 75 mm class | RadioMaster Pocket (ELRS), model `Meteor75` | analog 5.8 GHz, 25 mW → Skydroid | set up and first flights 2026-12-29 | [Meteor75 Pro II](#33) |
| **DJI Mini 3 Pro** | camera drone, under 250 g class (C0), camo skin | DJI RC (with screen) or DJI RC Motion 2 | DJI O3 digital → DJI RC / DJI Goggles 2 | flying | DJI |

#### Controllers

| Controller | For | Note |
|---|---|---|
| RadioMaster Pocket (ELRS 2.4 GHz, LBT) | Velox, Argus, Meteor75, PC/Quest simulators | [setup guide](#15), one model per quad |
| DJI RC (screen) | DJI Mini 3 Pro | normal camera flying, all intelligent modes |
| DJI RC Motion 2 | DJI Mini 3 Pro with DJI Goggles 2 | motion control; the only controller that works when the Mini flies with the goggles |

#### Goggles and screens

| Device | Shows | Note |
|---|---|---|
| DJI Goggles 2 | DJI digital video only (Mini 3 Pro) | **cannot receive analog**; no hack known for Goggles 2 |
| Meta Quest 2 | analog FPV via Skydroid + HDMI Link app | [mixed reality](#18), tested |
| Phone / laptop | analog FPV via Skydroid (UVC) | [video](#17), [object detection](#40) |

#### Ground station, power, workshop

| Item | Note |
|---|---|
| Skydroid 5.8G OTG receiver (UVC) | analog receiver for phone, PC, Quest |
| CNHL Black 1300 mAh 6S packs (XT60) | Velox and Argus; 206 g measured; ≈ 12 min pure hover, ≈ 734 mAh after 8.5 min hover |
| LAVA II 1S 680 mAh LiHV 95C (BT2.0), 4 pcs | Meteor75; 2.58 Wh each, charge to 4.35 V |
| ISDT E625 6-port 1S charger (BT2.0 + PH2.0) | Meteor packs: **LiHV**, 0.7 A, storage 3.85 V; power from a 65 W USB-C PD charger or a 6S pack on XT60 ([charging](#33-battery-and-charging)); shows no charged mAh here |
| ISDT 608PD charger | CHARGE, LiPo, 6S, 4.20 V per cell, 1.0–1.3 A (1.3 A = 1C), always with the balance lead; STORAGE (3.85 V per cell) when the pack rests for days; note the recharged mAh, they calibrate the current sensor |
| Vifly ShortSafer V2 (smoke stopper, XT30/XT60) | first power-up after soldering |
| Hard case for the DJI set | Mini 3 Pro, DJI RC, Goggles 2, RC Motion 2 |
| Anycubic i3 Mega S (3D printer) | printed parts, e.g. the receiver mount for the Quest |

#### Spare parts on the shelf

What is left over from the first build (photos 2026-12-28):

| Part | From | Use later |
|---|---|---|
| JHEMCU JHE42B finder buzzer (own battery, 110 dB, LED) | Amazon, 2026-09-30, ≈ 10 € | **to fit on the Velox** ([how](#04-buzzer-jhe42b-finder-lost-model-beeper)) |
| Buzzer with black 3D-printed bracket | Manta 5 SE V2 DC kit | spare plain buzzer; the JHE42B finder is the one to fit ([how](#04-buzzer-jhe42b-finder-lost-model-beeper)) |
| Purple TPU parts (Axisflying bag): camera side plates and tails for the DJI versions, antenna and GoPro mounts | Manta kit | spares for crashes; GoPro mount if a camera goes on top |
| SMA-female (panel mount) to MMCX pigtail, ≈ 8 cm | bag of the TBS Airscrew RHCP MMCX | lets an SMA antenna sit in the rear of the frame instead of the MMCX antenna on the VTX |
| 2 anti-slip silicone battery straps | Manta kit | spare straps (the build uses Ethix) |
| Gemfan 51466-3 props | 6 packs ordered | **4 packs left** (2026-12-28) |
| Gemfan 45 mm 3-blade props, 1.5 mm hole, 16 pcs | for the Meteor75 | 1.5" pitch (first Meteor75 Pro); softer spares. Main spares for the Pro II: Gemfan **1811** ([why](#33-inventory)) |
| Screws and nuts left from the kit | Manta kit | spares; M5 flange nut and M5 × 20 for repairs |
| ImmersionRC 5.8 GHz 600 mW A/V transmitter, with SMA whip antenna and cable | older stock | **not for flying in the EU**: 600 mW is far above the 25 mW allowed for 5.8 GHz ([regulations](#02)). Pins: GND, BATT, AUDR, AUDL, VID, GND, 5V out; the two audio inputs make it the only part here that could send sound. Better not switch it on at all: with an antenna it transmits the full 600 mW, and without one (or a dummy load) the output stage can burn out |

#### What works with what

| | Velox / Argus (analog, ELRS) | DJI Mini 3 Pro (DJI O3) |
|---|---|---|
| RadioMaster Pocket | ✅ | ❌ |
| DJI RC | ❌ | ✅ |
| DJI RC Motion 2 | ❌ | ✅ only together with the Goggles 2 |
| DJI Goggles 2 | ❌ (no analog) | ✅ with RC Motion 2 |
| Skydroid → Quest / phone / PC | ✅ | ❌ |

**Rules for the DJI set with goggles:** update drone, goggles and RC Motion 2 to the latest firmware before linking; intelligent modes (QuickShots, MasterShots, panorama) only with the DJI RC. Flying with goggles always needs a spotter who keeps the drone in sight ([regulations](#02)).

<sub>[↑ contents](#contents) · [this chapter alone](29-hangar.md)</sub>
