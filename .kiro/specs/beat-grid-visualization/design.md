# Design Document - Beat Grid Visualization

## Overview

This design replaces the unreliable onset-based beat detection with librosa's tempo-based beat tracking and adds visual beat grid markers to the cave. The key insight is that onset detection finds energy changes, not rhythmic beats - librosa's `beat_track` uses dynamic programming to find a consistent beat grid that matches human perception.

The beat grid serves dual purposes:
1. **Visual feedback**: Players see upcoming beats and can anticipate timing
2. **Timing reference**: The same beat times used for rendering are used for thrust evaluation

**Critical Synchronization Principle:** Beat markers are positioned at `beat_time × playhead_speed` in cave coordinates. When the playhead (which moves at `playhead_speed` pixels/second) reaches a beat marker, the song time equals that beat's timestamp. This ensures visual and gameplay timing are perfectly aligned.

## Architecture

### System Coordination

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Audio Processing (startup)                    │
│  librosa.beat.beat_track() → beat_times[], bpm                      │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         BeatGrid                                     │
│  - Stores beat_times[] (seconds)                                    │
│  - Converts to X positions: beat_time × playhead_speed              │
│  - Provides get_nearest_beat(song_time) for timing evaluation       │
└─────────────────────────────┬───────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│    Renderer     │ │   GameState     │ │   GameLoop      │
│ - Draw beat     │ │ - get_beat_     │ │ - Query beat    │
│   markers at    │ │   multiplier()  │ │   multiplier    │
│   X positions   │ │   uses BeatGrid │ │   for thrust    │
│ - Draw border   │ │                 │ │                 │
└─────────────────┘ └─────────────────┘ └─────────────────┘
```

### Position/Time Relationships

All systems use consistent coordinate transformations:

```
Song Time (seconds) ←→ Cave X Position (pixels)
─────────────────────────────────────────────────
cave_x = song_time × playhead_speed
song_time = cave_x / playhead_speed

Playhead Position:
  playhead_x = current_song_time × playhead_speed

Beat Marker Position:
  marker_x = beat_time × playhead_speed

Screen Position (for rendering):
  screen_x = cave_x - camera_offset
```

## Components and Interfaces

### 1. BeatGrid (New Class)

A dedicated class to manage beat grid data and provide timing queries.

```python
@dataclass
class BeatGrid:
    """Manages beat grid data for visualization and timing."""
    beat_times: List[float]  # Beat timestamps in seconds
    bpm: float               # Detected tempo
    playhead_speed: float    # Pixels per second
    
    def get_beat_x_positions(self) -> List[float]:
        """Convert beat times to cave X positions."""
        return [t * self.playhead_speed for t in self.beat_times]
    
    def get_nearest_beat_offset(self, song_time: float) -> float:
        """
        Get timing offset to nearest beat.
        
        Returns:
            Offset in seconds (negative = before beat, positive = after beat)
        """
        if not self.beat_times:
            return float('inf')
        
        # Binary search for efficiency
        idx = bisect.bisect_left(self.beat_times, song_time)
        
        candidates = []
        if idx > 0:
            candidates.append(song_time - self.beat_times[idx - 1])
        if idx < len(self.beat_times):
            candidates.append(song_time - self.beat_times[idx])
        
        # Return offset with smallest absolute value
        return min(candidates, key=abs) if candidates else float('inf')
    
    def get_visible_beat_positions(self, camera_x: float, viewport_width: int) -> List[float]:
        """Get screen X positions of beats visible in current viewport."""
        visible = []
        for beat_x in self.get_beat_x_positions():
            screen_x = beat_x - camera_x
            if -10 <= screen_x <= viewport_width + 10:  # Small margin
                visible.append(screen_x)
        return visible
