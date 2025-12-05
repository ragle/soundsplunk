#!/usr/bin/env python3
"""
Test script to verify playhead synchronization fixes.
Tests that the playhead speed, camera positioning, and player physics work correctly.

Run from project root:
    python tests/integration/test_playhead_sync.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.audio_processor import AudioProcessor
from src.cave_geometry import CaveGeometry, GameConfig
from src.game_state import GameState
from src.player import Player

def test_playhead_sync():
    """Test that playhead synchronization works correctly."""
    
    print("Testing Playhead Synchronization Fixes")
    print("=" * 60)
    
    # Test 1: Target playhead speed calculation
    print("\n1. Testing target playhead speed calculation...")
    
    # Simulate a 30-second song with target speed of 150 px/s
    target_speed = 150.0
    duration = 30.0
    expected_cave_width = int(target_speed * duration)  # 4500 pixels
    
    print(f"   Target speed: {target_speed} px/s")
    print(f"   Song duration: {duration} seconds")
    print(f"   Expected cave width: {expected_cave_width} pixels")
    
    # Test 2: GameConfig has all required attributes
    print("\n2. Testing GameConfig attributes...")
    config = GameConfig()
    
    required_attrs = [
        'camera_player_offset',
        'player_start_offset',
        'player_max_speed_multiplier',
        'screen_width',
        'screen_height'
    ]
    
    for attr in required_attrs:
        if hasattr(config, attr):
            value = getattr(config, attr)
            print(f"   ✓ {attr}: {value}")
        else:
            print(f"   ✗ MISSING: {attr}")
            return False
    
    # Test 3: Player max speed calculation
    print("\n3. Testing player max speed calculation...")
    playhead_speed = target_speed
    player_max_speed = playhead_speed * config.player_max_speed_multiplier
    
    print(f"   Playhead speed: {playhead_speed} px/s")
    print(f"   Max speed multiplier: {config.player_max_speed_multiplier}")
    print(f"   Player max speed: {player_max_speed} px/s")
    print(f"   Player advantage: {player_max_speed - playhead_speed:.2f} px/s ({(config.player_max_speed_multiplier - 1) * 100:.1f}%)")
    
    # Test 4: Camera positioning
    print("\n4. Testing camera positioning...")
    
    # Create a mock game state
    game_state = GameState(
        audio_duration=duration,
        cave_width=expected_cave_width,
        config=config
    )
    
    # Simulate player at position 1000
    player_x = 1000.0
    game_state._update_camera(player_x)
    
    expected_camera_x = player_x - config.camera_player_offset
    actual_camera_x = game_state.get_camera_x()
    
    print(f"   Player X: {player_x}")
    print(f"   Camera offset: {config.camera_player_offset}")
    print(f"   Expected camera X: {expected_camera_x}")
    print(f"   Actual camera X: {actual_camera_x}")
    
    if abs(actual_camera_x - expected_camera_x) < 0.1:
        print("   ✓ Camera positioning correct")
    else:
        print("   ✗ Camera positioning incorrect")
        return False
    
    # Test 5: Player starting position
    print("\n5. Testing player starting position...")
    
    start_x, start_y = game_state.get_player_start_position()
    expected_start_x = game_state.playhead_position + config.player_start_offset
    
    print(f"   Playhead position: {game_state.playhead_position}")
    print(f"   Start offset: {config.player_start_offset}")
    print(f"   Expected start X: {expected_start_x}")
    print(f"   Actual start X: {start_x}")
    print(f"   Start Y: {start_y}")
    
    if abs(start_x - expected_start_x) < 0.1:
        print("   ✓ Starting position correct")
    else:
        print("   ✗ Starting position incorrect")
        return False
    
    # Test 6: Playhead speed calculation
    print("\n6. Testing playhead speed calculation...")
    
    calculated_speed = game_state.get_playhead_speed()
    expected_speed = expected_cave_width / duration
    
    print(f"   Cave width: {expected_cave_width}")
    print(f"   Duration: {duration}")
    print(f"   Expected speed: {expected_speed} px/s")
    print(f"   Calculated speed: {calculated_speed} px/s")
    
    if abs(calculated_speed - expected_speed) < 0.1:
        print("   ✓ Playhead speed correct")
    else:
        print("   ✗ Playhead speed incorrect")
        return False
    
    print("\n" + "=" * 60)
    print("✓ All tests passed!")
    print("\nKey Parameters:")
    print(f"  - Target playhead speed: {target_speed} px/s")
    print(f"  - Player max speed: {player_max_speed:.1f} px/s")
    print(f"  - Camera offset: {config.camera_player_offset} px")
    print(f"  - Start offset: {config.player_start_offset} px")
    print(f"  - Max speed advantage: {(config.player_max_speed_multiplier - 1) * 100:.1f}%")
    
    return True

if __name__ == "__main__":
    success = test_playhead_sync()
    exit(0 if success else 1)
