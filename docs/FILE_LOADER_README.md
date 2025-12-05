# File Loader Module

## Overview

The `src/file_loader.py` module provides audio file selection and validation functionality for Soundsplunk. It supports both GUI-based file picking (using tkinter) and command-line fallback.

## Features

- **File Selection**: GUI file picker dialog (when tkinter is available)
- **File Validation**: Validates file format (MP3, WAV) and existence
- **Error Handling**: User-friendly error messages for invalid files
- **Retry Logic**: Automatically re-prompts on validation failure
- **Fallback Mode**: Command-line input when tkinter is unavailable

## Requirements

### Supported Audio Formats
- MP3 (`.mp3`)
- WAV (`.wav`)

### Dependencies
- **tkinter** (optional, for GUI file picker)
  - Built into most Python installations
  - On macOS with pyenv, may require special installation (see below)
- **pygame** (for audio processing)

## Installation Notes

### macOS with pyenv

If you encounter the error `ModuleNotFoundError: No module named '_tkinter'`, you need to install Python with tkinter support:

```bash
# Install tcl-tk via Homebrew
brew install tcl-tk

# Reinstall Python with tkinter support
pyenv install 3.12.2 --with-tcl-tk

# Or if using a different version
pyenv install $(cat .python-version) --with-tcl-tk
```

### Fallback Mode

If tkinter is not available, the file loader automatically falls back to command-line input:

```
============================================================
AUDIO FILE SELECTION
============================================================
Enter the path to an audio file (MP3 or WAV)
Or press Enter to cancel
------------------------------------------------------------
File path: /path/to/your/audio.mp3
```

## Usage

### Basic Usage

```python
from src.file_loader import FileLoader

# Create file loader
loader = FileLoader()

# Prompt for file selection (with validation and retry)
filepath = loader.prompt_for_audio_file()

if filepath:
    print(f"Selected: {filepath}")
else:
    print("No file selected")

# Clean up resources
loader.cleanup()
```

### Manual Validation

```python
from src.file_loader import FileLoader

loader = FileLoader()

# Validate a specific file
if loader.validate_file("/path/to/audio.mp3"):
    print("File is valid!")
else:
    print("File validation failed")

loader.cleanup()
```

### Error Handling

```python
from src.file_loader import FileLoader

loader = FileLoader()

try:
    filepath = loader.prompt_for_audio_file()
    if filepath:
        # Process the file
        pass
finally:
    loader.cleanup()
```

## Testing

### Run Unit Tests

```bash
# Test validation logic (no tkinter required)
python -m unittest tests.test_file_loader_validation -v

# Test with tkinter (requires tkinter)
python -m unittest tests.test_file_loader -v
```

### Manual Testing

```bash
# Test file picker dialog
python test_file_loader_manual.py

# Test with specific file
python test_with_hero_mp3.py

# Test main integration
python test_main_with_file.py
```

## Validation Rules

The file loader validates files according to these rules:

1. **File Existence**: File must exist on the filesystem
2. **File Type**: Must be a regular file (not a directory)
3. **File Extension**: Must have `.mp3` or `.wav` extension (case-insensitive)

## Error Messages

The file loader provides user-friendly error messages for common issues:

- **File Not Found**: "The selected file does not exist"
- **Invalid Selection**: "The selected path is not a file"
- **Unsupported Format**: "The selected file format is not supported"

## Integration with Main Game

The file loader is integrated into `main.py`:

```python
from src.file_loader import FileLoader
from src.audio_processor import AudioProcessor

file_loader = FileLoader()
audio_processor = AudioProcessor()

try:
    # Prompt for file selection
    filepath = file_loader.prompt_for_audio_file()
    
    if filepath:
        # Process audio
        waveform, spectrum = audio_processor.process_audio_file(filepath)
        # Start game...
finally:
    file_loader.cleanup()
```

## Requirements Coverage

This module satisfies the following requirements from the spec:

- **Requirement 1.1**: Display file picker dialog for audio file selection
- **Requirement 1.2**: Load and validate audio files
- **Requirement 1.3**: Display error messages for invalid files
- **Requirement 1.4**: Proceed to waveform generation after successful load
- **Requirement 8.5**: Return to file picker after game completion

## Known Issues

- **tkinter Availability**: On some systems (especially macOS with pyenv), tkinter may not be available by default
- **Workaround**: The module automatically falls back to command-line input when tkinter is unavailable
- **Solution**: Install Python with tkinter support (see Installation Notes above)
