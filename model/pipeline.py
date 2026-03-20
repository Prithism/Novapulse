"""NovaPulseModel - Central model for contactless health vitals monitoring."""

import cv2
import numpy as np
import time
from dataclasses import dataclass
from typing import Optional, List
from collections import deque
from .face_processor import FaceProcessor, FaceData
from .signal_processor import SignalProcessor, SignalState
from .feature_extractor import FeatureExtractor, FeatureVector


@dataclass
class ModelOutput:
    """Everything the app needs from one call to the model."""
    
    # The features (all tiers)
    features: FeatureVector = None
    
    # The annotated camera frame (with overlays drawn)
    display_frame: np.ndarray = None
    
    # Model health
    model_healthy: bool = True
    error_message: Optional[str] = None
    error_count: int = 0
    
    # Processing metadata
    processing_time_ms: float = 0.0
    total_frames_processed: int = 0
    frames_with_face: int = 0
    face_detection_rate: float = 0.0   # % of frames with face
    
    # Source info
    fps: float = 30.0
    input_mode: str = "webcam"         # webcam / video / synthetic
    is_synthetic: bool = False


class NovaPulseModel:
    """
    The NovaPulse vitals estimation model.
    
    Usage:
        model = NovaPulseModel()
        model.start_session()
        while True:
            ret, frame = cap.read()
            output = model.process_frame(frame)
            display(output.display_frame)
            show_bpm(output.features.bpm)
            show_stress(output.features.stress_label)
            # etc.
    """
    
    def __init__(self, fps=30, buffer_seconds=10):
        """Initialize the NovaPulse model pipeline."""
        self.fps = fps
        self.buffer_seconds = buffer_seconds
        
        # Sub-components
        self.face_processor = FaceProcessor()
        self.signal_processor = SignalProcessor(fps, buffer_seconds)
        self.feature_extractor = FeatureExtractor()
        
        # Model state
        self.is_running = False
        self.session_start_time = None
        self.total_frames = 0
        self.error_count = 0
        
        # Error handling
        self.MAX_CONSECUTIVE_ERRORS = 50
        self.consecutive_errors = 0
        self.health_status = "healthy"
        self.auto_recover_attempted = False
        self.last_valid_output = None
        self.error_buffer = deque(maxlen=10)  # Last 10 errors
        
        # Feature update frequency
        self.FEATURE_UPDATE_EVERY_N_FRAMES = 30
        self.last_features = FeatureVector()
    
    def start_session(self, fps=None, input_mode="webcam"):
        """Call this before starting the frame loop."""
        if fps:
            self.fps = fps
            self.signal_processor.update_fps(fps)
            self.signal_processor.FEATURE_UPDATE_EVERY_N_FRAMES = max(1, int(fps))
        
        self.is_running = True
        self.session_start_time = time.time()
        self.total_frames = 0
        self.error_count = 0
        self.consecutive_errors = 0
        self.health_status = "healthy"
        self.auto_recover_attempted = False
        self.last_valid_output = None
        self.error_buffer.clear()
        self.signal_processor.reset()
        self.last_features = FeatureVector()
        print(f"[NovaPulseModel] Session started | FPS={self.fps} | Mode={input_mode}")
    
    def process_frame(self, frame_bgr: np.ndarray) -> ModelOutput:
        """
        MAIN METHOD. Call this for every video frame.
        
        Args:
            frame_bgr: OpenCV BGR frame (numpy array)
        
        Returns:
            ModelOutput with features + annotated display frame
        
        Never raises exceptions.
        """
        t_start = time.perf_counter()
        self.total_frames += 1
        
        try:
            # STEP 1: Face processing
            face_data = self.face_processor.process_frame(frame_bgr)
            
            # STEP 2: Signal ingestion
            signal_state = self.signal_processor.ingest_face_data(face_data)
            
            # STEP 3: Feature extraction (not every frame — expensive)
            if self.total_frames % self.FEATURE_UPDATE_EVERY_N_FRAMES == 0:
                self.last_features = self.feature_extractor.extract_all(signal_state)
            
            # STEP 4: Annotate display frame
            display_frame = self._build_display_frame(face_data, self.last_features)
            
            # STEP 5: Build output
            t_end = time.perf_counter()
            output = ModelOutput(
                features=self.last_features,
                display_frame=display_frame,
                model_healthy=True,
                processing_time_ms=round((t_end - t_start) * 1000, 2),
                total_frames_processed=self.total_frames,
                frames_with_face=self.signal_processor.frames_with_face,
                face_detection_rate=round(self.signal_processor.frames_with_face / max(1, self.total_frames) * 100, 1),
                fps=self.fps,
                input_mode=self.last_valid_output.input_mode if self.last_valid_output else "webcam",
                is_synthetic=self.last_valid_output.is_synthetic if self.last_valid_output else False,
                error_count=self.error_count
            )
            
            self.last_valid_output = output
            self.consecutive_errors = 0  # Reset on success
            return output
            
        except Exception as e:
            self.error_count += 1
            self.consecutive_errors += 1
            self.error_buffer.append({
                "frame": self.total_frames,
                "error": str(e),
                "timestamp": time.time()
            })
            
            # Error recovery
            if self.consecutive_errors > self.MAX_CONSECUTIVE_ERRORS:
                self._attempt_recovery()
            
            # Return last known good output with error flag
            fallback = ModelOutput(
                features=self.last_features,
                display_frame=self._safe_convert_frame(frame_bgr),
                model_healthy=False,
                error_message=str(e),
                total_frames_processed=self.total_frames,
                fps=self.fps,
                error_count=self.error_count
            )
            return fallback
    
    def _attempt_recovery(self):
        """Attempt to recover from repeated errors."""
        try:
            self.face_processor.reinitialize()
            self.signal_processor.reset()
            self.consecutive_errors = 0
            self.health_status = "recovered"
            self.auto_recover_attempted = True
            print("[NovaPulseModel] Recovery attempted - systems reset")
        except Exception as e:
            self.health_status = "degraded"
            print(f"[NovaPulseModel] Recovery failed: {e}")
    
    def get_health(self) -> dict:
        """Returns health status dictionary."""
        face_rate = self.last_valid_output.face_detection_rate if self.last_valid_output else 0.0
        signal_quality = self.last_features.signal_quality if self.last_features else 0
        
        if self.health_status == "recovered":
            status = "recovered"
        elif self.consecutive_errors > 5 or face_rate < 10 or signal_quality < 30:
            status = "degraded"
        else:
            status = "healthy"
        
        # Recommendation logic
        if face_rate < 10:
            recommendation = "Move face closer to camera"
        elif signal_quality < 30:
            recommendation = "Improve lighting, stay still"
        elif self.consecutive_errors > 5:
            recommendation = "Restarting internal systems..."
        else:
            recommendation = "System operating normally"
        
        return {
            "status": status,
            "consecutive_errors": self.consecutive_errors,
            "face_detection_rate": face_rate,
            "signal_quality": signal_quality,
            "recommendation": recommendation
        }
    
    def process_frame_safe(self, frame_bgr: np.ndarray) -> ModelOutput:
        """
        Wraps process_frame in a robust try/except/finally.
        Logs errors to a circular buffer (last 10 errors).
        Returns last valid output on repeated failures.
        """
        try:
            return self.process_frame(frame_bgr)
        except Exception as e:
            self.error_buffer.append({
                "frame": self.total_frames,
                "error": f"process_frame_safe exception: {str(e)}",
                "timestamp": time.time()
            })
            
            # Return last valid output if available
            if self.last_valid_output is not None:
                return self.last_valid_output
            
            # Create minimal fallback output
            return ModelOutput(
                features=FeatureVector(),
                display_frame=self._safe_convert_frame(frame_bgr),
                model_healthy=False,
                error_message=f"Critical failure: {str(e)}",
                total_frames_processed=self.total_frames,
                fps=self.fps,
                error_count=self.error_count
            )
    
    def process_synthetic_frame(self, frame_index=0) -> ModelOutput:
        """
        Generate and process a synthetic frame.
        Used when webcam is unavailable.
        Produces realistic-looking vitals.
        """
        try:
            # Generate synthetic green value
            t = frame_index / self.fps
            base_green = 150
            heartbeat = 5 * np.sin(2 * np.pi * 1.2 * t)
            breathing = 2 * np.sin(2 * np.pi * 0.25 * t)
            noise = np.random.randn() * 0.8
            green_val = base_green + heartbeat + breathing + noise
            
            # Build fake face data
            face_data = FaceData(
                face_detected=True,
                green_mean=float(green_val),
                red_mean=float(green_val * 0.92),
                blue_mean=float(green_val * 0.88),
                avg_ear=0.27 if frame_index % 90 != 0 else 0.14,
                roi_x1=200, roi_y1=100, roi_x2=440, roi_y2=280
            )
            
            # Create synthetic display frame
            synthetic_frame = self._create_synthetic_display(frame_index, green_val)
            face_data.annotated_frame = synthetic_frame
            
            # Run through signal + feature pipeline
            signal_state = self.signal_processor.ingest_face_data(face_data)
            if self.total_frames % self.FEATURE_UPDATE_EVERY_N_FRAMES == 0:
                self.last_features = self.feature_extractor.extract_all(signal_state)
            
            self.total_frames += 1
            
            output = ModelOutput(
                features=self.last_features,
                display_frame=synthetic_frame,
                model_healthy=True,
                total_frames_processed=self.total_frames,
                fps=self.fps,
                input_mode="synthetic",
                is_synthetic=True,
                error_count=self.error_count
            )
            
            self.last_valid_output = output
            return output
            
        except Exception as e:
            self.error_count += 1
            self.consecutive_errors += 1
            self.error_buffer.append({
                "frame": self.total_frames,
                "error": str(e),
                "timestamp": time.time()
            })
            
            # Return last valid output
            if self.last_valid_output is not None:
                return self.last_valid_output
            
            return ModelOutput(
                features=self.last_features,
                display_frame=np.zeros((480, 640, 3), dtype=np.uint8),
                model_healthy=False,
                error_message=str(e),
                total_frames_processed=self.total_frames,
                fps=self.fps,
                error_count=self.error_count
            )
    
    def _build_display_frame(self, face_data, features):
        """Add feature overlays to the annotated frame."""
        try:
            frame = face_data.annotated_frame
            if frame is None:
                return np.zeros((480, 640, 3), dtype=np.uint8)
            
            frame = frame.copy()
            h, w = frame.shape[:2]
            
            # BPM overlay bottom-left
            if features.bpm_ready and features.bpm:
                bpm_text = f"{features.bpm} BPM"
                cv2.putText(frame, bpm_text, (10, h-15),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,209,140), 2)
            
            # Stress overlay bottom-right
            if features.stress_ready:
                label = features.stress_label.split()[-1]
                cv2.putText(frame, label, (w-130, h-15),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 1)
            
            # Quality bar at top
            q = features.signal_quality
            bar_w = int(w * q / 100)
            cv2.rectangle(frame, (0, 0), (w, 4), (30,30,30), -1)
            color = (0,209,140) if q>70 else (255,165,0) if q>40 else (255,50,50)
            cv2.rectangle(frame, (0, 0), (bar_w, 4), color, -1)
            
            return frame
        except Exception:
            return face_data.annotated_frame or np.zeros((480,640,3), dtype=np.uint8)
    
    def _create_synthetic_display(self, frame_index, green_val):
        """Create animated synthetic camera view."""
        try:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            frame[:] = (15, 20, 35)
            
            pulse = int(3 * np.sin(2 * np.pi * 1.2 * frame_index / 30))
            skin_color = (int(green_val * 0.88), int(green_val), int(green_val * 0.92))
            cv2.ellipse(frame, (320, 240), (140+pulse, 175+pulse), 0, 0, 360, skin_color, -1)
            
            cv2.ellipse(frame, (270, 200), (20, 12), 0, 0, 360, (30,30,30), -1)
            cv2.ellipse(frame, (370, 200), (20, 12), 0, 0, 360, (30,30,30), -1)
            
            cv2.putText(frame, "SYNTHETIC", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (80,80,200), 2)
            
            cv2.rectangle(frame, (230, 140), (410, 220), (0,209,140), 2)
            
            return frame
        except Exception:
            return np.zeros((480, 640, 3), dtype=np.uint8)
    
    def _safe_convert_frame(self, frame_bgr):
        try:
            return cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        except Exception:
            return np.zeros((480, 640, 3), dtype=np.uint8)
    
    def stop_session(self):
        self.is_running = False
    
    def get_session_summary(self) -> dict:
        """Returns session statistics."""
        duration = time.time() - (self.session_start_time or time.time())
        f = self.last_features
        return {
            "duration_sec": round(duration, 1),
            "total_frames": self.total_frames,
            "face_detection_rate": self.last_valid_output.face_detection_rate if self.last_valid_output else 0.0,
            "error_count": self.error_count,
            "final_bpm": f.bpm,
            "final_stress": f.stress_label,
            "final_cni": f.cni_score,
        }


if __name__ == "__main__":
    import cv2
    print("Testing NovaPulseModel...")
    model = NovaPulseModel(fps=30, buffer_seconds=10)
    model.start_session(input_mode="synthetic")
    print("Processing 350 synthetic frames...")
    for i in range(350):
        output = model.process_synthetic_frame(frame_index=i)
        f = output.features
    
    print(f"\n{'='*40}")
    print("MODEL OUTPUT AFTER 350 FRAMES:")
    print(f"  BPM:          {f.bpm} ({f.bpm_confidence})")
    print(f"  Stress:       {f.stress_label}")
    print(f"  Autonomic:    {f.autonomic_label}")
    print(f"  Blink Rate:   {f.blink_rate}/min")
    print(f"  Fatigue:      {f.fatigue_label}")
    print(f"  CNI Score:    {f.cni_score} ({f.cni_grade})")
    print(f"  Perfusion:    {f.perfusion_label}")
    print(f"  Quality:      {f.signal_quality}% - {f.quality_label}")
    print(f"  Processing:   {output.processing_time_ms}ms/frame")
    print(f"  Face rate:    {output.face_detection_rate}%")
    print(f"{'='*40}")
    print("✅ NovaPulseModel ready!")
