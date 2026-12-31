#!/usr/bin/env python3
"""The spoken files of our own for the Pocket (SOUNDS/en): written when the website or the packages are built, never stored in the repo.

  python site-tools/sounds.py DIR        (needs espeak-ng and numpy; without espeak-ng it writes nothing and says so)
Everything else the radio says comes from the standard English EdgeTX voice pack on its card.
"""
import io, shutil, subprocess, sys, wave
from pathlib import Path

# file name (at most 6 letters, EdgeTX) -> what it says
SAY = {'batwrn': 'battery low', 'plland': 'please land', 'telok': 'telemetry okay', 'telnok': 'no telemetry', 'crash': 'crash alarm', 'notarm': 'not armed'}
RATE = 16000                                                          # like the standard voice: 16 bit, mono, 16 kHz


def speak(text):
    import numpy as np
    w = wave.open(io.BytesIO(subprocess.run(['espeak-ng', '-v', 'en-us', '-s', '150', '--stdout', text], capture_output=True, check=True).stdout))
    x = np.frombuffer(w.readframes(-1), np.int16).astype(float) / 32768; loud = np.flatnonzero(abs(x) > 0.01); x = x[max(0, loud[0] - 200):loud[-1] + 1500]
    x = np.interp(np.arange(0, len(x) - 1, w.getframerate() / RATE), np.arange(len(x)), x); x = np.tanh(x * 0.28 / max(1e-3, (x ** 2).mean() ** 0.5)); x *= 0.9 / abs(x).max()          # as loud as the standard voice
    b = io.BytesIO(); o = wave.open(b, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(RATE); o.writeframes((x * 32767).astype('<i2').tobytes()); o.close(); return b.getvalue()


def files():
    """name -> bytes, empty without espeak-ng"""
    return {f'{k}.wav': speak(t) for k, t in SAY.items()} if shutil.which('espeak-ng') else {}


if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); F = files()
    for k, b in F.items():
        (out / k).write_bytes(b); print(k, len(b) // 1024, 'KB', SAY[k[:-4]])
    if not F:
        print('espeak-ng is not installed: no sounds written')
