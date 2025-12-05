# Known Limitations

## Ctrl-C at File Picker Requires Terminal Focus

### Issue
When the game exits and returns to the file picker prompt, pressing Ctrl-C only works if the **terminal window has focus**, not if the pygame window still has focus.

### Symptoms
- Game exits cleanly (window close or Ctrl-C during gameplay works fine)
- Returns to file picker prompt
- Pressing Ctrl-C while pygame window has focus → no response
- Switching to terminal window and pressing Ctrl-C → works correctly

### Root Cause
This is a known limitation when mixing pygame with terminal input. After pygame creates a window and captures input focus, the terminal may not receive keyboard events until focus is explicitly returned to it.

### Workaround
**Click on the terminal window** before pressing Ctrl-C at the file picker.

### Why We Can't Fix This
1. pygame captures keyboard focus when the window is created
2. Even after `pygame.quit()`, the OS may not immediately return focus to the terminal
3. This is OS-level window management behavior, not something we can control from Python
4. The alternative (using tkinter file picker) works but has its own focus issues

### What Works
- ✅ Closing game window (X button) - always works
- ✅ Ctrl-C during gameplay - works with SIGALRM workaround
- ✅ Ctrl-C at file picker - works when terminal has focus
- ✅ Pressing Enter at file picker - always works
- ✅ Config saving in developer mode - always works

### Recommendation
For the best experience:
1. Use the window close button (X) to exit during gameplay
2. Press Enter (no input) at the file picker to exit cleanly
3. Or switch focus to terminal before pressing Ctrl-C

This is an acceptable limitation for a development/workshop game and doesn't affect core functionality.
