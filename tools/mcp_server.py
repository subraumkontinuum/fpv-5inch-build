"""MCP server for the ground station (AI pilot stage 6): lets an LLM agent (Hermes Agent with Strata,
Claude, ...) read the telemetry and set the AI copilot's mode and target. It never reaches the sticks:
steering for real stays the pilot's tick box in the page and the SB switch on the radio.

Needs the ground station running: python tools/live_telemetry.py ...

  pip install mcp
  python tools/mcp_server.py                                # stdio (the agent starts it, on the same PC)
  python tools/mcp_server.py --http 8765 --host 0.0.0.0     # for an agent on another machine: it needs the key that is printed here,
                                                            # as the header "Authorization: Bearer <key>" (own key: --key or FPV_GS_KEY)
  FPV_GS_URL=http://192.168.1.50:8080 FPV_GS_KEY=<key> python tools/mcp_server.py   # this program itself on another machine than the
                                                            # ground station, which then runs with --bind 0.0.0.0 and prints the key
"""
import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import access

try:                                    # mcp 2.x
    from mcp.server.mcpserver import MCPServer as Server
except ImportError:                     # mcp 1.x
    from mcp.server.fastmcp import FastMCP as Server

GS = os.environ.get('FPV_GS_URL', 'http://127.0.0.1:8080').rstrip('/')
KEY = {'Authorization': 'Bearer ' + os.environ['FPV_GS_KEY']} if os.environ.get('FPV_GS_KEY') else {}
server = Server('fpv-ground-station', instructions=(
    'Ground station of FPV quads (Velox, Argus, Meteor75 whoop). You can read telemetry and the AI copilot state, '
    'choose what the copilot follows (a colour marker, a gate with coloured corners, an object in a box, or a learned policy) '
    'and start or stop manoeuvres. You cannot move the sticks; the pilot decides if the copilot steers for real '
    '(tick box in the page plus switch SB down) and can always override. Keep the pilot informed in short sentences.'))


def _get(path):
    with urllib.request.urlopen(urllib.request.Request(GS + path, headers=KEY), timeout=3) as r:
        return json.loads(r.read())


def _post(path, body):
    req = urllib.request.Request(GS + path, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **KEY})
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
    mode: 'marker' (one coloured marker), 'gate' (gate with coloured corners), 'object' (follow what is in `box`; it stops when a person is in the box), 'hold' (stay in this place),
          'policy' (trained network, steers in simulators only).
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
    ap.add_argument('--host', default='127.0.0.1', help='0.0.0.0 = reachable from other machines, with a key')
    ap.add_argument('--key', help='your own key for other machines, at least 8 characters (default: FPV_GS_KEY, or a new one at every start)')
    a = ap.parse_args()
    if a.http:
        import uvicorn                    # comes with mcp
        door = access.Door(None if access.is_here(a.host) else access.make_key(a.key))
        try:
            app = server.streamable_http_app(host=a.host)
        except TypeError:                 # mcp 1.x checks names by itself and knows only this PC; the door does that here
            if door.key:
                server.settings.transport_security = None
            app = server.streamable_http_app()
        print(f'MCP server: http://{a.host}:{a.http}/mcp' + (f'   key for other machines: {door.key}   (header "Authorization: Bearer {door.key}")' if door.key else '   (this PC only)'), flush=True)
        uvicorn.run(access.AsgiDoor(app, door), host=a.host, port=a.http, log_level='warning')
    else:
        server.run()