```

### 2. AudioProcessor (Modified)

Replace onset detection with librosa beat tracking.

```python
def detect_beats_librosa(self, samples: np.ndarray, sample_rate: int) -> Tuple[List[float], float]:
    """
    Detect beats using librosa's tempo-based beat tracking.
    
    Returns:
        Tuple of (beat_times in seconds, estimated BPM)
    """
    import librosa
    
    try:
        # Use librosa's beat_track for tempo-based detection
        tempo, beat_frames = librosa.beat.beat_track(
            y=samples,
            sr=sample_rate,
            units='frames',
            trim=True
        )
        
        # Convert frames to time
        beat_times = librosa.frames_to_time(beat_frames, sr=sample_rate)
        
        # Handle tempo as array (librosa 0.10+) or scalar
        bpm = float(tempo[0]) if hasattr(tempo, '__len__') else float(tempo)
        
        return beat_times.tolist(), bpm
        
    except Exception as e:
        print(f"Warning: librosa beat detection failed: {e}")
        # Fallback: generate beats at default 120 BPM
        duration = len(samples) / sample_rate
        default_bpm = 120.0
        beat_interval = 60.0 / default_bpm
        beat_times = [i * beat_interval for i in range(int(duration / beat_interval))]
        return beat_times, default_bpm
```

### 3. Renderer (Modified)

Add beat grid rendering with border.

```python
# New constants
BEAT_GRID_COLOR = (66, 90, 245)  # #425af5
BEAT_MARKER_WIDTH = 2
DEFAULT_BEAT_OPACITY = 0.4

def render_beat_grid(self, beat_grid: BeatGrid, camera_offset: float,
                     ceiling_points: List, floor_points: List,
                     opacity: float = DEFAULT_BEAT_OPACITY) -> None:
    """
    Render beat markers as vertical lines on the cave.
    
    Args:
        beat_grid: BeatGrid instance with beat positions
        camera_offset: Current camera X position
        ceiling_points: Cave ceiling Y values
        floor_points: Cave floor Y values
        opacity: Marker opacity (0.0 to 1.0)
    """
    # Create semi-transparent surface for beat markers
    beat_surface = pygame.Surface(
        (self.screen.get_width(), self.screen.get_height()),
        pygame.SRCALPHA
    )
    
    color_with_alpha = (*BEAT_GRID_COLOR, int(255 * opacity))
    
    # Get visible beat positions
    visible_positions = beat_grid.get_visible_beat_positions(
        camera_offset, self.screen.get_width()
    )
    
    for screen_x in visible_positions:
        # Get ceiling and floor Y at this position
        cave_x = screen_x + camera_offset
        ceiling_y = self._get_ceiling_at(cave_x, ceiling_points)
        floor_y = self._get_floor_at(cave_x, floor_points)
        
        # Draw vertical line from ceiling to floor
        pygame.draw.line(
            beat_surface,
            color_with_alpha,
            (int(screen_x), int(ceiling_y)),
            (int(screen_x), int(floor_y)),
            BEAT_MARKER_WIDTH
        )
    
    self.screen.blit(beat_surface, (0, 0))

def render_border(self, opacity: float = DEFAULT_BEAT_OPACITY) -> None:
    """
    Render border around screen edges in beat grid color.
    """
    color_with_alpha = (*BEAT_GRID_COLOR, int(255 * opacity))
    border_surface = pygame.Surface(
        (self.screen.get_width(), self.screen.get_height()),
        pygame.SRCALPHA
    )
    
    width = self.screen.get_width()
    height = self.screen.get_height()
    
    # Draw border on all four edges
    pygame.draw.rect(
        border_surface,
        color_with_alpha,
        (0, 0, width, height),
        BEAT_MARKER_WIDTH
    )
    
    self.screen.blit(border_surface, (0, 0))
