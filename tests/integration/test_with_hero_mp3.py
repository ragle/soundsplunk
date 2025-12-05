"""
Test script to verify file loader and audio processor work with the hero MP3.
"""

from src.file_loader import FileLoader
from src.audio_processor import AudioProcessor

def main():
    print("=" * 60)
    print("Testing File Loader with Hero MP3")
    print("=" * 60)
    
    filepath = "/Users/ragle/Desktop/holding_out_for_a_hero.mp3"
    
    # Test 1: File validation
    print("\n1. Testing file validation...")
    loader = FileLoader()
    
    if loader.validate_file(filepath):
        print(f"   ✓ File validation passed: {filepath}")
    else:
        print(f"   ✗ File validation failed")
        loader.cleanup()
        return
    
    # Test 2: Audio loading and processing
    print("\n2. Testing audio loading and processing...")
    processor = AudioProcessor()
    
    try:
        waveform, spectrum = processor.process_audio_file(filepath, target_width=1280)
        
        print(f"   ✓ Audio loaded successfully!")
        print(f"\n   Audio Information:")
        print(f"   - Duration: {waveform.duration:.2f} seconds")
        print(f"   - Sample Rate: {waveform.sample_rate} Hz")
        print(f"   - Waveform Points: {len(waveform.amplitudes)}")
        print(f"   - Spectrum Segments: {len(spectrum.bass_energy)}")
        print(f"   - Time per Segment: {spectrum.time_per_segment:.3f} seconds")
        
        # Show some sample data
        print(f"\n   Sample Waveform Amplitudes (first 10):")
        for i, amp in enumerate(waveform.amplitudes[:10]):
            print(f"     [{i}] {amp:.4f}")
        
        print(f"\n   Sample Spectrum Data (first 5 segments):")
        for i in range(min(5, len(spectrum.bass_energy))):
            print(f"     [{i}] Bass: {spectrum.bass_energy[i]:.3f}, "
                  f"Mid: {spectrum.mid_energy[i]:.3f}, "
                  f"Treble: {spectrum.treble_energy[i]:.3f}")
        
    except Exception as e:
        print(f"   ✗ Error loading audio: {e}")
        import traceback
        traceback.print_exc()
        loader.cleanup()
        return
    
    loader.cleanup()
    print("\n" + "=" * 60)
    print("✓ All tests passed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
