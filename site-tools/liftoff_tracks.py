#!/usr/bin/env python3
"""Write the Liftoff tracks for the AI: orange square gates on The Drawing Board (flat, blue, nothing else in the gate colour).

    python site-tools/liftoff_tracks.py            # writes config/liftoff/Tracks/<id>/<id>_0001.track and liftoff_gates.json

Install: tools/Install Liftoff tracks.bat (copies them to AppData/LocalLow/LuGus Studios/Liftoff/Tracks).
Every gate is a ring of 0.5 m cubes standing on the ground: opening 3 x 3 m, outside 4 x 4 m, middle at 2 m. Liftoff's blocks come in
five variants; number 4 is orange. The pivot of a cube is in the middle of its base. X right, Y up, Z forward, yaw clockwise.
Format as used by github.com/barhoomi/liftoff-autolobby and github.com/skulitom/haltere (tracks written by code, flown in the game).
"""
import json
import math
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'config/liftoff/Tracks'
XSI = 'http://www.w3.org/2001/XMLSchema-instance'
CUBE, SIZE, N = 'DrawingBoardCube0.5mx0.5m04', 0.5, 8                       # N cubes per side
R = 17                                                                     # oval: radius, 6 gates, turning right

TRACKS = {                                                                  # name: (description, [(x, z, yaw)])
    'ai-straight': ('4 orange gates in a line, 12 m apart', [(0, z, 0) for z in (12, 24, 36, 48)]),
    'ai-slalom': ('5 orange gates, 2 m left and right of the line, 12 m apart', [(2 * s, z, 0) for s, z in zip((1, -1, 1, -1, 1), (12, 24, 36, 48, 60))]),
    'ai-oval': ('6 orange gates in a circle, always turning right', [(R - R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), a) for a in range(0, 360, 60)]),
}


def sub(parent, tag, text=None, **attr):
    e = ET.SubElement(parent, tag, attr)
    if text is not None:
        e.text = str(text)
    return e


def item(parent, name, number, pos, yaw, kind='TrackBlueprintFlag'):
    b = ET.SubElement(parent, 'TrackBlueprint', {f'{{{XSI}}}type': kind})
    sub(b, 'itemID', name)
    sub(b, 'instanceID', number)
    for tag, v in (('position', pos), ('rotation', (0, yaw, 0))):
        e = sub(b, tag)
        for axis, value in zip('xyz', v):
            sub(e, axis, f'{value:.6g}')
    return b


def ring():
    """Cubes of one gate: (to the right, height of the base) in metres from the middle of the gate at the ground."""
    return [((c - (N - 1) / 2) * SIZE, r * SIZE) for r in range(N) for c in range(N) if r in (0, N - 1) or c in (0, N - 1)]


def track(name, text, gates):
    ident = str(uuid.uuid5(uuid.NAMESPACE_URL, 'https://github.com/subraumkontinuum/fpv-5inch-build/' + name))
    t = ET.Element('Track')
    sub(t, 'gameVersion', '1.7.6')
    loc = sub(t, 'localID')
    for k, v in (('str', ident), ('version', 1), ('type', 'TRACK')):
        sub(loc, k, v)
    sub(t, 'name', name)
    sub(t, 'description', text)
    sub(t, 'dependencies')
    sub(t, 'environment', 'TheDrawingBoard')
    objects, number = sub(t, 'blueprints'), 1
    start_z = -8 if name == 'ai-oval' else 0
    spawn = item(objects, 'SpawnPointSingle02', number, (0, 1.616, start_z), 0, 'TrackBlueprintSpawnpoint')
    sub(ET.SubElement(spawn, 'spawnpoint', {f'{{{XSI}}}type': 'NamedDroneSpawnpoint'}), 'name', 'Start')
    for x, z, yaw in gates:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for u, h in ring():
            number += 1
            item(objects, CUBE, number, (x + u * c, h, z - u * s), yaw)
    sub(t, 'lastTrackItemID', number)
    sub(t, 'hideDefaultSpawnpoint', 'true')
    ET.indent(t)
    return ident, t, number


if __name__ == '__main__':
    ET.register_namespace('xsi', XSI)
    for name, (text, gates) in TRACKS.items():
        ident, t, n = track(name, text, gates)
        folder = OUT / ident
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f'{ident}_0001.track').write_bytes(ET.tostring(t, encoding='utf-8', xml_declaration=True) + b'\n')
        print(f'{name}: {len(gates)} gates, {n} objects, {ident}')
    # where the gates stand, for tools/gate_counter.py
    spec = {n: {'loop': n == 'ai-oval', 'spawn': [0, -8 if n == 'ai-oval' else 0], 'gates': [[round(x, 4), round(z, 4), yaw] for x, z, yaw in g]} for n, (_, g) in TRACKS.items()}
    (ROOT / 'config/liftoff/liftoff_gates.json').write_text(json.dumps({'opening': (N - 2) * SIZE, 'outside': N * SIZE, 'middle': N * SIZE / 2, 'tracks': spec}, indent=1) + '\n', encoding='utf-8')
