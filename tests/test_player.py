"""
Tests for Player class, specifically the apply_thrust() method with graduated thrust
and proximity boost functionality.

Requirements tested:
- 1.1: Vertical thrust within beat window applies 100% thrust
- 1.2: Vertical thrust in drift window applies scaled thrust
- 1.3: Vertical thrust outside windows applies 0% thrust
- 2.1: Proximity boost multiplies downward thrust near ceiling
- 2.2: Proximity boost multiplies upward thrust near floor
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


@pytest.fixture
def player():
    """Create a player instance for testing."""
    return Player(
        sprite_path='assets/character-sprite.png',
        initial_position=(500.0, 360.0),
        thrust_force=1000.0,  # Use round number for easier calculations
        playhead_speed=100.0,
        gravity=0.0  # Disable gravity for thrust tests
    )


class TestApplyThrustBeatMultiplier:
    """Tests for beat_multiplier parameter in apply_thrust()."""
    
    def test_vertical_thrust_full_beat_multiplier(self, player):
        """
        Test that vertical thrust applies 100% when beat_multiplier is 1.0.
        Requirements: 1.1
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        
        # Apply upward thrust with full beat multiplier
        player.apply_thrust('up', beat_multiplier=1.0, dt=dt)
        
        expected_change = player.thrust_force * dt * 1.0
        actual_change = initial_vy - player.velocity[1]
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_vertical_thrust_half_beat_multiplier(self, player):
        """
        Test that vertical thrust applies 50% when beat_multiplier is 0.5.
        Requirements: 1.2
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        
        # Apply upward thrust with half beat multiplier (simulating drift window)
        player.apply_thrust('up', beat_multiplier=0.5, dt=dt)
        
        expected_change = player.thrust_force * dt * 0.5
        actual_change = initial_vy - player.velocity[1]
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_vertical_thrust_zero_beat_multiplier(self, player):
        """
        Test that vertical thrust applies 0% when beat_multiplier is 0.0.
        Requirements: 1.3
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        
        # Apply upward thrust with zero beat multiplier (outside windows)
        player.apply_thrust('up', beat_multiplier=0.0, dt=dt)
        
        # Velocity should not change
        assert player.velocity[1] == initial_vy, \
            f"Expected no velocity change, but velocity changed to {player.velocity[1]}"
    
    def test_downward_thrust_scales_with_beat_multiplier(self, player):
        """
        Test that downward thrust also scales with beat_multiplier.
        Requirements: 1.1, 1.2
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        
        # Apply downward thrust with 0.75 beat multiplier
        player.apply_thrust('down', beat_multiplier=0.75, dt=dt)
        
        expected_change = player.thrust_force * dt * 0.75
        actual_change = player.velocity[1] - initial_vy
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"


class TestApplyThrustProximityBoost:
    """Tests for proximity_boost parameter in apply_thrust()."""
    
    def test_upward_thrust_with_proximity_boost(self, player):
        """
        Test that upward thrust is multiplied by proximity_boost (near floor).
        Requirements: 2.2
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        proximity_boost = 1.5
        
        # Apply upward thrust with proximity boost (simulating near floor)
        player.apply_thrust('up', beat_multiplier=1.0, proximity_boost=proximity_boost, dt=dt)
        
        expected_change = player.thrust_force * dt * 1.0 * proximity_boost
        actual_change = initial_vy - player.velocity[1]
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_downward_thrust_with_proximity_boost(self, player):
        """
        Test that downward thrust is multiplied by proximity_boost (near ceiling).
        Requirements: 2.1
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        proximity_boost = 2.0
        
        # Apply downward thrust with proximity boost (simulating near ceiling)
        player.apply_thrust('down', beat_multiplier=1.0, proximity_boost=proximity_boost, dt=dt)
        
        expected_change = player.thrust_force * dt * 1.0 * proximity_boost
        actual_change = player.velocity[1] - initial_vy
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_no_proximity_boost_default(self, player):
        """
        Test that default proximity_boost is 1.0 (no boost).
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        
        # Apply thrust without specifying proximity_boost
        player.apply_thrust('up', beat_multiplier=1.0, dt=dt)
        
        expected_change = player.thrust_force * dt * 1.0  # No boost
        actual_change = initial_vy - player.velocity[1]
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"


