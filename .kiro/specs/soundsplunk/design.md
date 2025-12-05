# Design Document - Soundsplunk

## Overview

Soundsplunk is implemented as a single-threaded Python game using Pygame for rendering and input handling. The architecture separates audio processing (waveform and spectrum extraction) from game logic and rendering. Audio files are preprocessed to generate waveform geometry and frequency spectrum data before gameplay begins. The game loop handles player input, physics updates, collision detection, and rendering at a fixed frame rate while synchronizing with audio playback.

## Architecture

### High-Level Components

```
┌─────────────────┐
│  File Loader    │ (tkinter file dialog)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Audio Processor │ (scipy, numpy)
│  - Waveform     │
│  - Spectrum     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Game Engine   │ (Pygame)
│  - Game Loop    │
│  - Physics      │
│  - Collision    │
│  - Rendering    │
└─────────────────┘
```

### Component Responsibilities

1. **File Loader**: Presents file picker, validates audio file format
2. **Audio Processor**: Extracts waveform data and frequency spectrum, preprocesses into game-ready data structures
3. **Game Engine**: Manages game state, player input, physics simulation, collision detection, and rendering

## Components and Interfaces

### 1. AudioProcessor

**Purpose:** Load and analyze audio files to extract waveform, frequency spectrum data, and beat timings.

**Key Methods:**
- `load_audio(filepath: str) -> tuple[np.ndarray, int]`: Load audio file and return samples and sample rate
- `extract_waveform(samples: np.ndarray, sample_rate: int) -> list[float]`: Extract amplitude values over time
- `extract_spectrum(samples: np.ndarray, sample_rate: int) -> list[tuple[float, float, float]]`: Compute bass, mid, treble energy for time segments
- `detect_beats(samples: np.ndarray, sample_rate: int) -> list[float]`: Detect beat timings in seconds
- `get_duration(sample_rate: int, num_samples: int) -> float`: Calculate audio duration in seconds

**Implementation Notes:**
- Use `scipy.io.wavfile` to read audio (convert MP3 to WAV if needed, or use pygame.mixer for MP3 support)
- Downsample waveform to match game's horizontal resolution (e.g., one sample per pixel or per time window)
- Use `numpy.fft.fft()` for frequency analysis
- Divide spectrum into three bands: bass (20-250 Hz), mids (250-4000 Hz), treble (4000+ Hz)
- Normalize energy values to [0, 1] range
- For beat detection, use existing libraries like `librosa` or implement onset detection based on spectral flux
- Define "on beat window" as ±100ms around each detected beat

### 2. CaveGeometry

**Purpose:** Convert waveform data into cave ceiling and floor coordinates.

**Key Methods:**
- `generate_from_waveform(waveform: list[float], width: int, height: int) -> None`: Create ceiling and floor point lists
- `get_ceiling_y(x: int) -> float`: Get ceiling Y coordinate at horizontal position X
- `get_floor_y(x: int) -> float`: Get floor Y coordinate at horizontal position X
- `get_color(x: int) -> tuple[int, int, int]`: Get RGB color for cave segment at position X

**Data Structure:**
```python
{
    'ceiling': [(x0, y0), (x1, y1), ...],  # List of points
    'floor': [(x0, y0), (x1, y1), ...],
    'colors': [(r, g, b), ...]  # One color per X position
}
```

**Implementation Notes:**
- Map waveform amplitude to vertical offset from screen center
- Ceiling = center_y - amplitude * scale_factor
- Floor = center_y + amplitude * scale_factor
- Store colors aligned with X positions for efficient lookup during rendering

### 3. Player

**Purpose:** Represent the player character with position, velocity, gravity physics, and sprite.

**Attributes:**
- `position: tuple[float, float]` - Current (x, y) position
- `velocity: tuple[float, float]` - Current (vx, vy) velocity
- `sprite: pygame.Surface` - Character image
- `hitbox: pygame.Rect` - Collision detection rectangle
- `gravity: float` - Constant downward acceleration

**Key Methods:**
- `apply_thrust(direction: str, on_beat: bool) -> None`: Apply thrust if on beat (for vertical) or within constraints (for horizontal)
- `update(dt: float, playhead_x: float, camera_x: float, screen_width: int, playhead_speed: float) -> None`: Update position based on velocity, apply gravity, air resistance, and forward momentum constraint
- `get_hitbox() -> pygame.Rect`: Return current collision rectangle
- `render(screen: pygame.Surface, camera_offset: float) -> None`: Draw sprite to screen
- `constrain_forward_momentum(playhead_x: float, camera_x: float, screen_width: int, playhead_speed: float) -> None`: Limit forward speed when player reaches 33% screen width ahead of playhead

