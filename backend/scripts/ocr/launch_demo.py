"""Convenience launcher for the SmartVision OCR interactive demo."""

import sys
from pathlib import Path

# Add project src directory to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
import sys as _sys, pathlib as _pl; _sys.path.insert(0, str(next(p for p in _pl.Path(__file__).resolve().parents if (p / "smartvision" / "__init__.py").exists())))

from smartvision.ocr.demo.server import main

if __name__ == "__main__":
    main()
