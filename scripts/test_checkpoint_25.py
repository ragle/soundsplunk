#!/usr/bin/env python3
"""
Checkpoint 25 validation script.

Tests the following features:
1. Cave renders with black ceiling and floor
2. Player cannot exceed 33% screen width ahead of playhead
3. Ctrl-C exits cleanly without hanging
4. Config saves correctly on exit in developer mode
5. Window close exits cleanly
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.renderer import Renderer
from src.cave_geometry import CaveGeometry
from src.player import Player
from src.game_state import GameState
from src.developer_mode import DeveloperMode
from src.shutdown_handler import ShutdownHandler
import pygame
import json
import tempfile


def test_cave_black_color():
    """Test that cave ceiling and floor use black color."""
    print("Testing cave black color rendering...")
    
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    
    # Create renderer
    renderer = Renderer(screen)
    
    # Check that cave colors are black
    assert renderer.cave_ceiling_color == (0, 0, 0), f"Expected black ceiling, got {renderer.cave_ceiling_color}"
    assert renderer.cave_floor_color == (0, 0, 0), f"Expected black floor, got {renderer.cave_floor_color}"
    
    pygame.quit()
    print("✓ Cave renders with black ceiling and floor")


def test_forward_momentum_constraint():
    """Test that player cannot exceed 33% screen width ahead of playhead."""
    print("\nTesting forward momentum constraint...")
    
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    
    try:
        # Create player
        player = Player(sprite_path='assets/character-sprite.png', initial_position=(500, 300))
        
        # Set up scenario where player is at 33% threshold
        screen_width = 1280
        playhead_x = 100
        camera_x = 0
        
        # Player at 33% of screen width ahead of playhead
        player.position = [playhead_x + (screen_width * 0.33), 300]
        player.velocity = [500, 0]  # Fast horizontal velocity
        
        playhead_speed = 200  # pixels/second
        
        # Apply constraint
        player.constrain_forward_momentum(playhead_x, camera_x, screen_width, playhead_speed)
        
        # Velocity should be capped to playhead speed
        assert player.velocity[0] <= playhead_speed, f"Player velocity {player.velocity[0]} exceeds playhead speed {playhead_speed}"
        
        print(f"✓ Player velocity constrained to {player.velocity[0]} (playhead speed: {playhead_speed})")
    finally:
        pygame.quit()


def test_shutdown_handler():
    """Test that shutdown handler is properly configured."""
    print("\nTesting shutdown handler...")
    
    shutdown_handler = ShutdownHandler(shutdown_timeout=2.0)
    
    # Check timeout is set
    assert shutdown_handler.shutdown_timeout == 2.0, "Shutdown timeout not set correctly"
    
    # Test that shutdown flag can be set
    shutdown_handler.initiate_shutdown()
    assert shutdown_handler.should_shutdown(), "Shutdown flag not set"
    
    print("✓ Shutdown handler configured with 2 second timeout")


def test_config_save_in_dev_mode():
    """Test that config saves correctly in developer mode."""
    print("\nTesting config save in developer mode...")
    
    # Create temporary config file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        config_path = f.name
    
    try:
        # Create developer mode instance
        dev_mode = DeveloperMode(enabled=True, config_path=config_path)
        
        # Set some custom values
        dev_mode.set_parameter('gravity', 500.0)
        dev_mode.set_parameter('thrust_force', 1500.0)
        
        # Save config
        dev_mode.save_config()
        
        # Verify file exists
        assert os.path.exists(config_path), "Config file not created"
        
        # Load and verify contents
        with open(config_path, 'r') as f:
            config_data = json.load(f)
        
        assert config_data['gravity'] == 500.0, f"Gravity not saved correctly: {config_data['gravity']}"
        assert config_data['thrust_force'] == 1500.0, f"Thrust force not saved correctly: {config_data['thrust_force']}"
        
        print("✓ Config saves correctly in developer mode")
        
    finally:
        # Clean up
        if os.path.exists(config_path):
            os.remove(config_path)


def test_player_constraint_integration():
    """Test player constraint with actual update method."""
    print("\nTesting player constraint integration...")
    
    # Initialize pygame
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    
    try:
        player = Player(sprite_path='assets/character-sprite.png', initial_position=(500, 300))
        
        screen_width = 1280
        playhead_x = 100
        camera_x = 0
        playhead_speed = 200
        
        # Position player beyond 33% threshold
        player.position = [playhead_x + (screen_width * 0.4), 300]
        player.velocity = [600, 0]  # Very fast
        
        # Update player (which should apply constraint)
        player.update(0.016, playhead_x, camera_x, screen_width, playhead_speed)
        
        # After update, velocity should be constrained
        assert player.velocity[0] <= playhead_speed * 1.1, f"Player velocity {player.velocity[0]} not properly constrained"
        
        print(f"✓ Player constraint works in update method")
    finally:
        pygame.quit()


def main():
    """Run all checkpoint tests."""
    print("=" * 60)
    print("CHECKPOINT 25 VALIDATION")
    print("=" * 60)
    
    try:
        test_cave_black_color()
        test_forward_momentum_constraint()
        test_shutdown_handler()
        test_config_save_in_dev_mode()
        test_player_constraint_integration()
        
        print("\n" + "=" * 60)
        print("ALL CHECKPOINT 25 TESTS PASSED ✓")
        print("=" * 60)
        print("\nManual tests still needed:")
        print("1. Run game and verify cave renders with black ceiling/floor")
        print("2. Run game and verify player cannot exceed 33% screen width")
        print("3. Press Ctrl-C during gameplay and verify clean exit")
        print("4. Run with --dev flag, adjust parameters, exit, verify config saved")
        print("5. Close window during gameplay and verify clean exit")
        
        return 0
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
