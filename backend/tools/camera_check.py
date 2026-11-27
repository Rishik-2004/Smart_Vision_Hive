"""Live webcam medicine check.

    python backend/tools/camera_check.py [--camera 0] [--lang en] [--speak] [--probe]

Preview window: SPACE = capture a burst and verify, Q/ESC = quit.
--probe only checks that the camera opens (no window, no pipeline).
"""
import argparse
import sys
import time
from pathlib import Path

import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "smartvision" / "__init__.py").exists())))

import cv2  # noqa: E402


def open_camera(index):
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # DirectShow is the reliable backend on Windows
    if not cap.isOpened():
        cap = cv2.VideoCapture(index)
    return cap


def grab_burst(cap, n=6, gap=0.12):
    frames = []
    for _ in range(n):
        ok, f = cap.read()
        if ok:
            frames.append(f)
        time.sleep(gap)
    return frames


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--lang", default="en")
    ap.add_argument("--speak", action="store_true")
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()

    cap = open_camera(a.camera)
    if not cap.isOpened():
        print(f"Cannot open camera {a.camera}. Close other apps using it, check Windows camera "
              "privacy settings, or try --camera 1.")
        return 1
    for _ in range(10):  # let auto-exposure settle
        cap.read()
    ok, frame = cap.read()
    if not ok:
        print("Camera opened but returned no frames.")
        return 1
    print(f"Camera {a.camera} OK: {frame.shape[1]}x{frame.shape[0]}")
    if a.probe:
        cap.release()
        return 0

    win = "SmartVision - SPACE to check, Q to quit"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)  # keep above other windows
    print("Preview window opened (check your taskbar if you can't see it).")
    print("Hold the medicine steady. SPACE = check, Q = quit.")
    app = None
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        cv2.imshow(win, frame)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        if key == ord(" "):
            print("Capturing...")
            frames = grab_burst(cap)
            if app is None:
                print("Loading models (first time takes a while)...")
                import smartvision  # loads torch first, wires module paths
                app = smartvision.SmartVisionApp(language=a.lang, speak=a.speak)
            cv2.imwrite(str(Path(__file__).resolve().parent.parent / "last_capture.jpg"), frames[-1])
            r = app.check_medicine(frames, "what is this medicine")
            print(f"[{r.status}] safe={r.is_safe}\n  {r.text}")
            if r.text_te:
                print(f"  {r.text_te}")
            if r.audio_file:
                print(f"  audio: {r.audio_file}")
    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