**Implementation Notes:**
- Gravity constant: 310 pixels/second² (tuned for game feel)
- Vertical thrust only applies when `on_beat` is True (note: rhythm mechanic needs polish - see Future Enhancements)
- Thrust power: 1875 pixels/second² (tuned for playability)
- Forward momentum constraint: when player reaches 33% of viewable screen width ahead of playhead, horizontal velocity is capped to match playhead speed exactly (note: needs polish - see Future Enhancements)
- Player maintains constant distance ahead of playhead at 33% threshold unless decelerating
- Air resistance applies deceleration (0.85 multiplier) to horizontal movement
- Sprite loaded from assets/character-sprite.png and scaled to 48x48 pixels
- Player starts at 45% of screen width (approximately 576px from left edge)

### 4. GameState

**Purpose:** Manage overall game state, scoring, beat tracking, and game flow.

**Attributes:**
- `life_points: float` - Current player health (starts at 100)
- `distance_score: float` - Distance traveled
- `playhead_position: float` - Current position in song (in time units)
- `game_status: str` - One of: 'playing', 'victory', 'game_over'
- `audio_duration: float` - Total song length in seconds
- `beat_times: list[float]` - List of beat timings in seconds
- `current_time: float` - Current playback time in seconds
- `camera_x: float` - Camera position for viewport scrolling

**Key Methods:**
- `update(dt: float) -> None`: Update playhead position, camera, check win/lose conditions
- `handle_collision(collision_type: str) -> None`: Reduce life points based on collision type
- `check_victory() -> bool`: Check if song completed with life remaining
- `check_game_over() -> bool`: Check if life points depleted
- `is_on_beat(current_time: float) -> bool`: Check if current time is within an "on beat" window

**Implementation Notes:**
- Collision damage: 10 life points per collision (configurable)
- Playhead advances based on audio playback time
- Camera follows player with slight offset to show upcoming cave
- Player starts close to playhead (e.g., 100 pixels ahead)
- On beat window: ±100ms around each detected beat
- Victory when playhead reaches end and life > 0
- Game over when life <= 0

### 5. CollisionDetector

**Purpose:** Detect collisions between player and cave geometry or playhead.

**Key Methods:**
- `check_ceiling_collision(player_hitbox: pygame.Rect, ceiling_y: float) -> bool`: Check if player hit ceiling
- `check_floor_collision(player_hitbox: pygame.Rect, floor_y: float) -> bool`: Check if player hit floor
- `check_playhead_collision(player_x: float, playhead_x: float) -> bool`: Check if playhead overtook player

**Implementation Notes:**
- Use simple rectangle-to-point collision for ceiling/floor
- Playhead collision when player_x <= playhead_x
- Return collision type for appropriate damage application

### 6. Renderer

**Purpose:** Draw all game elements to the screen with camera-based viewport.

**Key Methods:**
- `render_cave(cave: CaveGeometry, camera_x: float) -> None`: Draw visible portion of cave ceiling, floor, and colored background
- `render_player(player: Player, camera_x: float) -> None`: Draw player sprite in screen space
- `render_playhead(playhead_position: float, camera_x: float) -> None`: Draw playhead marker
- `render_beat_indicator(is_on_beat: bool) -> None`: Draw visual feedback for beat timing
- `render_ui(life_points: float, distance_score: float) -> None`: Draw HUD elements
- `render_end_screen(game_status: str, final_score: float, remaining_life: float) -> None`: Draw victory/game over screen

**Implementation Notes:**
- Camera viewport shows only a portion of the cave (e.g., 1280 pixels wide)
- Convert world coordinates to screen coordinates using camera_x offset
- Only render cave segments visible within the viewport for performance
- Use Pygame drawing primitives: `pygame.draw.polygon()` for cave, `pygame.draw.line()` for playhead
- Cave ceiling and floor rendered in black color (RGB: 0, 0, 0)
- Background between ceiling and floor filled with frequency-based colors
- Beat indicator: subtle pulse or border flash when on beat
- HUD rendered with `pygame.font` in top-left corner

