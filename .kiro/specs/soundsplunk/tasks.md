# Implementation Plan - Soundsplunk

## Legend
- `[x]` - Completed
- `[ ]` - Not started
- `[DEFERRED]` - Deferred to future phase with rationale

---

- [x] 1. Set up project structure and dependencies
  - Create directory structure: `src/`, `assets/`, `tests/`
  - Move `character-sprite.png` to `assets/` directory
  - Create `requirements.txt` with dependencies: pygame, numpy, scipy, hypothesis
  - Create main entry point `main.py`
  - _Requirements: All_

- [x] 2. Implement AudioProcessor for waveform, spectrum extraction, and beat detection
  - Create `src/audio_processor.py`
  - Implement `load_audio()` to read audio files using scipy or pygame.mixer
  - Implement `extract_waveform()` to downsample amplitude data
  - Implement `extract_spectrum()` to compute FFT and extract bass/mid/treble bands
  - Implement `detect_beats()` using librosa or onset detection algorithm
  - Normalize spectrum energy values to [0, 1] range
  - _Requirements: 1.2, 2.1, 3.1, 3.2, 4.1_

- [x] 2.1 Write property test for audio loading
  - **Property 1: Valid audio files load successfully**
  - **Validates: Requirements 1.2**

- [x] 2.2 Write property test for invalid file handling
  - **Property 2: Invalid audio files trigger error handling**
  - **Validates: Requirements 1.3**

- [DEFERRED] 2.3 Write property test for waveform extraction
  - **Property 3: Waveform extraction produces valid data**
  - **Validates: Requirements 2.1**
  - **Rationale:** Core functionality tested via integration tests. Property tests deferred until rhythm mechanic polish phase when audio processing may be refactored.

- [DEFERRED] 2.4 Write property test for spectrum analysis
  - **Property 6: Spectrum analysis produces three normalized bands**
  - **Validates: Requirements 3.1, 3.2**
  - **Rationale:** Core functionality tested via integration tests. Property tests deferred until rhythm mechanic polish phase.

- [DEFERRED] 2.5 Write property test for beat detection
  - **Property 17: Beat detection produces ordered timestamps**
  - **Validates: Requirements 4.1**
  - **Rationale:** Beat detection needs significant improvement in polish phase. Property tests should be written after algorithm is finalized.

- [x] 3. Implement CaveGeometry for cave generation
  - Create `src/cave_geometry.py`
  - Implement `generate_from_waveform()` to create ceiling and floor point lists
  - Map waveform amplitude to vertical offsets (ceiling = center - amplitude, floor = center + amplitude)
  - Implement `get_ceiling_y()` and `get_floor_y()` for position queries
  - Implement `get_color()` to map spectrum data to RGB colors
  - _Requirements: 2.2, 2.3, 2.4, 2.5, 3.3, 3.4, 3.5_

- [DEFERRED] 3.1 Write property test for cave geometry symmetry
  - **Property 4: Cave geometry mirrors waveform amplitude**
  - **Validates: Requirements 2.2, 2.3**
  - **Rationale:** Cave geometry is stable and tested via integration tests. Property tests lower priority than gameplay polish.

- [DEFERRED] 3.2 Write property test for amplitude-width relationship
  - **Property 5: Amplitude determines passage width**
  - **Validates: Requirements 2.5**
  - **Rationale:** Cave geometry is stable. Property tests lower priority than gameplay polish.

- [DEFERRED] 3.3 Write property test for spectrum color mapping
  - **Property 7: Spectrum maps to RGB color channels**
  - **Validates: Requirements 3.3, 3.4, 3.5**
  - **Rationale:** Color mapping is stable. Property tests lower priority than gameplay polish.

- [x] 4. Implement Player character with gravity physics and rhythm-based thrust
  - Update `src/player.py`
  - Add gravity constant and apply downward acceleration in update()
  - Modify `apply_thrust()` to accept `on_beat` parameter for vertical thrust
  - Only apply vertical thrust when `on_beat=True`
  - Increase thrust power to 1200 pixels/second² to compensate for rhythm limitation
  - Implement air resistance for horizontal movement
  - Maintain horizontal speed cap at 1.02x playhead speed
  - _Requirements: 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 5.5_

- [DEFERRED] 4.1 Write property test for on-beat thrust
  - **Property 19: Thrust applies when on beat**
  - **Validates: Requirements 4.3**
  - **Rationale:** Rhythm mechanic needs significant polish. Property tests should be written after beat detection is improved.

- [DEFERRED] 4.2 Write property test for off-beat thrust blocking
  - **Property 20: Thrust ignored when off beat**
  - **Validates: Requirements 4.4**
  - **Rationale:** Rhythm mechanic needs significant polish. Property tests should be written after beat detection is improved.

