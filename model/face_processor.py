"""Face detection and ROI extraction for PPG signal extraction."""

import cv2
import numpy as np
import mediapipe as mp
from dataclasses import dataclass, field
from typing import Optional, Tuple, List


@dataclass
class FaceData:
    """Everything extracted from one frame about the face."""
    
    # Was a face found in this frame?
    face_detected: bool = False
    
    # GREEN CHANNEL — for rPPG (heart rate)
    green_mean: Optional[float] = None      # mean green of forehead ROI
    
    # RGB CHANNELS — for perfusion index
    red_mean: Optional[float] = None        # mean red of forehead ROI
    blue_mean: Optional[float] = None       # mean blue of forehead ROI
    
    # EYE DATA — for blink rate
    left_ear: Optional[float] = None        # left eye aspect ratio
    right_ear: Optional[float] = None       # right eye aspect ratio
    avg_ear: Optional[float] = None         # average EAR
    
    # ROI COORDINATES — for drawing on frame and perfusion
    roi_x1: int = 0
    roi_y1: int = 0
    roi_x2: int = 100
    roi_y2: int = 100
    
    # ANNOTATED FRAME — frame with overlays drawn on it
    annotated_frame: Optional[np.ndarray] = None
    
    # METADATA
    frame_width: int = 640
    frame_height: int = 480
    landmark_count: int = 0


# MediaPipe FaceMesh indices for key facial regions
FOREHEAD_INDICES = [
    10, 338, 297, 332, 284, 251, 389, 356, 454, 323,
    361, 288, 397, 365, 379, 378, 400, 377, 152, 148,
    176, 149, 150, 136, 172, 58, 132, 93, 234, 127,
    162, 21, 54, 103, 67, 109
]

LEFT_EYE_INDICES = [362, 385, 387, 263, 373, 380]
RIGHT_EYE_INDICES = [33, 160, 158, 133, 153, 144]

EAR_THRESHOLD = 0.21


