"""Manages one WebSocket session per connected client."""
import asyncio
import base64
import time
import cv2
import numpy as np
from fastapi import WebSocket
import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from model import NovaPulseModel
from .schemas import VitalsOutput, SessionConfig


class VitalsSession:
    """One session per WebSocket connection."""

    def __init__(self, websocket: WebSocket):
        self.ws = websocket
        self.model = NovaPulseModel(fps=30)
        self.session_start = time.time()
        self.is_running = False
        self.frame_count = 0

    async def start(self, config: SessionConfig):
        self.model.start_session(fps=config.fps, input_mode=config.input_mode)
        self.is_running = True
        self.session_start = time.time()

    async def process_frame(self, frame_b64: str) -> VitalsOutput:
        """Decode base64 frame, run model, return output."""
        try:
            # Decode base64 JPEG to numpy BGR
            img_bytes = base64.b64decode(frame_b64)
            np_arr = np.frombuffer(img_bytes, dtype=np.uint8)
            frame_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            if frame_bgr is None:
                return VitalsOutput()

            # Run model
            output = self.model.process_frame(frame_bgr)
            self.frame_count += 1
            return self._build_vitals_output(output)

        except Exception as e:
            print(f"Frame processing error: {e}")
            return VitalsOutput()

    async def process_synthetic(self, frame_index: int) -> VitalsOutput:
        """Process synthetic frame — no webcam needed."""
        try:
            output = self.model.process_synthetic_frame(frame_index=frame_index)
            self.frame_count += 1
            return self._build_vitals_output(output)
        except Exception as e:
            print(f"Synthetic frame error: {e}")
            return VitalsOutput()

    def _build_vitals_output(self, model_output) -> VitalsOutput:
        """Convert ModelOutput to VitalsOutput schema."""
        f = model_output.features

        if f is None:
            return VitalsOutput(face_detected=model_output.display_frame is not None)

        return VitalsOutput(
            # Green
            bpm=f.bpm,
            bpm_confidence=f.bpm_confidence,
            bpm_ready=f.bpm_ready,
            stress_label=f.stress_label,
            stress_color=f.stress_color,
            stress_score=f.stress_score,
            stress_ready=f.stress_ready,
            autonomic_label=f.autonomic_label,
            autonomic_bar=f.autonomic_bar,
            autonomic_description=f.autonomic_description,
            autonomic_ready=f.autonomic_ready,

            # Yellow
            blink_rate=f.blink_rate,
            blink_ready=f.blink_ready,
            fatigue_label=f.fatigue_label,
            fatigue_color=f.fatigue_color,
            fatigue_ready=f.fatigue_ready,
            cni_score=f.cni_score,
            cni_grade=f.cni_grade,
            cni_label=f.cni_label,
            cni_color=f.cni_color,
            cni_breakdown=f.cni_breakdown,
            cni_ready=f.cni_ready,
            perfusion_value=f.perfusion_value,
            perfusion_label=f.perfusion_label,
            perfusion_color=f.perfusion_color,
            perfusion_bar=f.perfusion_bar,
            perfusion_ready=f.perfusion_ready,

            # Meta
            signal_quality=f.signal_quality,
            quality_label=f.quality_label,
            seconds_of_data=f.seconds_of_data,
            is_any_ready=f.is_any_ready,
            face_detected=model_output.frames_with_face > 0,
            processing_time_ms=model_output.processing_time_ms,
            face_detection_rate=model_output.face_detection_rate,
            filtered_signal=f.filtered_signal_for_chart,
            is_synthetic=model_output.is_synthetic,

            # Session
            session_duration=time.time() - self.session_start,
            total_frames=self.frame_count
        )

    def stop(self):
        self.is_running = False
        self.model.stop_session()