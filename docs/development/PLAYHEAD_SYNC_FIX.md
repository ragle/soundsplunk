# Playhead Synchronization and Pacing Fix

## Problems Identified

1. **Playhead outpacing player**: The playhead was moving too fast relative to player capabilities
2. **Playhead not aligned with waveform**: Playhead position wasn't properly synced with audio playback
3. **Camera/zoom issues**: Camera positioning didn't keep both player and playhead visible

## Root Cause

The cave width was being calculated arbitrarily (duration * 200 px/s), which created inconsistent playhead speeds that didn't match the player's physics capabilities. The player could only move at max_speed_multiplier (1.065x) of the playhead speed, but the physics weren't tuned for the actual playhead speed being used.

## Solution Implemented

### 1. Target Playhead Speed Approach

**Changed**: `src/audio_processor.py`
- Added `target_playhead_speed` parameter to `extract_waveform()` and `process_audio_file()`
- When specified, the cave width is automatically calculated as: `cave_width = target_playhead_speed * audio_duration`
- This ensures consistent, playable pacing regardless of song length

**Changed**: `main.py`
- Set `target_playhead_speed = 150.0` pixels/second (tuned for playability)
- Removed manual cave_width calculation
- Audio processor now handles cave width calculation automatically

### 2. Improved Camera Positioning

**Changed**: `src/game_state.py` - GameConfig
- Added `camera_player_offset: float = 400.0` - keeps player this many pixels from left edge
- Increased `player_start_offset` from 100 to 200 pixels
- Updated `max_speed_multiplier` to 1.065 (6.5% faster than playhead)

**Changed**: `src/game_state.py` - _update_camera()
- Camera now positions player at a fixed offset from left edge (400px by default)
- This gives player visibility ahead while keeping playhead visible behind
- Formula: `camera_x = player_x - camera_player_offset`

**Changed**: `src/game_loop.py`
- Simplified camera update to use `game_state.get_camera_x()`
- Removed redundant camera calculation

### 3. Developer Mode Enhancements

**Changed**: `src/developer_mode.py`
- Added two new sliders:
  - `camera_player_offset` (100-800px) - adjust camera positioning
  - `player_start_offset` (50-500px) - adjust starting distance from playhead
- Updated default values to match game_config.json
- These can be tuned in real-time during gameplay

**Changed**: `src/game_loop.py` - _apply_developer_mode_parameters()
- Now applies camera_player_offset and player_start_offset from sliders
- Allows real-time tuning of camera and starting position

**Changed**: `game_config.json`
- Added camera_player_offset and player_start_offset
- Updated deceleration to 0.85 (was 1.0)

## How It Works Now

1. **Audio Loading**: When a song is loaded, the target playhead speed (150 px/s) determines cave width
2. **Playhead Movement**: Playhead moves at exactly 150 px/s, synced with audio playback time
3. **Player Movement**: Player can move up to 1.065x playhead speed (159.75 px/s max horizontal)
4. **Camera Tracking**: Camera keeps player 400px from left edge, showing both player and playhead
5. **Starting Position**: Player starts 200px ahead of playhead, giving time to react

## Tuning Parameters

If the game still feels too fast/slow, adjust these values:

### In main.py:
```python
target_playhead_speed = 150.0  # Lower = slower, easier; Higher = faster, harder
```

### In game_config.json or Developer Mode:
- `max_speed_multiplier`: How much faster than playhead the player can move (1.065 = 6.5% faster)
- `camera_player_offset`: How far from left edge to position player (400px default)
- `player_start_offset`: Starting distance ahead of playhead (200px default)
- `thrust_force`: How quickly player accelerates (1875.0 default)
- `gravity`: Downward pull (310.0 default)

## Testing Recommendations

1. Run with `--dev` flag to access real-time sliders
2. Test with songs of different lengths (short vs long)
3. Verify playhead stays visible behind player
4. Verify player can maintain pace with playhead using thrust
5. Adjust camera_player_offset if playhead gets too close or too far

## Next Steps

If further tuning is needed:
1. Adjust `target_playhead_speed` in main.py (try 120-180 range)
2. Use developer mode sliders to find optimal physics values
3. Save config when you find good values (auto-saves on exit in dev mode)