class TestApplyThrustCombinedMultipliers:
    """Tests for combined beat_multiplier and proximity_boost effects."""
    
    def test_combined_multiplier_effect(self, player):
        """
        Test that beat_multiplier and proximity_boost multiply together.
        Requirements: 1.1, 2.2
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        beat_multiplier = 0.8
        proximity_boost = 1.5
        
        # Apply thrust with both multipliers
        player.apply_thrust('up', beat_multiplier=beat_multiplier, 
                           proximity_boost=proximity_boost, dt=dt)
        
        expected_change = player.thrust_force * dt * beat_multiplier * proximity_boost
        actual_change = initial_vy - player.velocity[1]
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_zero_beat_multiplier_negates_proximity_boost(self, player):
        """
        Test that zero beat_multiplier results in zero thrust even with proximity boost.
        Requirements: 1.3
        """
        initial_vy = player.velocity[1]
        dt = 0.016
        
        # Apply thrust with zero beat multiplier but high proximity boost
        player.apply_thrust('up', beat_multiplier=0.0, proximity_boost=3.0, dt=dt)
        
        # Velocity should not change (0 * 3.0 = 0)
        assert player.velocity[1] == initial_vy, \
            f"Expected no velocity change, but velocity changed to {player.velocity[1]}"


class TestApplyThrustHorizontal:
    """Tests for horizontal thrust (should ignore multipliers)."""
    
    def test_horizontal_thrust_ignores_beat_multiplier(self, player):
        """
        Test that horizontal thrust always applies at full power regardless of beat_multiplier.
        """
        initial_vx = player.velocity[0]
        dt = 0.016
        
        # Apply right thrust with zero beat multiplier
        player.apply_thrust('right', beat_multiplier=0.0, dt=dt)
        
        expected_change = player.thrust_force * dt  # Full power
        actual_change = player.velocity[0] - initial_vx
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_horizontal_thrust_ignores_proximity_boost(self, player):
        """
        Test that horizontal thrust ignores proximity_boost parameter.
        """
        initial_vx = player.velocity[0]
        dt = 0.016
        
        # Apply left thrust with high proximity boost
        player.apply_thrust('left', beat_multiplier=1.0, proximity_boost=2.0, dt=dt)
        
        expected_change = player.thrust_force * dt  # Full power, no boost
        actual_change = initial_vx - player.velocity[0]
        
        assert abs(actual_change - expected_change) < 0.001, \
            f"Expected velocity change {expected_change}, got {actual_change}"
    
    def test_left_thrust_always_works(self, player):
        """
        Test that left thrust works even with zero beat_multiplier.
        """
        initial_vx = player.velocity[0]
        dt = 0.016
        
        player.apply_thrust('left', beat_multiplier=0.0, dt=dt)
        
        # Velocity should decrease (moving left)
        assert player.velocity[0] < initial_vx, \
            "Left thrust should decrease horizontal velocity"
    
    def test_right_thrust_always_works(self, player):
        """
        Test that right thrust works even with zero beat_multiplier.
        """
        initial_vx = player.velocity[0]
        dt = 0.016
        
        player.apply_thrust('right', beat_multiplier=0.0, dt=dt)
        
        # Velocity should increase (moving right)
        assert player.velocity[0] > initial_vx, \
            "Right thrust should increase horizontal velocity"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])


class TestConstrainForwardMomentum:
    """
    Tests for constrain_forward_momentum() method.
    
    Requirements tested:
    - 3.1: Velocity capped to playhead speed when beyond lead distance cap
    - 3.2: Velocity unconstrained when within lead distance cap
    """
    
    def test_velocity_capped_when_beyond_threshold(self, player):
        """
        Test that horizontal velocity is capped to playhead_speed when player
        exceeds the lead distance cap ahead of playhead.
        Requirements: 3.1
        """
        # Set up scenario: player is far ahead of playhead with high velocity
        playhead_x = 100.0
        camera_x = 0.0
        screen_width = 1280
        playhead_speed = 100.0
        lead_distance_cap = 0.33
        
        # Calculate threshold
        threshold = screen_width * lead_distance_cap  # 422.4 pixels
        
        # Position player beyond threshold (playhead_x + threshold + extra)
        player.position[0] = playhead_x + threshold + 50  # 50 pixels beyond threshold
        player.velocity[0] = 200.0  # Higher than playhead_speed
        
        player.constrain_forward_momentum(
            playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap
        )
        
        # Velocity should be capped to playhead_speed
        assert player.velocity[0] == playhead_speed, \
            f"Expected velocity {playhead_speed}, got {player.velocity[0]}"
    
    def test_velocity_unconstrained_when_within_threshold(self, player):
        """
        Test that horizontal velocity is not constrained when player is within
        the lead distance cap ahead of playhead.
        Requirements: 3.2
        """
        # Set up scenario: player is within threshold with high velocity
        playhead_x = 100.0
        camera_x = 0.0
        screen_width = 1280
        playhead_speed = 100.0
        lead_distance_cap = 0.33
        
        # Calculate threshold
        threshold = screen_width * lead_distance_cap  # 422.4 pixels
        
        # Position player within threshold
        player.position[0] = playhead_x + threshold - 100  # 100 pixels before threshold
        original_velocity = 200.0
        player.velocity[0] = original_velocity
        
        player.constrain_forward_momentum(
            playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap
        )
        
        # Velocity should remain unchanged
        assert player.velocity[0] == original_velocity, \
            f"Expected velocity {original_velocity}, got {player.velocity[0]}"
    
    def test_position_clamped_at_threshold_boundary(self, player):
        """
        Test that player position is clamped to not exceed the threshold.
        Requirements: 3.1
        """
        # Set up scenario: player position exceeds threshold
        playhead_x = 100.0
        camera_x = 0.0
        screen_width = 1280
        playhead_speed = 100.0
        lead_distance_cap = 0.33
        
        # Calculate threshold and max allowed position
        threshold = screen_width * lead_distance_cap  # 422.4 pixels
        max_allowed_x = playhead_x + threshold  # 522.4 pixels
        
        # Position player beyond threshold
        player.position[0] = playhead_x + threshold + 100  # 100 pixels beyond threshold
        player.velocity[0] = 150.0
        
        player.constrain_forward_momentum(
            playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap
        )
        
        # Position should be clamped to max allowed
        assert player.position[0] == max_allowed_x, \
            f"Expected position {max_allowed_x}, got {player.position[0]}"
    
    def test_velocity_not_capped_if_already_below_playhead_speed(self, player):
        """
        Test that velocity is not modified if already below playhead_speed,
        even when beyond threshold.
        Requirements: 3.1
        """
        # Set up scenario: player beyond threshold but velocity already low
        playhead_x = 100.0
        camera_x = 0.0
        screen_width = 1280
        playhead_speed = 100.0
        lead_distance_cap = 0.33
        
        threshold = screen_width * lead_distance_cap
        
        # Position player beyond threshold with low velocity
        player.position[0] = playhead_x + threshold + 50
        original_velocity = 50.0  # Already below playhead_speed
        player.velocity[0] = original_velocity
        
        player.constrain_forward_momentum(
            playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap
        )
        
        # Velocity should remain unchanged (already below cap)
        assert player.velocity[0] == original_velocity, \
            f"Expected velocity {original_velocity}, got {player.velocity[0]}"
    
    def test_custom_lead_distance_cap(self, player):
        """
        Test that custom lead_distance_cap values work correctly.
        Requirements: 3.1, 3.2
        """
        playhead_x = 100.0
        camera_x = 0.0
        screen_width = 1280
        playhead_speed = 100.0
        lead_distance_cap = 0.5  # 50% of screen width
        
        threshold = screen_width * lead_distance_cap  # 640 pixels
        
        # Position player just beyond threshold
        player.position[0] = playhead_x + threshold + 10
        player.velocity[0] = 200.0
        
        player.constrain_forward_momentum(
            playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap
        )
        
        # Velocity should be capped
        assert player.velocity[0] == playhead_speed, \
            f"Expected velocity {playhead_speed}, got {player.velocity[0]}"
        
        # Position should be clamped
        max_allowed_x = playhead_x + threshold
        assert player.position[0] == max_allowed_x, \
            f"Expected position {max_allowed_x}, got {player.position[0]}"
    
    def test_exactly_at_threshold_triggers_constraint(self, player):
        """
        Test that being exactly at the threshold triggers the constraint.
        Requirements: 3.1
        """
        playhead_x = 100.0
        camera_x = 0.0
        screen_width = 1280
        playhead_speed = 100.0
        lead_distance_cap = 0.33
        
        threshold = screen_width * lead_distance_cap
        
        # Position player exactly at threshold
        player.position[0] = playhead_x + threshold
        player.velocity[0] = 200.0
        
        player.constrain_forward_momentum(
            playhead_x, camera_x, screen_width, playhead_speed, lead_distance_cap
        )
        
        # Velocity should be capped (>= threshold triggers constraint)
        assert player.velocity[0] == playhead_speed, \
            f"Expected velocity {playhead_speed}, got {player.velocity[0]}"
