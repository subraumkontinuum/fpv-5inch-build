# Safety net

Every lock of this project in one place: what it does, where it sits, which test tries to get past it, and what it does **not** catch. One rule stands above all of them: **the pilot can take over at any moment.** No lock here replaces the hand on the stick.

**Nothing on this page has been tried in the air with the AI yet.** The tests run on stand-ins for the radio, the quad and the camera.

## The locks

### When a person flies

| Lock | Where | Checked by |
|---|---|---|
| Only switch **SA** arms. The script, the page and the LLM have no command for it | radio | nothing to switch off: it does not exist |
| **Angle mode** is always on (Meteor75: Acro only in the middle of SB); flight mode, arming and every switch are spoken | radio, Betaflight | [`edgetx_models_test.py`](../site-tools/edgetx_models_test.py) |
| **Taming dial** S1 limits the throttle | radio | by hand in the Receiver tab, [after every change](16-tuning-betaflight-vs-radio.md) |
| **Failsafe:** link lost → 5" quads GPS Rescue, Meteor75 motors off after 1 s | Betaflight | by hand, [before flying](19-preflight-checklist.md) |
| **"no telemetry"** = the battery warning cannot work, do not take off. "battery low" at 3.6 V, "please land" at 3.5 V per cell, "crash alarm", "signal low" | radio | [`mnvr_test.lua`](../site-tools/mnvr_test.lua), heard on the Meteor75 |

### When the AI or a manoeuvre steers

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
| **It does not follow people.** Before and while it follows an object or a marker, the [object detection](40-object-detection.md) looks whether a person is in or at the box. Yes: it stops, the object has to be marked again | page, Python | [`safety_test.py`](../site-tools/safety_test.py) |

| **No gate flying with people:** somebody in the picture, at least 12 % as tall as it → it stops, **Start** again when nobody is there | page, Python | the same |
| **No check, no steering:** no fresh answer for 2.5 s, too dark, too noisy, no detection model | page, Python | the same |

### Who may give commands

A program on your PC is not private just because it runs on your PC: every web page that is open in the browser can send requests to `localhost`. Until 2027-01-02 the ground station accepted them, a foreign page could have set the target and, with SB down, started a manoeuvre. Now ([`access.py`](../tools/access.py), tried by [`safety_test.py`](../site-tools/safety_test.py)):

