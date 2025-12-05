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


@dataclass
class BeatData:
    """Container for beat detection data."""
    beat_times: List[float]  # Beat timings in seconds
    bpm: float = 120.0       # Detected BPM (tempo)
    beat_window: float = 0.1  # ±100ms window for "on beat" detection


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
                        target_width: int = 1280, 
                        target_playhead_speed: float = None,
                        audio_duration: float = None) -> List[float]:
        """
        Extract and downsample waveform amplitude data.
        
        Args:
            samples: Raw audio samples
            sample_rate: Samples per second
            target_width: Target number of amplitude points (used if target_playhead_speed is None)
            target_playhead_speed: Desired playhead speed in pixels/second (overrides target_width)
            audio_duration: Audio duration in seconds (required if using target_playhead_speed)
            
        Returns:
            List of downsampled amplitude values
        """
        num_samples = len(samples)
        
        # If target_playhead_speed is specified, calculate the required cave width
        if target_playhead_speed is not None and audio_duration is not None:
            # Cave width = playhead_speed * duration
            # This ensures the playhead moves at the desired speed
            target_width = int(target_playhead_speed * audio_duration)
        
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
    
    def detect_beats_librosa(self, samples: np.ndarray, sample_rate: int) -> Tuple[List[float], float]:
        """
        Detect beats using librosa's tempo-based beat tracking.
        
        This uses librosa's beat_track algorithm which employs dynamic programming
        to find a consistent beat grid that matches human perception of rhythm.
        
        Args:
            samples: Raw audio samples (normalized to [-1, 1])
            sample_rate: Samples per second
            
        Returns:
            Tuple of (beat_times in seconds, estimated BPM)
        """
        try:
            import librosa
            
            # Use librosa's beat_track for tempo-based detection
            tempo, beat_frames = librosa.beat.beat_track(
                y=samples,
                sr=sample_rate,
                units='frames',
                trim=True
            )
            
            # Convert frames to time
            beat_times = librosa.frames_to_time(beat_frames, sr=sample_rate)
            
            # Handle tempo as array (librosa 0.10+) or scalar
            bpm = float(tempo[0]) if hasattr(tempo, '__len__') else float(tempo)
            
            return beat_times.tolist(), bpm
            
        except ImportError as e:
            print(f"Warning: librosa not available, falling back to default beat grid: {e}")
            return self._generate_fallback_beat_grid(samples, sample_rate)
        except Exception as e:
            print(f"Warning: librosa beat detection failed: {e}")
            return self._generate_fallback_beat_grid(samples, sample_rate)
    
    def _generate_fallback_beat_grid(self, samples: np.ndarray, sample_rate: int) -> Tuple[List[float], float]:
        """
        Generate a default beat grid when librosa fails.
        
        Args:
            samples: Raw audio samples
            sample_rate: Samples per second
            
        Returns:
            Tuple of (beat_times in seconds, default BPM of 120)
        """
        duration = len(samples) / sample_rate
        default_bpm = 120.0
        beat_interval = 60.0 / default_bpm
        beat_times = [i * beat_interval for i in range(int(duration / beat_interval) + 1)]
        return beat_times, default_bpm

    def detect_beats(self, samples: np.ndarray, sample_rate: int) -> List[float]:
        """
        Detect beat timings in the audio using onset detection.
        
        This uses a simple energy-based onset detection algorithm:
        1. Compute spectral flux (change in energy between frames)
        2. Find peaks in the flux that exceed a threshold
        3. Return timestamps of detected beats
        
        Args:
            samples: Raw audio samples
            sample_rate: Samples per second
            
        Returns:
            List of beat times in seconds, sorted in ascending order
        """
        # Parameters for beat detection
        hop_length = 512  # Samples between frames
        frame_length = 2048  # Samples per frame
        
        # Compute the onset strength envelope
        # This measures energy changes over time
        onset_env = []
        prev_energy = 0.0
        
        for i in range(0, len(samples) - frame_length, hop_length):
            frame = samples[i:i + frame_length]
            
            # Compute FFT for this frame
            fft_result = np.fft.rfft(frame)
            fft_magnitude = np.abs(fft_result)
            
            # Calculate energy
            energy = np.sum(fft_magnitude)
            
            # Spectral flux: positive difference from previous frame
            flux = max(0, energy - prev_energy)
            onset_env.append(flux)
            
            prev_energy = energy
        
        if not onset_env:
            return []
        
        # Convert to numpy array for easier processing
        onset_env = np.array(onset_env)
        
        # Normalize onset envelope
        if np.max(onset_env) > 0:
            onset_env = onset_env / np.max(onset_env)
        
        # Find peaks in the onset envelope
        # A peak is a local maximum that exceeds a threshold
        threshold = 0.3  # Adjust this to control sensitivity
        min_distance = int(0.3 * sample_rate / hop_length)  # Minimum 300ms between beats
        
        beat_frames = []
        for i in range(1, len(onset_env) - 1):
            # Check if this is a local maximum
            if onset_env[i] > onset_env[i-1] and onset_env[i] > onset_env[i+1]:
                # Check if it exceeds threshold
                if onset_env[i] > threshold:
                    # Check minimum distance from previous beat
                    if not beat_frames or (i - beat_frames[-1]) >= min_distance:
                        beat_frames.append(i)
        
        # Convert frame indices to time in seconds
        beat_times = [frame * hop_length / sample_rate for frame in beat_frames]
        
        return beat_times
    
    def process_audio_file(self, filepath: str, target_width: int = 1280,
                          target_playhead_speed: float = None) -> Tuple[WaveformData, SpectrumData, BeatData]:
        """
        Complete audio processing pipeline.
        
        Args:
            filepath: Path to audio file
            target_width: Target width for waveform downsampling (used if target_playhead_speed is None)
            target_playhead_speed: Desired playhead speed in pixels/second (overrides target_width)
            
        Returns:
            Tuple of (WaveformData, SpectrumData, BeatData)
        """
        # Load audio
        samples, sample_rate = self.load_audio(filepath)
        
        # Calculate duration
        duration = self.get_duration(sample_rate, len(samples))
        
        # Extract waveform with optional target playhead speed
        amplitudes = self.extract_waveform(
            samples, sample_rate, target_width,
            target_playhead_speed=target_playhead_speed,
            audio_duration=duration
        )
        
        # Extract spectrum
        spectrum = self.extract_spectrum(samples, sample_rate)
        
        # Detect beats using librosa-based tempo tracking
        beat_times, bpm = self.detect_beats_librosa(samples, sample_rate)
        
        # Create waveform data object
        waveform = WaveformData(
            samples=samples,
            sample_rate=sample_rate,
            duration=duration,
            amplitudes=amplitudes
        )
        
        # Create beat data object with detected BPM
        beats = BeatData(beat_times=beat_times, bpm=bpm)
        
        return waveform, spectrum, beats
