"""
FileLoader module for audio file selection and validation.

This module handles:
- Displaying file picker dialog for MP3 file selection
- Validating file format
- Error handling with user-friendly messages
- Retry logic for file selection

Note: Requires tkinter to be installed. On macOS with pyenv, you may need to:
  brew install tcl-tk
  pyenv install 3.12.2 --with-tcl-tk
"""

import os
import sys
from typing import Optional

# Try to import tkinter, provide helpful error if not available
try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False
    print("WARNING: tkinter is not available. File picker will use command-line fallback.", file=sys.stderr)


class FileLoader:
    """Handles file selection and validation for audio files."""
    
    SUPPORTED_FORMATS = ('.mp3', '.wav')
    
    def __init__(self):
        """Initialize the FileLoader."""
        self.root = None
        if TKINTER_AVAILABLE:
            # Create a hidden root window for tkinter dialogs
            self.root = tk.Tk()
            self.root.withdraw()  # Hide the main window
    
    def select_audio_file(self) -> Optional[str]:
        """
        Display file picker dialog and return selected audio file path.
        Falls back to command-line input if tkinter is not available.
        
        Returns:
            Path to selected audio file, or None if cancelled
        """
        if TKINTER_AVAILABLE and self.root:
            filepath = filedialog.askopenfilename(
                title="Select an Audio File",
                filetypes=[
                    ("Audio Files", "*.mp3 *.wav"),
                    ("MP3 Files", "*.mp3"),
                    ("WAV Files", "*.wav"),
                    ("All Files", "*.*")
                ],
                initialdir=os.path.expanduser("~")
            )
            
            # Return None if user cancelled
            if not filepath:
                return None
            
            return filepath
        else:
            # Fallback to command-line input
            print("\n" + "=" * 60)
            print("AUDIO FILE SELECTION")
            print("=" * 60)
            print("Enter the path to an audio file (MP3 or WAV)")
            print("Or press Enter to cancel")
            print("-" * 60)
            
            try:
                filepath = input("File path: ").strip()
            except (KeyboardInterrupt, EOFError):
                # User pressed Ctrl-C or Ctrl-D
                print("\n\nFile selection cancelled.")
                return None
            
            if not filepath:
                return None
            
            # Expand user home directory if needed
            filepath = os.path.expanduser(filepath)
            
            return filepath
    
    def validate_file(self, filepath: str) -> bool:
        """
        Validate that the file exists and has a supported format.
        
        Args:
            filepath: Path to the file to validate
            
        Returns:
            True if file is valid, False otherwise
        """
        # Check if file exists
        if not os.path.exists(filepath):
            self.show_error("File Not Found", 
                          f"The selected file does not exist:\n{filepath}")
            return False
        
        # Check if it's a file (not a directory)
        if not os.path.isfile(filepath):
            self.show_error("Invalid Selection", 
                          f"The selected path is not a file:\n{filepath}")
            return False
        
        # Check file extension
        _, ext = os.path.splitext(filepath)
        if ext.lower() not in self.SUPPORTED_FORMATS:
            self.show_error("Unsupported Format", 
                          f"The selected file format '{ext}' is not supported.\n"
                          f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}")
            return False
        
        return True
    
    def show_error(self, title: str, message: str):
        """
        Display an error message dialog.
        Falls back to console output if tkinter is not available.
        
        Args:
            title: Error dialog title
            message: Error message to display
        """
        if TKINTER_AVAILABLE and self.root:
            messagebox.showerror(title, message)
        else:
            print(f"\n✗ ERROR: {title}", file=sys.stderr)
            print(f"  {message}", file=sys.stderr)
    
    def show_info(self, title: str, message: str):
        """
        Display an information message dialog.
        Falls back to console output if tkinter is not available.
        
        Args:
            title: Info dialog title
            message: Info message to display
        """
        if TKINTER_AVAILABLE and self.root:
            messagebox.showinfo(title, message)
        else:
            print(f"\nℹ INFO: {title}")
            print(f"  {message}")
    
    def prompt_for_audio_file(self) -> Optional[str]:
        """
        Complete file selection flow with validation and error handling.
        
        This method will keep prompting until a valid file is selected
        or the user cancels.
        
        Returns:
            Path to valid audio file, or None if user cancelled
        """
        while True:
            # Show file picker
            filepath = self.select_audio_file()
            
            # User cancelled
            if filepath is None:
                return None
            
            # Validate the selected file
            if self.validate_file(filepath):
                return filepath
            
            # If validation failed, the error was already shown
            # Loop will continue to show file picker again
    
    def cleanup(self):
        """Clean up tkinter resources."""
        if self.root:
            try:
                self.root.destroy()
            except:
                pass
