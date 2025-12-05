# Design Document - Gameplay Improvements

## Overview

This design addresses critical gameplay issues in Soundsplunk by implementing three interconnected systems: graduated thrust scaling based on beat timing, proximity-based thrust boosting near cave walls, and a fixed forward momentum constraint. The changes primarily affect the Player, GameState, and DeveloperMode modules, with minimal impact on other systems.

The core insight is that the current binary on-beat/off-beat thrust system is too punishing. By introducing a drift window with linear scaling, players get rewarded for good timing while still having some control when slightly off-beat. The proximity boost provides a safety net near walls, and the fixed forward constraint ensures players can't trivialize the game by racing ahead.

## Architecture

### Modified Components

```
┌─────────────────────────────────────────────────────────────┐
│                      GameLoop                                │
│  - Passes timing info to Player                             │
│  - Passes proximity info to Player                          │
└─────────────────────┬───────────────────────────────────────┘
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│     Player      │     │   GameState     │
│ - Graduated     │     │ - Beat timing   │
│   thrust calc   │     │   calculation   │
│ - Proximity     │     │ - get_beat_     │
│   boost logic   │     │   multiplier()  │
│ - Fixed forward │     │                 │
│   constraint    │     │                 │
└─────────────────┘     └─────────────────┘
          │
          ▼
┌─────────────────┐
│  DeveloperMode  │
│ - New sliders   │
│ - Config save   │
└─────────────────┘
```

### Data Flow

1. GameLoop queries GameState for beat timing multiplier
2. GameLoop queries cave geometry for ceiling/floor distances
3. GameLoop passes multiplier and proximity info to Player.apply_thrust()
4. Player calculates final thrust using graduated scaling and proximity boost
5. Player.update() enforces forward momentum constraint

## Components and Interfaces

### 1. GameState (Modified)

**New Method:**
- `get_beat_multiplier(query_time: float = None) -> float`: Returns thrust multiplier based on beat timing

**Implementation:**
```python
def get_beat_multiplier(self, query_time: float = None) -> float:
    """
    Calculate thrust multiplier based on proximity to nearest beat.
    
    Returns:
        1.0 if within beat_window of a beat
        Linear scale from 1.0 to 0.0 if within beat_drift_window after beat_window
        0.0 if outside both windows
    """
    time_to_check = query_time if query_time is not None else self.current_time
    
    for beat_time in self.beat_times:
        time_since_beat = time_to_check - beat_time
        
        # Only consider beats that have passed (or are very close)
        if time_since_beat < -self.config.beat_window:
            continue
        
        # Within beat window - full thrust
        if abs(time_since_beat) <= self.config.beat_window:
            return 1.0
        
        # Within drift window after beat - linear scaling
        if 0 < time_since_beat <= self.config.beat_window + self.config.beat_drift_window:
            drift_position = time_since_beat - self.config.beat_window
            drift_ratio = drift_position / self.config.beat_drift_window
            return max(0.0, 1.0 - drift_ratio)
    
    return 0.0
```

**New Config Parameters:**
- `beat_window: float = 0.1` (100ms, existing parameter renamed)
- `beat_drift_window: float = 0.2` (200ms default for the linear scaling zone)

### 2. Player (Modified)

**Modified Method: apply_thrust()**

```python
def apply_thrust(self, direction: str, beat_multiplier: float = 1.0, 
                 proximity_boost: float = 1.0, dt: float = 0.016) -> None:
    """
    Apply thrust in the specified direction with graduated scaling.
    
    Args:
        direction: One of 'up', 'down', 'left', 'right'
        beat_multiplier: Thrust multiplier from beat timing (0.0 to 1.0)
        proximity_boost: Additional multiplier when near walls (>= 1.0)
        dt: Time delta in seconds
    """
    base_acceleration = self.thrust_force * dt
    
    if direction == 'up':
        # Vertical thrust uses beat multiplier
        # Proximity boost applies when near floor (boosting upward)
        effective_multiplier = beat_multiplier * proximity_boost
        self.velocity[1] -= base_acceleration * effective_multiplier
    elif direction == 'down':
        # Proximity boost applies when near ceiling (boosting downward)
        effective_multiplier = beat_multiplier * proximity_boost
        self.velocity[1] += base_acceleration * effective_multiplier
    elif direction == 'left':
        # Horizontal thrust always works at full power
        self.velocity[0] -= base_acceleration
    elif direction == 'right':
        # Horizontal thrust always works at full power
        self.velocity[0] += base_acceleration
```