```

### 4. GameState (Modified)

Update `get_beat_multiplier` to use BeatGrid.

```python
def get_beat_multiplier(self, query_time: float = None) -> float:
    """
    Calculate thrust multiplier based on proximity to nearest beat.
    
    Uses BeatGrid for accurate timing against the visual beat markers.
    """
    time_to_check = query_time if query_time is not None else self.current_time
    
    if not self.beat_grid or not self.beat_grid.beat_times:
        return 0.0
    
    # Get offset to nearest beat
    offset = self.beat_grid.get_nearest_beat_offset(time_to_check)
    abs_offset = abs(offset)
    
    # Within beat window - full thrust
    if abs_offset <= self.config.beat_window:
        return 1.0
    
    # Within drift window after beat - linear scaling
    if abs_offset <= self.config.beat_window + self.config.beat_drift_window:
        drift_position = abs_offset - self.config.beat_window
        drift_ratio = drift_position / self.config.beat_drift_window
        return max(0.0, 1.0 - drift_ratio)
    
    return 0.0
```

### 5. DeveloperMode (Modified)

Add scrollable slider panel and new parameters.

```python
# New slider definitions
BEAT_GRID_SLIDERS = [
    ('beat_marker_opacity', 'Beat Opacity', 0.1, 1.0, 0.4),
]

# Add scroll state
self.slider_scroll_offset = 0
self.max_visible_sliders = 10  # Adjust based on screen height

def handle_slider_input(self, mouse_pos, mouse_pressed, scroll_delta=0):
    """Handle slider input including scroll."""
    # Check if mouse is over slider panel
    if self._is_over_slider_panel(mouse_pos):
        # Handle scroll
        if scroll_delta != 0:
            self.slider_scroll_offset = max(0, min(
                self.slider_scroll_offset - scroll_delta,
                max(0, len(self.sliders) - self.max_visible_sliders)
            ))
    
    # Existing slider drag logic with scroll offset applied
    # ...

def render_sliders(self, screen):
    """Render sliders with scroll support."""
    # Set up clipping rect for slider panel
    panel_rect = pygame.Rect(
        self.panel_x, self.panel_y,
        self.panel_width, self.panel_height
    )
    screen.set_clip(panel_rect)
    
    # Render visible sliders with scroll offset
    visible_start = self.slider_scroll_offset
    visible_end = min(visible_start + self.max_visible_sliders, len(self.sliders))
    
    for i, slider in enumerate(self.sliders[visible_start:visible_end]):
        y_pos = self.panel_y + (i * self.slider_height)
        self._render_slider(screen, slider, y_pos)
    
    # Clear clipping
    screen.set_clip(None)
    
    # Render scroll indicators if needed
    if self.slider_scroll_offset > 0:
        self._render_scroll_indicator(screen, 'up')
    if visible_end < len(self.sliders):
        self._render_scroll_indicator(screen, 'down')
```

## Data Models

### Updated GameConfig

```python
@dataclass
class GameConfig:
    # ... existing fields ...
    
    # Beat grid visualization
    beat_marker_opacity: float = 0.4  # Opacity for beat markers (0.0-1.0)
    beat_grid_color: tuple = (66, 90, 245)  # #425af5
```

### BeatData (Updated)

```python
@dataclass
class BeatData:
    """Container for beat detection data."""
    beat_times: List[float]  # Beat timings in seconds
    bpm: float = 120.0       # Detected BPM (new field)
    beat_window: float = 0.1  # ±100ms window for "on beat" detection
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Beat position calculation consistency

*For any* beat time and playhead speed, the beat marker X position should equal `beat_time × playhead_speed`, and converting back should yield the original beat time.

**Validates: Requirements 1.1, 1.4, 2.3**

### Property 2: Nearest beat offset calculation

*For any* song time and non-empty beat grid, the nearest beat offset should be the minimum absolute difference between song time and any beat time in the grid.

**Validates: Requirements 3.1**

### Property 3: Beat multiplier timing consistency

*For any* song time, beat grid, beat_window, and beat_drift_window, the beat multiplier should:
- Return 1.0 if the nearest beat offset is within beat_window
- Return a value linearly interpolated from 1.0 to 0.0 if within beat_drift_window
- Return 0.0 otherwise

**Validates: Requirements 3.3, 3.4, 3.5**

### Property 4: Visible beat filtering

*For any* camera position and viewport width, the visible beat positions should only include beats where `0 <= (beat_x - camera_x) <= viewport_width` (with small margin).

