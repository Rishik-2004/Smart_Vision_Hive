"""SmartVision: one package for the whole assistive smart-glasses system.

    smartvision.asr          speech -> text + intent spotting
    smartvision.tts          text -> speech
    smartvision.llm          safety-guarded assistant
    smartvision.ocr          label text detection + recognition
    smartvision.vision       package detection / classification
    smartvision.video        blur / glare filtering, keyframe selection
    smartvision.translation  te <-> hi <-> en medical translation
    smartvision.core         verification, scheduler, alerts, location, REST API
    smartvision.hardware     glasses controller, HUD, power manager
    smartvision.app          SmartVisionApp: command -> intent -> right module
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # backend/

# Windows: torch must load before paddle, otherwise torch's DLLs fail (WinError 127).
try:
    import torch  # noqa: F401
except Exception:
    pass

from .app import SmartVisionApp, AppReply  # noqa: E402

__all__ = ["SmartVisionApp", "AppReply", "ROOT"]
