"""
Manual test script for developer mode with a specific audio file.
This bypasses the file picker and directly loads the specified audio.
"""

import sys
import pygame
from src.audio_processor import AudioProcessor
from src.cave_geometry import CaveGeometry, GameConfig
from src.game_loop import GameLoop
from src.developer_mode import DeveloperMode


def main():
    """Run the game in developer mode with a specific audio file"""
    
    # Audio file path
    audio_file = "/Users/ragle/Desktop/holding_out_for_a_hero.mp3"
    
    print("=" * 60)
    print("SOUNDSPLUNK - Developer Mode Test")
    print("=" * 60)
    print(f"\nAudio File: {audio_file}")
    print("\nControls:")
    print("  W/Up Arrow    - Thrust Up (only on beat)")
    print("  S/Down Arrow  - Thrust Down")
    print("  A/Left Arrow  - Thrust Left")
    print("  D/Right Arrow - Thrust Right")
    print("\nDeveloper Mode Features:")
    print("  - Death/Game Over DISABLED")
    print("  - Parameter sliders on right side")
    print("  - Mouse to adjust sliders")
    print("  - Config auto-saves on exit")
    print("=" * 60)
    
    # Initialize developer mode
    developer_mode = DeveloperMode(enabled=True)
    
    # Create game configuration
    config = GameConfig()
    
    # Initialize audio processor
    audio_processor = AudioProcessor()
    
    try:
        print("\nLoading and preprocessing audio...")
        
        # First, load audio to get duration
        samples, sample_rate = audio_processor.load_audio(audio_file)
        duration = audio_processor.get_duration(sample_rate, len(samples))
        
        # Calculate cave width based on song duration
        playhead_speed = 200.0  # pixels per second
        cave_width = int(duration * playhead_speed)
        
        print(f"  Calculated cave width: {cave_width} pixels ({playhead_speed} px/s)")
        
        # Load and preprocess audio
        waveform, spectrum, beats = audio_processor.process_audio_file(
            audio_file, 
            target_width=cave_width
        )
        
        print(f"\n✓ Audio loaded successfully!")
        print(f"  Duration: {waveform.duration:.2f} seconds")
        print(f"  Sample Rate: {waveform.sample_rate} Hz")
        print(f"  Waveform Points: {len(waveform.amplitudes)}")
        print(f"  Spectrum Segments: {len(spectrum.bass_energy)}")
        print(f"  Beats Detected: {len(beats.beat_times)}")
        
        # Generate cave geometry
        print("\nGenerating cave geometry...")
        cave = CaveGeometry(config)
        cave.generate_from_waveform(
            amplitudes=waveform.amplitudes,
            bass_energy=spectrum.bass_energy,
            mid_energy=spectrum.mid_energy,
            treble_energy=spectrum.treble_energy
        )
        
        print(f"✓ Cave generated: {cave.get_width()} pixels wide")
        
        # Start game loop
        print("\n✓ Starting game in developer mode...\n")
        print("=" * 60)
        print("DEVELOPER MODE ACTIVE")
        print("- Collision physics enabled (player stops at walls)")
        print("- Death disabled (life decreases but game continues)")
        print("- Adjust sliders on right side with mouse")
        print("- Close window or press ESC to exit and save config")
        print("=" * 60)
        print()
        
        game_loop = GameLoop(
            cave=cave,
            audio_filepath=audio_file,
            audio_duration=waveform.duration,
            beat_times=beats.beat_times,
            config=config,
            developer_mode=developer_mode
        )
        
        # Run the game
        end_status = game_loop.run()
        
        print(f"\nGame ended: {end_status}")
        print("\n✓ Developer mode test complete!")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
