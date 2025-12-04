"""
Unit tests for FileLoader module.
"""

import unittest
import os
import tempfile
from src.file_loader import FileLoader, TKINTER_AVAILABLE


class TestFileLoader(unittest.TestCase):
    """Test cases for FileLoader class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Skip tests that require tkinter if it's not available
        if not TKINTER_AVAILABLE:
            self.skipTest("tkinter not available")
        self.loader = FileLoader()
    
    def tearDown(self):
        """Clean up after tests."""
        if hasattr(self, 'loader'):
            self.loader.cleanup()
    
    def test_validate_file_with_valid_mp3(self):
        """Test validation with a valid MP3 file path."""
        # Create a temporary MP3 file
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Should return True for existing MP3 file
            result = self.loader.validate_file(tmp_path)
            self.assertTrue(result)
        finally:
            os.unlink(tmp_path)
    
    def test_validate_file_with_valid_wav(self):
        """Test validation with a valid WAV file path."""
        # Create a temporary WAV file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Should return True for existing WAV file
            result = self.loader.validate_file(tmp_path)
            self.assertTrue(result)
        finally:
            os.unlink(tmp_path)
    
    def test_validate_file_with_nonexistent_file(self):
        """Test validation with a file that doesn't exist."""
        # Should return False for non-existent file
        result = self.loader.validate_file('/nonexistent/path/to/file.mp3')
        self.assertFalse(result)
    
    def test_validate_file_with_unsupported_format(self):
        """Test validation with an unsupported file format."""
        # Create a temporary file with unsupported extension
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Should return False for unsupported format
            result = self.loader.validate_file(tmp_path)
            self.assertFalse(result)
        finally:
            os.unlink(tmp_path)
    
    def test_validate_file_with_directory(self):
        """Test validation with a directory path instead of file."""
        # Create a temporary directory
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Should return False for directory
            result = self.loader.validate_file(tmp_dir)
            self.assertFalse(result)
    
    def test_supported_formats(self):
        """Test that supported formats are correctly defined."""
        self.assertIn('.mp3', FileLoader.SUPPORTED_FORMATS)
        self.assertIn('.wav', FileLoader.SUPPORTED_FORMATS)


if __name__ == '__main__':
    unittest.main()
