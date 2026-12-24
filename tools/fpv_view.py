#!/usr/bin/env python3
"""
Shows the FPV feed from the Skydroid UVC receiver with a frame-rate counter.
Starting point for OpenCV object detection.

Usage:
    pip install opencv-python
    python fpv_view.py --device 1      # try index 0, 1 or 2
Press q to quit, s to save a snapshot.
"""
import argparse
import time

import cv2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", type=int, default=1)
    a = ap.parse_args()

    # DirectShow on Windows usually has the lowest latency
    cap = cv2.VideoCapture(a.device, cv2.CAP_DSHOW) if hasattr(cv2, "CAP_DSHOW") else cv2.VideoCapture(a.device)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    if not cap.isOpened():
        raise SystemExit(f"Video device {a.device} not found")

    last, fps = time.time(), 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            continue
        now = time.time()
        fps = 0.9 * fps + 0.1 / max(now - last, 1e-6)
        last = now
        cv2.putText(frame, f"{fps:4.1f} fps", (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("FPV", frame)
        k = cv2.waitKey(1) & 0xFF
        if k == ord("q"):
            break
        if k == ord("s"):
            cv2.imwrite(f"frame_{int(now)}.png", frame)
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
