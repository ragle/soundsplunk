# Game Tuning Guide

## Quick Start

Run the game in developer mode to access real-time tuning:
```bash
python main.py --dev
```

This enables:
- 7 parameter sliders on the right side of screen
- Real-time physics adjustments
- No death/game over (for testing)
- Auto-save config on exit

## Common Issues & Solutions

### Issue: Playhead is too fast / Player can't keep up

**Solutions:**
1. **Lower target playhead speed** in `main.py`:
   ```python
   target_playhead_speed = 120.0  # Down from 150.0
   ```

2. **Increase max speed multiplier** (dev mode slider):
   - Try 1.1 or 1.15 (10-15% faster than playhead)

3. **Increase thrust force** (dev mode slider):
   - Try 2000-2500 for more powerful jetpack

4. **Decrease gravity** (dev mode slider):
   - Try 200-250 for floatier controls

### Issue: Playhead is too slow / Game is boring

**Solutions:**
1. **Increase target playhead speed** in `main.py`:
   ```python
   target_playhead_speed = 180.0  # Up from 150.0
   ```

2. **Decrease max speed multiplier** (dev mode slider):
   - Try 1.03-1.04 for tighter margins

3. **Decrease thrust force** (dev mode slider):
   - Try 1500-1700 for more challenge

4. **Increase gravity** (dev mode slider):
   - Try 400-500 for snappier controls

### Issue: Can't see playhead behind player

**Solutions:**
1. **Decrease camera offset** (dev mode slider):
   - Try 300-350 to move player closer to left edge
   - This shows more behind the player

2. **Increase start offset** (dev mode slider):
   - Try 250-300 to start further ahead

### Issue: Player starts too close to playhead

**Solutions:**
1. **Increase start offset** (dev mode slider):
   - Try 250-350 for more breathing room

### Issue: Controls feel too floaty

**Solutions:**
1. **Increase gravity** (dev mode slider):
   - Try 400-600 for faster falling

2. **Increase deceleration** (dev mode slider):
   - Try 0.9-0.95 for quicker stopping

### Issue: Controls feel too heavy

**Solutions:**
1. **Decrease gravity** (dev mode slider):
   - Try 200-250 for lighter feel

2. **Decrease deceleration** (dev mode slider):
   - Try 0.7-0.8 for more momentum

3. **Increase thrust force** (dev mode slider):
   - Try 2000-2500 for more responsive controls

## Parameter Reference

### Gravity (0-2000)
- **What it does**: Constant downward acceleration
- **Default**: 310 px/s²
- **Lower**: Floatier, easier vertical control
- **Higher**: Snappier, more challenging

### Thrust Force (0-3000)
- **What it does**: Acceleration when pressing movement keys
- **Default**: 1875 px/s²
- **Lower**: Slower, more deliberate movement
- **Higher**: Faster, more responsive controls

### Deceleration (0-1)
- **What it does**: Horizontal velocity multiplier per frame
- **Default**: 0.85 (15% slowdown per frame)
- **Lower (0.7)**: More momentum, slides more
- **Higher (0.95)**: Less momentum, stops quickly

### Max Speed Multiplier (1.0-1.5)
- **What it does**: Player max speed as multiple of playhead speed
- **Default**: 1.065 (6.5% faster)
- **Lower (1.03)**: Tighter margins, more challenging
- **Higher (1.15)**: More room for error, easier

### Collision Damage (0-50)
- **What it does**: Life points lost per collision
- **Default**: 10 (10 hits = game over)
- **Lower (5)**: More forgiving
- **Higher (20)**: More punishing

### Camera Offset (100-800)
- **What it does**: Player distance from left screen edge
- **Default**: 400 px
- **Lower (300)**: See more behind, less ahead
- **Higher (600)**: See more ahead, less behind

### Start Offset (50-500)
- **What it does**: Starting distance ahead of playhead
- **Default**: 200 px
- **Lower (100)**: Start closer, more immediate pressure
- **Higher (300)**: Start further, more time to react

## Saving Your Settings

### In Developer Mode:
- Settings auto-save to `game_config.json` when you exit
- Just close the game window or press ESC

### Manual Edit:
Edit `game_config.json`:
```json
{
  "gravity": 310.0,
  "thrust_force": 1875.0,
  "deceleration": 0.85,
  "max_speed_multiplier": 1.065,
  "collision_damage": 10.0,
  "camera_player_offset": 400.0,
  "player_start_offset": 200.0
}
```

### Changing Playhead Speed:
Edit `main.py` line ~108:
```python
target_playhead_speed = 150.0  # Change this value
```

## Recommended Presets

### Casual (Easy, Relaxed)
```json
{
  "gravity": 250.0,
  "thrust_force": 2000.0,
  "deceleration": 0.85,
  "max_speed_multiplier": 1.1,
  "collision_damage": 5.0,
  "camera_player_offset": 400.0,
  "player_start_offset": 250.0
}
```
In main.py: `target_playhead_speed = 120.0`

### Normal (Balanced)
```json
{
  "gravity": 310.0,
  "thrust_force": 1875.0,
  "deceleration": 0.85,
  "max_speed_multiplier": 1.065,
  "collision_damage": 10.0,
  "camera_player_offset": 400.0,
  "player_start_offset": 200.0
}
```
In main.py: `target_playhead_speed = 150.0`

### Hardcore (Challenging)
```json
{
  "gravity": 400.0,
  "thrust_force": 1500.0,
  "deceleration": 0.9,
  "max_speed_multiplier": 1.04,
  "collision_damage": 20.0,
  "camera_player_offset": 350.0,
  "player_start_offset": 150.0
}
```
In main.py: `target_playhead_speed = 180.0`

## Testing Workflow

1. **Start in dev mode**: `python main.py --dev`
2. **Select a short test song** (30-60 seconds)
3. **Adjust sliders in real-time** while playing
4. **Note what feels good** - write down values
5. **Exit game** - settings auto-save
6. **Test with different songs** to verify consistency
7. **Share your config** with others!

## Tips

- **Test with multiple songs**: Different lengths and tempos
- **Start conservative**: Small adjustments (±10-20%)
- **One parameter at a time**: Easier to understand impact
- **Write down changes**: Track what works
- **Use dev mode liberally**: No penalty for experimentation
