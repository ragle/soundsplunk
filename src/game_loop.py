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
from src.game_state import GameState, GameConfig
from src.cave_geometry import CaveGeometry
from src.collision_detector import CollisionDetector
from src.renderer import Renderer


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
        config: Optional[GameConfig] = None
    ):
        """
        Initialize the game loop.
        
        Args:
            cave: CaveGeometry object with generated cave data
            audio_filepath: Path to the audio file to play
            audio_duration: Duration of the audio in seconds
            config: Game configuration (uses defaults if None)
        """
        self.config = config or GameConfig()
        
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
        
        # Initialize player - start well ahead of playhead and centered vertically
        player_start_x = 200.0  # Start further ahead to avoid immediate collision
        player_start_y = self.config.screen_height / 2
        self.player = Player(
            sprite_path="assets/character-sprite.png",
            initial_position=(player_start_x, player_start_y),
            thrust_force=self.config.player_thrust,
            max_speed_multiplier=self.config.player_max_speed_multiplier,
            playhead_speed=cave.get_width() / audio_duration if audio_duration > 0 else 100.0,
            sprite_size=(48, 48)  # Scale sprite to reasonable size
        )
        
        # Initialize game state
        self.game_state = GameState(
            audio_duration=audio_duration,
            cave_width=cave.get_width(),
            config=self.config
        )
        
        # Initialize collision detector
        self.collision_detector = CollisionDetector()
        
        # Initialize renderer
        self.renderer = Renderer(self.screen)
        
        # Camera offset for scrolling
        self.camera_offset = 0.0
        
        # Game running flag
        self.running = True
        
        # Track if we're waiting for user to continue after game end
        self.waiting_for_continue = False
    
    def start_audio(self) -> None:
        """Start audio playback."""
        try:
            pygame.mixer.music.load(self.audio_filepath)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Warning: Failed to start audio playback: {e}")
    
    def handle_input(self, events: list) -> None:
        """
        Process keyboard input events.
        
        Args:
            events: List of pygame events
        """
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            
            # Handle space bar to continue after game end
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.waiting_for_continue:
                    self.running = False
        
        # Handle continuous key presses for player movement
        if self.game_state.is_playing():
            keys = pygame.key.get_pressed()
            dt = self.clock.get_time() / 1000.0  # Convert to seconds
            
            # Up thrust (W or Up Arrow)
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                self.player.apply_thrust('up', dt)
            
            # Down thrust (S or Down Arrow)
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                self.player.apply_thrust('down', dt)
            
            # Right thrust (D or Right Arrow)
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                self.player.apply_thrust('right', dt)
            
            # Left thrust (A or Left Arrow)
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                self.player.apply_thrust('left', dt)
    
    def update(self, dt: float) -> None:
        """
        Update all game systems.
        
        Args:
            dt: Time delta in seconds since last update
        """
        if not self.game_state.is_playing():
            return
        
        # Update player physics
        self.player.update(dt)
        
        # Get actual audio playback position for syncing playhead
        audio_position_ms = pygame.mixer.music.get_pos()
        
        # Update game state (playhead, score, win/lose conditions)
        # Pass audio position to sync playhead with actual music playback
        self.game_state.update(dt, self.player.position[0], audio_position_ms)
        
        # Check for collisions
        player_hitbox = self.player.get_hitbox()
        player_x = self.player.position[0]
        
        # Get cave geometry at player position
        ceiling_y = self.cave.get_ceiling_y(player_x)
        floor_y = self.cave.get_floor_y(player_x)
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
            self.game_state.handle_collision(collision_type)
        
        # Update camera to follow player (keep player roughly centered)
        target_camera_x = self.player.position[0] - self.config.screen_width / 3
        self.camera_offset = max(0, target_camera_x)
    
    def render(self) -> None:
        """Render all game elements."""
        # Clear screen
        self.renderer.clear_screen()
        
        # Render cave
        self.renderer.render_cave(self.cave, self.camera_offset)
        
        # Render playhead
        self.renderer.render_playhead(
            self.game_state.playhead_position,
            self.camera_offset
        )
        
        # Render player
        self.renderer.render_player(self.player, self.camera_offset)
        
        # Render UI
        self.renderer.render_ui(
            self.game_state.life_points,
            self.game_state.distance_score
        )
        
        # Render end screen if game is over
        if self.game_state.is_victory() or self.game_state.is_game_over():
            self.renderer.render_end_screen(
                self.game_state.game_status,
                self.game_state.distance_score,
                self.game_state.life_points
            )
            self.waiting_for_continue = True
        
        # Update display
        pygame.display.flip()
    
    def run(self) -> str:
        """
        Main game loop.
        
        Returns:
            Game end status: 'victory', 'game_over', or 'quit'
        """
        # Start audio playback
        self.start_audio()
        
        # Main loop
        while self.running:
            # Get time delta
            dt = self.clock.tick(self.config.fps) / 1000.0  # Convert to seconds
            
            # Handle input
            events = pygame.event.get()
            self.handle_input(events)
            
            # Update game systems
            self.update(dt)
            
            # Render
            self.render()
        
        # Stop audio
        pygame.mixer.music.stop()
        
        # Return final game status
        return self.game_state.game_status