**Validates: Requirements 1.3, 1.4**

### Property 5: Librosa beat detection returns valid structure

*For any* valid audio samples and sample rate, the beat detection should return a tuple of (list of floats, float) representing beat times and BPM.

**Validates: Requirements 2.2**

## Error Handling

### Beat Detection Failures
- **librosa import fails**: Fall back to onset-based detection (existing code)
- **beat_track returns empty**: Generate default 120 BPM grid
- **Invalid audio format**: Return empty beat grid, log warning

### Rendering Edge Cases
- **No beats in viewport**: Skip beat marker rendering (no error)
- **Very dense beats**: Render all visible (may overlap, acceptable)
- **Zero opacity**: Skip rendering entirely for performance

### Scroll Edge Cases
- **Scroll beyond bounds**: Clamp to valid range
- **No sliders to scroll**: Disable scroll functionality

## Testing Strategy

### Unit Testing

1. **BeatGrid.get_beat_x_positions()**
   - Test conversion from time to position
   - Test empty beat list
   - Test single beat

2. **BeatGrid.get_nearest_beat_offset()**
   - Test exact beat time (offset = 0)
   - Test midpoint between beats
   - Test before first beat
   - Test after last beat

3. **AudioProcessor.detect_beats_librosa()**
   - Test with valid audio (integration)
   - Test fallback on failure

4. **Renderer.render_beat_grid()**
   - Test visible beat filtering
   - Test color/opacity application

### Property-Based Testing

We will use **Hypothesis** for property-based testing. Each property test will run a minimum of 100 iterations.

**Property Test 1: Beat Position Round-Trip**
```python
@given(
    beat_time=st.floats(min_value=0, max_value=300),
    playhead_speed=st.floats(min_value=50, max_value=500)
)
def test_beat_position_roundtrip(beat_time, playhead_speed):
    """
    Feature: beat-grid-visualization, Property 1: Beat position calculation consistency
    Validates: Requirements 1.1, 1.4, 2.3
    """
    beat_x = beat_time * playhead_speed
    recovered_time = beat_x / playhead_speed
    assert abs(recovered_time - beat_time) < 0.0001
```

**Property Test 2: Nearest Beat Offset**
```python
@given(
    beat_times=st.lists(st.floats(min_value=0, max_value=100), min_size=1, max_size=50),
    song_time=st.floats(min_value=0, max_value=100)
)
def test_nearest_beat_offset(beat_times, song_time):
    """
    Feature: beat-grid-visualization, Property 2: Nearest beat offset calculation
    Validates: Requirements 3.1
    """
    beat_times = sorted(set(beat_times))  # Remove duplicates, sort
    beat_grid = BeatGrid(beat_times=beat_times, bpm=120.0, playhead_speed=150.0)
    
    offset = beat_grid.get_nearest_beat_offset(song_time)
    
    # Verify it's the minimum
    expected_min = min(abs(song_time - bt) for bt in beat_times)
    assert abs(abs(offset) - expected_min) < 0.0001
```

**Property Test 3: Visible Beat Filtering**
```python
@given(
    beat_times=st.lists(st.floats(min_value=0, max_value=1000), min_size=0, max_size=100),
    camera_x=st.floats(min_value=0, max_value=500),
    viewport_width=st.integers(min_value=100, max_value=2000)
)
def test_visible_beat_filtering(beat_times, camera_x, viewport_width):
    """
    Feature: beat-grid-visualization, Property 4: Visible beat filtering
    Validates: Requirements 1.3, 1.4
    """
    playhead_speed = 150.0
    beat_grid = BeatGrid(beat_times=beat_times, bpm=120.0, playhead_speed=playhead_speed)
    
    visible = beat_grid.get_visible_beat_positions(camera_x, viewport_width)
    
    # All visible positions should be within viewport (with margin)
    margin = 10
    for screen_x in visible:
        assert -margin <= screen_x <= viewport_width + margin
```

