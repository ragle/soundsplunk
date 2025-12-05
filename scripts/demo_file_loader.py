"""
Demonstration of the complete file loader flow.
This shows how the file loader integrates with the audio processor.
"""

from src.file_loader import FileLoader, TKINTER_AVAILABLE
from src.audio_processor import AudioProcessor


def demo_with_specific_file():
    """Demo using the hero MP3 file."""
    print("=" * 70)
    print("SOUNDSPLUNK FILE LOADER DEMO")
    print("=" * 70)
    
    if not TKINTER_AVAILABLE:
        print("\nNote: tkinter is not available - using command-line fallback mode")
    
    filepath = "/Users/ragle/Desktop/holding_out_for_a_hero.mp3"
    
    print(f"\nTesting with: {filepath}")
    print("-" * 70)
    
    # Initialize components
    loader = FileLoader()
    processor = AudioProcessor()
    
    try:
        # Step 1: Validate file
        print("\n[Step 1] Validating file...")
        if not loader.validate_file(filepath):
            print("  ✗ Validation failed")
            return
        print("  ✓ File is valid")
        
        # Step 2: Load and process audio
        print("\n[Step 2] Loading and processing audio...")
        try:
            waveform, spectrum = processor.process_audio_file(filepath, target_width=1280)
            print("  ✓ Audio processing complete")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return
        
        # Step 3: Display results
        print("\n[Step 3] Audio Analysis Results:")
        print(f"  Duration:          {waveform.duration:.2f} seconds ({waveform.duration/60:.1f} minutes)")
        print(f"  Sample Rate:       {waveform.sample_rate:,} Hz")
        print(f"  Waveform Points:   {len(waveform.amplitudes):,}")
        print(f"  Spectrum Segments: {len(spectrum.bass_energy):,}")
        print(f"  Segment Duration:  {spectrum.time_per_segment:.3f} seconds")
        
        # Step 4: Show data quality
        print("\n[Step 4] Data Quality Check:")
        
        # Check waveform
        non_zero_waveform = sum(1 for a in waveform.amplitudes if a > 0.001)
        waveform_pct = (non_zero_waveform / len(waveform.amplitudes)) * 100
        print(f"  Waveform: {non_zero_waveform}/{len(waveform.amplitudes)} points have amplitude > 0.001 ({waveform_pct:.1f}%)")
        
        # Check spectrum
        non_zero_bass = sum(1 for b in spectrum.bass_energy if b > 0.01)
        non_zero_mid = sum(1 for m in spectrum.mid_energy if m > 0.01)
        non_zero_treble = sum(1 for t in spectrum.treble_energy if t > 0.01)
        
        print(f"  Bass Energy:   {non_zero_bass}/{len(spectrum.bass_energy)} segments > 0.01")
        print(f"  Mid Energy:    {non_zero_mid}/{len(spectrum.mid_energy)} segments > 0.01")
        print(f"  Treble Energy: {non_zero_treble}/{len(spectrum.treble_energy)} segments > 0.01")
        
        # Step 5: Show sample data
        print("\n[Step 5] Sample Data (first 10 points):")
        print("  Waveform Amplitudes:")
        for i in range(min(10, len(waveform.amplitudes))):
            print(f"    [{i:2d}] {waveform.amplitudes[i]:.6f}")
        
        print("\n  Spectrum Data (first 5 segments):")
        for i in range(min(5, len(spectrum.bass_energy))):
            print(f"    [{i:2d}] B:{spectrum.bass_energy[i]:.3f} M:{spectrum.mid_energy[i]:.3f} T:{spectrum.treble_energy[i]:.3f}")
        
        print("\n" + "=" * 70)
        print("✓ DEMO COMPLETE - File loader is working correctly!")
        print("=" * 70)
        
        print("\nNext Steps:")
        print("  - Task 9: Implement main game loop")
        print("  - Task 10: Wire everything together")
        print("  - The file loader is ready to integrate with the game!")
        
    finally:
        loader.cleanup()


if __name__ == "__main__":
    demo_with_specific_file()
