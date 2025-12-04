"""
Unit tests for AudioProcessor module.
"""

import unittest
import numpy as np
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from audio_processor import AudioProcessor, WaveformData, SpectrumData


class TestAudioProcessor(unittest.TestCase):
    """Test cases for AudioProcessor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processor = AudioProcessor()
    
    def test_get_duration(self):
        """Test duration calculation."""
        duration = self.processor.get_duration(44100, 44100)
        self.assertAlmostEqual(duration, 1.0, places=5)
        
        duration = self.processor.get_duration(44100, 88200)
        self.assertAlmostEqual(duration, 2.0, places=5)
    
    def test_extract_waveform_with_synthetic_data(self):
        """Test waveform extraction with synthetic audio."""
        # Create a simple sine wave
        sample_rate = 44100
        duration = 1.0
        frequency = 440.0  # A4 note
        
        t = np.linspace(0, duration, int(sample_rate * duration))
        samples = np.sin(2 * np.pi * frequency * t).astype(np.float32)
        
        # Extract waveform
        amplitudes = self.processor.extract_waveform(samples, sample_rate, target_width=100)
        
        # Verify we got the expected number of points
        self.assertGreater(len(amplitudes), 0)
        self.assertLessEqual(len(amplitudes), 100)
        
        # Verify all amplitudes are valid floats
        for amp in amplitudes:
            self.assertIsInstance(amp, float)
            self.assertGreaterEqual(amp, 0.0)
            self.assertLessEqual(amp, 1.0)
    
    def test_extract_spectrum_with_synthetic_data(self):
        """Test spectrum extraction with synthetic audio."""
        # Create a simple sine wave in bass range
        sample_rate = 44100
        duration = 1.0
        frequency = 100.0  # Bass frequency
        
        t = np.linspace(0, duration, int(sample_rate * duration))
        samples = np.sin(2 * np.pi * frequency * t).astype(np.float32)
        
        # Extract spectrum
        spectrum = self.processor.extract_spectrum(samples, sample_rate)
        
        # Verify structure
        self.assertIsInstance(spectrum, SpectrumData)
        self.assertGreater(len(spectrum.bass_energy), 0)
        self.assertEqual(len(spectrum.bass_energy), len(spectrum.mid_energy))
        self.assertEqual(len(spectrum.bass_energy), len(spectrum.treble_energy))
        
        # Verify normalization to [0, 1]
        for energy in spectrum.bass_energy + spectrum.mid_energy + spectrum.treble_energy:
            self.assertGreaterEqual(energy, 0.0)
            self.assertLessEqual(energy, 1.0)
    
    def test_normalize_energy(self):
        """Test energy normalization."""
        # Test with simple values
        energy = [0.0, 50.0, 100.0]
        normalized = self.processor._normalize_energy(energy)
        
        self.assertAlmostEqual(normalized[0], 0.0, places=5)
        self.assertAlmostEqual(normalized[1], 0.5, places=5)
        self.assertAlmostEqual(normalized[2], 1.0, places=5)
    
    def test_normalize_energy_empty(self):
        """Test normalization with empty list."""
        normalized = self.processor._normalize_energy([])
        self.assertEqual(normalized, [])
    
    def test_normalize_energy_constant(self):
        """Test normalization with constant values."""
        energy = [5.0, 5.0, 5.0]
        normalized = self.processor._normalize_energy(energy)
        
        # All should be 0 when there's no variation
        for val in normalized:
            self.assertAlmostEqual(val, 0.0, places=5)


if __name__ == '__main__':
    unittest.main()
