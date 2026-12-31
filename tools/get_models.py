#!/usr/bin/env python3
"""Get the detection models for the ground station page and tools/detect.py, into the folder models/ next to this file.

  python tools/get_models.py                    # COCO: YOLO11n, 11 MB, 80 everyday things seen from the side (the page can also fetch this one itself)
  python tools/get_models.py visdrone           # VisDrone: YOLO11m, 80 MB, traffic and people seen from above. Needs: pip install ultralytics huggingface_hub
  python tools/get_models.py visdrone --repo erbayat/yolov11n-visdrone     # smaller and faster, finds less
  python tools/get_models.py visdrone --imgsz 960                          # better for small objects, slower

The models are not in this repo, because they have licences of their own: the weights come from Ultralytics YOLO (AGPL-3.0), the VisDrone data is for
non-commercial research (CC BY-NC-SA 3.0). For your own flights at home that is fine; read both before you publish or sell something made with them.
"""
import argparse, shutil, sys, urllib.request
from pathlib import Path

TO = Path(__file__).resolve().parent / 'models'
COCO = 'https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.onnx'


def coco():
    f = TO / 'yolo11n.onnx'
    if f.is_file():
        print(f'already there: {f}')
        return
    print(f'downloading {COCO}')
    with urllib.request.urlopen(urllib.request.Request(COCO, headers={'User-Agent': 'fpv-ground-station'}), timeout=60) as r, open(f.with_suffix('.part'), 'wb') as out:
        size, done = int(r.headers.get('Content-Length') or 0), 0
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            out.write(b)
            done += len(b)
            print(f'\r  {done / 1e6:.1f} of {size / 1e6:.1f} MB', end='', flush=True)
    print()
    if size and done != size:
        sys.exit('download broken off, start again')
    f.with_suffix('.part').replace(f)
    print(f'ready: {f}')


def visdrone(repo, file, imgsz):
    try:
        from huggingface_hub import hf_hub_download
        from ultralytics import YOLO
    except ImportError:
        sys.exit('Needs once: pip install ultralytics huggingface_hub')
    print(f'downloading {repo}/{file} from huggingface.co')
    try:
        weights = hf_hub_download(repo_id=repo, filename=file)
    except Exception as e:
        sys.exit(f'Download failed: {e}\nLook for "visdrone yolo11" on huggingface.co and pass --repo and --file.')
    model = YOLO(weights)
    print('knows:', ', '.join(model.names.values()))
    shutil.move(model.export(format='onnx', imgsz=imgsz, simplify=True, dynamic=False), TO / 'visdrone.onnx')
    print(f'ready: {TO / "visdrone.onnx"}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('model', nargs='?', choices=['coco', 'visdrone'], default='coco')
    ap.add_argument('--repo', default='dronefreak/visdrone-yolov11m', help='Hugging Face repo with VisDrone weights')
    ap.add_argument('--file', default='best.pt')
    ap.add_argument('--imgsz', type=int, default=640, help='input size, 640 or 960')
    a = ap.parse_args()
    TO.mkdir(exist_ok=True)
    coco() if a.model == 'coco' else visdrone(a.repo, a.file, a.imgsz)
