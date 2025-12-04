"""
Unit tests for FileLoader validation logic (no tkinter required).
"""

import unittest
import os
import tempfile


class TestFileLoaderValidation(unittest.TestCase):
    """Test cases for FileLoader validation without tkinter dependency."""
    
    def test_supported_formats_defined(self):
        """Test that supported formats are correctly defined."""
        from src.file_loader import FileLoader
        
        self.assertIn('.mp3', FileLoader.SUPPORTED_FORMATS)
        self.assertIn('.wav', FileLoader.SUPPORTED_FORMATS)
        self.assertEqual(len(FileLoader.SUPPORTED_FORMATS), 2)
    
    def test_validate_file_with_valid_mp3(self):
        """Test validation with a valid MP3 file path."""
        # Import here to avoid tkinter initialization
        import sys
        import io
        
        # Capture stderr to suppress tkinter warning
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        try:
            from src.file_loader import FileLoader
            loader = FileLoader()
            
            # Create a temporary MP3 file
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                tmp_path = tmp.name
            
            try:
                # Should return True for existing MP3 file
                result = loader.validate_file(tmp_path)
                self.assertTrue(result, "Valid MP3 file should pass validation")
            finally:
                os.unlink(tmp_path)
                loader.cleanup()
        finally:
            sys.stderr = old_stderr
    
    def test_validate_file_with_valid_wav(self):
        """Test validation with a valid WAV file path."""
        import sys
        import io
        
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        try:
            from src.file_loader import FileLoader
            loader = FileLoader()
            
            # Create a temporary WAV file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
                tmp_path = tmp.name
            
            try:
                # Should return True for existing WAV file
                result = loader.validate_file(tmp_path)
                self.assertTrue(result, "Valid WAV file should pass validation")
            finally:
                os.unlink(tmp_path)
                loader.cleanup()
        finally:
            sys.stderr = old_stderr
    
    def test_validate_file_with_nonexistent_file(self):
        """Test validation with a file that doesn't exist."""
        import sys
        import io
        
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        try:
            from src.file_loader import FileLoader
            loader = FileLoader()
            
            try:
                # Should return False for non-existent file
                result = loader.validate_file('/nonexistent/path/to/file.mp3')
                self.assertFalse(result, "Non-existent file should fail validation")
            finally:
                loader.cleanup()
        finally:
            sys.stderr = old_stderr
    
    def test_validate_file_with_unsupported_format(self):
        """Test validation with an unsupported file format."""
        import sys
        import io
        
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        try:
            from src.file_loader import FileLoader
            loader = FileLoader()
            
            # Create a temporary file with unsupported extension
            with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
                tmp_path = tmp.name
            
            try:
                # Should return False for unsupported format
                result = loader.validate_file(tmp_path)
                self.assertFalse(result, "Unsupported format should fail validation")
            finally:
                os.unlink(tmp_path)
                loader.cleanup()
        finally:
            sys.stderr = old_stderr
    
    def test_validate_file_with_directory(self):
        """Test validation with a directory path instead of file."""
        import sys
        import io
        
        old_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        try:
            from src.file_loader import FileLoader
            loader = FileLoader()
            
            # Create a temporary directory
            with tempfile.TemporaryDirectory() as tmp_dir:
                try:
                    # Should return False for directory
                    result = loader.validate_file(tmp_dir)
                    self.assertFalse(result, "Directory should fail validation")
                finally:
                    loader.cleanup()
        finally:
            sys.stderr = old_stderr


if __name__ == '__main__':
    unittest.main()
