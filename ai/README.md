# AI pilot: simulators and training

Two networks that fly through gates and see only a 64 × 48 gate mask (inspired by [Saqoosha (tAInyPilot)](https://www.youtube.com/@saqoosha)). Guide, safety rules and homelab setup: [docs/34-ai-pilot.md](../docs/34-ai-pilot.md).

**For the built-in simulator of the ground station page** (start here):

```bash
./homelab.sh                              # sets up, trains, measures, exports; run it again to continue
./homelab.sh --mode acro                  # the same for Acro
```

| File | What |
|---|---|
| `gamesim.py` | the page's simulator for training, many quads at once in torch; `python gamesim.py` shows its speed and the teacher |
| `learn.py` | copies the teacher, then learns on its own (PPO); measures on all five courses, and on hard flights, writes `runs/<name>/policy.onnx` (Acro: `policy-acro.onnx`) and `progress.csv` |

**To find gates of any colour** ([how it works](../docs/43-ai-technology.md#the-gate-eye)):

```bash
python gate_eye.py train --name eye1                                          # from drawn pictures alone
python gate_eye.py label ../gate-pictures/20270102-180000                     # pictures saved by the page while flying Liftoff
python gate_eye.py train --name eye2 --pictures ../gate-pictures/*            # both together
```

**For the whoop** (small gates, fisheye; `whoopsim/`):

```bash
pip install -r requirements.txt
python evaluate.py baseline                                   # the simple rule, for comparison
python train.py --envs 16 --steps 20e6 --device cuda
python evaluate.py runs/gates/best.zip
python export_onnx.py runs/gates/best.zip                     # -> runs/gates/policy.onnx
```

`runs/` is not in git. A network worth keeping goes to `models/` (`policy.onnx`, `policy-acro.onnx`, `gate-eye.onnx`): website, Python tool and ZIP then bring it along.
