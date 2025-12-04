# Implementation Plan - Soundsplunk

- [x] 1. Set up project structure and dependencies
  - Create directory structure: `src/`, `assets/`, `tests/`
  - Move `character-sprite.png` to `assets/` directory
  - Create `requirements.txt` with dependencies: pygame, numpy, scipy, hypothesis
  - Create main entry point `main.py`
  - _Requirements: All_

- [x] 2. Implement AudioProcessor for waveform and spectrum extraction
  - Create `src/audio_processor.py`
  - Implement `load_audio()` to read audio files using scipy or pygame.mixer
  - Implement `extract_waveform()` to downsample amplitude data
  - Implement `extract_spectrum()` to compute FFT and extract bass/mid/treble bands
  - Normalize spectrum energy values to [0, 1] range
  - _Requirements: 1.2, 2.1, 3.1, 3.2_

- [x] 2.1 Write property test for audio loading
  - **Property 1: Valid audio files load successfully**
  - **Validates: Requirements 1.2**

- [x] 2.2 Write property test for invalid file handling
  - **Property 2: Invalid audio files trigger error handling**
  - **Validates: Requirements 1.3**

- [ ]* 2.3 Write property test for waveform extraction
  - **Property 3: Waveform extraction produces valid data**
  - **Validates: Requirements 2.1**

- [ ]* 2.4 Write property test for spectrum analysis
  - **Property 6: Spectrum analysis produces three normalized bands**
  - **Validates: Requirements 3.1, 3.2**

- [x] 3. Implement CaveGeometry for cave generation
  - Create `src/cave_geometry.py`
  - Implement `generate_from_waveform()` to create ceiling and floor point lists
  - Map waveform amplitude to vertical offsets (ceiling = center - amplitude, floor = center + amplitude)
  - Implement `get_ceiling_y()` and `get_floor_y()` for position queries
  - Implement `get_color()` to map spectrum data to RGB colors
  - _Requirements: 2.2, 2.3, 2.4, 2.5, 3.3, 3.4, 3.5_

- [ ]* 3.1 Write property test for cave geometry symmetry
  - **Property 4: Cave geometry mirrors waveform amplitude**
  - **Validates: Requirements 2.2, 2.3**

- [ ]* 3.2 Write property test for amplitude-width relationship
  - **Property 5: Amplitude determines passage width**
  - **Validates: Requirements 2.5**

- [ ]* 3.3 Write property test for spectrum color mapping
  - **Property 7: Spectrum maps to RGB color channels**
  - **Validates: Requirements 3.3, 3.4, 3.5**

- [x] 4. Implement Player character with physics
  - Create `src/player.py`
  - Load character sprite from `assets/character-sprite.png`
  - Implement position and velocity attributes
  - Implement `apply_thrust()` for directional input (up/down/left/right)
  - Implement `update()` for physics simulation with deceleration
  - Implement horizontal speed cap at 1.02x playhead speed
  - Implement `get_hitbox()` for collision detection
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 5.5_

- [ ]* 4.1 Write property test for directional thrust
  - **Property 8: Directional input applies corresponding thrust**
  - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**

- [ ]* 4.2 Write property test for deceleration
  - **Property 9: Deceleration reduces velocity over time**
  - **Validates: Requirements 4.5**

- [ ]* 4.3 Write property test for speed constraint
  - **Property 11: Player horizontal speed constraint**
  - **Validates: Requirements 5.5**

- [x] 5. Implement CollisionDetector
  - Create `src/collision_detector.py`
  - Implement `check_ceiling_collision()` using player hitbox and ceiling Y position
  - Implement `check_floor_collision()` using player hitbox and floor Y position
  - Implement `check_playhead_collision()` comparing player X and playhead X
  - Return collision type for damage application
  - _Requirements: 6.1, 6.2, 6.3_

- [ ]* 5.1 Write property test for collision damage
  - **Property 12: Collisions reduce life points**
  - **Validates: Requirements 6.1, 6.2, 6.3**

- [x] 6. Implement GameState for game flow management
  - Create `src/game_state.py`
  - Initialize life points, distance score, playhead position, game status
  - Implement `update()` to advance playhead based on audio playback time
  - Implement `handle_collision()` to reduce life points by collision damage amount
  - Implement `check_victory()` to detect song completion with life > 0
  - Implement `check_game_over()` to detect life <= 0
  - _Requirements: 5.1, 5.2, 5.3, 6.4, 7.1, 7.2, 7.4, 8.1, 8.4_

- [ ]* 6.1 Write property test for playhead synchronization
  - **Property 10: Playhead and cave scroll synchronization**
  - **Validates: Requirements 5.2, 5.3**

- [ ]* 6.2 Write property test for game over on zero life
  - **Property 13: Zero life ends game**
  - **Validates: Requirements 6.4**

- [ ]* 6.3 Write property test for distance score monotonicity
  - **Property 14: Distance score increases monotonically**
  - **Validates: Requirements 7.2**

- [ ]* 6.4 Write property test for victory condition
  - **Property 15: Victory requires song completion with life remaining**
  - **Validates: Requirements 8.1**

- [ ]* 6.5 Write property test for game over condition
  - **Property 16: Game over occurs when life depletes before song end**
  - **Validates: Requirements 8.4**

- [x] 7. Implement Renderer for visual output
  - Create `src/renderer.py`
  - Implement `render_cave()` to draw ceiling and floor polygons with gray color
  - Implement colored background fill between ceiling and floor using spectrum colors
  - Implement `render_player()` to draw character sprite
  - Implement `render_playhead()` to draw vertical line marker
  - Implement `render_ui()` to display life points and distance score
  - Implement `render_end_screen()` for victory and game over screens
  - _Requirements: 7.3, 8.2, 8.3, 8.5, 9.1, 9.2, 9.3, 9.4, 9.5_

- [x] 8. Implement file picker and audio loading flow
  - Create `src/file_loader.py`
  - Use tkinter file dialog to prompt for MP3 file selection
  - Validate file format and handle errors with user-friendly messages
  - Return to file picker on error or after game completion
  - _Requirements: 1.1, 1.3, 1.4, 8.5_

- [x] 9. Implement main game loop
  - Create `src/game_loop.py`
  - Initialize Pygame and create game window (1280x720)
  - Implement main loop with 60 FPS target
  - Handle keyboard input events (arrow keys, WASD)
  - Call update on all game systems (player, game state, collisions)
  - Call render on renderer
  - Start audio playback with pygame.mixer
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1_

- [x] 10. Wire everything together in main.py
  - Import all modules
  - Create game configuration with default values
  - Show file picker to select audio file
  - Load and preprocess audio (waveform and spectrum)
  - Generate cave geometry from waveform
  - Initialize player, game state, collision detector, renderer
  - Start game loop
  - Handle game end (victory/game over) and return to file picker
  - _Requirements: All_

- [ ] 11. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ]* 12. Create test utilities and fixtures
  - Create `tests/test_helpers.py` with audio sample generators
  - Create Hypothesis strategies for waveform data, spectrum data, player states
  - Create fixtures for common test scenarios

- [ ]* 13. Add integration tests
  - Test full audio loading → cave generation → game initialization flow
  - Test collision → life reduction → game over flow
  - Test full song playback → victory flow
