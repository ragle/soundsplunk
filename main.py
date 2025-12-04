"""
Soundsplunk - A music-driven cave runner game
Main entry point for the application
"""

import sys
from src.file_loader import FileLoader
from src.audio_processor import AudioProcessor
from src.cave_geometry import CaveGeometry, GameConfig
from src.game_loop import GameLoop


def main():
    """Main entry point for Soundsplunk game"""
    print("=" * 60)
    print("SOUNDSPLUNK - Music-Driven Cave Runner")
    print("=" * 60)
    print("\nControls:")
    print("  W/Up Arrow    - Thrust Up")
    print("  S/Down Arrow  - Thrust Down")
    print("  A/Left Arrow  - Thrust Left")
    print("  D/Right Arrow - Thrust Right")
    print("  SPACE         - Continue (after game ends)")
    print("=" * 60)
    
    # Create game configuration with default values
    config = GameConfig()
    
    # Initialize file loader and audio processor
    file_loader = FileLoader()
    audio_processor = AudioProcessor()
    
    # Main game loop - allows returning to file picker after game ends
    while True:
        try:
            # Show file picker to select audio file
            print("\nPlease select an audio file to begin...")
            filepath = file_loader.prompt_for_audio_file()
            
            if filepath is None:
                print("\nNo file selected. Exiting...")
                break
            
            print(f"\n✓ Selected: {filepath}")
            print("\nLoading and preprocessing audio...")
            
            # Load and preprocess audio (waveform and spectrum)
            try:
                waveform, spectrum = audio_processor.process_audio_file(
                    filepath, 
                    target_width=config.screen_width
                )
                
                print(f"\n✓ Audio loaded successfully!")
                print(f"  Duration: {waveform.duration:.2f} seconds")
                print(f"  Sample Rate: {waveform.sample_rate} Hz")
                print(f"  Waveform Points: {len(waveform.amplitudes)}")
                print(f"  Spectrum Segments: {len(spectrum.bass_energy)}")
                
            except ValueError as e:
                file_loader.show_error("Audio Loading Error", str(e))
                print(f"\n✗ Error loading audio: {e}")
                continue  # Return to file picker
            
            # Generate cave geometry from waveform
            print("\nGenerating cave geometry...")
            cave = CaveGeometry(config)
            cave.generate_from_waveform(
                amplitudes=waveform.amplitudes,
                bass_energy=spectrum.bass_energy,
                mid_energy=spectrum.mid_energy,
                treble_energy=spectrum.treble_energy
            )
            
            print(f"✓ Cave generated: {cave.get_width()} pixels wide")
            
            # Initialize player, game state, collision detector, renderer
            # (These are initialized inside GameLoop)
            print("\nInitializing game systems...")
            
            # Start game loop
            print("✓ Starting game...\n")
            game_loop = GameLoop(
                cave=cave,
                audio_filepath=filepath,
                audio_duration=waveform.duration,
                config=config
            )
            
            # Run the game and get the end status
            end_status = game_loop.run()
            
            # Handle game end (victory/game over)
            print(f"\nGame ended: {end_status}")
            
            # Ask if user wants to play again
            print("\nReturning to file selection...")
            print("Select another song to play again, or cancel to exit.")
            
        except KeyboardInterrupt:
            print("\n\nGame interrupted by user.")
            break
        except Exception as e:
            print(f"\n✗ Unexpected error: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            
            # Ask if user wants to try again
            try:
                response = input("\nWould you like to try again? (y/n): ").strip().lower()
                if response != 'y':
                    break
            except:
                break
    
    # Clean up resources
    file_loader.cleanup()
    print("\nThank you for playing Soundsplunk!")


if __name__ == "__main__":
    main()