**Modified Method: constrain_forward_momentum()**

The current implementation has a bug where the constraint doesn't properly prevent the player from getting ahead. The fix ensures the constraint is applied correctly:

```python
def constrain_forward_momentum(self, playhead_x: float, camera_x: float, 
                               screen_width: int, playhead_speed: float,
                               lead_distance_cap: float = 0.33) -> None:
    """
    Constrain forward momentum when player exceeds lead distance cap.
    
    Args:
        playhead_x: World X position of the playhead
        camera_x: World X position of the camera
        screen_width: Width of the screen in pixels
        playhead_speed: Speed of the playhead in pixels/second
        lead_distance_cap: Maximum distance ahead as fraction of screen width (0.0-1.0)
    """
    # Calculate player's screen position
    player_screen_x = self.position[0] - camera_x
    playhead_screen_x = playhead_x - camera_x
    
    # Calculate distance ahead in screen space
    distance_ahead = player_screen_x - playhead_screen_x
    
    # Calculate threshold in pixels
    threshold = screen_width * lead_distance_cap
    
    # If player exceeds threshold, hard-cap velocity to playhead speed
    if distance_ahead >= threshold:
        # Cap to playhead speed (not max_horizontal_speed)
        if self.velocity[0] > playhead_speed:
            self.velocity[0] = playhead_speed
        
        # Also prevent position from exceeding threshold
        max_x = playhead_x + threshold + camera_x - player_screen_x + self.position[0]
        if self.position[0] > playhead_x + threshold:
            self.position[0] = playhead_x + threshold
```

**New Config Parameters:**
- `proximity_boost_zone: float = 50.0` (pixels from wall)
- `proximity_boost_multiplier: float = 1.5` (50% extra thrust near walls)
- `lead_distance_cap: float = 0.33` (33% of screen width, existing but now configurable)

### 3. GameLoop (Modified)

**Modified: update() method**

```python
def update(self, dt: float) -> None:
    # ... existing code ...
    
    # Get beat multiplier for graduated thrust
    beat_multiplier = self.game_state.get_beat_multiplier()
    
    # Calculate proximity boost based on distance to ceiling/floor
    player_y = self.player.position[1]
    player_x = self.player.position[0]
    ceiling_y = self.cave.get_ceiling_y(player_x)
    floor_y = self.cave.get_floor_y(player_x)
    
    proximity_boost_up = 1.0  # Boost for upward thrust (when near floor)
    proximity_boost_down = 1.0  # Boost for downward thrust (when near ceiling)
    
    distance_to_floor = floor_y - (player_y + self.player.hitbox.height / 2)
    distance_to_ceiling = (player_y - self.player.hitbox.height / 2) - ceiling_y
    
    if distance_to_floor <= self.config.proximity_boost_zone:
        proximity_boost_up = self.config.proximity_boost_multiplier
    if distance_to_ceiling <= self.config.proximity_boost_zone:
        proximity_boost_down = self.config.proximity_boost_multiplier
    
    # Apply thrust with graduated scaling
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        self.player.apply_thrust('up', beat_multiplier, proximity_boost_up, dt)
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        self.player.apply_thrust('down', beat_multiplier, proximity_boost_down, dt)
    # ... horizontal thrust unchanged ...
```

### 4. DeveloperMode (Modified)

**New Sliders (4 additional):**

| Parameter | Display Name | Min | Max | Default | Unit |
|-----------|--------------|-----|-----|---------|------|
| beat_window | Beat Window | 0.05 | 0.3 | 0.1 | seconds |
| beat_drift_window | Beat Drift | 0.1 | 0.5 | 0.2 | seconds |
| proximity_boost_zone | Proximity Zone | 20 | 150 | 50 | pixels |
| proximity_boost_multiplier | Proximity Boost | 1.0 | 3.0 | 1.5 | multiplier |

**Updated Slider List (11 total):**
1. gravity (existing)
2. thrust_force (existing)
3. deceleration (existing)
4. max_speed_multiplier (existing)
5. collision_damage (existing)
6. camera_player_offset (existing)
7. player_start_offset (existing)
8. beat_window (new)
9. beat_drift_window (new)
10. proximity_boost_zone (new)
11. proximity_boost_multiplier (new)

## Data Models

### Updated GameConfig

