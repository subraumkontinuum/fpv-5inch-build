# The whole loop: every part on one poster

From the stick to the motor, back through the picture, and through the AI: what belongs to this project and how it hangs together.

[![Line map of the whole project: sticks go through the radio to the motors, the picture comes back to the eyes and to the AI in the browser, the AI steers simulators and later the radio](images/system-map.png)](https://subraumkontinuum.github.io/fpv-5inch-build/images/system-map.svg)

**[Open it with links](https://subraumkontinuum.github.io/fpv-5inch-build/images/system-map.svg)** (click a station to get to its page) · **[Print it, A2](system-map.pdf)**

**How to read it:** a coloured line is what travels, a station is a part or a piece of software. A dot inside: it works on the real thing. Empty: it works in simulators. Dashed: built, not tried yet.

## Two loops, one quad

- **The pilot's loop:** hands → radio → quad → camera → eyes. It works without a PC.
- **The AI's loop:** the same picture goes to the browser, the AI decides, and its sticks are **added** to the pilot's in the radio. Only while SB allows it, at most 30 %, and any stick of the pilot wins.
- **The simulators** are the same loop without a quad: the built-in one stays inside the page, Liftoff runs beside it and gets its sticks through vJoy.

## Follow a stick movement (blue)

| Station | What happens | Files | More |
|---|---|---|---|
| Sticks, switches, dial | SA arms, SB picks the mode and lets the AI in, S1 limits the throttle | | [switches](15-radio.md#switches-target-layout-every-model) |
| EdgeTX mixer | one model per quad, the dial, the gate for manoeuvres and the AI | [`config/edgetx`](../config/edgetx/README.md), written by [`edgetx_models.py`](../site-tools/edgetx_models.py) | [radio](15-radio.md) |
| ELRS transmitter → receiver | 250 packets a second on 2.4 GHz | | [ExpressLRS](15-radio.md#step-4-expresslrs-and-binding) |
| Flight controller | Betaflight compares what is wanted with the gyro and drives four motors | [`config/`](../config) per quad | [signal flow](23-signal-flow.md#control-path-step-by-step) |
| ESC, motors, props | the slowest step: 24 ms on the Velox, 40 ms on the whoop until they have changed speed | | [flight model](34-ai-pilot.md#the-flight-model) |

## Follow a picture (orange)

| Station | What happens | Files | More |
|---|---|---|---|
| Camera → OSD | the flight controller writes battery, mode and timer into the analog picture | [`osd-layout.txt`](../config/shared/osd-layout.txt) | [video](17-video.md) |
| Video transmitter → Skydroid | 5.8 GHz at 25 mW; the receiver turns up as a USB camera | | [channel](17-video.md#finding-the-channel-on-the-skydroid) |
| Phone, PC, Quest 2 | for the eyes | [`fpv_view.py`](../tools/fpv_view.py), [`low_latency_video.ps1`](../tools/low_latency_video.ps1) | [Quest](18-mixed-reality-quest.md) |
| Browser | for the AI, 59 ms after the camera | [`live_telemetry.html`](../tools/live_telemetry.html) | [ground station](30-ground-station.md) |

## Follow what the quad reports (green)

| Station | What happens | Files | More |
|---|---|---|---|
| Sensors → flight controller → radio | battery, link, attitude, on the 5" quads also the position | | [telemetry](15-radio.md#step-6-telemetry-alarms-and-callouts) |
| Speaker | "battery low", "angle mode", "link" | | [callouts](15-radio.md#flight-mode-callouts) |
| Script → USB → bridge | the radio passes it on to the PC | [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua), [`live_telemetry.py`](../tools/live_telemetry.py) | [connection](30-ground-station.md#without-python-open-the-page-directly) |
| Cockpit, flight line, recording | display, map, warnings, where it will be in a moment, replay | [`live_telemetry.html`](../tools/live_telemetry.html) | [Live tab](30-ground-station.md#what-the-live-tab-shows) |

## Follow the AI (magenta)

| Station | What happens | Script in the page | More |
|---|---|---|---|
| Sees | finds a colour, a marked object, or gates of any colour | `gs-copilot` | [gate eye](34-ai-pilot.md#the-gate-eye) |
| Names | cars, people and more, each with a number; for the pilot's eyes, the AI does not use it yet (on the poster: *Finds and counts*) | `gs-detect`, `gs-dji` | [object detection](40-object-detection.md) |
| Remembers | where the gates stand and where it is itself, how the wind pushes; or the picture it has to hold | `gs-memory`, `gs-place`, `gs-hold` | [gate memory](34-ai-pilot.md#gate-memory), [own place](34-ai-pilot.md#own-place-from-the-picture), [hold position](34-ai-pilot.md#hold-position-on-the-whoop) |
| Decides | rules, a trained network or hold position; on the pipe tracks a line it knows; an LLM may give orders | `gs-copilot`, `gs-line`, [`mcp_server.py`](../tools/mcp_server.py) | [AI control](34-ai-pilot.md), [LLM](34-ai-pilot.md#stage-6-an-llm-on-top) |
| Limits | 30 %, slow changes, lets go when the picture stands still or a stick moves | `gs-copilot`, [`ai_bridge.py`](../tools/ai_bridge.py) | [safety rules](34-ai-pilot.md#safety-rules-all-stages) |
| Bridge | to vJoy for Liftoff, or as lines over USB to the script in the radio | [`ai_bridge.py`](../tools/ai_bridge.py), [`mnvr.lua`](../config/edgetx/SCRIPTS/TELEMETRY/mnvr.lua) | [Liftoff](34-ai-pilot.md#stage-2-liftoff-with-the-vjoy-bridge), [real quad](34-ai-pilot.md#stage-3-the-real-quad-through-the-radio) |

## Follow what it learns (grey)

| Station | What happens | Files | More |
|---|---|---|---|
| Blackbox → reading the logs | every flight is recorded on board | [`tuning_report.py`](../tools/tuning_report.py), Blackbox tab | [flight logs](36-meteor75-flight-log-2026-12-29.md) |
| Flight model | thrust, motor lag and battery sag out of the logs | [`flight_model.py`](../tools/flight_model.py) | [numbers](34-ai-pilot.md#the-flight-model) |
| Training | networks copy a teacher in simulators built from that model | [`ai/`](../ai/README.md) | [training](34-ai-pilot.md#stage-5-mini-simulator-and-training) |
| Networks | Angle, Acro, cube, late sticks, gate eye | [`ai/models`](../ai/models) | [what they can do](37-test-results.md) |

The poster is drawn by [`site-tools/diagrams/system_map.py`](../site-tools/diagrams/system_map.py); change it there.

---

<sub>[Overview](../README.md#how-this-repo-is-organised) · [Test results: what is measured, with pictures](37-test-results.md) →</sub>
