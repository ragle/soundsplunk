"""
Test the main.py flow with a specific file path (bypassing file picker).
"""

import sys
from src.file_loader import FileLoader
from src.audio_processor import AudioProcessor


def main():
    """Test main flow with specific file."""
    filepath = "/Users/ragle/Desktop/holding_out_for_a_hero.mp3"
    
    print("=" * 60)
    print("SOUNDSPLUNK - Music-Driven Cave Runner")
    print("=" * 60)
    
    # Initialize components
    file_loader = FileLoader()
    audio_processor = AudioProcessor()
    
    try:
        print(f"\nUsing file: {filepath}")
        
        # Validate the file
        if not file_loader.validate_file(filepath):
            print("\n✗ File validation failed")
            return
        
        print(f"✓ File validation passed")
        print("\nLoading and processing audio...")
        
        # Process the audio file
        try:
            waveform, spectrum = audio_processor.process_audio_file(filepath)
            
            print(f"\n✓ Audio loaded successfully!")
            print(f"  Duration: {waveform.duration:.2f} seconds ({waveform.duration/60:.1f} minutes)")
            print(f"  Sample Rate: {waveform.sample_rate} Hz")
            print(f"  Waveform Points: {len(waveform.amplitudes)}")
            print(f"  Spectrum Segments: {len(spectrum.bass_energy)}")
            
            print("\n[Game initialization would happen here]")
            print("Game loop not yet implemented - coming soon!")
            
        except ValueError as e:
            file_loader.show_error("Audio Loading Error", str(e))
            print(f"\n✗ Error loading audio: {e}")
            return
        
    finally:
        # Clean up resources
        file_loader.cleanup()
    
    print("\nThank you for playing Soundsplunk!")


if __name__ == "__main__":
    main()
