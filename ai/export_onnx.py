"""Export a trained policy to ONNX, to run it in the ground station page (onnxruntime-web) or anywhere else.

python export_onnx.py runs/gates/best.zip      -> runs/gates/policy.onnx (inputs mask, vec; output sticks -1..1)
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import torch
from stable_baselines3 import PPO

sys.path.insert(0, str(Path(__file__).parent))


class Actor(torch.nn.Module):
    def __init__(self, policy):
        super().__init__()
        self.p = policy

    def forward(self, mask, vec):
        obs = {'mask': mask, 'vec': vec}
        feats = self.p.extract_features(obs, self.p.pi_features_extractor)
        lat = self.p.mlp_extractor.forward_actor(feats)
        return torch.clamp(self.p.action_net(lat), -1, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model')
    a = ap.parse_args()
    model = PPO.load(a.model, device='cpu')
    actor = Actor(model.policy).eval()
    mask = torch.zeros(1, 3, 48, 64, dtype=torch.float32)
    vec = torch.zeros(1, 12, dtype=torch.float32)
    out = Path(a.model).with_name('policy.onnx')
    torch.onnx.export(actor, (mask, vec), str(out), input_names=['mask', 'vec'], output_names=['sticks'],
                      dynamic_axes={'mask': {0: 'n'}, 'vec': {0: 'n'}, 'sticks': {0: 'n'}}, opset_version=17, dynamo=False)
    # check: same answer as stable-baselines3
    import onnxruntime as ort
    rng = np.random.default_rng(0)
    m = (rng.random((1, 3, 48, 64)) < 0.05).astype(np.float32) * 255
    v = np.zeros((1, 12), np.float32); v[0, 4] = 1
    ref = model.predict({'mask': m[0].astype(np.uint8), 'vec': v[0]}, deterministic=True)[0]
    got = ort.InferenceSession(str(out)).run(None, {'mask': m, 'vec': v})[0][0]
    print(f'wrote {out} ({out.stat().st_size / 1024:.0f} KB); max difference to SB3: {np.abs(ref - got).max():.2e}')
    print('input mask: float 0..255, shape (1, 3, 48, 64), oldest frame first; vec: previous sticks (4) + next gate one-hot (8)')


if __name__ == '__main__':
    main()
