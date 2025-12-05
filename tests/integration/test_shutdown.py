"""
Integration tests for shutdown handling in the game loop.

Tests cover:
- Shutdown handler integration with game loop
- Clean exit on pygame.QUIT event
- Clean exit on ESC key
- Config saving in developer mode during shutdown
"""

import unittest
import pygame
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from src.game_loop import GameLoop
from src.cave_geometry import CaveGeometry
from src.game_state import GameConfig
from src.developer_mode import DeveloperMode


class TestShutdownIntegration(unittest.TestCase):
    """Integration tests for shutdown handling."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create config
        self.config = GameConfig()
        
        # Create a simple cave for testing
        waveform = [0.5] * 1000
        bass_energy = [0.5] * 1000
        mid_energy = [0.5] * 1000
        treble_energy = [0.5] * 1000
        self.cave = CaveGeometry(config=self.config)
        self.cave.generate_from_waveform(waveform, bass_energy, mid_energy, treble_energy)
        
        # Create a temporary audio file path
        self.temp_audio = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
        self.temp_audio.close()
    
    def tearDown(self):
        """Clean up after tests."""
        # Remove temporary audio file
        if os.path.exists(self.temp_audio.name):
            os.remove(self.temp_audio.name)
        
        # Quit pygame if initialized
        try:
            pygame.quit()
        except:
            pass
    
    def test_shutdown_handler_initialized(self):
        """Test that shutdown handler is initialized in game loop."""
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.temp_audio.name,
            audio_duration=10.0,
            config=self.config
        )
        
        # Verify shutdown handler exists
        self.assertIsNotNone(game_loop.shutdown_handler)
        self.assertFalse(game_loop.shutdown_handler.should_shutdown())
        
        # Cleanup
        game_loop.shutdown()
    
    def test_quit_event_triggers_shutdown(self):
        """Test that pygame.QUIT event triggers shutdown."""
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.temp_audio.name,
            audio_duration=10.0,
            config=self.config
        )
        
        # Create a QUIT event
        quit_event = pygame.event.Event(pygame.QUIT)
        
        # Handle the event
        game_loop.handle_input([quit_event])
        
        # Verify shutdown was initiated
        self.assertTrue(game_loop.shutdown_handler.should_shutdown())
        self.assertFalse(game_loop.running)
        
        # Cleanup
        game_loop.shutdown()
    
    def test_escape_key_triggers_shutdown(self):
        """Test that ESC key triggers shutdown."""
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.temp_audio.name,
            audio_duration=10.0,
            config=self.config
        )
        
        # Create an ESC key event
        esc_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
        
        # Handle the event
        game_loop.handle_input([esc_event])
        
        # Verify shutdown was initiated
        self.assertTrue(game_loop.shutdown_handler.should_shutdown())
        self.assertFalse(game_loop.running)
        
        # Cleanup
        game_loop.shutdown()
    
    def test_shutdown_saves_config_in_dev_mode(self):
        """Test that shutdown saves config when in developer mode."""
        # Create a temporary config file
        temp_config = tempfile.NamedTemporaryFile(suffix='.json', delete=False)
        temp_config.close()
        
        try:
            # Create developer mode
            dev_mode = DeveloperMode(enabled=True, config_path=temp_config.name)
            
            # Create game loop with developer mode
            game_loop = GameLoop(
                cave=self.cave,
                audio_filepath=self.temp_audio.name,
                audio_duration=10.0,
                config=self.config,
                developer_mode=dev_mode
            )
            
            # Mock the save_config method to track if it's called
            dev_mode.save_config = Mock()
            
            # Create a QUIT event
            quit_event = pygame.event.Event(pygame.QUIT)
            
            # Handle the event
            game_loop.handle_input([quit_event])
            
            # Verify shutdown was initiated
            self.assertTrue(game_loop.shutdown_handler.should_shutdown())
            
            # Note: save_config is called during initiate_shutdown in handle_input
            # The mock should have been called
            dev_mode.save_config.assert_called()
            
            # Cleanup
            game_loop.shutdown()
        finally:
            # Remove temporary config file
            if os.path.exists(temp_config.name):
                os.remove(temp_config.name)
    
    def test_shutdown_method_cleans_resources(self):
        """Test that shutdown method properly cleans resources."""
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.temp_audio.name,
            audio_duration=10.0,
            config=self.config
        )
        
        # Mock the cleanup_resources method
        game_loop.shutdown_handler.cleanup_resources = Mock()
        
        # Call shutdown
        game_loop.shutdown()
        
        # Verify cleanup was called
        game_loop.shutdown_handler.cleanup_resources.assert_called_once()
    
    def test_shutdown_timeout_configured(self):
        """Test that shutdown timeout is configured from GameConfig."""
        config = GameConfig(shutdown_timeout=5.0)
        
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.temp_audio.name,
            audio_duration=10.0,
            config=config
        )
        
        # Verify timeout is set correctly
        self.assertEqual(game_loop.shutdown_handler.shutdown_timeout, 5.0)
        
        # Cleanup
        game_loop.shutdown()


if __name__ == '__main__':
    unittest.main()
