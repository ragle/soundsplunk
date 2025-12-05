"""
Unit tests for GameState module.
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from game_state import GameState


class TestGameState(unittest.TestCase):
    """Test cases for GameState."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.game_state = GameState(
            initial_life=100.0,
            collision_damage=10.0,
            audio_duration=10.0,
            cave_width=1000
        )
    
    def test_initialization(self):
        """Test GameState initialization."""
        self.assertEqual(self.game_state.life_points, 100.0)
        self.assertEqual(self.game_state.distance_score, 0.0)
        self.assertEqual(self.game_state.playhead_position, 0.0)
        self.assertEqual(self.game_state.game_status, 'playing')
        self.assertEqual(self.game_state.playhead_speed, 100.0)  # 1000 / 10
    
    def test_playhead_advancement(self):
        """Test that playhead advances with time."""
        initial_pos = self.game_state.playhead_position
        self.game_state.update(dt=1.0, player_x=50.0)
        
        # Playhead should advance by playhead_speed * dt = 100 * 1 = 100
        self.assertAlmostEqual(
            self.game_state.playhead_position,
            initial_pos + 100.0,
            places=5
        )
    
    def test_distance_score_increases(self):
        """Test that distance score increases with player movement."""
        self.game_state.update(dt=0.1, player_x=50.0)
        self.assertEqual(self.game_state.distance_score, 50.0)
        
        self.game_state.update(dt=0.1, player_x=75.0)
        self.assertEqual(self.game_state.distance_score, 75.0)
    
    def test_distance_score_does_not_decrease(self):
        """Test that distance score never decreases."""
        self.game_state.update(dt=0.1, player_x=100.0)
        self.assertEqual(self.game_state.distance_score, 100.0)
        
        # Player moves backward
        self.game_state.update(dt=0.1, player_x=50.0)
        # Score should remain at maximum
        self.assertEqual(self.game_state.distance_score, 100.0)
    
    def test_handle_collision_reduces_life(self):
        """Test that collisions reduce life points."""
        initial_life = self.game_state.life_points
        self.game_state.handle_collision('ceiling')
        
        self.assertEqual(
            self.game_state.life_points,
            initial_life - 10.0
        )
    
    def test_multiple_collisions(self):
        """Test multiple collisions reduce life correctly."""
        self.game_state.handle_collision('ceiling')
        self.game_state.handle_collision('floor')
        self.game_state.handle_collision('playhead')
        
        # 3 collisions * 10 damage = 30 damage
        self.assertEqual(self.game_state.life_points, 70.0)
    
    def test_life_does_not_go_below_zero(self):
        """Test that life points don't go negative."""
        # Cause enough collisions to deplete life
        for _ in range(15):
            self.game_state.handle_collision('ceiling')
        
        self.assertEqual(self.game_state.life_points, 0.0)
    
    def test_check_game_over_when_life_zero(self):
        """Test game over detection when life reaches zero."""
        # Deplete all life
        for _ in range(10):
            self.game_state.handle_collision('ceiling')
        
        self.assertTrue(self.game_state.check_game_over())
    
    def test_check_game_over_when_life_positive(self):
        """Test game over is false when life is positive."""
        self.assertFalse(self.game_state.check_game_over())
    
    def test_check_victory_song_complete_with_life(self):
        """Test victory when song completes with life remaining."""
        # Advance playhead to end of cave
        self.game_state.playhead_position = 1000.0
        
        self.assertTrue(self.game_state.check_victory())
    
    def test_check_victory_song_incomplete(self):
        """Test no victory when song is not complete."""
        self.game_state.playhead_position = 500.0
        
        self.assertFalse(self.game_state.check_victory())
    
    def test_check_victory_song_complete_no_life(self):
        """Test no victory when song completes but no life remaining."""
        # Deplete life
        for _ in range(10):
            self.game_state.handle_collision('ceiling')
        
        # Advance playhead to end
        self.game_state.playhead_position = 1000.0
        
        self.assertFalse(self.game_state.check_victory())
    
    def test_update_sets_game_over_status(self):
        """Test that update sets game_over status when life depletes."""
        # Deplete life
        for _ in range(10):
            self.game_state.handle_collision('ceiling')
        
        # Update should detect game over
        self.game_state.update(dt=0.1, player_x=50.0)
        
        self.assertEqual(self.game_state.game_status, 'game_over')
    
    def test_update_sets_victory_status(self):
        """Test that update sets victory status when song completes."""
        # Advance to near end of song by setting current_time
        # playhead_speed = 100 pixels/second, so 9.9 seconds = 990 pixels
        self.game_state.current_time = 9.9
        self.game_state.playhead_position = 990.0
        
        # Update with enough time to reach end (0.2 seconds = 20 pixels)
        self.game_state.update(dt=0.2, player_x=950.0)
        
        self.assertEqual(self.game_state.game_status, 'victory')
    
    def test_no_updates_after_game_over(self):
        """Test that updates don't affect state after game over."""
        # Set game over
        self.game_state.game_status = 'game_over'
        
        initial_playhead = self.game_state.playhead_position
        initial_score = self.game_state.distance_score
        
        # Try to update
        self.game_state.update(dt=1.0, player_x=100.0)
        
        # Nothing should change
        self.assertEqual(self.game_state.playhead_position, initial_playhead)
        self.assertEqual(self.game_state.distance_score, initial_score)
    
    def test_no_collision_damage_after_game_over(self):
        """Test that collisions don't affect life after game over."""
        # Set game over
        self.game_state.game_status = 'game_over'
        self.game_state.life_points = 0.0
        
        # Try to cause collision
        self.game_state.handle_collision('ceiling')
        
        # Life should remain at 0
        self.assertEqual(self.game_state.life_points, 0.0)
    
    def test_is_playing(self):
        """Test is_playing method."""
        self.assertTrue(self.game_state.is_playing())
        
        self.game_state.game_status = 'game_over'
        self.assertFalse(self.game_state.is_playing())
        
        self.game_state.game_status = 'victory'
        self.assertFalse(self.game_state.is_playing())
    
    def test_beat_tracking_initialization(self):
        """Test that beat_times can be initialized."""
        beat_times = [1.0, 2.0, 3.0, 4.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        self.assertEqual(game_state.beat_times, beat_times)
    
    def test_is_on_beat_within_window(self):
        """Test is_on_beat returns True when within beat window."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        
        # Test at exact beat time
        self.assertTrue(game_state.is_on_beat(1.0))
        
        # Test within window (±0.1 seconds)
        self.assertTrue(game_state.is_on_beat(1.05))
        self.assertTrue(game_state.is_on_beat(0.95))
        self.assertTrue(game_state.is_on_beat(2.09))  # Just inside window
        self.assertTrue(game_state.is_on_beat(1.91))  # Just inside window
    
    def test_is_on_beat_outside_window(self):
        """Test is_on_beat returns False when outside beat window."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        
        # Test outside window
        self.assertFalse(game_state.is_on_beat(0.5))
        self.assertFalse(game_state.is_on_beat(1.5))
        self.assertFalse(game_state.is_on_beat(4.0))
    
    def test_is_on_beat_uses_current_time(self):
        """Test is_on_beat uses current_time when no query_time provided."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        
        game_state.current_time = 1.05
        self.assertTrue(game_state.is_on_beat())
        
        game_state.current_time = 1.5
        self.assertFalse(game_state.is_on_beat())
    
    def test_camera_follows_player(self):
        """Test that camera updates to follow player position."""
        game_state = GameState(
            audio_duration=10.0,
            cave_width=5000
        )
        
        # Update with player at x=1000
        game_state.update(dt=0.1, player_x=1000.0)
        
        # Camera should position player at camera_player_offset from left edge
        # camera_x = player_x - camera_player_offset
        # camera_x = 1000 - 400 = 600
        self.assertAlmostEqual(game_state.camera_x, 600.0, places=1)
    
    def test_camera_does_not_go_negative(self):
        """Test that camera position doesn't go below zero."""
        game_state = GameState(
            audio_duration=10.0,
            cave_width=5000
        )
        
        # Update with player near start
        game_state.update(dt=0.1, player_x=100.0)
        
        # Camera should be clamped to 0
        self.assertEqual(game_state.camera_x, 0.0)
    
    def test_get_player_start_position(self):
        """Test that player start position is ahead of playhead."""
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000
        )
        
        start_x, start_y = game_state.get_player_start_position()
        
        # Player should start player_start_offset pixels ahead of playhead (which starts at 0)
        # Default player_start_offset is 200.0
        self.assertEqual(start_x, 200.0)
        
        # Player should start at vertical center
        self.assertEqual(start_y, 360.0)  # 720 / 2
    
    def test_current_time_updates(self):
        """Test that current_time updates with dt."""
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000
        )
        
        self.assertEqual(game_state.current_time, 0.0)
        
        game_state.update(dt=1.0, player_x=50.0)
        self.assertAlmostEqual(game_state.current_time, 1.0, places=5)
        
        game_state.update(dt=0.5, player_x=60.0)
        self.assertAlmostEqual(game_state.current_time, 1.5, places=5)
    
    def test_current_time_syncs_with_audio(self):
        """Test that current_time syncs with audio_position_ms."""
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000
        )
        
        # Update with audio position
        game_state.update(dt=0.1, player_x=50.0, audio_position_ms=2500.0)
        
        # current_time should be 2.5 seconds
        self.assertAlmostEqual(game_state.current_time, 2.5, places=5)
    
    # Tests for get_beat_multiplier() - Requirements 1.1, 1.2, 1.3
    
    def test_get_beat_multiplier_exact_beat_time_returns_1(self):
        """Test get_beat_multiplier returns 1.0 at exact beat time."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        
        # At exact beat time, should return 1.0
        self.assertEqual(game_state.get_beat_multiplier(1.0), 1.0)
        self.assertEqual(game_state.get_beat_multiplier(2.0), 1.0)
        self.assertEqual(game_state.get_beat_multiplier(3.0), 1.0)
    
    def test_get_beat_multiplier_within_beat_window_returns_1(self):
        """Test get_beat_multiplier returns 1.0 within beat_window."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        # Default beat_window is 0.1 seconds
        
        # Within beat window (±0.1s), should return 1.0
        # Use values clearly within the window to avoid floating-point edge cases
        self.assertAlmostEqual(game_state.get_beat_multiplier(1.05), 1.0, places=5)  # +0.05s
        self.assertAlmostEqual(game_state.get_beat_multiplier(0.95), 1.0, places=5)  # -0.05s
        self.assertAlmostEqual(game_state.get_beat_multiplier(2.08), 1.0, places=5)  # +0.08s
        self.assertAlmostEqual(game_state.get_beat_multiplier(1.92), 1.0, places=5)  # -0.08s from beat at 2.0
    
    def test_get_beat_multiplier_midpoint_drift_window_returns_half(self):
        """Test get_beat_multiplier returns ~0.5 at midpoint of drift window."""
        beat_times = [1.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        # Default beat_window is 0.1s, beat_drift_window is 0.2s
        # Drift window starts at 1.1s (beat + beat_window) and ends at 1.3s
        # Midpoint of drift window is at 1.2s (0.1s into drift window)
        
        midpoint_time = 1.0 + 0.1 + 0.1  # beat + beat_window + half of drift_window
        multiplier = game_state.get_beat_multiplier(midpoint_time)
        
        # At midpoint, should return ~0.5
        self.assertAlmostEqual(multiplier, 0.5, places=2)
    
    def test_get_beat_multiplier_outside_both_windows_returns_0(self):
        """Test get_beat_multiplier returns 0.0 outside both windows."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        # Default beat_window is 0.1s, beat_drift_window is 0.2s
        # Total window after beat is 0.3s
        
        # Well outside any beat window
        self.assertEqual(game_state.get_beat_multiplier(0.5), 0.0)  # Before first beat
        self.assertEqual(game_state.get_beat_multiplier(1.5), 0.0)  # Between beats
        self.assertEqual(game_state.get_beat_multiplier(4.0), 0.0)  # After all beats
    
    def test_get_beat_multiplier_empty_beat_times_returns_0(self):
        """Test get_beat_multiplier returns 0.0 when beat_times is empty."""
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=[]
        )
        
        # With no beats, should always return 0.0
        self.assertEqual(game_state.get_beat_multiplier(0.0), 0.0)
        self.assertEqual(game_state.get_beat_multiplier(1.0), 0.0)
        self.assertEqual(game_state.get_beat_multiplier(5.0), 0.0)
    
    def test_get_beat_multiplier_uses_current_time(self):
        """Test get_beat_multiplier uses current_time when no query_time provided."""
        beat_times = [1.0, 2.0, 3.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        
        # Set current_time to exact beat time
        game_state.current_time = 1.0
        self.assertEqual(game_state.get_beat_multiplier(), 1.0)
        
        # Set current_time outside windows
        game_state.current_time = 1.5
        self.assertEqual(game_state.get_beat_multiplier(), 0.0)
    
    def test_get_beat_multiplier_drift_window_linear_scaling(self):
        """Test get_beat_multiplier scales linearly through drift window."""
        beat_times = [1.0]
        game_state = GameState(
            audio_duration=10.0,
            cave_width=1000,
            beat_times=beat_times
        )
        # beat_window = 0.1s, beat_drift_window = 0.2s
        # Drift window: 1.1s to 1.3s
        
        # At start of drift window (just after beat_window), should be ~1.0
        start_drift = 1.0 + 0.1 + 0.001  # Just past beat_window
        self.assertGreater(game_state.get_beat_multiplier(start_drift), 0.99)
        
        # At 25% through drift window
        quarter_drift = 1.0 + 0.1 + 0.05  # 0.05s into drift window
        self.assertAlmostEqual(game_state.get_beat_multiplier(quarter_drift), 0.75, places=2)
        
        # At 75% through drift window
        three_quarter_drift = 1.0 + 0.1 + 0.15  # 0.15s into drift window
        self.assertAlmostEqual(game_state.get_beat_multiplier(three_quarter_drift), 0.25, places=2)
        
        # At end of drift window, should be ~0.0
        end_drift = 1.0 + 0.1 + 0.2  # At end of drift window
        self.assertAlmostEqual(game_state.get_beat_multiplier(end_drift), 0.0, places=2)


if __name__ == '__main__':
    unittest.main()

