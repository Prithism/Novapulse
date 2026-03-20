"""Feature extraction from processed PPG signals."""

import numpy as np
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class FeatureVector:
    """All features extracted by the model for ONE time window."""
    
    # ── GREEN TIER FEATURES ─────────────────────────────
    # Heart Rate
    bpm: Optional[float] = None
    bpm_confidence: str = "low"      # "low"/"medium"/"high"
    bpm_ready: bool = False
    
    # Cardiac Stress
    rmssd: Optional[float] = None
    stress_label: str = "Measuring..."
    stress_color: str = "#6B7280"
    stress_score: int = 50           # 0=relaxed, 100=stressed
    stress_ready: bool = False
    
    # Autonomic Balance
    autonomic_label: str = "Measuring..."
    autonomic_bar: float = 0.5       # 0=parasympathetic, 1=sympathetic
    autonomic_description: str = ""
    autonomic_ready: bool = False
    
    # ── YELLOW TIER FEATURES ────────────────────────────
    # Blink Rate
    blink_rate: Optional[float] = None   # blinks per minute
    blink_ready: bool = False
    
    # Fatigue
    fatigue_label: str = "Measuring..."
    fatigue_color: str = "#6B7280"
    fatigue_score: int = 50
    fatigue_ready: bool = False
    
    # CNI Score
    cni_score: Optional[int] = None
    cni_grade: str = "-"
    cni_label: str = "Measuring..."
    cni_color: str = "#6B7280"
    cni_breakdown: dict = field(default_factory=dict)
    cni_ready: bool = False
    
    # Perfusion Index
    perfusion_value: Optional[float] = None
    perfusion_label: str = "Measuring..."
    perfusion_color: str = "#6B7280"
    perfusion_bar: float = 0.5
    perfusion_ready: bool = False
    
    # ── DISPLAY HELPERS ─────────────────────────────────
    signal_quality: int = 0
    quality_label: str = "Waiting..."
    seconds_of_data: float = 0.0
    is_any_ready: bool = False        # True if at least BPM is ready
    
    # Raw signal for chart display
    filtered_signal_for_chart: list = field(default_factory=list)