### 7. GameLoop

**Purpose:** Main game loop coordinating all systems.

**Key Methods:**
- `run() -> str`: Main loop handling events, updates, and rendering. Returns game end status.
- `handle_input(events: list[pygame.event.Event]) -> None`: Process keyboard input and shutdown events
- `update(dt: float) -> None`: Update all game systems
- `render() -> None`: Render all game elements
- `shutdown() -> None`: Clean shutdown sequence with resource cleanup
- `start_audio() -> None`: Start audio playback
- `_apply_developer_mode_parameters() -> None`: Apply slider values to player/game_state in real-time

**Implementation Notes:**
- Target 60 FPS with fixed timestep
- Audio playback managed by pygame.mixer
- Check shutdown flag each iteration to allow clean exit
- Handle pygame.QUIT event to trigger shutdown
- In developer mode, save config during shutdown via shutdown_handler
- Grace period: 0.5 seconds at start to prevent immediate collisions
- SIGALRM timer (macOS): 100ms interval to interrupt pygame event loop and allow signal processing
- Loop structure:
  ```python
  while running:
      if shutdown_handler.should_shutdown():
          break
      dt = clock.tick(60) / 1000.0
      pygame.event.pump()
      events = pygame.event.get()
      handle_input(events)
      if not running:
          break
      update(dt)
      render()
  # finally block handles cleanup
  ```

### Debug Mode

**Purpose:** Provide detailed logging for troubleshooting game loop and shutdown behavior.

**Activation:** `python main.py --debug`

**What it logs:**
- Game loop initialization steps
- Frame count (every 60 frames)
- Shutdown flag checks
- Signal handler calls
- Config saving steps
- Resource cleanup steps (mixer, display, pygame)
- SIGALRM timer setup and cancellation

**Implementation Notes:**
- Enabled via `--debug` command-line flag
- Sets `DEBUG = True` in game_loop.py and shutdown_handler.py
- All debug output uses `debug_print()` function which only prints when DEBUG=True
- No performance impact when disabled

### 8. DeveloperMode

**Purpose:** Provide real-time parameter tuning interface for game physics.

**Key Methods:**
- `__init__(enabled: bool, config_path: str)`: Initialize developer mode with enable flag and config file path
- `render_sliders(screen: pygame.Surface) -> None`: Draw parameter sliders on right side of screen
- `handle_slider_input(mouse_pos: tuple, mouse_pressed: bool) -> None`: Process mouse interaction with sliders
- `get_parameter(param_name: str) -> float`: Get current value of a parameter
- `set_parameter(param_name: str, value: float) -> None`: Set value of a parameter
- `save_config() -> None`: Write current parameter values to JSON config file
- `load_config() -> dict`: Load parameter values from JSON config file
- `initialize_fonts() -> None`: Initialize pygame fonts (call after pygame.init())

**Slider Parameters (7 total):**
- `gravity`: Downward acceleration (0-2000 pixels/second²), default 310
- `thrust_force`: Upward/directional thrust power (0-3000 pixels/second²), default 1875
- `deceleration`: Horizontal air resistance (0-1 multiplier), default 0.85
- `max_speed_multiplier`: Maximum horizontal speed relative to playhead (1.0-1.5), default 1.065
- `collision_damage`: Life points lost per collision (0-50), default 10
- `camera_player_offset`: Player distance from left screen edge (100-800 pixels), default 400
- `player_start_offset`: Starting distance ahead of playhead (50-500 pixels), default 200

**Data Structure:**
```python
{
    'sliders': [
        {
            'name': 'gravity',
            'display_name': 'Gravity',
            'value': 310.0,
            'min_value': 0.0,
            'max_value': 2000.0,
            'rect': pygame.Rect(...)  # Slider UI rectangle
            'dragging': bool  # Whether slider is being dragged
        },
        ...
    ]
}
```

**Implementation Notes:**
- Enabled via command-line flag: `python main.py --dev`
- Config file stored as JSON at `game_config.json`
- Sliders positioned on right side of screen (x_offset: 1050)
- Each slider shows: label, current value, min/max range
- Mouse drag updates values in real-time
- Values applied immediately to game physics via `_apply_developer_mode_parameters()` in GameLoop
- On game exit (Ctrl-C or window close), save config automatically
- When developer mode is disabled, death/game-over work normally
- When developer mode is enabled, life points still decrease but game never ends (status forced to 'playing')

