"""
Checkpoint test script for Task 19
Tests developer mode and collision physics functionality
"""

import os
import json
import tempfile
import pygame
from src.developer_mode import DeveloperMode
from src.collision_physics import CollisionPhysics
from src.player import Player
from src.cave_geometry import CaveGeometry, GameConfig

# Initialize pygame for tests
pygame.init()
pygame.display.set_mode((800, 600))  # Create a display surface for image loading


def test_developer_mode_initialization():
    """Test 1: Developer mode initializes correctly with --dev flag"""
    print("\n" + "="*60)
    print("TEST 1: Developer Mode Initialization")
    print("="*60)
    
    # Test with developer mode enabled
    dev_mode = DeveloperMode(enabled=True)
    assert dev_mode.enabled == True, "Developer mode should be enabled"
    print("✓ Developer mode enabled correctly")
    
    # Test with developer mode disabled
    dev_mode_off = DeveloperMode(enabled=False)
    assert dev_mode_off.enabled == False, "Developer mode should be disabled"
    print("✓ Developer mode disabled correctly")
    
    print("✓ TEST 1 PASSED: Developer mode initialization works")


def test_slider_parameter_updates():
    """Test 2: Sliders update physics parameters in real-time"""
    print("\n" + "="*60)
    print("TEST 2: Slider Parameter Updates")
    print("="*60)
    
    dev_mode = DeveloperMode(enabled=True)
    
    # Test setting each parameter
    test_params = {
        'gravity': 1000.0,
        'thrust_force': 1500.0,
        'deceleration': 0.9,
        'max_speed_multiplier': 1.05,
        'collision_damage': 15.0
    }
    
    for param_name, value in test_params.items():
        dev_mode.set_parameter(param_name, value)
        retrieved_value = dev_mode.get_parameter(param_name)
        assert retrieved_value == value, f"Parameter {param_name} should be {value}, got {retrieved_value}"
        print(f"✓ {param_name}: {value} (updated successfully)")
    
    print("✓ TEST 2 PASSED: All slider parameters update correctly")


def test_config_save_and_load():
    """Test 3: Config file saves and loads correctly"""
    print("\n" + "="*60)
    print("TEST 3: Config Save and Load")
    print("="*60)
    
    # Use a temporary file for testing
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_config_path = f.name
    
    try:
        # Create developer mode with custom config path
        dev_mode = DeveloperMode(enabled=True, config_path=temp_config_path)
        
        # Set some parameters
        test_params = {
            'gravity': 850.0,
            'thrust_force': 1300.0,
            'deceleration': 0.88,
            'max_speed_multiplier': 1.03,
            'collision_damage': 12.0
        }
        
        for param_name, value in test_params.items():
            dev_mode.set_parameter(param_name, value)
        
        # Save config
        dev_mode.save_config()
        print("✓ Config saved to file")
        
        # Verify file exists
        assert os.path.exists(temp_config_path), "Config file should exist"
        print(f"✓ Config file exists at: {temp_config_path}")
        
        # Load config in a new instance
        dev_mode_new = DeveloperMode(enabled=True, config_path=temp_config_path)
        loaded_params = dev_mode_new.load_config()
        
        # Verify all parameters match
        for param_name, expected_value in test_params.items():
            loaded_value = loaded_params.get(param_name)
            assert loaded_value == expected_value, \
                f"Loaded {param_name} should be {expected_value}, got {loaded_value}"
            print(f"✓ {param_name}: {expected_value} (loaded correctly)")
        
        print("✓ TEST 3 PASSED: Config save/load preserves all parameters")
        
    finally:
        # Clean up temp file
        if os.path.exists(temp_config_path):
            os.remove(temp_config_path)


def test_collision_physics_ceiling():
    """Test 4: Collision physics stops player at ceiling"""
    print("\n" + "="*60)
    print("TEST 4: Ceiling Collision Physics")
    print("="*60)
    
    config = GameConfig()
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(400.0, 200.0),
        gravity=config.player_gravity,
        thrust_force=config.player_thrust
    )
    collision_physics = CollisionPhysics()
    
    # Set player moving upward toward ceiling
    player.velocity = [100.0, -300.0]  # Moving up and right
    
    ceiling_y = 150.0
    
    print(f"Before collision:")
    print(f"  Position: {player.position}")
    print(f"  Velocity: {player.velocity}")
    print(f"  Ceiling Y: {ceiling_y}")
    
    # Apply collision resolution
    collision_physics.resolve_ceiling_collision(player, ceiling_y)
    
    print(f"After collision:")
    print(f"  Position: {player.position}")
    print(f"  Velocity: {player.velocity}")
    
    # Verify player stopped at ceiling
    hitbox = player.get_hitbox()
    assert hitbox.top >= ceiling_y, f"Player should be at or below ceiling (top={hitbox.top}, ceiling={ceiling_y})"
    print(f"✓ Player stopped at ceiling boundary (Y={player.position[1]})")
    
    # Verify upward velocity zeroed
    assert player.velocity[1] >= 0, f"Upward velocity should be zeroed (vy={player.velocity[1]})"
    print(f"✓ Upward velocity zeroed (vy={player.velocity[1]})")
    
    # Verify horizontal velocity preserved
    assert player.velocity[0] == 100.0, "Horizontal velocity should be preserved"
    print(f"✓ Horizontal velocity preserved (vx={player.velocity[0]})")
    
    print("✓ TEST 4 PASSED: Ceiling collision physics works correctly")