class FeatureExtractor:
    """Extracts all features from SignalState."""
    
    def __init__(self):
        """No state — pure functions, stateless."""
        pass
    
    def extract_all(self, signal_state) -> FeatureVector:
        """
        MAIN METHOD.
        Takes SignalState → returns FeatureVector with all features.
        This is what NovaPulseModel calls after each signal update.
        """
        fv = FeatureVector()
        
        # Copy quality info
        fv.signal_quality = signal_state.signal_quality
        fv.quality_label = signal_state.quality_label
        fv.seconds_of_data = signal_state.seconds_of_data
        fv.filtered_signal_for_chart = signal_state.green_filtered[-90:] if signal_state.green_filtered else []
        
        if not signal_state.is_ready:
            return fv
        
        # Extract each feature group
        self._extract_bpm(signal_state, fv)
        self._extract_stress_and_autonomic(signal_state, fv)
        self._extract_blink_and_fatigue(signal_state, fv)
        self._extract_cni(fv)
        self._extract_perfusion(signal_state, fv)
        
        fv.is_any_ready = fv.bpm_ready
        return fv
    
    def _extract_bpm(self, state, fv):
        """Calculate BPM from peak count."""
        try:
            peaks = state.peak_indices
            if len(peaks) < 2:
                return
            
            window_secs = state.seconds_of_data
            if window_secs <= 0:
                return
            
            bpm = 60.0 * len(peaks) / window_secs
            if not (40 <= bpm <= 200):
                return
            
            fv.bpm = round(bpm, 1)
            fv.bpm_ready = True
            
            # Confidence based on peak regularity
            if len(state.rr_intervals_ms) >= 3:
                rr = np.array(state.rr_intervals_ms)
                cv = rr.std() / (rr.mean() + 1e-6)
                if cv < 0.10:
                    fv.bpm_confidence = "high"
                elif cv < 0.25:
                    fv.bpm_confidence = "medium"
                else:
                    fv.bpm_confidence = "low"
        except Exception:
            pass
    
    def _extract_stress_and_autonomic(self, state, fv):
        """RMSSD → cardiac stress + autonomic balance."""
        try:
            rr = state.rr_intervals_ms
            if len(rr) < 2:
                return
            
            rr_arr = np.array(rr)
            diffs = np.diff(rr_arr)
            rmssd = float(np.sqrt(np.mean(diffs ** 2)))
            fv.rmssd = round(rmssd, 2)
            
            # ── CARDIAC STRESS ──
            fv.stress_ready = True
            if rmssd > 40:
                fv.stress_label = "🟢 Relaxed"
                fv.stress_color = "#10B981"
                fv.stress_score = max(0, int(20 - (rmssd-40)*0.5))
            elif rmssd > 20:
                fv.stress_label = "🟡 Moderate"
                fv.stress_color = "#F59E0B"
                fv.stress_score = int(50 + (40-rmssd))
            else:
                fv.stress_label = "🔴 Stressed"
                fv.stress_color = "#EF4444"
                fv.stress_score = min(100, int(80 + (20-rmssd)*2))
            
            # ── AUTONOMIC BALANCE (same RMSSD, different framing) ──
            fv.autonomic_ready = True
            if rmssd > 50:
                fv.autonomic_label = "😴 Parasympathetic"
                fv.autonomic_bar = 0.15
                fv.autonomic_description = "Rest & digest mode dominant"
            elif rmssd > 35:
                fv.autonomic_label = "⚖️ Balanced"
                fv.autonomic_bar = 0.35
                fv.autonomic_description = "Good autonomic regulation"
            elif rmssd > 20:
                fv.autonomic_label = "⚖️ Balanced"
                fv.autonomic_bar = 0.50
                fv.autonomic_description = "Normal sympathovagal balance"
            elif rmssd > 10:
                fv.autonomic_label = "⚡ Sympathetic"
                fv.autonomic_bar = 0.70
                fv.autonomic_description = "Fight-or-flight mildly active"
            else:
                fv.autonomic_label = "⚡ High Sympathetic"
                fv.autonomic_bar = 0.90
                fv.autonomic_description = "Stress response activated"
        except Exception:
            pass
    
    def _extract_blink_and_fatigue(self, state, fv):
        """Blink rate + fatigue from eye state."""
        try:
            # Need at least 10 seconds of blink data
            if state.seconds_of_data < 10:
                return
            
            n_blinks = len(state.blink_timestamps)
            elapsed = min(state.seconds_of_data, 60.0)
            if elapsed <= 0:
                return
            
            bpm_blink = (n_blinks / elapsed) * 60
            fv.blink_rate = round(bpm_blink, 1)
            fv.blink_ready = True
            
            # ── FATIGUE ──
            fv.fatigue_ready = True
            if bpm_blink > 25:
                fv.fatigue_label = "⚡ Eye Strain"
                fv.fatigue_color = "#EF4444"
                fv.fatigue_score = 80
            elif bpm_blink > 12:
                fv.fatigue_label = "✅ Normal"
                fv.fatigue_color = "#10B981"
                fv.fatigue_score = 15
            elif bpm_blink > 5:
                fv.fatigue_label = "😴 Fatigued"
                fv.fatigue_color = "#F59E0B"
                fv.fatigue_score = 65
            else:
                fv.fatigue_label = "⚠️ Very Tired"
                fv.fatigue_color = "#DC2626"
                fv.fatigue_score = 90
        except Exception:
            pass
    
    def _extract_cni(self, fv):
        """CNI Score from BPM + RMSSD + blink rate."""
        try:
            # Need at least BPM and stress
            if not (fv.bpm_ready and fv.stress_ready):
                return
            
            # Normalize each component to [0, 1]
            hr_norm = self._normalize_hr(fv.bpm)
            hrv_norm = self._normalize_hrv(fv.rmssd)
            blink_norm = self._normalize_blink(fv.blink_rate)
            
            # Weighted formula from the image
            # 0.4×HR_norm + 0.4×HRV_norm + 0.2×blink_norm
            raw = 0.4 * hr_norm + 0.4 * hrv_norm + 0.2 * blink_norm
            score = int(round(raw * 100))
            score = max(0, min(100, score))
            
            fv.cni_score = score
            fv.cni_ready = True
            fv.cni_breakdown = {
                "hr_contribution": round(0.4 * hr_norm * 100, 1),
                "hrv_contribution": round(0.4 * hrv_norm * 100, 1),
                "blink_contribution": round(0.2 * blink_norm * 100, 1)
            }
            
            if score >= 80:
                fv.cni_grade = "A"
                fv.cni_label = "🌟 Excellent"
                fv.cni_color = "#10B981"
            elif score >= 60:
                fv.cni_grade = "B"
                fv.cni_label = "✅ Good"
                fv.cni_color = "#0D9488"
            elif score >= 40:
                fv.cni_grade = "C"
                fv.cni_label = "⚠️ Moderate"
                fv.cni_color = "#F59E0B"
            else:
                fv.cni_grade = "D"
                fv.cni_label = "🔴 Low"
                fv.cni_color = "#EF4444"
        except Exception:
            pass
    
    def _extract_perfusion(self, state, fv):
        """Perfusion Index from R/G ratio."""
        try:
            if not state.red_signal or not state.green_signal:
                return
            
            mean_red = np.mean(state.red_signal[-30:])
            mean_green = np.mean(state.green_signal[-30:])
            if mean_green < 1:
                return
            
            pi = mean_red / mean_green
            fv.perfusion_value = round(float(pi), 3)
            fv.perfusion_ready = True
            
            if pi > 1.3:
                fv.perfusion_label = "⚡ High"
                fv.perfusion_color = "#10B981"
                fv.perfusion_bar = 0.9
            elif pi >= 0.9:
                fv.perfusion_label = "✅ Normal"
                fv.perfusion_color = "#0D9488"
                fv.perfusion_bar = 0.6
            elif pi >= 0.6:
                fv.perfusion_label = "⚠️ Low"
                fv.perfusion_color = "#F59E0B"
                fv.perfusion_bar = 0.3
            else:
                fv.perfusion_label = "❌ Very Low"
                fv.perfusion_color = "#EF4444"
                fv.perfusion_bar = 0.1
        except Exception:
            pass
    
    def _normalize_hr(self, bpm):
        if bpm is None:
            return 0.5
        if bpm <= 70:
            v = (bpm - 40) / 30.0
        else:
            v = (130 - bpm) / 60.0
        return max(0.0, min(1.0, v))
    
    def _normalize_hrv(self, rmssd):
        if rmssd is None:
            return 0.5
        return min(1.0, max(0.0, rmssd / 60.0))
    
    def _normalize_blink(self, blink_rate):
        if blink_rate is None:
            return 0.5
        if blink_rate <= 17.5:
            v = (blink_rate - 5) / 12.5
        else:
            v = (35 - blink_rate) / 17.5
        return max(0.0, min(1.0, v))