### 9. ShutdownHandler

**Purpose:** Manage clean game exit and configuration saving during shutdown.

**Key Methods:**
- `register_signal_handlers() -> None`: Register Ctrl-C (SIGINT) handler for clean shutdown
- `initiate_shutdown(save_config: bool = False, config_saver: Callable = None) -> None`: Begin shutdown sequence, optionally saving config
- `cleanup_resources() -> None`: Release pygame resources, close audio, cleanup threads
- `save_and_exit(config_saver: Callable = None, exit_code: int = 0) -> None`: Save configuration and exit process
- `should_shutdown() -> bool`: Check if shutdown has been initiated
- `add_cleanup_callback(callback: Callable) -> None`: Add cleanup callback to execute during shutdown
- `restore_signal_handlers() -> None`: Restore original signal handlers

**Implementation Notes:**
- Use Python's `signal` module to catch SIGINT (Ctrl-C)
- Set a shutdown flag that the game loop checks each iteration
- When shutdown flag is set, exit game loop gracefully
- In developer mode, save config before exiting
- Ensure config save completes within 2 seconds (use timeout)
- **Critical cleanup order for macOS:**
  1. `pygame.mixer.music.stop()` - Stop playback
  2. `pygame.mixer.music.unload()` - Release file handles
  3. `pygame.mixer.quit()` - Quit mixer FIRST
  4. `pygame.display.quit()` - Then quit display
  5. `pygame.quit()` - Finally quit pygame
- Handle pygame QUIT event (window close) same as Ctrl-C
- Track signal count: first Ctrl-C initiates graceful shutdown, second forces immediate exit via `os._exit(0)`
- Post pygame.QUIT event to break out of event loop when signal received

### 10. CollisionPhysics

**Purpose:** Handle collision response to prevent player from passing through walls.

**Key Methods:**
- `resolve_ceiling_collision(player: Player, ceiling_y: float) -> None`: Stop player at ceiling and prevent upward movement
- `resolve_floor_collision(player: Player, floor_y: float) -> None`: Stop player at floor and prevent downward movement
- `apply_collision_response(player: Player, collision_type: str, boundary_y: float) -> None`: Generic collision resolution

**Implementation Notes:**
- When collision detected, set player position to boundary
- Zero out velocity component perpendicular to wall (e.g., vertical velocity for ceiling/floor)
- Allow velocity component parallel to wall (e.g., horizontal velocity)
- Player can move away from wall but not into it
- Collision response applied before damage calculation

## Data Models

### WaveformData
```python
@dataclass
class WaveformData:
    samples: np.ndarray  # Raw audio samples
    sample_rate: int     # Samples per second
    duration: float      # Total duration in seconds
    amplitudes: list[float]  # Downsampled amplitude values for cave generation
```

### SpectrumData
```python
@dataclass
class SpectrumData:
    bass_energy: list[float]   # Normalized bass energy per time segment
    mid_energy: list[float]    # Normalized mid energy per time segment
    treble_energy: list[float] # Normalized treble energy per time segment
    time_per_segment: float    # Duration of each segment in seconds
```

### BeatData
```python
@dataclass
class BeatData:
    beat_times: list[float]  # Beat timings in seconds
    beat_window: float = 0.1  # ±100ms window for "on beat" detection
```

### GameConfig
```python
@dataclass
class GameConfig:
    screen_width: int = 1280
    screen_height: int = 720
    fps: int = 60
    initial_life: float = 100.0
    collision_damage: float = 10.0
    player_thrust: float = 1875.0  # pixels/second^2 (tuned for playability)
    player_gravity: float = 310.0  # pixels/second^2 downward (tuned for game feel)
    player_max_speed_multiplier: float = 1.065  # 6.5% faster than playhead
    player_deceleration: float = 0.85  # Horizontal air resistance multiplier
    cave_amplitude_scale: float = 320.0  # Max vertical offset from center (90% of 720/2)
    player_start_offset: float = 200.0  # pixels ahead of playhead at start (used by developer mode)
    viewport_width: int = 1280  # Width of visible cave portion
    beat_window: float = 0.1  # ±100ms window for "on beat" detection
    camera_player_offset: float = 400.0  # Keep player this many pixels from left edge
    cave_ceiling_color: list = [0, 0, 0]  # Black color for cave ceiling
    cave_floor_color: list = [0, 0, 0]  # Black color for cave floor
    config_file_path: str = "game_config.json"  # Path to save/load developer mode settings
    shutdown_timeout: float = 2.0  # Maximum time in seconds for shutdown operations
```

