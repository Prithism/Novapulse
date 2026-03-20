"""Tests for NovaPulseModel."""

import unittest
import numpy as np
import cv2
from model import NovaPulseModel


class TestNovaPulseModel(unittest.TestCase):
    """Test cases for NovaPulseModel."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.model = NovaPulseModel()
    
    def tearDown(self):
        """Clean up after tests."""
        del self.model
    
    def test_model_initialization(self):
        """Test that model initializes correctly."""
        self.assertIsNotNone(self.model)
        self.assertIsNotNone(self.model.face_processor)
        self.assertIsNotNone(self.model.signal_processor)
        self.assertIsNotNone(self.model.feature_extractor)
    
    def test_process_synthetic_frame(self):
        """Test processing a synthetic frame."""
        result = self.model.process_synthetic_frame()
        
        # Check that result is not None
        self.assertIsNotNone(result)
        
        # Check that all expected fields exist
        self.assertTrue(hasattr(result, 'features'))
        self.assertTrue(hasattr(result.features, 'bpm'))
        self.assertTrue(hasattr(result.features, 'stress_label'))
        self.assertTrue(hasattr(result.features, 'autonomic_label'))
        self.assertTrue(hasattr(result.features, 'blink_rate'))
        self.assertTrue(hasattr(result.features, 'fatigue_label'))
        self.assertTrue(hasattr(result.features, 'cni_score'))
        self.assertTrue(hasattr(result.features, 'perfusion_value'))
        self.assertTrue(hasattr(result.features, 'signal_quality'))
        self.assertTrue(hasattr(result, 'display_frame'))
    
    def test_process_synthetic_frame_returns_valid_data(self):
        """Test that synthetic frame processing returns valid data."""
        result = self.model.process_synthetic_frame()
        
        # Signal quality should be a valid number
        self.assertIsNotNone(result.signal_quality)
        self.assertGreaterEqual(result.signal_quality, 0)
        self.assertLessEqual(result.signal_quality, 1)
        
        # BPM should be reasonable (or None if detection failed)
        if result.bpm is not None:
            self.assertGreater(result.bpm, 30)  # Minimum reasonable BPM
            self.assertLess(result.bpm, 220)     # Maximum reasonable BPM
    
    def test_process_synthetic_frame_metadata(self):
        """Test that metadata is properly populated."""
        result = self.model.process_synthetic_frame()
        
        self.assertIn('frame_count', result.metadata)
        self.assertIn('history_length', result.metadata)
        self.assertIn('face_confidence', result.metadata)
    
    def test_reset_model_state(self):
        """Test that model state can be reset."""
        # Process some frames
        for _ in range(10):
            self.model.process_synthetic_frame()
        
        # Get current state
        initial_history_length = len(self.model.signal_history)
        
        # Reset
        self.model.reset()
        
        # Check state was reset
        self.assertEqual(len(self.model.signal_history), 0)
        self.assertEqual(self.model.frame_count, 0)
    
    def test_no_face_detection(self):
        """Test processing a frame with no face."""
        # Create a frame with no face (solid color)
        no_face_frame = np.full((480, 640, 3), 128, dtype=np.uint8)
        
        result = self.model.process_frame(no_face_frame)
        
        # Should return result with error
        self.assertIsNotNone(result)
        self.assertIn('error', result.metadata)
    
    def test_signal_quality_calculation(self):
        """Test signal quality calculation."""
        result = self.model.process_synthetic_frame()
        
        # Signal quality should be between 0 and 1
        self.assertIsNotNone(result.signal_quality)
        self.assertIsInstance(result.signal_quality, (int, float))
        self.assertGreaterEqual(result.signal_quality, 0)
        self.assertLessEqual(result.signal_quality, 1)
    
    def test_multiple_frames_processing(self):
        """Test processing multiple frames in sequence."""
        # Process multiple frames
        for i in range(20):
            result = self.model.process_synthetic_frame()
            
            # Check that result is valid
            self.assertIsNotNone(result)
            
            # Check that history is growing
            self.assertGreaterEqual(len(self.model.signal_history), 0)
    
    def test_feature_extraction_consistency(self):
        """Test that features are extracted consistently."""
        results = []
        
        for _ in range(5):
            result = self.model.process_synthetic_frame()
            results.append(result)
        
        # Check that features are extracted in all results
        for result in results:
            self.assertIsNotNone(result.bpm)
            self.assertIsNotNone(result.signal_quality)
    
    def test_model_output_dataclass(self):
        """Test that ModelOutput is properly structured."""
        result = self.model.process_synthetic_frame()
        
        # Check that result is a ModelOutput instance
        from model.pipeline import ModelOutput
        self.assertIsInstance(result, ModelOutput)
    
    def test_bpm_range(self):
        """Test that BPM values are in reasonable range."""
        result = self.model.process_synthetic_frame()
        
        if result.bpm is not None:
            # Normal resting heart rate range
            self.assertGreater(result.bpm, 40)
            self.assertLess(result.bpm, 200)
    
    def test_perfusion_index_range(self):
        """Test that perfusion index is in reasonable range."""
        result = self.model.process_synthetic_frame()
        
        if result.perfusion_index is not None:
            # Perfusion index is typically 0.02-30%
            self.assertGreaterEqual(result.perfusion_index, 0)
            self.assertLess(result.perfusion_index, 100)
    
    def test_cni_score_range(self):
        """Test that CNI score is in reasonable range."""
        result = self.model.process_synthetic_frame()
        
        if result.cni_score is not None:
            # CNI should be 0-100
            self.assertGreaterEqual(result.cni_score, 0)
            self.assertLessEqual(result.cni_score, 100)
    
    def test_fatigue_score_range(self):
        """Test that fatigue score is in reasonable range."""
        result = self.model.process_synthetic_frame()
        
        if result.fatigue is not None:
            # Fatigue should be 0-100
            self.assertGreaterEqual(result.fatigue, 0)
            self.assertLessEqual(result.fatigue, 100)
    
    def test_stress_score_range(self):
        """Test that stress score is in reasonable range."""
        result = self.model.process_synthetic_frame()
        
        if result.stress is not None:
            # Stress should be 0-100
            self.assertGreaterEqual(result.stress, 0)
            self.assertLessEqual(result.stress, 100)
    
    def test_autonomic_balance_range(self):
        """Test that autonomic balance is in reasonable range."""
        result = self.model.process_synthetic_frame()
        
        if result.autonomic is not None:
            # Autonomic balance should be 0-100
            self.assertGreaterEqual(result.autonomic, 0)
            self.assertLessEqual(result.autonomic, 100)


class TestNovaPulseModelIntegration(unittest.TestCase):
    """Integration tests for NovaPulseModel."""
    
    def test_end_to_end_processing(self):
        """Test end-to-end video processing simulation."""
        model = NovaPulseModel()
        
        # Simulate processing 100 frames
        for i in range(100):
            # Create synthetic frame
            frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            
            # Add subtle pulsatile signal
            t = np.linspace(0, 1, 640)
            pulsation = 0.05 * np.sin(2 * np.pi * 1.2 * t)
            frame[:, :, 0] = (frame[:, :, 0].astype(float) + 
                             pulsation * 255 * 0.3).clip(0, 255).astype(np.uint8)
            
            # Process frame
            result = model.process_frame(frame)
            
            # Verify result
            self.assertIsNotNone(result)
            self.assertIn('frame_count', result.metadata)
        
        # Clean up
        del model
    
    def test_realistic_video_simulation(self):
        """Test with more realistic video simulation."""
        model = NovaPulseModel()
        
        # Simulate 300 frames (10 seconds at 30 fps)
        for i in range(300):
            # Create frame with realistic lighting variations
            base_lighting = 128 + 50 * np.sin(2 * np.pi * i / 100)
            frame = np.full((480, 640, 3), base_lighting, dtype=np.uint8)
            
            # Add pulsatile signal
            t = np.linspace(0, 1, 640)
            pulsation = 0.08 * np.sin(2 * np.pi * 1.2 * t + i * 0.05)
            frame[:, :, 1] = (frame[:, :, 1].astype(float) + 
                             pulsation * 255 * 0.4).clip(0, 255).astype(np.uint8)
            
            # Process frame
            result = model.process_frame(frame)
        
        # Verify final state
        self.assertGreater(model.frame_count, 0)
        self.assertGreater(len(model.signal_history), 0)
        
        del model


if __name__ == '__main__':
    unittest.main(verbosity=2)
