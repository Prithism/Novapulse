"""NovaPulse - Contactless Health Vitals Monitor Streamlit App."""

import streamlit as st
import cv2
import numpy as np
import time
import os
from collections import deque
import plotly.graph_objs as go
from model import NovaPulseModel, ModelOutput, FeatureVector

# Page config
st.set_page_config(
    page_title="NovaPulse 💓",
    page_icon="💓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject CSS
st.markdown("""
<style>
    :root {
        --bg-dark: #0A1628;
        --card-bg: #0F1E35;
        --text-light: #E2E8F0;
        --text-muted: #94A3B8;
        --green: #0D9488;
        --green-light: #10B981;
        --yellow: #F59E0B;
        --red: #EF4444;
    }
    
    .metric-card {
        background: var(--card-bg);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    .big-number {
        font-size: 52px;
        font-weight: 700;
        color: var(--green);
        line-height: 1;
    }
    
    .metric-label {
        color: var(--text-muted);
        font-size: 14px;
        margin-top: 8px;
    }
    
    .metric-value {
        color: var(--text-light);
        font-size: 28px;
        font-weight: 600;
    }
    
    @keyframes heartbeat {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    .heartbeat-pulse {
        animation: heartbeat 1s ease-in-out infinite;
    }
    
    .green-badge {
        background: rgba(16, 185, 129, 0.2);
        color: var(--green-light);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    .yellow-badge {
        background: rgba(245, 158, 11, 0.2);
        color: var(--yellow);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    .red-badge {
        background: rgba(239, 68, 68, 0.2);
        color: var(--red);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    .autonomic-bar {
        height: 8px;
        background: linear-gradient(90deg, #3B82F6 0%, #6B7280 50%, #EF4444 100%);
        border-radius: 4px;
        position: relative;
        margin: 12px 0;
    }
    
    .autonomic-knob {
        position: absolute;
        top: -2px;
        width: 12px;
        height: 12px;
        background: white;
        border-radius: 50%;
        box-shadow: 0 0 4px rgba(0,0,0,0.5);
    }
    
    .progress-bar {
        height: 6px;
        background: rgba(255,255,255,0.1);
        border-radius: 3px;
        overflow: hidden;
        margin: 8px 0;
    }
    
    .progress-fill {
        height: 100%;
        background: var(--green);
        border-radius: 3px;
        transition: width 0.3s ease;
    }
    
    .cni-grade {
        font-size: 48px;
        font-weight: 700;
        text-align: center;
        margin: 16px 0;
    }
    
    .cni-grade.A { color: var(--green-light); }
    .cni-grade.B { color: var(--green); }
    .cni-grade.C { color: var(--yellow); }
    .cni-grade.D { color: var(--red); }
    
    .feature-card {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        border-left: 4px solid var(--red);
    }
    
    .feature-title {
        color: var(--text-light);
        font-weight: 600;
        margin-bottom: 8px;
    }
    
    .feature-desc {
        color: var(--text-muted);
        font-size: 13px;
    }
    
    .status-icon {
        font-size: 24px;
        text-align: center;
        padding: 12px;
        background: var(--card-bg);
        border-radius: 12px;
    }
    
    .status-icon.ready { color: var(--green-light); }
    .status-icon.waiting { color: var(--yellow); }
    .status-icon.error { color: var(--red); }
</style>
""", unsafe_allow_html=True)

# Session state init
if "model" not in st.session_state:
    st.session_state.model = NovaPulseModel(fps=30)

if "bpm_history" not in st.session_state:
    st.session_state.bpm_history = deque(maxlen=60)

if "session_started" not in st.session_state:
    st.session_state.session_started = False

if "input_mode" not in st.session_state:
    st.session_state.input_mode = "webcam"

if "frame_index" not in st.session_state:
    st.session_state.frame_index = 0

if "consecutive_no_face" not in st.session_state:
    st.session_state.consecutive_no_face = 0

if "consecutive_no_bpm" not in st.session_state:
    st.session_state.consecutive_no_bpm = 0

if "consecutive_unhealthy" not in st.session_state:
    st.session_state.consecutive_unhealthy = 0

if "last_output" not in st.session_state:
    st.session_state.last_output = None

if "is_running" not in st.session_state:
    st.session_state.is_running = False

# Frame validation function
def validate_frame(frame) -> tuple:
    """Validate frame before passing to model. Returns (valid, reason)."""
    if frame is None:
        return False, "Frame is None"
    
    if not hasattr(frame, 'shape') or len(frame.shape) < 3:
        return False, "Frame missing shape or dimensions"
    
    if frame.dtype != np.uint8:
        return False, f"Frame dtype is {frame.dtype}, expected uint8"
    
    if frame.size > 0:
        total_sum = np.sum(frame)
        if total_sum < 100:
            return False, "Frame appears to be all-black"
    
    return True, "Valid"

# Main layout
st.title("NovaPulse 💓")
st.markdown("One model. All vitals. Just a webcam.")

# Header row
header_cols = st.columns([1, 1, 1, 1, 1])
with header_cols[0]:
    st.markdown('<div class="status-icon ready">📷</div>', unsafe_allow_html=True)
with header_cols[1]:
    st.markdown('<div class="status-icon waiting">👁️</div>', unsafe_allow_html=True)
with header_cols[2]:
    st.markdown('<div class="status-icon waiting">📊</div>', unsafe_allow_html=True)
with header_cols[3]:
    st.markdown('<div class="status-icon waiting">✅</div>', unsafe_allow_html=True)
with header_cols[4]:
    col_stop = st.empty()

# Camera + Green metrics
cam_col, metrics_col = st.columns([3, 2])

with cam_col:
    cam_placeholder = st.empty()
    quality_placeholder = st.empty()

with metrics_col:
    st.markdown("### 🟢 Green Tier")
    bpm_card = st.empty()
    stress_card = st.empty()
    autonomic_card = st.empty()

# Yellow metrics
st.markdown("### 🟡 Yellow Tier")
yellow_cols = st.columns(4)

with yellow_cols[0]:
    blink_card = st.empty()

with yellow_cols[1]:
    fatigue_card = st.empty()

with yellow_cols[2]:
    cni_card = st.empty()

with yellow_cols[3]:
    perfusion_card = st.empty()

# Charts row
charts_col1, charts_col2 = st.columns(2)

with charts_col1:
    bpm_chart_placeholder = st.empty()

with charts_col2:
    signal_chart_placeholder = st.empty()

# Vision roadmap
with st.expander("🔮 Vision Roadmap (Red Tier)", expanded=False):
    st.markdown("### Coming Soon")
    roadmap_features = [
        ("Blood Pressure", "Estimate systolic/diastolic from PPG"),
        ("SpO2", "Oxygen saturation from RGB ratios"),
        ("Sleep Score", "Sleep quality from overnight vitals"),
        ("ECG Synthesis", "Generate synthetic ECG from PPG")
    ]
    for title, desc in roadmap_features:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-title">{title}</div>
            <div class="feature-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3063/3063809.png", width=60)
    st.title("NovaPulse")
    st.markdown("---")
    
    # Health monitoring
    health = st.session_state.model.get_health()
    health_status = health["status"]
    health_emoji = {"healthy": "🟢", "degraded": "🟡", "recovered": "🔴"}.get(health_status, "⚪")
    st.markdown(f"### {health_emoji} System {health_status.title()}")
    st.markdown(f"**Recommendation:** {health['recommendation']}")
    st.markdown(f"**Errors:** {health['consecutive_errors']}")
    st.markdown(f"**Face Rate:** {health['face_detection_rate']:.1f}%")
    st.markdown(f"**Signal Quality:** {health['signal_quality']}")
    st.markdown("---")
    
    # Input mode
    mode = st.radio(
        "Input Source",
        ["📷 Live Webcam", "🎬 Demo Video", "🧪 Synthetic Demo"],
        index=0
    )
    
    # Settings
    with st.expander("⚙️ Settings", expanded=False):
        buffer_sec = st.slider("Buffer Duration (sec)", 5, 30, 10)
        sensitivity = st.slider("Signal Sensitivity", 0.1, 1.0, 0.5)
    
    # Feature status table
    st.markdown("### Feature Status")
    status_cols = st.columns(2)
    features = [
        ("BPM", "green"), ("Stress", "green"), ("Autonomic", "green"),
        ("Blink Rate", "yellow"), ("Fatigue", "yellow"), ("CNI", "yellow"),
        ("Perfusion", "yellow")
    ]
    for i, (name, tier) in enumerate(features):
        with status_cols[i % 2]:
            badge_class = f"{tier}-badge"
            st.markdown(f'<span class="{badge_class}">{name}</span>', unsafe_allow_html=True)
    
    # Session stats
    st.markdown("---")
    st.markdown("### Session Stats")
    stats_placeholder = st.empty()
    
    # System info
    st.markdown("---")
    st.markdown("### System Info")
    system_placeholder = st.empty()