def test_collision_physics_floor():
    """Test 5: Collision physics stops player at floor"""
    print("\n" + "="*60)
    print("TEST 5: Floor Collision Physics")
    print("="*60)
    
    config = GameConfig()
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(400.0, 500.0),
        gravity=config.player_gravity,
        thrust_force=config.player_thrust
    )
    collision_physics = CollisionPhysics()
    
    # Set player moving downward toward floor
    player.velocity = [100.0, 300.0]  # Moving down and right
    
    floor_y = 550.0
    
    print(f"Before collision:")
    print(f"  Position: {player.position}")
    print(f"  Velocity: {player.velocity}")
    print(f"  Floor Y: {floor_y}")
    
    # Apply collision resolution
    collision_physics.resolve_floor_collision(player, floor_y)
    
    print(f"After collision:")
    print(f"  Position: {player.position}")
    print(f"  Velocity: {player.velocity}")
    
    # Verify player stopped at floor
    hitbox = player.get_hitbox()
    assert hitbox.bottom <= floor_y, f"Player should be at or above floor (bottom={hitbox.bottom}, floor={floor_y})"
    print(f"✓ Player stopped at floor boundary (Y={player.position[1]})")
    
    # Verify downward velocity zeroed
    assert player.velocity[1] <= 0, f"Downward velocity should be zeroed (vy={player.velocity[1]})"
    print(f"✓ Downward velocity zeroed (vy={player.velocity[1]})")
    
    # Verify horizontal velocity preserved
    assert player.velocity[0] == 100.0, "Horizontal velocity should be preserved"
    print(f"✓ Horizontal velocity preserved (vx={player.velocity[0]})")
    
    print("✓ TEST 5 PASSED: Floor collision physics works correctly")


def test_movement_away_from_wall():
    """Test 6: Player can move away from walls after collision"""
    print("\n" + "="*60)
    print("TEST 6: Movement Away From Wall")
    print("="*60)
    
    config = GameConfig()
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(400.0, 200.0),
        gravity=config.player_gravity,
        thrust_force=config.player_thrust
    )
    collision_physics = CollisionPhysics()
    
    # Simulate ceiling collision
    player.velocity = [0.0, -100.0]  # Moving up
    ceiling_y = 150.0
    
    collision_physics.resolve_ceiling_collision(player, ceiling_y)
    print(f"After ceiling collision: velocity = {player.velocity}")
    
    # Now apply downward thrust (away from ceiling)
    player.velocity[1] = 50.0  # Moving down (away from ceiling)
    
    # Update player position
    dt = 0.016  # ~60 FPS
    old_y = player.position[1]
    player.update(dt)
    new_y = player.position[1]
    
    print(f"Applied downward velocity: {50.0}")
    print(f"Position changed from Y={old_y:.2f} to Y={new_y:.2f}")
    
    # Verify player moved away from ceiling
    assert new_y > old_y, "Player should move down (away from ceiling)"
    print(f"✓ Player moved away from ceiling (ΔY={new_y - old_y:.2f})")
    
    # Test floor collision
    player.position = [400.0, 500.0]
    player.velocity = [0.0, 100.0]  # Moving down
    floor_y = 550.0
    
    collision_physics.resolve_floor_collision(player, floor_y)
    print(f"\nAfter floor collision: velocity = {player.velocity}")
    
    # Now apply upward thrust (away from floor)
    player.velocity[1] = -50.0  # Moving up (away from floor)
    
    old_y = player.position[1]
    player.update(dt)
    new_y = player.position[1]
    
    print(f"Applied upward velocity: {-50.0}")
    print(f"Position changed from Y={old_y:.2f} to Y={new_y:.2f}")
    
    # Verify player moved away from floor
    assert new_y < old_y, "Player should move up (away from floor)"
    print(f"✓ Player moved away from floor (ΔY={new_y - old_y:.2f})")
    
    print("✓ TEST 6 PASSED: Player can move away from walls")


def main():
    """Run all checkpoint tests"""
    print("\n" + "="*70)
    print(" CHECKPOINT 19: Developer Mode and Collision Physics Tests")
    print("="*70)
    
    try:
        test_developer_mode_initialization()
        test_slider_parameter_updates()
        test_config_save_and_load()
        test_collision_physics_ceiling()
        test_collision_physics_floor()
        test_movement_away_from_wall()
        
        print("\n" + "="*70)
        print(" ✓ ALL CHECKPOINT TESTS PASSED!")
        print("="*70)
        print("\nSummary:")
        print("  ✓ Developer mode initialization works")
        print("  ✓ Sliders update parameters in real-time")
        print("  ✓ Config file saves and loads correctly")
        print("  ✓ Collision physics stops player at ceiling")
        print("  ✓ Collision physics stops player at floor")
        print("  ✓ Player can move away from walls after collision")
        print("\n" + "="*70)
        
        return True
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
