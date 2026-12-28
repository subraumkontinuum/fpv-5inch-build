#!/usr/bin/env python3
"""The AI simulator works (CI): Gymnasium checks, a few flights with the simple rule, masks and passages."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ai'))
from gymnasium.utils.env_checker import check_env
from whoopsim.env import GateEnv, TRACKS
from evaluate import baseline

e = GateEnv(seed=1)
check_env(e, skip_render_check=True)
passed = steps = 0
for k, kind in enumerate(TRACKS):
    o, _ = e.reset(seed=100 + k, options={'track': kind})
    assert o['mask'].shape == (3, 48, 64) and o['mask'].dtype == np.uint8
    while True:
        o, r, t, tr, info = e.step(baseline(o)); steps += 1
        if t or tr:
            break
    passed += info['passed']
assert steps > 100, 'flights end too early'
assert passed >= 2, f'the simple rule should pass a few gates, passed {passed}'
print(f'sim ok: check_env, {len(TRACKS)} tracks, {steps} steps, {passed} gates passed by the simple rule')
