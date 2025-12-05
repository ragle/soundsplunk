# Soundsplunk Documentation

Welcome to the Soundsplunk documentation! This directory contains all guides, technical documentation, and development notes.

## 📚 User Guides

### [Tuning Guide](TUNING_GUIDE.md)
Complete guide for adjusting game physics and feel. Includes:
- Common issues & solutions
- Parameter reference (7 sliders)
- Recommended presets (Casual, Normal, Hardcore)
- Testing workflow

### [Debug Mode](DEBUG_MODE.md)
How to use debug mode for troubleshooting:
- Enabling debug output
- What gets logged
- When to use it

### [Playhead Visual Guide](PLAYHEAD_VISUAL_GUIDE.md)
Visual diagrams explaining how the playhead synchronization works:
- Camera positioning
- Speed relationships
- Timeline views
- Cave width calculations

### [File Loader README](FILE_LOADER_README.md)
Documentation for the audio file loading system.

## 🔧 Development Documentation

### [Shutdown Guide](development/SHUTDOWN_GUIDE.md)
Comprehensive guide to shutdown handling on macOS:
- The problem (pygame signal blocking)
- The solution (SIGALRM + cleanup order)
- Known limitations
- Testing procedures

### [Known Limitations](development/KNOWN_LIMITATIONS.md)
Known issues and workarounds:
- Terminal focus for Ctrl-C
- Platform-specific behavior

### [Bugfix Summary](development/BUGFIX_SUMMARY.md)
Summary of major bugs fixed during development.

### [Playhead Sync Fix](development/PLAYHEAD_SYNC_FIX.md)
Technical details of the playhead synchronization implementation.

### [Reorganization Complete](development/REORGANIZATION_COMPLETE.md)
Summary of the project reorganization.

## 📊 Checkpoints

### [Checkpoint 19 Results](checkpoints/CHECKPOINT_19_RESULTS.md)
Results and notes from development checkpoint 19.

## Quick Links

- [Main README](../README.md) - Project overview
- [Source Code](../src/) - Game source code
- [Tests](../tests/) - Test suite
- [Scripts](../scripts/) - Utility scripts
- [Design Spec](../.kiro/specs/soundsplunk/design.md) - Technical design document
- [Tasks](../.kiro/specs/soundsplunk/tasks.md) - Implementation task list

## Contributing Documentation

When adding new documentation:

1. **User Guides** → Place in `docs/` root
   - Gameplay guides
   - Configuration guides
   - How-to documents

2. **Development Docs** → Place in `docs/development/`
   - Technical implementation details
   - Architecture decisions
   - Bug fix documentation

3. **Checkpoints** → Place in `docs/checkpoints/`
   - Development milestone summaries
   - Progress reports

4. **Update this README** - Add links to new documents in the appropriate section

5. **Keep specs in sync** - When implementation changes, update `design.md` and `tasks.md`
