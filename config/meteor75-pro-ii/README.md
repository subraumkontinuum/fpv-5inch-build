# Meteor75 Pro II configuration

BETAFPV Meteor75 Pro II (analog, ELRS 2.4 GHz, Matrix 1S 5IN1 II, target `BETAFPVG473_V2`). Guide: [docs/33-meteor75-pro-ii.md](../../docs/33-meteor75-pro-ii.md).

| File | Content |
|---|---|
| [`setup.txt`](setup.txt) | CLI to paste after the factory backup (version 2027.01.02, easier with the [Update tab](../../docs/30-ground-station.md#quad)): shared switch layout, [Acro with its own rates](../../docs/33-meteor75-pro-ii.md#acro-the-new-settings), tame start, 1S LiHV battery limits, failsafe DROP, blackbox, craft name |
| [`betaflight-2026.6.1-diff.txt`](betaflight-2026.6.1-diff.txt) | read out right after pasting `setup.txt` (2026-12-29); later changes stand at the top of the file |
| [`stock-diff.txt`](stock-diff.txt) | the factory `diff all` of this quad (Betaflight 2026.6.1, 2026-12-29): the way back to stock |

Firmware: only BETAFPV's own firmware for the gyro on this board (the gyro varies by batch).
