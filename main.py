"""
Soundsplunk - A music-driven cave runner game
Main entry point for the application
"""

import sys
import argparse
from src.file_loader import FileLoader
from src.audio_processor import AudioProcessor
from src.cave_geometry import CaveGeometry
from src.game_state import GameConfig
from src.game_loop import GameLoop
from src.developer_mode import DeveloperMode


def parse_arguments():
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="Soundsplunk - A music-driven cave runner game"
    )
    parser.add_argument(
        '--dev',
        action='store_true',
        help='Enable developer mode with real-time parameter tuning'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug output for shutdown and game loop'
    )
    return parser.parse_args()


# Global debug flag
DEBUG = False


def debug_print(message: str):
    """Print debug message if debug mode is enabled."""
    if DEBUG:
        print(message)


def main():
    """Main entry point for Soundsplunk game"""
    global DEBUG
    
    # Parse command-line arguments
    args = parse_arguments()
    
    # Set global debug flag
    DEBUG = args.debug
    
    # Set debug flag in other modules
    if DEBUG:
        import src.game_loop as game_loop_module
        import src.shutdown_handler as shutdown_handler_module
        game_loop_module.DEBUG = True
        shutdown_handler_module.DEBUG = True
    
    print("=" * 60)
    print("SOUNDSPLUNK - Music-Driven Cave Runner")
    if args.dev:
        print("*** DEVELOPER MODE ENABLED ***")
    if args.debug:
        print("*** DEBUG MODE ENABLED ***")
    print("=" * 60)
    print("\nControls:")
    print("  W/Up Arrow    - Thrust Up")
    print("  S/Down Arrow  - Thrust Down")
    print("  A/Left Arrow  - Thrust Left")
    print("  D/Right Arrow - Thrust Right")
    print("  SPACE         - Continue (after game ends)")
    if args.dev:
        print("\nDeveloper Mode:")
        print("  Mouse         - Adjust parameter sliders")
        print("  Death/Game Over disabled")
    print("=" * 60)
    
    # Initialize developer mode
    developer_mode = DeveloperMode(enabled=args.dev)
    
    # Create game configuration with default values
    config = GameConfig()
    
    # Always load config from file - this updates slider values and returns params
    print("\nLoading configuration from file...")
    config_params = developer_mode.load_config()
    
    # Apply loaded parameters to config
    if 'gravity' in config_params:
        config.player_gravity = config_params['gravity']
    if 'thrust_force' in config_params:
        config.player_thrust = config_params['thrust_force']
    if 'deceleration' in config_params:
        config.player_deceleration = config_params['deceleration']
    if 'max_speed_multiplier' in config_params:
        config.player_max_speed_multiplier = config_params['max_speed_multiplier']
    if 'collision_damage' in config_params:
        config.collision_damage = config_params['collision_damage']
    if 'cave_ceiling_color' in config_params:
        config.cave_ceiling_color = config_params['cave_ceiling_color']
    if 'cave_floor_color' in config_params:
        config.cave_floor_color = config_params['cave_floor_color']
    if 'beat_window' in config_params:
        config.beat_window = config_params['beat_window']
    if 'beat_drift_window' in config_params:
        config.beat_drift_window = config_params['beat_drift_window']
    if 'proximity_boost_zone' in config_params:
        config.proximity_boost_zone = config_params['proximity_boost_zone']
    if 'proximity_boost_multiplier' in config_params:
        config.proximity_boost_multiplier = config_params['proximity_boost_multiplier']
    if 'beat_marker_opacity' in config_params:
        config.beat_marker_opacity = config_params['beat_marker_opacity']
    
    print("✓ Configuration loaded")
    if args.dev:
        print("Developer mode: Parameters adjustable via sliders")
    
    # Initialize file loader and audio processor
    file_loader = FileLoader()
    audio_processor = AudioProcessor()
    
    # Main game loop - allows returning to file picker after game ends
    while True:
        try:
            # Show file picker to select audio file
            print("\nPlease select an audio file to begin...")
            try:
                filepath = file_loader.prompt_for_audio_file()
            except KeyboardInterrupt:
                print("\n\nFile selection cancelled by user (Ctrl+C).")
                filepath = None
            
            if filepath is None:
                print("\nNo file selected. Exiting...")
                break
            
            print(f"\n✓ Selected: {filepath}")
            print("\nLoading and preprocessing audio...")
            
            # Load and preprocess audio (waveform, spectrum, and beat detection)
            try:
                # Use target playhead speed for consistent gameplay
                # This speed is tuned to work with the player physics
                target_playhead_speed = 150.0  # pixels per second (tuned for playability)
                
                print(f"  Target playhead speed: {target_playhead_speed} px/s")
                
                # Process audio with target playhead speed
                # This will automatically calculate the correct cave width
                waveform, spectrum, beats = audio_processor.process_audio_file(
                    filepath, 
                    target_playhead_speed=target_playhead_speed
                )
                
                print(f"\n✓ Audio loaded successfully!")
                print(f"  Duration: {waveform.duration:.2f} seconds")
                print(f"  Sample Rate: {waveform.sample_rate} Hz")
                print(f"  Waveform Points: {len(waveform.amplitudes)}")
                print(f"  Spectrum Segments: {len(spectrum.bass_energy)}")
                print(f"  Beats Detected: {len(beats.beat_times)}")
                print(f"  Detected BPM: {beats.bpm:.1f}")
                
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
                beat_times=beats.beat_times,
                bpm=beats.bpm,
                config=config,
                developer_mode=developer_mode
            )
            
            # Run the game and get the end status
            end_status = game_loop.run()
            
            # Handle game end (victory/game over)
            print(f"\nGame ended: {end_status}")
            
            # Check if user quit the game (closed window)
            # If so, exit the main loop
            if end_status == 'playing':  # Game was quit before ending
                print("\nGame closed by user. Exiting...")
                break
            
            # Ask if user wants to play again
            print("\nReturning to file selection...")
            print("Select another song to play again, or press Ctrl-C to exit.")
            
        except KeyboardInterrupt:
            print("\n\nGame interrupted by user (Ctrl+C).")
            break
        except SystemExit:
            print("\n\nExiting...")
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
