"""
Debug version of the game that prints diagnostic information
"""

import sys
import pygame
from src.audio_processor import AudioProcessor
from src.cave_geometry import CaveGeometry, GameConfig
from src.game_state import GameState
from src.player import Player
from src.developer_mode import DeveloperMode


def main():
    """Run debug version"""
    
    audio_file = "/Users/ragle/Desktop/holding_out_for_a_hero.mp3"
    
    print("=" * 60)
    print("DEBUG MODE - Checking game state")
    print("=" * 60)
    
    # Initialize pygame
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((1280, 720))
    clock = pygame.time.Clock()
    
    # Load audio
    print("\nLoading audio...")
    audio_processor = AudioProcessor()
    
    # Calculate proper cave width
    samples, sample_rate = audio_processor.load_audio(audio_file)
    duration = audio_processor.get_duration(sample_rate, len(samples))
    playhead_speed = 200.0
    cave_width = int(duration * playhead_speed)
    print(f"  Cave width: {cave_width} pixels ({playhead_speed} px/s)")
    
    waveform, spectrum, beats = audio_processor.process_audio_file(
        audio_file, 
        target_width=cave_width
    )
    print(f"✓ Audio loaded: {waveform.duration:.2f}s, {len(beats.beat_times)} beats")
    
    # Create cave
    config = GameConfig()
    cave = CaveGeometry(config)
    cave.generate_from_waveform(
        amplitudes=waveform.amplitudes,
        bass_energy=spectrum.bass_energy,
        mid_energy=spectrum.mid_energy,
        treble_energy=spectrum.treble_energy
    )
    print(f"✓ Cave generated: {cave.get_width()} pixels wide")
    
    # Create game state
    game_state = GameState(
        audio_duration=waveform.duration,
        cave_width=cave.get_width(),
        beat_times=beats.beat_times,
        config=config
    )
    print(f"✓ Game state created")
    print(f"  - Playhead speed: {game_state.playhead_speed:.2f} px/s")
    print(f"  - Status: {game_state.game_status}")
    
    # Create player
    player = Player(
        sprite_path="assets/character-sprite.png",
        initial_position=(100.0, 360.0),
        thrust_force=config.player_thrust,
        gravity=config.player_gravity
    )
    print(f"✓ Player created at {player.position}")
    
    # Start audio
    print("\nStarting audio playback...")
    pygame.mixer.music.load(audio_file)
    pygame.mixer.music.play()
    
    # Run for a few frames
    print("\n" + "=" * 60)
    print("RUNNING GAME LOOP (5 seconds)")
    print("=" * 60)
    
    running = True
    frame = 0
    elapsed = 0.0
    
    while running and elapsed < 5.0:
        dt = clock.tick(60) / 1000.0
        elapsed += dt
        frame += 1
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # Check keys
        keys = pygame.key.get_pressed()
        up_pressed = keys[pygame.K_UP] or keys[pygame.K_w]
        right_pressed = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        
        # Check beat
        on_beat = game_state.is_on_beat()
        
        # Apply thrust
        if up_pressed:
            player.apply_thrust('up', on_beat, dt)
        if right_pressed:
            player.apply_thrust('right', True, dt)
        
        # Update player
        old_pos = player.position.copy()
        old_vel = player.velocity.copy()
        player.update(dt)
        
        # Get audio position
        audio_pos_ms = pygame.mixer.music.get_pos()
        
        # Update game state
        game_state.update(dt, player.position[0], audio_pos_ms)
        
        # Print debug info every 30 frames (0.5 seconds)
        if frame % 30 == 0:
            print(f"\nFrame {frame} (t={elapsed:.2f}s):")
            print(f"  Audio pos: {audio_pos_ms}ms")
            print(f"  Game time: {game_state.current_time:.2f}s")
            print(f"  Playhead: {game_state.playhead_position:.1f}px")
            print(f"  Player pos: ({player.position[0]:.1f}, {player.position[1]:.1f})")
            print(f"  Player vel: ({player.velocity[0]:.1f}, {player.velocity[1]:.1f})")
            print(f"  Pos change: ({player.position[0]-old_pos[0]:.2f}, {player.position[1]-old_pos[1]:.2f})")
            print(f"  Keys: UP={up_pressed}, RIGHT={right_pressed}, OnBeat={on_beat}")
            print(f"  dt: {dt:.4f}s")
        
        # Clear and render
        screen.fill((0, 0, 0))
        pygame.display.flip()
    
    print("\n" + "=" * 60)
    print("DEBUG COMPLETE")
    print("=" * 60)
    
    pygame.mixer.music.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
