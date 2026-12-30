"""MCP server for the ground station (AI pilot stage 6): lets an LLM agent (Hermes Agent with Strata,
Claude, ...) read the telemetry and set the AI copilot's mode and target. It never reaches the sticks:
steering for real stays the pilot's tick box in the page and the SB switch on the radio.

Needs the ground station running: python tools/live_telemetry.py ... (add --bind 0.0.0.0 if the agent runs
on another machine, e.g. the homelab).

  pip install mcp
  python tools/mcp_server.py                       # stdio (the agent starts it)
  python tools/mcp_server.py --http 8765            # streamable HTTP, for an agent on another machine
  FPV_GS_URL=http://192.168.1.50:8080 python tools/mcp_server.py   # where the ground station runs
"""
import argparse
import json
import os
import urllib.request

try:                                    # mcp 2.x
    from mcp.server.mcpserver import MCPServer as Server
except ImportError:                     # mcp 1.x
    from mcp.server.fastmcp import FastMCP as Server

GS = os.environ.get('FPV_GS_URL', 'http://127.0.0.1:8080').rstrip('/')
server = Server('fpv-ground-station', instructions=(
    'Ground station of FPV quads (Velox, Argus, Meteor75 whoop). You can read telemetry and the AI copilot state, '
    'choose what the copilot follows (a colour marker, a gate with coloured corners, an object in a box, or a learned policy) '
    'and start or stop manoeuvres. You cannot move the sticks; the pilot decides if the copilot steers for real '
    '(tick box in the page plus switch SB down) and can always override. Keep the pilot informed in short sentences.'))


def _get(path):
    with urllib.request.urlopen(GS + path, timeout=3) as r:
        return json.loads(r.read())


def _post(path, body):
    req = urllib.request.Request(GS + path, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=3) as r:
        return json.loads(r.read())


@server.tool()
def get_state() -> dict:
    """Live telemetry (battery, link, height, speed, attitude, GPS, flight mode, sticks), the AI copilot's
    state (mode, target found, its steering) and the vJoy bridge state."""
    return _get('/api/state')


@server.tool()
def set_copilot(mode: str = None, action: str = None, hue: float = None, box: list = None) -> dict:
    """Configure the AI copilot in the page.
    mode: 'marker' (one coloured marker), 'gate' (gate with coloured corners), 'object' (follow what is in `box`), 'hold' (stay in this place),
          'policy' (trained network, needs a policy.onnx loaded by the pilot).
    action: 'start' or 'stop'.
    hue: colour of the marker or gate corners in degrees (0 red, 30 orange, 60 yellow, 120 green, 210 blue, 300 magenta, 330 pink).
    box: [x0, y0, x1, y1], fractions 0..1 of the video picture, around the object to follow (switches to object mode)."""
    body = {k: v for k, v in (('mode', mode), ('action', action), ('hue', hue), ('box', box)) if v is not None}
    return _post('/api/copilot', body)


@server.tool()
def start_manoeuvre(number: int, size: int = 20) -> dict:
    """Start scripted manoeuvre `number` (1..31, e.g. 1 STEP, 2 SQUARE, 3 SPIN, 4 CIRCLE, 5 EIGHT; list in
    docs/31-scripted-manoeuvres.md) at `size` % stick (10..40). The radio only starts it with SB down and the sticks centred."""
    return _post('/api/manoeuvre', {'n': int(number), 'size': int(size)})


@server.tool()
def stop_manoeuvre() -> dict:
    """Stop a running manoeuvre (the pilot can also stop it with SB up or any stick)."""
    return _post('/api/manoeuvre', {'stop': True})


@server.tool()
def get_session(rows: int = 300) -> dict:
    """The last `rows` rows of this session's telemetry log (5 rows per second), for analysis after a flight."""
    return _get(f'/api/session?rows={int(rows)}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--http', type=int, help='serve streamable HTTP on this port instead of stdio')
    ap.add_argument('--host', default='0.0.0.0')
    a = ap.parse_args()
    if a.http:
        try:
            server.run('streamable-http', host=a.host, port=a.http)
        except TypeError:                 # mcp 1.x: host/port are settings
            server.settings.host, server.settings.port = a.host, a.http
            server.run('streamable-http')
    else:
        server.run()
