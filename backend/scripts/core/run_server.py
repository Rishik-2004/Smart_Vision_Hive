"""CLI Server Launcher for SmartVision Backend Service."""

import uvicorn
import sys
from pathlib import Path

# Add src to path
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "smartvision" / "__init__.py").exists())))

from smartvision.core.api import app


def main():
    print("\n[SmartVision Backend] Launching REST Service on http://127.0.0.1:8000 ...")
    uvicorn.run("smartvision.core.api:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