| Who | May |
|---|---|
| The page of the ground station, on this PC | everything |
| Another program on this PC ([MCP server](34-ai-pilot.md#an-llm-on-top), script) | read, choose the target, start and stop manoeuvres. **Not steer** |
| Another device in the Wi-Fi | nothing. With `--bind 0.0.0.0` **and the key**: the same as a program on this PC |
| Another web page, even with the key | nothing |
| Any device in the Wi-Fi, [DJI stream](40-object-detection.md#the-camera-of-a-dji-drone) | send a picture. Watching it works on this PC only |
| Any device in the Wi-Fi, [picture on the Quest](18-mixed-reality-quest.md#the-button-quest) | with the code in the address: watch the picture, nothing else. Runs only after the button was pressed ([`headset_test.py`](../site-tools/headset_test.py)) |

An LLM can press Start. *Steer for real* and SB stay yours; while both are on, its next order acts at once.

### When settings change

| Lock | Where | Checked by |
|---|---|---|
| **Update tab:** backup first, files checked before the first one is written, compared afterwards, one click back; a refused setting saves nothing. *Full power* is ticked by itself only when every line of it is already on the quad (until 2027-01-02 also on a factory-new 5" quad) | page | [`update_test.py`](../site-tools/update_test.py) |
| **No firmware** is flashed from the browser, the gyro display never sends a setting | page | |
| Logs without GPS positions, no raw logs, no address or serial number in this repo | repo | |

## What it does not catch

- **People the camera does not see:** beside the quad, behind it, coming around the corner.
- **People the detection does not see.** In sharp pictures it misses 1 or 2 of 100, in noisy ones more ([table](#how-well-it-sees-people)); far away, from above and half hidden more still. Not tried with the whoop's own camera. People inside a car are never seen: **follow toy cars, not traffic.**
- **Following an object** looks at the box, not at the way there. **Hold position** looks for nobody: it stays where it is.
- **30 % is not harmless.** On the Meteor75 it is about 4° of tilt ([measured](43-ai-technology.md#what-a-stick-does)); after two seconds that is more than 1 m/s.
- **The key is sent without encryption.** Fine in your own Wi-Fi, never on a public one and never through the internet. Whoever has it can read the position of the quad.
- **A foreign picture.** While the DJI stream is on, another device in the Wi-Fi could send its own picture instead. The newest sender wins; the page shows its address.
- **A program with a shell on this PC** can pretend to be the page. Let an LLM agent run on another machine or in a container.

### How well it sees people

The first version would have missed most people in a noisy analog picture and said "nobody there". Measured on 128 labelled photos ([COCO](https://github.com/ultralytics/assets/releases), 153 people at least 12 % as tall as the picture), made soft, noisy and moving like the picture of a whoop:

| Picture | First version | **Now** |
|---|---|---|
| soft, no noise | 98 of 100 | **98 of 100** |
| light noise | 64 | **92** |
| strong noise | 17 | **88** |
| dark, light noise | 0 to 3 | **77**; darker than that it refuses |

It now looks at two pictures each time: four in a row laid over each other, which takes the noise away, and the newest one, softened, for when things move. And it measures noise and light itself: too much or too little of it, and it says so instead of "nobody". The price: in 5 to 7 of 67 pictures without people it sees one. A coat on a hook can stop it. For gate flying, where it looks at the whole picture, it has to be a little surer: 97, 88, 86 and 73 of 100.

The network has learned from photos like these, so expect a little less in your room. That is why the test with [somebody in front of the whoop](26-roadmap.md#2-ai-on-the-meteor75) comes first.

## What only the pilot can do

1. Props off for everything on the bench, the battery out for the [radio test](34-ai-pilot.md#the-radio-test). The [three tests](34-ai-pilot.md#three-tests-before-the-first-real-flight) before the AI steers for the first time.
2. Look around: nobody in the way, height and room, the quad in sight.
3. Hand on SB as long as the AI steers. In doubt SB up, then SA.
4. Keep to the [rules](02-regulations.md): VTX at 25 mW, 5" quads far from people.

## Left out on purpose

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
| More than 25 mW of video power | the [limit here](02-regulations.md); better antennas help more |
| Publishing places of flights | shows where somebody lives |

## When it refuses

| It says | Do |
|---|---|
| *looking whether a person is in the box* | wait, the first time it loads the model (10 MB) |
| *no check for people: …* | the reason stands behind it: no internet, no model file, or a model that does not know people. Choose **COCO** under [detection](40-object-detection.md#detection-in-the-live-picture) |
| *too dark*, *the picture is too noisy* | more light; fly closer, other channel or antenna. It does not steer blind |
| *first the radio test, it takes a minute* | press **Test**, battery out of the quad ([what it does](34-ai-pilot.md#the-radio-test)) |
| *stopped: somebody is in the picture* | leave the picture, **Start** again. Nobody there? Something looks like a person: move it, or turn the quad |
| *the check for people takes too long* | Chrome with the graphics card; close other programs |
| *stopped: a person is in the box* | mark the object again when nobody is near it, draw the box tighter |
| *trained networks steer in simulators only* | choose **Fly through gates** |
| *refused: asked for "…", but this is localhost* | open `http://localhost:8080` |
| *key needed* | it stands in the window of the ground station ([how to use it](34-ai-pilot.md#an-llm-on-top)) |

---

<sub>← [AI control: let the page fly](34-ai-pilot.md) · [Overview](../README.md#how-this-repo-is-organised) · [How the AI sees, remembers and learns](43-ai-technology.md) →</sub>