```python
@dataclass
class GameConfig:
    # ... existing fields ...
    
    # Beat timing parameters
    beat_window: float = 0.1  # ±100ms window for full thrust
    beat_drift_window: float = 0.2  # 200ms linear scaling zone after beat_window
    
    # Proximity boost parameters
    proximity_boost_zone: float = 50.0  # pixels from wall to trigger boost
    proximity_boost_multiplier: float = 1.5  # thrust multiplier in boost zone
    
    # Forward momentum (existing, now exposed)
    lead_distance_cap: float = 0.33  # max distance ahead as screen fraction
```

### Updated game_config.json

```json
{
  "gravity": 310.0,
  "thrust_force": 1875.0,
  "deceleration": 0.85,
  "max_speed_multiplier": 1.065,
  "collision_damage": 10.0,
  "camera_player_offset": 400.0,
  "player_start_offset": 200.0,
  "beat_window": 0.1,
  "beat_drift_window": 0.2,
  "proximity_boost_zone": 50.0,
  "proximity_boost_multiplier": 1.5
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*



### Property 1: Beat multiplier calculation correctness

*For any* beat time and query time, the beat multiplier function should return:
- 1.0 if query time is within beat_window of the beat
- A value linearly interpolated from 1.0 to 0.0 if query time is within beat_drift_window after beat_window
- 0.0 if query time is outside both windows

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Proximity boost application

*For any* player position and cave geometry, the proximity boost should:
- Return proximity_boost_multiplier for upward thrust when player is within proximity_boost_zone of the floor
- Return proximity_boost_multiplier for downward thrust when player is within proximity_boost_zone of the ceiling
- Return 1.0 (no boost) when player is outside the proximity_boost_zone of both surfaces

**Validates: Requirements 2.1, 2.2**

### Property 3: Forward momentum constraint enforcement

*For any* player position relative to playhead:
- When player screen position exceeds lead_distance_cap ahead of playhead, horizontal velocity should be capped to playhead_speed
- When player screen position is within lead_distance_cap, horizontal velocity should be unconstrained (up to max_speed_multiplier × playhead_speed)

**Validates: Requirements 3.1, 3.2**

### Property 4: Configuration persistence round-trip

*For any* set of configuration parameter values, saving the config and then loading it should produce identical parameter values.

**Validates: Requirements 4.2, 4.3**

## Error Handling

### Beat Timing Edge Cases
- **No beats detected**: If beat_times is empty, get_beat_multiplier() returns 0.0 (no vertical thrust possible)
- **Query time before first beat**: Returns 0.0 until first beat window is reached
- **Query time after last beat**: Returns 0.0 after last beat's drift window expires

### Proximity Calculation Edge Cases
- **Player outside cave bounds**: Clamp player position to valid cave range before calculating distances
- **Very narrow cave sections**: Proximity boost may apply to both directions simultaneously (acceptable behavior)

### Configuration Edge Cases
- **Missing config keys**: Use default values for any missing parameters
- **Invalid config values**: Clamp to valid ranges (e.g., beat_window must be positive)

## Testing Strategy

### Unit Testing

Unit tests will verify individual component behavior:

1. **GameState.get_beat_multiplier()**
   - Test returns 1.0 at exact beat time
   - Test returns 1.0 at beat_window boundary
   - Test returns 0.5 at midpoint of drift window
   - Test returns 0.0 outside both windows
   - Test with empty beat_times list

2. **Player.apply_thrust() with multipliers**
   - Test vertical thrust scales with beat_multiplier
   - Test vertical thrust scales with proximity_boost
   - Test horizontal thrust ignores both multipliers
   - Test combined multiplier effect

3. **Player.constrain_forward_momentum()**
   - Test velocity capped when beyond threshold
   - Test velocity unconstrained when within threshold
   - Test position clamping at threshold

4. **DeveloperMode slider integration**
   - Test new sliders appear in slider list
   - Test slider values update config
   - Test config saves include new parameters

### Property-Based Testing

We will use **Hypothesis** for property-based testing. Each property test will run a minimum of 100 iterations.

**Property Test 1: Beat Multiplier Calculation**
```python
@given(
    beat_time=st.floats(min_value=0, max_value=100),
    beat_window=st.floats(min_value=0.01, max_value=0.5),
    beat_drift_window=st.floats(min_value=0.01, max_value=1.0),
    query_offset=st.floats(min_value=-1, max_value=2)
)
def test_beat_multiplier_calculation(beat_time, beat_window, beat_drift_window, query_offset):
    """
    Feature: gameplay-improvements, Property 1: Beat multiplier calculation correctness
    Validates: Requirements 1.1, 1.2, 1.3
    """
    query_time = beat_time + query_offset
    multiplier = get_beat_multiplier(query_time, [beat_time], beat_window, beat_drift_window)
    
    if abs(query_offset) <= beat_window:
        assert multiplier == 1.0
    elif 0 < query_offset <= beat_window + beat_drift_window:
        drift_position = query_offset - beat_window
        expected = 1.0 - (drift_position / beat_drift_window)
        assert abs(multiplier - expected) < 0.001
    else:
        assert multiplier == 0.0