- [DEFERRED] 4.3 Write property test for gravity
  - **Property 21: Gravity causes downward acceleration**
  - **Validates: Requirements 5.3**
  - **Rationale:** Gravity is simple and stable. Lower priority than gameplay polish.

- [DEFERRED] 4.4 Write property test for speed constraint
  - **Property 11: Player horizontal speed constraint**
  - **Validates: Requirements 5.5**
  - **Rationale:** Speed constraint works but needs polish. Property tests should be written after constraint behavior is finalized.

- [x] 5. Implement CollisionDetector
  - Create `src/collision_detector.py`
  - Implement `check_ceiling_collision()` using player hitbox and ceiling Y position
  - Implement `check_floor_collision()` using player hitbox and floor Y position
  - Implement `check_playhead_collision()` comparing player X and playhead X
  - Return collision type for damage application
  - _Requirements: 6.1, 6.2, 6.3_

- [DEFERRED] 5.1 Write property test for collision damage
  - **Property 12: Collisions reduce life points**
  - **Validates: Requirements 6.1, 6.2, 6.3**
  - **Rationale:** Collision damage is simple and tested via unit tests. Property tests lower priority.

- [x] 6. Implement GameState for game flow management with beat tracking and camera
  - Update `src/game_state.py`
  - Add beat_times list and current_time tracking
  - Implement `is_on_beat()` to check if current time is within beat window (±100ms)
  - Add camera_x position for viewport scrolling
  - Implement camera following logic to track player position
  - Set player start position close to playhead (100 pixels ahead)
  - Update `update()` to advance playhead and camera based on audio playback time
  - _Requirements: 4.2, 6.1, 6.2, 6.4, 7.1, 7.2, 7.4, 8.1, 8.4_

- [DEFERRED] 6.1 Write property test for on-beat window detection
  - **Property 18: On beat window detection**
  - **Validates: Requirements 4.2**
  - **Rationale:** Beat detection needs polish. Property tests should be written after algorithm is finalized.

- [DEFERRED] 6.2 Write property test for camera following
  - **Property 23: Camera follows player**
  - **Validates: Requirements 6.4**
  - **Rationale:** Camera following is stable. Lower priority than gameplay polish.

- [DEFERRED] 6.3 Write property test for playhead synchronization
  - **Property 10: Playhead and cave scroll synchronization**
  - **Validates: Requirements 6.2**
  - **Rationale:** Playhead sync is tested via integration tests. Property tests lower priority.

- [DEFERRED] 6.4 Write property test for game over on zero life
  - **Property 13: Zero life ends game**
  - **Validates: Requirements 7.4**
  - **Rationale:** Game over logic is simple and tested via unit tests. Property tests lower priority.

- [DEFERRED] 6.5 Write property test for distance score monotonicity
  - **Property 14: Distance score increases monotonically**
  - **Validates: Requirements 8.2**
  - **Rationale:** Score logic is simple. Property tests lower priority.

- [DEFERRED] 6.6 Write property test for victory condition
  - **Property 15: Victory requires song completion with life remaining**
  - **Validates: Requirements 9.1**
  - **Rationale:** Victory logic is simple and tested via unit tests. Property tests lower priority.

- [DEFERRED] 6.7 Write property test for game over condition
  - **Property 16: Game over occurs when life depletes before song end**
  - **Validates: Requirements 9.4**
  - **Rationale:** Game over logic is simple and tested via unit tests. Property tests lower priority.

- [x] 7. Implement Renderer for visual output with camera viewport
  - Update `src/renderer.py`
  - Modify `render_cave()` to only render visible cave segments within viewport
  - Convert world coordinates to screen coordinates using camera_x offset
  - Implement `render_beat_indicator()` to show visual feedback for beat timing
  - Update `render_player()` to use camera-relative positioning
  - Update `render_playhead()` to use camera-relative positioning
  - Maintain `render_ui()` and `render_end_screen()` functionality
  - _Requirements: 4.5, 6.3, 8.3, 9.2, 9.3, 10.1, 10.2, 10.3, 10.4, 10.5_

- [DEFERRED] 7.1 Write property test for viewport rendering
  - **Property 22: Viewport renders only visible cave segments**
  - **Validates: Requirements 6.3**
  - **Rationale:** Viewport rendering is stable. Property tests lower priority than gameplay polish.

- [x] 8. Implement file picker and audio loading flow
  - Create `src/file_loader.py`
  - Use tkinter file dialog to prompt for MP3 file selection
  - Validate file format and handle errors with user-friendly messages
  - Return to file picker on error or after game completion
  - _Requirements: 1.1, 1.3, 1.4, 8.5_

