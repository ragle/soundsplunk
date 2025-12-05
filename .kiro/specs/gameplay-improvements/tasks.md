# Implementation Plan - Gameplay Improvements

## Legend
- `[x]` - Completed
- `[ ]` - Not started
- `[-]` - In progress

---

- [x] 1. Add new configuration parameters to GameConfig and game_config.json
  - [x] 1.1 Add beat_window, beat_drift_window, proximity_boost_zone, proximity_boost_multiplier to GameConfig dataclass in src/game_state.py
    - Add default values: beat_window=0.1, beat_drift_window=0.2, proximity_boost_zone=50.0, proximity_boost_multiplier=1.5
    - _Requirements: 1.4, 1.5, 2.3, 2.4_
  - [x] 1.2 Update game_config.json with new parameters
    - Add the four new keys with default values
    - _Requirements: 4.2, 4.3_

- [x] 2. Implement graduated beat multiplier in GameState
  - [x] 2.1 Add get_beat_multiplier() method to GameState class
    - Return 1.0 if within beat_window of any beat
    - Return linear interpolation (1.0 to 0.0) if within beat_drift_window after beat_window
    - Return 0.0 if outside both windows
    - _Requirements: 1.1, 1.2, 1.3_
  - [ ]* 2.2 Write property test for beat multiplier calculation
    - **Property 1: Beat multiplier calculation correctness**
    - **Validates: Requirements 1.1, 1.2, 1.3**
  - [x] 2.3 Write unit tests for get_beat_multiplier()
    - Test exact beat time returns 1.0
    - Test beat_window boundary returns 1.0
    - Test midpoint of drift window returns ~0.5
    - Test outside both windows returns 0.0
    - Test empty beat_times returns 0.0
    - _Requirements: 1.1, 1.2, 1.3_

- [x] 3. Checkpoint - Ensure beat multiplier tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 4. Modify Player.apply_thrust() for graduated thrust and proximity boost
  - [x] 4.1 Update apply_thrust() signature to accept beat_multiplier and proximity_boost parameters
    - Change on_beat: bool to beat_multiplier: float (default 1.0)
    - Add proximity_boost: float parameter (default 1.0)
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2_
  - [x] 4.2 Implement graduated vertical thrust calculation
    - Multiply base acceleration by beat_multiplier for vertical directions
    - Multiply by proximity_boost for appropriate direction (up when near floor, down when near ceiling)
    - Keep horizontal thrust unchanged (always full power)
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2_
  - [ ]* 4.3 Write property test for proximity boost application
    - **Property 2: Proximity boost application**
    - **Validates: Requirements 2.1, 2.2**
  - [x] 4.4 Write unit tests for modified apply_thrust()
    - Test vertical thrust scales with beat_multiplier
    - Test vertical thrust scales with proximity_boost
    - Test combined multiplier effect
    - Test horizontal thrust ignores multipliers
    - _Requirements: 1.1, 2.1, 2.2_

- [x] 5. Fix forward momentum constraint in Player
  - [x] 5.1 Update constrain_forward_momentum() to properly enforce lead distance cap
    - Hard-cap velocity to playhead_speed when beyond threshold
    - Clamp position to not exceed threshold
    - Accept lead_distance_cap as parameter (default 0.33)
    - _Requirements: 3.1, 3.2_
  - [ ]* 5.2 Write property test for forward momentum constraint
    - **Property 3: Forward momentum constraint enforcement**
    - **Validates: Requirements 3.1, 3.2**
  - [x] 5.3 Write unit tests for constrain_forward_momentum()
    - Test velocity capped when beyond threshold
    - Test velocity unconstrained when within threshold
    - Test position clamping at threshold boundary
    - _Requirements: 3.1, 3.2_

- [x] 6. Checkpoint - Ensure player physics tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 7. Update GameLoop to calculate and pass multipliers
  - [x] 7.1 Add proximity boost calculation to GameLoop.update()
    - Calculate distance from player hitbox to ceiling and floor
    - Determine proximity_boost_up (when near floor) and proximity_boost_down (when near ceiling)
    - Use proximity_boost_zone and proximity_boost_multiplier from config
    - _Requirements: 2.1, 2.2_
  - [x] 7.2 Update thrust input handling to use beat_multiplier
    - Call game_state.get_beat_multiplier() instead of is_on_beat()
    - Pass beat_multiplier to player.apply_thrust() for vertical directions
    - Pass appropriate proximity_boost for each direction
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2_
  - [x] 7.3 Pass lead_distance_cap to player.update() for forward constraint
    - Get lead_distance_cap from config
    - Pass to constrain_forward_momentum() call
    - _Requirements: 3.1, 3.2_

- [x] 8. Add new sliders to DeveloperMode
  - [x] 8.1 Add beat_window slider (range: 0.05-0.3, default: 0.1)
    - Display as "Beat Window" with value in seconds
    - _Requirements: 1.4, 4.1_
  - [x] 8.2 Add beat_drift_window slider (range: 0.1-0.5, default: 0.2)
    - Display as "Beat Drift" with value in seconds
    - _Requirements: 1.5, 4.1_
  - [x] 8.3 Add proximity_boost_zone slider (range: 20-150, default: 50)
    - Display as "Proximity Zone" with value in pixels
    - _Requirements: 2.3, 4.1_
  - [x] 8.4 Add proximity_boost_multiplier slider (range: 1.0-3.0, default: 1.5)
    - Display as "Proximity Boost" with value as multiplier
    - _Requirements: 2.4, 4.1_
  - [x] 8.5 Update save_config() and load_config() to include new parameters
    - Ensure all four new parameters are persisted
    - _Requirements: 4.2, 4.3_
  - [ ]* 8.6 Write property test for config persistence round-trip
    - **Property 4: Configuration persistence round-trip**
    - **Validates: Requirements 4.2, 4.3**

- [x] 9. Update GameLoop._apply_developer_mode_parameters() for new sliders
  - [x] 9.1 Apply beat_window and beat_drift_window to game_state.config
    - Read from developer_mode.get_parameters()
    - Update game_state.config values in real-time
    - _Requirements: 1.4, 1.5_
  - [x] 9.2 Apply proximity_boost_zone and proximity_boost_multiplier to config
    - Store in self.config for use in update() proximity calculations
    - _Requirements: 2.3, 2.4_

- [x] 10. Final Checkpoint - Full integration testing
  - Ensure all tests pass, ask the user if questions arise.
  - Test graduated thrust feels responsive in gameplay
  - Test proximity boost helps near walls
  - Test forward constraint prevents getting too far ahead
  - Test all new sliders work in developer mode
  - Test config saves and loads correctly with new parameters
