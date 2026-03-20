"""Setup verification script for NovaPulse."""

import sys


def check_import(module_name, description):
    """Check if a module can be imported."""
    try:
        __import__(module_name)
        print(f"✅ {description}")
        return True
    except ImportError as e:
        print(f"❌ {description}: {e}")
        return False


def check_webcam():
    """Check if webcam can be opened."""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            cap.release()
            print("✅ Webcam accessible")
            return True
        else:
            print("❌ Webcam not accessible")
            return False
    except Exception as e:
        print(f"❌ Webcam check failed: {e}")
        return False


def check_medipipe():
    """Check if MediaPipe initializes correctly."""
    try:
        import mediapipe as mp
        face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1
        )
        face_mesh.close()
        print("✅ MediaPipe initialized")
        return True
    except Exception as e:
        print(f"❌ MediaPipe initialization failed: {e}")
        return False


def check_model():
    """Check if model can be imported and smoke tested."""
    try:
        from model import NovaPulseModel
        
        # Create model instance
        model = NovaPulseModel()
        
        # Run smoke test
        result = model.process_synthetic_frame()
        
        # Verify output
        assert result is not None, "Result is None"
        assert hasattr(result, 'features'), "Missing features field"
        assert hasattr(result.features, 'bpm'), "Missing bpm field"
        assert hasattr(result.features, 'signal_quality'), "Missing signal_quality field"
        
        print("✅ Model smoke test passed")
        return True
    except Exception as e:
        print(f"❌ Model smoke test failed: {e}")
        return False


def main():
    """Run all setup checks."""
    print("=" * 50)
    print("NovaPulse Setup Verification")
    print("=" * 50)
    print()
    
    results = []
    
    # Check imports
    print("Checking dependencies...")
    results.append(check_import("cv2", "OpenCV"))
    results.append(check_import("numpy", "NumPy"))
    results.append(check_import("scipy", "SciPy"))
    results.append(check_import("mediapipe", "MediaPipe"))
    results.append(check_import("streamlit", "Streamlit"))
    results.append(check_import("plotly", "Plotly"))
    results.append(check_import("PIL", "Pillow"))
    print()
    
    # Check hardware
    print("Checking hardware...")
    results.append(check_webcam())
    results.append(check_medipipe())
    print()
    
    # Check model
    print("Checking model...")
    results.append(check_model())
    print()
    
    # Summary
    print("=" * 50)
    if all(results):
        print("✅ All checks passed! Ready to build.")
        print()
        print("Run: streamlit run app.py")
        return 0
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