### Target Playhead Speed
The game uses a `target_playhead_speed` parameter (default: 150 pixels/second) defined in `main.py` to control gameplay pacing. This value determines:
- Cave width = target_playhead_speed × audio_duration
- How fast the cave scrolls during gameplay
- The baseline speed that `player_max_speed_multiplier` is applied to

This is a critical tuning parameter for game feel. Lower values (120) make the game easier/slower, higher values (180) make it faster/harder.

### DeveloperConfig
```python
@dataclass
class DeveloperConfig:
    enabled: bool = False  # Whether developer mode is active
    config_path: str = "game_config.json"  # Path to config file
    slider_width: int = 200  # Width of slider UI elements
    slider_height: int = 30  # Height of slider UI elements
    slider_margin: int = 20  # Spacing between sliders
    slider_x_offset: int = 1050  # X position for sliders (right side of screen)
```

## 
Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Valid audio files load successfully
*For any* valid MP3 audio file, the AudioProcessor should successfully load the file and return waveform data with non-zero samples.
**Validates: Requirements 1.2**

### Property 2: Invalid audio files trigger error handling
*For any* invalid or corrupted file path, the file loading system should raise an appropriate error and not crash the application.
**Validates: Requirements 1.3**

### Property 3: Waveform extraction produces valid data
*For any* loaded audio file, the extracted waveform should have amplitude values and a length proportional to the audio duration.
**Validates: Requirements 2.1**

### Property 4: Cave geometry mirrors waveform amplitude
*For any* waveform data, the ceiling and floor curves should be symmetric around the center line, with ceiling using positive offsets and floor using negative offsets from the waveform amplitude.
**Validates: Requirements 2.2, 2.3**

### Property 5: Amplitude determines passage width
*For any* two points in the waveform, the point with higher amplitude should produce a wider passage (greater distance between ceiling and floor) than the point with lower amplitude.
**Validates: Requirements 2.5**

### Property 6: Spectrum analysis produces three normalized bands
*For any* audio file, the frequency spectrum analysis should produce bass, mid, and treble energy values, all normalized to the range [0, 1].
**Validates: Requirements 3.1, 3.2**

### Property 7: Spectrum maps to RGB color channels
*For any* spectrum data point, the resulting RGB color should have red channel equal to bass energy, green channel equal to mid energy, and blue channel equal to treble energy (scaled to 0-255 range).
**Validates: Requirements 3.3, 3.4, 3.5**

### Property 8: Directional input applies corresponding thrust
*For any* directional key press (up/W, down/S, left/A, right/D), the player's velocity should change in the corresponding direction after the input is processed.
**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

### Property 9: Deceleration reduces velocity over time
*For any* player state with non-zero velocity and no thrust applied, the velocity magnitude should decrease over time until reaching zero.
**Validates: Requirements 4.5**

### Property 10: Playhead and cave scroll synchronization
*For any* game state during audio playback, the playhead position and cave scroll offset should advance at the same rate, maintaining synchronization with the audio playback time.
**Validates: Requirements 5.2, 5.3**

### Property 11: Player horizontal speed constraint
*For any* player state, the horizontal velocity should never exceed 1.02 times the playhead scroll speed, even when maximum forward thrust is applied.
**Validates: Requirements 5.5**

### Property 12: Collisions reduce life points
*For any* collision event (ceiling, floor, or playhead), the player's life points should decrease by the configured collision damage amount.
**Validates: Requirements 6.1, 6.2, 6.3**

### Property 13: Zero life ends game
*For any* game state where life points reach or fall below zero, the game status should transition to 'game_over'.
**Validates: Requirements 6.4**

### Property 14: Distance score increases monotonically
*For any* sequence of game updates while playing, the distance score should never decrease and should increase proportionally to the player's horizontal movement.
**Validates: Requirements 7.2**

### Property 15: Victory requires song completion with life remaining
*For any* game state where the playhead reaches the end of the song AND life points are greater than zero, the game status should transition to 'victory'.
**Validates: Requirements 8.1**

### Property 16: Game over occurs when life depletes before song end
*For any* game state where life points reach zero before the song completes, the game status should transition to 'game_over'.
**Validates: Requirements 8.4**

