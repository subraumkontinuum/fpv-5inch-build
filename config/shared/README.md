# Shared configuration (both quads)

| File | Content |
|---|---|
| `base-both-quads.txt` | Betaflight base, **very tame by default**: modes, failsafe, beginner feel (50 % throttle, 30° tilt, calm rates), battery alarms. Paste after the quad-specific hardware setup |
| `radio-taming-unlock.txt` | Hands the taming to the radio: throttle limit off, full rates, `thr_mid = 19`. Paste only once the taming dial works |
| `osd-layout.txt` | OSD layout v2, paste after the base file |
| `blackbox-test.txt` | Test flights: blackbox at 1/2 (4 kHz) with `debug_mode = GYRO_SCALED` for noise analysis; paste, then erase the flash |

Speed and feel are changed only on the radio ([radio](../../docs/15-radio.md)).
