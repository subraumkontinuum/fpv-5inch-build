# AI pilot: from copilot to a whoop that races by itself

Goal: the Meteor75 flies laps through gates on its own, the pilot can take over at any moment. The model for it is **tAInyPilot**: an AI whoop that races a human through a cube gate with pink corners. Its network sees only a **64 × 48 gate mask** and the number of the next gate, nothing else (no position, speed, attitude or gyro), was trained by reinforcement learning in its own simulator, and reacts within a few milliseconds.

| Stage | What | Status |
|---|---|---|
| 1 | **Copilot, dry run:** colour marker, gate corners or a marked object (an RC car) followed in the FPV video, steering shown | done ([ground station](30-ground-station.md#ai-copilot-stage-1-dry-run)) |
| 2 | **Liftoff:** the copilot steers for real, through a virtual joystick | built, to test on Windows |
| 3 | **Meteor75 indoors:** steering through the Pocket (`mnvr.lua`), ≈ 10–20 Hz | after the COM port fix |
| 4 | Faster link: own ELRS TX module on the PC, Pocket as safety switch | later |
| 5 | **Learned policy:** network trained in the mini simulator on gate masks | simulator and training ready, train on the homelab |
| 6 | **LLM on top:** missions by voice or chat, targets picked from the picture, a talking copilot, flight analysis | planned ([below](#stage-6-an-llm-on-top-planned)) |

## Safety rules (all stages)

- The copilot only **adds** to the pilot's sticks, at most **30 %**, and only while **SB is down**.
- **Throttle is the pilot's** (stages 1–3). The policy can learn throttle too (`--axes 4`), but only for stage 4+.
- Silence for 0.3 s = no steering. An axis the pilot moves more than 25 % is the pilot's alone until it is back in the middle for 0.5 s.
- Indoors with the 28 g whoop first; never with the 5" quads.

## Stage 2: Liftoff with the vJoy bridge

```
Pocket (USB joystick) ──► live_telemetry.py --vjoy ──► vJoy (virtual joystick) ──► Liftoff
                                    ▲                                               │
       AI copilot in the page ──────┘ POST /ai           game window as video ◄────┘
```

1. **vJoy** driver for Windows (e.g. from github.com/BrunnerInnovation/vJoy), then *Configure vJoy*: device 1, 8 axes, 32 buttons.
2. `pip install pygame pyvjoy`
3. Mapping check: `python tools/live_telemetry.py --vjoy-show`, move each stick: by default CH1–CH4 are axes 0–3 and SB (CH6) is axis 5. Different? `--vjoy-map "rud=3,ele=1,sb=5"`. Forward on the right stick should make the pitch axis go **plus**, else add `--vjoy-invert ele`.
4. `python tools/live_telemetry.py --liftoff --vjoy` and open http://localhost:8080.
5. Liftoff: controller **vJoy Device**, calibrate and assign the axes like the Pocket before.
6. Page: video source **Screen or window** → Liftoff; AI copilot: pick the colour, **Start**, tick **steer in Liftoff (vJoy bridge)**. **SB down** = copilot steers along; the card shows "steering: yaw … %".

Tested here without Windows: mixing logic and the hardware loop with stand-ins for the Pocket and vJoy ([`site-tools/ai_bridge_test.py`](../site-tools/ai_bridge_test.py)): SB up, stale data, the 30 % cap, the pilot override and pass-through of throttle and buttons.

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

Next after training: run `policy.onnx` in the ground station on the colour mask of the FPV picture (stage 5 in Liftoff), with the same bridge and safety rules as the copilot.

---

<sub>← [Scripted manoeuvres from the radio](31-scripted-manoeuvres.md) · [Overview](../README.md#how-this-repo-is-organised) · [Velox flight log 2026-12-27: first hover test](32-velox-flight-log-2026-12-27.md) →</sub>

## Stage 6: an LLM on top (planned)

A language model answers in seconds, flying needs milliseconds. So the LLM sits **above** the copilot and never at the sticks: it decides *what* to do, the copilot and the trained network decide *how*.

| Use | What the LLM does | Through |
|---|---|---|
| Missions by voice or chat | "follow the red car", "three laps through the gate", "a SQUARE at 20 %" → picks the copilot mode, the target or the manoeuvre | copilot settings, manoeuvre commands |
| Targets from the picture | a vision model describes the FPV picture ("red car bottom left") and sets the box for object mode, no marking by hand | object mode (`trackStart`) |
| Talking copilot | reads the telemetry and says what matters: "battery drops faster than last flight", "wind from the left, you drift" | live data, voice |
| After the flight | explains a session or a blackbox log in plain words, with tuning suggestions | sessions, blackbox tab, `tuning_report.py` |

**Rules stay the same:** the LLM never sets sticks itself. Everything goes through the existing paths: SB switch, at most 30 % added, the pilot overrides at any time, throttle stays with the pilot.

**Homelab:** Strata (CT 103) already offers an OpenAI-compatible endpoint, and Hermes Agent can call tools. What is missing is a small **control API** for the LLM:

| Call | What |
|---|---|
| `GET /api/state` | telemetry, copilot state, session summary |
| `POST /api/copilot` | mode (marker, gate, object), target box, start / stop |
| `POST /api/manoeuvre` | start / stop a manoeuvre (as today's `/cmd`) |
| `GET /api/session` | the recorded session for analysis |

Built as endpoints in `live_telemetry.py`, and optionally as an MCP server so Hermes can use it directly.