```

**Property Test 2: Proximity Boost Application**
```python
@given(
    player_y=st.floats(min_value=100, max_value=620),
    ceiling_y=st.floats(min_value=50, max_value=200),
    floor_y=st.floats(min_value=520, max_value=670),
    proximity_zone=st.floats(min_value=10, max_value=100),
    boost_multiplier=st.floats(min_value=1.0, max_value=3.0)
)
def test_proximity_boost_application(player_y, ceiling_y, floor_y, proximity_zone, boost_multiplier):
    """
    Feature: gameplay-improvements, Property 2: Proximity boost application
    Validates: Requirements 2.1, 2.2
    """
    assume(ceiling_y < floor_y)  # Valid cave geometry
    assume(ceiling_y < player_y < floor_y)  # Player inside cave
    
    distance_to_ceiling = player_y - ceiling_y
    distance_to_floor = floor_y - player_y
    
    up_boost = calculate_proximity_boost('up', distance_to_floor, proximity_zone, boost_multiplier)
    down_boost = calculate_proximity_boost('down', distance_to_ceiling, proximity_zone, boost_multiplier)
    
    if distance_to_floor <= proximity_zone:
        assert up_boost == boost_multiplier
    else:
        assert up_boost == 1.0
    
    if distance_to_ceiling <= proximity_zone:
        assert down_boost == boost_multiplier
    else:
        assert down_boost == 1.0
```

**Property Test 3: Forward Momentum Constraint**
```python
@given(
    player_x=st.floats(min_value=0, max_value=2000),
    playhead_x=st.floats(min_value=0, max_value=1500),
    camera_x=st.floats(min_value=0, max_value=1000),
    player_velocity=st.floats(min_value=0, max_value=500),
    playhead_speed=st.floats(min_value=50, max_value=200),
    lead_cap=st.floats(min_value=0.1, max_value=0.5)
)
def test_forward_momentum_constraint(player_x, playhead_x, camera_x, player_velocity, playhead_speed, lead_cap):
    """
    Feature: gameplay-improvements, Property 3: Forward momentum constraint enforcement
    Validates: Requirements 3.1, 3.2
    """
    screen_width = 1280
    player_screen_x = player_x - camera_x
    playhead_screen_x = playhead_x - camera_x
    distance_ahead = player_screen_x - playhead_screen_x
    threshold = screen_width * lead_cap
    
    constrained_velocity = apply_forward_constraint(
        player_velocity, distance_ahead, threshold, playhead_speed
    )
    
    if distance_ahead >= threshold:
        assert constrained_velocity <= playhead_speed
    else:
        assert constrained_velocity == player_velocity  # Unconstrained
```

**Property Test 4: Config Persistence Round-Trip**
```python
@given(
    beat_window=st.floats(min_value=0.05, max_value=0.3),
    beat_drift_window=st.floats(min_value=0.1, max_value=0.5),
    proximity_boost_zone=st.floats(min_value=20, max_value=150),
    proximity_boost_multiplier=st.floats(min_value=1.0, max_value=3.0)
)
def test_config_persistence_roundtrip(beat_window, beat_drift_window, proximity_boost_zone, proximity_boost_multiplier):
    """
    Feature: gameplay-improvements, Property 4: Configuration persistence round-trip
    Validates: Requirements 4.2, 4.3
    """
    config = {
        'beat_window': beat_window,
        'beat_drift_window': beat_drift_window,
        'proximity_boost_zone': proximity_boost_zone,
        'proximity_boost_multiplier': proximity_boost_multiplier
    }
    
    # Save config
    save_config(config, 'test_config.json')
    
    # Load config
    loaded_config = load_config('test_config.json')
    
    # Verify round-trip
    assert abs(loaded_config['beat_window'] - beat_window) < 0.0001
    assert abs(loaded_config['beat_drift_window'] - beat_drift_window) < 0.0001
    assert abs(loaded_config['proximity_boost_zone'] - proximity_boost_zone) < 0.0001
    assert abs(loaded_config['proximity_boost_multiplier'] - proximity_boost_multiplier) < 0.0001
```