### Property 17: Beat detection produces ordered timestamps
*For any* audio file, the beat detection should return a list of timestamps in ascending order, all within the range [0, song_duration].
**Validates: Requirements 4.1**

### Property 18: On beat window detection
*For any* beat time and query time, the is_on_beat function should return True if and only if the query time is within the beat window (±100ms) of any beat time.
**Validates: Requirements 4.2**

### Property 19: Thrust applies when on beat
*For any* player state, when apply_thrust is called with on_beat=True, the player's velocity should change in the thrust direction.
**Validates: Requirements 4.3**

### Property 20: Thrust ignored when off beat
*For any* player state, when apply_thrust is called with on_beat=False for vertical thrust, the player's vertical velocity should remain unchanged.
**Validates: Requirements 4.4**

### Property 21: Gravity causes downward acceleration
*For any* player state with no upward thrust applied, after updating physics for a time step, the vertical velocity should decrease (become more negative) due to gravity.
**Validates: Requirements 5.3**

### Property 22: Viewport renders only visible cave segments
*For any* camera position, the renderer should only request cave geometry data within the viewport bounds [camera_x, camera_x + viewport_width].
**Validates: Requirements 6.3**

### Property 23: Camera follows player
*For any* player position, the camera position should be updated such that the player remains visible within the viewport boundaries.
**Validates: Requirements 6.4**

### Property 24: Ceiling collision stops player at boundary
*For any* player state where a ceiling collision is detected, after collision resolution the player's Y position should be at or below the ceiling Y coordinate, and vertical velocity should be non-positive.
**Validates: Requirements 11.1, 11.3**

### Property 25: Floor collision stops player at boundary
*For any* player state where a floor collision is detected, after collision resolution the player's Y position should be at or above the floor Y coordinate, and vertical velocity should be non-negative.
**Validates: Requirements 11.2, 11.3**

### Property 26: Collision allows movement away from wall
*For any* player state stopped at a collision boundary, applying thrust away from the boundary should result in velocity change in that direction.
**Validates: Requirements 11.4**

### Property 27: Developer mode disables game over
*For any* game state in developer mode where life points reach zero, the game status should remain 'playing' and not transition to 'game_over'.
**Validates: Requirements 12.2**

### Property 28: Slider adjustments update parameters in real-time
*For any* slider value change in developer mode, the corresponding physics parameter should immediately reflect the new value in the next game update.
**Validates: Requirements 12.4**

### Property 29: Config save preserves all parameters
*For any* set of adjusted parameters in developer mode, after saving and reloading the config file, all parameter values should match their adjusted values.
**Validates: Requirements 12.5**

### Property 30: Developer mode flag enables features
*For any* game start with the developer mode flag, developer mode features (sliders, no death) should be active; without the flag, they should be inactive.
**Validates: Requirements 12.1, 12.8**

### Property 31: Forward momentum constraint at 33% threshold
*For any* player state where the player's screen position is at or beyond 33% of the screen width ahead of the playhead, the player's horizontal velocity should be constrained to match the playhead speed exactly.
**Validates: Requirements 6.5**

### Property 32: Player maintains distance at threshold
*For any* player state at the 33% threshold with no deceleration input, the distance between player and playhead should remain constant over time.
**Validates: Requirements 6.6**

### Property 33: Cave rendering uses black color
*For any* rendered cave frame, the ceiling and floor polygons should be drawn with RGB color (0, 0, 0).
**Validates: Requirements 10.2, 10.3**

### Property 34: Shutdown completes within timeout
*For any* shutdown sequence initiated by Ctrl-C or window close, the process should terminate within the configured shutdown timeout (2 seconds).
**Validates: Requirements 13.3, 13.4**

### Property 35: Config saves before exit in dev mode
*For any* shutdown in developer mode, the configuration file should be written with current parameter values before the process exits.
**Validates: Requirements 13.2**

### Property 36: Clean exit without hanging
*For any* shutdown event (Ctrl-C or window close), the game should exit cleanly without requiring process termination.
**Validates: Requirements 13.1, 13.3, 13.5**

## Error Handling

### Audio Loading Errors
- **Invalid file format**: Display user-friendly error message, return to file picker
- **File not found**: Display error message, return to file picker
- **Corrupted audio data**: Catch exceptions during waveform extraction, display error, return to file picker

