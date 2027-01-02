# Tools

Everything for the PC. The ground station needs only a browser; for the rest: `pip install -r tools/requirements.txt` (run from the repo root).

## Double-click (Windows)

| File | What it does |
|---|---|
| `live_telemetry.html` | the [ground station](../docs/30-ground-station.md), also alone in Chrome or Edge |
| `Ground station.bat` | the page with the [DJI stream](../docs/40-object-detection.md#the-camera-of-a-dji-drone) ready; needs only Python |
| `Setup Liftoff AI.bat`, then `Liftoff AI.bat` | sets up [Liftoff](../docs/42-liftoff.md) with vJoy; starts game, tool and page |
| `Install Liftoff tracks.bat` | tracks with orange gates for the AI |
| `Record Liftoff.bat` | records the quad of the game [for training](../docs/42-liftoff.md#until-it-flies-cleanly) |
| `Low latency video.bat` | FPV picture alone, without a buffer |
| `Check COM ports.bat` | why a port does not open |

## Python

| File | Use |
|---|---|
| [live_telemetry.py](live_telemetry.py) | serves the page with data from the Pocket or Liftoff (`--liftoff`), takes the DJI stream (`--dji`), writes a CSV log; `--vjoy` lets the AI steer Liftoff |
| [detect.py](detect.py), [get_models.py](get_models.py), [rtmp_server.py](rtmp_server.py) | [object detection](../docs/40-object-detection.md#command-line) without the page: receiver, files, RTSP, YouTube; picture for the Quest · fetch the models · take a stream |
| [mcp_server.py](mcp_server.py) | [LLM access](../docs/34-ai-pilot.md#an-llm-on-top) over MCP |
| [access.py](access.py) | who may talk to the three servers above, used by them: this PC, its own page, other devices only with a key ([safety net](../docs/44-safety-net.md#who-may-give-commands)) |
| [tuning_report.py](tuning_report.py), [bbl_summary.py](bbl_summary.py) | step and frequency response, hover point, voltages and current from a blackbox log |
| [flight_model.py](flight_model.py) | thrust, motor lag and battery sag from a log, for the [simulators](../docs/43-ai-technology.md#the-flight-model) |
| [flight_calc.py](flight_calc.py) | thrust-to-weight, top speed, flight time |
| [fpv_view.py](fpv_view.py) | analog video in an OpenCV window |
| [ai_bridge.py](ai_bridge.py), [gate_counter.py](gate_counter.py), [gate_pictures.py](gate_pictures.py), [stick_lag.py](stick_lag.py), [record_liftoff.py](record_liftoff.py) | parts for Liftoff, used by the tools above: Pocket + AI → virtual joystick, gates counted, pictures saved for training, stick delay measured, the recording |

Training the networks: [`ai/`](../ai/README.md).
