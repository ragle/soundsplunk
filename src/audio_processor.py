"""
AudioProcessor module for loading and analyzing audio files.

This module handles:
- Loading audio files (MP3, WAV)
- Extracting waveform amplitude data
- Computing frequency spectrum (bass, mid, treble bands)
- Normalizing energy values
"""

import numpy as np
from scipy.io import wavfile
from scipy import signal
import pygame
from typing import Tuple, List
from dataclasses import dataclass


@dataclass
class WaveformData:
    """Container for waveform data."""
    samples: np.ndarray  # Raw audio samples
    sample_rate: int     # Samples per second
    duration: float      # Total duration in seconds
    amplitudes: List[float]  # Downsampled amplitude values for cave generation


@dataclass
class SpectrumData:
    """Container for frequency spectrum data."""
    bass_energy: List[float]   # Normalized bass energy per time segment
    mid_energy: List[float]    # Normalized mid energy per time segment
    treble_energy: List[float] # Normalized treble energy per time segment
    time_per_segment: float    # Duration of each segment in seconds


class AudioProcessor:
    """Processes audio files to extract waveform and spectrum data."""
    
    # Frequency band definitions (in Hz)
    BASS_RANGE = (20, 250)
    MID_RANGE = (250, 4000)
    TREBLE_RANGE = (4000, 20000)
    
    def __init__(self):
        """Initialize the AudioProcessor."""
        pygame.mixer.init()
    
    def load_audio(self, filepath: str) -> Tuple[np.ndarray, int]:
        """
        Load an audio file and return samples and sample rate.
        
        Args:
            filepath: Path to the audio file (MP3 or WAV)
            
        Returns:
            Tuple of (samples as numpy array, sample rate)
            
        Raises:
            ValueError: If file format is invalid or file cannot be loaded
        """
        try:
            # Try loading as WAV first using scipy
            sample_rate, samples = wavfile.read(filepath)
            
            # Convert to float and normalize to [-1, 1] FIRST
            if samples.dtype == np.int16:
                samples = samples.astype(np.float32) / 32768.0
            elif samples.dtype == np.int32:
                samples = samples.astype(np.float32) / 2147483648.0
            else:
                samples = samples.astype(np.float32)
            
            # Convert to mono if stereo (after normalization)
            if len(samples.shape) > 1:
                samples = samples.mean(axis=1)
            
            return samples, sample_rate
            
        except Exception as e:
            # If scipy fails, try pygame for MP3 support
            try:
                pygame.mixer.music.load(filepath)
                # For MP3, we need a different approach
                # Load using pygame.mixer.Sound for access to raw data
                sound = pygame.mixer.Sound(filepath)
                samples = pygame.sndarray.array(sound)
                
                # Convert to mono if stereo
                if len(samples.shape) > 1:
                    samples = samples.mean(axis=1)
                
                # Normalize to [-1, 1]
                samples = samples.astype(np.float32) / 32768.0
                
                # Get sample rate from mixer
                sample_rate = pygame.mixer.get_init()[0]
                
                return samples, sample_rate
                
            except Exception as pygame_error:
                raise ValueError(f"Failed to load audio file: {filepath}. Error: {str(pygame_error)}")
    
    def get_duration(self, sample_rate: int, num_samples: int) -> float:
        """
        Calculate audio duration in seconds.
        
        Args:
            sample_rate: Samples per second
            num_samples: Total number of samples
            
        Returns:
            Duration in seconds
        """
        return num_samples / sample_rate
    
    def extract_waveform(self, samples: np.ndarray, sample_rate: int, 
                        target_width: int = 1280) -> List[float]:
        """
        Extract and downsample waveform amplitude data.
        
        Args:
            samples: Raw audio samples
            sample_rate: Samples per second
            target_width: Target number of amplitude points (typically screen width)
            
        Returns:
            List of downsampled amplitude values
        """
        num_samples = len(samples)
        
        # Calculate how many samples per output point
        samples_per_point = max(1, num_samples // target_width)
        
        # Downsample by taking RMS (root mean square) of each chunk
        amplitudes = []
        for i in range(0, num_samples, samples_per_point):
            chunk = samples[i:i + samples_per_point]
            if len(chunk) > 0:
                # Use RMS for better representation of energy
                rms = np.sqrt(np.mean(chunk ** 2))
                amplitudes.append(float(rms))
        
        return amplitudes
    
    def extract_spectrum(self, samples: np.ndarray, sample_rate: int,
                        segment_duration: float = 0.1) -> SpectrumData:
        """
        Compute frequency spectrum and extract bass/mid/treble bands.
        
        Args:
            samples: Raw audio samples
            sample_rate: Samples per second
            segment_duration: Duration of each analysis segment in seconds
            
        Returns:
            SpectrumData containing normalized energy values for each band
        """
        # Calculate samples per segment
        samples_per_segment = int(sample_rate * segment_duration)
        num_segments = len(samples) // samples_per_segment
        
        bass_energy = []
        mid_energy = []
        treble_energy = []
        
        for i in range(num_segments):
            start_idx = i * samples_per_segment
            end_idx = start_idx + samples_per_segment
            segment = samples[start_idx:end_idx]
            
            # Compute FFT
            fft_result = np.fft.rfft(segment)
            fft_magnitude = np.abs(fft_result)
            
            # Get frequency bins
            freqs = np.fft.rfftfreq(len(segment), 1.0 / sample_rate)
            
            # Extract energy for each band
            bass_mask = (freqs >= self.BASS_RANGE[0]) & (freqs < self.BASS_RANGE[1])
            mid_mask = (freqs >= self.MID_RANGE[0]) & (freqs < self.MID_RANGE[1])
            treble_mask = (freqs >= self.TREBLE_RANGE[0]) & (freqs < self.TREBLE_RANGE[1])
            
            bass_energy.append(float(np.sum(fft_magnitude[bass_mask])))
            mid_energy.append(float(np.sum(fft_magnitude[mid_mask])))
            treble_energy.append(float(np.sum(fft_magnitude[treble_mask])))
        
        # Normalize each band to [0, 1] range
        bass_energy = self._normalize_energy(bass_energy)
        mid_energy = self._normalize_energy(mid_energy)
        treble_energy = self._normalize_energy(treble_energy)
        
        return SpectrumData(
            bass_energy=bass_energy,
            mid_energy=mid_energy,
            treble_energy=treble_energy,
            time_per_segment=segment_duration
        )
    
    def _normalize_energy(self, energy_values: List[float]) -> List[float]:
        """
        Normalize energy values to [0, 1] range.
        
        Args:
            energy_values: Raw energy values
            
        Returns:
            Normalized energy values
        """
        if not energy_values:
            return []
        
        energy_array = np.array(energy_values)
        min_val = np.min(energy_array)
        max_val = np.max(energy_array)
        
        # Avoid division by zero
        if max_val - min_val < 1e-10:
            return [0.0] * len(energy_values)
        
        normalized = (energy_array - min_val) / (max_val - min_val)
        return normalized.tolist()
    
    def process_audio_file(self, filepath: str, target_width: int = 1280) -> Tuple[WaveformData, SpectrumData]:
        """
        Complete audio processing pipeline.
        
        Args:
            filepath: Path to audio file
            target_width: Target width for waveform downsampling
            
        Returns:
            Tuple of (WaveformData, SpectrumData)
        """
        # Load audio
        samples, sample_rate = self.load_audio(filepath)
        
        # Calculate duration
        duration = self.get_duration(sample_rate, len(samples))
        
        # Extract waveform
        amplitudes = self.extract_waveform(samples, sample_rate, target_width)
        
        # Extract spectrum
        spectrum = self.extract_spectrum(samples, sample_rate)
        
        # Create waveform data object
        waveform = WaveformData(
            samples=samples,
            sample_rate=sample_rate,
            duration=duration,
            amplitudes=amplitudes
        )
        
        return waveform, spectrum
