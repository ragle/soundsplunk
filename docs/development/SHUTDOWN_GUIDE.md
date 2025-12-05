# Shutdown Handling Guide

## Overview

Soundsplunk uses a custom shutdown handler to ensure clean exit on macOS, where pygame has known issues with signal handling and resource cleanup.

## The Problem

On macOS, two issues cause shutdown hangs:

1. **pygame.event.get() blocks signal delivery** - Ctrl-C (SIGINT) never reaches Python while pygame is processing events
2. **Incorrect cleanup order** - Calling `pygame.quit()` before `pygame.mixer.quit()` causes hanging

## The Solution

### Part 1: SIGALRM Workaround

A periodic SIGALRM timer (100ms interval) interrupts pygame's event loop, allowing Python to process pending signals:

```python
# In GameLoop.__init__:
signal.signal(signal.SIGALRM, lambda s, f: None)  # Empty handler
signal.setitimer(signal.ITIMER_REAL, 0.1, 0.1)    # Fire every 100ms
```

This has minimal performance impact and enables Ctrl-C to work reliably.

### Part 2: Proper Cleanup Order

Resources must be released in this specific order:

```python
1. pygame.mixer.music.stop()      # Stop playback
2. pygame.mixer.music.unload()    # Release file handles
3. pygame.mixer.quit()            # Quit mixer FIRST
4. pygame.display.quit()          # Then quit display
5. pygame.quit()                  # Finally quit pygame
```

## Shutdown Scenarios

### Window Close (X Button)
✅ **Works perfectly**
- Game detects QUIT event
- Initiates shutdown via `shutdown_handler.initiate_shutdown()`
- Saves config (in dev mode)
- Cleans up all resources

### Ctrl-C During Gameplay
✅ **Works** (with SIGALRM workaround)
- SIGALRM interrupts pygame event loop
- KeyboardInterrupt is raised
- Shutdown initiated
- Config saved (in dev mode)
- Resources cleaned up

### Ctrl-C at File Picker
✅ **Works**
- KeyboardInterrupt caught in main.py and file_loader.py
- Clean exit without hanging

### Second Ctrl-C (Force Exit)
✅ **Works**
- If first Ctrl-C doesn't exit quickly, second Ctrl-C forces immediate exit via `os._exit(0)`

## Known Limitations

### Terminal Focus Required
When the game exits and returns to the file picker prompt, Ctrl-C only works if the **terminal window has focus**. This is a known limitation when mixing pygame with terminal input.

**Workaround:** Click on the terminal window before pressing Ctrl-C, or press Enter (empty input) to exit cleanly.

## Debug Mode

Run with `--debug` flag to see detailed shutdown logging:

```bash
python main.py --debug
```

This shows:
- Signal handler calls
- Shutdown initiation steps
- Config saving progress
- Resource cleanup steps

## Files Involved

- `src/shutdown_handler.py` - Main shutdown logic
- `src/game_loop.py` - SIGALRM setup, shutdown integration
- `src/file_loader.py` - KeyboardInterrupt handling at file picker
- `main.py` - Top-level exception handling

## Testing Shutdown

### Automated Tests
- `tests/test_shutdown_handler.py` - Unit tests
- `tests/integration/test_shutdown.py` - Integration tests

### Manual Tests
```bash
# Test Ctrl-C in developer mode
python main.py --dev
# Load song, press Ctrl-C
# Expected: Clean exit, config saved

# Test window close
python main.py --dev
# Load song, click X button
# Expected: Clean exit, config saved

# Test debug output
python main.py --dev --debug
# Observe detailed shutdown logging
```

## Historical Context

This solution evolved through multiple iterations (see archived docs). Key insights:
- The game loop shutdown was always working correctly
- The hang was in `input()` at the file picker after pygame ran
- SIGALRM is essential on macOS for signal delivery
- Cleanup order is critical to prevent hanging