### Runtime Errors
- **Audio playback failure**: Log error, attempt to continue with silent playback or exit gracefully
- **Rendering errors**: Log error, attempt to continue with degraded visuals or exit gracefully
- **Out of bounds access**: Clamp array indices to valid ranges to prevent crashes

### Input Validation
- **File path validation**: Check file exists and has valid extension before attempting to load
- **Audio data validation**: Verify sample rate and sample count are positive before processing

## Testing Strategy

### Unit Testing
We will use Python's built-in `unittest` framework for unit tests. Unit tests will cover:

- **AudioProcessor**: Test waveform extraction with known audio samples, verify spectrum analysis produces expected band counts
- **CaveGeometry**: Test ceiling/floor generation with known waveform inputs, verify color mapping
- **Player**: Test thrust application, velocity updates, hitbox calculations
- **CollisionDetector**: Test collision detection with known player and cave positions
- **GameState**: Test state transitions (playing → victory, playing → game_over), score updates

Example unit tests:
- Test that a silent audio file (all zeros) produces a flat cave (ceiling and floor at center)
- Test that applying upward thrust increases player's upward velocity
- Test that collision with ceiling reduces life by expected amount

### Property-Based Testing
We will use **Hypothesis** for property-based testing in Python. Hypothesis will generate random test inputs to verify universal properties.

**Configuration**: Each property-based test will run a minimum of 100 iterations to ensure thorough coverage of the input space.

**Tagging**: Each property-based test will include a comment tag in this format:
```python
# Feature: soundsplunk, Property X: [property description]
```

Property-based tests will cover:

- **Property 1-3**: Generate random audio data (valid and invalid) to test loading and waveform extraction
- **Property 4-5**: Generate random waveform amplitudes to test cave geometry generation
- **Property 6-7**: Generate random audio samples to test spectrum analysis and color mapping
- **Property 8-9**: Generate random input sequences and initial velocities to test player physics
- **Property 10-11**: Generate random game states to test playhead synchronization and speed constraints
- **Property 12-13**: Generate random collision scenarios to test life reduction and game over
- **Property 14-16**: Generate random game progression sequences to test scoring and win/lose conditions

**Test Generators**:
- `audio_samples()`: Generate random numpy arrays representing audio samples
- `waveform_data()`: Generate random amplitude lists
- `spectrum_data()`: Generate random (bass, mid, treble) tuples with values in [0, 1]
- `player_state()`: Generate random player positions and velocities
- `game_state()`: Generate random game states with varying life, score, and playhead positions

### Integration Testing
Integration tests will verify end-to-end workflows:
- Load audio file → generate cave → start game → verify initial state
- Simulate player movement → verify collision detection → verify life reduction
- Simulate full song playback → verify victory condition

### Manual Testing
Manual testing will focus on aspects difficult to automate:
- Visual quality of cave rendering and colors
- Audio-visual synchronization feel
- Control responsiveness and game feel
- UI clarity and readability
- Victory/game over screen appearance

## Performance Considerations

### Audio Preprocessing
- Waveform and spectrum extraction done once at load time, not during gameplay
- Downsample waveform to match game resolution (e.g., 1 sample per 5 pixels) to reduce memory

### Rendering Optimization
- Use Pygame's hardware acceleration where available
- Limit cave rendering to visible screen area (camera culling)
- Pre-compute cave polygons rather than recalculating each frame
- Use dirty rectangle rendering for UI elements that don't change frequently

### Memory Management
- Store only necessary audio data (downsampled waveform and spectrum)
- Release original audio samples after preprocessing
- Limit cave geometry to reasonable resolution

## Future Enhancements (Out of Scope for MVP)

### Polish Phase (High Priority)
- **Rhythm mechanic improvement**: Current beat detection is basic energy-based onset detection. Needs refinement to feel tight and responsive. Consider using librosa for better beat detection.
- **Forward momentum constraint polish**: The 33% threshold constraint exists but doesn't feel quite right. Needs tuning and possibly a different approach.

### Feature Enhancements
- Multiple difficulty levels (different life amounts, speed multipliers)
- Power-ups and collectibles in the cave
- Leaderboards and score persistence
- More sophisticated visual effects (particles, trails, screen shake)
- Support for more audio formats (OGG, FLAC)
- Real-time waveform generation instead of preprocessing
- Multiplayer or race mode
