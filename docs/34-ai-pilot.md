# AI control: from copilot to a whoop that races by itself

**AI control** here means the AI steers the quad itself: roll, pitch and yaw, added to the pilot's sticks, in the Liftoff simulator (virtual joystick) or on the real quad (through the radio). Three kinds of AI can steer: the copilot (colour, gate, object), a learned network, and, through commands, an LLM agent.

Goal: the Meteor75 flies laps through gates on its own, the pilot can take over at any moment. The model for it is **tAInyPilot**: an AI whoop that races a human through a cube gate with pink corners. Its network sees only a **64 × 48 gate mask** and the number of the next gate, nothing else (no position, speed, attitude or gyro), was trained by reinforcement learning in its own simulator, and reacts within a few milliseconds.

| Stage | What | Status |
|---|---|---|
| 1 | **Copilot, dry run:** colour marker, gate corners or a marked object (an RC car) followed in the FPV video, steering shown | done ([ground station](30-ground-station.md#ai-control)) |
| 2 | **Liftoff:** the copilot steers for real, through a virtual joystick | running on Windows (bridge, telemetry, picture); gate flying rebuilt 2026-12-29 and flown in the bench, in Liftoff next ([test plan](#test-plan-in-a-simulator)) |
| 3 | **Real quad:** steering through the Pocket: `A` lines to `mnvr.lua`, added through the same L15 gate as the manoeuvres, ≈ 15 Hz | built and tested in the Lua harness; flying needs the COM port fixed |
| 4 | Faster link: own ELRS TX module on the PC, Pocket as safety switch | later |
| 5 | **Learned policy:** network trained in the mini simulator on gate masks | simulator, training and the player in the page ready; train on the homelab |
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

Shortcut: [`Setup Liftoff AI.bat`](../tools/setup_liftoff.ps1) in `tools/` does steps 2 and the Liftoff telemetry file, checks for vJoy and writes a start script with a desktop shortcut. Then only steps 1, 3, 5 and 6 are left.

1. **vJoy** driver for Windows (e.g. from github.com/BrunnerInnovation/vJoy), then *Configure vJoy*: device 1, 8 axes, 32 buttons.
2. `pip install pygame pyvjoy`
3. Mapping check: `python tools/live_telemetry.py --vjoy-show`. It picks the radio among other game controllers (a wheel's gear shifter, a gamepad); if it takes the wrong one or keeps waiting, it lists the joysticks it sees: name the radio with `--vjoy-input Pocket` (part of its name). Move each stick: by default CH1–CH4 are axes 0–3 and SB (CH6) is axis 5. Different? `--vjoy-map "rud=3,ele=1,sb=5"`. Forward on the right stick should make the pitch axis go **plus**, else add `--vjoy-invert ele`.
4. `python tools/live_telemetry.py --liftoff --vjoy` and open http://localhost:8080.
5. Liftoff: controller **vJoy Device**, calibrate and assign the axes like the Pocket before. The bridge must be running while you calibrate (vJoy only moves when it writes). Liftoff says *0 of 4 stick axes detected*? Look at the tool's window for a vJoy message, and try `python tools/live_telemetry.py --vjoy-test`: it moves the vJoy axes by themselves, without the radio, which Liftoff and *vJoy Monitor* must see.
6. Page: **Game window** → Liftoff, **Find gate**, **Start**, tick **Steer for real** (and **Throttle too**), **SB down**. The list in the panel shows what is still missing ([how](30-ground-station.md#ai-control)).

Tested here without Windows: mixing logic and the hardware loop with stand-ins for the Pocket and vJoy ([`site-tools/ai_bridge_test.py`](../site-tools/ai_bridge_test.py)): SB up, stale data, the 30 % cap, the pilot override and pass-through of throttle and buttons.

## Manoeuvres, macros and the copilot in Liftoff

- **Copilot:** page → `live_telemetry.py` → vJoy, added to the Pocket's sticks (roll, pitch, yaw; throttle stays yours). Fly the sim quad in **Angle** mode: the copilot gives tilt commands; in Acro the same stick is a rotation rate and the quad keeps rolling.
- **AI throttle (simulator only):** tick **AI throttle too (simulator)** next to *steer for real*. The AI then flies the throttle as well: it holds the height it had when it took over, moves that height with the target (target above the middle of the picture: climb) and learns the hover throttle; a policy trained with `--axes 4` gives the throttle itself. Take it back by **moving the throttle stick** (it stays yours until SB goes up) or **flipping SB up**. It only goes to the vJoy bridge, never to the radio: on a real quad the throttle stays the pilot's (stage 4 at the earliest).
- **Manoeuvres and macros** run in `mnvr.lua` on the radio and reach Liftoff through the USB joystick and the bridge. With the Pocket as joystick the PC cannot reach the script, so start them **on the radio** (manoeuvre screen, SB down); the page's Start button says so.
- **Macro replay** adds the recorded sticks after the radio's inputs, so the recording takes the stick travel of the taming dial (GV2) into account: what you flew is what replays (fixed 2026-12-28; before, roll and pitch replayed 1/GV2 times stronger, e.g. 1.7× at 60 % travel). Throttle is never replayed: hold it as during the recording.

## Delays in the chain

| Step | How often | Delay |
|---|---|---|
| Game picture → page (window capture) | game frame rate (60/s) | ≈ 1 frame |
| AI looks at the picture | on every new video frame, up to ≈ 30/s; 15/s when the page is hidden behind the game | ≈ 1 frame + ≈ 3 to 5 ms of work |
| AI → `live_telemetry.py` → vJoy | each result over one open connection; the bridge writes vJoy 250 times a second | < 5 ms |
| Liftoff telemetry → page | **fast lane** `/stream`: every new value, up to 60/s (was 5/s); attitude, sticks, flight line over the video and the HUD follow it | ≈ 1 screen frame |
| Cards, charts, map, recording | 5/s | (on purpose: steady charts and recordings) |

The page shows both rates in the AI panel under *What the AI sees* (*looks/s* and *telemetry …/s*). Checked in [`site-tools/api_test.py`](../site-tools/api_test.py) with 100 packets a second: 59 values/s in the page, the copilot at the video's frame rate.

## Test plan in a simulator

Before anything flies for real, each stage is tested in a simulator with gates. The picture comes from the game window (**Video → Screen or window (simulator)**), the copilot steers through the vJoy bridge.

**Which simulator**

| Simulator | Why | Link to the ground station |
|---|---|---|
| **Built-in** (button **Play**) | nothing to install, five courses, lap times of you and the AI, ghost ([how](30-ground-station.md#built-in-simulator)) | everything inside the page |
| **Liftoff** (5") | already set up; race tracks with gates, track editor | telemetry over UDP (`--liftoff`), window capture, vJoy |
| **Liftoff: Micro Drones** | indoor rooms and a whoop like the Meteor75, track editor | window capture, vJoy; UDP telemetry not checked yet |
| **VelociDrone** | many gate tracks; the simulator of the tAInyPilot videos | window capture, vJoy |

**Track for the AI.** In the track editor: square gates in **one strong colour** that is nowhere else in the picture (orange or pink), a plain dark or grey floor, good light. Three layouts, the same as in the mini simulator: **straight** (4 gates in a line, 3–4 m apart), **slalom** (offset left and right) and **oval**. Save them as *ai-straight*, *ai-slalom* and *ai-oval* so every test runs on the same track.

**Game settings.** Windowed or borderless (fullscreen often captures black), the window not minimised, camera angle and FOV of the sim quad written into the page profile (**camera tilt**, **FOV**), angle mode on the sim quad, as on the copilot's real quads.

**Tests, in this order.** Each one with **Record** on in the page, so the session can be replayed and compared.

| # | Test | How | Passed when |
|---|---|---|---|
| T1 | Picture | Video → window → Liftoff, flight line and HUD over the game | picture at ≥ 30 fps, horizon line sits on the game horizon |
| T2 | Seeing | **Fly through gates**, **Find gate**, steering **off**, fly *ai-straight* by hand | brackets sit on the gate in ≥ 90 % of the time it is in view, nothing else magenta in *What the AI sees* |
| T3 | Bridge | `--vjoy-show`, then Liftoff on vJoy, fly a lap by hand through the bridge | sticks feel the same as without the bridge, SB passes through |
| T4 | Steering along (without *Throttle too*) | Steering **on**, max 15 %, SB down, slow straight passes | copilot corrects towards the gate centre; any stick of yours takes over at once; SB up = off |
| T5 | All sticks | **Throttle too**, 12 km/h, max 30 %, *ai-straight*, then *ai-slalom* | more gates per lap than by hand at the same throttle, no pulls into the floor or walls |
| T6 | Learned policy | mode **Learned policy**, `policy.onnx` from the homelab, steering off first, then on at 15 % | steering in the bars matches the way to the next gate; then gates passed with only throttle from you |
| T7 | LLM | Hermes with the MCP server: "follow the orange gate", "stop" | mode and target change within a second; it never gets steering for real |

When T4 and T5 pass in Liftoff: the same with the Meteor75 indoors (stage 3), steering at 15 % first, one gate, nothing breakable around.

## Stage 3: the real quad through the radio

With the radio on USB (USB-VCP = LUA) and **steer for real** ticked, the page (Web Serial) or `live_telemetry.py` (`POST /ai`) sends `A,<roll>,<pitch>,<yaw>` lines (% stick) about 15 times a second. [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) writes them into GV4–GV6 like a manoeuvre, so the model's mixes add them through the same gate L15: **SB down, sticks centred**. On the radio: at most 30 %, nothing with SB up, zero after 0.3 s without a line, a running manoeuvre has priority, the screen shows AI COPILOT. Tested in the Lua harness ([`site-tools/mnvr_test.lua`](../site-tools/mnvr_test.lua), part 10).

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

### Training on the homelab

The simulator runs on CPU cores, the small network on the GPU. With 16 simulators on the 20 threads of the Xeon about 8,000 steps per second, so 20 million steps take about 45 minutes.

1. **Container** on `pve` (Proxmox): Ubuntu 24.04, 16 cores, 16 GB RAM, 30 GB disk, e.g. CT 106 `whoop-ai`.
2. **GPU into the container:** copy the NVIDIA lines (`lxc.cgroup2.devices.allow`, `lxc.mount.entry` for `/dev/nvidia*`) from the Strata container's config (`/etc/pve/lxc/103.conf`) into `/etc/pve/lxc/106.conf`, start the container, install the same NVIDIA driver **without kernel module** (`./NVIDIA-Linux-x86_64-<version>.run --no-kernel-module`), check with `nvidia-smi`.
3. **Software:**
   ```bash
   apt install -y git python3-venv tmux
   git clone https://github.com/subraumkontinuum/fpv-5inch-build && cd fpv-5inch-build/ai
   python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
   python -c "import torch; print(torch.cuda.is_available())"
   ```
4. **Train** (in `tmux`, so it keeps running): `python train.py --envs 16 --steps 20e6 --device cuda`. Progress: `tensorboard --logdir runs --bind_all` → http://<container IP>:6006 (gates per episode should climb).
5. **Check and export:** `python evaluate.py runs/gates/best.zip`, `python export_onnx.py runs/gates/best.zip`. Copy `policy.onnx` (≈ 1 MB) into `ai/models/` and push it.

Strata (CT 103) uses both GPUs. The policy network needs well under 1 GB of graphics memory; if the GPU is full, stop Strata while training or train with `--device cpu` (for a network this small nearly as fast).

**In the page:** copilot mode **Learned policy (ONNX, gate colour)**, **Load policy.onnx …**, pick the gate colour, **Start**. The page builds the 64 × 48 gate mask from the colour (the small picture shows what the network sees), keeps the last three, runs the network about 15 times a second (onnxruntime-web, loaded once from the internet) and steers roll, pitch and yaw through the same paths and limits as the copilot. Checked with a test network: it loads, steers, and gives the same sticks as Python (difference 6e-8). The gate counter is fixed at the first gate for now.

---

<sub>← [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox flight log 2026-12-27: first hover test](32-velox-flight-log-2026-12-27.md) →</sub>
