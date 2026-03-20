export interface VitalsData {
  // Green tier
  bpm: number | null;
  bpm_confidence: 'low' | 'medium' | 'high';
  bpm_ready: boolean;
  stress_label: string;
  stress_color: string;
  stress_score: number;
  stress_ready: boolean;
  autonomic_label: string;
  autonomic_bar: number;
  autonomic_description: string;
  autonomic_ready: boolean;

  // Yellow tier
  blink_rate: number | null;
  blink_ready: boolean;
  fatigue_label: string;
  fatigue_color: string;
  fatigue_ready: boolean;
  cni_score: number | null;
  cni_grade: string;
  cni_label: string;
  cni_color: string;
  cni_breakdown: {
    hr_contribution: number;
    hrv_contribution: number;
    blink_contribution: number;
  };
  cni_ready: boolean;
  perfusion_value: number | null;
  perfusion_label: string;
  perfusion_color: string;
  perfusion_bar: number;
  perfusion_ready: boolean;

  // Meta
  signal_quality: number;
  quality_label: string;
  seconds_of_data: number;
  is_any_ready: boolean;
  face_detected: boolean;
  processing_time_ms: number;
  face_detection_rate: number;
  filtered_signal: number[];
  is_synthetic: boolean;

  // Session
  session_duration: number;
  total_frames: number;
}

export const defaultVitals: VitalsData = {
  bpm: null,
  bpm_confidence: 'low',
  bpm_ready: false,
  stress_label: 'Measuring...',
  stress_color: '#6B7280',
  stress_score: 50,
  stress_ready: false,
  autonomic_label: 'Measuring...',
  autonomic_bar: 0.5,
  autonomic_description: '',
  autonomic_ready: false,
  blink_rate: null,
  blink_ready: false,
  fatigue_label: 'Measuring...',
  fatigue_color: '#6B7280',
  fatigue_ready: false,
  cni_score: null,
  cni_grade: '-',
  cni_label: 'Measuring...',
  cni_color: '#6B7280',
  cni_breakdown: {
    hr_contribution: 0,
    hrv_contribution: 0,
    blink_contribution: 0,
  },
  cni_ready: false,
  perfusion_value: null,
  perfusion_label: 'Measuring...',
  perfusion_color: '#6B7280',
  perfusion_bar: 0.5,
  perfusion_ready: false,
  signal_quality: 0,
  quality_label: 'Waiting...',
  seconds_of_data: 0,
  is_any_ready: false,
  face_detected: false,
  processing_time_ms: 0,
  face_detection_rate: 0,
  filtered_signal: [],
  is_synthetic: false,
  session_duration: 0,
  total_frames: 0,
};