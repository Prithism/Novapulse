# NovaPulse 💓

**One model. All vitals. Just a webcam.**

---

## How It Works

```
Video Frames → NovaPulseModel.process_frame(frame)
              ↓
         ModelOutput dataclass
              ↓
    {bpm, stress, autonomic, blink_rate,
     fatigue, cni_score, perfusion_index,
     signal_quality, raw_signal, metadata}
```

---

## Features

| Feature | Description | Status |
|---------|-------------|--------|
| **BPM** | Heart rate in beats per minute | 🟢 |
| **Stress** | Stress level indicator (0-100) | 🟢 |
| **Autonomic** | Autonomic balance score | 🟢 |
| **Blink Rate** | Eye blink frequency | 🟡 |
| **Fatigue** | Fatigue level estimate | 🟡 |
| **CNI** | Composite Neurological Index | 🟡 |
| **Perfusion** | Blood perfusion index | 🟢 |
| **Signal Quality** | PPG signal reliability | 🟢 |

---

## Setup Instructions

### 1. Install Dependencies

```bash
cd novapulse
pip install -r requirements.txt
```

### 2. Verify Setup

```bash
python setup_check.py
```

All checks should show ✅.

### 3. Run the App

```bash
streamlit run app.py
```

---

## Deploy Instructions

### Local Deployment

```bash
streamlit run app.py --server.port 8501
```

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Build and run:

```bash
docker build -t novapulse .
docker run -p 8501:8501 novapulse
```

### Web Deployment

1. Build Docker image
2. Push to container registry
3. Deploy to cloud platform (AWS, GCP, Azure)
4. Configure HTTPS and domain

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   NovaPulseModel                    │
│  ┌───────────────────────────────────────────────┐  │
│  │         NovaPulseModel.process_frame()        │  │
│  └───────────────────────────────────────────────┘  │
│                    ↓                                │
│  ┌───────────────────────────────────────────────┐  │
│  │         FaceProcessor (MediaPipe)             │  │
│  │  - Face detection                             │  │
│  │  - ROI extraction                             │  │
│  │  - Landmark tracking                          │  │
│  └───────────────────────────────────────────────┘  │
│                    ↓                                │
│  ┌───────────────────────────────────────────────┐  │
│  │        SignalProcessor                        │  │
│  │  - PPG signal extraction                      │  │
│  │  - Filtering & detrending                     │  │
│  │  - Peak detection                             │  │
│  └───────────────────────────────────────────────┘  │
│                    ↓                                │
│  ┌───────────────────────────────────────────────┐  │
│  │        FeatureExtractor                       │  │
│  │  - BPM calculation                            │  │
│  │  - Stress estimation                          │  │
│  │  - CNI calculation                            │  │
│  │  - Perfusion index                            │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## License

MIT License - See LICENSE file for details.

---

## Acknowledgments

- Uses MediaPipe for face detection
- Based on photoplethysmography (PPG) signal processing
- Contactless vital signs monitoring research
