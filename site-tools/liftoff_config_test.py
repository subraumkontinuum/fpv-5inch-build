#!/usr/bin/env python3
"""live_telemetry.py --liftoff writes Liftoff's TelemetryConfiguration.json: same as the repo file, old file kept as .bak, nothing without Liftoff's folder."""
import json, os, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import live_telemetry as L

d = Path(tempfile.mkdtemp())
f = L.liftoff_config(9001, L.LIFTOFF_DEFAULT, d)
assert json.loads(f.read_text()) == json.loads((ROOT / 'config/liftoff/TelemetryConfiguration.json').read_text()), 'differs from the repo file'
f.write_text('{"old": 1}')
L.liftoff_config(9001, L.LIFTOFF_DEFAULT, d)
assert (d / 'TelemetryConfiguration.json.bak').read_text() == '{"old": 1}', 'old file not kept'
assert L.liftoff_config(9001, L.LIFTOFF_DEFAULT, d / 'missing') is None
la = Path(tempfile.mkdtemp()) / 'AppData' / 'Local'; la.mkdir(parents=True)
(la.parent / 'LocalLow' / 'LuGus Studios' / 'Liftoff').mkdir(parents=True)
os.environ['LOCALAPPDATA'] = str(la)
assert L.liftoff_config(9001, L.LIFTOFF_DEFAULT).parent.parent.parent.name == 'LocalLow', 'Windows folder not found'
print('OK: Liftoff telemetry config written, old one kept, Windows folder found')
