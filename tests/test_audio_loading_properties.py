"""
Property-based tests for audio loading functionality.

Feature: soundsplunk, Property 1: Valid audio files load successfully
Validates: Requirements 1.2
"""

import unittest
import numpy as np
import tempfile
import os
from hypothesis import given, strategies as st, settings
from scipy.io import wavfile
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from audio_processor import AudioProcessor


class TestAudioLoadingProperties(unittest.TestCase):
    """Property-based tests for audio loading."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processor = AudioProcessor()
    
    @given(
        sample_rate=st.integers(min_value=8000, max_value=48000),
        duration_seconds=st.floats(min_value=0.1, max_value=5.0),
        frequency=st.floats(min_value=20.0, max_value=2000.0),
        is_stereo=st.booleans()
    )
    @settings(max_examples=100)
    def test_property_valid_audio_files_load_successfully(
        self, sample_rate, duration_seconds, frequency, is_stereo
    ):
        """
        Feature: soundsplunk, Property 1: Valid audio files load successfully
        Validates: Requirements 1.2
        
        For any valid audio file with reasonable parameters (sample rate, duration, 
        frequency, mono/stereo), the AudioProcessor should successfully load the file 
        and return waveform data with non-zero samples.
        """
        # Generate synthetic audio data
        num_samples = int(sample_rate * duration_seconds)
        t = np.linspace(0, duration_seconds, num_samples)
        
        # Create a sine wave
        audio_data = np.sin(2 * np.pi * frequency * t)
        
        # Convert to int16 format (standard WAV format)
        audio_data_int16 = (audio_data * 32767).astype(np.int16)
        
        # Make stereo if requested
        if is_stereo:
            audio_data_int16 = np.column_stack([audio_data_int16, audio_data_int16])
        
        # Create a temporary WAV file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            tmp_filename = tmp_file.name
            
        try:
            # Write the WAV file
            wavfile.write(tmp_filename, sample_rate, audio_data_int16)
            
            # Test: Load the audio file
            samples, loaded_sample_rate = self.processor.load_audio(tmp_filename)
            
            # Property assertions:
            # 1. Samples should be returned as a numpy array
            self.assertIsInstance(samples, np.ndarray)
            
            # 2. Samples should be non-zero (have actual audio data)
            self.assertGreater(len(samples), 0)
            
            # 3. Sample rate should match what we wrote
            self.assertEqual(loaded_sample_rate, sample_rate)
            
            # 4. Samples should be in float format normalized to [-1, 1]
            self.assertEqual(samples.dtype, np.float32)
            
            # 5. Samples should be within valid range
            self.assertGreaterEqual(np.min(samples), -1.0)
            self.assertLessEqual(np.max(samples), 1.0)
            
            # 6. Samples should be mono (converted if stereo input)
            self.assertEqual(len(samples.shape), 1)
            
            # 7. Number of samples should be reasonable (within 10% of expected)
            # Some variation is acceptable due to conversion/processing
            expected_samples = num_samples
            self.assertGreater(len(samples), expected_samples * 0.9)
            self.assertLess(len(samples), expected_samples * 1.1)
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_filename):
                os.unlink(tmp_filename)


    @given(
        invalid_path=st.one_of(
            # Non-existent files
            st.text(min_size=1, max_size=50).map(lambda s: f"/nonexistent/{s}.wav"),
            # Invalid extensions
            st.text(min_size=1, max_size=20).map(lambda s: f"/tmp/{s}.txt"),
            st.text(min_size=1, max_size=20).map(lambda s: f"/tmp/{s}.xyz"),
            # Empty or malformed paths
            st.just(""),
            st.just("/"),
            st.just("..."),
        )
    )
    @settings(max_examples=100)
    def test_property_invalid_audio_files_trigger_error_handling(self, invalid_path):
        """
        Feature: soundsplunk, Property 2: Invalid audio files trigger error handling
        Validates: Requirements 1.3
        
        For any invalid or corrupted file path, the file loading system should raise 
        an appropriate error and not crash the application.
        """
        # Test: Attempt to load an invalid file
        with self.assertRaises(ValueError) as context:
            self.processor.load_audio(invalid_path)
        
        # Property assertions:
        # 1. A ValueError should be raised (not a crash or other exception type)
        self.assertIsInstance(context.exception, ValueError)
        
        # 2. The error message should be informative (not empty)
        error_message = str(context.exception)
        self.assertGreater(len(error_message), 0)
        
        # 3. The error message should mention the file path or loading failure
        self.assertTrue(
            "Failed to load" in error_message or 
            "audio file" in error_message or
            invalid_path in error_message,
            f"Error message should be informative: {error_message}"
        )


if __name__ == '__main__':
    unittest.main()
