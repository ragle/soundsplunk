# Proposed Directory Structure

## Current State (Messy Root)
```
soundsplunk/
├── main.py                          # Main entry point ✓ (keep)
├── requirements.txt                 # Dependencies ✓ (keep)
├── README.md                        # Main readme ✓ (keep)
├── game_config.json                 # Config ✓ (keep)
├── .python-version                  # Python version ✓ (keep)
├── BUGFIX_SUMMARY.md                # ❌ Move to docs/
├── CHECKPOINT_19_RESULTS.md         # ❌ Move to docs/checkpoints/
├── FILE_LOADER_README.md            # ❌ Move to docs/
├── PLAYHEAD_SYNC_FIX.md             # ❌ Move to docs/
├── PLAYHEAD_VISUAL_GUIDE.md         # ❌ Move to docs/
├── TUNING_GUIDE.md                  # ❌ Move to docs/
├── debug_game.py                    # ❌ Move to scripts/
├── demo_developer_mode.py           # ❌ Move to scripts/
├── demo_file_loader.py              # ❌ Move to scripts/
├── test_checkpoint.py               # ❌ Move to tests/
├── test_file_loader_manual.py       # ❌ Move to tests/
├── test_main_with_file.py           # ❌ Move to tests/
├── test_playhead_sync.py            # ❌ Move to tests/
├── test_with_hero_mp3.py            # ❌ Move to tests/
├── src/                             # ✓ Source code (good)
├── tests/                           # ✓ Unit tests (good)
├── assets/                          # ✓ Game assets (good)
├── .kiro/                           # ✓ Kiro config (good)
├── .git/                            # ✓ Git (good)
├── .hypothesis/                     # ✓ Test data (good)
├── .pytest_cache/                   # ✓ Test cache (good)
├── .vscode/                         # ✓ Editor config (good)
└── __pycache__/                     # ✓ Python cache (good)
```

## Proposed Clean Structure
```
soundsplunk/
├── main.py                          # Main entry point
├── requirements.txt                 # Python dependencies
├── README.md                        # Project overview & quick start
├── game_config.json                 # Game configuration
├── .python-version                  # Python version for pyenv
│
├── src/                             # Source code
│   ├── __init__.py
│   ├── audio_processor.py
│   ├── cave_geometry.py
│   ├── collision_detector.py
│   ├── collision_physics.py
│   ├── developer_mode.py
│   ├── file_loader.py
│   ├── game_loop.py
│   ├── game_state.py
│   ├── player.py
│   └── renderer.py
│
├── tests/                           # All tests (unit + integration)
│   ├── __init__.py
│   ├── test_audio_loading_properties.py
│   ├── test_audio_processor.py
│   ├── test_cave_geometry.py
│   ├── test_collision_physics.py
│   ├── test_developer_mode.py
│   ├── test_file_loader.py
│   ├── test_file_loader_validation.py
│   ├── test_game_state.py
│   ├── test_renderer.py
│   │
│   ├── integration/                 # Integration tests (NEW)
│   │   ├── __init__.py
│   │   ├── test_checkpoint.py       # MOVED from root
│   │   ├── test_main_with_file.py   # MOVED from root
│   │   ├── test_playhead_sync.py    # MOVED from root
│   │   └── test_with_hero_mp3.py    # MOVED from root
│   │
│   └── manual/                      # Manual test scripts (NEW)
│       ├── __init__.py
│       └── test_file_loader_manual.py  # MOVED from root
│
├── scripts/                         # Utility & demo scripts (NEW)
│   ├── debug_game.py                # MOVED from root
│   ├── demo_developer_mode.py       # MOVED from root
│   └── demo_file_loader.py          # MOVED from root
│
├── docs/                            # Documentation (NEW)
│   ├── README.md                    # Docs index
│   ├── TUNING_GUIDE.md              # MOVED from root
│   ├── PLAYHEAD_VISUAL_GUIDE.md     # MOVED from root
│   ├── FILE_LOADER_README.md        # MOVED from root
│   │
│   ├── development/                 # Development docs (NEW)
│   │   ├── BUGFIX_SUMMARY.md        # MOVED from root
│   │   └── PLAYHEAD_SYNC_FIX.md     # MOVED from root
│   │
│   └── checkpoints/                 # Checkpoint summaries (NEW)
│       └── CHECKPOINT_19_RESULTS.md # MOVED from root
│
├── assets/                          # Game assets
│   └── character-sprite.png
│
├── .kiro/                           # Kiro IDE configuration
│   ├── specs/
│   └── steering/
│
├── .git/                            # Git repository
├── .gitignore                       # Git ignore rules
├── .hypothesis/                     # Hypothesis test data
├── .pytest_cache/                   # Pytest cache
├── .vscode/                         # VS Code settings
└── __pycache__/                     # Python bytecode cache
```

## Benefits of This Structure

### 1. **Clean Root Directory**
- Only essential files at root level
- Easy to understand project at a glance
- Professional appearance

### 2. **Organized Documentation**
- All docs in `docs/` folder
- Separated by purpose (user guides vs development notes)
- Easy to find and maintain

### 3. **Clear Test Organization**
- Unit tests in `tests/`
- Integration tests in `tests/integration/`
- Manual tests in `tests/manual/`
- Easy to run specific test suites

### 4. **Utility Scripts Separated**
- Demo and debug scripts in `scripts/`
- Not confused with main application code
- Easy to find for development

### 5. **Scalability**
- Easy to add new categories
- Clear conventions for future files
- Maintainable as project grows

## Migration Commands

Here are the commands to reorganize (I can execute these for you):

```bash
# Create new directories
mkdir -p docs/development docs/checkpoints
mkdir -p tests/integration tests/manual
mkdir -p scripts

# Move documentation
mv TUNING_GUIDE.md docs/
mv PLAYHEAD_VISUAL_GUIDE.md docs/
mv FILE_LOADER_README.md docs/
mv BUGFIX_SUMMARY.md docs/development/
mv PLAYHEAD_SYNC_FIX.md docs/development/
mv CHECKPOINT_19_RESULTS.md docs/checkpoints/

# Move test files
mv test_checkpoint.py tests/integration/
mv test_main_with_file.py tests/integration/
mv test_playhead_sync.py tests/integration/
mv test_with_hero_mp3.py tests/integration/
mv test_file_loader_manual.py tests/manual/

# Move scripts
mv debug_game.py scripts/
mv demo_developer_mode.py scripts/
mv demo_file_loader.py scripts/

# Create __init__.py files
touch tests/integration/__init__.py
touch tests/manual/__init__.py

# Create docs README
# (I'll create this with an index)
```

## Files to Keep in Root

These files SHOULD stay in root:
- ✅ `main.py` - Entry point
- ✅ `requirements.txt` - Dependencies
- ✅ `README.md` - Project readme
- ✅ `game_config.json` - Configuration
- ✅ `.python-version` - Python version
- ✅ `.gitignore` - Git ignore rules

## Optional: Update README.md

Add a "Project Structure" section to the main README pointing to the new organization.

---

**Would you like me to execute this reorganization?** I can:
1. Create the new directories
2. Move all the files
3. Create __init__.py files
4. Create a docs/README.md index
5. Update any import paths if needed
