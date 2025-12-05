"""
GameLoop module for the main game loop in Soundsplunk.

This module handles:
- Pygame initialization and window creation
- Main game loop with 60 FPS target
- Keyboard input handling (arrow keys, WASD)
- Updating all game systems (player, game state, collisions)
- Rendering all game elements
- Audio playback management
"""

import pygame
from typing import Optional
from src.player import Player
from src.game_state import GameState, GameConfig, BeatGrid
from src.cave_geometry import CaveGeometry
from src.collision_detector import CollisionDetector
from src.collision_physics import CollisionPhysics
from src.renderer import Renderer
from src.shutdown_handler import ShutdownHandler


# Debug flag - set by main.py
DEBUG = False


def debug_print(message: str):
    """Print debug message if debug mode is enabled."""
    if DEBUG:
        print(message)


class GameLoop:
    """
    Main game loop coordinating all game systems.
    
    Manages:
    - Game window and display
    - Input handling
    - Game state updates
    - Collision detection
    - Rendering
    - Audio playback
    """
    
    def __init__(
        self,
        cave: CaveGeometry,
        audio_filepath: str,
        audio_duration: float,
        beat_times: list[float] = None,
        bpm: float = 120.0,
        config: Optional[GameConfig] = None,
        developer_mode = None
    ):
        """
        Initialize the game loop.
        
        Args:
            cave: CaveGeometry object with generated cave data
            audio_filepath: Path to the audio file to play
            audio_duration: Duration of the audio in seconds
            beat_times: List of beat timings in seconds (optional)
            bpm: Detected tempo in beats per minute (default: 120.0)
            config: Game configuration (uses defaults if None)
            developer_mode: DeveloperMode instance (optional)
        """
        self.config = config or GameConfig()
        self.beat_times = beat_times if beat_times is not None else []
        self.bpm = bpm
        self.developer_mode = developer_mode
        
        # Initialize Pygame
        pygame.init()
        pygame.mixer.init()
        
        # Create game window
        self.screen = pygame.display.set_mode(
            (self.config.screen_width, self.config.screen_height)
        )
        pygame.display.set_caption("Soundsplunk")
        
        # Clock for FPS control
        self.clock = pygame.time.Clock()
        
        # Game components
        self.cave = cave
        self.audio_filepath = audio_filepath
        self.audio_duration = audio_duration
        
        # Calculate playhead speed from cave_width / audio_duration
        # Requirements: 2.3
        self.playhead_speed = cave.get_width() / audio_duration if audio_duration > 0 else 100.0
        
        # Create BeatGrid instance with beat_times, bpm, and playhead_speed
        # Requirements: 2.3
        self.beat_grid = BeatGrid(
            beat_times=self.beat_times,
            bpm=self.bpm,
            playhead_speed=self.playhead_speed
        )
        
        # Update developer mode BPM display if available (Requirements: 5.2)
        if self.developer_mode:
            self.developer_mode.set_bpm(self.bpm)
        
        # Initialize game state first (so we can get player start position)
        # Pass BeatGrid to GameState for timing and visualization
        # Requirements: 3.1
        self.game_state = GameState(
            audio_duration=audio_duration,
            cave_width=cave.get_width(),
            beat_times=self.beat_times,
            config=self.config,
            beat_grid=self.beat_grid
        )
        
        # Initialize player - start at 40-50% from left edge of screen (use 45% as middle)
        # This is 45% of screen width = 0.45 * 1280 = 576 pixels from left edge
        player_start_x = self.config.screen_width * 0.45
        player_start_y = self.config.screen_height / 2
        self.player = Player(
            sprite_path="assets/character-sprite.png",
            initial_position=(player_start_x, player_start_y),
            thrust_force=self.config.player_thrust,
            gravity=self.config.player_gravity,
            max_speed_multiplier=self.config.player_max_speed_multiplier,
            playhead_speed=cave.get_width() / audio_duration if audio_duration > 0 else 100.0,
            sprite_size=(48, 48)  # Scale sprite to reasonable size
        )
        
        # Initialize collision detector
        self.collision_detector = CollisionDetector()
        
        # Initialize collision physics
        self.collision_physics = CollisionPhysics()
        
        # Initialize renderer with cave colors from config
        cave_ceiling_color = tuple(self.config.cave_ceiling_color) if hasattr(self.config, 'cave_ceiling_color') else (0, 0, 0)
        cave_floor_color = tuple(self.config.cave_floor_color) if hasattr(self.config, 'cave_floor_color') else (0, 0, 0)
        self.renderer = Renderer(self.screen, cave_ceiling_color, cave_floor_color)
        
        # Initialize camera position to follow player from start
        # Camera starts at 0 (beginning of cave)
        self.camera_offset = 0.0
        self.game_state.camera_x = 0.0
        
        # Game running flag
        self.running = True
        
        # Track if we're waiting for user to continue after game end
        self.waiting_for_continue = False
        
        # Grace period at start to prevent immediate collisions
        self.grace_period = 0.5  # 0.5 second grace period
        self.elapsed_time = 0.0
        
        # Initialize shutdown handler
        debug_print("[DEBUG] Initializing shutdown handler")
        self.shutdown_handler = ShutdownHandler(shutdown_timeout=self.config.shutdown_timeout)
        # Register signal handlers to handle Ctrl-C
        debug_print("[DEBUG] Registering signal handlers")
        self.shutdown_handler.register_signal_handlers()
        
        # Register config saver with shutdown handler so Ctrl-C can save config
        if self.developer_mode and self.developer_mode.enabled:
            debug_print("[DEBUG] Registering config saver with shutdown handler")
            self.shutdown_handler.set_config_saver(
                config_saver=self.developer_mode.save_config,
                save_on_shutdown=True
            )
        
        # Set up periodic alarm to allow signal processing on macOS
        # This works around pygame event loop blocking signals
        self.alarm_active = False
        debug_print("[DEBUG] Setting up SIGALRM timer")
        try:
            import signal
            def alarm_handler(signum, frame):
                # Just interrupt pygame - don't do anything else
                pass
            signal.signal(signal.SIGALRM, alarm_handler)
            signal.setitimer(signal.ITIMER_REAL, 0.1, 0.1)  # Fire every 100ms
            self.alarm_active = True
            debug_print("[DEBUG] SIGALRM timer active (100ms interval)")
        except Exception as e:
            # SIGALRM not available on all platforms
            debug_print(f"[DEBUG] SIGALRM not available: {e}")
            pass
    
    def start_audio(self) -> None:
        """Start audio playback."""
        try:
            pygame.mixer.music.load(self.audio_filepath)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Warning: Failed to start audio playback: {e}")
    
    def _apply_developer_mode_parameters(self) -> None:
        """Apply developer mode slider values to player and game_state in real-time."""
        if not self.developer_mode or not self.developer_mode.enabled:
            return
        
        # Get current parameter values from sliders
        params = self.developer_mode.get_parameters()
        
        # Apply to player
        self.player.gravity = params.get('gravity', self.player.gravity)
        self.player.thrust_force = params.get('thrust_force', self.player.thrust_force)
        self.player.deceleration = params.get('deceleration', self.player.deceleration)
        
        # Apply max speed multiplier
        max_speed_mult = params.get('max_speed_multiplier', 1.065)
        playhead_speed = self.cave.get_width() / self.audio_duration if self.audio_duration > 0 else 100.0
        self.player.max_horizontal_speed = playhead_speed * max_speed_mult
        
        # Apply to game state config
        self.game_state.config.collision_damage = params.get('collision_damage', self.game_state.config.collision_damage)
        self.game_state.config.camera_player_offset = params.get('camera_player_offset', self.game_state.config.camera_player_offset)
        self.game_state.config.player_start_offset = params.get('player_start_offset', self.game_state.config.player_start_offset)
        
        # Apply beat timing parameters to game_state.config (Requirements 1.4, 1.5)
        self.game_state.config.beat_window = params.get('beat_window', self.game_state.config.beat_window)
        self.game_state.config.beat_drift_window = params.get('beat_drift_window', self.game_state.config.beat_drift_window)
        
        # Apply proximity boost parameters to self.config for use in update() (Requirements 2.3, 2.4)
        self.config.proximity_boost_zone = params.get('proximity_boost_zone', self.config.proximity_boost_zone)
        self.config.proximity_boost_multiplier = params.get('proximity_boost_multiplier', self.config.proximity_boost_multiplier)
        
        # Apply beat marker opacity to game_state.config (Requirements: 5.1, 5.3)
        self.game_state.config.beat_marker_opacity = params.get('beat_marker_opacity', self.game_state.config.beat_marker_opacity)
    
    def handle_input(self, events: list) -> None:
        """
        Process keyboard input events.
        
        Args:
            events: List of pygame events
        """
        for event in events:
            if event.type == pygame.QUIT:
                # Window close button clicked - initiate shutdown
                print("\n[DEBUG] QUIT event detected in handle_input()")
                print("Window close requested...")
                config_saver = None
                if self.developer_mode and self.developer_mode.enabled:
                    debug_print("[DEBUG] Developer mode enabled, will save config")
                    config_saver = self.developer_mode.save_config
                debug_print("[DEBUG] Calling shutdown_handler.initiate_shutdown()")
                self.shutdown_handler.initiate_shutdown(
                    save_config=(self.developer_mode and self.developer_mode.enabled),
                    config_saver=config_saver
                )
                debug_print("[DEBUG] Setting running = False")
                self.running = False
                debug_print("[DEBUG] Breaking out of event loop")
                # Force break out of event loop
                break
            
            # Handle space bar or ESC to continue after game end
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # ESC always exits
                    print("\nESC pressed, exiting...")
                    config_saver = None
                    if self.developer_mode and self.developer_mode.enabled:
                        config_saver = self.developer_mode.save_config
                    self.shutdown_handler.initiate_shutdown(
                        save_config=(self.developer_mode and self.developer_mode.enabled),
                        config_saver=config_saver
                    )
                    self.running = False
                    break
                elif self.waiting_for_continue and event.key == pygame.K_SPACE:
                    # SPACE exits when waiting for continue
                    print("\nContinuing to file selection...")
                    config_saver = None
                    if self.developer_mode and self.developer_mode.enabled:
                        config_saver = self.developer_mode.save_config
                    self.shutdown_handler.initiate_shutdown(
                        save_config=(self.developer_mode and self.developer_mode.enabled),
                        config_saver=config_saver
                    )
                    self.running = False
                    break
        
        # Handle developer mode slider input
        if self.developer_mode and self.developer_mode.enabled:
            mouse_pos = pygame.mouse.get_pos()
            mouse_pressed = pygame.mouse.get_pressed()[0]  # Left mouse button
            self.developer_mode.handle_slider_input(mouse_pos, mouse_pressed)
            
            # Handle mouse wheel scroll events for slider panel (Requirements: 6.2)
            for event in events:
                if event.type == pygame.MOUSEWHEEL:
                    self.developer_mode.handle_scroll(mouse_pos, event.y)
            
            # Apply slider values to player and game_state in real-time
            self._apply_developer_mode_parameters()
        
        # Handle continuous key presses for player movement
        # Note: We need dt for thrust application, so we'll handle this in update() instead
        pass
    
    def update(self, dt: float) -> None:
        """
        Update all game systems.
        
        Args:
            dt: Time delta in seconds since last update
        """
        # In developer mode, always update even if game is "over"
        # In normal mode, stop updating when game ends
        if not self.game_state.is_playing():
            if not (self.developer_mode and self.developer_mode.enabled):
                return
            # In dev mode, continue updating even if status is game_over/victory
        
        # Track elapsed time for grace period
        self.elapsed_time += dt
        
        # Handle player input (needs dt for thrust application)
        keys = pygame.key.get_pressed()
        
        # Get beat multiplier for graduated thrust (Requirements 1.1, 1.2, 1.3)
        beat_multiplier = self.game_state.get_beat_multiplier()
        
        # Calculate proximity boost based on distance to ceiling/floor (Requirements 2.1, 2.2)
        player_y = self.player.position[1]
        player_x = self.player.position[0]
        player_hitbox = self.player.get_hitbox()
        
        # Get cave geometry at player position
        cave_check_x = max(0, min(player_x, self.cave.get_width() - 1))
        ceiling_y = self.cave.get_ceiling_y(cave_check_x)
        floor_y = self.cave.get_floor_y(cave_check_x)
        
        # Calculate distance from player hitbox edges to ceiling and floor
        player_top = player_hitbox.top
        player_bottom = player_hitbox.bottom
        distance_to_ceiling = player_top - ceiling_y
        distance_to_floor = floor_y - player_bottom
        
        # Get proximity boost parameters from config
        proximity_zone = self.config.proximity_boost_zone
        proximity_multiplier = self.config.proximity_boost_multiplier
        
        # Determine proximity boosts:
        # - proximity_boost_up: boost for upward thrust when near floor
        # - proximity_boost_down: boost for downward thrust when near ceiling
        proximity_boost_up = 1.0
        proximity_boost_down = 1.0
        
        if distance_to_floor <= proximity_zone:
            proximity_boost_up = proximity_multiplier
        if distance_to_ceiling <= proximity_zone:
            proximity_boost_down = proximity_multiplier
        
        # Up thrust (W or Up Arrow) - uses beat multiplier and proximity boost
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.player.apply_thrust('up', beat_multiplier, proximity_boost_up, dt)
        
        # Down thrust (S or Down Arrow) - uses beat multiplier and proximity boost
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.player.apply_thrust('down', beat_multiplier, proximity_boost_down, dt)
        
        # Right thrust (D or Right Arrow) - always works at full power
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.player.apply_thrust('right', 1.0, 1.0, dt)
        
        # Left thrust (A or Left Arrow) - always works at full power
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.player.apply_thrust('left', 1.0, 1.0, dt)
        
        # Get lead_distance_cap from config (Requirements 3.1, 3.2)
        # Default to 0.33 if not in config
        lead_distance_cap = getattr(self.config, 'lead_distance_cap', 0.33)
        
        # Update player physics with forward momentum constraint
        # Pass playhead_x, camera_x, screen_width, playhead_speed, and lead_distance_cap
        self.player.update(
            dt,
            playhead_x=self.game_state.playhead_position,
            camera_x=self.game_state.camera_x,
            screen_width=self.config.screen_width,
            playhead_speed=self.game_state.playhead_speed,
            lead_distance_cap=lead_distance_cap
        )
        
        # Get actual audio playback position for syncing playhead
        audio_position_ms = pygame.mixer.music.get_pos()
        
        # pygame.mixer.music.get_pos() returns -1 if music hasn't started or failed
        # In that case, use None to fall back to dt-based timing
        if audio_position_ms < 0:
            audio_position_ms = None
        
        # In developer mode, force status to 'playing' before update to ensure playhead keeps moving
        if self.developer_mode and self.developer_mode.enabled:
            if self.game_state.game_status != 'playing':
                self.game_state.game_status = 'playing'
        
        # Update game state (playhead, score, win/lose conditions)
        # Pass audio position to sync playhead with actual music playback
        self.game_state.update(dt, self.player.position[0], audio_position_ms)
        
        # Only check collisions after grace period
        if self.elapsed_time > self.grace_period:
            # Check for collisions
            player_hitbox = self.player.get_hitbox()
            player_x = self.player.position[0]
            
            # Get cave geometry at player position
            # Make sure we're checking at a valid position in the cave
            cave_check_x = max(0, min(player_x, self.cave.get_width() - 1))
            ceiling_y = self.cave.get_ceiling_y(cave_check_x)
            floor_y = self.cave.get_floor_y(cave_check_x)
            playhead_x = self.game_state.playhead_position
            
            # Detect collision
            collision_type = self.collision_detector.check_all_collisions(
                player_hitbox=player_hitbox,
                player_x=player_x,
                ceiling_y=ceiling_y,
                floor_y=floor_y,
                playhead_x=playhead_x
            )
            
            # Handle collision if detected
            if collision_type != 'none':
                # Apply collision response BEFORE damage calculation
                # This stops the player at the wall and prevents passing through
                self.collision_physics.apply_collision_response(
                    player=self.player,
                    collision_type=collision_type,
                    ceiling_y=ceiling_y,
                    floor_y=floor_y
                )
                
                # Apply damage
                self.game_state.handle_collision(collision_type)
        
        # Update camera using game_state's camera tracking
        # This keeps both player and playhead visible
        self.camera_offset = self.game_state.get_camera_x()
    
    def render(self) -> None:
        """Render all game elements."""
        # Clear screen
        self.renderer.clear_screen()
        
        # Render cave
        self.renderer.render_cave(self.cave, self.camera_offset)
        
        # Render beat grid markers (after cave, before player)
        # Requirements: 1.1, 1.4
        beat_grid = self.game_state.get_beat_grid()
        beat_opacity = getattr(self.game_state.config, 'beat_marker_opacity', 0.4)
        if beat_grid and beat_grid.beat_times:
            self.renderer.render_beat_grid(
                beat_grid,
                self.camera_offset,
                self.cave,
                beat_opacity
            )
        
        # Render playhead
        self.renderer.render_playhead(
            self.game_state.playhead_position,
            self.camera_offset
        )
        
        # Render player
        self.renderer.render_player(self.player, self.camera_offset)
        
        # Render beat indicator for rhythm feedback
        if self.game_state.is_playing():
            is_on_beat = self.game_state.is_on_beat()
            self.renderer.render_beat_indicator(is_on_beat)
        
        # Render UI
        self.renderer.render_ui(
            self.game_state.life_points,
            self.game_state.distance_score
        )
        
        # Render developer mode sliders on right side of screen
        if self.developer_mode and self.developer_mode.enabled:
            self.developer_mode.render_sliders(self.screen)
        
        # Render end screen if game is over (but not in developer mode)
        if self.game_state.is_victory() or self.game_state.is_game_over():
            # In developer mode, don't show end screen
            if not (self.developer_mode and self.developer_mode.enabled):
                self.renderer.render_end_screen(
                    self.game_state.game_status,
                    self.game_state.distance_score,
                    self.game_state.life_points
                )
                self.waiting_for_continue = True
        
        # Render border (after all other rendering)
        # Requirements: 1.5
        self.renderer.render_border(beat_opacity)
        
        # Update display
        pygame.display.flip()
    
    def shutdown(self) -> None:
        """
        Clean shutdown sequence with resource cleanup.
        
        This method is called when the game loop exits to ensure
        all resources are properly released. Config saving is handled
        by initiate_shutdown() to avoid duplicate saves.
        """
        # Use shutdown handler to cleanup resources
        # Config saving is already handled by initiate_shutdown()
        self.shutdown_handler.cleanup_resources()
    
    def run(self) -> str:
        """
        Main game loop.
        
        Returns:
            Game end status: 'victory', 'game_over', or 'quit'
        """
        debug_print("[DEBUG] GameLoop.run() - Starting")
        
        # Start audio playback
        self.start_audio()
        debug_print("[DEBUG] GameLoop.run() - Audio started")
        
        # Main loop
        try:
            debug_print("[DEBUG] GameLoop.run() - Entering main loop")
            frame_count = 0
            while self.running:
                frame_count += 1
                if frame_count % 60 == 0:
                    debug_print(f"[DEBUG] GameLoop.run() - Frame {frame_count}")
                
                # Check shutdown flag FIRST (before any blocking calls)
                if self.shutdown_handler.should_shutdown():
                    debug_print("[DEBUG] GameLoop.run() - Shutdown flag detected, breaking loop")
                    break
                
                # Get time delta
                dt = self.clock.tick(self.config.fps) / 1000.0  # Convert to seconds
                
                # Handle input
                # Use pump() + get() to process events
                # The SIGALRM timer will interrupt this if it blocks
                pygame.event.pump()
                events = pygame.event.get()
                self.handle_input(events)
                
                # Check if running flag was cleared
                if not self.running:
                    debug_print("[DEBUG] GameLoop.run() - Running flag cleared, breaking loop")
                    break
                
                # Update game systems
                self.update(dt)
                
                # Render
                self.render()
            
            debug_print("[DEBUG] GameLoop.run() - Exited main loop normally")
                
        except KeyboardInterrupt:
            # Ctrl-C pressed - initiate shutdown with config save
            print("\n\n[DEBUG] KeyboardInterrupt caught in run()")
            print("Ctrl-C detected, exiting...")
            config_saver = None
            if self.developer_mode and self.developer_mode.enabled:
                debug_print("[DEBUG] Developer mode enabled, will save config")
                config_saver = self.developer_mode.save_config
            debug_print("[DEBUG] Calling shutdown_handler.initiate_shutdown()")
            self.shutdown_handler.initiate_shutdown(
                save_config=(self.developer_mode and self.developer_mode.enabled),
                config_saver=config_saver
            )
            debug_print("[DEBUG] shutdown_handler.initiate_shutdown() returned")
        finally:
            # ALWAYS cleanup, no matter what
            debug_print("[DEBUG] Entered finally block")
            print("Cleaning up...")
            try:
                # Cancel the alarm timer if it was set
                if hasattr(self, 'alarm_active') and self.alarm_active:
                    debug_print("[DEBUG] Cancelling SIGALRM timer")
                    try:
                        import signal
                        signal.setitimer(signal.ITIMER_REAL, 0)
                        signal.signal(signal.SIGALRM, signal.SIG_DFL)  # Restore default
                        self.alarm_active = False
                        debug_print("[DEBUG] SIGALRM timer cancelled")
                    except Exception as e:
                        debug_print(f"[DEBUG] Failed to cancel SIGALRM: {e}")
                
                # Call shutdown handler cleanup (which handles config saving if not already done)
                debug_print("[DEBUG] Calling shutdown_handler.cleanup_resources()")
                self.shutdown_handler.cleanup_resources()
                debug_print("[DEBUG] shutdown_handler.cleanup_resources() returned")
                
                print("✓ Cleanup complete")
            except Exception as e:
                debug_print(f"[DEBUG] Exception in finally block: {e}")
                print(f"Warning: Cleanup error: {e}")
                import traceback
                traceback.print_exc()
        
        debug_print("[DEBUG] GameLoop.run() - Returning game status")
        # Return final game status
        return self.game_state.game_status