class FaceProcessor:
    """Extracts face and eye data from video frames for rPPG signal extraction."""
    
    def __init__(self):
        """Initialize MediaPipe FaceMesh."""
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.last_face_data = FaceData()  # fallback if detection fails
        self.consecutive_failures = 0
    
    def process_frame(self, frame_bgr: np.ndarray) -> FaceData:
        """
        Main method. Given one BGR frame, returns FaceData.
        
        NEVER raises an exception — returns FaceData with face_detected=False on any failure.
        """
        try:
            h, w = frame_bgr.shape[:2]
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            
            results = self.face_mesh.process(frame_rgb)
            
            if not results.multi_face_landmarks:
                self.consecutive_failures += 1
                fd = FaceData(
                    face_detected=False,
                    annotated_frame=frame_rgb.copy()
                )
                return fd
            
            self.consecutive_failures = 0
            lm = results.multi_face_landmarks[0].landmark
            
            face_data = FaceData(
                face_detected=True,
                frame_width=w,
                frame_height=h,
                landmark_count=len(lm)
            )
            
            # Extract forehead ROI values
            self._extract_roi_values(frame_bgr, lm, w, h, face_data)
            
            # Extract eye data
            self._extract_eye_data(lm, w, h, face_data)
            
            # Draw annotations
            face_data.annotated_frame = self._draw_annotations(frame_rgb.copy(), face_data)
            
            self.last_face_data = face_data
            return face_data
            
        except Exception as e:
            return FaceData(
                face_detected=False,
                annotated_frame=frame_bgr[:, :, ::-1].copy()
            )
    
    def _extract_roi_values(self, frame_bgr, landmarks, w, h, face_data):
        """Extract green, red, blue channel means from forehead ROI."""
        try:
            coords = [
                (int(landmarks[i].x * w), int(landmarks[i].y * h))
                for i in FOREHEAD_INDICES if i < len(landmarks)
            ]
            
            if len(coords) < 10:
                return
            
            xs, ys = zip(*coords)
            x1 = max(0, min(xs))
            y1 = max(0, min(ys))
            x2 = min(w, max(xs))
            y2 = min(h, max(ys))
            
            if x2 - x1 < 10 or y2 - y1 < 10:
                return
            
            roi = frame_bgr[y1:y2, x1:x2]
            if roi.size == 0:
                return
            
            # BGR indexing: B=0, G=1, R=2
            face_data.green_mean = float(np.mean(roi[:, :, 1]))
            face_data.red_mean = float(np.mean(roi[:, :, 2]))
            face_data.blue_mean = float(np.mean(roi[:, :, 0]))
            face_data.roi_x1, face_data.roi_y1 = x1, y1
            face_data.roi_x2, face_data.roi_y2 = x2, y2
            
        except Exception:
            pass
    
    def _extract_eye_data(self, landmarks, w, h, face_data):
        """Calculate EAR for both eyes."""
        try:
            def get_ear(indices):
                pts = [
                    (int(landmarks[i].x * w), int(landmarks[i].y * h))
                    for i in indices
                ]
                A = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
                B = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
                C = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
                return (A + B) / (2.0 * C + 1e-6)
            
            face_data.left_ear = get_ear(LEFT_EYE_INDICES)
            face_data.right_ear = get_ear(RIGHT_EYE_INDICES)
            face_data.avg_ear = (face_data.left_ear + face_data.right_ear) / 2
            
        except Exception:
            pass
    
    def _draw_annotations(self, frame_rgb, face_data):
        """Draw overlays on frame. Returns annotated RGB frame."""
        try:
            frame = frame_rgb.copy()
            h, w = frame.shape[:2]
            
            # ROI rectangle (teal)
            if face_data.green_mean is not None:
                cv2.rectangle(
                    frame,
                    (face_data.roi_x1, face_data.roi_y1),
                    (face_data.roi_x2, face_data.roi_y2),
                    (0, 209, 140), 2
                )
            
            # REC indicator
            cv2.circle(frame, (w-30, 20), 7, (255, 50, 50), -1)
            cv2.putText(
                frame, "REC", (w-58, 26),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1
            )
            
            return frame
            
        except Exception:
            return frame_rgb
    
    def reinitialize(self):
        """Reinitialize MediaPipe FaceMesh."""
        try:
            self.face_mesh.close()
        except Exception:
            pass
        
        try:
            self.face_mesh = mp.solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.consecutive_failures = 0
        except Exception as e:
            print(f"FaceProcessor reinitialize failed: {e}")
    
    def get_status(self) -> dict:
        """Returns current status dictionary."""
        return {
            "consecutive_failures": self.consecutive_failures,
            "last_detection_time": getattr(self, '_last_detection_time', None),
            "last_face_data": {
                "face_detected": self.last_face_data.face_detected,
                "green_mean": self.last_face_data.green_mean,
                "roi_x1": self.last_face_data.roi_x1,
                "roi_y1": self.last_face_data.roi_y1,
                "roi_x2": self.last_face_data.roi_x2,
                "roi_y2": self.last_face_data.roi_y2
            } if self.last_face_data else None
        }
    
    def reset(self):
        """Reset processor state."""
        self.consecutive_failures = 0
        self.last_face_data = FaceData()
    
    def __del__(self):
        """Cleanup MediaPipe resources."""
        try:
            if hasattr(self, 'face_mesh') and self.face_mesh is not None:
                self.face_mesh.close()
        except Exception:
            pass


if __name__ == "__main__":
    processor = FaceProcessor()
    
    # Test with fake frame
    fake_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    fake_frame[:, :, 1] = 120  # green tint
    
    result = processor.process_frame(fake_frame)
    
    print(f"face_detected: {result.face_detected}")
    print(f"green_mean: {result.green_mean}")
    print(f"EAR left: {result.left_ear}")
    print("✅ FaceProcessor ready (face_detected=False expected on fake frame)")