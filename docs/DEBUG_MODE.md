# Debug Mode

## Overview

Soundsplunk includes a debug mode that provides detailed logging of the game loop and shutdown sequence. This is useful for troubleshooting issues or understanding the internal flow of the game.

## Usage

### Enable Debug Mode

```bash
python main.py --debug
```

### Combine with Developer Mode

```bash
python main.py --dev --debug
```

## What Debug Mode Shows

When debug mode is enabled, you'll see detailed output including:

### Game Loop
- Initialization steps
- Frame count (every 60 frames)
- Shutdown flag checks
- Event handling

### Shutdown Sequence
- Signal handler calls
- Shutdown initiation
- Config saving steps
- Resource cleanup steps (mixer, display, pygame)
- Timer cancellation

### Example Output

```
[DEBUG] Initializing shutdown handler
[DEBUG] Registering signal handlers
[DEBUG] Setting up SIGALRM timer
[DEBUG] SIGALRM timer active (100ms interval)
[DEBUG] GameLoop.run() - Starting
[DEBUG] GameLoop.run() - Audio started
[DEBUG] GameLoop.run() - Entering main loop
[DEBUG] GameLoop.run() - Frame 60
[DEBUG] GameLoop.run() - Frame 120
...
[DEBUG] QUIT event detected in handle_input()
[DEBUG] Calling shutdown_handler.initiate_shutdown()
[DEBUG] ShutdownHandler.initiate_shutdown() called - save_config=True
[DEBUG] Setting shutdown_flag = True
[DEBUG] Stopping audio
[DEBUG] Audio stopped
[DEBUG] Saving configuration...
✓ Configuration saved (0.00s)
[DEBUG] Setting running = False
[DEBUG] GameLoop.run() - Exited main loop normally
[DEBUG] Entered finally block
Cleaning up...
[DEBUG] Cancelling SIGALRM timer
[DEBUG] SIGALRM timer cancelled
[DEBUG] Calling shutdown_handler.cleanup_resources()
[DEBUG] ShutdownHandler.cleanup_resources() called
[DEBUG] Stopping and unloading audio
[DEBUG] Mixer is initialized, stopping music
[DEBUG] Music stopped, unloading
[DEBUG] Music unloaded
[DEBUG] Quitting mixer
[DEBUG] Calling pygame.mixer.quit()
[DEBUG] Mixer quit complete
[DEBUG] Quitting display
[DEBUG] Calling pygame.display.quit()
[DEBUG] Display quit complete
[DEBUG] Quitting pygame
[DEBUG] Calling pygame.quit()
[DEBUG] Pygame quit complete
✓ Resources cleaned up
✓ Cleanup complete
```

## When to Use Debug Mode

### Troubleshooting Shutdown Issues
If the game hangs on exit, run with `--debug` to see exactly where it gets stuck:
```bash
python main.py --debug
```

### Understanding Game Flow
To see how the game loop processes events and updates:
```bash
python main.py --dev --debug
```

### Reporting Bugs
When reporting issues, include the debug output:
```bash
python main.py --debug 2>&1 | tee debug_output.txt
```

## Implementation Details

### How It Works

1. **Command-line flag**: `--debug` sets a global `DEBUG` flag
2. **Module-level flags**: The flag is propagated to `game_loop.py` and `shutdown_handler.py`
3. **debug_print() function**: All debug output uses `debug_print()` which only prints when `DEBUG=True`

### Code Example

```python
# In game_loop.py and shutdown_handler.py
DEBUG = False

def debug_print(message: str):
    """Print debug message if debug mode is enabled."""
    if DEBUG:
        print(message)

# Usage
debug_print("[DEBUG] This only prints when DEBUG=True")
```

### Default Behavior

- **Without `--debug`**: No debug output (clean user experience)
- **With `--debug`**: Verbose output showing internal state
- **Tests**: Always run with `DEBUG=False` (no noise in test output)

## Performance Impact

Debug mode has minimal performance impact:
- Debug messages are only evaluated when `DEBUG=True`
- No overhead when debug mode is disabled
- Frame rate is not affected

## See Also

- [Developer Mode](TUNING_GUIDE.md) - Real-time parameter tuning
- [Known Limitations](development/KNOWN_LIMITATIONS.md) - Known issues and workarounds
- [Shutdown Fix](development/SHUTDOWN_FIX_FINAL.md) - Shutdown implementation details
