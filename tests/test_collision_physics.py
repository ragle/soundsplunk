"""
Unit tests for CollisionPhysics module.

Tests collision response behavior:
- Ceiling collision stops player at boundary
- Floor collision stops player at boundary
- Velocity perpendicular to wall is zeroed
- Velocity parallel to wall is preserved
- Movement away from wall is allowed
"""

import unittest
import pygame
from src.collision_physics import CollisionPhysics
from src.player import Player


class TestCollisionPhysics(unittest.TestCase):
    """Test collision physics resolution."""
    
    def setUp(self):
        """Set up test fixtures."""
        pygame.init()
        # Set up a display for pygame (required for loading images)
        self.screen = pygame.display.set_mode((800, 600))
        
        self.collision_physics = CollisionPhysics()
        
        # Create a test player
        self.player = Player(
            sprite_path="assets/character-sprite.png",
            initial_position=(100.0, 100.0),
            sprite_size=(48, 48)
        )
    
    def tearDown(self):
        """Clean up after tests."""
        pygame.quit()
    
    def test_ceiling_collision_stops_player(self):
        """Test that ceiling collision stops player at boundary."""
        # Set player moving upward
        self.player.position = [100.0, 50.0]
        self.player.velocity = [0.0, -100.0]  # Moving up
        self.player._update_hitbox()
        
        # Apply ceiling collision at y=30
        ceiling_y = 30.0
        self.collision_physics.resolve_ceiling_collision(self.player, ceiling_y)
        
        # Player should be positioned so top of sprite is at ceiling
        sprite_height = self.player.sprite.get_height()
        expected_y = ceiling_y + sprite_height / 2
        self.assertAlmostEqual(self.player.position[1], expected_y, places=1)
        
        # Upward velocity should be zeroed
        self.assertEqual(self.player.velocity[1], 0.0)
    
    def test_ceiling_collision_allows_downward_movement(self):
        """Test that ceiling collision allows movement away from ceiling."""
        # Set player moving downward (away from ceiling)
        self.player.position = [100.0, 50.0]
        self.player.velocity = [0.0, 50.0]  # Moving down
        self.player._update_hitbox()
        
        # Apply ceiling collision
        ceiling_y = 30.0
        self.collision_physics.resolve_ceiling_collision(self.player, ceiling_y)
        
        # Downward velocity should be preserved (moving away from ceiling)
        self.assertEqual(self.player.velocity[1], 50.0)
    
    def test_floor_collision_stops_player(self):
        """Test that floor collision stops player at boundary."""
        # Set player moving downward
        self.player.position = [100.0, 200.0]
        self.player.velocity = [0.0, 100.0]  # Moving down
        self.player._update_hitbox()
        
        # Apply floor collision at y=220
        floor_y = 220.0
        self.collision_physics.resolve_floor_collision(self.player, floor_y)
        
        # Player should be positioned so bottom of sprite is at floor
        sprite_height = self.player.sprite.get_height()
        expected_y = floor_y - sprite_height / 2
        self.assertAlmostEqual(self.player.position[1], expected_y, places=1)
        
        # Downward velocity should be zeroed
        self.assertEqual(self.player.velocity[1], 0.0)
    
    def test_floor_collision_allows_upward_movement(self):
        """Test that floor collision allows movement away from floor."""
        # Set player moving upward (away from floor)
        self.player.position = [100.0, 200.0]
        self.player.velocity = [0.0, -50.0]  # Moving up
        self.player._update_hitbox()
        
        # Apply floor collision
        floor_y = 220.0
        self.collision_physics.resolve_floor_collision(self.player, floor_y)
        
        # Upward velocity should be preserved (moving away from floor)
        self.assertEqual(self.player.velocity[1], -50.0)
    
    def test_collision_preserves_horizontal_velocity(self):
        """Test that collision response preserves horizontal velocity."""
        # Set player with horizontal velocity
        self.player.position = [100.0, 50.0]
        self.player.velocity = [75.0, -100.0]  # Moving right and up
        self.player._update_hitbox()
        
        # Apply ceiling collision
        ceiling_y = 30.0
        self.collision_physics.resolve_ceiling_collision(self.player, ceiling_y)
        
        # Horizontal velocity should be unchanged
        self.assertEqual(self.player.velocity[0], 75.0)
        # Vertical velocity should be zeroed
        self.assertEqual(self.player.velocity[1], 0.0)
    
    def test_apply_collision_response_ceiling(self):
        """Test generic collision response for ceiling."""
        self.player.position = [100.0, 50.0]
        self.player.velocity = [0.0, -100.0]
        self.player._update_hitbox()
        
        ceiling_y = 30.0
        self.collision_physics.apply_collision_response(
            player=self.player,
            collision_type='ceiling',
            ceiling_y=ceiling_y
        )
        
        # Should have same effect as resolve_ceiling_collision
        sprite_height = self.player.sprite.get_height()
        expected_y = ceiling_y + sprite_height / 2
        self.assertAlmostEqual(self.player.position[1], expected_y, places=1)
        self.assertEqual(self.player.velocity[1], 0.0)
    
    def test_apply_collision_response_floor(self):
        """Test generic collision response for floor."""
        self.player.position = [100.0, 200.0]
        self.player.velocity = [0.0, 100.0]
        self.player._update_hitbox()
        
        floor_y = 220.0
        self.collision_physics.apply_collision_response(
            player=self.player,
            collision_type='floor',
            floor_y=floor_y
        )
        
        # Should have same effect as resolve_floor_collision
        sprite_height = self.player.sprite.get_height()
        expected_y = floor_y - sprite_height / 2
        self.assertAlmostEqual(self.player.position[1], expected_y, places=1)
        self.assertEqual(self.player.velocity[1], 0.0)
    
    def test_apply_collision_response_none(self):
        """Test that 'none' collision type does nothing."""
        original_position = list(self.player.position)
        original_velocity = list(self.player.velocity)
        
        self.collision_physics.apply_collision_response(
            player=self.player,
            collision_type='none'
        )
        
        # Position and velocity should be unchanged
        self.assertEqual(self.player.position, original_position)
        self.assertEqual(self.player.velocity, original_velocity)
    
    def test_apply_collision_response_playhead(self):
        """Test that 'playhead' collision type does nothing (no physics response)."""
        original_position = list(self.player.position)
        original_velocity = list(self.player.velocity)
        
        self.collision_physics.apply_collision_response(
            player=self.player,
            collision_type='playhead'
        )
        
        # Position and velocity should be unchanged (playhead collision only causes damage)
        self.assertEqual(self.player.position, original_position)
        self.assertEqual(self.player.velocity, original_velocity)


if __name__ == '__main__':
    unittest.main()
