#!/usr/bin/env bash
# Train the gate network for the ground station's built-in simulator. One command, also to continue after a break:
#   ./homelab.sh                 set up, train, check, export
#   ./homelab.sh --steps 1e9     any option of learn.py
#   NAME=second ./homelab.sh     a second network next to the first
#   ./homelab.sh --world cube    the tube cube with the whoop: runs/cube/policy-cube.onnx
#   ./homelab.sh --late          for a game in another window (Liftoff): picture and sticks arrive late, runs/late/policy-late.onnx
#   ./homelab.sh --eye          the gate eye (gate_eye.py): finds gates of any colour; with --pictures ../gate-pictures/* also from the game
#   ./homelab.sh --mode acro     the network for Acro (its own name and file: runs/acro/policy-acro.onnx)
# Result: runs/<name>/policy.onnx. Put it into the page with "Load policy.onnx", or copy it to models/policy.onnx: then the page loads it by itself.
set -euo pipefail
cd "$(dirname "$0")"
WORLD=gates; MODE=angle; LATE=
case " $* " in *" --world cube "*) WORLD=cube; NAME="${NAME:-cube}" ;; *" --mode acro "*) MODE=acro; NAME="${NAME:-acro}" ;; *" --late "*) LATE=--late; NAME="${NAME:-late}" ;; *" --eye "*) NAME="${NAME:-eye}" ;; *) NAME="${NAME:-game}" ;; esac
command -v python3 >/dev/null || { echo "python3 is missing: apt install -y python3-venv"; exit 1; }
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv || { echo "apt install -y python3-venv, then run this again"; exit 1; }
fi
if [ ! -f .venv/ready ] || [ requirements.txt -nt .venv/ready ]; then
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -r requirements.txt
  touch .venv/ready
fi
.venv/bin/python - <<'PY'
import torch
if torch.cuda.is_available():
    free, total = torch.cuda.mem_get_info()
    print(f'GPU: {torch.cuda.get_device_name(0)}, {free / 2**30:.1f} of {total / 2**30:.1f} GB free')
    if free < 4 * 2**30:
        print('Less than 4 GB free: stop other models first (Strata, Ollama) or use a smaller --envs, e.g. 256')
else:
    print('No GPU visible: it trains on the CPU, slowly, and only copies the teacher. Check nvidia-smi in this container.')
PY
[ -z "${TMUX:-}${STY:-}" ] && [ -t 1 ] && echo 'Tip: run this in tmux, then it goes on when you close the window.'
if [ "${1:-}" = --eye ]; then shift; exec .venv/bin/python -W ignore gate_eye.py train --name "${NAME:-eye}" "$@"; fi
.venv/bin/python -W ignore learn.py --name "$NAME" "$@"
.venv/bin/python -W ignore learn.py --name "$NAME" --mode "$MODE" --world "$WORLD" $LATE --measure
echo "Ready: $(ls "$(pwd)/runs/$NAME/"policy*.onnx)"
