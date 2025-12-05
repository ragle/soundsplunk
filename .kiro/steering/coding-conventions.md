# Soundsplunk Coding Conventions

This document defines the coding standards, directory structure, and organizational conventions for the Soundsplunk project.

## Directory Structure

```
soundsplunk/
├── main.py                          # Main entry point - game launcher
├── requirements.txt                 # Python dependencies
├── README.md                        # Project overview & quick start
├── game_config.json                 # Game configuration (physics, camera, etc.)
├── .python-version                  # Python version for pyenv
│
├── src/                             # Source code - all game logic
│   ├── audio_processor.py           # Audio loading, waveform extraction, spectrum analysis
│   ├── cave_geometry.py             # Cave generation from waveform data
│   ├── collision_detector.py        # Collision detection logic
│   ├── collision_physics.py         # Collision response physics
│   ├── developer_mode.py            # Developer mode UI and parameter tuning
│   ├── file_loader.py               # File picker for audio files
│   ├── game_loop.py                 # Main game loop coordination
│   ├── game_state.py                # Game state management (life, score, playhead)
│   ├── player.py                    # Player character physics and rendering
│   ├── renderer.py                  # All visual rendering
│   └── shutdown_handler.py          # Clean shutdown and config saving
│
├── tests/                           # Test suite
│   ├── test_*.py                    # Unit tests (one per module)
│   ├── integration/                 # Integration tests
│   │   ├── __init__.py
│   │   ├── test_checkpoint.py       # Checkpoint validation tests
│   │   ├── test_game_loop_integration.py  # Game loop integration tests
│   │   ├── test_main_with_file.py   # End-to-end game tests
│   │   ├── test_playhead_sync.py    # Playhead synchronization tests
│   │   ├── test_shutdown.py         # Shutdown behavior tests
│   │   └── test_with_hero_mp3.py    # Audio-specific tests
│   └── manual/                      # Manual test scripts
│       ├── __init__.py
│       └── test_file_loader_manual.py
│
├── scripts/                         # Utility & demo scripts
│   ├── debug_game.py                # Debug/diagnostic script
│   ├── demo_developer_mode.py       # Developer mode demo
│   ├── demo_file_loader.py          # File loader demo
│   ├── test_checkpoint_25.py        # Checkpoint 25 validation
│   ├── test_ctrl_c.py               # Ctrl-C behavior test
│   ├── test_debug_flag.py           # Debug flag test
│   ├── test_shutdown_behavior.py    # Shutdown behavior test
│   └── test_shutdown_config_save.py # Config save on shutdown test
│
├── docs/                            # Documentation
│   ├── README.md                    # Documentation index
│   ├── DEBUG_MODE.md                # Debug mode usage guide
│   ├── TUNING_GUIDE.md              # User guide for tuning game feel
│   ├── PLAYHEAD_VISUAL_GUIDE.md     # Visual guide to playhead mechanics
│   ├── FILE_LOADER_README.md        # File loader documentation
│   ├── development/                 # Technical/development docs
│   │   ├── BUGFIX_SUMMARY.md        # Bug fix summaries
│   │   ├── KNOWN_LIMITATIONS.md     # Known issues and workarounds
│   │   ├── PLAYHEAD_SYNC_FIX.md     # Technical implementation details
│   │   ├── SHUTDOWN_GUIDE.md        # Shutdown handling guide (consolidated)
│   │   └── [archived]/              # Historical docs (shutdown iterations, etc.)
│   └── checkpoints/                 # Development checkpoints
│       └── CHECKPOINT_19_RESULTS.md
│
├── assets/                          # Game assets (sprites, images)
│   └── character-sprite.png
│
├── .kiro/                           # Kiro IDE configuration
│   ├── specs/                       # Feature specifications
│   │   └── soundsplunk/             # Soundsplunk spec files
│   │       ├── design.md            # Design document
│   │       └── tasks.md             # Implementation tasks
│   └── steering/                    # Steering documents (like this one)
│       ├── app-building-rules.md    # Historical: workshop rules
│       ├── coding-conventions.md    # This file
│       ├── game-concept.md          # Game concept and design
│       └── user-context.md          # User preferences
│
└── [cache/config directories]       # .git, .hypothesis, .pytest_cache, etc.
```

