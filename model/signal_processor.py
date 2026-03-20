"""Signal processing for PPG signal extraction and analysis."""

import numpy as np
from collections import deque
from scipy.signal import butter, filtfilt, find_peaks
from dataclasses import dataclass, field
from typing import Optional, List
import time


@dataclass
class SignalState:
    """Current state of all signal buffers."""
    
    # Buffer fill info
    green_buffer_size: int = 0
    buffer_fill_pct: float = 0.0     # 0-100
    seconds_of_data: float = 0.0
    
    # Raw signals (last N samples)
    green_signal: List[float] = field(default_factory=list)
    red_signal:   List[float] = field(default_factory=list)
    
    # Processed signals
    green_normalized: List[float] = field(default_factory=list)
    green_filtered:   List[float] = field(default_factory=list)
    
    # Peak detection results
    peak_indices: List[int] = field(default_factory=list)
    rr_intervals_ms: List[float] = field(default_factory=list)
    
    # Eye state
    ear_buffer: List[float] = field(default_factory=list)
    blink_count: int = 0
    blink_timestamps: List[float] = field(default_factory=list)
    
    # Quality
    signal_quality: int = 0        # 0-100
    quality_label: str = "Waiting"
    is_ready: bool = False          # True when enough data for analysis


class SignalProcessor:
    """Maintains time-series state across frames and processes signals."""
    
    def __init__(self, fps=30, buffer_seconds=10):
        """Initialize signal processor with buffers."""
        self.fps = fps
        self.buffer_seconds = buffer_seconds
        self.min_seconds = 3   # minimum for BPM
        
        # GREEN CHANNEL BUFFER (for rPPG)
        max_samples = fps * buffer_seconds
        self.green_buf = deque(maxlen=max_samples)
        self.red_buf   = deque(maxlen=max_samples)
        
        # EYE BUFFERS
        self.ear_buf = deque(maxlen=fps * 60)      # 60 seconds
        self.blink_timestamps = deque(maxlen=300)
        
        # Blink state machine
        self.consec_below_threshold = 0
        self.blink_in_progress = False
        self.EAR_THRESHOLD = 0.21
        self.EAR_CONSEC_FRAMES = 2
        
        # Session tracking
        self.session_start = time.time()
        self.frame_count = 0
        self.frames_with_face = 0
    
    def ingest_face_data(self, face_data) -> SignalState:
        """
        Main method. Ingests one FaceData object.
        Updates all buffers. Returns current SignalState.
        Called every frame.
        """
        self.frame_count += 1
        
        if face_data.face_detected:
            self.frames_with_face += 1
        
        # GREEN + RED channel buffers
        if face_data.green_mean is not None:
            self.green_buf.append(face_data.green_mean)
        if face_data.red_mean is not None:
            self.red_buf.append(face_data.red_mean)
        
        # EYE: EAR buffer + blink detection
        if face_data.avg_ear is not None:
            self._process_ear(face_data.avg_ear)
        
        return self._build_signal_state()
    
    def _process_ear(self, ear_value):
        """Blink state machine. Updates blink count."""
        self.ear_buf.append(ear_value)
        
        if ear_value < self.EAR_THRESHOLD:
            self.consec_below_threshold += 1
            self.blink_in_progress = True
        else:
            if (self.blink_in_progress and 
                self.consec_below_threshold >= self.EAR_CONSEC_FRAMES):
                # Count this as a blink
                self.blink_timestamps.append(time.time())
                self.consec_below_threshold = 0
                self.blink_in_progress = False
    
    def _build_signal_state(self) -> SignalState:
        """Build current SignalState from buffers."""
        state = SignalState()
        
        n = len(self.green_buf)
        min_samples = self.fps * self.min_seconds
        
        state.green_buffer_size = n
        state.seconds_of_data = n / self.fps
        state.buffer_fill_pct = min(100.0, (n / min_samples) * 100)
        state.is_ready = n >= min_samples
        
        if n > 0:
            state.green_signal = list(self.green_buf)
            state.red_signal = list(self.red_buf) if self.red_buf else []
        
        if state.is_ready:
            sig = np.array(state.green_signal, dtype=float)
            std = sig.std()
            if std > 1e-9:
                state.green_normalized = ((sig - sig.mean()) / std).tolist()
                filtered = self._bandpass(state.green_normalized, self.fps)
                state.green_filtered = filtered.tolist()
                state.peak_indices, state.rr_intervals_ms = self._find_peaks_and_rr(filtered, self.fps)
        
        # Eye state
        state.ear_buffer = list(self.ear_buf)
        now = time.time()
        recent_blinks = [t for t in self.blink_timestamps if now - t <= 60]
        state.blink_count = len(recent_blinks)
        state.blink_timestamps = recent_blinks
        
        # Quality
        state.signal_quality, state.quality_label = self._assess_quality(state)
        
        return state
    
    def _bandpass(self, signal, fps, lo=0.7, hi=4.0, order=4):
        """Butterworth bandpass. Returns signal unchanged if filter fails."""
        try:
            sig = np.array(signal, dtype=float)
            if np.any(np.isnan(sig)) or np.any(np.isinf(sig)):
                return sig
            
            nyq = fps / 2.0
            lo_n, hi_n = lo/nyq, hi/nyq
            if not (0 < lo_n < hi_n < 1):
                return sig
            
            b, a = butter(order, [lo_n, hi_n], btype='band')
            if len(sig) < 3 * max(len(a), len(b)):
                return sig
            
            return filtfilt(b, a, sig)
        except Exception:
            return np.array(signal)
    
    def _find_peaks_and_rr(self, filtered_signal, fps):
        """Find peaks and compute RR intervals in ms."""
        try:
            peaks, _ = find_peaks(
                filtered_signal,
                distance=int(fps * 0.4),
                prominence=0.3
            )
            
            if len(peaks) < 2:
                return peaks.tolist(), []
            
            rr = (np.diff(peaks) / fps * 1000).tolist()
            return peaks.tolist(), rr
        except Exception:
            return [], []
    
    def _assess_quality(self, state) -> tuple:
        """Return (int 0-100, str label)."""
        if not state.is_ready:
            pct = int(state.buffer_fill_pct)
            return pct, f"Collecting... {pct}%"
        
        if len(state.peak_indices) < 2:
            return 40, "Poor — Stay still"
        
        if len(state.rr_intervals_ms) < 2:
            return 50, "Fair"
        
        rr = np.array(state.rr_intervals_ms)
        cv = rr.std() / (rr.mean() + 1e-6)
        
        if cv < 0.10: return 95, "Excellent"
        if cv < 0.20: return 80, "Good"
        if cv < 0.35: return 60, "Fair"
        return 40, "Poor — Move less"
    
    def reset(self):
        """Full reset — call at session start."""
        self.green_buf.clear()
        self.red_buf.clear()
        self.ear_buf.clear()
        self.blink_timestamps.clear()
        self.consec_below_threshold = 0
        self.blink_in_progress = False
        self.session_start = time.time()
        self.frame_count = 0
        self.frames_with_face = 0
    
    def update_fps(self, new_fps):
        """Update FPS if actual camera FPS differs from assumed."""
        self.fps = max(1, int(new_fps))


if __name__ == "__main__":
    from face_processor import FaceData
    import numpy as np
    
    sp = SignalProcessor(fps=30, buffer_seconds=10)
    
    # Simulate 300 frames of fake face data
    t = np.linspace(0, 10, 300)
    green_values = 150 + 5 * np.sin(2 * np.pi * 1.2 * t)
    
    for i, g in enumerate(green_values):
        fd = FaceData(
            face_detected=True,
            green_mean=float(g),
            red_mean=float(g * 0.9),
            avg_ear=0.28 if i % 60 != 0 else 0.15
        )
        state = sp.ingest_face_data(fd)
    
    print(f"Buffer size: {state.green_buffer_size}")
    print(f"Is ready: {state.is_ready}")
    print(f"Peaks found: {len(state.peak_indices)}")
    print(f"RR intervals: {state.rr_intervals_ms[:5]}")
    print(f"Blink count: {state.blink_count}")
    print(f"Quality: {state.signal_quality}% - {state.quality_label}")
    print("✅ SignalProcessor ready!")
