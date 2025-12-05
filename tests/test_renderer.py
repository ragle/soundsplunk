"""
Unit tests for the Renderer module.
"""

import unittest
import pygame
import sys
from src.renderer import Renderer
from src.cave_geometry import CaveGeometry, GameConfig
from src.player import Player
from src.game_state import GameState


class TestRenderer(unittest.TestCase):
    """Test cases for Renderer class."""
    
    @classmethod
    def setUpClass(cls):
        """Initialize Pygame once for all tests."""
        pygame.init()
        pygame.display.set_mode((1, 1))  # Minimal display for testing
    
    @classmethod
    def tearDownClass(cls):
        """Clean up Pygame."""
        pygame.quit()
    
    def setUp(self):
        """Set up test fixtures."""
        self.screen = pygame.Surface((1280, 720))
        self.renderer = Renderer(self.screen)
        self.config = GameConfig()
    
    def test_renderer_initialization(self):
        """Test that renderer initializes correctly."""
        self.assertIsNotNone(self.renderer.screen)
        self.assertEqual(self.renderer.screen_width, 1280)
        self.assertEqual(self.renderer.screen_height, 720)
        self.assertIsNotNone(self.renderer.ui_font)
        self.assertIsNotNone(self.renderer.title_font)
    
    def test_clear_screen(self):
        """Test that clear_screen fills screen with black."""
        self.renderer.clear_screen()
        # Check a few pixels to verify they're black
        color = self.screen.get_at((0, 0))
        self.assertEqual(color[:3], (0, 0, 0))
    
    def test_render_ui(self):
        """Test UI rendering with life and score."""
        # Should not raise any exceptions
        self.renderer.render_ui(100.0, 500.0)
        self.renderer.render_ui(50.5, 1234.7)
        self.renderer.render_ui(0.0, 0.0)
    
    def test_render_playhead(self):
        """Test playhead rendering."""
        # Should not raise any exceptions
        self.renderer.render_playhead(100.0, 0.0)
        self.renderer.render_playhead(500.0, 200.0)
        
        # Test playhead off-screen (should not crash)
        self.renderer.render_playhead(-100.0, 0.0)
        self.renderer.render_playhead(2000.0, 0.0)
    
    def test_render_end_screen_victory(self):
        """Test victory screen rendering."""
        self.renderer.render_end_screen('victory', 1000.0, 50.0)
        # Should not raise any exceptions
    
    def test_render_end_screen_game_over(self):
        """Test game over screen rendering."""
        self.renderer.render_end_screen('game_over', 500.0, 0.0)
        # Should not raise any exceptions
    
    def test_render_cave_empty(self):
        """Test cave rendering with empty cave (should not crash)."""
        cave = CaveGeometry(self.config)
        # Empty cave - should handle gracefully
        self.renderer.render_cave(cave, 0.0)
    
    def test_render_cave_with_data(self):
        """Test cave rendering with actual waveform data."""
        cave = CaveGeometry(self.config)
        
        # Generate simple test waveform
        amplitudes = [0.5, 0.6, 0.7, 0.6, 0.5] * 100
        bass = [0.8] * 500
        mid = [0.5] * 500
        treble = [0.3] * 500
        
        cave.generate_from_waveform(amplitudes, bass, mid, treble)
        
        # Should render without errors
        self.renderer.render_cave(cave, 0.0)
        self.renderer.render_cave(cave, 100.0)
    
    def test_render_player(self):
        """Test player rendering."""
        # Create a simple test sprite
        test_sprite = pygame.Surface((32, 32))
        test_sprite.fill((255, 0, 0))
        
        # Save temporary sprite
        pygame.image.save(test_sprite, '/tmp/test_sprite.png')
        
        player = Player('/tmp/test_sprite.png', (100, 100))
        
        # Should render without errors
        self.renderer.render_player(player, 0.0)
        self.renderer.render_player(player, 50.0)
    
    def test_render_beat_indicator(self):
        """Test beat indicator rendering."""
        # Should render without errors when on beat
        self.renderer.render_beat_indicator(True)
        
        # Should render without errors when off beat (no visual)
        self.renderer.render_beat_indicator(False)


if __name__ == '__main__':
    unittest.main()