## File Placement Rules

### When to add files to each directory:

#### `src/` - Source Code
**Add here:** All game logic, systems, and modules
- One module per major system (audio, rendering, physics, etc.)
- Each module should have a clear, single responsibility
- Use descriptive names: `audio_processor.py` not `audio.py`

**Examples:**
- New game system → `src/new_system.py`
- Utility functions → `src/utils.py` or integrate into existing module
- Configuration classes → Add to relevant module (e.g., GameConfig in `game_state.py`)

#### `tests/` - Unit Tests
**Add here:** Automated tests for individual modules
- One test file per source module: `test_<module_name>.py`
- Test file should mirror source structure
- Use pytest conventions

**Examples:**
- Testing `src/audio_processor.py` → `tests/test_audio_processor.py`
- Property-based tests → Include in same test file with `_properties` suffix if needed

#### `tests/integration/` - Integration Tests
**Add here:** Tests that verify multiple systems working together
- End-to-end game flow tests
- System integration tests
- Performance/benchmark tests

**Examples:**
- Full game playthrough → `tests/integration/test_game_flow.py`
- Audio + Cave generation → `tests/integration/test_audio_cave_integration.py`

#### `tests/manual/` - Manual Test Scripts
**Add here:** Scripts that require human interaction or verification
- Visual inspection tests
- Audio playback tests
- UI/UX validation scripts

**Examples:**
- File picker testing → `tests/manual/test_file_loader_manual.py`
- Visual rendering check → `tests/manual/test_visual_rendering.py`

#### `scripts/` - Utility Scripts
**Add here:** Development utilities, demos, and debugging tools
- Demo scripts showing how to use systems
- Debug/diagnostic tools
- One-off utilities for development

**Examples:**
- Feature demo → `scripts/demo_<feature>.py`
- Debug tool → `scripts/debug_<system>.py`
- Data generation → `scripts/generate_<data>.py`

#### `docs/` - User Documentation
**Add here:** User-facing guides and documentation
- Gameplay guides
- Configuration guides
- How-to documents
- Visual guides

**Examples:**
- New feature guide → `docs/<FEATURE>_GUIDE.md`
- Configuration reference → `docs/CONFIG_REFERENCE.md`

#### `docs/development/` - Technical Documentation
**Add here:** Technical implementation details for developers
- Architecture decisions
- Bug fix documentation
- Implementation details
- Technical design docs

**Examples:**
- New system architecture → `docs/development/<SYSTEM>_ARCHITECTURE.md`
- Bug fix details → `docs/development/<BUG>_FIX.md`

#### `docs/checkpoints/` - Development Checkpoints
**Add here:** Development milestone summaries
- Progress reports
- Checkpoint validation results
- Sprint summaries

**Examples:**
- Checkpoint summary → `docs/checkpoints/CHECKPOINT_<N>_RESULTS.md`

## Python Coding Standards

### Module Structure
```python
"""
Module docstring explaining purpose.

This module handles:
- Responsibility 1
- Responsibility 2
- Responsibility 3
"""

# Standard library imports
import sys
from typing import List, Tuple

# Third-party imports
import pygame
import numpy as np

# Local imports
from src.other_module import SomeClass


# Constants
CONSTANT_VALUE = 100


# Classes and functions
class MyClass:
    """Class docstring."""
    pass


def my_function():
    """Function docstring."""
    pass
```

### Naming Conventions
- **Modules**: `lowercase_with_underscores.py`
- **Classes**: `PascalCase`
- **Functions/Methods**: `lowercase_with_underscores()`
- **Constants**: `UPPERCASE_WITH_UNDERSCORES`
- **Private**: `_leading_underscore`

