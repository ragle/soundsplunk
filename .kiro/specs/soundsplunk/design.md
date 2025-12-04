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

**Purpose:** Load and analyze audio files to extract waveform and frequency spectrum data.

**Key Methods:**
- `load_audio(filepath: str) -> tuple[np.ndarray, int]`: Load audio file and return samples and sample rate
- `extract_waveform(samples: np.ndarray, sample_rate: int) -> list[float]`: Extract amplitude values over time
- `extract_spectrum(samples: np.ndarray, sample_rate: int) -> list[tuple[float, float, float]]`: Compute bass, mid, treble energy for time segments
- `get_duration(sample_rate: int, num_samples: int) -> float`: Calculate audio duration in seconds

**Implementation Notes:**
- Use `scipy.io.wavfile` to read audio (convert MP3 to WAV if needed, or use pygame.mixer for MP3 support)
- Downsample waveform to match game's horizontal resolution (e.g., one sample per pixel or per time window)
- Use `numpy.fft.fft()` for frequency analysis
- Divide spectrum into three bands: bass (20-250 Hz), mids (250-4000 Hz), treble (4000+ Hz)
- Normalize energy values to [0, 1] range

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

**Purpose:** Represent the player character with position, velocity, and sprite.

**Attributes:**
- `position: tuple[float, float]` - Current (x, y) position
- `velocity: tuple[float, float]` - Current (vx, vy) velocity
- `sprite: pygame.Surface` - Character image
- `hitbox: pygame.Rect` - Collision detection rectangle

**Key Methods:**
- `apply_thrust(direction: str) -> None`: Apply thrust in specified direction (up, down, left, right)
- `update(dt: float) -> None`: Update position based on velocity and apply deceleration
- `get_hitbox() -> pygame.Rect`: Return current collision rectangle
- `render(screen: pygame.Surface, camera_offset: float) -> None`: Draw sprite to screen

**Implementation Notes:**
- Thrust values should be tuned for responsive but not overly sensitive controls
- Deceleration simulates drag/friction
- Horizontal speed capped at 1.02x playhead speed (2% faster maximum)
- Sprite loaded from assets/character-sprite.png

### 4. GameState

**Purpose:** Manage overall game state, scoring, and game flow.

**Attributes:**
- `life_points: float` - Current player health (starts at 100)
- `distance_score: float` - Distance traveled
- `playhead_position: float` - Current position in song (in pixels or time units)
- `game_status: str` - One of: 'playing', 'victory', 'game_over'
- `audio_duration: float` - Total song length in seconds

**Key Methods:**
- `update(dt: float) -> None`: Update playhead position, check win/lose conditions
- `handle_collision(collision_type: str) -> None`: Reduce life points based on collision type
- `check_victory() -> bool`: Check if song completed with life remaining
- `check_game_over() -> bool`: Check if life points depleted

**Implementation Notes:**
- Collision damage: 10 life points per collision (configurable)
- Playhead advances at pixels_per_second = (total_cave_width / audio_duration)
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

**Purpose:** Draw all game elements to the screen.

**Key Methods:**
- `render_cave(cave: CaveGeometry, camera_offset: float) -> None`: Draw cave ceiling, floor, and colored background
- `render_player(player: Player, camera_offset: float) -> None`: Draw player sprite
- `render_playhead(playhead_position: float, camera_offset: float) -> None`: Draw playhead marker
- `render_ui(life_points: float, distance_score: float) -> None`: Draw HUD elements
- `render_end_screen(game_status: str, final_score: float, remaining_life: float) -> None`: Draw victory/game over screen

**Implementation Notes:**
- Use Pygame drawing primitives: `pygame.draw.polygon()` for cave, `pygame.draw.line()` for playhead
- Camera offset scrolls the world horizontally to keep player in view
- Background between ceiling and floor filled with frequency-based colors using `pygame.draw.rect()` or polygon fills
- HUD rendered with `pygame.font` in top-left corner

### 7. GameLoop

**Purpose:** Main game loop coordinating all systems.

**Key Methods:**
- `run() -> None`: Main loop handling events, updates, and rendering
- `handle_input(events: list[pygame.event.Event]) -> None`: Process keyboard input
- `update(dt: float) -> None`: Update all game systems
- `render() -> None`: Render all game elements

**Implementation Notes:**
- Target 60 FPS with fixed timestep
- Audio playback managed by pygame.mixer
- Loop structure:
  ```python
  while running:
      dt = clock.tick(60) / 1000.0
      handle_input(pygame.event.get())
      update(dt)
      render()
      pygame.display.flip()
  ```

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

### GameConfig
```python
@dataclass
class GameConfig:
    screen_width: int = 1280
    screen_height: int = 720
    fps: int = 60
    initial_life: float = 100.0
    collision_damage: float = 10.0
    player_thrust: float = 500.0  # pixels/second^2
    player_max_speed_multiplier: float = 1.02  # 2% faster than playhead
    cave_amplitude_scale: float = 200.0  # Max vertical offset from center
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

- Multiple difficulty levels (different life amounts, speed multipliers)
- Power-ups and collectibles in the cave
- Leaderboards and score persistence
- More sophisticated visual effects (particles, trails, screen shake)
- Support for more audio formats (OGG, FLAC)
- Real-time waveform generation instead of preprocessing
- Multiplayer or race mode
