"""
Tests for forward momentum constraint at 33% screen width.
"""
import pytest
import pygame
from src.player import Player


@pytest.fixture(scope="module", autouse=True)
def init_pygame():
    """Initialize pygame for all tests in this module."""
    pygame.init()
    pygame.display.set_mode((1, 1))  # Minimal display for testing
    yield
    pygame.quit()


def test_forward_momentum_constraint_at_threshold():
    """
    Test that player velocity is constrained when at 33% threshold.
    
    When player reaches 33% of screen width ahead of playhead,
    horizontal velocity should be capped to playhead speed.
    """
    # Create player
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(500.0, 360.0),
        thrust_force=1200.0,
        playhead_speed=100.0,
        max_speed_multiplier=1.5  # Allow higher speed initially
    )
    
    # Set player velocity higher than playhead speed
    player.velocity[0] = 150.0  # 1.5x playhead speed
    
    # Screen parameters
    screen_width = 1280
    playhead_speed = 100.0
    
    # Position player at exactly 33% threshold ahead of playhead
    # Camera at 0, playhead at 100, player should be at 100 + (1280 * 0.33) = 522.4
    camera_x = 0.0
    playhead_x = 100.0
    player.position[0] = 100.0 + (screen_width * 0.33)  # At threshold
    
    # Apply constraint
    player.constrain_forward_momentum(playhead_x, camera_x, screen_width, playhead_speed)
    
    # Velocity should be capped to playhead speed
    assert player.velocity[0] == playhead_speed, \
        f"Expected velocity {playhead_speed}, got {player.velocity[0]}"


def test_forward_momentum_constraint_beyond_threshold():
    """
    Test that player velocity is constrained when beyond 33% threshold.
    """
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(600.0, 360.0),
        thrust_force=1200.0,
        playhead_speed=100.0,
        max_speed_multiplier=1.5
    )
    
    # Set player velocity higher than playhead speed
    player.velocity[0] = 150.0
    
    screen_width = 1280
    playhead_speed = 100.0
    
    # Position player beyond 33% threshold
    camera_x = 0.0
    playhead_x = 100.0
    player.position[0] = 100.0 + (screen_width * 0.5)  # Beyond threshold (50%)
    
    # Apply constraint
    player.constrain_forward_momentum(playhead_x, camera_x, screen_width, playhead_speed)
    
    # Velocity should be capped to playhead speed
    assert player.velocity[0] == playhead_speed


def test_forward_momentum_no_constraint_below_threshold():
    """
    Test that player velocity is NOT constrained when below 33% threshold.
    """
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(300.0, 360.0),
        thrust_force=1200.0,
        playhead_speed=100.0,
        max_speed_multiplier=1.5
    )
    
    # Set player velocity higher than playhead speed
    original_velocity = 150.0
    player.velocity[0] = original_velocity
    
    screen_width = 1280
    playhead_speed = 100.0
    
    # Position player below 33% threshold
    camera_x = 0.0
    playhead_x = 100.0
    player.position[0] = 100.0 + (screen_width * 0.2)  # Below threshold (20%)
    
    # Apply constraint
    player.constrain_forward_momentum(playhead_x, camera_x, screen_width, playhead_speed)
    
    # Velocity should remain unchanged
    assert player.velocity[0] == original_velocity, \
        f"Expected velocity {original_velocity}, got {player.velocity[0]}"


def test_forward_momentum_constraint_with_update():
    """
    Test that constraint is applied during update() method.
    """
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(500.0, 360.0),
        thrust_force=1200.0,
        playhead_speed=100.0,
        max_speed_multiplier=1.5
    )
    
    # Set player velocity higher than playhead speed
    player.velocity[0] = 150.0
    
    screen_width = 1280
    playhead_speed = 100.0
    camera_x = 0.0
    playhead_x = 100.0
    
    # Position player at threshold
    player.position[0] = 100.0 + (screen_width * 0.33)
    
    # Call update with constraint parameters
    player.update(
        dt=0.016,
        playhead_x=playhead_x,
        camera_x=camera_x,
        screen_width=screen_width,
        playhead_speed=playhead_speed
    )
    
    # Velocity should be capped to playhead speed
    # Note: deceleration is applied before constraint, so velocity will be slightly less
    # than 150.0 but should still be capped to playhead_speed
    assert player.velocity[0] <= playhead_speed, \
        f"Expected velocity <= {playhead_speed}, got {player.velocity[0]}"


def test_forward_momentum_maintains_distance_at_threshold():
    """
    Test that player maintains constant distance when at threshold with no input.
    
    When at 33% threshold with velocity equal to playhead speed,
    the distance should remain constant over time.
    """
    player = Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(500.0, 360.0),
        thrust_force=1200.0,
        playhead_speed=100.0,
        max_speed_multiplier=1.5,
        deceleration=1.0  # No air resistance for this test
    )
    
    screen_width = 1280
    playhead_speed = 100.0
    dt = 0.016
    
    # Position player at threshold
    camera_x = 0.0
    playhead_x = 100.0
    player.position[0] = playhead_x + (screen_width * 0.33)
    
    # Set velocity to playhead speed
    player.velocity[0] = playhead_speed
    
    # Calculate initial distance
    initial_distance = player.position[0] - playhead_x
    
    # Update player
    player.update(
        dt=dt,
        playhead_x=playhead_x,
        camera_x=camera_x,
        screen_width=screen_width,
        playhead_speed=playhead_speed
    )
    
    # Simulate playhead moving at same speed
    playhead_x += playhead_speed * dt
    
    # Calculate new distance
    new_distance = player.position[0] - playhead_x
    
    # Distance should remain approximately constant (within floating point tolerance)
    assert abs(new_distance - initial_distance) < 1.0, \
        f"Distance changed from {initial_distance} to {new_distance}"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