# Control buttons
col1, col2 = st.columns(2)
with col1:
    if st.button("▶️ Start", key="start_btn"):
        st.session_state.is_running = True
        st.rerun()

with col2:
    if st.button("⏹️ Stop", key="stop_btn"):
        st.session_state.is_running = False
        st.rerun()

# Main processing loop
if st.session_state.is_running:
    # Setup video source
    cap = None
    FORCE_SYNTHETIC = False
    FPS = 30
    
    if mode == "📷 Live Webcam":
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            st.warning("⚠️ Webcam failed — switching to Synthetic Demo")
            FORCE_SYNTHETIC = True
            cap = None
        else:
            actual_fps = cap.get(cv2.CAP_PROP_FPS) or 30
            FPS = int(actual_fps)
            FORCE_SYNTHETIC = False
    
    elif mode == "🎬 Demo Video":
        video_path = "demo_video.mp4"
        if os.path.exists(video_path):
            cap = cv2.VideoCapture(video_path)
            FPS = int(cap.get(cv2.CAP_PROP_FPS) or 30)
            FORCE_SYNTHETIC = False
        else:
            st.warning("⚠️ Demo video not found — switching to Synthetic Demo")
            FORCE_SYNTHETIC = True
    
    else:
        FORCE_SYNTHETIC = True
    
    # Start model session
    st.session_state.model.start_session(
        fps=FPS,
        input_mode="synthetic" if FORCE_SYNTHETIC else "webcam"
    )
    
    # Process frames
    frame_index = 0
    consecutive_unhealthy = 0
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i in range(300):  # Process 300 frames max
        if not st.session_state.is_running:
            break
        
        # Get frame & run model
        if FORCE_SYNTHETIC:
            output = st.session_state.model.process_synthetic_frame(frame_index=frame_index)
        else:
            ret, frame = cap.read()
            if not ret:
                if mode == "🎬 Demo Video":
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ret, frame = cap.read()
                    if not ret:
                        break
                else:
                    break
            
            valid, reason = validate_frame(frame)
            if not valid:
                output = st.session_state.last_output if st.session_state.last_output else ModelOutput(
                    features=FeatureVector(),
                    display_frame=np.zeros((480, 640, 3), dtype=np.uint8),
                    model_healthy=False,
                    error_message=f"Invalid frame: {reason}",
                    total_frames_processed=frame_index,
                    fps=FPS
                )
            else:
                output = st.session_state.model.process_frame(frame)
        
        frame_index += 1
        f = output.features
        
        # Track consecutive unhealthy frames
        if not output.model_healthy:
            consecutive_unhealthy += 1
        else:
            consecutive_unhealthy = 0
        
        # Update BPM history
        if f.bpm_ready and f.bpm:
            st.session_state.bpm_history.append(f.bpm)
            st.session_state.consecutive_no_bpm = 0
        else:
            st.session_state.consecutive_no_bpm += 1
        
        # Track consecutive no-face frames
        if not f.bpm_ready:
            st.session_state.consecutive_no_face += 1
        else:
            st.session_state.consecutive_no_face = 0
        
        # Update displays
        if output.display_frame is not None:
            try:
                cam_placeholder.image(output.display_frame, channels="RGB", use_column_width=True)
            except Exception as e:
                st.warning(f"⚠️ Display error: {str(e)[:50]}")
        
        quality_placeholder.progress(
            min(1.0, max(0.0, f.signal_quality / 100)),
            text=f"Signal Quality: {f.quality_label}"
        )
        
        # BPM card
        with bpm_card.container():
            bpm_display = str(f.bpm) if f.bpm_ready else "--"
            bpm_color = (
                "#0D9488" if f.bpm and 50 < f.bpm < 110
                else "#F59E0B" if f.bpm
                else "#6B7280"
            )
            confidence_dots = {
                "high": "🟢🟢🟢",
                "medium": "🟡🟡⚪",
                "low": "🟡⚪⚪"
            }.get(f.bpm_confidence, "⚪⚪⚪")
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Heart Rate</div>
                <div class="big-number heartbeat-pulse" style="color: {bpm_color}">{bpm_display}</div>
                <div class="metric-label">{confidence_dots} {f.bpm_confidence.title()} confidence</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Stress card
        with stress_card.container():
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Cardiac Stress</div>
                <div class="metric-value" style="color: {f.stress_color}">{f.stress_label}</div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {f.stress_score}%"></div>
                </div>
                <div class="metric-label">Score: {f.stress_score}/100</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Autonomic card
        with autonomic_card.container():
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Autonomic Balance</div>
                <div class="metric-value" style="color: {f.autonomic_color if hasattr(f, 'autonomic_color') else '#6B7280'}">{f.autonomic_label}</div>
                <div class="autonomic-bar">
                    <div class="autonomic-knob" style="left: {f.autonomic_bar * 100}%"></div>
                </div>
                <div class="metric-label">{f.autonomic_description}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Blink rate card
        with blink_card.container():
            if f.blink_ready:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Blink Rate</div>
                    <div class="metric-value">{f.blink_rate}/min</div>
                    <div class="metric-label">Normal: 15-20/min</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Blink Rate</div>
                    <div class="metric-value" style="color: var(--yellow)">🟡 Collecting...</div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {int(f.signal_quality * 0.3)}%"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # Fatigue card
        with fatigue_card.container():
            if f.fatigue_ready:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Fatigue Level</div>
                    <div class="metric-value" style="color: {f.fatigue_color}">{f.fatigue_label}</div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {f.fatigue_score}%; background: {f.fatigue_color}"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Fatigue Level</div>
                    <div class="metric-value" style="color: var(--yellow)">🟡 Measuring...</div>
                </div>
                """, unsafe_allow_html=True)
        
        # CNI card
        with cni_card.container():
            if f.cni_ready:
                grade_class = f"cni-grade {f.cni_grade}"
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Composite Neurological Index</div>
                    <div class="{grade_class}">{f.cni_score}</div>
                    <div class="metric-label" style="text-align: center">{f.cni_label}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Composite Neurological Index</div>
                    <div class="metric-value" style="color: var(--yellow)">🟡 Measuring...</div>
                </div>
                """, unsafe_allow_html=True)
        
        # Perfusion card
        with perfusion_card.container():
            if f.perfusion_ready:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Perfusion Index</div>
                    <div class="metric-value">{f.perfusion_value}</div>
                    <div class="metric-label" style="color: {f.perfusion_color}">{f.perfusion_label}</div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {f.perfusion_bar * 100}%"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Perfusion Index</div>
                    <div class="metric-value" style="color: var(--yellow)">🟡 Measuring...</div>
                </div>
                """, unsafe_allow_html=True)
        
        # BPM trend chart
        if len(st.session_state.bpm_history) > 2:
            bpm_data = list(st.session_state.bpm_history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=bpm_data,
                mode='lines+markers',
                name='BPM',
                line=dict(color='#0D9488', width=2),
                marker=dict(size=3)
            ))
            fig.add_hline(y=60, line_dash="dash", line_color="#F59E0B", annotation_text="Low")
            fig.add_hline(y=100, line_dash="dash", line_color="#F59E0B", annotation_text="High")
            fig.update_layout(
                height=200,
                margin=dict(l=0, r=0, t=20, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#E2E8F0'),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
            )
            bpm_chart_placeholder.plotly_chart(fig, use_container_width=True, key=f"bpm_chart_{frame_index}")
        
        # Signal waveform
        if f.filtered_signal_for_chart:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=f.filtered_signal_for_chart[-90:],
                mode='lines',
                line=dict(color='#0D9488', width=1)
            ))
            fig.update_layout(
                height=150,
                margin=dict(l=0, r=0, t=0, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#E2E8F0'),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=False)
            )
            signal_chart_placeholder.plotly_chart(fig, use_container_width=True, key=f"signal_chart_{frame_index}")
        
        # Sidebar stats update
        if frame_index % 30 == 0:
            summary = st.session_state.model.get_session_summary()
            stats_placeholder.markdown(f"""
            **Duration:** {summary['duration_sec']}s
            **Frames:** {summary['total_frames']}
            **Face Rate:** {summary['face_detection_rate']}%
            **Errors:** {summary['error_count']}
            **BPM:** {summary['final_bpm']}
            **CNI:** {summary['final_cni']}
            """)
            
            system_placeholder.markdown(f"""
            **Processing:** {output.processing_time_ms}ms/frame
            **Face Detection:** {output.face_detection_rate}%
            **Errors:** {output.error_count}
            """)
        
        # Store last output
        st.session_state.last_output = output
        
        # Update progress
        progress_bar.progress((i + 1) / 300)
        status_text.text(f"Processing frame {frame_index}...")
        
        time.sleep(0.01)
    
    # Cleanup
    if cap:
        cap.release()
    
    st.session_state.model.stop_session()
    summary = st.session_state.model.get_session_summary()
    
    st.markdown("---")
    st.markdown("### Session Complete")
    st.markdown(f"""
    | Metric | Value |
    |--------|-------|
    | Duration | {summary['duration_sec']}s |
    | Frames Processed | {summary['total_frames']} |
    | Face Detection Rate | {summary['face_detection_rate']}% |
    | Final BPM | {summary['final_bpm']} |
    | Final CNI | {summary['final_cni']} |
    """)
    
    st.session_state.is_running = False
    st.rerun()
