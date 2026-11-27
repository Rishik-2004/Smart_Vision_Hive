"""Usage: python -m smartvision "what medicine is this" [--demo-frames] [--lang te] [--speak]"""
import argparse
import sys

import cv2
import numpy as np

from . import SmartVisionApp


def demo_frames():
    base = np.full((350, 550, 3), 220, dtype=np.uint8)
    cv2.rectangle(base, (100, 80), (450, 270), (180, 180, 190), -1)
    cv2.putText(base, "PARACETAMOL 500 MG", (130, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20, 20, 20), 2)
    return [cv2.GaussianBlur(base, (k, k), 0) for k in (1, 3, 5)]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("command", help="text command, or path to a .wav with --audio")
    ap.add_argument("--audio", action="store_true")
    ap.add_argument("--demo-frames", action="store_true")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--speak", action="store_true")
    a = ap.parse_args()
    app = SmartVisionApp(language=a.lang, speak=a.speak)
    frames = demo_frames() if a.demo_frames else None
    r = app.handle_audio(a.command, frames) if a.audio else app.handle_text(a.command, frames)
    print(r)


if __name__ == "__main__":
    main()
