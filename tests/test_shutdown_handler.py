"""
Unit tests for ShutdownHandler module.

Tests cover:
- Signal handler registration
- Shutdown flag management
- Resource cleanup
- Configuration saving with timeout
- Clean exit handling
"""

import unittest
import signal
import time
from unittest.mock import Mock, patch, call
from src.shutdown_handler import ShutdownHandler


class TestShutdownHandler(unittest.TestCase):
    """Test cases for ShutdownHandler class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.handler = ShutdownHandler(shutdown_timeout=2.0)
    
    def tearDown(self):
        """Clean up after tests."""
        # Restore original signal handlers
        if hasattr(self.handler, 'original_sigint_handler') and self.handler.original_sigint_handler:
            signal.signal(signal.SIGINT, self.handler.original_sigint_handler)
    
    def test_initialization(self):
        """Test ShutdownHandler initialization."""
        self.assertEqual(self.handler.shutdown_timeout, 2.0)
        self.assertFalse(self.handler.shutdown_flag)
        self.assertIsNone(self.handler.original_sigint_handler)
        self.assertEqual(len(self.handler.cleanup_callbacks), 0)
        # New config saver attributes
        self.assertIsNone(self.handler._config_saver)
        self.assertFalse(self.handler._save_config_on_shutdown)
    
    def test_register_signal_handlers(self):
        """Test signal handler registration."""
        # Store original handler
        original_handler = signal.getsignal(signal.SIGINT)
        
        # Register our handler
        self.handler.register_signal_handlers()
        
        # Verify handler was registered
        current_handler = signal.getsignal(signal.SIGINT)
        self.assertNotEqual(current_handler, original_handler)
        self.assertEqual(self.handler.original_sigint_handler, original_handler)
    
    def test_initiate_shutdown_sets_flag(self):
        """Test that initiate_shutdown sets the shutdown flag."""
        self.assertFalse(self.handler.shutdown_flag)
        
        self.handler.initiate_shutdown()
        
        self.assertTrue(self.handler.shutdown_flag)
    
    def test_initiate_shutdown_with_config_saver(self):
        """Test shutdown with configuration saving."""
        config_saver = Mock()
        
        self.handler.initiate_shutdown(save_config=True, config_saver=config_saver)
        
        # Verify config saver was called
        config_saver.assert_called_once()
        self.assertTrue(self.handler.shutdown_flag)
    
    def test_initiate_shutdown_without_config_saver(self):
        """Test shutdown without configuration saving."""
        self.handler.initiate_shutdown(save_config=False)
        
        self.assertTrue(self.handler.shutdown_flag)
    
    def test_initiate_shutdown_idempotent(self):
        """Test that multiple shutdown calls don't cause issues."""
        config_saver = Mock()
        
        self.handler.initiate_shutdown(save_config=True, config_saver=config_saver)
        self.handler.initiate_shutdown(save_config=True, config_saver=config_saver)
        
        # Config saver should only be called once (first shutdown)
        config_saver.assert_called_once()
    
    def test_should_shutdown(self):
        """Test should_shutdown method."""
        self.assertFalse(self.handler.should_shutdown())
        
        self.handler.initiate_shutdown()
        
        self.assertTrue(self.handler.should_shutdown())
    
    def test_add_cleanup_callback(self):
        """Test adding cleanup callbacks."""
        callback1 = Mock()
        callback2 = Mock()
        
        self.handler.add_cleanup_callback(callback1)
        self.handler.add_cleanup_callback(callback2)
        
        self.assertEqual(len(self.handler.cleanup_callbacks), 2)
    
    @patch('src.shutdown_handler.pygame')
    def test_cleanup_resources(self, mock_pygame):
        """Test resource cleanup."""
        # Setup mocks
        mock_pygame.mixer.get_init.return_value = True
        
        # Add cleanup callbacks
        callback1 = Mock()
        callback2 = Mock()
        self.handler.add_cleanup_callback(callback1)
        self.handler.add_cleanup_callback(callback2)
        
        # Call cleanup
        self.handler.cleanup_resources()
        
        # Verify callbacks were called
        callback1.assert_called_once()
        callback2.assert_called_once()
        
        # Verify pygame cleanup
        mock_pygame.mixer.music.stop.assert_called_once()
        mock_pygame.mixer.quit.assert_called_once()
        mock_pygame.quit.assert_called_once()
    
    @patch('src.shutdown_handler.pygame')
    def test_cleanup_resources_handles_exceptions(self, mock_pygame):
        """Test that cleanup continues even if callbacks fail."""
        # Setup mocks
        mock_pygame.mixer.get_init.return_value = True
        
        # Add callbacks that raise exceptions
        callback1 = Mock(side_effect=Exception("Callback 1 failed"))
        callback2 = Mock()
        self.handler.add_cleanup_callback(callback1)
        self.handler.add_cleanup_callback(callback2)
        
        # Call cleanup - should not raise exception
        self.handler.cleanup_resources()
        
        # Verify both callbacks were attempted
        callback1.assert_called_once()
        callback2.assert_called_once()
        
        # Verify pygame cleanup still happened
        mock_pygame.quit.assert_called_once()
    
    def test_config_save_timeout_warning(self):
        """Test that slow config saves trigger timeout warning."""
        # Create a slow config saver
        def slow_saver():
            time.sleep(0.1)  # Sleep for 100ms
        
        # Set very short timeout
        handler = ShutdownHandler(shutdown_timeout=0.05)
        
        # This should complete but print a warning
        handler.initiate_shutdown(save_config=True, config_saver=slow_saver)
        
        self.assertTrue(handler.shutdown_flag)
    
    def test_restore_signal_handlers(self):
        """Test restoring original signal handlers."""
        # Store original handler
        original_handler = signal.getsignal(signal.SIGINT)
        
        # Register our handler
        self.handler.register_signal_handlers()
        
        # Verify it changed
        self.assertNotEqual(signal.getsignal(signal.SIGINT), original_handler)
        
        # Restore
        self.handler.restore_signal_handlers()
        
        # Verify it's back to original
        self.assertEqual(signal.getsignal(signal.SIGINT), original_handler)
    
    def test_set_config_saver(self):
        """Test setting config saver for signal-triggered shutdown."""
        config_saver = Mock()
        
        # Initially no config saver
        self.assertIsNone(self.handler._config_saver)
        self.assertFalse(self.handler._save_config_on_shutdown)
        
        # Set config saver
        self.handler.set_config_saver(config_saver, save_on_shutdown=True)
        
        # Verify it was set
        self.assertEqual(self.handler._config_saver, config_saver)
        self.assertTrue(self.handler._save_config_on_shutdown)
    
    def test_set_config_saver_disabled(self):
        """Test setting config saver with save disabled."""
        config_saver = Mock()
        
        self.handler.set_config_saver(config_saver, save_on_shutdown=False)
        
        self.assertEqual(self.handler._config_saver, config_saver)
        self.assertFalse(self.handler._save_config_on_shutdown)
    
    def test_set_config_saver_none(self):
        """Test clearing config saver."""
        config_saver = Mock()
        
        # Set then clear
        self.handler.set_config_saver(config_saver, save_on_shutdown=True)
        self.handler.set_config_saver(None, save_on_shutdown=False)
        
        self.assertIsNone(self.handler._config_saver)
        self.assertFalse(self.handler._save_config_on_shutdown)


if __name__ == '__main__':
    unittest.main()