- [x] 9. Update main game loop for rhythm-based input
  - Update `src/game_loop.py`
  - Pass current beat status to player's apply_thrust() method
  - Query game_state.is_on_beat() when processing vertical thrust input
  - Update player physics with gravity
  - Update camera position based on player location
  - Pass camera_x to all render methods
  - _Requirements: 4.3, 4.4, 5.1, 5.2, 6.1, 6.4_

- [x] 10. Update main.py to wire new features
  - Update game configuration with new values (gravity, increased thrust, player start offset)
  - Load and preprocess audio including beat detection
  - Pass beat_times to game_state initialization
  - Set player initial position close to playhead (100 pixels ahead)
  - Initialize camera position
  - Ensure all components use updated interfaces
  - _Requirements: All_

- [x] 11. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [DEFERRED] 12. Create test utilities and fixtures
  - Create `tests/test_helpers.py` with audio sample generators
  - Create Hypothesis strategies for waveform data, spectrum data, player states
  - Create fixtures for common test scenarios
  - **Rationale:** Test utilities should be created when property tests are implemented in polish phase.

- [x] 13. Add integration tests
  - Test full audio loading → cave generation → game initialization flow
  - Test collision → life reduction → game over flow
  - Test full song playback → victory flow
  - **Note:** Integration tests exist in `tests/integration/` directory.

- [x] 14. Implement collision physics for wall stopping behavior
  - Create `src/collision_physics.py` module
  - Implement `resolve_ceiling_collision()` to stop player at ceiling and zero upward velocity
  - Implement `resolve_floor_collision()` to stop player at floor and zero downward velocity
  - Implement `apply_collision_response()` for generic collision resolution
  - Ensure player can move parallel to wall but not through it
  - _Requirements: 11.1, 11.2, 11.3, 11.4_

- [DEFERRED] 14.1 Write property test for ceiling collision resolution
  - **Property 24: Ceiling collision stops player at boundary**
  - **Validates: Requirements 11.1, 11.3**
  - **Rationale:** Collision physics tested via unit tests. Property tests lower priority.

- [DEFERRED] 14.2 Write property test for floor collision resolution
  - **Property 25: Floor collision stops player at boundary**
  - **Validates: Requirements 11.2, 11.3**
  - **Rationale:** Collision physics tested via unit tests. Property tests lower priority.

- [DEFERRED] 14.3 Write property test for movement away from wall
  - **Property 26: Collision allows movement away from wall**
  - **Validates: Requirements 11.4**
  - **Rationale:** Collision physics tested via unit tests. Property tests lower priority.

- [x] 15. Implement developer mode with parameter sliders
  - Create `src/developer_mode.py` module
  - Implement `DeveloperMode` class with slider UI rendering
  - Add sliders for: gravity, thrust_force, deceleration, max_speed_multiplier, collision_damage
  - Implement mouse interaction for slider dragging
  - Display current numeric values next to each slider
  - Implement `save_config()` to write parameters to JSON file (game_config.json)
  - Implement `load_config()` to read parameters from JSON file
  - Use best practice JSON format for config file
  - _Requirements: 12.3, 12.4, 12.5, 12.7, 12.8_

- [DEFERRED] 15.1 Write property test for slider parameter updates
  - **Property 28: Slider adjustments update parameters in real-time**
  - **Validates: Requirements 12.4**
  - **Rationale:** Developer mode tested via unit tests. Property tests lower priority.

- [DEFERRED] 15.2 Write property test for config save/load
  - **Property 29: Config save preserves all parameters**
  - **Validates: Requirements 12.5**
  - **Rationale:** Config save/load tested via unit tests. Property tests lower priority.

- [x] 16. Add command-line flag for developer mode
  - Update `main.py` to parse command-line arguments
  - Add `--dev` flag to enable developer mode
  - Pass developer mode flag to GameLoop initialization
  - Load config file parameters when not in developer mode
  - _Requirements: 12.1, 12.8_

- [DEFERRED] 16.1 Write property test for developer mode flag
  - **Property 30: Developer mode flag enables features**
  - **Validates: Requirements 12.1, 12.8**
  - **Rationale:** Developer mode flag tested via unit tests. Property tests lower priority.

- [x] 17. Integrate developer mode into game loop
  - Update `GameLoop` to accept developer_mode parameter
  - Disable death/game-over when developer mode is enabled
  - Render developer mode sliders on right side of screen
  - Handle mouse input for slider interaction
  - Apply slider values to player and game_state in real-time
  - Save config file on game exit (Ctrl-C or window close)
  - _Requirements: 12.2, 12.3, 12.4, 12.6_

