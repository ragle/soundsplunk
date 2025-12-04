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
        # Advance to near end of song
        self.game_state.playhead_position = 990.0
        
        # Update with enough time to reach end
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


if __name__ == '__main__':
    unittest.main()

