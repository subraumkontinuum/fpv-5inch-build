#!/usr/bin/env python3
"""Build the download packages for a GitHub release into dist/.

  python site-tools/make_release.py     (needs espeak-ng for the voice files, which are not in git)
  gh release create vYYYY.MM.DD dist/*.zip --title ... --notes ...

fpv-ground-station.zip   page, Python tool, AI bridge, MCP server, app files, Liftoff config
pocket-sd-card.zip       copy onto the Pocket's SD card: MODELS, SCRIPTS/TELEMETRY/mnvr.lua SOUNDS
betaflight-configs.zip   CLI files for Velox, Argus, Meteor75 and the shared base
"""
import argparse, subprocess, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'

GS_README = """FPV ground station
==================
Open ground-station.html in Chrome or Edge, press "Connect radio" (Pocket on USB, USB-VCP = LUA).
Or with Python:  python live_telemetry.py --port COM5   then http://localhost:8080
DJI drone, FPV camera, videos, blackbox:  double-click "Ground station.bat" (needs only Python 3)
Meta Quest: same start file, press Quest in the page and type the address it shows into the browser of the headset
Detection from above (VisDrone):          put visdrone.onnx into the folder models, or choose it once in the page
Liftoff + AI:    double-click "Setup Liftoff AI.bat" (Python packages, Liftoff telemetry file, vJoy check, start script + desktop shortcut),
                 later just "Liftoff AI.bat";
                 python live_telemetry.py --liftoff  (add --vjoy for the AI copilot, see the docs)
LLM agent:       python mcp_server.py   (pip install mcp; another machine: --http 8765 --host 0.0.0.0, prints a key)
Docs: https://subraumkontinuum.github.io/fpv-5inch-build/   (30 Ground station, 34 AI pilot)
"""


def pack(name, files):
    DIST.mkdir(exist_ok=True)
    out = DIST / name
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc, src in files:
            if isinstance(src, str):
                z.writestr(arc, src)
            else:
                z.write(src, arc)
    print(f'{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} KB, {len(files)} files')


def main():
    ap = argparse.ArgumentParser()
    ap.parse_args(); import sounds, tempfile, update_package
    voice = sounds.files(); up = Path(tempfile.mkdtemp()); update_package.build(up)
    if not voice:
        print('espeak-ng is missing: packages without voice files')
    t = ROOT / 'tools'
    gs = [('fpv-ground-station/ground-station.html', t / 'live_telemetry.html'), ('fpv-ground-station/live_telemetry.html', t / 'live_telemetry.html')]
    gs += [(f'fpv-ground-station/{n}', t / n) for n in ('live_telemetry.py', 'ai_bridge.py', 'gate_counter.py', 'gate_pictures.py', 'stick_lag.py', 'record_liftoff.py', 'mcp_server.py', 'access.py', 'headset.py', 'headset.html', 'rtmp_server.py', 'detect.py', 'get_models.py', 'requirements.txt', 'Ground station.bat', 'low_latency_video.ps1', 'Low latency video.bat', 'Check COM ports.bat', 'Install Liftoff tracks.bat', 'setup_liftoff.ps1', 'Setup Liftoff AI.bat', 'Liftoff AI.bat', 'Record Liftoff.bat',
                                                        'manifest.webmanifest', 'sw.js', 'gs-icon-192.png', 'gs-icon-512.png')]
    gs += [(f'fpv-ground-station/Tracks/{f.parent.name}/{f.name}', f) for f in sorted((ROOT / 'config/liftoff/Tracks').glob('*/*.track'))]
    gs += [('fpv-ground-station/liftoff_gates.json', ROOT / 'config/liftoff/liftoff_gates.json')]
    gs += [('fpv-ground-station/TelemetryConfiguration.json', ROOT / 'config/liftoff/TelemetryConfiguration.json'),
           ('fpv-ground-station/README.txt', GS_README)]
    gs += [(f'fpv-ground-station/{n.name}', n) for n in sorted((ROOT / 'ai/models').glob('*.onnx'))]
    gs += [(f'fpv-ground-station/media/{f.name}', f) for f in sorted((t / 'media').iterdir())] + [(f'fpv-ground-station/flights/{f.name}', f) for f in sorted((ROOT / 'data/flights').glob('*.json'))]
    if not (t / 'models/yolo11n.onnx').is_file():
        subprocess.run([sys.executable, str(t / 'get_models.py')], check=True)
    gs += [('fpv-ground-station/models/yolo11n.onnx', t / 'models/yolo11n.onnx')]
    gs += [(f'fpv-ground-station/update/{f.relative_to(up).as_posix()}', f) for f in sorted(up.rglob('*')) if f.is_file()]          # the Update tab without internet
    pack('fpv-ground-station.zip', gs)
    e = ROOT / 'config/edgetx'
    sd = [(f'MODELS/{p.name}', p) for p in sorted((e / 'MODELS').glob('*.yml'))]
    sd += [('SCRIPTS/TELEMETRY/mnvr.lua', e / 'SCRIPTS/TELEMETRY/mnvr.lua')]
    sd += [(f'SOUNDS/en/{k}', up / 'radio/SOUNDS/en' / k) for k in voice]
    sd += [('README.txt', 'Easier: tab "Update" of the ground station page (choose the card, Flash, with backup and way back).\n'
                          'By hand: copy MODELS, SCRIPTS and SOUNDS onto the Pocket SD card. Back up the card first.\n'
                          'Guide: config/edgetx/README.md in the repo.\n')]
    pack('pocket-sd-card.zip', sd)
    cfg = [(str(p.relative_to(ROOT / 'config')), p) for d in ('velox-5in', 'argus-5in', 'meteor75-pro-ii', 'shared')
           for p in sorted((ROOT / 'config' / d).rglob('*')) if p.is_file()]
    pack('betaflight-configs.zip', cfg)


if __name__ == '__main__':
    main()
