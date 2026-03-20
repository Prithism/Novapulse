"""Pydantic models for WebSocket messages."""
from pydantic import BaseModel
from typing import Optional


class VitalsOutput(BaseModel):
    """Sent from server to client every frame."""
    # Green tier
    bpm: Optional[float] = None
    bpm_confidence: str = "low"
    bpm_ready: bool = False
    stress_label: str = "Measuring..."
    stress_color: str = "#6B7280"
    stress_score: int = 50
    stress_ready: bool = False
    autonomic_label: str = "Measuring..."
    autonomic_bar: float = 0.5
    autonomic_description: str = ""
    autonomic_ready: bool = False

    # Yellow tier
    blink_rate: Optional[float] = None
    blink_ready: bool = False
    fatigue_label: str = "Measuring..."
    fatigue_color: str = "#6B7280"
    fatigue_ready: bool = False
    cni_score: Optional[int] = None
    cni_grade: str = "-"
    cni_label: str = "Measuring..."
    cni_color: str = "#6B7280"
    cni_breakdown: dict = {}
    cni_ready: bool = False
    perfusion_value: Optional[float] = None
    perfusion_label: str = "Measuring..."
    perfusion_color: str = "#6B7280"
    perfusion_bar: float = 0.5
    perfusion_ready: bool = False

    # Meta
    signal_quality: int = 0
    quality_label: str = "Waiting..."
    seconds_of_data: float = 0.0
    is_any_ready: bool = False
    face_detected: bool = False
    processing_time_ms: float = 0.0
    face_detection_rate: float = 0.0
    filtered_signal: list = []
    is_synthetic: bool = False

    # Session
    session_duration: float = 0.0
    total_frames: int = 0


class FrameInput(BaseModel):
    """Received from client — one video frame."""
    frame_b64: str          # base64 encoded JPEG
    is_synthetic: bool = False
    frame_index: int = 0


class SessionConfig(BaseModel):
    """Sent by client to start/configure session."""
    fps: int = 30
    buffer_seconds: int = 10
    input_mode: str = "webcam"  # webcam / synthetic