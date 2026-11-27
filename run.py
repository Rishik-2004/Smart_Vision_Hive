"""Start SmartVision: backend API + frontend caregiver portal on one port.

    python run.py                 # http://localhost:8000
    python run.py --port 9000
    python run.py --cli "when should i take my medicine"
"""
import argparse
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent
sys.path.insert(0, str(APP / "backend"))  # exposes the `smartvision` orchestrator + module paths

import smartvision  # noqa: E402,F401  (adds every module's src/ to sys.path)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="SmartVision launcher")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--cli", metavar="COMMAND", help="run one text command instead of the server")
    ap.add_argument("--lang", default="en")
    args = ap.parse_args()

    if args.cli:
        print(smartvision.SmartVisionApp(language=args.lang).handle_text(args.cli))
        return

    import uvicorn
    from smartvision.core.api import app
    print(f"SmartVision portal: http://{args.host}:{args.port}  |  API docs: /docs")
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
