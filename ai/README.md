# AI pilot: mini simulator and training

Whoop simulator with a gate-mask camera, a Gymnasium environment and a PPO training pipeline, for a policy that flies through gates using only a 64 × 48 gate mask (like tAInyPilot). Guide, safety rules and homelab setup: [docs/34-ai-pilot.md](../docs/34-ai-pilot.md).

```bash
pip install -r requirements.txt
python evaluate.py baseline                                   # the simple rule, for comparison
python train.py --envs 16 --steps 20e6 --device cuda          # homelab
python evaluate.py runs/gates/best.zip
python export_onnx.py runs/gates/best.zip                     # -> runs/gates/policy.onnx
```

`runs/` is not in git; trained models worth keeping go to `models/`.