### Documentation
- All modules must have docstrings
- All classes must have docstrings
- All public functions must have docstrings
- Use type hints for function parameters and returns

### Example:
```python
def process_audio(filepath: str, target_width: int = 1280) -> Tuple[WaveformData, SpectrumData]:
    """
    Process an audio file and extract waveform and spectrum data.
    
    Args:
        filepath: Path to the audio file
        target_width: Target width for waveform downsampling
        
    Returns:
        Tuple of (WaveformData, SpectrumData)
        
    Raises:
        ValueError: If file cannot be loaded
    """
    pass
```

## Configuration Management

### game_config.json
- Store all tunable game parameters here
- Use descriptive keys
- Include comments in documentation
- Keep in root directory for easy access

### Developer Mode
- All parameters in `game_config.json` should be tunable via developer mode sliders
- Slider ranges should be sensible (not too wide)
- Auto-save on exit in developer mode

## Testing Standards

### Unit Tests
- Test one module at a time
- Use pytest fixtures for setup
- Mock external dependencies
- Aim for high coverage of core logic

### Property-Based Tests
- Use Hypothesis for property-based testing
- Tag with comment: `# Property: <description>`
- Reference design document properties
- Run minimum 100 iterations

### Integration Tests
- Test realistic user scenarios
- Use actual audio files (short test files)
- Verify end-to-end behavior

## Git Commit Conventions

### Commit Message Format
```
<type>: <short summary>

<optional detailed description>
```

### Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `chore`: Maintenance tasks

### Examples:
```
feat: add camera offset parameter to developer mode

Added camera_player_offset slider to allow real-time tuning
of camera positioning during gameplay.

fix: resolve playhead synchronization issue

Playhead now properly syncs with audio playback time using
pygame.mixer.music.get_pos() instead of dt-based timing.
```

## Code Review Checklist

Before committing code, verify:
- [ ] Code follows naming conventions
- [ ] All functions have docstrings
- [ ] Type hints are used
- [ ] Tests are written and passing
- [ ] No debug print statements (unless in scripts/)
- [ ] Configuration is in game_config.json
- [ ] Documentation is updated if needed
- [ ] Files are in correct directories

## Adding New Features

When adding a new feature:

1. **Create spec** (if complex) in `.kiro/specs/`
2. **Write module** in `src/`
3. **Write tests** in `tests/`
4. **Add configuration** to `game_config.json` if needed
5. **Update documentation** in `docs/`
6. **Add demo script** in `scripts/` if helpful
7. **Update README.md** if user-facing

## Documentation Maintenance

### Keeping Docs in Sync

When making changes to the codebase, update documentation accordingly:

1. **New features/modules**: Update `design.md` with component description
2. **New tasks**: Add to `tasks.md` with appropriate status
3. **Config changes**: Update `TUNING_GUIDE.md` if user-facing
4. **Directory changes**: Update this file's directory structure
5. **Bug fixes**: Add to `BUGFIX_SUMMARY.md` if significant

### Spec Reconciliation

Periodically review specs against implementation:
- Mark completed tasks as `[x]`
- Mark deferred tasks as `[DEFERRED]` with rationale
- Update default values in `design.md` to match actual tuned values
- Note any features that need polish in "Future Enhancements"

### Steering File Updates

When user preferences or project context changes:
- Update `user-context.md` with new preferences
- Update `game-concept.md` with implementation notes
- Keep `coding-conventions.md` directory tree current

### Consolidating Documentation

When multiple docs cover the same topic (e.g., bug fix iterations):
- Create one authoritative document
- Archive or delete superseded versions
- Update `docs/README.md` with correct links

## Questions?

When unsure where something belongs:
- **Is it game logic?** → `src/`
- **Is it a test?** → `tests/` (or subdirectory)
- **Is it a utility?** → `scripts/`
- **Is it documentation?** → `docs/` (or subdirectory)
- **Is it configuration?** → Root or `game_config.json`

When in doubt, ask or refer to existing similar files!
