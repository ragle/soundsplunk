# User Context - Soundsplunk Game

## Technical Preferences
- **Language:** Python 3.12.2
- **Virtual Environment:** pyenv virtualenv (soundsplunk)
  - Automatically activated via `.python-version` file
  - All Python commands use this virtualenv
- **Game Engine:** Pygame (simplest for 2D, best docs)
- **Audio Libraries:** 
  - scipy.io.wavfile (read WAV files)
  - numpy.fft (frequency analysis)
  - pygame.mixer (MP3 playback and loading)
  - pygame.sndarray (audio sample access for MP3)
  - librosa (tempo estimation and beat tracking)
  - tkinter (file picker - built-in, with command-line fallback)
- **Philosophy:** Barebones MVP - get something working ASAP, no matter how simple

## Gameplay Decisions
- **Scoring:** Distance traveled before death
- **Victory:** Stats screen when song completes successfully
- **Character:** Use character-sprite.png from assets directory (scaled to 48x48)
- **Visual Style:** Whatever is easiest/fastest to implement
- **Song Loading:** File picker for MP3/WAV files (tkinter with CLI fallback)
- **Priority:** Get basic cave + movement working first

## Asset Organization
- character-sprite.png in assets/ directory
- Keep project organized but minimal

## Current State (as of last spec reconciliation)
- **MVP Complete:** Core gameplay loop works
- **Implemented:** Graduated thrust, proximity boost, forward constraint (gameplay-improvements spec)
- **Implemented:** Beat grid visualization (librosa-based tempo detection, visual beat markers)
- **Stable:** Cave generation, collision detection, developer mode, shutdown handling

## Completed Spec: beat-grid-visualization
Replaced onset-based beat detection with tempo-based beat tracking:
- `librosa.beat.beat_track()` for tempo estimation and beat grid generation
- Visual beat markers overlaid on cave (color #425af5, 40% opacity)
- Border around screen in same color for DJ-software aesthetic
- Scrollable developer mode slider panel
- BeatGrid class for managing beat positions and timing queries
- `beat_marker_opacity`: Configurable opacity for beat markers (default: 0.4)
- Detected BPM displayed in developer mode (read-only)

## Previous Spec: gameplay-improvements (Implemented)
- `beat_window`: Time window for 100% thrust (default: 100ms)
- `beat_drift_window`: Linear scaling zone after beat_window (default: 200ms)
- `proximity_boost_zone`: Distance from walls for boost (default: 50px)
- `proximity_boost_multiplier`: Thrust multiplier in zone (default: 1.5x)
