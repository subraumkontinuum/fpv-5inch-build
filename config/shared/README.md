# Shared configuration (both quads)

| File | Content |
|---|---|
| `base-both-quads.txt` | Betaflight base, **very tame by default**: modes, failsafe, beginner feel (50 % throttle, 30° tilt, calm rates), battery alarms. Paste after the quad-specific hardware setup |
| `radio-stages-unlock.txt` | Hands the taming to the radio: throttle limit off, full rates, `thr_mid = 19`. Paste only once the five radio stages work |
| `osd-layout.txt` | OSD layout v2, paste after the base file |

Speed and feel are changed only on the radio ([radio](../../docs/15-radio.md)).