- [DEFERRED] 17.1 Write property test for developer mode disabling death
  - **Property 27: Developer mode disables game over**
  - **Validates: Requirements 12.2**
  - **Rationale:** Developer mode behavior tested via unit tests. Property tests lower priority.

- [x] 18. Integrate collision physics into game loop
  - Update `GameLoop.update()` to call collision physics resolution
  - Apply collision response before damage calculation
  - Ensure collision resolution works with existing collision detection
  - Test that player stops at walls and can move away
  - _Requirements: 11.1, 11.2, 11.3, 11.4_

- [x] 19. Final checkpoint - Test developer mode and collision physics
  - Ensure all tests pass, ask the user if questions arise.
  - Test developer mode with --dev flag
  - Verify sliders update physics in real-time
  - Verify config file saves and loads correctly
  - Verify collision physics stops player at walls
  - Verify player can move away from walls after collision

- [x] 20. Update cave rendering to use black color for ceiling and floor
  - Update `src/renderer.py` to use black (RGB: 0, 0, 0) for cave ceiling and floor
  - Update cave rendering code to use `cave_ceiling_color` and `cave_floor_color` from config
  - Ensure background between ceiling and floor still uses frequency-based colors
  - _Requirements: 10.2, 10.3_

- [DEFERRED] 20.1 Write property test for cave color rendering
  - **Property 33: Cave rendering uses black color**
  - **Validates: Requirements 10.2, 10.3**
  - **Rationale:** Cave rendering tested via unit tests. Property tests lower priority.

- [x] 21. Implement forward momentum constraint at 33% screen width
  - Update `src/player.py` to add `constrain_forward_momentum()` method
  - Calculate player's screen position relative to playhead
  - When player reaches 33% of screen width ahead of playhead, cap horizontal velocity to playhead speed
  - Update `update()` method to call constraint function with playhead and camera positions
  - _Requirements: 6.5, 6.6_

- [DEFERRED] 21.1 Write property test for forward momentum constraint
  - **Property 31: Forward momentum constraint at 33% threshold**
  - **Validates: Requirements 6.5**
  - **Rationale:** Forward momentum constraint needs polish. Property tests should be written after behavior is finalized.

- [DEFERRED] 21.2 Write property test for distance maintenance at threshold
  - **Property 32: Player maintains distance at threshold**
  - **Validates: Requirements 6.6**
  - **Rationale:** Forward momentum constraint needs polish. Property tests should be written after behavior is finalized.

- [x] 22. Implement clean shutdown and exit handling
  - Create `src/shutdown_handler.py` module (or add to game_loop.py)
  - Register signal handler for SIGINT (Ctrl-C) using Python's `signal` module
  - Add shutdown flag that game loop checks each iteration
  - Handle pygame.QUIT event to trigger shutdown
  - Implement clean resource cleanup (pygame.quit(), audio stop)
  - _Requirements: 13.1, 13.3, 13.5_

- [DEFERRED] 22.1 Write property test for shutdown timeout
  - **Property 34: Shutdown completes within timeout**
  - **Validates: Requirements 13.3, 13.4**
  - **Rationale:** Shutdown tested via integration tests. Property tests difficult due to signal handling complexity.

- [DEFERRED] 22.2 Write property test for clean exit
  - **Property 36: Clean exit without hanging**
  - **Validates: Requirements 13.1, 13.3, 13.5**
  - **Rationale:** Shutdown tested via integration tests. Property tests difficult due to signal handling complexity.

- [x] 23. Integrate config saving into shutdown sequence
  - Update shutdown handler to check if developer mode is enabled
  - If in developer mode, call `developer_mode.save_config()` before exit
  - Add timeout to config save operation (max 2 seconds)
  - Ensure config save completes before process exits
  - Update `src/game_loop.py` to call shutdown handler on exit
  - _Requirements: 13.2, 13.4_

- [DEFERRED] 23.1 Write property test for config save on shutdown
  - **Property 35: Config saves before exit in dev mode**
  - **Validates: Requirements 13.2**
  - **Rationale:** Config save on shutdown tested via integration tests. Property tests lower priority.

- [x] 24. Update game loop to integrate new features
  - Pass playhead_x, camera_x, and screen_width to player.update()
  - Ensure shutdown flag is checked each loop iteration
  - Call shutdown handler when exiting loop
  - Test Ctrl-C exits cleanly in both normal and developer mode
  - _Requirements: 6.5, 6.6, 13.1, 13.2, 13.3_

- [x] 25. Final checkpoint - Test new features
  - Ensure all tests pass, ask the user if questions arise.
  - Test cave renders with black ceiling and floor
  - Test player cannot exceed 33% screen width ahead of playhead
  - Test Ctrl-C exits cleanly without hanging
  - Test config saves correctly on exit in developer mode
  - Test window close exits cleanly