if __name__ == "__main__":
    from signal_processor import SignalState
    import numpy as np
    
    extractor = FeatureExtractor()
    
    # Build a realistic SignalState
    fps = 30
    t = np.linspace(0, 10, 300)
    sig = np.sin(2 * np.pi * 1.2 * t)
    
    state = SignalState(
        is_ready=True,
        seconds_of_data=10.0,
        green_signal=(sig * 5 + 150).tolist(),
        red_signal=(sig * 4.5 + 135).tolist(),
        green_normalized=sig.tolist(),
        green_filtered=sig.tolist(),
        peak_indices=list(range(25, 300, 25)),
        rr_intervals_ms=[833.0, 827.0, 841.0, 820.0, 835.0],
        blink_count=8,
        blink_timestamps=[float(i) for i in range(8)],
        signal_quality=85,
        quality_label="Good"
    )
    
    fv = extractor.extract_all(state)
    
    print(f"BPM: {fv.bpm} ({fv.bpm_confidence} confidence)")
    print(f"RMSSD: {fv.rmssd}ms → {fv.stress_label}")
    print(f"Autonomic: {fv.autonomic_label} (bar={fv.autonomic_bar})")
    print(f"Blink Rate: {fv.blink_rate}/min → {fv.fatigue_label}")
    print(f"CNI Score: {fv.cni_score} ({fv.cni_grade}) → {fv.cni_label}")
    print(f"Perfusion: {fv.perfusion_value} → {fv.perfusion_label}")
    print("✅ FeatureExtractor ready!")
