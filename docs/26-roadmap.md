# Plan and open items

What comes next, in a sensible order, with everything that is open below. Nothing here blocks flying the Velox or the Meteor75.

## What blocks what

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

## Next sessions

| | Session | Where | Time | Done when |
|---|---|---|---|---|
| **1** | **Next:** copy the new radio models and `mnvr.lua` onto the Pocket, hear every [flight mode callout](15-radio.md#flight-mode-callouts), props off. Then the [radio test](34-ai-pilot.md#the-radio-test), battery out | desk | 20 min | "angle mode", "acro mode", "angle mode, auto", and the mode again after "armed"; eight green lines |
| 2 | [Meteor75: drift and sensors](#1-meteor75-drift-and-sensors), before it the [new settings](33-meteor75-pro-ii.md#acro-the-new-settings) | room | 1 h | it wanders in changing directions with free sticks |
| 3 | [Ride along](34-ai-pilot.md#ride-along) through one cardboard frame, recorded | room | 1 h | "Good ride", and the file to look at |
| 4 | [Liftoff with the gate memory](#3-liftoff): *Fly through gates*, gate size 4 m | PC | 15 min | 5 runs per track, at least 95 % of the gates |
| 5 | [Homelab training](#4-homelab-training) with the Liftoff quad | PC, runs overnight | 1 h | no touch on all courses, then 95 % of the gates in Liftoff |
| 6 | AI on the Meteor75, indoors | room | 1 h | three passes through one gate, every takeover clean |
| 7 | [Velox field day](#6-velox) | field, calm day | half a day | GPS Rescue worked, first tuning report |
| later | [Argus](#7-argus-5in) · [the real cube](#5-the-cube) · [LLM](#8-later-and-ideas) | | | |
| any time | [Button Quest](18-mixed-reality-quest.md#the-button-quest) with the real headset: simulator first | room | 15 min | the big screen stands in the room, the delay is noted |

## 1. Meteor75: drift and sensors

- [ ] Fly one pack with the new [start routine](33-meteor75-pro-ii.md#every-flight) (warm up, gyro zeroed at arming, trim 8 / −20), read the blackbox ([why](36-meteor75-flight-log-2026-12-29.md#why-it-drifts))
- [ ] Check the prop and shaft of the front left motor
- [ ] `ibata_scale = 490`: check against that log, then capacity 680 and used mAh in the OSD
- [ ] Voltage and link quality live on the page with the quad powered
- [ ] Video sometimes noisy: VTX to **B7 = 5847 MHz**, the channel the Skydroid shows (R6 is 4 MHz off), still 25 mW; then antennas and receiver position
- [ ] Order Gemfan 1811 spares
- [ ] Copy the new radio models and `mnvr.lua`, hear every flight mode once ([callouts](15-radio.md#flight-mode-callouts))
- [x] Acro with its own rates, in the settings and in the simulator's room (2027-01-02)
- [ ] [Write the new settings](33-meteor75-pro-ii.md#acro-the-new-settings) and check with props off that the rate profile follows SB
- [ ] First Acro: [simulator](41-simulator.md#acro-with-the-whoop), then outdoors over grass; then look at the log whether the tune needs feedforward
- [ ] **Update tab, first time for real:** radio on USB Storage, choose the card, Flash; battery in and listen: "telemetry okay" and the voltage
- [ ] Update tab with the Meteor75 on USB, props off: *Check the quad*, look at the differences before writing
- [ ] Manoeuvres on the whoop: one from the radio, one from the page

## 2. AI on the Meteor75

Rules first: at most 30 %, throttle stays with the pilot, any stick takes over ([safety net](44-safety-net.md)).

- [x] Three gaps in the safety net closed: foreign web pages, networks on a real quad, people in the box (2027-01-02, [what it is](44-safety-net.md))
- [ ] **Does the detection see people in the whoop's own picture?** Somebody stands 2, 5 and 10 m in front of the whoop on the table, props off, draw a box around them with *Steer for real* on: it has to stop each time. Until then only toy cars, and nobody in the room
- [ ] **[Radio test](34-ai-pilot.md#the-radio-test)** with the real Pocket, battery out; then the **Camera test** with the Skydroid picture, props off, SA up
- [x] **Hold position** from the camera picture, in the simulator (2026-12-30): at most 39 cm away in 60 s with a light draught
- [ ] Hold position, test 1: only watching with the Skydroid picture, arrow right 10 times out of 10 ([three tests](34-ai-pilot.md#three-tests-before-the-first-real-flight)); a flight clip of 30 s in front of a shelf helps
- [ ] Hold position, test 2: props off. Before test 3 arm ten times without props and look in the blackbox whether all four motors start: on another [Meteor75 Pro II](https://github.com/premshyam/vision-autopilot) one was slow in every fourth arming. Test 3: five times 20 s, counted only when the motors turn as in a normal hover
- [x] **Place from the picture, not from the simulator:** a filter that flies the sent sticks ahead and corrects itself at the edges of the gates (2026-12-31, [numbers](43-ai-technology.md#own-place-from-the-picture))
- [ ] **First real gate for it:** a flat frame of cardboard or foam in one strong colour, 70 cm outside, 53 cm opening. Fly through it by hand with [Ride along](34-ai-pilot.md#ride-along), **Record this ride**, and look at the file together. Only then steering
- [x] The lens of the real camera bends lines: the filter finds out by itself how much (2027-01-01, [numbers](43-ai-technology.md#a-lens-that-bends-lines))
- [x] For that the page needed: the filter in watching mode with the Pocket's sticks, and a recorder (2027-01-02, [numbers](43-ai-technology.md#riding-along))
- [x] Sticks bent like Betaflight does, checked in the real logs: 30 % stick is 4° of tilt, not 10° ([what a stick does](43-ai-technology.md#what-a-stick-does))
- [x] The check for people sees them in noisy and dark pictures too, or says that it cannot ([numbers](44-safety-net.md#how-well-it-sees-people))
- [ ] Option: a flow sensor of 1.5 g, so that Betaflight 2026.12 holds the position by itself ([why](43-ai-technology.md#what-limits-it-now)). First check with the real board: serial port, weight, firmware
- [x] Memory for the gates: distance from their known size, place kept when they leave the picture (2026-12-30, [numbers](43-ai-technology.md#gate-memory)). For the whoop it needs the next point
- [ ] Dry run with the real picture: gate or pink corners found, *pilot agrees* while flying by hand
- [ ] Build one gate: tubes or a hula hoop with pink corners (tape or 3D-printed). Better right away in the size of [RaceGOW](https://racegow.kwayzu.com/): pipes 61 to 71 cm from centre to centre. 20 of them make every track of the season
- [x] RaceGOW tracks 1, 2 and 7 in the simulator, to fly by hand and with a line pilot that knows the track; other tracks as a file (2026-12-31, [how](41-simulator.md#racegow-tracks))
- [ ] RaceGOW by camera only: train a network with the line pilot as its teacher, like the cube (homelab, `ai/cubesim.py` as the pattern)
- [ ] Tracks 3 to 6: export them from the [track visualizer](https://racegow.geddyv.lt/) or TinyLaps and open them in the simulator
- [ ] Indoors at 15 %, one gate, slow; then 30 %, then two gates

## 3. Liftoff

Set up since 2026-12-28 (`Setup Liftoff AI.bat`; tests 1 and 3 passed). [All tests](42-liftoff.md#tests-in-this-order).

- [x] Ready-made tracks load in the game, gates are orange (2026-12-29)
- [x] First AI flight: takes the gates, not cleanly yet ([notes](42-liftoff.md#when-something-does-not-work))
- [ ] **The network flies Liftoff cleanly**, in stages with a number each ([plan](42-liftoff.md#until-it-flies-cleanly)):
  - [x] 0 late sticks are what the network cannot take (measured in the simulator): a network that can, delay and gates measured in Liftoff, flight clip (2026-12-30)
  - [ ] 1 in the game: VSync off, 1080p window, 5 runs per track, at least 95 % of the gates, no crash
  - [ ] only if 1 misses: 2 measure with `Record Liftoff.bat`, 3 twin and one night of training, 4 a teacher in the game
- [ ] Test 2 seeing (steering off), 4 steering at 15 %, 5 all sticks at 30 %
- [ ] Manoeuvres with the fixed models, one started from the page; **Auto-tune from flight** for the flight line
- [x] Gate eye: a network that finds gates of any colour, trained on drawn pictures; the page saves pictures of the game that label themselves (2026-12-30, [how](43-ai-technology.md#the-gate-eye))
- [ ] Gate eye with real pictures: fly 5 minutes on *ai-oval* and *ai-slalom* with **save pictures for training** on, then label and train. After that a track with the game's own gates
- [ ] Liftoff: Micro Drones: does it send the same telemetry?

## 4. Homelab training

- [ ] CT `whoop-ai` with the GPU, `./homelab.sh` ([how](43-ai-technology.md#training-on-the-homelab)); the same with `--mode acro` (today 28.7 s on the oval) and `--world cube`
- [ ] Race the result against the practised AI in the page, then test 6 in Liftoff
- [x] Thrust, motor lag and battery sag from the logs of the real quads ([flight model](43-ai-technology.md#the-flight-model), 2026-12-30)
- [ ] Wind, propwash and video noise in the training before a network flies for real
- [ ] The network sees the next two gates, the nearer one marked in the mask

## 5. The cube

- [ ] Ask Saqoosha for his route and lap time, enter it as **to beat**
- [ ] [Build it](41-simulator.md#building-the-real-cube), fly it by hand, match the simulator, train again
- [ ] Know from picture and gyro which side was passed (the simulator tells it now)

## 6. Velox

**Bench**

- [ ] VTX to 25 mW with its button; SmartAudio wire onto T2 ([steps](07-velox-troubleshooting.md#fixing-smartaudio-vtx-control-from-the-fc))
- [ ] JHE42B finder buzzer ([wiring](04-velox-wiring.md#buzzer-jhe42b-finder-lost-model-beeper)); RP3 antennas at 90°, away from the carbon
- [ ] OSD layout v2 ([`osd-layout.txt`](../config/shared/osd-layout.txt)) with post-flight statistics; Galileo on, compass calibrated
- [ ] Check the Skydroid antenna: RHCP like the VTX

**Field**

- [ ] Two hover packs down to "Battery low", battery 1 cm further back: motor balance, `Capa` against the charger (`ibata_scale = 94`)
- [ ] GPS Rescue at 20–30 m (`gps_rescue_throttle_hover = 1190`), then `gps_rescue_allow_arming_without_fix = OFF`
- [ ] Ground station open (**Save area offline** at home first): flight line bends the right way, Voice, limits circle, home arrow; replay at home
- [ ] STEP and DOUBLET, first [tuning report](31-scripted-manoeuvres.md#tuning-report-from-the-blackbox), the same log in [Setpoint](https://github.com/ayougo-bit/setpoint) to compare; adjust `YAW90`
- [ ] Full-throttle punch with the blackbox on: real top speed and thrust

**Later:** dial further right step by step ([plan](06-velox-taming-the-beast.md#letting-the-beast-out-again-step-by-step)), [Betaflight 2026.12](21-firmware-update.md), gyro filter slider 1.2 in Acro, 10 g less wire, photos and a flight video.

## 7. Argus 5in

- [ ] [Build](09-argus-parts.md#build); ask LBA or DMFV whether it counts as privately built (A3)
- [ ] [Betaflight 2026.12](11-argus-betaflight.md), VTX 25 mW, RHCP antenna, bind, shared base configuration, check the radio model
- [ ] First hover, [3-minute hover test](12-argus-first-flight.md) like the Velox, compare the logs
- [ ] [Hold button SE](12-argus-first-flight.md#hold-button-test): `ap_hover_throttle` from the test, [`hold-modes.txt`](../config/argus-5in/hold-modes.txt), GV3 = 1

## 8. Later and ideas

- [ ] LLM: Hermes Agent with Strata on the [MCP server](34-ai-pilot.md#an-llm-on-top), test 7
- [ ] AI stage 4: own ELRS module on the PC with the Pocket as safety switch; the [gate eye](43-ai-technology.md#the-gate-eye) instead of colour
- [ ] Quest 2: latency, range, first hover with a spotter ([phases](18-mixed-reality-quest.md#test-plan-step-by-step)); receiver mount for the head strap; simulator in the headset
- [ ] First [stream from the Mini 3 Pro](40-object-detection.md#the-camera-of-a-dji-drone) to the page, delay measured; VisDrone on the graphics card, looks a second noted
- [ ] Detection: click an object, the [AI](34-ai-pilot.md) follows it; GPS position per detection
- [ ] Second 5.8 GHz receiver: object detection on the laptop while flying with the Quest
- [ ] AI that learns from your own laps in the page, to race against (idea from [EasyPilot](https://github.com/2526-4ahitm-itp/2526-4ahitm-easypilot))
- [ ] Page: compare two sessions side by side; map of a blackbox GPS track, coloured by height or speed
- [ ] GitHub release with the three ZIPs

## Done

| When | What |
|---|---|
| 2026-11-29 | Velox: motors, ESC, flight controller and camera soldered |
| 2026-12-22 | Velox wired and set up |
| 2026-12-24 | First flights far too wild, tamed the same day. Published as this repo |
| 2026-12-26 | One radio concept for all quads, flight math, weights; Skydroid picture in the Quest 2; [object detection](40-object-detection.md) |
| 2026-12-27 | Velox [hover test](32-velox-flight-log-2026-12-27.md), current sensor calibrated, base configuration and backup; radio models with dial, callouts and battery warnings; ground station with blackbox, config check, battery log; docs website |
| 2026-12-28 | Flight line, HUD, sessions, replay; Liftoff with the vJoy bridge; AI stages 1, 2, 3, 5 and 6 built; tests on every push |
| 2026-12-29 | Gate flying rebuilt, built-in simulator, practising AI, own networks for Angle, Acro and the cube |
| 2026-12-29 | Meteor75 set up and [flown](36-meteor75-flight-log-2026-12-29.md); Pocket connected to the page ([driver fix](30-ground-station.md#windows-driver-for-the-pocket)), sticks live; video delay measured: 59 ms |
| 2026-12-30 | Network for late sticks, [gate memory](43-ai-technology.md#gate-memory), gate eye, flight model from the real logs, hold position in the simulator |
| 2026-12-31 | [RaceGOW tracks](41-simulator.md#racegow-tracks), live gyro, [Update tab](30-ground-station.md#update-radio-and-quads-from-the-browser), [DJI camera, object detection, video analysis](40-object-detection.md), all flights in one list, seventeen projects compared; the AI flies [without a position](43-ai-technology.md#own-place-from-the-picture) |

---

<sub>← [AI drones compared](39-projects-compared.md) · [Overview](../README.md#how-this-repo-is-organised) · [Tools and materials](01-tools-and-materials.md) →</sub>
