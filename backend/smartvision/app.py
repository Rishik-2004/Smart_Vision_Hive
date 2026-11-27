"""Single orchestrator: voice/text command -> intent -> the right module -> spoken reply."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

import numpy as np


@dataclass
class AppReply:
    intent: str
    text: str
    text_te: Optional[str] = None
    is_safe: Optional[bool] = None
    status: str = "OK"
    audio_file: Optional[str] = None


class SmartVisionApp:
    """Lazily wires ASR, hardware pipeline, scheduler, LLM, alerts and TTS."""

    def __init__(self, language: str = "te", speak: bool = False):
        self.language = language
        self.speak = speak
        self._cache: dict = {}

    def _get(self, key, factory):
        if key not in self._cache:
            self._cache[key] = factory()
        return self._cache[key]

    # Heavy modules are imported lazily so they load only when used.
    @property
    def asr(self):
        from smartvision.asr.engine import get_asr_engine
        return self._get("asr", lambda: get_asr_engine(self.language))

    @property
    def scheduler(self):
        from smartvision.core import get_scheduler
        return self._get("sched", get_scheduler)

    @property
    def controller(self):
        from smartvision.hardware import SmartGlassesController
        return self._get("ctl", lambda: SmartGlassesController(
            patient_language=self.language, patient=self.scheduler.patient,
            synthesize_audio=self.speak))

    def handle_audio(self, audio_path: str, frames: Optional[List[np.ndarray]] = None) -> AppReply:
        res = self.asr.transcribe(audio_path)
        if not res.success:
            return AppReply("UNKNOWN", res.error_message or "Could not hear you.", status="ASR_ERROR")
        return self.handle_text(res.transcription, frames)

    def handle_text(self, text: str, frames: Optional[List[np.ndarray]] = None) -> AppReply:
        intent = self.asr.process_text_command(text).intent.value
        if intent == "EMERGENCY_HELP":
            reply = self._emergency(text)
        elif intent in ("IDENTIFY_MEDICINE", "CHECK_DOSAGE"):
            reply = self.check_medicine(frames, text)
        elif intent in ("CHECK_SCHEDULE", "READ_INSTRUCTIONS"):
            reply = self._schedule()
        else:
            reply = self._ask_llm(text)
        reply.intent = intent
        if self.speak and not reply.audio_file:
            line = reply.text_te if self.language == "te" and reply.text_te else reply.text
            reply.audio_file = self._tts(line)
        return reply

    def check_medicine(self, frames, text: str = "") -> AppReply:
        if not frames:
            return AppReply("IDENTIFY_MEDICINE", "Please show the medicine to the camera.", status="NO_FRAMES")
        try:
            r = self.controller.process_medication_check(frames, voice_query=text)
        except RuntimeError as exc:  # e.g. OCR detector packages not installed
            return AppReply("IDENTIFY_MEDICINE", f"Medicine check unavailable: {exc}", status="MODULE_UNAVAILABLE")
        return AppReply("IDENTIFY_MEDICINE", r.spoken_text, r.spoken_text_te, r.is_safe, r.status, r.audio_file)

    def _schedule(self) -> AppReply:
        due = self.scheduler.get_due_medications(datetime.now().strftime("%I:%M %p"))
        if not due:
            return AppReply("CHECK_SCHEDULE", "No medicines are due right now.")
        txt = "; ".join(f"{m.medicine_name} {m.strength} - {m.instructions}" for m in due)
        return AppReply("CHECK_SCHEDULE", f"Due now: {txt}")

    def _emergency(self, text: str) -> AppReply:
        from smartvision.core import get_alert_dispatcher
        p = self.scheduler.patient
        get_alert_dispatcher().dispatch_distress_alert(p.patient_id, p.patient_name, text)
        return AppReply("EMERGENCY_HELP", "Help is on the way. Your caregiver has been alerted.",
                        "సహాయం వస్తోంది. మీ సంరక్షకుడికి తెలియజేశాము.", status="ALERT_SENT")

    def _ask_llm(self, text: str) -> AppReply:
        from smartvision.llm.service import get_llm_service
        out = self._get("llm", get_llm_service).ask(text)
        return AppReply("GENERAL_QUERY", out["answer"], is_safe=out.get("is_safe"))

    def _tts(self, text: str) -> Optional[str]:
        from smartvision.tts.engine import get_tts_engine
        r = self._get("tts", lambda: get_tts_engine(language=self.language)).synthesize(text)
        return r.audio_path if r.success else None
