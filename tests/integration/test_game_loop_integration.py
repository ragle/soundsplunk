"""
Integration tests for game loop with new features.

Tests that the game loop properly integrates:
- Forward momentum constraint (passing playhead_x, camera_x, screen_width to player.update())
- Shutdown flag checking each loop iteration
- Shutdown handler cleanup on exit
"""

import unittest
import pygame
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from src.game_loop import GameLoop
from src.cave_geometry import CaveGeometry
from src.game_state import GameConfig


class TestGameLoopIntegration(unittest.TestCase):
    """Integration tests for game loop with new features."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Initialize pygame for testing
        pygame.init()
        pygame.mixer.init()
        
        # Create a simple test cave
        waveform = [0.5] * 1000  # Simple flat waveform
        bass_energy = [0.5] * 1000  # Simple bass energy
        mid_energy = [0.5] * 1000  # Simple mid energy
        treble_energy = [0.5] * 1000  # Simple treble energy
        self.cave = CaveGeometry()
        self.cave.generate_from_waveform(waveform, bass_energy, mid_energy, treble_energy)
        
        # Create test config
        self.config = GameConfig()
        self.config.screen_width = 1280
        self.config.screen_height = 720
        
        # Mock audio file
        self.audio_filepath = "test_audio.mp3"
        self.audio_duration = 10.0
        self.beat_times = [1.0, 2.0, 3.0]
    
    def tearDown(self):
        """Clean up after tests."""
        pygame.quit()
    
    @patch('pygame.mixer.music.load')
    @patch('pygame.mixer.music.play')
    def test_player_update_receives_all_parameters(self, mock_play, mock_load):
        """Test that player.update() receives playhead_x, camera_x, and screen_width."""
        # Create game loop
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.audio_filepath,
            audio_duration=self.audio_duration,
            beat_times=self.beat_times,
            config=self.config
        )
        
        # Mock player.update to track calls
        original_update = game_loop.player.update
        call_args = []
        
        def mock_update(*args, **kwargs):
            call_args.append((args, kwargs))
            return original_update(*args, **kwargs)
        
        game_loop.player.update = mock_update
        
        # Run one update cycle
        dt = 0.016  # ~60 FPS
        game_loop.update(dt)
        
        # Verify player.update was called with all required parameters
        self.assertEqual(len(call_args), 1)
        args, kwargs = call_args[0]
        
        # Check that dt is passed as first arg
        self.assertAlmostEqual(args[0], dt, places=3)
        
        # Check that all keyword arguments are present
        self.assertIn('playhead_x', kwargs)
        self.assertIn('camera_x', kwargs)
        self.assertIn('screen_width', kwargs)
        self.assertIn('playhead_speed', kwargs)
        
        # Verify values are reasonable
        self.assertIsNotNone(kwargs['playhead_x'])
        self.assertIsNotNone(kwargs['camera_x'])
        self.assertEqual(kwargs['screen_width'], self.config.screen_width)
        self.assertIsNotNone(kwargs['playhead_speed'])
    
    @patch('pygame.mixer.music.load')
    @patch('pygame.mixer.music.play')
    def test_shutdown_flag_checked_in_loop(self, mock_play, mock_load):
        """Test that shutdown flag is checked each loop iteration."""
        # Create game loop
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.audio_filepath,
            audio_duration=self.audio_duration,
            beat_times=self.beat_times,
            config=self.config
        )
        
        # Track number of iterations
        iteration_count = [0]
        original_update = game_loop.update
        
        def mock_update(dt):
            iteration_count[0] += 1
            # Trigger shutdown after 3 iterations
            if iteration_count[0] >= 3:
                game_loop.shutdown_handler.initiate_shutdown()
            return original_update(dt)
        
        game_loop.update = mock_update
        
        # Mock pygame.event.get to return empty list
        with patch('pygame.event.get', return_value=[]):
            # Run the game loop
            game_loop.run()
        
        # Verify loop stopped after shutdown was triggered
        # Should be exactly 3 iterations (shutdown triggered on 3rd, loop exits before 4th)
        self.assertEqual(iteration_count[0], 3)
    
    @patch('pygame.mixer.music.load')
    @patch('pygame.mixer.music.play')
    def test_shutdown_handler_called_on_exit(self, mock_play, mock_load):
        """Test that shutdown handler cleanup is called when loop exits."""
        # Create game loop
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.audio_filepath,
            audio_duration=self.audio_duration,
            beat_times=self.beat_times,
            config=self.config
        )
        
        # Mock shutdown handler cleanup
        cleanup_called = [False]
        original_cleanup = game_loop.shutdown_handler.cleanup_resources
        
        def mock_cleanup():
            cleanup_called[0] = True
            return original_cleanup()
        
        game_loop.shutdown_handler.cleanup_resources = mock_cleanup
        
        # Trigger immediate shutdown
        game_loop.shutdown_handler.initiate_shutdown()
        
        # Mock pygame.event.get to return empty list
        with patch('pygame.event.get', return_value=[]):
            # Run the game loop (should exit immediately)
            game_loop.run()
        
        # Verify cleanup was called
        self.assertTrue(cleanup_called[0], "Shutdown handler cleanup should be called on exit")
    
    @patch('pygame.mixer.music.load')
    @patch('pygame.mixer.music.play')
    def test_ctrl_c_triggers_clean_shutdown(self, mock_play, mock_load):
        """Test that Ctrl-C (KeyboardInterrupt) triggers clean shutdown."""
        # Create game loop
        game_loop = GameLoop(
            cave=self.cave,
            audio_filepath=self.audio_filepath,
            audio_duration=self.audio_duration,
            beat_times=self.beat_times,
            config=self.config
        )
        
        # Track shutdown calls
        shutdown_initiated = [False]
        original_initiate = game_loop.shutdown_handler.initiate_shutdown
        
        def mock_initiate(*args, **kwargs):
            shutdown_initiated[0] = True
            return original_initiate(*args, **kwargs)
        
        game_loop.shutdown_handler.initiate_shutdown = mock_initiate
        
        # Mock pygame.event.get to raise KeyboardInterrupt
        def raise_keyboard_interrupt():
            raise KeyboardInterrupt()
        
        with patch('pygame.event.get', side_effect=raise_keyboard_interrupt):
            # Run the game loop (should catch KeyboardInterrupt)
            game_loop.run()
        
        # Verify shutdown was initiated
        self.assertTrue(shutdown_initiated[0], "Shutdown should be initiated on Ctrl-C")


if __name__ == '__main__':
    unittest.main()
